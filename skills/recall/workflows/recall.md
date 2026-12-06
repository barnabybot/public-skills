# Recall Workflow

Resolve `SCRIPTS` to `skills/recall/scripts/` and `NOTES` to
`${AGENT_NOTES:-$HOME/agent-notes}/Sessions/`. Run `--help` on any script for
full options.

## 1. Classify and retrieve

- **Temporal:** list `$NOTES/YYYY-MM-DD *.md` for the window, reading Goal,
  Progress and Outcome across all agents. Reconcile matching `session_id` records
  (keep hand note decisions/outcome; missing Outcome means unrecorded). Expand
  missing detail from native transcripts:

```bash
python3 "$SCRIPTS/recall-day.py" list DATE_EXPR --all-projects
python3 "$SCRIPTS/recall-day.py" expand SESSION_ID --all-projects
```

Codex `Msgs` counts human turns only (smaller than Claude Code, which counts tool
results); compare magnitude via `Size`.

- **Topic / Both:** query your configured search tool (such as `mcp__qmd__query`
  combining `lex`, `vec` and `hyde`, `limit: 10`, `minScore: 0.3`) over the
  sessions collection, or fall back to file search over `$NOTES`. Fetch top
  matches, reconcile `session_id`, and filter by date for Both.
- **Graph:** strip leading `graph` and run
  `python3 "$SCRIPTS/session-graph.py" DATE_EXPR --all-projects`.

## 2. Summarise and synthesise "One Thing"

Keep the summary concise (work done, key dates/decisions, current
status/blockers). Close with one bold, concrete action based on momentum,
blockers, closeness to done and urgency:

> **One Thing:** [specific, verifiable next action]

Skip the One Thing in Topic or Graph mode unless the user asks what to do next.
