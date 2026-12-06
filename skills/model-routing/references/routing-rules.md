# Routing Rules

`SKILL.md` and `references/routing-catalog.json` define the routing spec
enforced by `scripts/preflight.py` and `scripts/check.py`.

## Tool capability gates (checked first)

These precede category and provider preferences:
- Image generation/editing requires an exposed image-generation tool on the receiver.
- Desktop UI automation requires connected desktop-control tools on the receiver.
- Record required tools in the brief; stop and hand back if the receiver lacks them.
- HTML, CSS, charts and slide layout route to `visual`.

## Category priority order

Take the first matching category from the request verb, object and deliverable:
1. `orchestrator`: fleet coordination or orchestrator seat.
2. `review`: review, audit or critique of finished work (`--category review --of <cat> --builder <provider>`; builder provider always excluded).
3. `visual`: appearance defines done (layout, slide, palette, UI, render, chart look, screenshots).
4. `writing`: prose to present or publish (memo, essay, post, speaker notes, editorial pass).
5. `finance`: numbers (databook, model, tie-out, valuation, figures, tax, financial extraction).
6. `legal`: contract, terms of business or regulation.
7. `strategy`: business or market argument (plan, proposal, market sizing, competitors, unit economics, thesis).
8. `classification`: content judgement per note (YAML properties, categories, topics, links).
9. `housekeeping`: explicit file list or glob requiring mechanical edits with zero judgement.
10. `systems`: unknown machine, server or tool failure, or a coding pass that found no cause.
11. `coding`: all other software builds, fixes or refactors.

Split multi-output requests into separate dispatches (financial tables -> `finance`, narrative prose -> `writing`).

## Effort modifiers and independent review

- **Final pass:** run `finance`, `strategy`, `legal` and `writing` at `max` effort when supported.
- **Steered iteration:** step effort down one level when iterating turn by turn with the user.
- Give `housekeeping` models an exact file list; give coding models a locked plan and testable acceptance checks.
- When two non-builder providers are eligible, `systems`, `finance`, `strategy`, `legal` and `writing` reviews may run in parallel from one neutral brief. Deduplicate findings by provider and report coverage beside every zero count. Hold if all non-builder providers trip; never fall back to the builder.
- Apply catalogue or table revisions only after explicit human approval following `workflows/routing-review.md`.
