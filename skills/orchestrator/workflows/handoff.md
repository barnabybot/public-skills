# Handoff

Applies strictly to interactive coordinators and long-lived top-level threads
(hand off before 30% context usage or 300k tokens, whichever comes first).
Bounded `delegate_task` children and workflow workers are exempt and complete
their single ticket. Follow [hosts.md](../references/hosts.md); open a new
top-level thread only when explicitly requested.

## Prepare

1. Read the session note, branch and working tree; keep the user's priority first.
2. Scan active files for `USER-COMMENT`, `NEEDS USER INPUT`, `TODO`, `FIXME` and `NEEDS CLARIFICATION` and carry unresolved items with location and owner.
3. Append to the session note's `## Progress` (tagging topology claims per `references/verify-inherited-premises.md`):

```markdown
### YYYY-MM-DD (handoff)
**Done:** Completed work and validation evidence.
**Learned:** Findings, decisions, constraints; label assumptions.
**Stopped at:** Exact stopping point and open decision.
**Next:** User priority first, then remaining actions and owners.
**Files:** Paths, branch, worktree and evidence links.
```

4. Write `${AGENT_NOTES:-$HOME/agent-notes}/Sessions/Handoffs/YYYY-MM-DD <slug>.md` with goal, state, cwd/worktree, branch, thread links, child task IDs, files, remaining work, validation, 1 to 3 needed skills, carried authorisations (preserving held external-write/push gates) and open decisions. Redact credentials and personal data.

## Deliver

- **Default T3 handoff:** save the brief, update the session note, and report the brief path and next step.
- **Copy/clipboard or park:** copy or record in the session note only when requested.
- **Live peer:** relay the brief path via `t3_thread_send`. For cross-machine work without a T3 link, see `references/cross-machine-bridge.md`.
