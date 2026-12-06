# Verify Inherited Premises

Tag load-bearing infrastructure, topology or file-location claims (port/socket
owners, real entry points, registered crons/hooks, deployed branch/commit,
public frontends) on handoff export and re-confirm them on import:

- **Authoring:** mark every topology claim `VERIFIED` (quote the proving command/output inline) or `ASSUMED` (unchecked or inherited). Drop untagged guesses.
- **Consuming:** treat inherited claims as hypotheses. Before building on one, run the cheapest proving command (`ss -ltnp`, reading the claimed launcher, `crontab -l`, `git status`/`git log`). If refuted, record the correction in the session note so the next handoff inherits truth.
- **Conditional Definition of Done:** when the objective depends on premise `P`, write the DoD conditionally rather than hedging:
  1. Verify `P` at `file:line` before editing.
  2. If `P` holds, execute `X`.
  3. If `P` fails, stop without improvising a substitute task; report the finding and propose replacement work.
