# public-skills

**Agentic engineering for knowledge workers on the command line.**
By [Barnaby Robson](https://barnabyrobson.org/) · Visual overview at [barnabyrobson.org/skills](https://barnabyrobson.org/skills/).

Eighteen portable skills and a unified [Home Repo `AGENTS.md`](AGENTS.md) starter for running T3 Code, Claude Code, Codex, Antigravity or other CLI agents on analysis, research, writing and multi-agent delivery.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/agents-dark.webp">
    <source media="(prefers-color-scheme: light)" srcset="assets/agents-light.webp">
    <img alt="Every task starts with a unified AGENTS.md routing to projects, skills, CLI tools and session memory" src="assets/agents-light.webp" width="520">
  </picture>
</p>

## Operating principles

1. **One open harness across providers.** Store skills and rules once in Git and symlink them into `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, `~/.cursor/skills/`, plus `AGENTS.md`, `CLAUDE.md` and `GEMINI.md`.
2. **Sync across machines.** Keep your Home Repo in Git and Markdown vaults in a synced folder so every host shares instructions, skills and session history.
3. **Separate personal and work.** Run a separate Home Repo on a work laptop and bridge only scrubbed portable skills. Enforce the Boundary Rule and Leaving Test.
4. **Separate repos, vaults and scratch.** Keep Git repos in `~/Repos/`, vaults in `$VAULTS_ROOT` (e.g. `~/vaults/`), and throwaway renders in `~/Scratch/YYYY-MM-DD/`. Never nest Git inside a synced vault.
5. **Convert recurring sources to Markdown.** Convert PDFs, decks, spreadsheets and web pages once into clean Markdown (or HTML when layout matters) and keep originals in `raw/`.
6. **Enforce ceilings in code.** Keep every `SKILL.md` at or under 100 lines and back hygiene, leak checks, comment ratchets and doc byte budgets with CI validators rather than longer prose reminders.

## Context architecture

| Layer | Location | Holds |
|---|---|---|
| Instructions | `AGENTS.md` (`CLAUDE.md` / `GEMINI.md` symlinks) | Local paths, boundaries, style, verification |
| Personal vault | `$VAULTS_ROOT/<personal>` | Clippings, references, daily notes |
| Projects vault | `$VAULTS_ROOT/<project>` | Time-bounded delivery, cockpit, decisions; closes on completion |
| Operations vault | `$VAULTS_ROOT/<ops>` | Continuing team methods, proposals, meeting records |
| Wiki vault | `$VAULTS_ROOT/<wiki>` | LLM-compiled knowledge built incrementally from raw sources |
| Agents vault | `$AGENT_NOTES` | Session notes, handoff briefs, audits and skill evidence |

## Skill catalogue

| Bucket | Skill | Purpose | Source |
|---|---|---|---|
| Context Engineering | [`vault-setup`](#vault-setup) | Scaffolds all five vault types with folder trees, templates and `AGENTS.md` | [`skills/vault-setup/`](skills/vault-setup/) |
| Context Engineering | [`ingest`](#ingest) | Converts PDFs (Marker/Surya), Office files (MarkItDown) and raw emails into clean Markdown | [`skills/ingest/`](skills/ingest/) |
| Context Engineering | [`recall`](#recall) | Recalls past work from `$AGENT_NOTES/Sessions/` and native Claude Code / Codex transcripts | [`skills/recall/`](skills/recall/) |
| Context Engineering | [`session-intelligence`](#session-intelligence) | Mines multi-runtime traces and `$AGENT_NOTES` notes into an automation roadmap (`index.html`) and portrait (`life.html`) | [`skills/session-intelligence/`](skills/session-intelligence/) |
| Multi-Agent Delivery | [`model-routing`](#model-routing) | Stdlib model routing across T3 Code and CLI with circuit breakers and automated 2-hop takeovers | [`skills/model-routing/`](skills/model-routing/) |
| Multi-Agent Delivery | [`orchestrator`](#orchestrator) | Explicit-only coordinator for multi-item queues, parallel fan-outs and session handoffs | [`skills/orchestrator/`](skills/orchestrator/) |
| Multi-Agent Delivery | [`graph`](#graph) | Designs, runs, and tracks dependency and workflow graphs (`b_graph.py` CLI, DAG Studio, Portfolio Gate Inbox, stale hashes, frontier waves, and static Mermaid or optional Pele SVG export) | [`skills/graph/`](skills/graph/) |
| Shaping & Productivity | [`ambition`](#ambition) | Opt-in pre-flight reframing that upgrades a draft brief along Altitude, Depth and Range before execution | [`skills/ambition/`](skills/ambition/) |
| Shaping & Productivity | [`storyboard`](#storyboard) | Shapes raw notes, links and handoffs into an approved spine, claim list, arc and source-fact map before drafting | [`skills/storyboard/`](skills/storyboard/) |
| Shaping & Productivity | [`show-me`](#show-me) | Explains an idea, comparison or change through one dominant visual and minimal prose with a stdlib loopback previewer | [`skills/show-me/`](skills/show-me/) |
| Writing & Visuals | [`tufte`](#tufte) | Tufte data-story judgement, monochrome-plus-accent HTML/SVG chart rules, library adapters and review checklist | [`skills/tufte/`](skills/tufte/) |
| Writing & Visuals | [`editorial-review`](#editorial-review) | Six-lens prose, argument and visual review backed by `voice_lint.py` lexical and STE style checks | [`skills/editorial-review/`](skills/editorial-review/) |
| Writing & Visuals | [`simplify`](#simplify) | Rewrites prose into ASD-STE100 Simplified Technical English backed by `number_audit.py` number preservation | [`skills/simplify/`](skills/simplify/) |
| Maintenance | [`guard`](#guard) | Shared `PreToolUse` shell deny list blocking catastrophic commands for autonomous agents | [`skills/guard/`](skills/guard/) |
| Maintenance | [`skill-creator`](#skill-creator) | Skill authoring specs, intake contract, Bash validator, enterprise metadata checks and small-CLI lint | [`skills/skill-creator/`](skills/skill-creator/) |
| Maintenance | [`skill-reviewer`](#skill-reviewer) | Read-only pre-ship review of one skill or one diff against the checklist | [`skills/skill-reviewer/`](skills/skill-reviewer/) |
| Maintenance | [`skill-audit`](#skill-audit) | Portable seven-dimension whole-tree audit, naming checks and harness symlink checks | [`skills/skill-audit/`](skills/skill-audit/) |
| Maintenance | [`hygiene`](#hygiene) | Five-pillar repository hygiene sweep across Git/hooks, ratchets, 150-run CI audits, debt and agent safety | [`skills/hygiene/`](skills/hygiene/) |

### Context Engineering

#### vault-setup

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/vault-setup-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/vault-setup-light.webp">
  <img alt="Five Markdown vault types (Personal, Projects, Operations, Wiki, Agents) with folder trees and AGENTS.md instruction files" src="assets/vault-setup-light.webp">
</picture>

Scaffolds a Markdown knowledge vault for Personal, Projects, Operations, Wiki or Agents work. Each type carries its own folder tree, starter templates and root `AGENTS.md`. Read [`skills/vault-setup/SKILL.md`](skills/vault-setup/SKILL.md).

#### ingest

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ingest-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/ingest-light.webp">
  <img alt="Turn messy files into clean Markdown: PDFs via Marker/Surya, Office via MarkItDown, and emails with originals preserved" src="assets/ingest-light.webp">
</picture>

Converts local PDFs, Microsoft Office files (`.docx`, `.pptx`, `.xlsx`, `.xls`, `.msg`) and raw emails into clean Markdown once rather than re-parsing originals. PDF runs use on-device Marker/Surya with a host-wide RAM lock and optional Ollama refinement; Office runs use MarkItDown. Read [`skills/ingest/SKILL.md`](skills/ingest/SKILL.md).

#### recall

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/recall-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/recall-light.webp">
  <img alt="Past agent sessions condensed across temporal, topic and graph modes into decisions, open work and the One Thing next step" src="assets/recall-light.webp">
</picture>

Loads past-work memory in temporal, topic or graph mode. Reads session notes under `$AGENT_NOTES/Sessions/` first, expands native Claude Code or Codex transcripts when detail is missing, and finishes with one concrete next step. Read [`skills/recall/SKILL.md`](skills/recall/SKILL.md).

#### session-intelligence

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/session-intelligence-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/session-intelligence-light.webp">
  <img alt="Multi-runtime agent traces mined and quote-verified into an automation roadmap, working portrait and WikiSkill patches" src="assets/session-intelligence-light.webp">
</picture>

Mines local traces across Claude Code, Codex, Grok, Muse and Antigravity alongside `$AGENT_NOTES` session notes into a verbatim-verified automation roadmap (`index.html`), working portrait (`life.html`) and WikiSkill pattern patches. Read [`skills/session-intelligence/SKILL.md`](skills/session-intelligence/SKILL.md).

### Multi-Agent Delivery

#### model-routing

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/model-routing-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/model-routing-light.webp">
  <img alt="Model-routing classifies simple and complex tasks to fit-for-purpose models and fails over automatically when a limit hits" src="assets/model-routing-light.webp">
</picture>

Routes each task category to the best eligible model across T3 Code and CLI hosts using Python 3 stdlib only. Runs preflight checks, tracks 20-minute provider circuit breakers and triggers automated 2-hop takeovers preserving worktrees when a limit hits. Read [`skills/model-routing/SKILL.md`](skills/model-routing/SKILL.md).

#### orchestrator

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orchestrator-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/orchestrator-light.webp">
  <img alt="An orchestrator dispatches parallel isolated worktree workers, cross-model review and clean 30%-context handoffs" src="assets/orchestrator-light.webp">
</picture>

Explicit-only coordinator for multi-item queues, multi-repo work, parallel worktree fan-outs and cross-provider review batches. Delegates via thin pointer briefs, calls `model-routing` for preflight and takeover, and writes handoff briefs at 30% context usage or 300k tokens. Read [`skills/orchestrator/SKILL.md`](skills/orchestrator/SKILL.md).

#### graph

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/graph-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/graph-light.webp">
  <img alt="A programme dependency graph tracks frontier readiness, human gates and content-hash stale deliverables" src="assets/graph-light.webp">
</picture>

Designs, runs, and tracks dependency and workflow graphs across four modes (repeatable workflow automation with 3-tier verification and `workflow-design`, programme work graphs, cross-programme Portfolio Gate Inbox, and Markdown tracker projection) rendered to interactive HTML in monochrome and Dossier Red with atomic `claim|complete|decide` locking, transitive SHA-256 staleness, event replay, and static Mermaid export. Optional Pele SVG rendering needs Node and a local `pele` install; `--mmd-only` needs neither. Read [`skills/graph/SKILL.md`](skills/graph/SKILL.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="skills/graph/assets/preview-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="skills/graph/assets/preview-light.png">
  <img alt="Interactive graph render of a sample website relaunch in monochrome and Dossier Red" src="skills/graph/assets/preview-light.png">
</picture>

### Shaping & Productivity

#### ambition

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ambition-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/ambition-light.webp">
  <img alt="Upgrade the brief before you build: diagnose the binding cap, draft Altitude, Depth and Range options with outside tests, and stop at a hard gate" src="assets/ambition-light.webp">
</picture>

Opt-in pre-flight reframing that diagnoses the binding cap in a draft task or brief and drafts upgraded options along Altitude, Depth and Range. Stops at a hard gate until you pick a direction. Adapted from Felix Rieseberg's essay on ambition with models. Read [`skills/ambition/SKILL.md`](skills/ambition/SKILL.md).

#### storyboard

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/storyboard-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/storyboard-light.webp">
  <img alt="Shape messy notes into an approved arc: spine claim, 3-7 sourced claims, three-beat arc and sign-off before drafting" src="assets/storyboard-light.webp">
</picture>

Shapes raw notes, links, clips, transcripts or structured research handoffs into an approved article plan before drafting. Walks eight one-question stages across surface, spine claim, 3 to 7 sourced claims, three-beat arc, length and source-fact map, then hands off cleanly to optional sibling `simplify` or `editorial-review`. Read [`skills/storyboard/SKILL.md`](skills/storyboard/SKILL.md).

#### show-me

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/show-me-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/show-me-light.webp">
  <img alt="One clear visual beats a wall of prose: dominant visual, named arrows and state changes, standalone HTML preview" src="assets/show-me-light.webp">
</picture>

Explains a concept, comparison or change through one dominant visual and minimal prose. Prefers inline Mermaid, inline preview or optional sibling `tufte` for dense quantitative data, falls back to self-contained HTML with clean monochrome-plus-accent visual craft, and ships `scripts/local_preview.py` (Python 3 stdlib) for `127.0.0.1` loopback previews. Read [`skills/show-me/SKILL.md`](skills/show-me/SKILL.md).

### Writing & Visuals

#### tufte

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/tufte-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/tufte-light.webp">
  <img alt="Make the data carry the claim: assertive title, grey-first series with one accent protagonist, direct labels and clean range-frame axes" src="assets/tufte-light.webp">
</picture>

Applies Tufte data-story judgement over a monochrome-plus-single-accent palette with a pre-ship review checklist. Covers HTML/SVG charts, Tufte CSS documents, Recharts, ECharts, Chart.js, matplotlib and Plotly. Adapted from `caylent/tufte-data-viz` and `edwardtufte/tufte-css`. Read [`skills/tufte/SKILL.md`](skills/tufte/SKILL.md).

#### editorial-review

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/editorial-review-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/editorial-review-light.webp">
  <img alt="Six-lens editorial review backed by voice_lint.py returns a verdict, ranked Top 3 Fixes and quoted rewrites" src="assets/editorial-review-light.webp">
</picture>

Reviews prose and argument through six lenses covering structure and lede, argument quality, thought leadership, prose quality, AI voice hygiene via `voice_lint.py`, and visual/data quality. Returns a verdict, ranked Top 3 Fixes and quoted rewrites. Read [`skills/editorial-review/SKILL.md`](skills/editorial-review/SKILL.md).

#### simplify

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/simplify-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/simplify-light.webp">
  <img alt="Plain English, zero invented claims: finding first, Simplified Technical English pass, voice_lint.py and number_audit.py" src="assets/simplify-light.webp">
</picture>

Rewrites analytical, formal, note or essay prose into ASD-STE100 Simplified Technical English. Leads with the finding, preserves every number via `scripts/number_audit.py` with zero invented figures, and pairs optionally with sibling `editorial-review/scripts/voice_lint.py --ste`. Read [`skills/simplify/SKILL.md`](skills/simplify/SKILL.md).

### Maintenance

#### guard

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/guard-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/guard-light.webp">
  <img alt="Block disasters before they run: PreToolUse hook deny-dangerous.sh blocks destructive wipes and credential leaks while allowing safe local shell commands" src="assets/guard-light.webp">
</picture>

Shared `PreToolUse` shell deny list (`deny-dangerous.sh` and `dangerous-patterns.txt`) blocking irreversible destruction, raw disk writes, remote Git history rewrites, remote ref deletion and keychain exfiltration. Keeps recoverable local commands allowed and ships an installer plus `test-guard.sh`. Read [`skills/guard/SKILL.md`](skills/guard/SKILL.md).

#### skill-creator

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/skill-manager-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/skill-manager-light.webp">
  <img alt="A bloated prompt reorganised into a lean SKILL.md under 100 lines with references, workflows and scripts" src="assets/skill-manager-light.webp">
</picture>

Authors portable skill folders, keeping every `SKILL.md` at or under 100 lines while moving detail into `references/`, `workflows/` and `scripts/`. Ships `validate.sh` (with opt-in `--enterprise` YAML metadata checks via `check_metadata.py`), `cli_lint.py`, the intake contract and the small-CLI standard. Read [`skills/skill-creator/SKILL.md`](skills/skill-creator/SKILL.md).

#### skill-reviewer

Reads one skill or one branch diff and returns findings with path evidence. Runs `skills/skill-creator/scripts/validate.sh`, then the human-judgement items in `references/review-checklist.md`. Makes zero edits and hands fixes to `skill-creator`. Read [`skills/skill-reviewer/SKILL.md`](skills/skill-reviewer/SKILL.md).

#### skill-audit

Scores every `SKILL.md` in a skills tree on seven dimensions, checks naming, and confirms harness symlinks. `scripts/skill_audit.py` stays read-only unless you pass an output path. Lane export and employer scrubbing stay outside this skill. Read [`skills/skill-audit/SKILL.md`](skills/skill-audit/SKILL.md).

#### hygiene

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hygiene-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/hygiene-light.webp">
  <img alt="A read-only five-pillar repository hygiene sweep audits Git hooks, ratchets, 150-run CI noise, debt and agent safety" src="assets/hygiene-light.webp">
</picture>

Runs read-only post-event and weekly five-pillar hygiene sweeps across one repository or a full fleet covering Git state and under-9-second hooks, binary and code-comment ratchets, 150-run CI speed and cost audits, architecture debt triage and agent safety audits. Read [`skills/hygiene/SKILL.md`](skills/hygiene/SKILL.md).

## Getting started

1. Install T3 Code or an agent CLI (Claude Code, Codex, Gemini CLI, Grok CLI), plus [Obsidian](https://obsidian.md) or any Markdown editor.
2. Clone once and link skills into the global folders your harnesses read:

```bash
mkdir -p ~/Repos
git clone https://github.com/barnabybot/public-skills.git ~/Repos/public-skills
for target in ~/.agents/skills ~/.claude/skills ~/.codex/skills ~/.cursor/skills; do
  mkdir -p "$target"
  for d in ~/Repos/public-skills/skills/*/; do
    n=$(basename "$d")
    [ -e "$target/$n" ] || ln -s "$d" "$target/$n"
  done
done
```

3. Set `$AGENT_NOTES` in `~/.zshenv` so `recall`, `session-intelligence` and `orchestrator` share one root:

```bash
export AGENT_NOTES="$HOME/vaults/Agents"  # defaults to ~/agent-notes
```

4. Adopt the unified Home Repo `AGENTS.md` by symlinking `<your-home-repo>/AGENTS.md` to `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md` (keeping root `CLAUDE.md` and `GEMINI.md` linked to `AGENTS.md`). See [AGENTS.md](AGENTS.md) for setup, tooling discovery and child templates.
5. **Optional thin `PATH` CLI:** Every skill script runs standalone with zero install and is marked executable (`0755`). If you use several skills from project folders, symlink one script onto `PATH` (for example `ln -s ~/.agents/skills/graph/scripts/b_graph.py ~/.local/bin/wgraph`, avoiding bare `graph` which clashes with GNU `plotutils`), or drop a thin dispatcher in `~/.local/bin/h` (`chmod +x ~/.local/bin/h`) matching your `AGENTS.md`:

```bash
#!/usr/bin/env bash
set -euo pipefail
S="${SKILLS_DIR:-$HOME/.agents/skills}"
cmd="${1:-help}"; shift || true
case "$cmd" in
  graph)    exec "$S/graph/scripts/b_graph.py" "$@" ;;
  route)    exec "$S/model-routing/scripts/preflight.py" "$@" ;;
  recall)   exec "$S/recall/scripts/recall-day.py" "$@" ;;
  sessions) exec "$S/session-intelligence/scripts/runner.py" "$@" ;;
  ingest)   exec "$S/ingest/scripts/convert.py" "$@" ;;
  lint)     exec "$S/editorial-review/scripts/voice_lint.py" "$@" ;;
  hygiene)  exec "$S/hygiene/scripts/ci_audit.py" "$@" ;;
  show)     exec "$S/show-me/scripts/local_preview.py" "$@" ;;
  skill)    exec "$S/skill-audit/scripts/skill_audit.py" "$@" ;;
  *) echo "usage: $(basename "$0") <graph|route|recall|sessions|ingest|lint|hygiene|show|skill> [args]" ;;
esac
```

6. For Codex CLI, enable `default_mode_request_user_input = true` under `[features]` in `~/.codex/config.toml` for native intake menus.

## Dependencies and assumptions

- **Python 3 stdlib + Bash only** for fifteen of the eighteen skills (`vault-setup`, `recall` core, `session-intelligence`, `model-routing`, `orchestrator`, `ambition`, `storyboard`, `show-me`, `tufte`, `editorial-review`, `simplify`, `skill-creator`, `skill-reviewer`, `skill-audit`, and `hygiene`). `gh` is optional for remote CI runs in `hygiene`; `networkx` and `pyvis` are optional for `recall` graph mode.
- **`guard` requires `jq`** on `PATH` for JSON hook parsing (plus Bash and `grep -E`).
- **`graph` requires PyYAML** (`python3 -m pip install --user PyYAML`). Static SVG export also accepts optional Node.js and the `pele` package (`PELE_MODULE_PATH` pointing at `pele/dist/pele.js`). `--mmd-only` needs neither.
- **`ingest` uses optional local converters per format:** `marker-pdf` (`marker_single`) for PDFs (with optional local Ollama for `--quality` and `--caption`) and `markitdown >= 0.1.6` for Office files. Email conversion uses no external binary.
- **Placeholder routing catalogue:** `skills/model-routing/references/routing-catalog.json` ships sample `provider_a` IDs and intentionally invalid `provider_b` IDs so an unconfigured second provider fails loudly. Edit both `SKILL.md` and `routing-catalog.json` before real dispatch.

## Verify

Run the local verification suite (mirrored by CI):

```bash
./.agents/skills/verify-public-skills/scripts/validate-all
python3 scripts/check_public_hygiene.py --repo .
bash .githooks/pre-push
```

## Licence

Not yet set. Ask before reusing this in something you ship.
