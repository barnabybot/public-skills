---
name: ingest
version: 0.1.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Convert local PDF, Office and email files into clean Markdown. Use for
  /ingest, PDF to Markdown, docx, pptx, xlsx, msg or raw email notes.
fallback: >-
  If marker_single or markitdown is missing, follow the selected workflow's
  install and fallback notes and stop without substituting lower-fidelity
  converters (never route PDFs through MarkItDown).
allowed-tools: Read, Bash, Write, Edit, Grep, Glob, AskUserQuestion
disable-model-invocation: true
---

# Ingest

Convert local PDF, Office and email files into clean Markdown once so agents
read durable text rather than re-parsing binary originals.

## Intake

Ask one panel before reading any workflow file. Skip settled items and state
your reading above the panel.

**Source** - What format is the input?
- PDF - `workflows/pdf2md.md` (on-device Marker/Surya)
- Office - `workflows/office2md.md` (`.docx`, `.pptx`, `.xlsx`, `.xls`, `.msg` via MarkItDown)
- Email - `workflows/email.md` (raw email to dated Markdown note)
- Batch folder - route each file in a folder by extension
- settled by: file extension or folder path

**Destination** - Where does the Markdown land?
- Beside the source - same folder and stem
- Vault - destination folder supplied next (defaults to `Clippings/` or `Emails/`)
- Scratch - temporary copy under `~/Scratch/YYYY-MM-DD/`
- settled by: a supplied destination path

**Fidelity** - How much refinement?
- Fast - converter alone (default)
- Quality - `--quality` local Ollama refinement (PDF only)
- Quality and captions - `--quality --caption` image renaming (PDF only)
- settled by: Office or Email (Fast)

Collect any missing input path or destination folder in one message after the
panel.

## Workflow

1. Route each input file by extension to the matching workflow:
   - `.pdf` -> [workflows/pdf2md.md](workflows/pdf2md.md) (on-device Marker/Surya; never route PDFs to `office2md`)
   - `.docx`, `.pptx`, `.xlsx`, `.xls`, `.msg` -> [workflows/office2md.md](workflows/office2md.md) (Microsoft MarkItDown, CPU-only)
   - Raw email, `.eml` or batch date-prefix rename -> [workflows/email.md](workflows/email.md)
   - `.epub` -> run `pandoc` directly instead of `office2md`
2. Run the selected workflow's script or conversion steps into a working output
   path first.
3. Inspect the converted Markdown for broken tables, missing headings, or
   garbled text before copying into a vault.
4. Keep the original binary untouched in `raw/` (or beside the source) and report
   the output path, attachment count, and any skipped optional passes. Optionally
   symlink `scripts/convert.py` onto `PATH` or front it with a thin Home CLI
   (for example `b ingest`).

## Error recovery

- If `marker_single` is missing, stop and print the `uv tool install` command
  from [workflows/pdf2md.md](workflows/pdf2md.md) or offer Datalab's hosted
  Marker API. Never substitute MarkItDown for PDFs.
- If `markitdown` is missing or below `0.1.6`, stop and print the `uv tool
  install` command from [workflows/office2md.md](workflows/office2md.md).
- If local Ollama (`:11434`) is offline during PDF conversion, drop `--quality`
  and `--caption`, run Marker alone, and report what was skipped.
