#!/usr/bin/env python3
"""Office document -> Markdown via Microsoft MarkItDown.

Converts .docx, .pptx, .xlsx, .xls, and .msg (and any other format the
installed MarkItDown build supports) to a single clean Markdown file. Unlike
PDF extraction, this is a single-shot CPU-only conversion with no GPU, no RAM
slot lock, and no separate attachments folder.

Usage:
    convert.py <file> [<file> ...] [--out-dir <dir>] [--vault <path>]

  --out-dir   write each <name>.md here (default: alongside the source file)
  --vault     copy each result into <vault>/Clippings/ instead

Requires MarkItDown >= 0.1.6 on PATH:
    uv tool install --python 3.12 'markitdown[docx,pptx,xlsx,xls,outlook]'
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def convert_one(src: Path, out_dir: Path | None, vault: Path | None) -> Path:
    if not src.is_file():
        raise FileNotFoundError(src)

    dest_dir = out_dir or src.parent
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_md = dest_dir / f"{src.stem}.md"

    env = {**os.environ, "PYTHONWARNINGS": "ignore"}
    proc = subprocess.run(
        ["markitdown", str(src), "-o", str(out_md)],
        capture_output=True,
        text=True,
        env=env,
    )
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        raise RuntimeError(f"markitdown failed on {src.name} (exit {proc.returncode})")

    if vault:
        target = vault / "Clippings" / out_md.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(out_md), str(target))
        out_md = target

    return out_md


def main() -> int:
    ap = argparse.ArgumentParser(description="Office docs -> Markdown via MarkItDown")
    ap.add_argument("files", type=Path, nargs="+", help="Office files to convert.")
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Write <name>.md here (default: beside the source).",
    )
    ap.add_argument(
        "--vault",
        type=Path,
        default=None,
        help="Move results into <vault>/Clippings/.",
    )
    args = ap.parse_args()

    if not shutil.which("markitdown"):
        print(
            "error: markitdown not on PATH. Install with: "
            "uv tool install --python 3.12 'markitdown[docx,pptx,xlsx,xls,outlook]'",
            file=sys.stderr,
        )
        return 2

    failures = 0
    for src in args.files:
        try:
            out = convert_one(src, args.out_dir, args.vault)
            print(f"converted: {src.name} -> {out}", flush=True)
        except Exception as exc:
            print(f"FAILED: {src.name}: {exc}", file=sys.stderr)
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
