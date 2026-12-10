---
name: guard
version: 0.1.0
author: Barnaby Robson
homepage: https://barnabyrobson.org/downloads/
description: >-
  Block catastrophic shell commands before an agent runs them. Use for /guard,
  the dangerous-command deny list, adding or tuning a block pattern, wiring the
  guard into a new agent or host, or diagnosing why a command was blocked or
  allowed.
fallback: >-
  Without jq or a readable patterns file the guard allows every command; say
  so, install jq, and do not report a seat as guarded until the direct probe
  exits 2.
attribution: Base deny-list patterns adapted from davidondrej/skills.
allowed-tools: Read, Bash, Edit
disable-model-invocation: true
---

# Guard

Shared `PreToolUse` shell deny list for autonomous agents running with broad
shell approval. `scripts/deny-dangerous.sh` reads hook JSON
(`.tool_input.command` or `.toolInput.command`), matches against
`scripts/dangerous-patterns.txt`, and exits `2` on stderr to block. Installed
copies live at `~/.agents/hooks/` so branch switches inside a repository cannot
remove the active hook.

## Pattern policy

- Block irreversible damage only: data loss outside a project folder, raw disk
  writes, remote Git history rewrites, remote ref or repository deletion,
  making private repositories public, and password-manager or OS keychain
  exfiltration.
- Keep recoverable local commands allowed (`rm -rf node_modules`,
  `git push --force-with-lease`, `git worktree remove --force`). Over-blocking
  trains agents to route around the guard.
- Block password managers (`op`, `bw`, `bws`, `lpass`, `rbw`, `nordpass`,
  `pass`), macOS keychain dumps (`security dump-keychain`), GPG secret exports,
  and `gh auth token`. If your workflow uses a dedicated scoped secret-reader
  wrapper, keep that CLI outside the deny list while keeping raw keychain and
  vault dumps blocked.
- Keep remote branch deletion blocked for autonomous seats; retire remote
  branches manually or via an audited release script using `--force-with-lease`.

## Add or tune a pattern

1. Edit `scripts/dangerous-patterns.txt` using POSIX ERE compatible with BSD
   and GNU `grep -E` (`[[:space:]]`, never `\s`; anchor on
   `(^|[;&|[:space:]])` to catch chained commands).
2. Add both block and allow cases to `scripts/test-guard.sh`, run
   `bash skills/guard/scripts/test-guard.sh`, and confirm `failed: 0`.
3. Run `bash skills/guard/scripts/install.sh` (only when updating live host
   hooks) to copy runtime files to `~/.agents/hooks/` and wire
   `~/.claude/settings.json` and `~/.codex/hooks.json`.

## Gotchas

- **Argument text triggers:** harmless commands containing a blocked phrase
  (for example inside a commit message) still match. Pass message text via a
  file (`git commit -F msg.txt`).
- **Codex hook trust hash:** any edit to `~/.codex/hooks.json` invalidates its
  trust hash in `~/.codex/config.toml` (re-trust via `/hooks`). Editing
  `dangerous-patterns.txt` alone preserves trust.
- **Hook form over silent deny:** keep the `PreToolUse` hook so blocked agents
  read the stderr explanation rather than losing shell access silently.
- **Absolute paths:** use absolute paths in hook config files because `~`
  expansion varies across hosts.

## Failure and fallback

Without `jq` or a readable patterns file, `deny-dangerous.sh` fails open
(`exit 0`) by design so a broken hook does not brick all shell calls. Run the
direct probe
`echo '{"tool_input":{"command":"rm -rf /"}}' | ~/.agents/hooks/deny-dangerous.sh`
and verify exit code `2`; if it returns `0`, report the seat as unguarded and
install `jq` or re-run `scripts/install.sh`.
