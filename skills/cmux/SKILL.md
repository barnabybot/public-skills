---
name: cmux
version: 0.3.0
description: >-
  Manage cmux workspaces and browser panes. Use for spawn, spin up, dispatch,
  restore sessions, cmux status, workspace screens or opening local HTML in the
  cmux browser.
fallback: >-
  If cmux is unavailable, write the prompt or handoff file under
  $AGENT_NOTES/Sessions/Handoffs/ and tell the user the workspace could not be
  opened.
---

# cmux

Raw cmux workspace, relay and browser-pane mechanics. For multi-worker
coordination, use `orchestrator`; for model selection, preflight and takeover,
use `model-routing` (`skills/model-routing/scripts/preflight.py` / `resolve.py`).

## Scripts

Run `--help` on any script for exact flags. Never replace `scripts/close-workspace.sh`
with raw `cmux close-workspace` (which leaves session notes stuck `in-progress`
and breaks group anchors).

| Script | Purpose |
|---|---|
| `scripts/spawn-workspace.sh` | Resolve tier/model via `model-routing/scripts/resolve.py`, launch agent with auto-approve flags, inherit caller group without focus steal, write session note under `$AGENT_NOTES/Sessions/`. |
| `scripts/close-workspace.sh` | Retain anchors and managed headers, close workspace by stable UUID, mark open session notes `done` with `ended:`. Supports `--exit-idle-codex <UUID> <note>` after verifying predecessor handoff. |
| `scripts/group_header.py` | Reserve/verify permanent plain-shell group headers (`ensure`, `before-close`; `--json`, `--dry-run`). |
| `scripts/relay-codex.py` | Queue a message directly to a verified Codex thread via its local daemon without touching the composer (`--dry-run`, `--json`). |
| `scripts/cmux-session-map.py` | Optional Claude Code `SessionStart`/`SessionEnd` hook mapping sessions to surfaces in `/tmp/cmux-session-map.json`. |

## Commands

```bash
cmux list-workspaces
skills/cmux/scripts/spawn-workspace.sh "Worker - task" --tier coding --cwd "$HOME/Repos/repo" --prompt-file "$AGENT_NOTES/Sessions/Handoffs/brief.md"
skills/cmux/scripts/spawn-workspace.sh "Worker - task" --tier coding --dry-run
skills/cmux/scripts/close-workspace.sh workspace:N
skills/cmux/scripts/close-workspace.sh workspace:N --exit-idle-codex <workspace-UUID> <exact-note-path>
python3 skills/cmux/scripts/relay-codex.py --workspace <workspace-UUID> --surface <terminal-UUID> --message "Read /abs/brief.md and follow it." --json
```

## Operational rules

- **Keep auto-approve flags intact:** `spawn-workspace.sh` launches unattended flags. Use prompt checkpoints for human gates.
- **Pin exact models on lineage handoffs:** aliases float; pass predecessor `--model` and `--effort` explicitly for successors.
- **Name every active workspace:** use `Orchestrator - <task>` or `Worker - <task>`. For automatic titles, see [references/auto-naming.md](references/auto-naming.md).
- **Non-Codex relay recipe:** keep payloads one-line (write longer briefs to a file and send a pointer), pass `--workspace` as a flag (never positional), send `Escape` first to clear unsent drafts, submit `Enter` in the same command, and verify `workspace:N` on `OK` replies plus screen output:

```bash
CMUX_QUIET=1 cmux send-key --workspace workspace:N Escape \
  && CMUX_QUIET=1 cmux send --workspace workspace:N "Read /tmp/brief.md in full and follow it." \
  && CMUX_QUIET=1 cmux send-key --workspace workspace:N Enter
CMUX_QUIET=1 cmux read-screen --workspace workspace:N --lines 40
```

- **Codex relays:** use `scripts/relay-codex.py`; never fall back to `cmux send`, Escape or Enter. Keep queue acceptance separate from confirmed receipt.
- **Browser and Markdown panes:** open web/HTML pages in one right-hand 50% browser pane following [references/browser-pane.md](references/browser-pane.md). Open Markdown viewers with `cmux markdown open /abs/file.md --workspace workspace:N --focus false`.
- **Pitfalls:** read [references/pitfalls.md](references/pitfalls.md) before troubleshooting non-script failure modes.

## Error recovery

If cmux is unavailable or a socket call fails, write the brief under
`${AGENT_NOTES:-$HOME/agent-notes}/Sessions/Handoffs/` and report the path.
If `close-workspace.sh` returns `confirmation_required` on a finished Codex
session, verify predecessor handoff and retry with `--exit-idle-codex <UUID> <note>`.
