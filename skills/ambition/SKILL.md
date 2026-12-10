---
name: ambition
version: 0.2.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Opt-in pre-flight reframing that upgrades a draft task, brief, analysis or
  project along Altitude, Depth and Range before execution. Use only on explicit
  /ambition invocations or direct requests to make a brief more ambitious,
  deeper, higher-altitude or cross-disciplinary. Never auto-trigger on routine
  tasks.
fallback: >-
  If raw source data or tools required by an upgraded option are unavailable,
  name the missing dependency, mark the blocked option clearly and return the
  deepest runnable brief without silently downgrading to summary prose.
attribution: >-
  Adapted from Felix Rieseberg's essay "How to be more ambitious: A tutorial
  for humans with models" (13 October 2026,
  https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/).
allowed-tools: Read, Grep, Glob, AskUserQuestion
disable-model-invocation: true
---

# Ambition

Pre-flight reframing that raises a non-trivial brief along Altitude, Depth or
Range before execution begins. Route clarity gaps to a requirements interview,
missing domain vocabulary to concept framing, and failure-mode checks to an
inversion or pre-mortem pass.

## Intake

One panel before reading references. Skip settled questions and state your
reading above the panel.

**Axes** - Which ambition axes should reframe the brief?
- All three (Recommended) - diagnose the brief and draft one upgraded option each for Altitude, Depth and Range
- Altitude - step up to the decision or mechanism beyond the requested artefact
- Depth - keep scope tight while raising inputs, instruments and verification to specialist calibre
- Range - replace nouns with verbs and borrow concrete methods from outside disciplines
- settled by: a named axis (Altitude, Depth or Range); "all three" or a bare `/ambition` with a full brief (All three)

**Brief** - Where is the draft task or brief?
- Current thread - reframe the task or brief already in this conversation
- Supplied text or file - reframe text or a path given right after this panel
- settled by: a brief already present in the request or thread (Current thread); an attached file or path (Supplied text or file)

Collect the draft brief or file path in one message after the panel when Brief
is Supplied text or file.

## Workflow

1. Read the draft brief, any files it names, and [references/playbook.md](references/playbook.md).
2. Diagnose the binding cap in three lines or fewer (artefact focus,
   pre-digested inputs, prose-only instruments, self-grading or
   single-discipline framing).
3. Draft one upgraded option per selected axis. Each option states:
   - **Reframe:** one sentence naming the shift.
   - **Raw inputs:** primary records required and any access gap.
   - **Instruments:** concrete tools, code, models or borrowed methods (zero theatrical roleplay).
   - **Outside judge:** independent test, reconciliation, backtest or benchmark.
   - **Upgraded brief:** self-contained prompt ready to execute.
4. **Hard stop gate.** Present the diagnosis and options, then stop. Execute
   zero edits, analysis or builds until the user chooses an option, hybrid or
   original brief.

## Error recovery

| Condition | Action |
|---|---|
| Brief is purely creative or exploratory | Drop Altitude unless a concrete decision follows; reframe with Depth and Range. |
| Raw source data or tools are missing | Name the exact missing dataset or tool, mark blocked options, and provide the deepest runnable brief. |
| Draft brief is too vague to diagnose | Stop reframing and ask the single blocking question first. |
| Request seeks domain vocabulary | Establish shared terms before upgrading the brief. |
