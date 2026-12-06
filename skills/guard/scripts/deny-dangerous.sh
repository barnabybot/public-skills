#!/bin/bash

export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
HERE="$(cd "$(dirname "$0")" && pwd)"
PATTERNS_FILE="${GUARD_PATTERNS_FILE:-$HERE/dangerous-patterns.txt}"

command -v jq >/dev/null 2>&1 || exit 0

INPUT=$(cat)
CMD=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // .toolInput.command // empty' 2>/dev/null)

[ -z "$CMD" ] && exit 0
[ -f "$PATTERNS_FILE" ] || exit 0

while IFS= read -r pattern; do
  case "$pattern" in ''|\#*) continue ;; esac
  if printf '%s\n' "$CMD" | grep -qE -- "$pattern" 2>/dev/null; then
    echo "Blocked by guard ($PATTERNS_FILE). Matched pattern: $pattern. Do not retry it or work around the guard; tell the user what was blocked and why you wanted it." >&2
    exit 2
  fi
done < "$PATTERNS_FILE"

exit 0
