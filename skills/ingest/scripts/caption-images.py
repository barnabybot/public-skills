#!/usr/bin/env python3
"""Caption a directory of images with local qwen3-vl via Ollama.

Outputs a JSON map keyed by original filename:
    {"_page_3_Picture_0.jpeg": {"description": "...", "slug": "..."}}

Usage:
    caption-images.py <image_dir> [--model qwen3-vl:4b] [--out captions.json]
    caption-images.py <image_dir> --json-only

Requires Ollama on http://localhost:11434 with the chosen model pulled.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/chat"

PROMPT = (
    "Caption this minimalist black-and-white diagram. "
    "Describe ONLY the shapes, symbols, and arrangement you can literally see. "
    "Do NOT interpret meaning unless words are explicit in the image. "
    'Return JSON: {"description": "<one terse sentence>", "slug": "<2-5-word-hyphenated-slug>"}.'
)

SCHEMA = {
    "type": "object",
    "properties": {
        "description": {"type": "string"},
        "slug": {"type": "string"},
    },
    "required": ["description", "slug"],
}


def caption_one(img_path: Path, model: str, num_predict: int = 3000) -> dict:
    with open(img_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": PROMPT,
                "images": [img_b64],
            }
        ],
        "stream": False,
        "format": SCHEMA,
        "options": {"num_predict": num_predict, "temperature": 0.1},
    }

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=600) as r:
        out = json.load(r)

    content = (out.get("message") or {}).get("content", "").strip()
    return {
        "raw": content,
        "tokens": out.get("eval_count", 0),
        "duration_s": out.get("eval_duration", 0) / 1e9,
        "done_reason": out.get("done_reason"),
    }


def parse_caption(raw: str) -> tuple[str, str]:
    """Parse JSON {description, slug} from the model's structured output."""
    desc, slug = "", ""
    try:
        obj = json.loads(raw)
        desc = (obj.get("description") or "").strip()
        slug = (obj.get("slug") or "").strip()
    except (json.JSONDecodeError, AttributeError):
        for line in raw.splitlines():
            line = line.strip()
            if line.upper().startswith("DESCRIPTION:"):
                desc = line.split(":", 1)[1].strip()
            elif line.upper().startswith("SLUG:"):
                slug = line.split(":", 1)[1].strip()
    if not slug and desc:
        words = re.sub(r"[^a-z0-9 ]+", "", desc.lower()).split()
        slug = "-".join(words[:4]) if words else "untitled"
    slug = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-") or "untitled"
    return desc, slug


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("image_dir", type=Path, help="Directory of images to caption.")
    ap.add_argument("--model", default="qwen3-vl:4b", help="Ollama vision model name.")
    ap.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Write JSON map here (default: <image_dir>/captions.json).",
    )
    ap.add_argument(
        "--json-only",
        action="store_true",
        help="Print JSON to stdout with zero progress logs.",
    )
    ap.add_argument(
        "--exts",
        default=".jpeg,.jpg,.png",
        help="Comma-separated image extensions to caption.",
    )
    args = ap.parse_args()

    if not args.image_dir.is_dir():
        print(f"error: not a directory: {args.image_dir}", file=sys.stderr)
        return 2

    exts = tuple(e if e.startswith(".") else "." + e for e in args.exts.split(","))
    images = sorted(p for p in args.image_dir.iterdir() if p.suffix.lower() in exts)

    if not images:
        print(f"error: no images with {exts} in {args.image_dir}", file=sys.stderr)
        return 2

    log = (
        (lambda *a, **k: None)
        if args.json_only
        else (lambda *a, **k: print(*a, **k, file=sys.stderr))
    )

    log(f"captioning {len(images)} images with {args.model}")
    t0 = time.time()
    results: dict[str, dict] = {}
    used_slugs: set[str] = set()
    total_tokens = 0

    for i, img in enumerate(images, 1):
        ti = time.time()
        try:
            r = caption_one(img, args.model)
        except Exception as e:
            log(f"  [{i:2d}/{len(images)}] FAIL {img.name}: {e}")
            results[img.name] = {"error": str(e)}
            continue
        desc, slug = parse_caption(r["raw"])
        base = slug
        n = 2
        while slug in used_slugs:
            slug = f"{base}-{n}"
            n += 1
        used_slugs.add(slug)
        total_tokens += r["tokens"]
        results[img.name] = {
            "description": desc,
            "slug": slug,
            "tokens": r["tokens"],
            "duration_s": round(r["duration_s"], 2),
        }
        log(f"  [{i:2d}/{len(images)}] {time.time() - ti:5.1f}s  {slug}  ({r['tokens']} tok)")

    wall = time.time() - t0
    summary = {
        "model": args.model,
        "image_count": len(images),
        "wall_seconds": round(wall, 1),
        "total_tokens": total_tokens,
        "tok_per_sec_overall": round(total_tokens / wall, 1) if wall else 0,
        "captions": results,
    }

    out_path = args.out or args.image_dir / "captions.json"
    if args.json_only:
        json.dump(summary, sys.stdout, indent=2)
    else:
        out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        log(f"\nwrote {out_path}")
        log(
            f"total: {wall:.1f}s wall, {total_tokens} tokens, "
            f"{summary['tok_per_sec_overall']} tok/s overall"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
