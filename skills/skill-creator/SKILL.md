---
name: skill-creator
version: 0.5.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Scaffold and edit portable Skills packages. Use for new skills, description
  triggers, version bumps, and the Bash validator.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
fallback: >-
  If validate.sh cannot run, scaffold SKILL.md against
  references/authoring-spec.md and open the change on a feature branch.
attribution: Structure and progressive-disclosure patterns adapted from Artem Zhutov's skill-management skill
---

# skill-creator

Write portable skills under `skills/<name>/`. Keep `SKILL.md` at or under 100
lines (hard cap 500) and move detail into `references/`, `workflows/` and
`scripts/`. Read-only review is `skill-reviewer`. Whole-tree scoring is
`skill-audit`.

## Intake

One panel, before reading references or skill folders. Skip settled questions
and state your reading above the panel.

**Task** - What authoring job is needed?
- Scaffold - create a new skill folder from `references/authoring-spec.md`
- Edit - update an existing skill, bump `version`, and revalidate
- Validate - run `scripts/validate.sh` and `scripts/cli_lint.py`
- settled by: "new skill" (Scaffold); "edit" or "bump version" (Edit); "validate" (Validate)

**Target** - Which skill folder?
- New skill - create `skills/<name>/` after the panel
- Existing skill - modify one named skill in the worktree
- settled by: a skill name or path (Existing skill); Scaffold (New skill)

**Delivery** - How should changes land?
- Apply - edit files and show diffs plus validator output (default)
- Report - plan the scaffold or edits with zero file changes
- settled by: "dry run" or "plan only" (Report)

Text fields, one message after the panel: skill name or path, and for Scaffold
one-sentence purpose plus trigger phrases.

## References and tooling

| Task | Source |
|---|---|
| Folder layout, frontmatter, description, length budget | [references/authoring-spec.md](references/authoring-spec.md) |
| Enterprise YAML `metadata:` profile and custom JSON schemas | [references/enterprise-metadata.md](references/enterprise-metadata.md) |
| Small agent CLIs (`--help`, `--json`, `--dry-run`) | [references/cli-standard.md](references/cli-standard.md) |
| Intake panel contract and host rendering | [references/intake-spec.md](references/intake-spec.md) |

```bash
bash skills/skill-creator/scripts/validate.sh skills/<name>
bash skills/skill-creator/scripts/validate.sh --enterprise skills/<name>
python3 skills/skill-creator/scripts/check_metadata.py --help
python3 skills/skill-creator/scripts/cli_lint.py skills/<name>
```

## Error recovery

| Failure | Fix |
|---|---|
| `validate.sh` unavailable | Author against `references/authoring-spec.md` and note the skipped check. |
| Validation or `cli_lint.py` fails | Fix frontmatter, `## Intake`, the line ceiling or CLI flags, then re-run `validate.sh`. |
| Review or tree audit requested | Hand the folder to `skill-reviewer` or the tree to `skill-audit`. |
