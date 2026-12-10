---
name: show-me
version: 1.1.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Explain an idea, comparison or change through one dominant visual and minimal
  prose. Use for /show-me, "show me visually" or "make a visual guide".
  Presentation decks, interface design and file-opening requests keep their
  existing workflows.
fallback: >-
  If Python 3 is unavailable, return the absolute HTML path and state that the
  loopback preview server did not start. If the browser fails to open the
  loopback URL, capture that URL with a headless screenshot and return the
  image plus URL.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
---

# Show Me

Explain a concept, comparison or change with one dominant visual and minimal
prose. Keep Markdown canonical when an HTML guide accompanies an existing note.

## Intake

Skip when the request or active conversation settles the subject; state your
reading briefly.

**Subject** - What should the visual explain?
- Current discussion - illustrate the idea or question active in this thread
- Named material - explain a supplied topic, file or source
- settled by: a topic, file or source (Named material); "this" or bare invocation in an active thread (Current discussion)

Collect the topic or source in one message after the panel when still missing.

## Workflow

1. **Pick the format.** Honour any requested format. Otherwise prefer an inline
   visual (Mermaid, inline preview, or optional sibling `tufte` for dense
   quantitative data) with self-contained HTML as the portable fallback.
2. **Match structure to mechanism.** Lead with the reader's question and carry
   one concrete example throughout. Choose a diagram for structure, a sequence
   for process, side-by-side panels for alternatives, or a chart for quantities.
3. **Apply clean visual craft.** Use a white paper ground (`#FFFFFF`), dark ink
   (`#1A1A1A`), muted secondary labels (`#666666`), crisp sans-serif labels and
   figures, serif body text only for substantial prose, and a single accent
   colour for the protagonist element (a named brand palette takes precedence).
   Pair positive and negative semantic colours with explicit signs and labels
   while keeping totals neutral.
4. **Make the first view complete.** Name what passes along arrows and what
   causes state changes. Keep initial views useful before any interaction and
   mark illustrative assumptions explicitly.
5. **Preview and inspect.** Inspect rendered output for type legibility,
   container width, label fit and interactions before sharing. Follow
   `YYYY-MM-DD Title.html` dated naming for standalone files.

## Serving standalone HTML

In T3 Code, pass HTML directly to `html_preview` and `html_render` without
starting a server. Follow T3 iframe layout rules (fluid 728px width, fixed
pixel chart heights, zero `vh` or `height: 100%`), frame visuals on a `#FFFFF8`,
`#FFFFFF`, or `#121212` surface with a 1px hairline border, and preview with
`appearance: "light"` unless dark mode is requested. Elsewhere, serve the
file's directory on `127.0.0.1` so Safari loads sibling CSS and JavaScript
cleanly and automated browsers accept the URL:

```bash
python3 skills/show-me/scripts/local_preview.py serve "<absolute-path>" --json
```

Optionally symlink `scripts/local_preview.py` onto `PATH` or front it with a thin Home CLI (for example `b show`).

## Error recovery

| Failure | Fix |
|---|---|
| Python 3 unavailable for `local_preview.py` | Return the absolute HTML path and state that the loopback preview server did not start. |
| Browser fails to open the loopback URL | Capture the loopback URL with a headless browser screenshot and present the image plus URL. |
| Labels clip or overlap on render check | Tighten label text, widen container bounds, re-render and re-inspect before sharing. |
