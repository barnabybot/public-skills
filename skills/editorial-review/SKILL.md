---
name: editorial-review
version: 0.3.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Review prose and argument before publishing. Use for /editorial-review,
  website guides, technical explainers, skill breakdowns, article critique,
  essays, whitepapers, evidence or charts.
fallback: >-
  If voice_lint.py cannot run, apply references/ai-voice-detection.md manually
  and note that automated lexical checks were skipped.
allowed-tools: Read, Grep, Glob, Bash, AskUserQuestion
---

# Editorial Review

Six-lens editorial review, substance first: structure and lede, argument
quality, thought leadership, prose quality, AI voice hygiene, and visual/data
quality.

## Intake

One panel before reading the piece or references. Skip settled items and state
your reading above the panel.

**Depth** - How deep is the review pass?
- Full - all lenses, including Lens F when charts or data appear (default)
- Quick - Structure and Lede plus Prose, top three issues only
- Deep - all lenses plus line-by-line rewrites for flagged passages
- Voice only - Lens E alone (structural scans, `voice_lint.py` and tonal tells)
- settled by: "quick look" (Quick); "deep pass" or "line by line" (Deep); "voice check" or "AI tells" (Voice only)

**Surface** - What is the piece for?
- Essay - post or website essay; second person and fragments allowed
- Newsletter - dek, body, call to action
- Formal - report, whitepaper or external deliverable; expand acronyms on first use
- Internal - note or internal email; terse
- settled by: `voice_surface` frontmatter or formal report template

**Sources** - Is source material on file to verify against?
- On file - raw notes or prior version path supplied after the panel; re-read before any compressive rewrite
- None - flag every compressive rewrite for user verification
- settled by: a supplied source or prior-version path (On file)

**Output** - What comes back?
- Report - structured verdict, top fixes and lens findings with quoted passages
- Report and rewrite - report plus rewritten piece passing Lens E
- Verdict only - overarching test and verdict sentence
- settled by: "then fix it" or "and rewrite" (Report and rewrite); "is it ready" (Verdict only)

Collect the piece (path, URL or pasted text) and source path (if On file) in one
message after the panel.

## Workflow

1. **Read the full piece** before judging. Never review piecemeal.
2. **Run the overarching test first**: is the point clear and up front, is it
   specific, would a busy senior reader act on it, and does it sound like the
   author at their best? Carry the answer into the Verdict.
3. **Apply lenses in order**, loading each reference as needed:
   - **Lens A (Structure & Lede):** [references/structure-lede.md](references/structure-lede.md)
   - **Lens B (Argument Quality):** [references/argument-quality.md](references/argument-quality.md)
   - **Lens C (Thought Leadership):** [references/thought-leadership.md](references/thought-leadership.md)
   - **Lens D (Prose Quality):** [references/prose-quality.md](references/prose-quality.md)
   - **Lens E (AI Voice Hygiene, final pass):** read [references/ai-voice-structural.md](references/ai-voice-structural.md), then run:
     `python3 skills/editorial-review/scripts/voice_lint.py <file> --surface <analytical|professional|note|essay> [--strict-style]`
     (optionally symlink `scripts/voice_lint.py` onto `PATH` or front it with a thin Home CLI such as `b lint`).
     Then read [references/ai-voice-detection.md](references/ai-voice-detection.md) for residual judgement tells.
   - **Lens F (Visual & Data, when charts/tables exist):** [references/visual-vocabulary.md](references/visual-vocabulary.md)
4. **Before any compressive rewrite**, re-read original source notes if on file
   so load-bearing specifics and framing do not drift.
5. **Pre-emit self-lint**: verify every suggested rewrite passes `voice_lint.py`
   and negation-contrast checks before emitting. Quote passages verbatim and
   pair every critique with a concrete fix.

## Report format

Lead with **Verdict** (publishable / needs tightening / needs rethink + one
sentence), **Top 3 Fixes** (ranked by impact), then concise **Lens Findings**
with quoted passages and concrete rewrites.

## Error recovery

If `voice_lint.py` fails or Python is unavailable, run Lens E manually using
`references/ai-voice-detection.md` and report the skipped automated check.
