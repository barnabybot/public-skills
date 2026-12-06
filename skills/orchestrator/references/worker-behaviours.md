# Worker Behaviour

Resolve routes and fallbacks through `../model-routing/scripts/preflight.py`.
Keep briefs short, pointer-based and verifiable.

- In T3 Code, follow delegate wakeups and `next`, start a fresh `delegate_task` for every review or re-check, and follow `references/hosts.md` (force `isolation: "shared"` whenever `target.environmentId` names a linked environment).
- Pass file paths, issue URLs, branch names and exact commands instead of pasting large files or logs.
- Include verbatim in every brief: "Before reporting progress, audit each claim against a tool result from this session. Only report work you can point to evidence for; if something is not yet verified, say so explicitly."
- Include verbatim in every brief: "Remote branch hygiene (default): when your PR merges or closes, delete that remote branch. Also delete any dead worker remotes you created with no open PR. Never force-push. Never delete main or any still-open PR head."
- State the larger task, intended reader and purpose.
- Bounded `delegate_task` children and workflow workers are exempt from the 30% / 300k context handoff ceiling and complete their single ticket. Only interactive coordinators and long-lived top-level threads hand off via `workflows/handoff.md`.
- Require reviewers to report confidence, severity and coverage (what was checked and excluded).
