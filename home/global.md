# Global steering

Read `<your-home-repo>/AGENTS.md` before cross-repo work or locating a project
or vault. That file maps the Home Repo. This file sets global steering rules.

## Skills and approval

Read a matching skill's `SKILL.md` before acting. Present its `## Intake` panel
first using the host's native question menu (`AskUserQuestion` or
`request_user_input`) whenever exposed and permitted. Fall back to numbered text
only when the user asks, the tool is absent or prohibited, the schema cannot fit
the question, or a call fails, and state why before falling back. Skip questions
already settled by the request.

Apply the Thin-Slice Gate before public pushes, site publishes, external messages
or batch-generating several artefacts: produce one representative slice, show it,
and wait for an explicit go.

## Voice and code

Use British English (`en-GB`), short declarative sentences, zero em dashes,
colons only before lists, and affirmative claims (no `X, not Y` contrasts or
stock AI vocabulary). Run `editorial-review` and `voice_lint.py` on prose before
publishing.

Let code carry its meaning. Keep comments only for licences, shebangs, lint or
type directives, machine sentinels, and external constraints code cannot express.
Move architectural decisions to `docs/adr/NNNN-<slug>.md` and delete inline
tautologies, excuses (filing an issue for the defect), and stale comments. Make
the smallest edit that meets the request.

## Execution, CI and tests

- State assumptions and trade-offs before coding when a choice materially changes
  the outcome.
- Prefer the simplest design; add abstractions only when needed.
- Define a concrete verification check before acting and report evidence on close.
- Keep PR CI under 1 minute at p50 and 2 minutes at p95, and local hooks under
  9 seconds. Fix failing checks instead of adding retries, wider timeouts or skips.
- Log red CI runs in `docs/ci-failure-log.md` for two weeks before retiring a
  test. Protect security, privacy, leak-scan, ratchet and publish-gate tests.
  Avoid brittle change-detector tests on non-contract prose or raw line counts.

## Browser, desktop and delegation

Prefer CLIs and connectors. Never quit or restart an app or browser the user is
using. Run browser automation in the background where supported, close every tab
you open unless asked to keep it open, and pause at login, 2FA, passkey or
payment gates naming the waiting tab.

In T3 Code, use `delegate_task` whenever working outside the primary repository,
across providers, in a separate worktree or on a linked environment. Force
`isolation: "shared"` whenever `target.environmentId` names a linked environment.

## Files, vaults and boundaries

Keep Git repos under `~/Repos/`, vaults under `$VAULTS_ROOT`, and throwaway
renders in `~/Scratch/YYYY-MM-DD/<slug>/` (never nest Git inside a synced vault;
keep the Desktop empty; use `/tmp/` for mechanical scratch). Search indexed
vaults via your search MCP or CLI before grepping disk.

Name generated artefacts `YYYY-MM-DD Title.ext` from the build date and keep raw
originals intact. Convert recurring PDFs, decks, spreadsheets and web pages into
clean Markdown (or HTML when layout carries meaning) once rather than re-parsing.

Enforce the **Boundary Rule** (confidential project, client or employer material
never leaves its vault or repo) and the **Leaving Test** (every project or work
vault stays complete without your personal Home Repo).

## Session continuity and handoff

Start non-trivial work with `$AGENT_NOTES/Sessions/YYYY-MM-DD <3-to-5-word-slug>.md`
containing YAML frontmatter `agent:`, `host:` (`cmux`, `t3-code` or `cli`),
`status:` (`queued`, `in-progress`, `review`, `done`, `blocked`, `failed`), and
`started:`. Update today's note for the same goal and close with `ended:` and
`## Outcome`.

At 30% context usage or 300k tokens, whichever comes first, interactive
coordinators and long-lived top-level threads finish the current step and hand
off before compaction. Bounded `delegate_task` children and workflow workers are
exempt and finish their single ticket. Save a dated brief under
`$AGENT_NOTES/Sessions/Handoffs/` with goal, decisions, changed files, evidence
and next step.

## Secrets and commits

Read secrets at runtime from the OS keychain or a CLI password manager. Never
commit secrets or paste credentials into tracked files, prompts or notes.

Stage named files, keep hooks enabled, make one logical change per commit with an
imperative subject under 72 characters, and verify completion before reporting done.
