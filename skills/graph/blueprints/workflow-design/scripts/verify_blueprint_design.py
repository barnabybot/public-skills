#!/usr/bin/env python3
"""Tier 1 + Tier 2 verifier for candidate workflow blueprint design and 5 AI redesign levers."""

import argparse
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
GRAPH_SCRIPTS = HERE.parents[2] / "scripts"
LEVERS = ("add", "remove", "merge", "reorder", "multiply")
VALID_EXECUTORS = {"script", "model", "judge", "human"}
USER_PATH_RE = re.compile(r"(?:/Users/[^/\s]+/|/home/[^/\s]+/|[A-Za-z]:\\Users\\)")


def _load(name):
    path = GRAPH_SCRIPTS / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_wf_design_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv=None):
    ap = argparse.ArgumentParser(description="Verify redesign-brief.md and candidate/blueprint.yaml.")
    ap.add_argument("--brief", required=True, help="Path to redesign-brief.md")
    ap.add_argument("--blueprint", required=True, help="Path to candidate/blueprint.yaml")
    ap.add_argument("--out", default="", help="Optional JSON report path")
    args = ap.parse_args(argv)

    import yaml

    brief_path = pathlib.Path(args.brief).expanduser().resolve()
    bp_path = pathlib.Path(args.blueprint).expanduser().resolve()
    checks = []
    findings = []

    if not brief_path.is_file():
        findings.append(f"Missing redesign brief: {brief_path.name}.")
        checks.append({"tier": "1 · Script (5 Levers)", "state": "fail", "desc": f"Missing {brief_path.name}."})
    else:
        brief_text = brief_path.read_text(encoding="utf-8")
        missing_levers = [lv for lv in LEVERS if not re.search(rf"\b{lv}\b", brief_text, re.IGNORECASE)]
        if missing_levers:
            msg = f"Redesign brief missing AI lever(s): {', '.join(missing_levers)}."
            findings.append(msg)
            checks.append({"tier": "1 · Script (5 Levers)", "state": "fail", "desc": msg})
        else:
            checks.append({"tier": "1 · Script (5 Levers)", "state": "pass", "desc": "All 5 AI redesign levers explicitly assessed."})

    if not bp_path.is_file():
        findings.append(f"Missing candidate blueprint: {bp_path.name}.")
        checks.append({"tier": "2 · Reference (Blueprint)", "state": "fail", "desc": f"Missing {bp_path.name}."})
    else:
        raw_text = bp_path.read_text(encoding="utf-8")
        st = yaml.safe_load(raw_text) or {}
        gm = _load("graph_model")
        dag_errors = gm.validate_graph_structure(st)
        if USER_PATH_RE.search(raw_text):
            dag_errors.append("Hardcoded user home path detected in blueprint.yaml; use relative paths or tokens.")
        nodes = list(gm.iter_all_nodes(st.get("layout")))
        if len(nodes) < 3:
            dag_errors.append(f"Blueprint has only {len(nodes)} node(s); workflows require >= 3 dependent nodes.")
        has_script_verify = False
        has_judge = False
        has_gate = False
        for nd in nodes:
            nid = str(nd.get("id", "?"))
            ex = str(nd.get("executor", "")).strip()
            if ex not in VALID_EXECUTORS:
                dag_errors.append(f"Node {nid!r} missing valid executor ({sorted(VALID_EXECUTORS)}).")
            if str(nd.get("status", "")) == "gate" or ex == "human":
                has_gate = True
            for v in nd.get("verify") or []:
                if isinstance(v, dict):
                    if v.get("kind") in ("script", "reference") and v.get("cmd"):
                        has_script_verify = True
                    if v.get("kind") == "judge" and v.get("rubric"):
                        has_judge = True
            if nd.get("verify") and not int(nd.get("max_retries", 0) or 0):
                dag_errors.append(f"Node {nid!r} declares verify checks without bounded max_retries.")
        if not has_script_verify:
            dag_errors.append("Software-first violation: blueprint must include at least one deterministic script verifier.")
        if not has_judge:
            dag_errors.append("Missing Tier 3 judge check with a rubric.yaml reference.")
        if not has_gate:
            dag_errors.append("Missing explicit human gate node before external/live writes.")

        if dag_errors:
            findings.extend(dag_errors)
            checks.append({
                "tier": "2 · Reference (Blueprint)",
                "state": "fail",
                "desc": f"{len(dag_errors)} blueprint defect(s): {dag_errors[0][:150]}",
            })
        else:
            checks.append({
                "tier": "2 · Reference (Blueprint)",
                "state": "pass",
                "desc": f"{len(nodes)} typed nodes, 0 cycles, software-first checks, judge rubric, and human gate verified.",
            })

    ok = not findings
    report = {"ok": ok, "checks": checks, "findings": findings}
    if args.out:
        out_p = pathlib.Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
