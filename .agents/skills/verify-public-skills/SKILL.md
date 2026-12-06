---
name: verify-public-skills
description: >
  Check barnabybot/public-skills through catalogue validation, one-skill checks,
  root instructions and hygiene workflow handoffs. Use after editing a public
  skill, before a release ZIP, or when instructions or frontmatter may have
  drifted. Runs local CLI commands without a server.
---

# verify-public-skills

Default proof goes to `scratchpad/verify-public-skills/<RUN_ID>/` (leave uncommitted). Override with absolute `SHOT_OUT`.

## Doctor

```bash
bash --noprofile --norc -euo pipefail -c '
  test -s AGENTS.md
  test -x skills/skill-manager/scripts/validate.sh
  test -x .agents/skills/verify-public-skills/scripts/validate-all
  bash skills/skill-manager/scripts/validate.sh skills/recall | tail -5
  echo "ok: ready"
'
```

## Drive

```bash
export RUN_ID="${RUN_ID:-$(date -u +%Y%m%dT%H%M%SZ)-$$}"
export SHOT_OUT="${SHOT_OUT:-$PWD/scratchpad/verify-public-skills/$RUN_ID}"
.agents/skills/verify-public-skills/scripts/validate-all
python3 scripts/check_public_hygiene.py --repo .
```

Require exit 0, one `ok <name>` per `skills/*/SKILL.md`, all `.exit` files and `exit.txt` equal to `0`, and `public_hygiene: ok`.

Single skill: `bash skills/skill-manager/scripts/validate.sh skills/<name>`.

Recipes: [Catalogue](features/catalogue.md), [Validate one](features/validate-one.md), [AGENTS.md](features/agents-md.md), [Hygiene workflows](features/hygiene-workflows.md).
