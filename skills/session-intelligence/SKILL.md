---
name: session-intelligence
version: 1.1.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Mine multi-harness agent traces and $AGENT_NOTES session notes into an
  automation roadmap and behavioural portrait, evidence-verified. Use for
  session intelligence, analysing sessions, repeated patterns or mining history.
fallback: >-
  If python3 is unavailable or no local trace roots and $AGENT_NOTES directory
  exist, report the missing inputs and stop rather than building a roadmap from
  empty evidence.
attribution: Forked from Artem Zhutov's session-intelligence (2026-08-14).
disable-model-invocation: true
---

# Session Intelligence

Mine local multi-harness traces and `$AGENT_NOTES` session notes into an
evidence-verified automation roadmap (`app/index.html`), behavioural portrait
(`app/life.html`), or WikiSkill pattern patch. All scripts under `scripts/`
support `--help`, run on Python 3 stdlib only, and can be symlinked onto `PATH`
or fronted by a thin Home CLI (for example `b sessions`).

## Intake

One panel, before running scripts or reading traces. Skip settled questions and
state your reading above the panel.

**Window** - How far back?
- 31 days - `--since-days 31` (default)
- 90 days - quarter of sessions
- All - every trace and session note on disk (`--since-days 0`)
- settled by: a number of days in the request

**Sources** - Which session sources?
- All sources - Claude Code, Codex, Grok, Muse, Antigravity, session notes and scheduled-job logs (default)
- Local transcripts - raw JSONL transcripts without vault-only notes
- Session notes only - `$AGENT_NOTES/Sessions/*.md` and optional `Cron/sessions/*.md`
- One harness - filter via `--sources <name>` or `--harness-filter`
- settled by: a named harness or source

**Scope** - Which projects?
- All projects - every project across selected sources
- One project - `--project-filter`, named after the panel
- settled by: a project name or path (One project)

**Output** - What is built?
- Roadmap - `app/index.html` ranked automation opportunities (default)
- Roadmap and portrait - roadmap plus `app/life.html`
- Portrait only - `app/life.html` alone
- Patterns - WikiSkill pattern wiki and one atomic skill patch
- settled by: "how do I work" or "what patterns do I repeat" (Roadmap and portrait); a skill name (Patterns)

Text fields, one message after the panel: project name (One project), harness
name (One harness) or skill path (Patterns).

## Pipeline

Set `SCRIPTS="skills/session-intelligence/scripts"`,
`AGENT_NOTES="${AGENT_NOTES:-$HOME/agent-notes}"`,
`RUN="${RUN:-$AGENT_NOTES/Sessions/session-intelligence}"`.

1. **Discover (local only):**
   `python3 "$SCRIPTS/discover.py" --root "$RUN" --agents-vault "$AGENT_NOTES" --sources all --since-days 31 --min-turns 5`
2. **Extract (loop until `missing` is 0):**
   Run `python3 "$SCRIPTS/build.py" assemble --root "$RUN"`, then either:
   - `run_workflow(ScriptPath="$SCRIPTS/extract.workflow", Args={"scriptsDir": "<ABS_SCRIPTS>", "root": "<ABS_RUN>", "model": "flash"})`
   - Portable CLI: `python3 "$SCRIPTS/runner.py" extract --root "$RUN" --harness auto --concurrency 4`
   Repeat `assemble` until `missing` is 0.
3. **Synthesise roadmap:** run `synth.workflow` or `runner.py synth --root "$RUN" --harness auto`, then `build.py merge --root "$RUN" --synth-out "$RUN/data/synth-raw.json"` and `build.py render --root "$RUN"`.
4. **Behavioural portrait (optional):** run `life.workflow` or `runner.py life --root "$RUN" --harness auto`, then `build.py merge-life` and `build.py render-life`.
5. **Patterns & friction replay (optional):** `patterns.py {sample|maintain|propose|verify}` against `$AGENT_NOTES/Ops/wikiskill`; `friction.py {scan|holdout|traces|replay|score}` for deterministic tooling skills.

## Hard rules

- **Zero-tool-call workflows:** `.workflow` scripts inline compact payloads so workflow agents never block on out-of-workspace reads; use `flash` for extraction and full reasoning tier for synthesis/portrait.
- **Claim by integer index in CLI harnesses:** `runner.py` resolves `session_id` via `claim.py --index k` so UUIDs never pass through prompts.
- **Verbatim quote verification:** `build.py assemble` checks every quote against its digest and drops unquoted findings.
- **Inspect JSON, not HTML:** query `$RUN/data/synthesis.json` and `$RUN/data/observations.jsonl` directly.

## Error recovery

| Failure | Fix |
|---|---|
| `discover.py` finds zero traces or notes | Verify `--agents-vault` and local harness roots exist; stop rather than synthesising from empty data. |
| Straggler sessions left after extraction | Re-run `build.py assemble` and re-invoke `extract.workflow` or `runner.py extract`. |
| Workflow agent fails or times out | Switch to `python3 "$SCRIPTS/runner.py" <stage> --root "$RUN" --harness auto` and inspect stderr. |
