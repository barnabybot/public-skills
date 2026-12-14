#!/usr/bin/env python3
"""First-class CLI for /graph: lint, frontier, claim, complete, decide, replay, portfolio, import-md, render, export-svg."""

import argparse
from contextlib import contextmanager, redirect_stdout
import datetime
import fcntl
import importlib.util
import io
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILLS_SCRIPTS = HERE.parents[2] / "scripts"
_CACHE = {}
RULING_TO_STATUS = {"approve": "done", "hold": "block", "rework": "fail"}


def _yaml():
    if "yaml" not in _CACHE:
        try:
            import yaml as _ym
        except ImportError:                                  # pragma: no cover
            sys.exit("b graph needs PyYAML. Run python3 -m pip install --user pyyaml and retry.")
        _CACHE["yaml"] = _ym
    return _CACHE["yaml"]


def _load(name, filename=None):
    if name not in _CACHE:
        path = HERE / (filename or f"{name}.py")
        spec = importlib.util.spec_from_file_location(f"_b_graph_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _CACHE[name] = mod
    return _CACHE[name]


def _rg():
    return _load("render_graph", "render-graph.py")


def _model():
    return _load("graph_model")


def _portfolio():
    return _load("graph_portfolio")


def _workflow():
    return _load("graph_workflow")


def _pele():
    return _load("graph_pele")


def cmd_export_svg(args):
    return _pele().run_export_svg(args, _yaml, _model, _rg)


def _default_portfolio_roots():
    vaults = os.environ.get("VAULTS_ROOT")
    vault_root = pathlib.Path(vaults).expanduser() if vaults else (pathlib.Path.home() / "vaults")
    return [str(vault_root), str(pathlib.Path.home() / "Repos")]


@contextmanager
def _state_lock(state_path):
    lock_path = state_path.parent / f".{state_path.name}.lock"
    with lock_path.open("a+", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def _find_node(st, node_id):
    for nd in _model().iter_all_nodes(st.get("layout")):
        if str(nd.get("id", "")) == node_id:
            return nd
    return None


def _stem_paths(state_path):
    stem = (
        state_path.name[: -len(".state.yaml")]
        if state_path.name.endswith(".state.yaml")
        else state_path.stem
    )
    base = state_path.parent
    return base / f"{stem}.html", base / f"{stem}.events.jsonl", base / f"{stem}.fingerprints.json"


def _append_event(events_path, record):
    with events_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _mutate_state(state_path, mutator, actor, dry_run=False):
    ym = _yaml()
    state_path = pathlib.Path(state_path).expanduser().resolve()
    if not state_path.is_file():
        raise SystemExit(f"b graph: state file not found: {state_path}. Pass a valid .state.yaml path.")
    with _state_lock(state_path):
        st = ym.safe_load(state_path.read_text(encoding="utf-8"))
        result, event = mutator(st)
        if dry_run:
            return {**result, "dry_run": True}
        state_path.write_text(
            ym.safe_dump(st, sort_keys=False, allow_unicode=True, width=120),
            encoding="utf-8",
        )
        _, events_path, _ = _stem_paths(state_path)
        if event:
            _append_event(events_path, event)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = _rg().main([str(state_path), "--actor", actor])
        if rc != 0:
            detail = buf.getvalue().strip()
            if detail:
                print(f"b graph render failed after state write: {detail}. Run b graph lint to inspect.", file=sys.stderr)
            raise SystemExit(rc)
        return {**result, "dry_run": False}


def cmd_render(args):
    argv = [args.state, "--actor", args.actor]
    if args.open_:
        argv.append("--open")
    if args.permissive:
        argv.append("--permissive")
    return _rg().main(argv)


def cmd_check(args):
    argv = [args.state, "--check"]
    if args.permissive:
        argv.append("--permissive")
    return _rg().main(argv)


def cmd_lint(args):
    ym = _yaml()
    state_path = pathlib.Path(args.state).expanduser().resolve()
    if not state_path.is_file():
        print(f"b graph lint: state file not found: {state_path}. Pass an existing .state.yaml path.", file=sys.stderr)
        return 1
    st = ym.safe_load(state_path.read_text(encoding="utf-8"))
    errors = []
    try:
        _rg().check_hardcoded_user_paths(st)
    except SystemExit as exc:
        errors.append(str(exc))
    errors.extend(_model().validate_graph_structure(st))
    payload = {"state_file": str(state_path), "ok": not errors, "errors": errors}
    if args.as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    elif errors:
        joined = "; ".join(errors)
        print(f"b graph lint FAILED ({len(errors)} error(s)) on {state_path.name}: {joined}. Fix and rerun b graph lint.", file=sys.stderr)
    else:
        print(f"lint ok: {state_path.name} (0 structural errors)")
    return 0 if not errors else 1


def cmd_frontier(args):
    argv = [args.state, "--frontier"]
    if args.as_json:
        argv.append("--json")
    return _rg().main(argv)


def cmd_claim(args):
    model = _model()

    def _do(st):
        nd = _find_node(st, args.node_id)
        if nd is None:
            raise SystemExit(f"b graph claim: node {args.node_id!r} not found. Check node IDs with b graph frontier.")
        touches = model.normalize_touches(nd.get("touches"))
        for other in model.iter_all_nodes(st.get("layout")):
            oid = str(other.get("id", ""))
            if oid == args.node_id or str(other.get("status", "")) != "running":
                continue
            other_touches = model.normalize_touches(other.get("touches"))
            clashes = [p1 for p1 in touches for p2 in other_touches if model.paths_overlap(p1, p2)]
            if clashes:
                raise SystemExit(
                    f"b graph claim: touch-lock collision with running node {oid!r} on {', '.join(clashes)}. Wait for {oid} to complete."
                )
        prev = str(nd.get("status", "queue"))
        ts = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
        nd["status"] = "running"
        lease = {"worker": args.worker, "started_at": ts, "ttl_min": args.ttl}
        if args.worktree:
            lease["worktree"] = args.worktree
        nd["lease"] = lease
        ev = {
            "ts": ts,
            "node": args.node_id,
            "from": prev,
            "to": "running",
            "actor": args.actor,
            "note": f"claimed by {args.worker}",
            "lease": lease,
        }
        return {"node": args.node_id, "from": prev, "to": "running", "lease": lease}, ev

    res = _mutate_state(args.state, _do, actor=args.actor, dry_run=args.dry_run)
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        prefix = "[dry-run] " if res["dry_run"] else ""
        print(f"{prefix}claimed {res['node']}: {res['from']} -> running ({args.worker})")
    return 0


def cmd_complete(args):
    def _do(st):
        nd = _find_node(st, args.node_id)
        if nd is None:
            raise SystemExit(f"b graph complete: node {args.node_id!r} not found. Check node IDs with b graph frontier.")
        prev = str(nd.get("status", "queue"))
        ts = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
        nd["status"] = "done"
        nd.pop("lease", None)
        ev = {
            "ts": ts,
            "node": args.node_id,
            "from": prev,
            "to": "done",
            "actor": args.actor,
            "note": args.note or f"completed {prev} -> done",
        }
        return {"node": args.node_id, "from": prev, "to": "done"}, ev

    res = _mutate_state(args.state, _do, actor=args.actor, dry_run=args.dry_run)
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        prefix = "[dry-run] " if res["dry_run"] else ""
        print(f"{prefix}completed {res['node']}: {res['from']} -> done")
    return 0


def cmd_decide(args):
    target_status = RULING_TO_STATUS[args.ruling]

    def _do(st):
        nd = _find_node(st, args.node_id)
        if nd is None:
            raise SystemExit(f"b graph decide: node {args.node_id!r} not found. Check gate IDs with b graph frontier.")
        prev = str(nd.get("status", "gate"))
        ts = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
        nd["status"] = target_status
        nd.pop("lease", None)
        if args.note:
            nd["decision_note"] = args.note
        ev = {
            "ts": ts,
            "node": args.node_id,
            "from": prev,
            "to": target_status,
            "actor": args.actor,
            "ruling": args.ruling,
            "note": args.note or f"gate ruling: {args.ruling}",
        }
        return {"node": args.node_id, "ruling": args.ruling, "from": prev, "to": target_status, "note": args.note}, ev

    res = _mutate_state(args.state, _do, actor=args.actor, dry_run=args.dry_run)
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        prefix = "[dry-run] " if res["dry_run"] else ""
        print(f"{prefix}decided {res['node']}: {res['ruling']} ({res['from']} -> {res['to']})")
    return 0


def cmd_replay(args):
    state_path = pathlib.Path(args.state).expanduser().resolve()
    _, events_path, _ = _stem_paths(state_path)
    events = _rg().read_events(events_path, limit=args.limit)
    if args.as_json:
        print(json.dumps({"events_file": str(events_path), "count": len(events), "events": events}, indent=2, ensure_ascii=False))
        return 0
    if not events:
        print(f"no events logged in {events_path}")
        return 0
    for ev in events:
        print(f"{ev.get('ts', '')}  {ev.get('node', '?'):<24}  {str(ev.get('from')):>7} -> {str(ev.get('to')):<8}  [{ev.get('actor', '')}]  {ev.get('note', '')}")
    return 0


def cmd_portfolio(args):
    return _portfolio().run_portfolio(args, _yaml(), _model(), _rg(), _stem_paths, _default_portfolio_roots)


def cmd_import_md(args):
    return _portfolio().run_import_md(args, _yaml)


def cmd_workflow(args):
    wf = _workflow()
    act = args.wf_verb
    if act == "list":
        items = wf.list_blueprints(args.blueprints_dir or None)
        if args.as_json:
            print(json.dumps({"blueprints": items}, indent=2, ensure_ascii=False))
        else:
            for item in items:
                print(f"{item['name']} (v{item['version']}): {item['title']}")
        return 0
    if act == "init":
        def _quiet_render(argv):
            buf = io.StringIO()
            with redirect_stdout(buf):
                return _rg().main(argv)

        res = wf.init_workflow(
            args.blueprint,
            args.run_dir,
            args.input_file,
            title=args.title or None,
            variant=args.variant,
            vault=args.vault,
            meeting_date=args.date or None,
            actor=args.actor,
            blueprints_dir=args.blueprints_dir or None,
            render_fn=_quiet_render,
        )
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"initialised {res['blueprint']} run: {res['state_file']} ({res['html_file']})")
        return 0
    if act == "verify":
        res = wf.verify_node(
            args.state,
            args.node_id,
            _mutate_state,
            _find_node,
            actor=args.actor,
            dry_run=args.dry_run,
        )
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"verify {res['node']}: {res.get('outcome', 'dry-run')} ({res.get('from', '')} -> {res.get('to', '')})")
        return 0 if res.get("ok", False) else 1
    if act == "judge-packet":
        res = wf.build_judge_packet(args.state, args.node_id, _find_node)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if act == "record-judge":
        res = wf.record_judge_verdict(
            args.state,
            args.node_id,
            args.verdict,
            _mutate_state,
            _find_node,
            actor=args.actor,
        )
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"judge {res['node']}: {res['outcome']} ({res['from']} -> {res['to']})")
        return 0 if res["outcome"] == "pass" else 1
    raise SystemExit(f"b graph workflow: unknown action {act!r}.")


def build_parser():
    ap = argparse.ArgumentParser(prog="b graph", description=__doc__)
    sub = ap.add_subparsers(dest="verb", required=True)

    p_ren = sub.add_parser("render", help="Render <programme>.state.yaml to HTML and log transitions.")
    p_ren.add_argument("state", help="Path to .state.yaml")
    p_ren.add_argument("--actor", default="b-graph")
    p_ren.add_argument("--open", action="store_true", dest="open_")
    p_ren.add_argument("--permissive", action="store_true")
    p_ren.set_defaults(func=cmd_render)

    p_chk = sub.add_parser("check", help="Validate state, staleness, and render freshness without writing.")
    p_chk.add_argument("state", help="Path to .state.yaml")
    p_chk.add_argument("--permissive", action="store_true")
    p_chk.set_defaults(func=cmd_check)

    p_lnt = sub.add_parser("lint", help="Validate DAG cycles, dangling deps, duplicate IDs, and paths.")
    p_lnt.add_argument("state", help="Path to .state.yaml")
    p_lnt.add_argument("--json", action="store_true", dest="as_json")
    p_lnt.set_defaults(func=cmd_lint)

    p_fr = sub.add_parser("frontier", help="Inspect unblocked actionable nodes, human gates, and wave plan.")
    p_fr.add_argument("state", help="Path to .state.yaml")
    p_fr.add_argument("--json", action="store_true", dest="as_json")
    p_fr.set_defaults(func=cmd_frontier)

    p_cl = sub.add_parser("claim", help="Atomically claim a node as running with a worker lease.")
    p_cl.add_argument("state", help="Path to .state.yaml")
    p_cl.add_argument("node_id", help="Node ID to claim")
    p_cl.add_argument("--worker", required=True, help="Worker model or seat identifier")
    p_cl.add_argument("--worktree", default="", help="Optional worktree path")
    p_cl.add_argument("--ttl", type=int, default=60, help="Lease TTL in minutes")
    p_cl.add_argument("--actor", default="b-graph")
    p_cl.add_argument("--dry-run", action="store_true")
    p_cl.add_argument("--json", action="store_true", dest="as_json")
    p_cl.set_defaults(func=cmd_claim)

    p_cp = sub.add_parser("complete", help="Atomically mark a node done and release its lease.")
    p_cp.add_argument("state", help="Path to .state.yaml")
    p_cp.add_argument("node_id", help="Node ID to mark done")
    p_cp.add_argument("--actor", default="b-graph")
    p_cp.add_argument("--note", default="")
    p_cp.add_argument("--dry-run", action="store_true")
    p_cp.add_argument("--json", action="store_true", dest="as_json")
    p_cp.set_defaults(func=cmd_complete)

    p_dc = sub.add_parser("decide", help="Atomically record a human gate ruling (approve, hold, rework).")
    p_dc.add_argument("state", help="Path to .state.yaml")
    p_dc.add_argument("node_id", help="Gate node ID")
    p_dc.add_argument("--ruling", required=True, choices=sorted(RULING_TO_STATUS))
    p_dc.add_argument("--actor", default="owner")
    p_dc.add_argument("--note", default="")
    p_dc.add_argument("--dry-run", action="store_true")
    p_dc.add_argument("--json", action="store_true", dest="as_json")
    p_dc.set_defaults(func=cmd_decide)

    p_rp = sub.add_parser("replay", help="Show logged status transitions from .events.jsonl.")
    p_rp.add_argument("state", help="Path to .state.yaml")
    p_rp.add_argument("--limit", type=int, default=50)
    p_rp.add_argument("--json", action="store_true", dest="as_json")
    p_rp.set_defaults(func=cmd_replay)

    p_pf = sub.add_parser("portfolio", help="Roll up open gates, stale hashes, and running nodes across graphs.")
    p_pf.add_argument("--roots", nargs="*", help="Directories to scan for .state.yaml files")
    p_pf.add_argument("--html", default="", help="Optional path to write standalone portfolio HTML")
    p_pf.add_argument("--all", action="store_true", dest="include_all", help="Include templates, fixtures, and older dated snapshots")
    p_pf.add_argument("--include-done", action="store_true", dest="include_done", help="Keep completed graphs in active list")
    p_pf.add_argument("--json", action="store_true", dest="as_json")
    p_pf.set_defaults(func=cmd_portfolio)

    p_im = sub.add_parser("import-md", help="Project a Markdown action tracker table into a .state.yaml graph.")
    p_im.add_argument("markdown", help="Path to Markdown tracker file")
    p_im.add_argument("--title", default="")
    p_im.add_argument("--out", default="", help="Optional output .state.yaml path")
    p_im.add_argument("--json", action="store_true", dest="as_json")
    p_im.set_defaults(func=cmd_import_md)

    p_wf = sub.add_parser("workflow", help="Manage executable workflow blueprints, runs, and 3-tier verification.")
    wf_sub = p_wf.add_subparsers(dest="wf_verb", required=True)

    p_wfl = wf_sub.add_parser("list", help="List reusable workflow blueprints.")
    p_wfl.add_argument("--blueprints-dir", default="")
    p_wfl.add_argument("--json", action="store_true", dest="as_json")
    p_wfl.set_defaults(func=cmd_workflow)

    p_wfi = wf_sub.add_parser("init", help="Initialise a blueprint run folder and Studio HTML.")
    p_wfi.add_argument("blueprint", help="Blueprint name or blueprint.yaml path")
    p_wfi.add_argument("--run-dir", required=True, help="Output run folder")
    p_wfi.add_argument("--input", dest="input_file", default="", help="Raw input file")
    p_wfi.add_argument("--title", default="")
    p_wfi.add_argument("--date", default="", help="Date (YYYY-MM-DD)")
    p_wfi.add_argument("--variant", default="standard")
    p_wfi.add_argument("--vault", default="")
    p_wfi.add_argument("--actor", default="b-graph")
    p_wfi.add_argument("--blueprints-dir", default="")
    p_wfi.add_argument("--json", action="store_true", dest="as_json")
    p_wfi.set_defaults(func=cmd_workflow)

    p_wfv = wf_sub.add_parser("verify", help="Run Tier 1/2 script and reference checks with bounded retries.")
    p_wfv.add_argument("state", help="Path to run.state.yaml")
    p_wfv.add_argument("node_id", help="Node ID to verify")
    p_wfv.add_argument("--actor", default="b-graph")
    p_wfv.add_argument("--dry-run", action="store_true")
    p_wfv.add_argument("--json", action="store_true", dest="as_json")
    p_wfv.set_defaults(func=cmd_workflow)

    p_wfj = wf_sub.add_parser("judge-packet", help="Emit a Tier 3 cross-family judge evaluation packet as JSON.")
    p_wfj.add_argument("state", help="Path to run.state.yaml")
    p_wfj.add_argument("node_id", help="Judge node ID")
    p_wfj.add_argument("--json", action="store_true", dest="as_json")
    p_wfj.set_defaults(func=cmd_workflow)

    p_wfr = wf_sub.add_parser("record-judge", help="Validate and record a Tier 3 cross-family judge JSON verdict.")
    p_wfr.add_argument("state", help="Path to run.state.yaml")
    p_wfr.add_argument("node_id", help="Judge node ID")
    p_wfr.add_argument("--verdict", required=True, help="Path to judge verdict JSON file")
    p_wfr.add_argument("--actor", default="judge")
    p_wfr.add_argument("--json", action="store_true", dest="as_json")
    p_wfr.set_defaults(func=cmd_workflow)

    _pele().register_export_svg_parser(sub, cmd_export_svg)

    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
