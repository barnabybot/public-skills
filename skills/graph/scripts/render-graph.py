#!/usr/bin/env python3
"""Render a programme graph from its state YAML.

Edit the YAML, run this. Never hand-edit the HTML — this overwrites it.

    render-graph.py <programme>.state.yaml
    render-graph.py <programme>.state.yaml --check
    render-graph.py <programme>.state.yaml --open

Each programme owns a trio beside its state file:

    <stem>.state.yaml   the state, hand-edited or agent-edited
    <stem>.html         the render, overwritten every run
    <stem>.events.jsonl the transition log, appended when a status moves
"""
import argparse, datetime, hashlib, importlib.util, json, pathlib, re, sys
import urllib.parse, webbrowser

EXIT_OK, EXIT_ERROR, EXIT_WOULD_CHANGE = 0, 1, 5

try:
    import yaml
except ImportError:                                          # pragma: no cover
    sys.exit("render-graph needs PyYAML: python3 -m pip install --user pyyaml")


def _load_sibling(name):
    path = pathlib.Path(__file__).resolve().parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_render_graph_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_METRICS = _load_sibling("graph_metrics")
_MODEL = _load_sibling("graph_model")
_HTML = _load_sibling("graph_html")

LEFT, RIGHT, FULL = _METRICS.LEFT, _METRICS.RIGHT, _METRICS.FULL
GAP_N, GAP_W = _METRICS.GAP_N, _METRICS.GAP_W
ROW_GAP, BAND_GAP = _METRICS.ROW_GAP, _METRICS.BAND_GAP
SPANS = _METRICS.SPANS
STAGE_CHAR_W = _METRICS.STAGE_CHAR_W
TEXT_KEYS = _METRICS.TEXT_KEYS
MAXLEN_DEFAULT = _METRICS.MAXLEN_DEFAULT
SANS_REGULAR = _METRICS.SANS_REGULAR
SANS_SEMIBOLD = _METRICS.SANS_SEMIBOLD
MONO_ADVANCE = _METRICS.MONO_ADVANCE
UNMEASURED = _METRICS.UNMEASURED
TEXT_METRICS = _METRICS.TEXT_METRICS
MARGIN_PX = _METRICS.MARGIN_PX
FRONTIER_PILL_PX = _METRICS.FRONTIER_PILL_PX
row_boxes = _METRICS.row_boxes
row_height = _METRICS.row_height
text_px = _METRICS.text_px

iter_all_nodes = _MODEL.iter_all_nodes
build_graph_model = _MODEL.build_graph_model
build_frontier_report = _MODEL.build_frontier_report
format_frontier_text = _MODEL.format_frontier_text
validate_graph_structure = _MODEL.validate_graph_structure

V3_CSS = _HTML.V3_CSS
V3_JS = _HTML.V3_JS
LEGEND = _HTML.LEGEND
esc = _HTML.esc
palette_css = _HTML.palette_css


class DeriveError(SystemExit):
    pass


HARDCODED_USER_PATH_RE = re.compile(r"(?:file://)?/Users/[A-Za-z0-9._-]+/")


def _check_user_path_value(value, field_label):
    if isinstance(value, str):
        if HARDCODED_USER_PATH_RE.search(value):
            raise DeriveError(
                f"hardcoded user path not allowed in {field_label}: {value!r}\n"
                "  Use a path relative to the state file instead. Nothing was written."
            )
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            _check_user_path_value(item, f"{field_label}[{idx}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            _check_user_path_value(item, f"{field_label}.{key}")


def check_hardcoded_user_paths(st):
    if not isinstance(st, dict):
        return
    if st.get("derive"):
        _check_user_path_value(st["derive"], "derive")
    meta = st.get("meta")
    if isinstance(meta, dict):
        for key in ("spec", "notes"):
            if key in meta:
                _check_user_path_value(meta[key], f"meta.{key}")
    for nd in iter_all_nodes(st.get("layout")):
        nid = nd.get("id") or nd.get("label") or "?"
        for key in ("spec", "brief", "output", "inputs", "touches"):
            if key in nd:
                _check_user_path_value(nd[key], f"node[{nid}].{key}")


def load_sources(spec, base):
    ns = {}
    for name, rel in (spec or {}).items():
        _check_user_path_value(rel, f"derive.sources.{name}")
        path = (base / rel).resolve()
        if not path.exists():
            raise DeriveError(f"derive source {name!r} not found: {path}")
        ns[name] = json.loads(path.read_text(encoding="utf-8"))
    return ns


def load_hooks(spec, base):
    ns = {}
    for name, ref in (spec or {}).items():
        _check_user_path_value(ref, f"derive.hooks.{name}")
        rel, _, func = ref.partition(":")
        path = (base / rel).resolve()
        if not path.exists():
            raise DeriveError(f"derive hook {name!r} not found: {path}")
        sys.path.insert(0, str(path.parent))
        try:
            spec_ = importlib.util.spec_from_file_location(f"_hook_{name}", path)
            mod = importlib.util.module_from_spec(spec_)
            spec_.loader.exec_module(mod)
            if not hasattr(mod, func or "main"):
                raise DeriveError(f"derive hook {name!r}: {path.name} has no {func or 'main'}()")
            ns[name] = getattr(mod, func or "main")()
        finally:
            sys.path.pop(0)
    return ns


def subst(value, ns):
    if isinstance(value, str):
        if "{" not in value:
            return value
        try:
            return eval("f" + json.dumps(value, ensure_ascii=False), dict(ns))  # noqa: S307
        except SyntaxError as exc:
            raise DeriveError(
                f"cannot evaluate {value!r}\n  {exc}\n"
                "  Expressions must use single quotes inside the braces on Python 3.9."
            )
        except Exception as exc:
            raise DeriveError(f"cannot evaluate {value!r}\n  {type(exc).__name__}: {exc}")
    if isinstance(value, list):
        return [subst(v, ns) for v in value]
    if isinstance(value, dict):
        return {k: subst(v, ns) for k, v in value.items()}
    return value


def _lookup_json_path(ns, dotted):
    cur = ns
    for part in str(dotted).split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            raise KeyError(dotted)
    return cur


def _eval_declarative_check(item, ns, base):
    if "sha256_file" in item:
        target = (base / str(item["sha256_file"])).resolve()
        expected = str(item.get("expected", "")).strip().lower()
        if not target.is_file():
            return False, item.get("message") or f"sha256_file missing: {item['sha256_file']}"
        actual = hashlib.sha256(target.read_bytes()).hexdigest().lower()
        return actual == expected, item.get("message") or f"sha256 mismatch on {item['sha256_file']}"
    if "exists" in item:
        target = (base / str(item["exists"])).resolve()
        return target.exists(), item.get("message") or f"required path missing: {item['exists']}"
    if "json_path" in item:
        val = _lookup_json_path(ns, item["json_path"])
        label = item.get("message") or f"json_path check failed: {item['json_path']}"
        if "eq" in item:
            return val == item["eq"], label
        if "gt" in item:
            return val > item["gt"], label
        if "gte" in item:
            return val >= item["gte"], label
        if "lt" in item:
            return val < item["lt"], label
        if "lte" in item:
            return val <= item["lte"], label
        return bool(val), label
    return None, None


def run_checks(checks, ns, permissive=False, base=None):
    warnings = []
    root = base or pathlib.Path.cwd()
    for idx, item in enumerate(checks or []):
        _check_user_path_value(item, f"derive.checks[{idx}]")
        on_fail = "break" if isinstance(item, str) else item.get("on_fail", "break")
        if isinstance(item, dict) and any(k in item for k in ("sha256_file", "exists", "json_path")):
            try:
                ok, text = _eval_declarative_check(item, ns, root)
            except Exception as exc:
                raise DeriveError(f"declarative check[{idx}] failed to run: {type(exc).__name__}: {exc}")
        else:
            expr = item if isinstance(item, str) else item["expr"]
            message = None if isinstance(item, str) else item.get("message")
            try:
                ok = eval(expr, dict(ns))  # noqa: S307
            except Exception as exc:
                raise DeriveError(f"check {expr!r} could not run: {type(exc).__name__}: {exc}")
            text = message or expr
        if ok:
            continue
        if on_fail == "break" and not permissive:
            raise DeriveError(f"CHECK FAILED — {text}\n  Nothing was written.")
        warnings.append(text)
    return warnings


def check_lengths(layout, maxlen, on_fail="warn", permissive=False, frontier_ids=None):
    return _METRICS.check_lengths(
        layout,
        maxlen,
        on_fail=on_fail,
        permissive=permissive,
        frontier_ids=frontier_ids,
        error_cls=DeriveError,
        model_builder=build_graph_model,
    )


def build_v3_page(st, state_name, events_name, n_events, model=None, events_log=None):
    if model is None:
        model = build_graph_model(st)
    return _HTML.build_v3_page(st, state_name, events_name, n_events, model, events_log=events_log)


def digest(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(str(p.name).encode())
        h.update(p.read_bytes() if p.exists() else b"\0")
    return h.hexdigest()


def resolve(base, rel):
    hits = sorted(base.glob(rel))
    return hits if hits else ([base / rel] if (base / rel).exists() else [])


def staleness(nodes, base, prints_path, write):
    prints = {}
    if prints_path.exists():
        try:
            prints = json.loads(prints_path.read_text(encoding="utf-8"))
        except ValueError:
            prints = {}
    n_stale, changed = 0, False
    for nd in nodes:
        out = nd.get("output")
        if not out:
            continue
        op = base / out
        nid = nd.get("id") or nd.get("label")
        if not op.exists():
            nd["status"] = "stale"
            n_stale += 1
            continue
        cur = {"inputs": digest(sum((resolve(base, r) for r in nd.get("inputs") or []), [])),
               "output": digest([op])}
        was = prints.get(nid)
        if was is None or was.get("output") != cur["output"]:
            prints[nid], changed = cur, True
        elif was.get("inputs") != cur["inputs"]:
            nd["status"] = "stale"
            n_stale += 1
    if write and changed:
        prints_path.write_text(json.dumps(prints, indent=1, sort_keys=True) + "\n",
                               encoding="utf-8")
    return n_stale


def read_events(events_path, limit=250):
    if not events_path.exists():
        return []
    recs = []
    for line in events_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            recs.append(json.loads(line))
        except ValueError:
            continue
    return recs[-limit:] if limit and len(recs) > limit else recs


def known_statuses(events_path):
    known = {}
    for rec in read_events(events_path, limit=None):
        if rec.get("node"):
            known[rec["node"]] = rec.get("to")
    return known


def log_transitions(events_path, nodes, actor):
    known = known_statuses(events_path)
    ts = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
    new = []
    for nd in nodes:
        nid = nd.get("id")
        if not nid:
            continue
        was, now = known.get(nid), nd["status"]
        if was == now:
            continue
        new.append({"ts": ts, "node": nid, "from": was, "to": now, "actor": actor,
                    "note": (f"first seen by the renderer at {now}" if nid not in known
                             else f"status moved {was} → {now}")})
    if new:
        with events_path.open("a", encoding="utf-8") as fh:
            for rec in new:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return new


def open_in_browser(path):
    """Open a rendered graph in the default browser."""
    try:
        url = "file://" + urllib.parse.quote(str(path))
        if webbrowser.open(url):
            print(f"  opened in browser: {path.name}")
        else:
            print("  --open: browser could not open URL, so nothing was shown")
    except OSError as exc:
        print(f"  --open: could not open browser ({exc}), so nothing was shown")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("state", help="path to <programme>.state.yaml")
    ap.add_argument("--check", action="store_true",
                    help="validate and report; write nothing. Exits 5 if the render "
                         "would change or a node reads stale")
    ap.add_argument("--frontier", action="store_true",
                    help="inspect unblocked frontier nodes without writing any files")
    ap.add_argument("--json", action="store_true", dest="as_json",
                    help="emit machine-readable JSON (requires --frontier)")
    ap.add_argument("--permissive", action="store_true",
                    help="downgrade breaking checks to warnings, for drafting")
    ap.add_argument("--actor", default="render-graph", help="actor recorded on logged transitions")
    ap.add_argument("--open", action="store_true", dest="open_",
                    help="after rendering, open the page in the default browser. "
                         "Never fatal: headless runs still render")
    args = ap.parse_args(argv)
    if args.as_json and not args.frontier:
        return "--json requires --frontier"
    if args.check and args.open_:
        return "--open cannot be combined with --check: there would be nothing new to show"
    if args.frontier and (args.open_ or args.check):
        return "--frontier cannot be combined with --open or --check"

    state = pathlib.Path(args.state).expanduser().resolve()
    if not state.exists():
        return f"no such state file: {state}"
    stem = (state.name[: -len(".state.yaml")] if state.name.endswith(".state.yaml")
            else state.stem)
    base = state.parent
    out_path = base / f"{stem}.html"
    events_path = base / f"{stem}.events.jsonl"
    prints_path = base / f"{stem}.fingerprints.json"

    st = yaml.safe_load(state.read_text(encoding="utf-8"))
    check_hardcoded_user_paths(st)

    derived, warnings = {}, []
    if st.get("derive"):
        d = st["derive"]
        derived = {"today": datetime.date.today().isoformat()}
        derived.update(load_sources(d.get("sources"), base))
        derived.update(load_hooks(d.get("hooks"), base))
        warnings = run_checks(d.get("checks"), derived, args.permissive, base=base)
        st = {k: v for k, v in st.items() if k != "derive"}
        st = subst(st, derived)

    struct_errors = validate_graph_structure(st)
    if struct_errors:
        joined = "\n  ".join(struct_errors)
        if not args.permissive:
            raise DeriveError(f"GRAPH VALIDATION FAILED:\n  {joined}\n  Nothing was written.")
        warnings.extend(struct_errors)

    m = st["meta"]
    nodes = list(iter_all_nodes(st["layout"]))
    if args.frontier:
        staleness(nodes, base, prints_path, write=False)
        model = build_graph_model(st)
        report = build_frontier_report(st, state, model)
        warn_stream = sys.stderr if args.as_json else sys.stdout
        for w in warnings:
            print(f"  WARNING — {w}", file=warn_stream)
        if args.as_json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(format_frontier_text(report))
        return EXIT_OK

    preview_model = build_graph_model(st)
    frontier_ids = {
        nid for nid, rec in preview_model["nodes"].items() if rec.get("is_frontier")
    }
    warnings += check_lengths(st["layout"], int(m.get("maxlen") or 0),
                              str(m.get("width_check") or "warn").lower(), args.permissive,
                              frontier_ids=frontier_ids)

    n_stale = staleness(nodes, base, prints_path, write=not args.check)

    events = [] if args.check else log_transitions(events_path, nodes, args.actor)
    all_events = read_events(events_path, limit=250)
    n_events = sum(1 for _ in events_path.open()) if events_path.exists() else 0

    model = build_graph_model(st)
    total_stale = max(n_stale, model["counts"].get("stale", 0))
    html = build_v3_page(st, state.name, events_path.name, n_events, model=model, events_log=all_events)

    for w in warnings:
        print(f"  WARNING — {w}")

    if args.check:
        drifted = not out_path.exists() or out_path.read_text(encoding="utf-8") != html
        print(f"check {state.name}: {len(nodes)} nodes, {len(st['layout'])} stages, "
              f"{total_stale} stale, {'render differs' if drifted else 'render current'} "
              f"— nothing written")
        return EXIT_WOULD_CHANGE if (drifted or total_stale) else EXIT_OK

    out_path.write_text(html, encoding="utf-8")
    print(f"rendered {out_path.name}: {len(nodes)} nodes, {len(st['layout'])} stages")
    if total_stale:
        print(f"  {total_stale} node(s) read STALE — inputs changed after the output was built")
    for rec in events:
        print(f"  logged {rec['node']}: {rec['from']} → {rec['to']}")
    if args.open_:
        open_in_browser(out_path)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
