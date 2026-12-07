# Repeatable Workflow Automation Mode

Load when **Graph type = Workflow automation** (designing, running, or hill-climbing a recurring end-to-end deliverable pipeline such as proposals, meeting minutes, reconciliations, research dossiers, or editorial releases).

## Blueprint vs run state

Never mix reusable workflow logic with one engagement's files:
- **Blueprint folder** (`skills/graph/blueprints/<name>/` or inside the owning skill): `blueprint.yaml`, `scripts/` (deterministic checks and transforms), `rubric.yaml` (binary checklists and 1-to-5 judge descriptors), and `golden/` (curated reference deliverables).
- **Run folder** (inside `$VAULTS_ROOT` or `~/Scratch/YYYY-MM-DD/`): holds raw input files, intermediate artefacts, `run.state.yaml`, `run.html` (Verifiable Execution Graph Studio), and `run.events.jsonl`. Persistent file state makes every run idempotent and resumable across sessions.

## CLI commands

```bash
python3 scripts/b_graph.py workflow list --json
python3 scripts/b_graph.py workflow init workflow-design --run-dir <dir> --input <brief.md>
python3 scripts/b_graph.py workflow verify <run.state.yaml> <node_id> --json
python3 scripts/b_graph.py workflow judge-packet <run.state.yaml> <node_id> --json
python3 scripts/b_graph.py workflow record-judge <run.state.yaml> <node_id> --verdict <verdict.json> --json
```

Shipped blueprint:
- `workflow-design`: 5-node meta-blueprint for designing and hill-climbing new repeatable workflows (`extract-conventions` -> `redesign-dag` -> `build-verifiers-first` -> `prove-pass-and-fail` -> `publish-gate`). Use when turning a recurring multi-artefact pipeline into a permanent blueprint.

## Five workflow primitives

1. **Software first:** default every deterministic rule, extraction, tie-out, or schema check to a `script` node. Reserve `model` nodes strictly for synthesis and judgement.
2. **Typed node contracts:** every node names explicit `inputs:` and `outputs:`. If a step lacks concrete file outputs, decompose it further before automating.
3. **Three-tier verification gates (cheapest and strictest first):**
   - Tier 1 (`script`): code assertions (totals reconcile, schema valid, zero broken links, zero overflow).
   - Tier 2 (`reference`): reconciliation against authoritative data, ontology, or approved templates.
   - Tier 3 (`judge`): external subagent from a different model family evaluating a **binary yes/no checklist** (hard pass/fail) or **1-to-5 rubric** with mandatory quoted evidence before scoring.
4. **Bounded retry loops:** every verification gate routes to exactly three outcomes (`pass` -> advance, `retry` -> return quoted failure evidence to the producer up to `max_retries: 2`, `escalate` -> pause at a human gate).
5. **Parallel fan-out:** replace human sampling with 100% coverage fan-out, or run Best-of-N attempts scored by an external judge.

## Five AI redesign levers (before automating)

Do not port a human process one-for-one. Apply:
- **Add** early working prototypes where feedback is cheap.
- **Remove** manual sampling steps (score 100% of items).
- **Merge** sequential context-losing human handoffs into one scoped step.
- **Reorder** verification before implementation (TDD / checks first).
- **Multiply** parallel fresh-context branches for coverage or Best-of-N.

## Design-time hill climbing

Separate runtime repair (fixing one run via bounded retries) from design-time improvement:
1. Extract `conventions.md` from 3 curated golden deliverables.
2. Compare failed or B-minus runs against golden outputs and session traces across five root-cause buckets: instructions, model behaviour, input properties, missing information, and step handoffs.
3. Test isolated fixes in parallel against replay fixtures before running end-to-end regression and bumping the blueprint version.
