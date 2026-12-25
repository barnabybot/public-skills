"""Deterministic Mermaid flowchart generation and optional Pele SVG export."""

import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
PELE_RENDER_SCRIPT = HERE / "pele_render.mjs"
PUBLIC_BRAND = "editorial"
STATUS_ORDER = ("done", "running", "ready", "gate", "stale", "block", "fail", "queue")
MERMAID_RESERVED = frozenset({
    "end",
    "subgraph",
    "graph",
    "flowchart",
    "class",
    "classdef",
    "style",
    "click",
    "direction",
    "linkstyle",
    "default",
    "call",
    "href",
})


class PeleExportError(RuntimeError):
    pass


def _brand_mod():
    spec = importlib.util.spec_from_file_location("_graph_pele_brand", HERE / "graph_brand.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def accepted_brand(name):
    slug = str(name or PUBLIC_BRAND).strip().lower() or PUBLIC_BRAND
    if slug != PUBLIC_BRAND:
        raise PeleExportError(
            f"unknown brand {slug!r}. Public graph exports use the editorial palette. "
            "Omit --brand or pass --brand editorial."
        )
    return slug


def escape_mermaid_label(text):
    collapsed = re.sub(r"\s+", " ", str(text or "")).strip()
    return (
        collapsed.replace("\\", "\\\\")
        .replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def escape_xml_text(text):
    return (
        str(text or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def build_id_map(node_ids):
    mapping = {}
    used = set()
    for raw in node_ids:
        raw_str = str(raw)
        base = re.sub(r"[^A-Za-z0-9_]", "_", raw_str)
        if not base or base[0].isdigit() or base.lower() in MERMAID_RESERVED:
            base = f"n_{base}" if base else "n_node"
        candidate = base
        seq = 2
        while candidate in used:
            candidate = f"{base}_{seq}"
            seq += 1
        used.add(candidate)
        mapping[raw_str] = candidate
    return mapping


def format_node_label(rec):
    nid = str(rec.get("id", ""))
    label = re.sub(r"\s+", " ", str(rec.get("label", ""))).strip()
    base = f"{nid}: {label}" if (label and label != nid) else nid
    tags = []
    if rec.get("is_frontier"):
        tags.append("[frontier]")
    if rec.get("is_critical"):
        tags.append("[CPM]")
    return f"{base} {' '.join(tags)}" if tags else base


def status_palette(resolved_brand, mode="light"):
    t = resolved_brand[mode]
    return {
        "done": {"fill": t["ok-bg"], "stroke": t["ok-line"], "text": t["ok"], "width": "1.5px", "dash": ""},
        "running": {"fill": t["run-bg"], "stroke": t["run-line"], "text": t["run"], "width": "2px", "dash": ""},
        "ready": {"fill": t["info-bg"], "stroke": t["info-line"], "text": t["info"], "width": "1.5px", "dash": ""},
        "gate": {"fill": t["warn-bg"], "stroke": t["warn-line"], "text": t["warn"], "width": "2px", "dash": ""},
        "stale": {"fill": t["err-bg"], "stroke": t["err-line"], "text": t["err"], "width": "1.5px", "dash": "5 3"},
        "block": {"fill": t["blk-bg"], "stroke": t["blk-line"], "text": t["blk"], "width": "1.5px", "dash": ""},
        "fail": {"fill": t["err-bg"], "stroke": t["err"], "text": t["err"], "width": "2px", "dash": ""},
        "queue": {"fill": t["subtle"], "stroke": t["line-s"], "text": t["muted"], "width": "1.25px", "dash": ""},
    }


def model_to_mermaid(model, brand_name=PUBLIC_BRAND):
    nodes_map = model.get("nodes") or {}
    stages = model.get("stages") or []
    edges = model.get("edges") or []
    id_map = build_id_map(nodes_map.keys())
    used_ids = set(id_map.values())
    resolved = _brand_mod().resolve_brand(accepted_brand(brand_name))
    light_pal = status_palette(resolved, "light")

    lines = ["flowchart TD"]
    emitted = set()

    for s_idx, stage in enumerate(stages):
        stage_nids = [
            nid
            for nid, rec in nodes_map.items()
            if rec.get("stage_idx") == s_idx
        ]
        for nid in stage.get("node_ids") or []:
            if nid in nodes_map and nid not in stage_nids:
                stage_nids.append(nid)
        stage_nids = [nid for nid in stage_nids if nid not in emitted]
        if not stage_nids:
            continue
        sg_id = f"stage_{s_idx}"
        while sg_id in used_ids:
            sg_id = f"sg_{sg_id}"
        used_ids.add(sg_id)
        sg_title = escape_mermaid_label(stage.get("title") or f"Stage {s_idx}")
        lines.append(f'  subgraph {sg_id}["{sg_title}"]')
        for nid in stage_nids:
            lbl = escape_mermaid_label(format_node_label(nodes_map[nid]))
            lines.append(f'    {id_map[nid]}["{lbl}"]')
            emitted.add(nid)
        lines.append("  end")

    for nid, rec in nodes_map.items():
        if nid not in emitted:
            lbl = escape_mermaid_label(format_node_label(rec))
            lines.append(f'  {id_map[nid]}["{lbl}"]')
            emitted.add(nid)

    seen_edges = set()
    for edge in edges:
        src = str(edge.get("from", ""))
        dst = str(edge.get("to", ""))
        if src in id_map and dst in id_map and src != dst:
            pair = (id_map[src], id_map[dst])
            if pair not in seen_edges:
                seen_edges.add(pair)
                lines.append(f"  {pair[0]} --> {pair[1]}")

    by_status = {status: [] for status in STATUS_ORDER}
    critical_mids = []
    for nid, rec in nodes_map.items():
        eff = str(rec.get("effective_status") or rec.get("status") or "queue")
        if eff not in by_status:
            eff = "queue"
        by_status[eff].append(id_map[nid])
        if rec.get("is_critical"):
            critical_mids.append(id_map[nid])

    for status in STATUS_ORDER:
        if not by_status[status]:
            continue
        spec = light_pal[status]
        parts = [
            f"fill:{spec['fill']}",
            f"stroke:{spec['stroke']}",
            f"stroke-width:{spec['width']}",
            f"color:{spec['text']}",
        ]
        if spec["dash"]:
            parts.append(f"stroke-dasharray:{spec['dash']}")
        lines.append(f"  classDef {status} {','.join(parts)}")
    if critical_mids:
        lines.append(
            f"  classDef critical stroke:{resolved['light']['accent']},stroke-width:2.5px"
        )

    for status in STATUS_ORDER:
        if by_status[status]:
            lines.append(f"  class {','.join(by_status[status])} {status}")
    if critical_mids:
        lines.append(f"  class {','.join(critical_mids)} critical")

    return "\n".join(lines) + "\n"


def _status_rules_css(resolved, mode):
    pal = status_palette(resolved, mode)
    rules = []
    for status in STATUS_ORDER:
        spec = pal[status]
        dash = f"stroke-dasharray:{spec['dash']};" if spec["dash"] else ""
        rules.append(
            f".pele .{status} rect,.pele .{status} polygon,.pele .{status} circle"
            f"{{fill:{spec['fill']} !important;stroke:{spec['stroke']} !important;"
            f"stroke-width:{spec['width']} !important;{dash}}}"
            f".pele .{status} text{{fill:{spec['text']} !important;}}"
        )
    accent = resolved[mode]["accent"]
    rules.append(
        ".pele .critical rect,.pele .critical polygon,.pele .critical circle"
        f"{{stroke:{accent} !important;stroke-width:2.5px !important;}}"
    )
    return "".join(rules)


def build_pele_style_css(brand_name=PUBLIC_BRAND):
    resolved = _brand_mod().resolve_brand(accepted_brand(brand_name))
    light = resolved["light"]
    dark = resolved["dark"]
    light_vars = (
        f"--pele-bg:{light['paper']};"
        f"--pele-fg:{light['ink']};"
        f"--pele-muted:{light['muted']};"
        f"--pele-line:{light['line-s']};"
        f"--pele-surface:{light['surface']};"
        f"--pele-surface-alt:{light['subtle']};"
        f"--pele-border:{light['line-s']};"
        f"--pele-accent:{light['accent']};"
        f"--pele-font:{light['font']};"
        f"--pele-font-mono:{light['mono']};"
        f"--pele-radius:{light['radius']};"
    )
    dark_vars = (
        f"--pele-bg:{dark['paper']};"
        f"--pele-fg:{dark['ink']};"
        f"--pele-muted:{dark['muted']};"
        f"--pele-line:{dark['line-s']};"
        f"--pele-surface:{dark['surface']};"
        f"--pele-surface-alt:{dark['subtle']};"
        f"--pele-border:{dark['line-s']};"
        f"--pele-accent:{dark['accent']};"
    )
    return (
        f".pele{{{light_vars}}}"
        f"{_status_rules_css(resolved, 'light')}"
        f"@media (prefers-color-scheme:dark){{"
        f".pele{{{dark_vars}}}"
        f"{_status_rules_css(resolved, 'dark')}"
        f"}}"
    )


def inject_svg_style(svg_text, brand_name=PUBLIC_BRAND, title=""):
    if "<svg" not in svg_text:
        raise PeleExportError("Pele did not return a valid <svg> document.")
    css = build_pele_style_css(brand_name)
    title_el = f"<title>{escape_xml_text(title)}</title>" if title else ""
    prefix = f'{title_el}<style>{css}</style><rect width="100%" height="100%" fill="var(--pele-bg)"/>'
    return re.sub(
        r"(<svg\b[^>]*>)",
        lambda match: f"{match.group(1)}{prefix}",
        svg_text,
        count=1,
    )


def _check_pele_entry(candidate):
    if not candidate:
        return None
    path = pathlib.Path(candidate).expanduser().resolve()
    if path.is_file():
        return path
    if path.is_dir():
        nested = path / "dist" / "pele.js"
        if nested.is_file():
            return nested
    return None


def resolve_pele_path():
    env_raw = os.environ.get("PELE_MODULE_PATH", "").strip()
    if env_raw:
        found = _check_pele_entry(env_raw)
        if not found:
            raise PeleExportError(
                f"Pele not found at PELE_MODULE_PATH ({env_raw}). "
                "Point PELE_MODULE_PATH at pele/dist/pele.js, or unset it and rerun with --mmd-only."
            )
        return found
    for candidate in (
        HERE / "node_modules" / "pele" / "dist" / "pele.js",
        HERE.parent / "node_modules" / "pele" / "dist" / "pele.js",
    ):
        found = _check_pele_entry(candidate)
        if found:
            return found
    npm_bin = shutil.which("npm")
    if npm_bin:
        try:
            proc = subprocess.run(
                [npm_bin, "root", "-g"],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                global_found = _check_pele_entry(
                    pathlib.Path(proc.stdout.strip()) / "pele" / "dist" / "pele.js"
                )
                if global_found:
                    return global_found
        except OSError:
            pass
    raise PeleExportError(
        "Pele is optional and was not found. "
        "Set PELE_MODULE_PATH to pele/dist/pele.js, install the pele package for Node, "
        "or rerun with --mmd-only to write Mermaid without Node or Pele."
    )


def render_mermaid_to_svg(mermaid_text, brand_name=PUBLIC_BRAND, title=""):
    node_bin = shutil.which("node")
    if not node_bin:
        raise PeleExportError(
            "Node.js not found on PATH. Install Node.js or rerun with --mmd-only."
        )
    pele_path = resolve_pele_path()
    resolved = _brand_mod().resolve_brand(accepted_brand(brand_name))
    env = dict(os.environ)
    env["PELE_MODULE_PATH"] = str(pele_path)
    cmd = [
        node_bin,
        str(PELE_RENDER_SCRIPT),
        "--json",
        "--font-family",
        resolved["light"]["font"],
        "--font-mono",
        resolved["light"]["mono"],
    ]
    proc = subprocess.run(
        cmd,
        input=mermaid_text,
        capture_output=True,
        text=True,
        env=env,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise PeleExportError(f"Pele SVG render failed: {detail}")
    try:
        payload = json.loads(proc.stdout)
    except ValueError as exc:
        raise PeleExportError(f"Pele renderer returned invalid JSON: {exc}") from exc
    styled_svg = inject_svg_style(
        payload.get("svg", ""),
        brand_name=resolved["brand"],
        title=title,
    )
    return {
        "svg": styled_svg,
        "width": payload.get("width"),
        "height": payload.get("height"),
        "brand": resolved["brand"],
        "pele_path": str(pele_path),
    }


def _state_stem(state_path):
    if state_path.name.endswith(".state.yaml"):
        return state_path.name[: -len(".state.yaml")]
    return state_path.stem


def _planned_outputs(path, stem, out_path, mmd_path, mmd_only):
    if mmd_only:
        if mmd_path:
            target_mmd = pathlib.Path(mmd_path).expanduser().resolve()
        elif out_path and str(out_path).lower().endswith(".mmd"):
            target_mmd = pathlib.Path(out_path).expanduser().resolve()
        else:
            target_mmd = path.parent / f"{stem}.mmd"
        return None, target_mmd
    target_svg = (
        pathlib.Path(out_path).expanduser().resolve()
        if out_path
        else path.parent / f"{stem}.svg"
    )
    target_mmd = pathlib.Path(mmd_path).expanduser().resolve() if mmd_path else None
    return target_svg, target_mmd


def export_state_svg(
    state_path,
    *,
    out_path=None,
    mmd_path=None,
    brand=None,
    mmd_only=False,
    dry_run=False,
    yaml_mod=None,
    model_mod=None,
    rg_mod=None,
):
    path = pathlib.Path(state_path).expanduser().resolve()
    if not path.is_file():
        raise PeleExportError(
            f"state file not found: {path}. Pass an existing .state.yaml path."
        )
    try:
        raw_text = path.read_text(encoding="utf-8")
        st = yaml_mod.safe_load(raw_text)
    except Exception as exc:
        raise PeleExportError(f"failed to parse YAML {path.name}: {exc}") from exc
    if not isinstance(st, dict) or not isinstance(st.get("layout"), list):
        raise PeleExportError(
            f"invalid state file {path.name}: expected a YAML mapping with a 'layout' list."
        )

    errors = model_mod.validate_graph_structure(st)
    if errors:
        raise PeleExportError(
            f"graph validation failed on {path.name}: {'; '.join(errors)}"
        )

    stem = _state_stem(path)
    prints_path = path.parent / f"{stem}.fingerprints.json"
    if rg_mod is not None:
        nodes = list(model_mod.iter_all_nodes(st.get("layout")))
        rg_mod.staleness(nodes, path.parent, prints_path, write=False)

    model = model_mod.build_graph_model(st)
    meta = st.get("meta") if isinstance(st.get("meta"), dict) else {}
    resolved_brand = accepted_brand(brand or meta.get("brand") or PUBLIC_BRAND)
    title = str(meta.get("title") or stem)
    mermaid_text = model_to_mermaid(model, brand_name=resolved_brand)
    target_svg, target_mmd = _planned_outputs(path, stem, out_path, mmd_path, mmd_only)

    receipt = {
        "state_file": str(path),
        "brand": resolved_brand,
        "mmd_only": bool(mmd_only),
        "dry_run": bool(dry_run),
        "svg_file": str(target_svg) if target_svg else None,
        "mmd_file": str(target_mmd) if target_mmd else None,
        "nodes": len(model["nodes"]),
        "stages": len(model["stages"]),
        "edges": len(model["edges"]),
    }
    if dry_run:
        return receipt

    if mmd_only:
        target_mmd.parent.mkdir(parents=True, exist_ok=True)
        target_mmd.write_text(mermaid_text, encoding="utf-8")
        receipt["svg_file"] = None
        return receipt

    rendered = render_mermaid_to_svg(
        mermaid_text,
        brand_name=resolved_brand,
        title=title,
    )
    target_svg.parent.mkdir(parents=True, exist_ok=True)
    target_svg.write_text(rendered["svg"], encoding="utf-8")
    receipt["width"] = rendered["width"]
    receipt["height"] = rendered["height"]

    if target_mmd:
        target_mmd.parent.mkdir(parents=True, exist_ok=True)
        target_mmd.write_text(mermaid_text, encoding="utf-8")

    return receipt


def register_export_svg_parser(sub, handler):
    p_es = sub.add_parser(
        "export-svg",
        help="Export <programme>.state.yaml as static Mermaid and an optional Pele SVG.",
    )
    p_es.add_argument("state", help="Path to .state.yaml")
    p_es.add_argument("--out", default="", help="Output .svg path (default: <stem>.svg beside the state file)")
    p_es.add_argument("--mmd", default="", help="Optional output .mmd path")
    p_es.add_argument(
        "--brand",
        default="",
        help="Palette name. Public exports accept editorial (the default).",
    )
    p_es.add_argument(
        "--mmd-only",
        action="store_true",
        dest="mmd_only",
        help="Write Mermaid .mmd without Node or Pele",
    )
    p_es.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and report output paths without writing files or calling Node",
    )
    p_es.add_argument("--json", action="store_true", dest="as_json")
    p_es.set_defaults(func=handler)


def run_export_svg(args, yaml_fn, model_fn, rg_fn):
    try:
        res = export_state_svg(
            args.state,
            out_path=args.out or None,
            mmd_path=args.mmd or None,
            brand=args.brand or None,
            mmd_only=args.mmd_only,
            dry_run=args.dry_run,
            yaml_mod=yaml_fn(),
            model_mod=model_fn(),
            rg_mod=rg_fn(),
        )
    except PeleExportError as exc:
        print(f"b graph export-svg: {exc}", file=sys.stderr)
        return 1
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    elif res["dry_run"] and res["mmd_only"]:
        print(
            f"dry-run mermaid {pathlib.Path(res['mmd_file']).name}: "
            f"{res['nodes']} nodes, {res['stages']} stages, {res['edges']} edges"
        )
    elif res["dry_run"]:
        print(
            f"dry-run svg {pathlib.Path(res['svg_file']).name}: "
            f"{res['nodes']} nodes, {res['stages']} stages, {res['edges']} edges ({res['brand']})"
        )
    elif res["mmd_only"]:
        print(
            f"exported mermaid {pathlib.Path(res['mmd_file']).name}: "
            f"{res['nodes']} nodes, {res['stages']} stages, {res['edges']} edges"
        )
    else:
        extra = f" + {pathlib.Path(res['mmd_file']).name}" if res.get("mmd_file") else ""
        print(
            f"exported svg {pathlib.Path(res['svg_file']).name}{extra}: "
            f"{res['nodes']} nodes, {res['stages']} stages, {res['edges']} edges ({res['brand']})"
        )
    return 0
