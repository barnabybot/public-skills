#!/usr/bin/env python3
"""End-to-end PDF -> Markdown pipeline via Marker (Surya) and optional Ollama.

Pipeline:
  1. Run `marker_single` on the PDF (Surya models, local, zero LLM tokens).
  2. Optionally caption extracted images with qwen3-vl:4b via local Ollama.
  3. Rename captioned images to descriptive kebab-case slugs.
  4. Rewrite image references in the Markdown to match renamed files.
  5. Optionally inject caption descriptions as alt-text.
  6. Optionally copy the Markdown and attachments into a Markdown vault.

Usage:
    extract.py <pdf_path> [--out-dir <dir>] [--vault <path>] [--quality]
                          [--caption] [--alt-text] [--model qwen3-vl:4b]

If --vault is given, the .md lands at <vault>/Clippings/Books/<name>.md and the
images at <vault>/Attachments/<name>/<slug>.jpeg.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
CAPTION_SCRIPT = SCRIPT_DIR / "caption-images.py"
LOCK_DIR = Path(os.environ.get("INGEST_PDF2MD_LOCK_DIR", "/tmp/ingest-pdf2md-marker"))


def total_ram_gb() -> float:
    """Return host memory in GiB, best effort."""
    try:
        out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()
        return int(out) / (1024 ** 3)
    except Exception:
        pass

    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) / (1024 ** 2)

    return 16.0


def default_marker_slots(ram_gb: float) -> int:
    """Conservative default based on observed Marker memory use."""
    if ram_gb < 24:
        return 1
    if ram_gb < 48:
        return 2
    return 4


@contextlib.contextmanager
def marker_slot(max_concurrent: int | None = None):
    """Hold one host-wide Marker slot for the duration of marker_single."""
    ram_gb = total_ram_gb()
    slots = max_concurrent or default_marker_slots(ram_gb)
    slots = max(1, slots)
    LOCK_DIR.mkdir(parents=True, exist_ok=True)

    held = None
    held_path = None
    for idx in range(slots):
        path = LOCK_DIR / f"slot-{idx}.lock"
        fh = path.open("w", encoding="utf-8")
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            fh.close()
            continue
        held = fh
        held_path = path
        break

    if held is None:
        sys.exit(
            "marker concurrency limit reached: "
            f"{slots} active slot(s) allowed on this {ram_gb:.1f} GiB host. "
            "Run this PDF after another conversion finishes, or pass "
            "--max-concurrent only if you have checked memory headroom."
        )

    try:
        held.write(f"pid={os.getpid()} ram_gb={ram_gb:.1f} slots={slots}\n")
        held.flush()
        print(
            f"      marker slot: {held_path.name} "
            f"({slots} allowed on {ram_gb:.1f} GiB RAM)",
            flush=True,
        )
        yield
    finally:
        fcntl.flock(held, fcntl.LOCK_UN)
        held.close()


def run_marker(
    pdf: Path,
    out_dir: Path,
    quality: bool = False,
    quality_model: str = "qwen3.5:9b",
    max_concurrent: int | None = None,
) -> Path:
    """Run marker_single and return the path to the produced Markdown."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["marker_single", str(pdf), "--output_dir", str(out_dir)]
    if quality:
        cmd += [
            "--use_llm",
            "--llm_service", "marker.services.ollama.OllamaService",
            "--ollama_model", quality_model,
            "--ollama_base_url", "http://localhost:11434",
        ]
    print(f"[1/n] marker_single ({'quality+LLM' if quality else 'fast'}) -> {out_dir}", flush=True)
    t0 = time.time()
    with marker_slot(max_concurrent=max_concurrent):
        subprocess.run(cmd, check=True)
    print(f"      marker done in {time.time() - t0:.0f}s", flush=True)

    stem = pdf.stem
    md = out_dir / stem / f"{stem}.md"
    if not md.exists():
        sys.exit(f"expected marker output not found: {md}")
    return md


def caption_dir(image_dir: Path, model: str) -> dict[str, dict]:
    """Run caption-images.py on a directory and return the captions map."""
    print(f"[2/4] captioning images with {model}", flush=True)
    t0 = time.time()
    r = subprocess.run(
        [sys.executable, str(CAPTION_SCRIPT), str(image_dir), "--model", model, "--json-only"],
        capture_output=True,
        text=True,
        check=True,
    )
    print(f"      captions done in {time.time() - t0:.0f}s", flush=True)
    data = json.loads(r.stdout)
    return data.get("captions", {})


def rename_and_rewrite(
    md_path: Path,
    captions: dict[str, dict],
    alt_text: bool = False,
) -> tuple[int, int]:
    """Rename image files in the same directory and rewrite Markdown references."""
    print("[3/4] renaming images + rewriting markdown refs", flush=True)
    img_dir = md_path.parent
    md = md_path.read_text(encoding="utf-8")
    renamed = 0
    rewrote = 0
    for original, cap in captions.items():
        if "error" in cap:
            continue
        old_path = img_dir / original
        if not old_path.exists():
            continue
        suffix = old_path.suffix
        new_name = f"{cap['slug']}{suffix}"
        new_path = img_dir / new_name
        if new_path.exists() and new_path != old_path:
            new_path = img_dir / f"{cap['slug']}-{old_path.stem}{suffix}"
            new_name = new_path.name
        old_path.rename(new_path)
        renamed += 1

        old_ref = re.escape(f"![]({original})")
        alt = cap.get("description", "") if alt_text else ""
        new_ref = f"![{alt}]({new_name})"
        new_md, n = re.subn(old_ref, lambda _: new_ref, md)
        if n:
            rewrote += n
            md = new_md
    md_path.write_text(md, encoding="utf-8")
    print(f"      renamed {renamed} files, rewrote {rewrote} refs", flush=True)
    return renamed, rewrote


def file_into_vault(md_path: Path, vault: Path, note_name: str | None = None) -> None:
    """Copy Markdown and images into a Markdown vault."""
    print(f"[4/4] filing into vault {vault}", flush=True)
    note_name = note_name or md_path.stem
    target_md = vault / "Clippings" / "Books" / f"{note_name}.md"
    target_img_dir = vault / "Attachments" / note_name
    target_md.parent.mkdir(parents=True, exist_ok=True)
    target_img_dir.mkdir(parents=True, exist_ok=True)

    md = md_path.read_text(encoding="utf-8")
    src_dir = md_path.parent
    for img in src_dir.iterdir():
        if img.suffix.lower() in (".jpeg", ".jpg", ".png", ".webp") and img.is_file():
            shutil.copy2(img, target_img_dir / img.name)
            old_ref_pat = re.escape(f"]({img.name})")
            new_ref = f"](Attachments/{note_name}/{img.name})"
            md = re.sub(old_ref_pat, new_ref, md)
    target_md.write_text(md, encoding="utf-8")
    print(f"      filed: {target_md}", flush=True)
    print(f"               + {len(list(target_img_dir.iterdir()))} attachments", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pdf", type=Path, help="Path to the PDF file to convert.")
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Working output directory (default: ./<pdfstem>-out).",
    )
    ap.add_argument(
        "--vault",
        type=Path,
        default=None,
        help="Vault root; if given, copies result into <vault>/Clippings/Books/.",
    )
    ap.add_argument(
        "--quality",
        action="store_true",
        help="Enable Marker --use_llm with local Ollama (~2x slower).",
    )
    ap.add_argument(
        "--quality-model",
        default="qwen3.5:9b",
        help="Ollama model used for --quality refinement.",
    )
    ap.add_argument(
        "--caption",
        action="store_true",
        help="Caption and rename extracted images via local Ollama vision model.",
    )
    ap.add_argument(
        "--alt-text",
        action="store_true",
        help="Inject caption descriptions into image alt-text (--caption only).",
    )
    ap.add_argument(
        "--model",
        default="qwen3-vl:4b",
        help="Ollama vision model for captioning (--caption only).",
    )
    ap.add_argument(
        "--max-concurrent",
        type=int,
        default=None,
        help="Override host-wide marker slots (default: 1 <24 GiB, 2 <48 GiB, 4 otherwise).",
    )
    args = ap.parse_args()

    if not args.pdf.is_file():
        print(f"error: not a file: {args.pdf}", file=sys.stderr)
        return 2

    if not shutil.which("marker_single"):
        print(
            "error: marker_single not on PATH. Install with: uv tool install --python 3.12 marker-pdf",
            file=sys.stderr,
        )
        return 2

    out_dir = args.out_dir or Path.cwd() / f"{args.pdf.stem}-out"

    t_total = time.time()
    md_path = run_marker(
        args.pdf,
        out_dir,
        quality=args.quality,
        quality_model=args.quality_model,
        max_concurrent=args.max_concurrent,
    )

    if args.caption:
        img_dir = md_path.parent
        captions = caption_dir(img_dir, args.model)
        (img_dir / "captions.json").write_text(json.dumps(captions, indent=2), encoding="utf-8")
        rename_and_rewrite(md_path, captions, alt_text=args.alt_text)

    if args.vault:
        file_into_vault(md_path, args.vault, note_name=args.pdf.stem)

    print(f"\nDONE in {time.time() - t_total:.0f}s")
    print(f"  markdown: {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
