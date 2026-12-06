# State-File Schema

Canonical schema for `<stem>.state.yaml`. All paths resolve relative to the state
file; hardcoded user home paths fail validation.

## `derive:` (optional)

Absent `derive:`, strings undergo zero substitution. Present, `today` (ISO date)
plus loaded sources/hooks enter an f-string namespace applied to every string
containing `{`.

- `sources: {NAME: rel/path.json}` - loaded via `json.load`.
- `hooks: {NAME: rel/module.py:func}` - calls `func()` with the hook's folder on `sys.path`.
- `checks: [expr | {expr, on_fail: warn|break, message}]` - breaking failures write nothing and exit `1` (`--permissive` downgrades breaks to warnings).
- **Quoting (Python 3.9):** use single quotes inside braces (`"{CS['a']['b']}"`) and quote any YAML scalar starting with `{`.

## `meta:`

- **Required:** `title`, `lede` (inline HTML allowed), `updated` (usually `"{today}"`), `pills` (`{label: value}`).
- **Optional:** `pills_hot` (list), `spec`, `notes`, `integration_branch`, `aria`, `maxlen` (char cap), `width_check: warn|break` (pixel overflow guard), `legend` (`{status: label}`), `palette`, `palette_dark`.

## `layout:`

List of stages (`stage`, optional `seq_note`, `rows` of node lists). A stage
starting with `·` renders as an aside with a dashed connector.

| Node key | Notes |
|---|---|
| `id` | Required for event logging and dependencies. |
| `status` | `done`, `ready`, `queue`, `block`, `gate`, `fail` (`stale` is computed, never hand-written). |
| `label`, `sub`, `note`, `note2` | Card lines (checked against box pixel width). |
| `span` | `mid` (8 cols), `wide` (10 cols), `full` (12 cols); single-node rows only. |
| `dependencies` | Upstream node IDs (also auto-parsed from `Depends:` notes or dependency tables). |
| `owner` | Human owners (`human`, `user`) route to `gates` instead of `actionable`. |
| `acceptance` | String or list of strings (normalised to a list in `--frontier --json`). |
| `spec`, `brief` | Relative path to node spec/brief. |
| `touches` | File paths/globs edited by this node; `--frontier` warns on overlaps across actionable nodes. |
| `role` | `worker` or `checker` override. |
| `children`, `collapsed`, `branch_label` | Foldable sub-branch rows (`collapsed: true` by default). |
| `output`, `inputs` | Enables content-hash staleness in `<stem>.fingerprints.json`. |

## `sections:` (optional)

Rendered below the graph in order: `callout` (`title`, `rows: [[term, def]]`),
`table` (`title`, `head`, `rows`), `list` (`title`, `items`).

## Machine files and `--frontier --json`

- `<stem>.fingerprints.json`: stores input/output SHA-256 hashes per `output`-bearing node. Unchanged output + changed inputs -> `stale`; rebuilding output re-blesses automatically. `--check` and `--frontier` never mutate it.
- `<stem>.events.jsonl`: append-only JSONL (`ts`, `node`, `from`, `to`, `actor`, `note`). Unchanged renders append nothing.
- `--frontier --json`: read-only JSON exposing `state_file`, `title`, `spec`, `notes`, `integration_branch`, `counts`, `frontier`, `actionable`, `gates` and `overlap_warnings`. Upstream `stale` nodes block downstream nodes from entering the frontier.
