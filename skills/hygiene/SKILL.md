---
name: hygiene
version: 0.4.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Post-event and weekly repository hygiene sweep covering Git state, hooks,
  binary ratchets, agent-prose audits, comment burn-down and ADRs, 150-run CI
  speed and cost, architecture debt, and agent safety audits across repos. Use
  for /hygiene, post-event hygiene, repo hygiene check, agent prose audit,
  comment ratchet burn-down, CI and architecture audits, or agent safety and
  blast-radius audits.
fallback: >-
  Run local Git, hook, ratchet, prose, and comment checks offline and mark
  remote CI and branch-protection probes as unknown. Never edit dirty working
  trees during Phase 1 discovery.
allowed-tools: Read, Grep, Glob, Bash, Write, Edit, AskUserQuestion
disable-model-invocation: true
---

# Hygiene

Post-event or weekly hygiene sweep across one repository or a fleet. Keep commit
and push hooks under 9 seconds; reserve this five-pillar audit for milestone and
weekly reviews.

Phase 1 is strictly read-only. Produce one ranked triage brief and wait for
approval before editing code, filing issues or opening PRs.

## Intake

Skip fields settled by the request.

**Scope** - Which repositories?
- Current repository - audit the active checkout only
- Fleet sweep - fan out one read-only subagent per sibling repository under `~/Repos/*`
- settled by: a repository path or "all repos" / "fleet"

**Depth** - Which pillars?
- Full pass - all five pillars below (default)
- Focused - one named pillar (`git`, `prose`, `comments`, `ci`, `architecture` or `safety`)
- settled by: a named pillar or "full hygiene"

**Writes** - Read-only or acting?
- Audit only - read-only brief with zero-risk quick wins and ranked small-PR proposals (default)
- Apply approved slice - execute explicitly approved fixes in isolated branches or worktrees
- settled by: "audit", "check" or "report" (Audit only)

## Five Hygiene Pillars

1. **Git, hooks, binary ratchet and agent prose:** check `git status`,
   ahead/behind default branch, stale branches, inactive worktrees,
   `core.hooksPath`, `<9s` hooks, binary ratchet baselines and follow
   [workflows/prose-audit.md](workflows/prose-audit.md).
2. **Code-comment burn-down and ratchet:** load and follow
   [workflows/comment-burndown.md](workflows/comment-burndown.md) verbatim.
3. **150-run CI speed and cost audit:** run
   `python3 skills/hygiene/scripts/ci_audit.py --repo <owner>/<repo> --limit 150 --json`
   (or symlink `scripts/ci_audit.py` onto `PATH` / front it with a thin Home CLI such as `b hygiene`), then load and
   follow [workflows/ci-speed.md](workflows/ci-speed.md) verbatim.
4. **Architecture and debt triage:** inspect the last 15 commits and core
   boundaries for shallow wrappers, leaks, duplicated helpers, dead files and
   untested critical paths. For frontend web repos (`astro.config.*`,
   `src/**/*.astro`, `src/**/*.css` or browser JS), run
   `npx --yes modern-web-guidance@latest legacy-scan . --json`, filter by
   `keepWhen`/`dropWhen` and Safari Baseline Widely Available support, and
   surface verified wins as optional small PRs (never auto-edit and never wire
   `npx` into `<9s` hooks). Output one grade (`GREEN`, `AMBER` or `RED`),
   **Zero-Risk Quick Wins** and **Proposed Small PRs**.
5. **Agent safety and blast-radius audit:** load and follow
   [workflows/safety-audit.md](workflows/safety-audit.md) verbatim without
   printing secret values.

## Multi-Repo Fan-Out

For fleet sweeps, run one read-only subagent per repo in parallel, leave dirty
trees untouched, aggregate into one scorecard, and optionally append one summary
row to `$HYGIENE_EVIDENCE_LOG` or `$AGENT_NOTES/Audits/`.

## Error recovery

If `gh` or remote CI access is unavailable, run local Git, hook, ratchet and
comment checks offline, mark remote CI and branch-protection checks as unknown,
and never edit dirty working trees during Phase 1 discovery.
