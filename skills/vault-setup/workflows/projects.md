# Projects Vault Scaffold

Scaffolds a time-bounded project vault organised around a cockpit (`00-*`..`04-*`)
and three lifecycle phases (`Planning/`, `Delivery/`, `Reporting/`).

## Type-specific inputs

- **Required:** `PROJECT_CONTEXT` (one paragraph), `PROJECT_TYPE` (`Assessment` | `Implementation` | `Review` | `Research` | `Other`), `PROJECT_LEAD`, `START_DATE` (default today), `TARGET_COMPLETION` (default +12 weeks), `STRUCTURE_AXIS` (`Workstreams` | `Modules` | `Business Lines`), `STRUCTURE_VALUES` (comma-separated list).
- **Optional (skip if absent):** `SPONSOR_NAME`, `COUNTERPARTY_NAME`, `CODE_NAMES` (`Alias = Meaning`), `EXTERNAL_PARTIES`, `NAMED_DELIVERABLES`, `KEY_ABBREVIATIONS`, `PROJECT_TEAM`.

## Folder tree

```bash
VAULT="${VAULTS_ROOT:-$HOME/vaults}/$VAULT_NAME"
mkdir -p "$VAULT"/{Planning,"Delivery/Meetings","Delivery/Correspondence","Delivery/Working Files",Reporting,People,Entities,Concepts,References,Deliverables,Attachments,Templates}
for item in $STRUCTURE_VALUES; do
  mkdir -p "$VAULT/Delivery/Analysis/$STRUCTURE_AXIS/$item"
done
```

## Templates (`../templates/projects/`)

| Template | Destination |
|---|---|
| `AGENTS.md.tmpl` | `$VAULT/AGENTS.md` |
| `log.md.tmpl` | `$VAULT/log.md` |
| `project-hub.md.tmpl` | `$VAULT/$VAULT_NAME.md` |
| `cockpit-00-start.md.tmpl` | `$VAULT/00 Start Here.md` |
| `cockpit-00-to-do.md.tmpl` | `$VAULT/00 To-Do.md` |
| `cockpit-01-dashboard.md.tmpl` | `$VAULT/01 Dashboard.md` |
| `cockpit-02-action-tracker.md.tmpl` | `$VAULT/02 Action Tracker.md` |
| `cockpit-03-decision-log.md.tmpl` | `$VAULT/03 Decision Log.md` |
| `cockpit-04-issues-risks-log.md.tmpl` | `$VAULT/04 Issues & Risks Log.md` |
| `phase-hub-planning.md.tmpl` | `$VAULT/Planning/Planning Hub.md` |
| `phase-hub-delivery.md.tmpl` | `$VAULT/Delivery/Delivery Hub.md` |
| `phase-hub-reporting.md.tmpl` | `$VAULT/Reporting/Reporting Hub.md` |
| `deliverable-stub.md.tmpl` | One per `NAMED_DELIVERABLES` in `$VAULT/Deliverables/` |
| `concept-stub.md.tmpl` | Optional seed concepts in `$VAULT/Concepts/` |
| `reference-stub.md.tmpl` | Optional starter reference in `$VAULT/References/` |

Verify: `grep -q "vault_type: projects" "$VAULT/AGENTS.md"`, confirm all cockpit
and phase hubs exist, and confirm zero `{{` tokens remain.
