# Routing Review

Run from `skills/model-routing/`:

```bash
python3 scripts/check.py --no-live --no-log
python3 -m unittest discover -s scripts -p 'test_*.py'
```

## Propose a catalogue revision

Keep temporary quota overrides separate from preference revisions:
1. Run `scripts/check.py --no-live --no-log` and `scripts/preflight.py preflight --host t3` with live `orchestrator_capabilities`.
2. Record dated AutomationBench-AA (orchestrator reliability), domain capability indices, Terminal-Bench 4.1 and field evidence; on flat-rate plans, rank by effective monthly turns alongside quality.
3. Save `$AGENT_NOTES/Ops/orchestrator/YYYY-MM-DD Routing proposal.md` with evidence, impact and unified diffs for `references/routing-catalog.json` and `SKILL.md`.
4. Apply edits only after explicit approval, then re-run `check.py` and the unit tests.
