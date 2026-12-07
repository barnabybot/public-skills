"""DAG model construction and frontier reporting."""

import importlib.util
import pathlib
import re

HUMAN_OWNERS = frozenset({"owner", "human", "user"})

_VAL_SPEC = importlib.util.spec_from_file_location(
    "_graph_validate", pathlib.Path(__file__).resolve().parent / "graph_validate.py"
)
_VAL = importlib.util.module_from_spec(_VAL_SPEC)
_VAL_SPEC.loader.exec_module(_VAL)

VALID_STATUSES = _VAL.VALID_STATUSES
find_cycles = _VAL.find_cycles


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", str(s or "")).strip()


def extract_table_metadata(sections, known_ids):
    extracted = {}
    for sec in sections or []:
        title = str(sec.get("title", "")).lower()
        if "dependenc" not in title:
            continue
        for row in sec.get("rows", []) or []:
            if not isinstance(row, list) or len(row) < 2:
                continue
            c0 = str(row[0])
            parts = re.split(r"<br\s*/?>", c0, maxsplit=1)
            head_raw = strip_tags(parts[0])
            nid = head_raw.split("·")[0].strip().split()[0].strip() if head_raw else ""
            if nid not in known_ids:
                continue
            needs_raw = strip_tags(parts[1]) if len(parts) > 1 else ""
            deps = []
            for tok in re.findall(r"[A-Za-z0-9_-]+", needs_raw):
                if tok in known_ids and tok != nid and tok not in deps:
                    deps.append(tok)
            c1 = str(row[1])
            m_strong = re.search(r"<strong>(.*?)</strong>", c1, re.S)
            owner = strip_tags(m_strong.group(1)) if m_strong else ""
            cond = strip_tags(re.sub(r"<strong>.*?</strong>", "", c1, flags=re.S))
            extracted[nid] = {"dependencies": deps, "owner": owner, "acceptance": cond}
    return extracted


def detect_role(nd):
    if nd.get("role"):
        return str(nd["role"])
    hay = f"{nd.get('label','')} {nd.get('note','')} {nd.get('owner','')}".lower()
    if any(k in hay for k in ("checker", "review", "recheck", "verify", "sceptic", "qa")):
        return "checker"
    return "worker"


def iter_all_nodes(layout):
    def _walk_rows(rows):
        for r in rows or []:
            row_list = r if isinstance(r, list) else [r]
            for nd in row_list:
                if isinstance(nd, dict):
                    yield nd
                    if nd.get("children"):
                        yield from _walk_rows(nd["children"])
    for band in layout or []:
        yield from _walk_rows(band.get("rows") or [])


def normalize_acceptance(val):
    if isinstance(val, list):
        return [str(item).strip() for item in val if str(item).strip()]
    text = str(val or "").strip()
    return [text] if text else []


def normalize_touches(val):
    if isinstance(val, list):
        return [str(item).strip() for item in val if str(item).strip()]
    text = str(val or "").strip()
    return [text] if text else []


def normalize_verify(val):
    if not val:
        return []
    items = val if isinstance(val, list) else [val]
    out = []
    for item in items:
        if isinstance(item, dict):
            out.append({
                "kind": str(item.get("kind", "script")),
                "tier": str(item.get("tier", "")),
                "cmd": str(item.get("cmd", "")),
                "rubric": str(item.get("rubric", "")),
                "desc": str(item.get("desc", "")),
                "max_retries": int(item.get("max_retries", 0) or 0),
                "result": str(item.get("result", "")),
            })
        elif str(item).strip():
            out.append({"kind": "script", "tier": "", "cmd": str(item).strip(), "rubric": "", "desc": "", "max_retries": 0, "result": ""})
    return out


def is_human_owner(owner):
    tokens = re.findall(r"[a-z]+", str(owner or "").lower())
    return bool(tokens) and tokens[0] in HUMAN_OWNERS


def paths_overlap(a, b):
    pa = a.rstrip("/")
    pb = b.rstrip("/")
    if not pa or not pb:
        return False
    if pa == pb:
        return True
    pa_base = pa.split("*", 1)[0].rstrip("/")
    pb_base = pb.split("*", 1)[0].rstrip("/")
    if not pa_base or not pb_base:
        return False
    return (
        pa_base == pb_base
        or pa_base.startswith(pb_base + "/")
        or pb_base.startswith(pa_base + "/")
    )


def find_touch_overlaps(entries):
    overlaps = []
    for i, left in enumerate(entries):
        for right in entries[i + 1:]:
            shared = []
            for p1 in left["touches"]:
                for p2 in right["touches"]:
                    if paths_overlap(p1, p2):
                        pair = p1 if p1 == p2 else f"{p1} <-> {p2}"
                        if pair not in shared:
                            shared.append(pair)
            if shared:
                overlaps.append({"nodes": [left["id"], right["id"]], "paths": shared})
    return overlaps


def compute_conflict_free_waves(entries):
    return _VAL.compute_conflict_free_waves(entries, paths_overlap)


def validate_graph_structure(st, model=None):
    return _VAL.validate_graph_structure(st, iter_all_nodes, build_graph_model, model=model)


def build_graph_model(st):
    stages_raw = st.get("layout", [])
    sections = st.get("sections", [])
    explicit_edges = st.get("edges", []) or []

    nodes_map = {}
    stages_out = []
    auto_seq = [0]

    def register_node(nd, st_title, st_idx, parent_id=None):
        auto_seq[0] += 1
        nid = str(nd.get("id") or f"node_{auto_seq[0]}")
        status = str(nd.get("status", "queue"))
        eff_st = "stale" if (nd.get("stale") and status == "done") else status
        kids_rows = []
        for crow in nd.get("children", []) or []:
            crow_list = crow if isinstance(crow, list) else [crow]
            reg_crow = [register_node(c, st_title, st_idx, parent_id=nid) for c in crow_list]
            kids_rows.append(reg_crow)

        raw_acc = nd.get("acceptance")
        acceptance = normalize_acceptance(raw_acc) if isinstance(raw_acc, list) else str(raw_acc or "")
        lease = nd.get("lease") if isinstance(nd.get("lease"), dict) else None

        rec = {
            "id": nid,
            "status": status,
            "effective_status": eff_st,
            "label": str(nd.get("label", nid)),
            "sub": str(nd.get("sub", "")),
            "note": str(nd.get("note", "")),
            "note2": str(nd.get("note2", "")),
            "owner": str(nd.get("owner", "")),
            "executor": str(nd.get("executor", "")),
            "acceptance": acceptance,
            "verify": normalize_verify(nd.get("verify")),
            "verify_results": nd.get("verify_results") if isinstance(nd.get("verify_results"), list) else [],
            "retries": int(nd.get("retries", 0) or 0),
            "max_retries": int(nd.get("max_retries", 2) or 2),
            "lease": lease,
            "spec": str(nd.get("spec") or nd.get("brief") or ""),
            "touches": normalize_touches(nd.get("touches")),
            "output": str(nd.get("output", "")),
            "inputs": nd.get("inputs", []) or [],
            "span": nd.get("span"),
            "collapsed": nd.get("collapsed", True),
            "branch_label": nd.get("branch_label", ""),
            "stage": st_title,
            "stage_idx": st_idx,
            "parent_id": parent_id,
            "dependencies": [str(d) for d in (nd.get("dependencies", []) or [])],
            "dependents": [],
            "children": kids_rows,
            "role": detect_role(nd),
            "stale_transitive": False,
            "blocked_by_stale": False,
            "depth": 0,
            "is_critical": False,
            "downstream_count": 0,
        }
        nodes_map[nid] = rec
        return rec

    for s_idx, st_block in enumerate(stages_raw):
        st_title = str(st_block.get("stage", f"Stage {s_idx}"))
        short_t = st_title.split("—")[0].strip()
        row_ids_list = []
        stage_node_ids = []
        for row in st_block.get("rows", []) or []:
            r_ids = []
            for nd in row:
                rec = register_node(nd, st_title, s_idx, None)
                r_ids.append(rec["id"])
                stage_node_ids.append(rec["id"])
            row_ids_list.append(r_ids)
        stages_out.append({
            "title": st_title,
            "short_title": short_t,
            "rows": row_ids_list,
            "node_ids": stage_node_ids,
            "done": 0,
            "total": len(stage_node_ids),
        })

    known_ids = set(nodes_map.keys())
    table_meta = extract_table_metadata(sections, known_ids)

    for nid, rec in nodes_map.items():
        tmeta = table_meta.get(nid, {})
        if not rec["dependencies"] and tmeta.get("dependencies"):
            rec["dependencies"] = tmeta["dependencies"]
        if not rec["owner"] and tmeta.get("owner"):
            rec["owner"] = tmeta["owner"]
        if not rec["acceptance"] and tmeta.get("acceptance"):
            rec["acceptance"] = tmeta["acceptance"]
        if not rec["dependencies"] and rec["note"]:
            m_dep = re.search(r"(?:Depends|after)\s*:?\s*([A-Za-z0-9_,\s/-]+)", rec["note"])
            if m_dep:
                for tok in re.findall(r"[A-Za-z0-9_-]+", m_dep.group(1)):
                    if tok in known_ids and tok != nid and tok not in rec["dependencies"]:
                        rec["dependencies"].append(tok)
        rec["role"] = detect_role(rec)

    for edge in explicit_edges:
        if not isinstance(edge, dict):
            continue
        src = str(edge.get("from", ""))
        dst = str(edge.get("to", ""))
        if src in nodes_map and dst in nodes_map and src != dst:
            if src not in nodes_map[dst]["dependencies"]:
                nodes_map[dst]["dependencies"].append(src)

    edges = []
    any_deps = any(len(n["dependencies"]) > 0 for n in nodes_map.values())
    if any_deps:
        for nid, rec in nodes_map.items():
            for dep in rec["dependencies"]:
                if dep in nodes_map:
                    edges.append({"from": dep, "to": nid})
                    if nid not in nodes_map[dep]["dependents"]:
                        nodes_map[dep]["dependents"].append(nid)
    else:
        for st_item in stages_out:
            prev_row = None
            for row in st_item["rows"]:
                if prev_row and len(prev_row) == 1:
                    for cur in row:
                        edges.append({"from": prev_row[0], "to": cur})
                prev_row = row

    _VAL.propagate_transitive_staleness(nodes_map)
    _VAL.annotate_topology(nodes_map)

    for st_item in stages_out:
        st_item["done"] = sum(
            1 for i in st_item["node_ids"] if nodes_map[i]["effective_status"] == "done"
        )

    for nid, rec in nodes_map.items():
        eff = rec["effective_status"]
        if eff not in ("ready", "gate", "queue") or "conditional" in rec["label"].lower() or "held" in rec["sub"].lower():
            rec["is_frontier"] = False
        else:
            deps = [d for d in rec["dependencies"] if d in nodes_map]
            rec["is_frontier"] = all(nodes_map[d]["effective_status"] == "done" for d in deps) and (
                len(deps) > 0 or eff == "ready"
            )

    counts = {"all": len(nodes_map), "frontier": 0, "action": 0}
    for st_key in ("gate", "ready", "running", "stale", "block", "queue", "done", "fail"):
        counts[st_key] = 0
    for rec in nodes_map.values():
        eff = rec["effective_status"]
        counts[eff] = counts.get(eff, 0) + 1
        if rec["is_frontier"]:
            counts["frontier"] += 1
        if eff in ("gate", "ready", "running", "stale", "block", "fail"):
            counts["action"] += 1

    return {"nodes": nodes_map, "stages": stages_out, "edges": edges, "counts": counts}


def build_frontier_report(st, state_path, model):
    meta = st.get("meta", {})
    nodes_map = model["nodes"]
    frontier = []
    for rec in nodes_map.values():
        if not rec["is_frontier"]:
            continue
        needs_human = (rec["effective_status"] == "gate") or is_human_owner(rec["owner"])
        frontier.append({
            "id": rec["id"],
            "stage": rec["stage"],
            "status": rec["effective_status"],
            "label": rec["label"],
            "sub": rec["sub"],
            "note": rec["note"],
            "owner": rec["owner"],
            "role": rec["role"],
            "executor": rec["executor"],
            "acceptance": normalize_acceptance(rec["acceptance"]),
            "verify": rec["verify"],
            "spec": rec["spec"],
            "touches": rec["touches"],
            "dependencies": rec["dependencies"],
            "dependents": rec["dependents"],
            "is_critical": rec["is_critical"],
            "downstream_count": rec["downstream_count"],
            "actionable_by_agent": not needs_human,
        })
    actionable = [item for item in frontier if item["actionable_by_agent"]]
    gates = [item for item in frontier if not item["actionable_by_agent"]]
    overlaps = find_touch_overlaps(actionable)
    waves = compute_conflict_free_waves(actionable)
    running = [
        {"id": rec["id"], "label": rec["label"], "lease": rec["lease"], "touches": rec["touches"]}
        for rec in nodes_map.values()
        if rec["effective_status"] == "running"
    ]
    counts = dict(model["counts"])
    counts["actionable"] = len(actionable)
    counts["human_gates"] = len(gates)
    return {
        "state_file": str(state_path),
        "title": str(meta.get("title", "")),
        "spec": str(meta.get("spec", "")),
        "notes": str(meta.get("notes", "")),
        "integration_branch": str(meta.get("integration_branch", "")),
        "counts": counts,
        "frontier": frontier,
        "actionable": actionable,
        "gates": gates,
        "running": running,
        "waves": waves,
        "overlap_warnings": overlaps,
    }


def format_frontier_text(report):
    counts = report["counts"]
    lines = [
        f"frontier {pathlib.Path(report['state_file']).name}: "
        f"{counts['actionable']} actionable, {counts['human_gates']} gate/human, "
        f"{counts.get('running', 0)} running, "
        f"{counts['done']}/{counts['all']} done, {counts['stale']} stale"
    ]
    if report["spec"]:
        lines.append(f"  spec: {report['spec']}")
    if report["notes"]:
        lines.append(f"  notes: {report['notes']}")
    if report["integration_branch"]:
        lines.append(f"  integration_branch: {report['integration_branch']}")
    if report.get("running"):
        lines.append("  running:")
        for item in report["running"]:
            worker = (item.get("lease") or {}).get("worker", "active")
            lines.append(f"    - {item['id']} [{worker}]: {item['label']}")
    if report["actionable"]:
        lines.append("  actionable:")
        for item in report["actionable"]:
            owner = f" [{item['owner']}]" if item["owner"] else ""
            lines.append(f"    - {item['id']} ({item['status']}){owner}: {item['label']}")
    if report["gates"]:
        lines.append("  gates:")
        for item in report["gates"]:
            owner = f" [{item['owner']}]" if item["owner"] else ""
            lines.append(f"    - {item['id']} ({item['status']}){owner}: {item['label']}")
    if report.get("waves") and len(report["waves"]) > 1:
        lines.append("  conflict-free waves:")
        for idx, wave in enumerate(report["waves"], start=1):
            lines.append(f"    wave {idx}: {', '.join(wave)}")
    for ov in report["overlap_warnings"]:
        lines.append(
            f"  OVERLAP — {' & '.join(ov['nodes'])} share {', '.join(ov['paths'])}; serialise these lanes"
        )
    return "\n".join(lines)
