# PDF to Markdown (Marker / Surya)

Convert a PDF to clean local Markdown using `scripts/extract.py` (Marker and
Surya vision models on-device, zero LLM tokens billed by default). Inspect the
extracted Markdown before re-running with `--vault`.

```bash
python3 skills/ingest/scripts/extract.py <file.pdf> [--out-dir DIR] [--quality] [--caption [--alt-text]] [--vault PATH] [--max-concurrent N]
```

## Modes and limits

- **Default (fast):** best for books, reports and long-form prose (~9 pages/min on base Apple Silicon).
- **`--quality`:** invokes local Ollama `qwen3.5:9b` on low-confidence regions (~2x slower); use when tables, equations or layouts break in default mode.
- **`--caption`:** invokes `qwen3-vl:4b` via `scripts/caption-images.py` (+70 to 100 s/image, ~10 to 30% failure rate falling back to `untitled*`). Opt-in only; avoid when image filenames are load-bearing, and check `captions.json` for `untitled` slugs.
- **Host speed ceiling:** for urgent large jobs where cloud processing is acceptable, use Datalab's hosted Marker API (~10x faster, same engine).

## Concurrency guard

Each `marker_single` process uses ~9 to 10 GB RAM; parallel launches can trigger
an out-of-memory panic on 16 GB machines. **Never invoke raw `marker_single`
directly or fan out parallel Marker jobs.** Always run through
`scripts/extract.py`, which enforces a host-wide RAM slot lock:

- 1 slot on hosts under 24 GB RAM
- 2 slots on hosts with 24 to 47 GB RAM
- 4 slots on hosts with 48 GB RAM or more

Check `sysctl -n hw.memsize` (macOS) or `/proc/meminfo` (Linux) and active
Marker processes before raising `--max-concurrent`.

## Prerequisites and recovery

- Install Marker: `uv tool install --python 3.12 marker-pdf` (~3.2 GB of models downloaded on first use).
- If Ollama (`http://localhost:11434`) is offline, drop `--quality` and `--caption` and run the default Marker-only pass, reporting that refinement and captioning were skipped.
- Never substitute MarkItDown for PDFs; it drops layout quality (~82% F1 on complex layouts).
