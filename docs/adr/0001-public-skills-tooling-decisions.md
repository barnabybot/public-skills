# ADR 0001: Public skills tooling constraints

- Status: Accepted
- Date: 2026-11-21

## Context

Helper scripts across `cmux`, `graph`, `model-routing`, `recall`, and `skill-manager` hit OS, shell, parser, and typography traps that inline comments cannot hold under the zero-comment ratchet.

## Decisions

1. **cmux spawn safety (`skills/cmux/scripts/spawn-workspace.sh`).** Detect parent runtime from env vars before script path because `~/.codex/skills` and `~/.claude/skills` often symlink to one checkout. Validate leading flags before calling `cmux`. Single-quote `$MODEL` so zsh does not glob brackets. Pass prompts via a temp file to preserve leading `---`, backticks, and quotes. Set `CMUX_QUIET=1` and match patterns instead of positional `awk` columns. Use `--worktree` for concurrent writers. Write multi-line YAML goals as literal block scalars (`|`) because Obsidian's Properties parser breaks on multi-line double-quoted scalars.
2. **cmux close & macOS `grep` (`skills/cmux/scripts/close-workspace.sh`).** Match live workspace name alongside `workspace_id` because cmux reuses workspace numbers. Use `grep -l --null` instead of `grep -lZ` because macOS `grep -Z` means `--decompress` and breaks `read -d ''`.
3. **Graph pixel guard & staleness (`skills/graph/scripts/render-graph.py`, `selftest.py`).** Monospace `.nsub` (12px Menlo, 7.225px/glyph) overflows 246px boxes sized for proportional `.nown` (11.5px); separate per-glyph advance tables enforce an 8px `MARGIN_PX` floor and fail safe on unknown glyphs. `meta.maxlen` hard-fails; pixel width warns unless `width_check: break`. Staleness hashes file contents rather than `mtime` so `git checkout` causes zero false stales. `selftest.py` matches SVG node groups because `.s-stale` always exists in CSS.
4. **Model-routing timezone fallback (`skills/model-routing/scripts/resolve.py`).** Fall back to fixed UTC+8 when `zoneinfo` lacks the requested zone.
5. **Recall turn floors & graph noise (`skills/recall/scripts/recall-day.py`, `session-graph.py`).** Codex counts human turns only, so Codex uses floor 1 instead of Claude's `min-msgs`. Drop files touched by >60% of sessions as ambient noise.
6. **Pure-Bash validator (`skills/skill-manager/scripts/validate.sh`).** Stay in pure Bash for minimal hosts; enforce intake caps (<=4 non-slot questions, 2 to 4 options each, `label - description` separators).
