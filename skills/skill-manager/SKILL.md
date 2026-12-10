---
name: skill-manager
version: 0.4.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Create and review Skills packages. Use for skill authoring, descriptions,
  validation, naming or symlink issues.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
fallback: >-
  If validate.sh cannot run, apply references/review-checklist.md manually and
  open the PR on a feature branch.
attribution: Structure and progressive-disclosure patterns adapted from Artem Zhutov's skill-management skill
disable-model-invocation: true
---

# skill-manager

Author, review, audit and maintain portable skills under `skills/<name>/`. Keep
`SKILL.md` at or under 100 lines (hard cap 500) and push detail into
`references/`, `workflows/` and `scripts/`.

## Intake

One panel, before reading references or skill folders. Skip settled questions
and state your reading above the panel.

**Task** - What is the job?
- Create - scaffold a new skill (`references/authoring-spec.md`)
- Review - pre-ship pass via `scripts/validate.sh` and `references/review-checklist.md`
- Audit - score every `SKILL.md` on seven dimensions (`scripts/skill_audit.py` / `workflows/skill-audit.workflow`)
- Plumbing - naming, symlinks and catalogue sync (`references/naming-conventions.md`, `README.md`)
- settled by: "new skill" (Create); "review" or "before I ship" (Review); "audit" (Audit); "symlink", "rename" or "drift" (Plumbing)

**Target** - Which skills?
- Named - one skill by name or path, given after the panel
- Worktree diff - skills touched on the current branch vs `origin/main`
- Whole tree - every skill under `skills/`
- settled by: a skill name/path (Named); Audit (Whole tree); Create (new skill)

**Standard** - Which bar?
- Automated - `scripts/validate.sh` + repo hygiene checks (default)
- Full checklist - automated bar plus human-judgement items in `references/review-checklist.md`
- settled by: "full review" or "checklist" (Full checklist); Audit (seven dimensions)

**Delivery** - What comes back?
- Report - findings and fixes named; zero edits (default)
- Apply - fixes applied in a branch or worktree with diffs shown
- settled by: "fix it" (Apply)

Text fields, one message after the panel: skill name/path, and for Create
one-sentence purpose plus trigger phrases.

## References and tooling

| Task | Source |
|---|---|
| Small agent CLIs (`--help`, `--json`, `--dry-run`) | [references/cli-standard.md](references/cli-standard.md) |
| Folder layout, frontmatter, description, length budget | [references/authoring-spec.md](references/authoring-spec.md) |
| Enterprise YAML `metadata:` profile and custom JSON schemas | [references/enterprise-metadata.md](references/enterprise-metadata.md) |
| Human-judgement pre-ship checklist and create-vs-extend | [references/review-checklist.md](references/review-checklist.md) |
| Folder/name rules and renames | [references/naming-conventions.md](references/naming-conventions.md) |
| Intake panel contract and host rendering | [references/intake-spec.md](references/intake-spec.md) |

Validation bar (optionally symlink onto `PATH` or front with a thin Home CLI such as `b skill`):
```bash
bash skills/skill-manager/scripts/validate.sh skills/<name>
bash skills/skill-manager/scripts/validate.sh --enterprise skills/<name>
python3 skills/skill-manager/scripts/check_metadata.py --help
python3 skills/skill-manager/scripts/cli_lint.py skills/<name>
python3 skills/skill-manager/scripts/skill_audit.py run --harness auto --out-html "<report.html>" --json
```

## Error recovery

| Failure | Fix |
|---|---|
| `validate.sh` unavailable | Apply `references/review-checklist.md` manually and note the skipped automated check. |
| Skill fails validation or `cli_lint.py` | Fix frontmatter, `## Intake`, line ceiling or CLI flags and re-run `validate.sh`. |
| Missing harness symlink after create/rename | Link `skills/<name>` into `~/.agents/skills/` and provider folders; update `README.md`. |
