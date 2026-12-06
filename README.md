# public-skills

**Agentic engineering for knowledge workers on the command line.**
By [Barnaby Robson](https://barnabyrobson.org/) · Individual ZIPs and visual guides at [barnabyrobson.org/downloads](https://barnabyrobson.org/downloads/).

Nine portable skills and a unified [Home Repo `AGENTS.md`](AGENTS.md) starter for running T3 Code, Claude Code, Codex, Antigravity or other CLI agents on analysis, research, writing and multi-agent delivery. Each downloadable archive links back to its source commit here.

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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orchestrator-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/orchestrator-light.webp">
  <img alt="One goal, coordinated agents: orchestrator delegating parallel worktrees and clean handoffs" src="assets/orchestrator-light.webp">
</picture>

| Skill | Purpose |
|---|---|
| [`vault-setup`](skills/vault-setup/) | Scaffolds all five vault types with folder trees, templates and `AGENTS.md` |
| [`recall`](skills/recall/) | Recalls past work from `$AGENT_NOTES/Sessions/` and native Claude Code / Codex transcripts |
| [`session-intelligence`](skills/session-intelligence/) | Mines multi-runtime traces and `$AGENT_NOTES` notes into an automation roadmap (`index.html`) and portrait (`life.html`) |
| [`model-routing`](skills/model-routing/) | Stdlib model routing across T3 Code and CLI with circuit breakers and automated 2-hop takeovers |
| [`orchestrator`](skills/orchestrator/) | Explicit-only coordinator for multi-item queues, parallel fan-outs and session handoffs |
| [`graph`](skills/graph/) | Renders a YAML work graph into interactive HTML with staleness detection and read-only `--frontier` drain mode |
| [`editorial-review`](skills/editorial-review/) | Six-lens prose, argument and visual review backed by `voice_lint.py` lexical and STE style checks |
| [`skill-manager`](skills/skill-manager/) | Skill authoring specs, pre-ship checklist, Bash validator and portable multi-runtime whole-tree audit |
| [`hygiene`](skills/hygiene/) | Five-pillar repository hygiene sweep: Git/hooks, comment burn-down, 150-run CI audit, architecture debt and safety audit |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/model-routing-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/model-routing-light.webp">
  <img alt="Right model, every task: model-routing preflight health checks and automated takeover" src="assets/model-routing-light.webp">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="skills/graph/assets/preview-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="skills/graph/assets/preview-light.png">
  <img alt="Interactive graph render of a sample website relaunch in monochrome and Dossier Red" src="skills/graph/assets/preview-light.png">
</picture>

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

4. Adopt the unified Home Repo `AGENTS.md` by symlinking `<your-home-repo>/AGENTS.md` to `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md` (keeping root `CLAUDE.md` and `GEMINI.md` linked to `AGENTS.md`). In a private Home Repo, front recurring scripts behind one thin `PATH` wrapper (`b <domain> <verb>`, discoverable via `b --help`) so agents avoid long hardcoded command lists. See [AGENTS.md](AGENTS.md) for setup, tooling discovery and child templates.
5. For Codex CLI, enable `default_mode_request_user_input = true` under `[features]` in `~/.codex/config.toml` for native intake menus.

## Dependencies and assumptions

- **Python 3 stdlib + Bash only** for eight of the nine skills (`model-routing`, `orchestrator`, `session-intelligence`, `editorial-review`, `hygiene`, `vault-setup`, `skill-manager`, and `recall` core). `gh` is optional for remote CI runs in `hygiene`; `networkx` and `pyvis` are optional for `recall` graph mode.
- **Only `graph` requires PyYAML** (`python3 -m pip install --user PyYAML`).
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
