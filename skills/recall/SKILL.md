---
name: recall
version: 1.1.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Load past-work memory. Use for recall, prime context, yesterday, last week,
  session history or topic memory.
allowed-tools: Bash(python3:*), mcp__qmd__query, mcp__qmd__get, mcp__qmd__multi_get
fallback: >-
  If search MCP or the sessions collection is unavailable, read dated session
  notes in $AGENT_NOTES/Sessions/ directly or fall back to native transcripts
  via scripts/recall-day.py and state the coverage limit.
---

# Recall

Load past-work context in three modes (**temporal**, **topic**, **graph**) and
finish with the **One Thing** (the single highest-leverage concrete next action).
Follow [workflows/recall.md](workflows/recall.md) for step-by-step execution.

## Intake

One panel, before reading `workflows/recall.md` or querying search. Skip when an
argument after `/recall` settles the panel; state your reading above it.

**Mode** - What kind of recall?
- Temporal - dated session notes across agents, then the One Thing
- Topic - search across notes for a subject given after the panel
- Graph - interactive HTML graph of sessions and touched files
- Both - search session notes, filtered by date
- settled by: a date phrase (Temporal); leading "graph" (Graph); a topic noun (Topic); topic + date (Both)

**Window** - Which dates?
- Yesterday - one day back
- Today - current day so far
- Last week - previous seven days
- Named - "this week", a date, weekday or "N days ago", given after the panel
- settled by: a date expression in the request; Topic (none)

**Source** - Which native transcripts when expanding a note?
- Both - Claude Code (`CC`) and Codex (`CX`) rows (default)
- Claude Code - `--no-codex`
- settled by: `--no-codex` (Claude Code); session notes alone (all agents)

Text fields, one message after the panel: topic (for Topic/Both) and date phrase
(for Named).

## Sources and dependencies

- **Session notes:** `${AGENT_NOTES:-$HOME/agent-notes}/Sessions/` (reconcile
  duplicates by frontmatter `session_id`, keeping hand-written decisions/outcome
  and transcript detail).
- **Search MCP (optional):** query `mcp__qmd__query` / `get` / `multi_get` over
  your sessions collection, or search files directly under `$AGENT_NOTES/Sessions/`.
- **Native transcripts (`scripts/recall-day.py`, `scripts/session-graph.py`):**
  `~/.claude/projects/` and `~/.codex/{sessions,archived_sessions}/`. Graph mode
  requires `networkx` and `pyvis`. Optionally symlink `scripts/recall-day.py`
  onto `PATH` or front it with a thin Home CLI (for example `b recall`).

## Error recovery

| Failure | Fix |
|---|---|
| Search tool or collection unavailable | Read dated files in `$AGENT_NOTES/Sessions/` directly and report the search coverage limit. |
| Zero results returned | Report the gap without claiming no work occurred; suggest broader terms, wider dates or `--min-msgs 1`. |
| `session-graph.py` missing `networkx` or `pyvis` | Fall back to `scripts/recall-day.py list` temporal table and report the missing Python package. |
