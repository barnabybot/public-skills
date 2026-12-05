# Routing Review

Run from `skills/model-routing/`:

```bash
python3 scripts/check.py --no-live --no-log
python3 -m unittest discover -s scripts -p 'test_*.py'
```

## Propose a catalogue revision

Keep temporary quota overrides separate from preference revisions:
1. Run `scripts/check.py --no-live --no-log` and `scripts/preflight.py preflight --host t3` (with live `orchestrator_capabilities`).
2. Record benchmark or field evidence with observation dates, tested efforts and limitations.
3. Save a dated proposal under `$AGENT_NOTES/Ops/orchestrator/YYYY-MM-DD Routing proposal.md` with evidence, expected impact and the unified diff against `references/routing-catalog.json` and `SKILL.md`.
4. Apply edits only after explicit user approval, then re-run `scripts/check.py --no-live --no-log` and the unit tests.
