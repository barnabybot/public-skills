#!/usr/bin/env bash
set -uo pipefail

usage() {
  echo "Usage: $0 [--enterprise] [--metadata-schema <path.json>] <path-to-skill-dir>" >&2
}

SKILL_DIR=""
ENTERPRISE=false
METADATA_SCHEMA=""

while [ $# -gt 0 ]; do
  case "$1" in
    --enterprise)
      ENTERPRISE=true
      shift
      ;;
    --metadata-schema)
      if [ $# -lt 2 ] || [ -z "${2:-}" ]; then
        echo "Error: --metadata-schema requires a JSON file path." >&2
        usage
        exit 2
      fi
      ENTERPRISE=true
      METADATA_SCHEMA="$2"
      shift 2
      ;;
    --metadata-schema=*)
      METADATA_SCHEMA="${1#*=}"
      if [ -z "$METADATA_SCHEMA" ]; then
        echo "Error: --metadata-schema requires a JSON file path." >&2
        usage
        exit 2
      fi
      ENTERPRISE=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --*)
      echo "Error: unknown option: $1" >&2
      usage
      exit 2
      ;;
    *)
      if [ -n "$SKILL_DIR" ]; then
        echo "Error: unexpected extra argument: $1" >&2
        usage
        exit 2
      fi
      SKILL_DIR="$1"
      shift
      ;;
  esac
done

if [ -z "$SKILL_DIR" ] || [ ! -d "$SKILL_DIR" ]; then
  usage
  exit 2
fi

SKILL_MD="$SKILL_DIR/SKILL.md"
PASS=0; FAIL=0; WARN=0

check() {
  local label="$1" cond="$2"
  if eval "$cond"; then echo "  PASS  $label"; PASS=$((PASS+1))
  else echo "  FAIL  $label"; FAIL=$((FAIL+1)); fi
}
warn() {
  local label="$1" cond="$2"
  if eval "$cond"; then echo "  PASS  $label"; PASS=$((PASS+1))
  else echo "  WARN  $label"; WARN=$((WARN+1)); fi
}

desc_len() {
  awk '
    NR==1 && /^---/ {fm=1; next}
    fm && /^---/ {exit}
    fm && /^description:/ {
      f=1; l=$0
      sub(/^description:[ \t]*[|>]?[ \t]*/,"",l)
      buf=l; next
    }
    fm && f && /^[A-Za-z_][A-Za-z0-9_-]*:/ {f=0}
    fm && f { s=$0; sub(/^[ \t]+/,"",s); buf=(buf==""?s:buf" "s) }
    END { print length(buf) }
  ' "$SKILL_MD" 2>/dev/null
}

echo "Validating: $SKILL_DIR"
echo "(automatable subset of the skill-reviewer review checklist)"
echo ""

check "SKILL.md exists"                        "[ -f '$SKILL_MD' ]"
check "Frontmatter has name field"             "grep -q '^name:' '$SKILL_MD' 2>/dev/null"
check "Frontmatter has description field"       "grep -q '^description:' '$SKILL_MD' 2>/dev/null"

DLEN="$(desc_len)"; DLEN="${DLEN:-0}"
check "Description <=1024 chars (is $DLEN)"     "[ '$DLEN' -le 1024 ]"

check "No .mcp.json inside skill folder"       "! find '$SKILL_DIR' -name '.mcp.json' 2>/dev/null | grep -q ."
check "Scripts (if any) live in scripts/"      "! find '$SKILL_DIR' -maxdepth 1 \( -name '*.sh' -o -name '*.py' \) 2>/dev/null | grep -q . || [ -d '$SKILL_DIR/scripts' ]"
check "References (if any) live in references/" "! find '$SKILL_DIR' -maxdepth 1 -name '*.md' -not -name 'SKILL.md' -not -name 'README.md' 2>/dev/null | grep -q . || [ -d '$SKILL_DIR/references' ]"

LINES="$(wc -l < "$SKILL_MD" 2>/dev/null | tr -d ' ')"; LINES="${LINES:-0}"
check "SKILL.md <=500 lines hard cap (is $LINES)" "[ '$LINES' -le 500 ]"
warn "SKILL.md <=100 lines (is $LINES; parent routers may justifiably exceed)" "[ '$LINES' -le 100 ]"
warn "Error recovery section present"          "grep -qiE '^#{1,3}[[:space:]]+.*(error|failure|troubleshoot|recovery|fallback|blocked|stop)' '$SKILL_MD' 2>/dev/null"
warn "Numbered steps present"                  "grep -qE '^[[:space:]]*1\\.[[:space:]]+' '$SKILL_MD' 2>/dev/null"

INTAKE="$(awk '
  NR==1 && /^---/ {fm=1; next}
  fm && /^---/ {fm=0; next}
  fm {next}
  /^## Intake[ \t]*$/ {sec=1; has=1; next}
  sec && /^## / {sec=0}
  /AskUserQuestion|request_user_input/ && !sec {tool=1}
  sec && /^\*\*.+\*\* (—|-) / {
    q++; h=$0; sub(/^\*\*/,"",h); sub(/\*\*.*/,"",h); hdr[q]=h; n[q]=0; next
  }
  sec && q && /^- / {
    item=substr($0,3)
    if (item ~ /^slot of:/) {slot[q]=1}
    else if (item !~ /^(settled by|mirror of|after):/) {
      n[q]++
      if (index(item," — ")==0 && index(item," - ")==0) print "ERR option \"" item "\" under " hdr[q] " lacks a description (label — description)"
    }
  }
  END {
    if (!has) { if (tool) print "WARN names a question tool and carries no ## Intake section"; exit }
    if (q==0) { print "ERR ## Intake has no questions"; exit }
    c=0; for (i=1;i<=q;i++) if (!slot[i]) c++
    if (c>4) print "ERR ## Intake has " c " questions in the panel; the cap is four"
    for (i=1;i<=q;i++) if (n[i]<2 || n[i]>4) print "ERR question " hdr[i] " has " n[i] " options; two to four allowed"
  }
' "$SKILL_MD" 2>/dev/null)"
if [ -z "$INTAKE" ]; then
  echo "  PASS  Intake panel shape (or no panel needed)"; PASS=$((PASS+1))
else
  while IFS= read -r line; do
    case "$line" in
      ERR*)  echo "  FAIL  intake: ${line#ERR }"; FAIL=$((FAIL+1)) ;;
      WARN*) echo "  WARN  intake: ${line#WARN }"; WARN=$((WARN+1)) ;;
    esac
  done <<< "$INTAKE"
fi

LINT_PY="$(cd "$(dirname "$0")" && pwd)/cli_lint.py"
if [ -f "$LINT_PY" ]; then
  set +e
  LINT_OUT=$(python3 "$LINT_PY" "$SKILL_DIR" 2>&1)
  LINT_RC=$?
  set +e
  if [ "$LINT_RC" -eq 2 ]; then
    echo "  WARN  cli lint could not run: $LINT_OUT"
    WARN=$((WARN+1))
  elif [ "$LINT_RC" -ne 0 ]; then
    while IFS= read -r line; do
      case "$line" in
        entrypoints:*) ;;
        "") ;;
        *) echo "  WARN  cli: $line"; WARN=$((WARN+1)) ;;
      esac
    done <<< "$LINT_OUT"
  else
    echo "  PASS  CLI standard (advisory)"
    PASS=$((PASS+1))
  fi
fi

if [ "$ENTERPRISE" = true ]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  CHECK_METADATA="$SCRIPT_DIR/check_metadata.py"
  PYTHON_BIN="${PYTHON:-python3}"
  if [ ! -f "$CHECK_METADATA" ]; then
    echo "Error: metadata validator not found at $CHECK_METADATA" >&2
    exit 2
  fi
  META_CMD=("$PYTHON_BIN" "$CHECK_METADATA")
  if [ -n "$METADATA_SCHEMA" ]; then
    META_CMD+=("--schema" "$METADATA_SCHEMA")
  fi
  META_CMD+=("$SKILL_DIR")
  META_OUT="$("${META_CMD[@]}" 2>&1)"
  META_RC=$?
  if [ "$META_RC" -eq 0 ]; then
    echo "  PASS  Enterprise metadata profile"
    PASS=$((PASS+1))
  elif [ "$META_RC" -eq 1 ]; then
    echo "  FAIL  Enterprise metadata profile"
    printf '%s\n' "$META_OUT" | sed 's/^/        /'
    FAIL=$((FAIL+1))
  else
    printf '%s\n' "$META_OUT" >&2
    exit 2
  fi
fi

echo ""
echo "Not auto-checked: run skills/skill-reviewer/references/review-checklist.md:"
echo "  - voice rules from your instruction file"
echo "  - description quality: third person + concrete trigger phrases"
echo "  - no collision with existing skill descriptions"
echo "  - at least one fully-worked example"
echo "  - parent: field set for family children"
echo ""
echo "Result: $PASS passed, $WARN warned, $FAIL failed"
[ "$FAIL" -eq 0 ]
