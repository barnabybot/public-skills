#!/usr/bin/env python3
"""Tier 1 verifier for candidate blueprint scripts (--help + py_compile) and rubric.yaml schema."""

import argparse
import json
import pathlib
import py_compile
import re
import subprocess
import sys

REQUIRED_BUCKETS = {
    "none",
    "instructions",
    "model_behaviour",
    "input_properties",
    "missing_information",
    "step_handoffs",
}
SCRIPT_REF_RE = re.compile(r"\{blueprint_dir\}/([^\s'\"]+\.py)")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Verify candidate scripts compile + pass --help and rubric.yaml is valid.")
    ap.add_argument("--blueprint", required=True, help="Path to candidate/blueprint.yaml")
    ap.add_argument("--rubric", required=True, help="Path to candidate/rubric.yaml")
    ap.add_argument("--out", default="", help="Optional JSON report path")
    args = ap.parse_args(argv)

    import yaml

    bp_path = pathlib.Path(args.blueprint).expanduser().resolve()
    rubric_path = pathlib.Path(args.rubric).expanduser().resolve()
    checks = []
    findings = []

    if not bp_path.is_file():
        findings.append(f"Blueprint not found: {bp_path}")
        checks.append({"tier": "1 · Script (Scripts)", "state": "fail", "desc": "Missing candidate blueprint."})
    else:
        raw = bp_path.read_text(encoding="utf-8")
        refs = sorted(set(SCRIPT_REF_RE.findall(raw)))
        script_errs = []
        for rel in refs:
            sp = (bp_path.parent / rel).resolve()
            if not sp.is_file():
                script_errs.append(f"Referenced script missing: {rel}")
                continue
            try:
                py_compile.compile(str(sp), doraise=True)
            except py_compile.PyCompileError as exc:
                script_errs.append(f"Syntax error in {rel}: {exc.msg}")
                continue
            proc = subprocess.run([sys.executable, str(sp), "--help"], capture_output=True, text=True)
            if proc.returncode != 0:
                script_errs.append(f"{rel} --help exited {proc.returncode}")
        if not refs:
            script_errs.append("No {blueprint_dir}/scripts/*.py references found in candidate blueprint.")
        if script_errs:
            findings.extend(script_errs)
            checks.append({"tier": "1 · Script (Scripts)", "state": "fail", "desc": script_errs[0][:160]})
        else:
            checks.append({
                "tier": "1 · Script (Scripts)",
                "state": "pass",
                "desc": f"{len(refs)} script(s) compiled cleanly and passed --help.",
            })

    if not rubric_path.is_file():
        findings.append(f"Rubric file not found: {rubric_path}")
        checks.append({"tier": "2 · Reference (Rubric)", "state": "fail", "desc": "Missing rubric.yaml."})
    else:
        rub = yaml.safe_load(rubric_path.read_text(encoding="utf-8")) or {}
        rub_errs = []
        if not isinstance(rub.get("binary_checks"), list) or not rub["binary_checks"]:
            rub_errs.append("rubric.yaml requires a non-empty binary_checks list.")
        if not isinstance(rub.get("rubric_1_to_5"), list) or not rub["rubric_1_to_5"]:
            rub_errs.append("rubric.yaml requires a non-empty rubric_1_to_5 list.")
        buckets = set(rub.get("hill_climbing_buckets") or [])
        missing_b = sorted(REQUIRED_BUCKETS - buckets)
        if missing_b:
            rub_errs.append(f"rubric.yaml missing hill_climbing_buckets: {', '.join(missing_b)}.")
        if rub_errs:
            findings.extend(rub_errs)
            checks.append({"tier": "2 · Reference (Rubric)", "state": "fail", "desc": rub_errs[0][:160]})
        else:
            checks.append({
                "tier": "2 · Reference (Rubric)",
                "state": "pass",
                "desc": f"rubric.yaml valid ({len(rub['binary_checks'])} binary checks, {len(rub['rubric_1_to_5'])} 1-5 criteria, 6 buckets).",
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
