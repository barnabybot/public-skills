# Office to Markdown (MarkItDown)

Convert Microsoft Office documents (`.docx`, `.pptx`, `.xlsx`, `.xls`, `.msg`)
to raw Markdown in one CPU-only pass using `scripts/convert.py` (Microsoft
MarkItDown, zero GPU and zero LLM tokens).

```bash
python3 skills/ingest/scripts/convert.py <file...> [--out-dir DIR | --vault PATH]
```

## Lane rules

- **Use here:**
  - `.docx` (inline images dropped)
  - `.pptx` (slides and speaker notes)
  - `.xlsx` and `.xls` (one Markdown table per sheet; trim large workbooks before filing)
  - `.msg` (Outlook messages; for raw `.eml` or pasted emails, use [email.md](email.md))
- **Route elsewhere:**
  - `.pdf` -> [pdf2md.md](pdf2md.md) (MarkItDown loses layout fidelity)
  - `.epub` -> `pandoc`
  - Complex merged-cell tables -> Docling
- **Boundary:** `scripts/convert.py` emits raw `.md` only (`--vault` writes into `<vault>/Clippings/`). Inspect the output before adding frontmatter or wikilinks.

## Prerequisites and recovery

- Install MarkItDown on Python 3.12: `uv tool install --python 3.12 'markitdown[docx,pptx,xlsx,xls,outlook]'`.
- Verify `markitdown --version` reports `0.1.6` or higher. Treat the abandoned `0.0.1a1` alpha under macOS system Python 3.9 as absent.
- If the install cannot run, stop and report the missing converter with the install command above.
