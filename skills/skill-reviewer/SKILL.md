---
name: skill-reviewer
version: 0.5.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Read-only review of one skill or one diff. Use for pre-ship signoff,
  checklist review, or validator output on a single skill.
allowed-tools: Read, Grep, Glob, Bash
fallback: >-
  If validate.sh cannot run, apply references/review-checklist.md by hand,
  cite file paths, and make zero edits.
---

# skill-reviewer

Read-only review of one skill folder or the skills changed on a branch. Run
the validator, score the checklist, and hand edits to `skill-creator`. Whole-tree
audits belong to `skill-audit`.

## Intake

One panel, before reading the checklist or skill files. Skip settled questions
and state your reading above the panel.

**Target** - What is under review?
- Single skill - one named skill folder or `SKILL.md` path
- Branch diff - skills touched on the current branch versus `origin/main`
- settled by: a skill name or path (Single skill); a branch or pull request (Branch diff)

**Depth** - Which review pass is needed?
- Full checklist - validator output plus every item in `references/review-checklist.md` (default)
- Automated only - `validate.sh` and `cli_lint.py`
- settled by: "quick check" or "automated only" (Automated only); "pre-ship" or "signoff" (Full checklist)

**Delivery** - What comes back?
- Report - findings with path evidence and zero edits (default)
- Handoff - the same report plus a short brief for `skill-creator`
- settled by: "handoff" or "pass to authoring" (Handoff)

Text fields, one message after the panel: the skill path or the base ref.

## Review protocol

1. Run the public validator and include every failure or warning:

```bash
bash skills/skill-creator/scripts/validate.sh skills/<name>
python3 skills/skill-creator/scripts/cli_lint.py skills/<name>
```

2. Read the changed `SKILL.md` and one-hop `references/` files.
3. Score every item in [references/review-checklist.md](references/review-checklist.md).
4. Group findings as blocking or advisory. Cite `path:line` and name one fix.
5. Leave file edits to `skill-creator`.

Permitted tools are `Read`, `Grep`, `Glob`, and read-only `Bash`.

## Error recovery

| Failure | Fix |
|---|---|
| `validate.sh` unavailable | Apply `references/review-checklist.md` by hand and say the automated check was skipped. |
| Base ref missing | Review the named skill folder and say the branch diff was skipped. |
