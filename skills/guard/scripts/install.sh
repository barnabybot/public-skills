#!/bin/bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.agents/hooks"
HOOK="$DEST/deny-dangerous.sh"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"

"$HERE/test-guard.sh" >/dev/null || { echo "test-guard.sh failed; nothing installed" >&2; exit 1; }

mkdir -p "$DEST"
cp "$HERE/deny-dangerous.sh" "$HERE/dangerous-patterns.txt" "$DEST/"
chmod 755 "$HOOK"
echo "installed: $HOOK + dangerous-patterns.txt"

wire() {
  local cfg="$1" style="$2"
  [ -f "$cfg" ] || { echo "$cfg missing, skipped" >&2; return 0; }
  python3 - "$cfg" "$HOOK" "$STAMP" "$style" <<'PY'
import json, shutil, sys
cfg, hook, stamp, style = sys.argv[1:5]
data = json.load(open(cfg))
groups = data.setdefault("hooks", {}).setdefault("PreToolUse", [])
if any(h.get("command") == hook for g in groups for h in g.get("hooks", [])):
    print(f"{cfg}: already wired"); sys.exit(0)
shutil.copy2(cfg, f"{cfg}.bak-guard-{stamp}")
groups.append({"matcher": "Bash", "hooks": [{"type": "command", "command": hook, "timeout": 10}]})
if style == "apple":
    out = json.dumps(data, indent=2, sort_keys=True, separators=(",", " : ")).replace("/", "\\/")
else:
    out = json.dumps(data, indent=2)
open(cfg, "w").write(out + "\n")
print(f"{cfg}: wired (backup {cfg}.bak-guard-{stamp})")
PY
}
wire "$HOME/.claude/settings.json" claude
wire "$HOME/.codex/hooks.json" apple

echo "verify: echo '{\"tool_input\":{\"command\":\"rm -rf /\"}}' | $HOOK; echo exit=\$? (expect 2)"
echo "codex: open Codex, run /hooks and trust the new PreToolUse entry; untrusted entries are skipped silently"
