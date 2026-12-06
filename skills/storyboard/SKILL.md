---
name: storyboard
version: 0.2.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Shape raw inputs into user-approved article plans before drafting. Use for
  /storyboard, notes, links, claims, long-form arcs or planning a piece before
  writing.
fallback: >-
  If supplied notes or source links are incomplete, list every gap in Open
  questions for sign-off and ask the user to supply a source, drop the claim,
  or label it as a personal observation before approval.
allowed-tools: Read, Grep, Glob, Write, AskUserQuestion
---

# Storyboard

Shape raw inputs (notes, links, clips, transcripts, themes or insight handoffs)
into a user-approved storyboard before drafting. Planning stays optional and
gates nothing. Downstream skills (such as optional sibling `simplify` or
`editorial-review`) read the approved storyboard read-only.

## Intake

One panel before reading inputs or [references/workflow.md](references/workflow.md).
Skip settled items and state your reading above the panel.

**Surface** - What is the piece for? (hard gate)
- Essay - `linkedin_essay` or `analytical_essay`, 600 to 1,500 words
- Thread - `tweet_thread` (5 to 9 beats) or `tweet` (1 beat, 280 chars max)
- Newsletter - `newsletter` with dek, body and call to action, 800 to 1,500 words
- Formal - `formal_report`, `email_external` or `email_internal`; name which after the panel
- settled by: `voice_surface` in request or draft; "thread" (Thread); "report" (Formal)

**Inputs** - What is in the pile?
- Supplied now - notes, links, transcripts or clips in the request
- Vault material - note paths supplied after the panel
- Theme only - single-line hypothesis
- Handoff package - structured research memo or findings register per [references/insight-handoff.md](references/insight-handoff.md)
- settled by: attached material; note path; single theme sentence; handoff artefact with source pointers

**Length** - How long should the piece be?
- Surface default - standard word or beat range for the chosen surface
- Short - bottom of the surface range
- Long - top of the surface range
- Set - explicit word or beat count supplied after the panel
- settled by: explicit number (Set); "short" or "long"

**Draft path** - Where should the storyboard save?
- Drafts folder - `<vault>/Drafts/<slug>-storyboard.md` (default)
- Supplied path - `<intended_draft_path>-storyboard.md`
- Project folder - named vault or repository folder
- settled by: supplied draft path or destination folder

Collect theme or hypothesis, input paths, explicit length (when Set) and
destination path (when needed) in one message after the panel.

## Output contract

Write one Markdown file only after final sign-off, with YAML frontmatter
(`piece_slug`, `voice_surface`, `target_length_words` or `target_beat_count`,
`spine_claim`, `status: approved`, `created`, `intended_draft_path`) and four
ordered body sections:

1. **Claims.** 3 to 7 numbered claims, one marked `(spine)`.
2. **Arc.** One paragraph covering opening, pivot and landing.
3. **Source-fact map.** Markdown table mapping each claim to its source pointer
   and concrete fact, quote or number (zero unresolved pointers at sign-off).
4. **Open questions for sign-off.** Gaps resolved or explicitly marked as
   personal observation before approval.

Write zero prose drafts, opening paragraphs or piece headings.

## Workflow

Run the eight stages in [references/workflow.md](references/workflow.md) in
order, confirming one decision per turn:

1. Declare `voice_surface` (hard gate, from Intake).
2. Catalogue every input with a source pointer and flag obvious evidence gaps.
3. Lock one concrete load-bearing spine claim.
4. Workshop 3 to 7 sourced claims advancing the spine (mark one `(spine)`).
5. Agree a three-beat arc matching the surface frame.
6. Confirm target word or beat length.
7. Complete the source-fact map until zero unsupported claims remain.
8. Present the complete storyboard for sign-off, write the file with
   `status: approved`, point to optional sibling `simplify` or
   `editorial-review`, and stop.

## Error recovery

If a claim lacks a verifiable source, stop before sign-off and ask the user to
supply a source, drop the claim, or mark it as a personal observation. If a
confidential handoff lacks `disclosure_status`, halt surface selection until
the user sets it.
