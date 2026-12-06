# Intake Panels

Contract for how a skill gathers upfront parameters in one panel before reading
other files.

## Contract rules

1. **Panel first:** `## Intake` is the first `## ` section after the `# ` title. Present it before reading references or workspace files. Never link to `intake-spec.md` inside `## Intake`.
2. **One panel:** batch all independent questions together (max 4 non-slot questions, 2 to 4 options each).
3. **Self-explaining options:** format headings as `**Header** - Question?` and options as `- Label - what choosing it gives`. Bare labels fail validation.
4. **Settle from the request:** every question carries a `- settled by:` line. Drop settled questions from the panel and state your reading in one line above it.
5. **Batch text fields:** ask all free-text fields (names, paths, queries) in one follow-up message after the panel.
6. **Dependent and slot questions:** mark dependent follow-ups `after: <Header>` (prefer redesigning out dependencies); mark slot-replacing questions `slot of: <Header>` (exempt from the 4-question cap).
7. **Execution gates stay separate:** confirm-before-write gates happen at write time and are never intake.
8. **Registry-backed options:** write options inline with a `mirror of: <path>` line so intake never waits on a file read; keep mirrors aligned during review.

## Host rendering

Use the host's native question tool whenever exposed and permitted before
falling back to chat text:
- **Claude Code / Grok:** one `AskUserQuestion` call (headers <=12 chars; recommended option first with `(Recommended)`).
- **Codex:** `request_user_input` (enable `default_mode_request_user_input = true` in `~/.codex/config.toml`; batch compatible questions).
- **Text fallback:** numbered questions, lettered options with descriptions (`1A 2C 3B`). Use only when requested, when no native tool is exposed/permitted, or when a native call fails/expires; state the reason first.
- **Headless / scheduled:** zero panels; use `fallback:` or headless defaults.

Required answers block dependent work; never substitute an async question call
for required intake. `scripts/validate.sh` enforces question/option caps and
`label - description` separators.
