# Home Repo instructions

This repository can serve as `<your-home-repo>`. Global steering lives in
[home/global.md](home/global.md). Keep the repository map and local policy here.
Read both before cross-repo work.

## Harness symlinks

Symlink `home/global.md` into every provider instruction path your harnesses read
(create parent folders first, use an absolute path, and merge existing rules):

```sh
ln -s <your-home-repo>/home/global.md ~/.claude/CLAUDE.md
ln -s <your-home-repo>/home/global.md ~/.codex/AGENTS.md
ln -s <your-home-repo>/home/global.md ~/.gemini/GEMINI.md
```

Keep root `AGENTS.md` as the repo map with `CLAUDE.md` and `GEMINI.md` symlinked
to `AGENTS.md`. (Or fold global steering into one unified root `AGENTS.md` and
point all three global links there.)

Optional `home/harness/` templates may hold declarative tool settings (merge
shared keys into live config; keep credentials and machine paths outside Git).

## Customise the map

- Replace `<your-home-repo>` with your absolute checkout path (e.g. `~/Repos/home`).
- Set `$VAULTS_ROOT` (default `~/vaults`) and keep Git repos under `~/Repos/`
  (never nest a Git repo inside a synced vault).
- Set `$AGENT_NOTES` (default `~/agent-notes`) to your agents vault root.
- Replace placeholder `<provider-a-model-id>` / `<provider-b-model-id>` entries in
  `skills/model-routing/references/routing-catalog.json` before dispatching work.
- Read each destination's `AGENTS.md` before changing its files.

| Destination | Path | Instructions |
|---|---|---|
| Home Repo | `<your-home-repo>` | This file and `home/global.md` |
| Repositories | `~/Repos/<repo>` | Repository `AGENTS.md` |
| Vaults | `$VAULTS_ROOT` | Each vault's `AGENTS.md` |
| Session records | `$AGENT_NOTES` | Agent-notes `AGENTS.md` |
| Scratch renders | `~/Scratch/YYYY-MM-DD/` | Throwaway previews and exports |

## Personal and work boundary

Run a separate Home Repo on a work laptop and bridge only scrubbed portable
skills. Enforce two rules everywhere:

- **Boundary Rule.** Never move confidential project, client or employer material
  into personal vaults, global instructions or public repositories.
- **Leaving Test.** Every project or work vault must remain complete and usable
  if handed over without your personal Home Repo.

## Skills and optional CLI wrapper

[README.md](README.md) lists all ten shared skills under `skills/<name>/SKILL.md`
(hard ceiling: 100 lines, enforced by `scripts/check_public_hygiene.py`). Mount
shared skills into `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`,
and `~/.cursor/skills/`. Keep repo-local skills in `.agents/skills/<name>/` and
symlink `.claude/skills/<name>` and `.cursor/skills/<name>` via
`../../.agents/skills/<name>`.

Use `skills/model-routing/scripts/preflight.py` for deterministic routing across
hosts (`--host t3 | cmux | cli`), circuit breakers and 2-hop takeovers. Use
`orchestrator` explicitly for multi-item queues, parallel fan-outs and handoffs
(read `skills/orchestrator/references/hosts.md` first). In a private Home Repo,
front recurring scripts behind one thin `PATH` wrapper (e.g. `b <domain> <verb>`)
while keeping personal credentials and private domains out of portable skills.

## Verification and hooks

Enable local hooks once with `git config core.hooksPath .githooks`. Record
non-obvious tooling traps in `docs/adr/` instead of inline code comments.

Run the local verification suite after edits (mirrored by `.githooks/pre-push`
and `.github/workflows/ci.yml`):

```sh
./.agents/skills/verify-public-skills/scripts/validate-all
python3 scripts/check_public_hygiene.py --repo .
python3 scripts/check_binary_ratchet.py --repo .
python3 scripts/check_code_comments.py --root . --ratchet
python3 skills/model-routing/scripts/check.py --no-live --no-log
python3 skills/graph/scripts/selftest.py
python3 -m unittest scripts/test_public_hygiene.py
python3 -m unittest discover -s skills/model-routing/scripts -p 'test_*.py'
python3 -m unittest discover -s skills/skill-manager/scripts/tests -p 'test_*.py'
python3 -m unittest discover -s skills/session-intelligence/scripts/tests -p 'test_*.py'
python3 -m unittest discover -s skills/editorial-review/scripts/tests
python3 -m unittest discover -s skills/hygiene/scripts -p 'test_*.py'
python3 -m unittest discover -s skills/cmux/scripts -p 'test*.py'
python3 skills/cmux/scripts/test-group-header.py
python3 skills/cmux/scripts/test-close-idle-codex.py
bash skills/cmux/scripts/test-spawn-workspace.sh
bash skills/cmux/scripts/test-close-workspace.sh
```

Inspect rendered HTML, CSS, SVG, PDF and slides visually before declaring done.
Report what passed with evidence, and name the cause and next check for anything
unverified.

## Branch hygiene

Work on an isolated branch or worktree. Treat `main` as protected. Apply the
Thin-Slice Gate in `home/global.md` before public pushes. Stage named files and
keep hooks enabled. Delete merged worker branches only with an expected-tip lease:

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
