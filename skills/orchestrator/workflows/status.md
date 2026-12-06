# Status and Coordination

T3 Code is the primary host (see [hosts.md](../references/hosts.md)); completion
wakeups replace polling loops.

## Boot

1. For interactive coordinators and long-lived top-level threads, check context against the 30% / 300k handoff ceiling first. Bounded `delegate_task` children and workflow workers are exempt and complete their single ticket.
2. Read open notes in `${AGENT_NOTES:-$HOME/agent-notes}/Sessions/` (`status` neither `done` nor `closed`) and call `t3_thread_read` on referenced top-level threads.
3. Report a compact status table (task/thread link, route, checkout, latest progress, blockers) before dispatching new work.

## Coordinator discipline

- Keep the coordinator light: delegate builds, refactors and debugging via pointers; route deterministically through `skills/model-routing/scripts/preflight.py`; run direct edits only for single verified transactions.
- Advance deliverables through four serialised gates: (1) isolated build & local verify -> (2) PR & green CI -> (3) fresh cross-provider `review` worker -> (4) explicit merge approval.
- After any decision or completion, start the next authorised ready step (collect free primary evidence before declaring a blocker) and stop only when all authorised work is done or every remaining item names owner, blocker, release condition and evidence checked.
- Require coverage statements (inspected vs excluded) alongside every zero count or completion claim (and desktop + mobile captures + QA status for visual deliverables).
- Keep session note frontmatter valid (`queued`, `in-progress`, `review`, `blocked`, `done`, `failed`) with `ended:` and `## Outcome` on close.
