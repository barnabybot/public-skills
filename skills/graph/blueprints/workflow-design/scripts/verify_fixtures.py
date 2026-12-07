#!/usr/bin/env python3
"""Tier 1 fixture proof runner: smoke-instantiates candidate blueprint, renders Studio HTML, and runs fixture tests."""

import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
B_GRAPH = HERE.parents[2] / "scripts" / "b_graph.py"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Prove candidate blueprint instantiates, renders, and passes fixture tests.")
    ap.add_argument("--blueprint", required=True, help="Path to candidate/blueprint.yaml")
    ap.add_argument("--tests", default="", help="Optional path to unittest/pytest file proving pass/retry/escalate")
    ap.add_argument("--out", default="", help="Optional JSON report path")
    args = ap.parse_args(argv)

    bp_path = pathlib.Path(args.blueprint).expanduser().resolve()
    checks = []
    findings = []

    if not bp_path.is_file():
        findings.append(f"Blueprint not found: {bp_path}")
        checks.append({"tier": "1 · Script (Init & Render)", "state": "fail", "desc": "Missing candidate blueprint."})
    else:
        with tempfile.TemporaryDirectory() as td:
            td_path = pathlib.Path(td)
            dummy_in = td_path / "synthetic-input.txt"
            dummy_in.write_text("Synthetic fixture input for blueprint smoke init.\n", encoding="utf-8")
            run_dir = td_path / "smoke-run"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(B_GRAPH),
                    "workflow",
                    "init",
                    str(bp_path),
                    "--run-dir",
                    str(run_dir),
                    "--input",
                    str(dummy_in),
                    "--title",
                    "Blueprint Smoke Init",
                    "--json",
                ],
                capture_output=True,
                text=True,
            )
            html_file = run_dir / "run.html"
            if proc.returncode != 0 or not html_file.is_file():
                err = (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()[:180]
                findings.append(f"Smoke init/render failed: {err}")
                checks.append({"tier": "1 · Script (Init & Render)", "state": "fail", "desc": err})
            else:
                checks.append({
                    "tier": "1 · Script (Init & Render)",
                    "state": "pass",
                    "desc": f"Instantiated {bp_path.parent.name} and rendered Studio HTML ({html_file.stat().st_size} bytes).",
                })

    if args.tests:
        test_path = pathlib.Path(args.tests).expanduser().resolve()
        if not test_path.is_file():
            findings.append(f"Fixture test file not found: {test_path}")
            checks.append({"tier": "1 · Script (Fixture Tests)", "state": "fail", "desc": f"Missing {test_path.name}."})
        else:
            proc_t = subprocess.run([sys.executable, "-m", "unittest", str(test_path)], capture_output=True, text=True)
            if proc_t.returncode != 0:
                err = (proc_t.stderr or proc_t.stdout or f"exit {proc_t.returncode}").strip().splitlines()[-1][:180]
                findings.append(f"Fixture tests failed: {err}")
                checks.append({"tier": "1 · Script (Fixture Tests)", "state": "fail", "desc": err})
            else:
                checks.append({
                    "tier": "1 · Script (Fixture Tests)",
                    "state": "pass",
                    "desc": f"{test_path.name} passed synthetic pass/fail fixture verification.",
                })

    ok = not findings
    report = {"ok": ok, "blueprint": str(bp_path), "checks": checks, "findings": findings}
    if args.out:
        out_p = pathlib.Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
