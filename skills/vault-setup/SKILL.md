---
name: vault-setup
version: 1.0.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Set up a Markdown knowledge vault. Use for /vault-setup, a new personal,
  projects, operations, agents or wiki vault, scaffolding, templates or search
  registration.
fallback: >-
  If a search tool is unavailable, collapse to REGISTER_SEARCH=no, scaffold the
  vault, record the skip in log.md, drop the collection verify check and tell
  the user registration is pending. If date is unavailable, use the session date
  for CREATED so zero {{TOKEN}} placeholders remain.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
disable-model-invocation: true
---

# vault-setup

Scaffold a Markdown knowledge vault (`VAULTS_ROOT`, default `~/vaults`) with
folder tree, root `AGENTS.md` and starter templates. Works in Obsidian or any
Markdown editor. Type workflows live in `workflows/<type>.md` with templates in
`templates/<type>/`.

## Intake

One panel before any other read. Skip settled items and state your reading
above the panel. Read the chosen `workflows/<type>.md` next.

**Type** - What kind of vault?
- Personal - clippings, references and optional daily notes (`workflows/personal.md`)
- Projects - time-bounded project with cockpit and three phases (`workflows/projects.md`)
- Operations - continuing team methods, proposals and meetings (`workflows/operations.md`)
- System-maintained - Agents (`workflows/agents.md`) or Wiki (`workflows/wiki.md`), chosen next
- settled by: named type; project/code name (Projects); team/practice (Operations); "wiki" or "agents"

**Search** - Register with a search index?
- Now - add and embed the collection after scaffolding
- Later - scaffold only
- settled by: "no search" or "register later" (Later); host with no search tool (Later)

**Files** - What will the vault hold?
- Markdown only - default sync toggles
- Mixed - non-Markdown outputs (JSON, spreadsheets, HTML); enable full-file sync per device and note in `log.md`
- settled by: non-Markdown artefacts named in the request (Mixed)

**Writes** - When should files be written?
- Show first - print path, folder tree and substitutions and wait for go
- Create now - write tree, `AGENTS.md` and starter files immediately
- settled by: "just create it" or "go ahead" (Create now)

Follow-up text fields (one message after the panel): `VAULT_NAME`, one-sentence
purpose, optional `SEARCH_COLLECTION` (defaults to lowercased `VAULT_NAME`),
plus the chosen workflow's type-specific inputs.

## Shared scaffolding contract

1. Read `workflows/<type>.md` and gather any unsettled type-specific inputs in
   one panel + one text message.
2. Confirm destination `$VAULT="${VAULTS_ROOT:-$HOME/vaults}/$VAULT_NAME"` (must
   not overwrite an existing vault; if **Show first**, wait for go).
3. Run the workflow's `mkdir -p` tree command.
4. Copy and substitute `{{TOKEN}}` placeholders from `templates/<type>/*.tmpl`
   (`CREATED=$(date +%F)`). Verify zero unresolved `{{` tokens remain.
5. Add `CLAUDE.md -> AGENTS.md` and `GEMINI.md -> AGENTS.md` relative symlinks
   only if the host requires them.
6. Register search collection if `Search = Now`; otherwise set
   `{{SEARCH_REGISTERED}}` to `no`.
7. Verify with `grep -q "vault_type: <type>" "$VAULT/AGENTS.md"`, confirm zero
   `{{` tokens, and report created paths plus any pending sync/search steps.

## Error recovery

- Existing target directory: stop and ask for a new name or path; never clobber.
- Missing search CLI: proceed with `REGISTER_SEARCH=no` and report pending indexing.
- Unresolved `{{TOKEN}}` after render: fix substitution before reporting done.
