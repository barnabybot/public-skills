# Discovery, Symlinks and Tree Audits

## Skill discovery

Link each canonical folder `skills/<name>/` into every global skills folder your
harnesses read (`~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`,
`~/.cursor/skills/`). For repo-local skills under `.agents/skills/<name>/`,
create relative symlinks `../../.agents/skills/<name>` in `.claude/skills/` and
`.cursor/skills/`.

## Automated bar

`scripts/validate.sh <skill-dir>` checks frontmatter, description cap, line
budget, intake panel shape, and advisory CLI checks (`scripts/cli_lint.py`).
FAIL blocks; WARN advises.

## Tree-wide audit

Run `workflows/skill-audit.workflow` (in `run_workflow` hosts) or
`python3 skills/skill-manager/scripts/skill_audit.py run --harness auto --out-html "$AGENT_NOTES/Audits/YYYY-MM-DD skill-audit.html" --json`
to score every `SKILL.md` across seven dimensions (/35), rank worst-first and
action the top five.
