# cmux Pitfalls

Non-script-enforced failure modes observed in live cmux sessions:

- **`--workspace` is always a flag, never positional.** `cmux send workspace:N "text"` silently types into the caller's own workspace and prints `OK`; `send-key workspace:N Enter` fails with `Unknown key`. Always pass `--workspace workspace:N` and verify `workspace:N` in the `OK` reply.
- **Never store cmux flags in a zsh variable.** zsh does not word-split `$S`, so `cmux send $S "text"` passes the flags as text into the caller's composer. Write flags explicitly in every command.
- **Browser pane focus breaks `--workspace` commands.** `cmux send` and `read-screen` fail with `No focused surface` when a browser pane is active. Target the terminal `--surface surface:S` from `cmux list-pane-surfaces`.
- **`list-workspaces` is window-scoped and `current-workspace` drifts.** Capture the orchestrator's workspace ID once at start; use `cmux list-windows` + `--window <uuid>` to find workspaces across windows and `move-workspace-to-window` to consolidate.
- **`--new-window` may print a window-handle error after succeeding.** If output includes a workspace ID, verify its panes and screen before retrying or closing.
- **Multi-line `cmux send` fragments in interactive TUIs.** Use `spawn-workspace.sh --prompt-file` at launch or send a one-line pointer to a file mid-flight.
- **`read-screen | tail -25` hides live output behind the input box.** Use `--lines 40` or read the worker's output file on disk.
- **Composers can swallow user-typed messages.** Check active workspace composers during orchestration ticks; if an undelivered user instruction sits there, relay it with attribution and confirm receipt.
- **Codex first-launch trust menus block the initial prompt.** After spawning Codex in a new directory, read the screen once: accept only your own checkout, exit the hook menu via its option (never `Escape`, which can interrupt a turn), and resend the brief pointer if idle.
- **Verify worker completion claims on disk.** Grep target files and run real checks before closing a workspace; a worker summary is a checklist to verify, never a receipt.
- **Background wait loops must not nest `nohup ... &`.** Run the polling loop directly as the tracked background command so completion wakeups fire.
- **Parallel sessions sharing one git tree:** inspect `git status` and commit explicit file paths (never `git add -A`, broad directories or `git reset` on another session's staged files).
- **Group headers are permanent plain shells.** Run `group_header.py ensure` before closing an anchor; manual UI or raw `cmux close-workspace` bypasses this guard.
