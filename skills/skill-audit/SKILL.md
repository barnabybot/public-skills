---
name: skill-audit
version: 0.5.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Audit a skills tree. Use for whole-tree scores, naming checks, catalogue
  drift, and harness symlink checks.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
fallback: >-
  If skill_audit.py cannot run, list skills/*/SKILL.md and score the
  skill-reviewer checklist by hand. Write nothing unless asked.
disable-model-invocation: true
---

# skill-audit

Read-only by default. Scores every `SKILL.md` in a skills tree on seven
dimensions and checks names plus harness symlinks. Single-skill authoring is
`skill-creator`. Read-only pre-ship review is `skill-reviewer`.

## Intake

Skip questions the request already settles and state what you inferred.

**Task** - Which job is needed?
- Audit - score `SKILL.md` files and write a ranked report (`scripts/skill_audit.py`)
- Naming - folder rules, renames, and catalogue rows (`references/naming-conventions.md`)
- Symlinks - confirm each skill is linked into the harness skill folders
- settled by: "audit" or "score" (Audit); "rename" or "naming" (Naming); "symlink" (Symlinks)

**Scope** - How much of the tree?
- Whole tree - every skill under the skills root (default)
- Named - one skill or one family folder
- settled by: a skill or family name (Named)

**Writes** - Dry run or apply?
- Report - dry run with nothing written (default)
- Apply - write the HTML or JSON report, or repair one named symlink
- settled by: "write the report" or "fix the symlink" (Apply)

Text fields, one message after the panel: skills root (default `skills/`) and,
for Apply, the output path or symlink target.

## Commands and references

| Job | Command or source |
|---|---|
| Discover and score | `python3 skills/skill-audit/scripts/skill_audit.py run --root skills --dry-run --json` |
| HTML report | `python3 skills/skill-audit/scripts/skill_audit.py run --harness auto --out-html "<report.html>" --json` |
| Workflow runner | [workflows/skill-audit.workflow](workflows/skill-audit.workflow) |
| Names and renames | [references/naming-conventions.md](references/naming-conventions.md) |

Harness links use the public install loop: for each `skills/<name>/`, link into
`~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, and
`~/.cursor/skills/` when that entry is missing. Repair only the link you named.

Lane export, marketplace builds, and employer scrubbing stay outside this skill.

## Error recovery

| Failure | Fix |
|---|---|
| `skill_audit.py` cannot run | List `skills/*/SKILL.md` and apply the `skill-reviewer` checklist by hand. |
| A write was not requested | Re-run with `--dry-run` and leave the tree unchanged. |
| A harness link is missing | Report the path. Create it only after Apply is settled. |
