# Orchestration Hosts

T3 Code is the primary host (follow injected T3 tool rules first). `cmux`
mechanics live in `../cmux/`; routing, quota, health and takeover run via
`skills/model-routing/scripts/preflight.py`.

## Dispatch in T3 Code

In T3 Code, always use `delegate_task` (never native subagent tools) when
working outside your primary repo, across providers, in a separate worktree or
on a linked environment. Force `isolation: "shared"` whenever
`target.environmentId` names a linked environment.

1. Call `orchestrator_capabilities` once per thread before the first `delegate_task`.
2. Run `python3 skills/model-routing/scripts/preflight.py preflight --host t3 --category <cat> --capabilities <json> [--environment-id <id>] --json` (adding `--of <cat> --builder <provider>` for `review`).
3. Pass `targets[0].delegate_target` (`providerInstanceId`, `driverKind`, `model`, `options`) and `isolation` (`"shared"` on linked environments, `"worktree"` on local repos) straight to `delegate_task`.
4. Write a short pointer brief via `workflows/dispatch.md` and `references/worker-behaviours.md`, and record `taskId`, thread link, target and checkout in the session note. Pause for a ruling on exit `3`.

## Dispatch in cmux and CLI

Run `preflight.py preflight --host cmux --category <cat> --json` (pass `agent`
and `cli_flags` to `cmux`) or `--host cli` (pass `target`).

## Automated takeover

On worker failure, run `python3 skills/model-routing/scripts/preflight.py takeover --host <t3|cmux|cli> --category <cat> --failed-provider <p> --failed-model <m> --error "<text>" --attempt <n> [--worktree <path>] [--capabilities <json>] --json` (adding `--of` and `--builder` for `review`). Follow returned `salvage` (`task_cancel` on zero-edit launch failure, or preserve worktree and pass `salvage.brief_context`). Escalate on exit `3`.

## Long-run checkpoints, status, handoff and visuals

Keep delegated slices bounded (target <20 minutes). For long runs, require
timestamped checkpoints or incremental commits; never run `task_status` polling
loops or blind auto-kills. Use `task_cancel` for unneeded children,
`t3_thread_read` before reporting on a top-level thread, and `t3_thread_send`
for peer relays. Interactive coordinators and long-lived top-level threads write
handoff briefs to `$AGENT_NOTES/Sessions/Handoffs/` and session notes to
`$AGENT_NOTES/Sessions/` with `agent:` and `host: t3-code`, handing off at 30%
context usage or 300k tokens, whichever comes first. Bounded `delegate_task`
children and workflow workers are exempt and complete their single ticket. Show
rendered HTML with `html_preview` then `html_render`; use `preview_*` only when
browser work is requested and close opened tabs before replying.
