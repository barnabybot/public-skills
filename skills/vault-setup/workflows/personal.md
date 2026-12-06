# Personal Vault Scaffold

Scaffolds a personal knowledge vault (`Clippings/`, `References/People/`,
`Templates/`, `Projects/`, `Attachments/`, optional `Daily/`).

## Type-specific inputs

- `ENABLE_DAILY_NOTES` (`yes` | `no`): creates `Daily/` when `yes`.
- Standard variables: `VAULT_NAME`, `VAULT_PURPOSE`, `SEARCH_COLLECTION`, `CREATED`, `SEARCH_REGISTERED`.

## Folder tree

```bash
VAULT="${VAULTS_ROOT:-$HOME/vaults}/$VAULT_NAME"
mkdir -p "$VAULT"/{Clippings/{Articles,Tweets,Books,Podcasts,Youtube,"Voice Memos"},References/People,Templates,Projects,Attachments}
[ "$ENABLE_DAILY_NOTES" = "yes" ] && mkdir -p "$VAULT/Daily"
```

## Templates and verify

| Template | Destination |
|---|---|
| `../templates/personal/AGENTS.md.tmpl` | `$VAULT/AGENTS.md` |
| `../templates/personal/log.md.tmpl` | `$VAULT/log.md` |

Verify: `grep -q "vault_type: personal" "$VAULT/AGENTS.md"` and zero `{{` tokens.
