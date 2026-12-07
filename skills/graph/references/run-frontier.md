# Running a Graph Frontier

Load when asked to run or drain a programme graph. Route model selection and dispatch through `orchestrator` (`skills/cross-cutting/orchestrator/SKILL.md`) and code execution/review through `pstack`.

## Pre-flight

1. Query frontier read-only: `python3 skills/cross-cutting/graph/scripts/render-graph.py <programme>.state.yaml --frontier --json`.
2. Read `meta.spec` and `meta.notes`. For unfamiliar codebases lacking `meta.notes`, run one read-only recon pass to `~/Scratch/YYYY-MM-DD/<programme>-notes.md`.
3. Workspace mode:
   - **Code repo:** use one `meta.integration_branch` (avoid per-node PRs unless requested).
   - **Knowledge vault:** edit in place with zero git branches/PRs, respecting vault `AGENTS.md` and boundary rules.

## Concurrency rules

- **Single writer:** only the coordinator edits `<programme>.state.yaml` and runs `render-graph.py`.
- **Overlap serialisation:** check `overlap_warnings` and serialise nodes with overlapping `touches` or shared files.
- **T3 worktree wave sequencing:** `delegate_task` with `isolation: "worktree"` branches from the parent's current commit; merge and commit wave 1 onto the integration branch before spawning wave 2.

## Drain loop

Repeat until `actionable` is empty:
1. Run `--frontier --json`. If `actionable` is empty, stop and report `gates`, `block`, `fail`, and `stale` nodes.
2. Pick the largest conflict-free subset of `actionable` nodes.
3. Dispatch each node in a fresh context via `orchestrator` with sparse pointers (`id`, `label`, `acceptance`, `touches`, `meta.spec`, `meta.notes`, node `spec`) and `pstack` TDD/verification instructions for code nodes.
4. On completion, verify diff and test evidence, merge onto `integration_branch` (code repos), mark `done` in `.state.yaml`, and rerun `render-graph.py --actor <actor>`.
5. At 30% coordinator context, stop launching new waves, rerun `render-graph.py`, and write a handoff brief under `$AGENT_NOTES/Sessions/Handoffs/`.

## Closing a wave before a human gate

1. Run one cross-provider review (`pstack` review excluding the builder's provider) across the integration branch diff.
2. Fix confirmed issues, rerun tests, remove finished worker worktrees, rerun `render-graph.py`, and pause at the `gate` with diff summary, test evidence, and decision question.
