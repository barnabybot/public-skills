# Operations Vault Scaffold

Scaffolds a continuing team or practice operations vault (methods, proposals,
meetings, reusable references). Unlike a `projects` vault, it has no close-out
date.

## Type-specific inputs

- `PRACTICE_AREA` (e.g. `Tax Advisory`), `OWNER`, `ROLE`, `FIRM`
- `COVERAGE` (scope summary)
- `SERVICE_LINES` (comma-separated list; each becomes a subfolder under `Methodologies/`)
- Standard variables: `VAULT_NAME`, `SEARCH_COLLECTION`, `CREATED`, `SEARCH_REGISTERED`.

## Folder tree

```bash
VAULT="${VAULTS_ROOT:-$HOME/vaults}/$VAULT_NAME"
mkdir -p "$VAULT"/{"Go to Market"/{Propositions,Proposals,"Thought Leadership",Events},Operations,Technology/{Skills,Workflows,Strategy},"Mental Models",Projects,People,Clippings/{Articles,Books,PDFs,Podcasts,Tweets,Youtube},References,Templates,Inbox/Staging,Attachments,Archive}
for sl in $SERVICE_LINES; do mkdir -p "$VAULT/Methodologies/$sl"; done
```

## Templates and verify

- `../templates/operations/AGENTS.md.tmpl` -> `$VAULT/AGENTS.md` (build `{{METHODOLOGY_SUBFOLDERS}}` as one `| \`Methodologies/<sl>/\` | <sl> methodology |` row per service line).
- `../templates/operations/log.md.tmpl` -> `$VAULT/log.md` (include `{{SERVICE_LINES_LIST}}`).

Verify: `grep -q "vault_type: operations" "$VAULT/AGENTS.md"`, confirm
`ls "$VAULT/Methodologies"`, and confirm zero `{{` tokens.
