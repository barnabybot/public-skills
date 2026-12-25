# Hygiene workflows

Verify the four workflow handoffs (including prose-audit), eleven safety checks, and `--dry-run` CI audit plan:

```bash
python3 scripts/check_public_hygiene.py --repo .
python3 skills/hygiene/scripts/ci_audit.py --repo barnabybot/public-skills --dry-run --json
```

Require exit 0, `dry_run: true`, `repo: barnabybot/public-skills`, and `limit: 150`. Live CI timings, branch protection, token scopes, and optional `npx` web scans need separate online evidence.
