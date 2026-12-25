---
name: graph
version: 0.4.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Design, run, and track dependency and workflow graphs. Use for /graph,
  repeatable end-to-end workflow automation, programme work graphs, frontier
  waves, open human gates, portfolio rollups, stale hashes, static Mermaid
  and optional Pele SVG export, Markdown tracker projection, and transition
  replay. Not for data charts.
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
fallback: >-
  If Python or PyYAML is unavailable, read the YAML directly and report nodes
  by stage with status, frontier, gates, blocked and stale items. Never
  hand-edit HTML; leave it stale and say so.
---

# graph

## Intake

**Graph type** - Which kind of graph is this?
- Workflow automation - Design, run, or hill-climb a repeatable deliverable pipeline (blueprint + per-run folder, typed nodes, 3-tier verification, bounded retries).
- Programme tracker - Track one multi-session project (`<stem>.state.yaml`) with dependencies, write-lock waves, critical path, and human gates.
- Portfolio inbox - Aggregate open gates, stale hashes, and running nodes across all live graphs into one decision cockpit.
- Markdown tracker bridge - Project a Markdown action tracker or decision log into a live graph without rewriting the vault to YAML.
- settled by: naming a repeatable workflow/blueprint, a `.state.yaml` project, portfolio/all gates, or a Markdown tracker file.

**Action** - What do you want to do right now?
- Create or redesign - Map a programme, or extract golden conventions, apply the 5 AI redesign levers, and scaffold checks.
- Run or drain - Execute or resume a workflow run, or drain the next conflict-free frontier wave on a programme graph.
- Inspect, decide, or replay - Render the HTML studio, stage gate rulings, trace blast radius, or scrub `.events.jsonl`.
- Hill-climb (improve) - Compare runs against golden references and logs across 5 root-cause buckets and test isolated fixes.
- settled by: action verb (`create`, `design`, `run`, `drain`, `check`, `review`, `open`, `decide`, `replay`, `improve`, `hill-climb`).

**Surface** - Which output do you want?
- Auto-match graph type (Recommended) - Match the view to the graph type (Workflow Studio, DAG + Waves, or Portfolio Inbox).
- Interactive HTML studio - Self-contained browser view with DAG Studio, Stages, Ledger, event replay, and HITL gate staging.
- CLI / JSON only - Emit machine-readable frontier, lint, receipts, or atomic CLI commands without HTML.
- settled by: `--json`, CLI-only wording, or naming a specific view.

## Commands

Run `python3 scripts/b_graph.py` directly (or wire it into your `b graph` wrapper; `scripts/render-graph.py` stays compatible). Exit codes: `0` clean, `1` lint, check, or export failure, `5` (`check`) drift or stale node.

```bash
python3 scripts/b_graph.py lint <p>.state.yaml --json
python3 scripts/b_graph.py render <p>.state.yaml --actor <actor> [--open]
python3 scripts/b_graph.py export-svg <p>.state.yaml [--out <path.svg>] [--mmd <path.mmd>] [--brand editorial] [--mmd-only] [--dry-run] [--json]
python3 scripts/b_graph.py check <p>.state.yaml
python3 scripts/b_graph.py frontier <p>.state.yaml --json
python3 scripts/b_graph.py claim <p>.state.yaml <id> --worker <model> [--worktree <path>]
python3 scripts/b_graph.py complete <p>.state.yaml <id> --actor <actor> --note "<evidence>"
python3 scripts/b_graph.py decide <p>.state.yaml <id> --ruling approve|hold|rework --actor owner --note "<why>"
python3 scripts/b_graph.py replay <p>.state.yaml --limit 30
python3 scripts/b_graph.py portfolio --json [--html <out.html>]
python3 scripts/b_graph.py import-md <tracker.md> --out <out.state.yaml>
```

- **Optional CLI on PATH:** symlink `scripts/b_graph.py` onto `PATH` (for example `ln -s ~/.agents/skills/graph/scripts/b_graph.py ~/.local/bin/wgraph`, avoiding bare `graph` which clashes with GNU `plotutils`) or front it with a thin Home CLI (`b graph`) so copied commands run from any folder.
- **Static export:** `export-svg` writes a Mermaid `.mmd` file and, when Node and the optional `pele` package are available, a styled SVG. `--mmd-only` and `--dry-run` never call Node or Pele. Install Pele yourself and point `PELE_MODULE_PATH` at `pele/dist/pele.js`, or place `node_modules/pele` beside `scripts/`. The public palette is `editorial`.
- **Display:** render without `--open` inside an embedded preview host, or pass `--open` to view in a browser.
- **Placement:** keep `.state.yaml`, `.html`, `.events.jsonl`, and `.fingerprints.json` beside the project (hardcoded `/Users/<name>/` paths fail).

## Modes and invariants

- **Statuses:** `done`, `running`, `ready`, `queue`, `block`, `gate`, `fail`, `stale`. Mutate via `claim|complete|decide` (`fcntl.flock` atomic locking).
- **Hard DAG lint:** cycles, duplicate IDs, dangling deps, and unknown statuses fail (`--permissive` downgrades while drafting).
- **Transitive staleness:** `output:` + `inputs:` computes SHA-256 staleness and propagates across `done` dependents.
- **References:** [references/state-schema.md](references/state-schema.md) (schema and checks), [references/run-frontier.md](references/run-frontier.md) (waves), and [references/workflow-mode.md](references/workflow-mode.md) (repeatable workflows).

## Error recovery

- **Lint or check failure:** run `python3 scripts/b_graph.py lint <p>.state.yaml --json` to fix cycles, dangling deps, or bad paths (`--permissive` while drafting).
- **SVG export needs Pele:** rerun with `--mmd-only` or `--dry-run`, or set `PELE_MODULE_PATH` to `pele/dist/pele.js`.
- **Stale node or touch collision:** rebuild declared `output` from current `inputs`, or serialise overlapping waves shown by `frontier`.
