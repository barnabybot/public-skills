#!/usr/bin/env python3
"""Tier 1 verifier for workflow-design conventions.md."""

import argparse
import json
import pathlib
import re
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(description="Verify conventions.md extracted from golden deliverables.")
    ap.add_argument("--conventions", required=True, help="Path to conventions.md")
    ap.add_argument("--out", default="", help="Optional JSON report output path")
    args = ap.parse_args(argv)

    path = pathlib.Path(args.conventions).expanduser().resolve()
    if not path.is_file():
        report = {
            "ok": False,
            "checks": [{"tier": "1 · Script (Conventions)", "state": "fail", "desc": f"Missing {path.name}."}],
            "findings": [f"conventions file not found: {path}"],
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 1

    text = path.read_text(encoding="utf-8")
    findings = []
    if len(text.split()) < 60:
        findings.append("conventions.md is too brief (< 60 words); extract concrete rules from golden deliverables.")
    if "\u2014" in text:
        findings.append("Em dash detected in conventions.md; follow house prose rules.")
    golden_refs = re.findall(r"(?i)(?:golden|reference|example|sample)\s*(?:#?\d+|[:\-])", text)
    if len(golden_refs) < 2:
        findings.append("Cite at least 2 concrete golden reference deliverables in conventions.md.")
    if not re.search(r"(?im)^##\s+", text):
        findings.append("Structure conventions.md with explicit H2 sections (e.g. Golden Sources, Invariants, Failure Modes).")

    ok = not findings
    checks = [{
        "tier": "1 · Script (Conventions)",
        "state": "pass" if ok else "fail",
        "desc": (
            f"conventions.md verified ({len(text.split())} words, {len(golden_refs)} golden ref(s), 0 em dashes)."
            if ok
            else "; ".join(findings[:2])
        ),
    }]
    report = {"ok": ok, "checks": checks, "findings": findings}
    if args.out:
        out_p = pathlib.Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
