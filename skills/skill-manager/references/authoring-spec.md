# Authoring Spec

Skills live as self-contained folders under `skills/<name>/` containing
`SKILL.md` (at or under 100 lines; hard cap 500), plus optional `references/`,
`workflows/`, `scripts/` (Python, following [cli-standard.md](cli-standard.md)),
`templates/` and `assets/`.

## Frontmatter and description

- Required: `name` (kebab-case, matches folder name, <=64 chars) and
  `description` (<=1024 chars, third person). Optional: `version`, `author`,
  `homepage`, `allowed-tools`, `user-invocable`, `fallback`, `attribution`.
- Multi-team and enterprise libraries can opt into the structured YAML
  `metadata:` contract in [enterprise-metadata.md](enterprise-metadata.md) and
  validate it with `scripts/validate.sh --enterprise` or
  `scripts/check_metadata.py --schema <org-schema.json>`.
- `description:` is the sole trigger signal when selecting a skill:
  - User-facing: capability sentence + "Use for /<cmd>, <concrete trigger phrases>."
  - Headless/scheduled: capability sentence + "Triggered by <schedule/event>. Produces <output>."

## Progressive disclosure and signal density

- Keep quick-start commands, routing table, intake panel and error recovery in
  `SKILL.md`; push detail used <20% of the time or >50 lines into sibling files
  (one hop deep).
- Delete no-ops: cut truisms ("be thorough"), restatement of rules already
  enforced by scripts, and duplication across sections.
- Add a Python helper under `scripts/` whenever logic is deterministic, repeated
  per run or needs structured error handling.

## Registration checklist

1. Add the skill row to `README.md`'s catalogue table.
2. Run `bash skills/skill-manager/scripts/validate.sh skills/<name>`.
3. Run `python3 scripts/check_public_hygiene.py --repo .`, `scripts/check_code_comments.py --root . --ratchet`, and `scripts/check_binary_ratchet.py --repo .`.
