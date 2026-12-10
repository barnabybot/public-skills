# Agent-Prose Audit and Pruning Workflow

Follow this workflow during Pillar 1 of `/hygiene` (or when running a focused `prose` pass).

## Phase 1 (Read-Only Audit)

1. Run deterministic steering and hygiene checks where present (`scripts/check_public_hygiene.py` or equivalent repo doc checks).
2. Audit agent-facing Markdown in strictly read-only mode:
   - Inventory `AGENTS.md`, `CLAUDE.md`, `CONTEXT.md`, `docs/**/*.md`, and repo-local `.agents/`, `.claude/`, or `.cursor/` rules and skills with byte sizes.
   - Classify each claim into restates code, mechanically enforceable, or irreducible judgement.
   - Propose concrete lint, type, or test replacements alongside dead-prose deletions without editing files during Phase 1.

## Carve-Outs and Drop Targets

Apply these boundaries before proposing any deletion:

- **Exempt from deletion proposals:** design-system records (`PRODUCT.md`, `DESIGN.md`, `.impeccable/`), verification entrypoints (`.agents/skills/verify-*`, `scripts/validate-all`), structured engineering docs (`docs/agents/*` and their `AGENTS.md` pointers), and terse `docs/adr/` Architecture Decision Records.
- **Flag for removal:** duplicated repo-local rule copies, stale `CONTEXT.md` files, and prose rules already enforced by linters, type checkers, or hooks.

## Blinded Ablation Gate

Keep blinded A/B ablation opt-in for explicit milestone or focused `prose` passes when non-trivial root prose survives Phase 1. Never run multi-replicate ablation inside routine weekly fleet sweeps.
