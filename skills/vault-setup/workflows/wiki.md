# Wiki Vault Scaffold

Scaffolds a three-layer LLM-maintained wiki (`raw/`, compiled wiki folders,
`schema.md` v4, `index.md`, `log.md`).

## Type-specific inputs

- `DOMAIN` (short domain label) and `DOMAIN_DESCRIPTION` (one sentence)
- `LOCATION` (`standalone` at `$VAULTS_ROOT/<WIKI_NAME>` or `beside-skill` at `<SKILL_DIR>/wiki/` symlinked into `$VAULTS_ROOT/<WIKI_NAME>`)
- `ADDITIONAL_WIKI_FOLDERS` (optional comma-separated folders beyond `Concepts/`, `People/`, `Books/`, `00-Hubs/`, `Routes/`)
- `SEED_CONCEPTS` and `SEED_PEOPLE` (optional comma-separated starter pages)

## Folder tree

```bash
VAULT="${VAULTS_ROOT:-$HOME/vaults}/$VAULT_NAME"
mkdir -p "$VAULT"/{raw/{_inbox,Articles,Books,images},Concepts,People,Books,00-Hubs,Routes,Attachments}
for f in $ADDITIONAL_WIKI_FOLDERS; do mkdir -p "$VAULT/$f"; done
```

If `LOCATION = beside-skill`, create the tree inside `<SKILL_DIR>/wiki/` and
symlink `$VAULTS_ROOT/$VAULT_NAME -> <SKILL_DIR>/wiki`.

## Templates (`../templates/wiki/`) and ingest hygiene

| Template | Destination |
|---|---|
| `AGENTS.md.tmpl` | `$VAULT/AGENTS.md` |
| `schema.md.tmpl` | `$VAULT/schema.md` |
| `index.md.tmpl` | `$VAULT/index.md` |
| `log.md.tmpl` | `$VAULT/log.md` |
| `seed-wiki-page.md.tmpl` | Concept pages in `Concepts/`, person pages in `People/` |

Populate the `ADDITIONAL_WIKI_FOLDERS_*`, `SEED_*_COUNT` and `LOCATION*`
placeholders from the inputs above. Ingest rules: raw source frontmatter
(`people`/`author`/`topics`) must use wikilinks (never plain strings) so graph
edges connect, and every raw book folder pairs with a `Books/<Book>.md` summary
wikilinking the raw stem.

Verify: `grep -q "vault_type: wiki" "$VAULT/AGENTS.md"`, confirm `schema.md`,
`index.md` and `raw/_inbox/` exist (plus symlink if beside-skill), and confirm
zero `{{` tokens remain.
