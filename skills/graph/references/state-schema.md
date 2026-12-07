# State-File Schema

Canonical schema for `<stem>.state.yaml`. All paths resolve relative to the state file; hardcoded `/Users/<name>/` paths fail validation.

## `derive:` (optional)

Absent `derive:`, strings undergo zero substitution. Present, `today` (ISO date) plus loaded sources/hooks enter a substitution namespace.

- `sources: {NAME: rel/path.json}`: loaded via `json.load`.
- `hooks: {NAME: rel/module.py:func}`: calls `func()` with the hook folder on `sys.path`.
- `checks:` list of declarative checks (preferred) or legacy Python expressions (`on_fail: warn|break`, `message`):
  - `{sha256_file: rel/path, expected: "<hex>", on_fail: break, message: "..."}`
  - `{exists: rel/path, on_fail: break, message: "..."}`
  - `{json_path: "SOURCE.key", eq|gt|gte|lt|lte: <val>, on_fail: break}`
- Legacy f-string quoting (Python 3.9): use single quotes inside braces (`"{CS['a']['b']}"`) and quote YAML scalars starting with `{`.

## `meta:`

- **Required:** `title`, `lede`, `updated`, `pills` (`{label: value}`).
- **Optional:** `pills_hot` (list), `spec`, `notes`, `integration_branch`, `aria`, `maxlen`, `width_check: warn|break`, `legend`, `palette`, `palette_dark`.

## `layout:` and `edges:`

`layout:` is a list of stages (`stage`, `rows` of node lists). Optional top-level `edges: [{from: id_a, to: id_b}]` merges into node dependencies alongside per-node `dependencies:`. Cycles, duplicate IDs, dangling dependencies, and unknown statuses fail `b graph lint` and strict `render`.

| Node key | Notes |
|---|---|
| `id` | Required unique identifier for dependencies, leasing, and event logs. |
| `status` | `done`, `running`, `ready`, `queue`, `block`, `gate`, `fail` (`stale` is computed, never hand-written). |
| `label`, `sub`, `note`, `note2` | Card text lines. |
| `span` | `mid`, `wide`, `full` (single-node rows in Stages view). |
| `dependencies` | Upstream node IDs (all cross-stage edges render in DAG Layers and focus cones). |
| `owner` | Human owners (`owner`, `human`, `user`) route to `gates` instead of `actionable`. |
| `executor` | Optional typed executor: `script`, `model`, `fanout`, `gate`, `human`. |
| `lease` | Machine-managed by `b graph claim` (`worker`, `worktree`, `started_at`, `ttl_min`). |
| `acceptance` | String or list of release criteria. |
| `verify` | Ordered verification checks (`[{kind: script|reference|judge, cmd|rubric, max_retries}]`). |
| `spec`, `brief` | Relative path to node spec or brief. |
| `touches` | File paths/globs edited by this node; `claim` refuses overlaps with `running` nodes and `frontier` computes conflict-free `waves`. |
| `children`, `collapsed`, `branch_label` | Foldable sub-branch rows. |
| `output`, `inputs` | Content-hash staleness tracked in `<stem>.fingerprints.json` with transitive propagation across `done` dependents. |

## `sections:` (optional)

Rendered below the board: `callout` (`title`, `rows: [[term, def]]`), `table` (`title`, `head`, `rows`), `list` (`title`, `items`).

## Machine files and `b graph` outputs

- `<stem>.fingerprints.json`: SHA-256 input/output hashes (`check` and `frontier` never mutate it).
- `<stem>.events.jsonl`: append-only JSONL (`ts`, `node`, `from`, `to`, `actor`, `note`, optional `ruling`/`lease`), embedded into HTML for Event Replay.
- `b graph frontier --json`: exposes `counts`, `frontier`, `actionable`, `gates`, `running`, `waves`, and `overlap_warnings`.
