# Home

This file is the unified `<your-home-repo>/AGENTS.md` starter for a Home Repo
holding universal steering, reusable skills (`skills/`), shared docs (`docs/`),
and optional harness config (`harness/`). Replace `<your-home-repo>` with
your absolute checkout path (e.g. `~/Repos/home`) and symlink this single file
into every provider instruction path your harnesses read:

```sh
ln -s <your-home-repo>/AGENTS.md ~/.claude/CLAUDE.md
ln -s <your-home-repo>/AGENTS.md ~/.codex/AGENTS.md
ln -s <your-home-repo>/AGENTS.md ~/.gemini/GEMINI.md
```

Keep root `CLAUDE.md` and `GEMINI.md` symlinked to `AGENTS.md` so multi-provider
harnesses never silently skip your rules.

## Repo map

- [README.md](README.md) lists all eighteen shared skills (`skills/<name>/SKILL.md`,
  100-line ceiling enforced by `scripts/check_public_hygiene.py`). Mount shared
  skills into `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, and
  `~/.cursor/skills/`. Keep repo-local skills in `.agents/skills/<name>/` with
  relative symlinks `../../.agents/skills/<name>` in `.claude/skills/` and
  `.cursor/skills/`.
- [docs/adr/README.md](docs/adr/README.md) holds Architecture Decision Records
  for non-obvious tooling traps.
- In a private Home Repo, push deeper policy into `docs/` (`coding-standards.md`,
  `data-access.md`, `glossary.md`, `solutions/`) and optional declarative tool
  templates into `harness/` (merge shared keys; keep credentials and
  machine-local paths outside Git).

Before planning or editing in another repo, read its root `AGENTS.md` and any
nested `AGENTS.md` that applies to the files you'll touch.

| Destination | Path | Instructions |
|---|---|---|
| Home Repo | `<your-home-repo>` | This file |
| Repositories | `~/Repos/<repo>` | Repository `AGENTS.md` |
| Vaults | `$VAULTS_ROOT` (default `~/vaults`) | Each vault's `AGENTS.md` |
| Session records | `$AGENT_NOTES` (default `~/agent-notes`) | Agent-notes `AGENTS.md` |
| Scratch renders | `~/Scratch/YYYY-MM-DD/` | Throwaway previews and exports |

## Skills and approval

When a request matches a skill, read its `SKILL.md` first and present its
`## Intake` panel before other file reads. Use the host's native question menu
(`AskUserQuestion` or `request_user_input`) whenever exposed and permitted; fall
back to numbered text only when asked, unavailable, incompatible, or failed, and
state why first. Skip questions already settled by the request.

State assumptions, surface trade-offs, and push back when a simpler design
exists. Before any live, shared, public, or external write (pushing a public
repo, publishing a site, sending an external message, replacing a live template,
or batch-generating several artefacts), apply the Thin-Slice Gate: produce one
representative slice, show it, and wait for an explicit go.

Verify output against completion criteria before reporting done. Inspect
rendered HTML, CSS, SVG, PDF, and slides visually. Report what passed with
evidence, and name the cause and next check for anything unverified.

## Writing and code

Apply `editorial-review` and `voice_lint.py` to prose artefacts. Use British
English (`en-GB`), short declarative sentences, zero em dashes, colons only
before lists, and affirmative claims (no `X, not Y` contrasts or stock AI
vocabulary).

Let code carry its meaning. Keep comments only for licences, shebangs, lint or
type directives, machine sentinels, and external constraints. Move non-obvious
design decisions to `docs/adr/NNNN-<slug>.md` and delete inline tautologies,
stale comments, and excuses (filing an issue for the underlying defect).

Keep PR CI under 1 minute at p50 and 2 minutes at p95, and local hooks under 9
seconds. Fix failing checks instead of adding retries, wider timeouts, or skips.
Log red CI runs in `docs/ci-failure-log.md` for two weeks before retiring a
test, and protect security, privacy, leak-scan, ratchet, and publish-gate tests.
Stage named files, keep hooks enabled (`git config core.hooksPath .githooks`),
and make one logical change per commit with an imperative subject under 72
characters.

### Browser, desktop, and T3 orchestration

Prefer connectors and CLIs. Never quit or restart an app or browser the user is
using. Run automated browser sessions in the background where supported, close
every tab you open unless asked to keep it open, and pause at login, 2FA,
passkey, or payment gates naming the waiting tab.

In T3 Code, always use `delegate_task` when working outside your primary repo,
across providers, in a separate worktree, or on a linked environment. Force
`isolation: "shared"` whenever `target.environmentId` names a linked environment.

## Tooling discovery

Front recurring deterministic scripts behind one thin `PATH` CLI in your private
Home Repo (`b <domain> <verb>`, e.g. `b --help`, `b route preflight --json`,
`b sync --check --json`, `b qmd query`, `b vault`, `b sessions`) plus one
`scripts/run-tests --help` entrypoint. Agents discover live domains, verbs,
flags, and test suites from `--help` instead of carrying long command lists in
`AGENTS.md`. Keep personal credentials, mail, calendar, and machine-specific
domains inside your private wrapper so portable skills stay standalone.

Out of the box in this repository, call the portable scripts and hooks directly:

```sh
./.agents/skills/verify-public-skills/scripts/validate-all
python3 scripts/check_public_hygiene.py --repo .
bash .githooks/pre-push
python3 skills/model-routing/scripts/preflight.py --help
```

Replace placeholder `<provider-a-model-id>` / `<provider-b-model-id>` entries in
`skills/model-routing/references/routing-catalog.json` before dispatching real
work. Use `orchestrator` explicitly for multi-item queues, parallel fan-outs,
and handoffs (`skills/orchestrator/references/hosts.md`).

## Files, sessions, and memory

Name generated artefacts `YYYY-MM-DD Title.ext` from the build date and preserve
raw evidence filenames. Put temporary renders in `~/Scratch/YYYY-MM-DD/`, use
`/tmp/` for mechanical scratch, and keep the Desktop empty. Convert recurring
PDFs, decks, spreadsheets, and web pages into clean Markdown (or HTML when
layout carries meaning) once rather than re-parsing.

Start non-trivial work with `$AGENT_NOTES/Sessions/YYYY-MM-DD <3-to-5-word-slug>.md`
containing YAML frontmatter `agent:`, `host:` (`t3-code` or `cli`),
`status:` (`queued`, `in-progress`, `review`, `done`, `blocked`, `failed`), and
`started:`. Update today's note for the same goal and close with `ended:` and
`## Outcome`.

At 30% context usage or 300k tokens, whichever comes first, interactive
coordinators and long-lived top-level threads finish the current step and hand
off before compaction. Bounded `delegate_task` children and workflow workers are
exempt and complete their single ticket. Save a dated brief under
`$AGENT_NOTES/Sessions/Handoffs/` with goal, decisions, changed files, evidence,
and next step.

Search indexed vaults through your search MCP or CLI (such as QMD) before
grepping disk, starting with scoped lexical queries (`type: "lex"`, `rerank: false`,
`limit` 5 to 10) and targeted `get` slices before semantic or reranked search.
Read secrets at runtime from the OS keychain or a CLI password manager; never
commit secrets or paste credentials into tracked files, prompts, or notes.

## Vaults and repositories

Knowledge vaults are live synced data; edit them in place without git PRs and
never nest a Git repo inside a synced vault. Read each destination's `AGENTS.md`
first. Run a separate Home Repo on a work laptop and bridge only scrubbed
portable skills, enforcing two rules everywhere:

- **Boundary Rule.** Confidential project, client, or employer material never
  leaves its designated vault or repository.
- **Leaving Test.** Every project or work vault remains complete and usable if
  handed over without your personal Home Repo.

Keep Git repos under `~/Repos/`. Work on isolated branches or worktrees, treat
`main` as protected, apply the Thin-Slice Gate before public or website pushes,
and delete merged worker branches only with an expected-tip lease:

```sh
git push origin --force-with-lease=refs/heads/<branch>:<expected-sha> --delete <branch>
```

## Child project or vault starter

```markdown
# Project instructions

## Purpose
<What this project or vault holds.>

## Paths and boundaries
- Deliverables go to <destination>.
- Working evidence goes to <scratch-or-operations-folder>.
- <Protected paths> require separate approval.

## Skills
Read <relevant-skill-path>/SKILL.md for <task>.

## Verify
Run <validator-or-self-test>. Inspect <rendered-output> visually.
Record evidence and any unresolved checks before declaring completion.
```
