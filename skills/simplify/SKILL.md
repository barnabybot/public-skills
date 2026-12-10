---
name: simplify
version: 0.1.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Rewrite prose in ASD-STE100 Simplified Technical English with automated number
  preservation. Use for /simplify, clear English, remove AI slop, plain rewrite,
  chart commentary or turning a dictated note into publishable prose.
fallback: >-
  If sibling editorial-review/scripts/voice_lint.py is absent, apply
  references/ste-rules.md manually and note the skipped automated style lint.
  Never skip scripts/number_audit.py when Python 3 is available.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
disable-model-invocation: true
---

# Simplify

Rewrite input into ASD-STE100 Simplified Technical English in a neutral,
academic, and hyper-concise technical tone. Lead with the finding. Preserve
every number via `scripts/number_audit.py`. Invent nothing. Rules live in
[references/ste-rules.md](references/ste-rules.md).

## Intake

One panel before reading the input or references. Skip settled items and state
your reading above the panel.

**Surface** - What is the text for?
- Analytical - data commentary or working analysis; third person; strict STE register
- Professional - formal report, client email or proposal; strict STE register with acronyms expanded on first use
- Note - vault note or internal email; STE register keeping the writer's "I"
- Essay - second-person site essay; clarity pass only, preserving person, dictated lines and judgements (warn that strict STE flattens this surface)
- settled by: `voice_surface` frontmatter; formal report template (Professional); chart or table input (Analytical)

**Length** - How long should it be?
- Same as input - within 10% of input word count
- Shorter - cut roughly one third, trimming definitions, restatements and chart narration first
- Cap - exact word limit supplied after the panel
- Free - input is raw notes, a chart or a table; report final word count
- settled by: a number (Cap); "tighten" (Shorter); raw chart or table (Free)

**Numbers** - Which figures survive?
- All kept - every prose figure survives (`--all-kept`); for tables, report dropped figures
- Finding's own - move supporting figures to a footnote and report what moved
- settled by: chart commentary (All kept); "just the headline" (Finding's own)

**Output** - How is it returned?
- Full text - rewritten piece plus a three-line change note
- Diff - old and new by paragraph
- In place - update file and keep original beside it as `<name> (before).md`
- settled by: "diff" (Diff); "overwrite" or "in place" (In place)

Collect the text or path and any word cap in one message after the panel.

## Workflow

1. **Read the input in full.** List every number, defined term and quotation.
2. **Lead with the finding and section the piece.** Put the strongest supported
   claim in sentence one. Move term definitions inline to first use. On
   Analytical and Professional pieces over 300 words, add claim-style `##`
   subheadings (~1 per 150 words; skip subheads on Essay under 1,500 words).
3. **Apply the STE pass** per [references/ste-rules.md](references/ste-rules.md).
   On Essay, keep person, dictated lines and judgements.
4. **Run the optional style lint** when sibling `editorial-review` is installed:
   `python3 skills/editorial-review/scripts/voice_lint.py <output> --surface <surface> --ste`
   Fix every reported hit and check manually for twin parallel verbs and
   phantom contrast.
5. **Run the number audit:**
   `python3 skills/simplify/scripts/number_audit.py <input> <output> [--all-kept]`
   Zero invented figures is a hard gate on every setting. Fix mismatches before
   emitting.
6. **Check length** against the Intake target; cut chart narration first when
   over, then emit per Output.

## Hard rules

- Invent nothing (no cause, name, number, scene or source absent from the input). Leave gaps named as unknown.
- Keep the writer's judgements and exact quotations verbatim.
- Pass this register line verbatim into any spawned helper prompt:
  `Always talk in ASD-STE100 Simplified Technical English. Write exclusively in a neutral, academic, and hyper-concise technical tone.`

## Error recovery

If sibling `editorial-review/scripts/voice_lint.py` is not installed, run the
mechanical STE checks from [references/ste-rules.md](references/ste-rules.md)
manually and note the skipped script. If Python 3 is unavailable, verify every
number against the source text by hand and state that `number_audit.py` could
not run.
