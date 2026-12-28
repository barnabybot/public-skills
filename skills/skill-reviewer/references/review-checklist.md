# Review Checklist

Run automated checks first (`bash skills/skill-creator/scripts/validate.sh <dir>`, `bash skills/skill-creator/scripts/validate.sh --enterprise <dir>` for multi-team libraries, `python3 skills/skill-creator/scripts/cli_lint.py <dir>`,
`python3 scripts/check_public_hygiene.py --repo .`, `python3 scripts/check_code_comments.py --ratchet`,
`python3 scripts/check_binary_ratchet.py --repo .`). Then verify human-judgement items:

- [ ] Description: third person, concrete trigger phrases, zero collision with sibling skills
- [ ] Signal density: every line changes agent behaviour (zero truisms, restatement or duplication)
- [ ] No time-sensitive or dated status claims embedded in instructions
- [ ] Consistent terminology and British English house voice (no em dashes, no `X, not Y` contrasts)
- [ ] One concise worked example when the primary invocation is non-obvious
- [ ] References stay one hop deep (`SKILL.md` -> `references/foo.md`)

## Create vs extend

| Need | Destination |
|---|---|
| Always-loaded repo rule | `AGENTS.md` |
| Dedicated user trigger or scripted workflow | New skill |
| Existing skill covers >=80% | Extend via `workflows/` |
