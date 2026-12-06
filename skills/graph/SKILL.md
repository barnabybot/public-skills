---
name: graph
version: 0.2.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Track a programme of work as a dependency graph of tasks and their status.
  Use for /graph, work graphs, project state, what is left to do, node status,
  blocked or stale work, gates awaiting a decision, and agent transition logs.
  Not for data charts.
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
fallback: >-
  If Python or PyYAML is unavailable, read the state YAML directly and report
  the graph as text: nodes by stage with status, then ready, gated, blocked and
  stale items. Never hand-edit the rendered HTML; leave it stale and say so.
---

# graph

One programme, one YAML state file (`<stem>.state.yaml`), one derived HTML
render (`<stem>.html`), one append-only transition log (`<stem>.events.jsonl`),
and machine-managed hashes (`<stem>.fingerprints.json`). Agents edit only
`.state.yaml`; never hand-edit `.html` or `.fingerprints.json`.

## Commands

Run `scripts/render-graph.py --help` for full options. Exit codes: `0` clean,
`1` check/schema failure, `5` (`--check` only) render drift or stale node.

```bash
python3 skills/graph/scripts/render-graph.py <programme>.state.yaml --actor <actor>
python3 skills/graph/scripts/render-graph.py <programme>.state.yaml --open
python3 skills/graph/scripts/render-graph.py <programme>.state.yaml --check
python3 skills/graph/scripts/render-graph.py <programme>.state.yaml --frontier --json
python3 skills/graph/scripts/selftest.py
```

- **T3 Code display:** render without `--open`, then pass `<stem>.html` to
  `html_preview` and `html_render`.
- **Browser display:** pass `--open` when a human will inspect the page in the
  default browser so visual layout defects are caught.
- **Location:** keep all four files beside the project (`derive:` resolves paths
  relative to `.state.yaml`; hardcoded user home paths are rejected).

## Statuses and invariants

Statuses: `done`, `ready`, `queue`, `block`, `gate`, `fail`, `stale`.
- Keep `gate` hand-set (explicit human decision). Never write `stale` by hand;
  `output:` + `inputs:` computes content-hash staleness automatically and
  rebuilding the output clears it.
- With `derive:` present, strings are evaluated as Python f-strings; use single
  quotes inside braces (`{CS['a']}`) for Python 3.9 compatibility. Without
  `derive:`, braces are literal.
- Text overflow is measured in pixels per box width (warns by default; set
  `meta.width_check: break` once clean). `meta.maxlen` is an optional cap.
- Always rerun the renderer with `--actor` after a status edit so
  `.events.jsonl` logs the transition.

## Authoring and draining a runnable graph

- **Schema:** see [references/state-schema.md](references/state-schema.md). Put
  locked decisions and test seams in `meta.spec` (and node `spec`), keeping card
  labels short. Demo fixture: [assets/demo.state.yaml](assets/demo.state.yaml).
- **Dependencies and slices:** add `dependencies` only for real blockers; size
  each node to one fresh context window with list-form `acceptance` checks;
  declare `touches` on shared files so `--frontier` flags overlaps.
- **Push gates right:** pair one early `gate` after the thin slice with one
  final `gate` before merge/publish.
- **Drain workflow:** read [references/run-frontier.md](references/run-frontier.md).
  Only the coordinator edits `.state.yaml`; route multi-worker dispatch through
  `orchestrator` and stop when `actionable` is empty.

## Error recovery

| Failure | Fix |
|---|---|
| Failing `derive` check or invalid YAML | Fix source data or expression before rerunning; use `--permissive` only while drafting, then verify strictly. |
| Pixel overflow warning or break | Shorten `label`, `sub` or `note`; move detail to `acceptance` or `meta.spec`. |
| Stale node blocking frontier | Rebuild the declared `output` from current `inputs` and rerun `render-graph.py`. |
| Overlapping `touches` in `--frontier` | Serialise colliding nodes in separate waves rather than running concurrent worktrees on shared files. |
