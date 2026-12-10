---
name: orchestrator
version: 0.7.1
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Coordinate multi-item queues, multi-repo work, parallel fan-outs and session
  handoffs. Explicit-only invocation. Use for /orchestrator, /orchestrate,
  /handoff, handover, pickup prompts, parking notes, fleet status, relaying
  comments or parallel worker dispatch.
compatibility: Explicit-only user invocation.
user-invocable: true
disable-model-invocation: true
fallback: >-
  If the current host has no orchestration tools, write a handoff brief under
  $AGENT_NOTES/Sessions/Handoffs/ and report the path. If preflight.py exits 3,
  report every skip reason and pause for a user ruling.
---

# Orchestrator

Coordinate multi-item queues, multi-repo changes, parallel fan-outs,
cross-provider review batches, fleet status, relays and `/handoff`
(explicit-only; keep single-item work direct). Routing, preflight, health and
takeover live in `../model-routing/scripts/preflight.py`.

## Intake

Skip settled questions; a handoff goes straight to `workflows/handoff.md`.

**Intent** - What action is required?
- Status - inspect open sessions, running threads and blockers
- Dispatch - delegate a multi-item queue or parallel fan-out via `model-routing`
- Handoff - continue, copy or park the current session
- settled by: status or agents doing (Status); spawn, dispatch or fan-out (Dispatch); handoff, handover, copy or park (Handoff)

## Workflows and references

| Request | Read |
|---|---|
| Fleet status, coordination and serialised gates | [Status](workflows/status.md) |
| Pointer-based worker dispatch | [Dispatch](workflows/dispatch.md) |
| Handoff, handover, copy or park | [Handoff](workflows/handoff.md) |
| Host dispatch seams and automated takeover | [Hosts](references/hosts.md) |
| Required worker brief clauses | [Worker behaviour](references/worker-behaviours.md) |
| Premise verification tags | [Verify premises](references/verify-inherited-premises.md) |
| Cross-machine file bridge | [Cross-machine bridge](references/cross-machine-bridge.md) |

## Rules

- **Planner and script boundary:** keep the coordinator at task, dependency and
  handoff level; run `skills/model-routing/scripts/preflight.py` (`preflight`
  and `takeover`) for every routing, auth, quota, health and takeover choice.
- **Thin-context pointer delegation:** pass file paths, issue URLs, branch names
  and verification commands rather than inlining large files or logs.
- **Serialised gates:** isolated worktree build -> PR and green CI -> fresh
  cross-provider `delegate_task` review -> explicit merge approval.
- **Handoff ceiling:** interactive coordinators and long-lived top-level threads
  hand off at 30% context usage or 300k tokens, whichever comes first, writing
  briefs to `${AGENT_NOTES:-$HOME/agent-notes}/Sessions/Handoffs/` and updating
  `${AGENT_NOTES:-$HOME/agent-notes}/Sessions/`. Bounded `delegate_task`
  children and workflow workers are exempt and complete their single ticket.

## Failures and fallback

On launch or mid-flight worker failure, classify and divert via
`python3 skills/model-routing/scripts/preflight.py takeover --host <t3|cli>`
(2-hop cap, worktree salvage). Cancel unneeded children with `task_cancel`. If
`preflight` or `takeover` exits `3`, preserve partial state, report skip reasons
and pause for a user ruling.
