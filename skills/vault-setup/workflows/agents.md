# Agents Vault Scaffold

Scaffolds the shared runtime-memory vault (`$AGENT_NOTES`) holding flat
`Sessions/`, `Sessions/Handoffs/`, `Audits/<agent>/`, `Ops/`, and per-agent
state folders.

## Type-specific inputs

One choice panel + one text message:

- `INCLUDE_WORKSTATIONS_DIR` (`yes` default | `no`): creates `Workstations/{Setup,Skills,Tools,References,Plans,Templates,Provisioning}`.
- `SECRETS_DIR` (`no` default | `yes`): creates `Secrets/` for an encrypted store (requires `Files = Mixed`; reconcile before writing if `Markdown only`).
- `ECOSYSTEM_NAME` (default `local agents`).
- `AGENT_DIRS` (comma-separated agent IDs, normalised to lowercase `[a-z0-9-]`; reject path separators, empty entries and collisions with fixed root folders).

## Folder tree

```bash
VAULT="${VAULTS_ROOT:-$HOME/vaults}/$VAULT_NAME"
mkdir -p "$VAULT"/{Sessions/Handoffs,Audits,Ops,Templates,Attachments}
for ag in $AGENT_DIRS; do
  mkdir -p "$VAULT/$ag"/{config,ops,memory}
  mkdir -p "$VAULT/Audits/$ag"
done
[ "$INCLUDE_WORKSTATIONS_DIR" = "yes" ] && mkdir -p "$VAULT"/Workstations/{Setup,Skills,Tools,References,Plans,Templates,Provisioning}
[ "$SECRETS_DIR" = "yes" ] && mkdir -p "$VAULT/Secrets"
```

## Templates and verify

- `../templates/agents/AGENTS.md.tmpl` -> `$VAULT/AGENTS.md`
- `../templates/agents/log.md.tmpl` -> `$VAULT/log.md`

Verify: `grep -q "vault_type: agents" "$VAULT/AGENTS.md"`, confirm `Sessions/Handoffs/`
and all normalised `$AGENT_DIRS` exist, confirm zero `{{` tokens, and remind the
user to export `AGENT_NOTES="$VAULT"` in `~/.zshenv`.
