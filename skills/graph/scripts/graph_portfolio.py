"""Portfolio rollup and Markdown tracker bridge helpers for b_graph.py."""

import datetime
import json
import os
import pathlib
import re
import sys

SKIP_DIR_PARTS = frozenset({
    ".git", "node_modules", ".obsidian", ".venv", "__pycache__", "Archive",
    "Backups", "Scratch", ".t3",
})
DEFAULT_SKIP_DIR_PARTS = frozenset({
    "templates", "assets", "fixtures", "testdata", "Source", "prototypes",
})
SNAPSHOT_NAME_RE = re.compile(r"(?i)\b(?:before|snapshot|backup|evidence|relocation)\b")
FIXTURE_NAME_RE = re.compile(
    r"(?i)\b(?:before|snapshot|backup|evidence|relocation|smoke|verification|pilot|demo|neutral|fixture|seed|reset|review)\b"
)
DATED_STEM_RE = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<rest>.+)$")
CLOSED_META_STATUSES = frozenset({"archived", "closed", "retired"})
_ASSETS = pathlib.Path(__file__).resolve().parent / "assets"


def _safe_json_embed(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _shorten_path(sf):
    home = str(pathlib.Path.home())
    raw = str(sf)
    return "~" + raw[len(home):] if raw.startswith(home) else raw


def _derive_scope(sf):
    parts = pathlib.Path(sf).parts
    for marker in ("vaults", "Repos"):
        if marker in parts:
            idx = parts.index(marker)
            if idx + 1 < len(parts):
                name = parts[idx + 1]
                return f"Repos/{name}" if marker == "Repos" else name
    return pathlib.Path(sf).parent.name or "Local"


def _dedupe_dated_files(files):
    groups = {}
    passthrough = []
    excluded = 0
    for sf in files:
        stem = sf.name[: -len(".state.yaml")]
        m = DATED_STEM_RE.match(stem)
        if not m:
            passthrough.append(sf)
            continue
        key = (sf.parent, re.sub(r"\s+", " ", m.group("rest").strip()).lower())
        groups.setdefault(key, []).append((m.group("date"), sf))
    kept = list(passthrough)
    for entries in groups.values():
        entries.sort(key=lambda pair: (pair[0], pair[1].name))
        kept.append(entries[-1][1])
        excluded += len(entries) - 1
    return sorted(kept), excluded


def discover_state_files(roots, include_all=False):
    found = []
    excluded = 0
    for root in roots:
        base = pathlib.Path(root).expanduser().resolve()
        if not base.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [
                d for d in dirnames
                if d not in SKIP_DIR_PARTS and not d.endswith("-wt")
            ]
            rel_parts = pathlib.Path(dirpath).relative_to(base).parts
            for fname in sorted(filenames):
                if not fname.endswith(".state.yaml"):
                    continue
                if include_all:
                    if any(SNAPSHOT_NAME_RE.search(p) for p in (*rel_parts, fname)):
                        excluded += 1
                        continue
                else:
                    if any(p in DEFAULT_SKIP_DIR_PARTS for p in rel_parts):
                        excluded += 1
                        continue
                    if any(FIXTURE_NAME_RE.search(p) for p in (*rel_parts, fname)):
                        excluded += 1
                        continue
                found.append(pathlib.Path(dirpath) / fname)
    found = sorted(found)
    if not include_all:
        found, deduped = _dedupe_dated_files(found)
        excluded += deduped
    return found, excluded


def render_portfolio_html(report, esc, brand_name="editorial"):
    import graph_brand

    brand_css = graph_brand.brand_css_block(brand_name)
    css = (_ASSETS / "portfolio.css").read_text(encoding="utf-8")
    js = (_ASSETS / "portfolio.js").read_text(encoding="utf-8")
    scopes = report.get("scopes") or []
    scope_btns = [
        '<button type="button" class="scope-btn" data-scope="all" aria-pressed="true">All</button>'
    ]
    for sc in scopes:
        scope_btns.append(
            f'<button type="button" class="scope-btn" data-scope="{esc(sc)}" aria-pressed="false">{esc(sc)}</button>'
        )
    active_n = report["graph_count"]
    done_n = report.get("completed_count", 0)
    excl_n = report.get("excluded_count", 0)
    gates_n = len(report["gates"])
    stale_n = len(report["stale"])
    run_n = len(report["running"])
    drift_n = stale_n + run_n
    return f"""<!doctype html>
<html lang="en-GB" data-graph-brand="{esc(brand_name)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Portfolio Gate Inbox</title>
<style id="graph-brand-tokens">
{brand_css}
</style>
<style>
{css}
</style>
</head>
<body>
<main class="shell">
  <header class="topbar">
    <div>
      <h1>Portfolio Gate Inbox</h1>
      <p>{active_n} active programmes · {done_n} completed · {excl_n} fixtures filtered</p>
    </div>
    <div class="tab-bar" role="tablist">
      <button type="button" class="tab-btn" role="tab" data-tab="gates" aria-selected="true">Gate Inbox <span class="tab-cnt num">{gates_n}</span></button>
      <button type="button" class="tab-btn" role="tab" data-tab="drift" aria-selected="false">Stale &amp; Active <span class="tab-cnt num">{drift_n}</span></button>
      <button type="button" class="tab-btn" role="tab" data-tab="progs" aria-selected="false">Programmes <span class="tab-cnt num">{active_n}</span></button>
    </div>
  </header>
  <section class="summary-strip">
    <div class="metrics-inline">
      <span class="metric-pair"><span class="metric-val num">{active_n}</span><span class="metric-lbl">Active</span></span>
      <span class="metric-pair"><span class="metric-val warn num">{gates_n}</span><span class="metric-lbl">Open gates</span></span>
      <span class="metric-pair"><span class="metric-val err num">{stale_n}</span><span class="metric-lbl">Stale</span></span>
      <span class="metric-pair"><span class="metric-val info num">{run_n}</span><span class="metric-lbl">Running</span></span>
      <span class="metric-pair"><span class="metric-val ok num">{done_n}</span><span class="metric-lbl">Done</span></span>
    </div>
    <button type="button" class="mine-btn" id="mine-toggle" aria-pressed="false">Owner / unassigned</button>
  </section>
  <section class="filter-row">
    <div class="scope-filters">{"".join(scope_btns)}</div>
    <div class="search-wrap"><input id="search-input" type="search" placeholder="Filter gates, programmes, owners"></div>
  </section>
  <section id="panel-gates" class="split-pane">
    <div>
      <div class="col-hdr"><span>Decision queue</span><span id="gate-list-count" class="num">{gates_n} open</span></div>
      <ul id="gate-list" class="gate-list"></ul>
    </div>
    <div class="dossier-col">
      <div class="col-hdr"><span>Gate dossier</span><span>Atomic ruling</span></div>
      <div id="gate-inspector"></div>
    </div>
  </section>
  <section id="panel-drift" class="hidden">
    <div class="col-hdr"><span>Stale hashes and active leases</span><span class="num">{drift_n} items</span></div>
    <table class="data-table">
      <thead><tr><th>Node</th><th>Programme</th><th>Status</th><th>Unlocks</th><th>Action</th></tr></thead>
      <tbody id="drift-tbody"></tbody>
    </table>
  </section>
  <section id="panel-progs" class="hidden" style="display:flex;flex-direction:column;gap:16px">
    <div>
      <div class="col-hdr"><span>Active programmes</span><span class="num">{active_n} graphs</span></div>
      <table class="data-table">
        <thead><tr><th>Programme</th><th>Scope</th><th>Progress</th><th>Attention</th><th>Studio</th></tr></thead>
        <tbody id="prog-tbody"></tbody>
      </table>
    </div>
    <details id="done-fold" class="done-fold">
      <summary>Completed programmes</summary>
      <table class="data-table">
        <thead><tr><th>Programme</th><th>Scope</th><th>Nodes</th></tr></thead>
        <tbody id="done-tbody"></tbody>
      </table>
    </details>
  </section>
  <footer class="sig-foot">
    <span>graph · {esc(brand_name)}</span>
    <span>barnabyrobson.org/downloads/</span>
  </footer>
</main>
<script id="portfolio-data" type="application/json">{_safe_json_embed(report)}</script>
<script>
{js}
</script>
</body>
</html>
"""


def run_portfolio(args, yaml_mod, model_mod, rg_mod, stem_paths_fn, default_roots_fn):
    roots = args.roots or default_roots_fn()
    include_all = bool(getattr(args, "include_all", False))
    include_done = bool(getattr(args, "include_done", False))
    files, excluded_count = discover_state_files(roots, include_all=include_all)
    programmes, completed_programmes, gates, stale, running = [], [], [], [], []
    scopes_seen = set()
    for sf in files:
        try:
            st = yaml_mod.safe_load(sf.read_text(encoding="utf-8"))
            if not isinstance(st, dict) or not st.get("layout"):
                continue
            meta = st.get("meta") or {}
            if not include_all:
                if meta.get("portfolio") is False:
                    excluded_count += 1
                    continue
                if str(meta.get("status", "")).strip().lower() in CLOSED_META_STATUSES:
                    excluded_count += 1
                    continue
            nodes = list(model_mod.iter_all_nodes(st.get("layout")))
            _, _, prints_path = stem_paths_fn(sf)
            rg_mod.staleness(nodes, sf.parent, prints_path, write=False)
            model = model_mod.build_graph_model(st)
        except Exception:
            continue
        title = str(meta.get("title") or sf.stem)
        scope = _derive_scope(sf)
        counts = model["counts"]
        prog_rec = {
            "title": title,
            "scope": scope,
            "state_file": str(sf),
            "relative_path": _shorten_path(sf),
            "done": counts["done"],
            "total": counts["all"],
            "gates": counts["gate"],
            "stale": counts["stale"],
            "running": counts.get("running", 0),
        }
        is_complete = (
            counts["all"] > 0
            and counts["done"] == counts["all"]
            and counts["gate"] == 0
            and counts["stale"] == 0
            and counts.get("running", 0) == 0
        )
        if is_complete and not include_done:
            completed_programmes.append(prog_rec)
            continue
        scopes_seen.add(scope)
        programmes.append(prog_rec)
        for rec in model["nodes"].values():
            eff = rec["effective_status"]
            if eff not in ("gate", "stale", "running"):
                continue
            entry = {
                "programme": title,
                "scope": scope,
                "state_file": str(sf),
                "relative_path": _shorten_path(sf),
                "id": rec["id"],
                "label": rec["label"],
                "sub": rec.get("sub", ""),
                "note": rec.get("note", ""),
                "stage": rec.get("stage", ""),
                "status": eff,
                "owner": rec["owner"],
                "downstream_count": rec["downstream_count"],
                "is_critical": rec["is_critical"],
            }
            if eff == "gate":
                gates.append(entry)
            elif eff == "stale":
                stale.append(entry)
            elif eff == "running":
                running.append(entry)

    gates.sort(key=lambda x: (-int(x["is_critical"]), -x["downstream_count"], x["programme"], x["id"]))
    stale.sort(key=lambda x: (-int(x["is_critical"]), -x["downstream_count"], x["programme"], x["id"]))
    programmes.sort(key=lambda p: (-(p["gates"] + p["stale"] + p["running"]), p["scope"], p["title"]))
    report = {
        "graph_count": len(programmes),
        "completed_count": len(completed_programmes),
        "excluded_count": excluded_count,
        "scopes": sorted(scopes_seen),
        "programmes": programmes,
        "completed_programmes": completed_programmes,
        "gates": gates,
        "stale": stale,
        "running": running,
    }
    if args.html:
        out = pathlib.Path(args.html).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_portfolio_html(report, rg_mod.esc), encoding="utf-8")
    if args.as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(
            f"portfolio: {len(programmes)} active graphs ({len(completed_programmes)} done, {excluded_count} filtered), "
            f"{len(gates)} open gates, {len(stale)} stale, {len(running)} running"
        )
        for g in gates[:25]:
            print(f"  [gate] [{g['scope']}] {g['programme']} :: {g['id']} (+{g['downstream_count']}) - {g['label']}")
        for s in stale[:15]:
            print(f"  [stale] [{s['scope']}] {s['programme']} :: {s['id']} - {s['label']}")
    return 0


def _map_md_status(raw):
    val = str(raw or "").strip().lower()
    if any(k in val for k in ("done", "complete", "closed", "sent", "shipped")):
        return "done"
    if any(k in val for k in ("gate", "approval", "sign-off", "decision", "awaiting")):
        return "gate"
    if any(k in val for k in ("block", "stuck", "hold")):
        return "block"
    if any(k in val for k in ("progress", "active", "working", "running")):
        return "running"
    if any(k in val for k in ("ready", "open", "next")):
        return "ready"
    return "queue"


def parse_markdown_tracker(md_path, title=None):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    rows_out = []
    headers = []
    in_table = False
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            in_table = False
            headers = []
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if all(re.fullmatch(r"[-:\s]+", c or "-") for c in cells):
            continue
        if not in_table:
            headers = [c.lower() for c in cells]
            in_table = True
            continue
        if len(cells) < 2:
            continue
        row_map = {headers[i] if i < len(headers) else f"col{i}": cells[i] for i in range(len(cells))}
        raw_id = row_map.get("id") or row_map.get("#") or f"row-{len(rows_out) + 1}"
        nid = re.sub(r"[^A-Za-z0-9_-]+", "-", raw_id).strip("-").lower() or f"row-{len(rows_out) + 1}"
        label = (
            row_map.get("action")
            or row_map.get("item")
            or row_map.get("task")
            or row_map.get("title")
            or cells[1]
        )
        status = _map_md_status(row_map.get("status") or row_map.get("state") or "")
        owner = row_map.get("owner") or row_map.get("assignee") or ""
        dep_text = row_map.get("depends") or row_map.get("dependencies") or row_map.get("blocked by") or ""
        deps = [
            re.sub(r"[^A-Za-z0-9_-]+", "-", tok).strip("-").lower()
            for tok in re.findall(r"[A-Za-z0-9_-]+", dep_text)
        ]
        rows_out.append({
            "id": nid,
            "status": status,
            "label": label[:72],
            "sub": row_map.get("due") or row_map.get("workstream") or "",
            "owner": owner,
            "dependencies": [d for d in deps if d and d != nid],
        })

    known = {r["id"] for r in rows_out}
    for r in rows_out:
        r["dependencies"] = [d for d in r["dependencies"] if d in known]

    grouped = [rows_out[i : i + 3] for i in range(0, len(rows_out), 3)]
    return {
        "meta": {
            "title": title or md_path.stem,
            "lede": f"Projected from Markdown tracker {md_path.name}.",
            "updated": datetime.date.today().isoformat(),
            "pills": {"source": md_path.name, "items": str(len(rows_out))},
        },
        "layout": [{"stage": "0 · TRACKER ITEMS", "rows": grouped}] if grouped else [],
        "sections": [],
    }


def run_import_md(args, yaml_fn):
    md_path = pathlib.Path(args.markdown).expanduser().resolve()
    if not md_path.is_file():
        print(f"b graph import-md: file not found: {md_path}. Pass an existing Markdown tracker path.", file=sys.stderr)
        return 1
    st = parse_markdown_tracker(md_path, title=args.title)
    if args.out:
        ym = yaml_fn()
        out = pathlib.Path(args.out).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(ym.safe_dump(st, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    if args.as_json:
        print(json.dumps(st, indent=2, ensure_ascii=False))
    else:
        count = sum(len(r) for b in st["layout"] for r in b["rows"])
        dest = f" -> {args.out}" if args.out else ""
        print(f"import-md {md_path.name}: {count} nodes extracted{dest}")
    return 0
