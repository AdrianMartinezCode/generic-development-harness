#!/usr/bin/env bash
# One PASS|FAIL|SKIP line per check; results reused per tree key. .agents/skills/gates/SKILL.md
# Usage: bash scripts/gates.sh [--change <name>] [--force]
#   build / typecheck / test / lint run `project.{build,typecheck,test,lint}_command` from openspec/config.yaml
#   (openspec/config.local.yaml overrides a key when present); an empty or `<YOUR_…>` value is SKIPped.
#   artifact-caps checks change artifacts against the byte caps the authoring skills declare.
#   harness runs scripts/check-harness.sh when a harness path differs from origin/development.
set -u

ROOT=$(git rev-parse --show-toplevel) || exit 2
cd "$ROOT" || exit 2

CHANGE=""
FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --change) CHANGE=${2:-}; shift 2 || { echo "--change needs a name" >&2; exit 2; } ;;
    --force) FORCE=1; shift ;;
    *) echo "usage: bash scripts/gates.sh [--change <name>] [--force]" >&2; exit 2 ;;
  esac
done

GATES_DIR="$(git rev-parse --absolute-git-dir)/gates"
mkdir -p "$GATES_DIR" || exit 2

# Key = tree of index + worktree + untracked non-ignored files, built in a throwaway index.
TMP_INDEX=$(mktemp "$GATES_DIR/index.XXXXXX") || exit 2
REAL_INDEX=$(git rev-parse --git-path index)
if [ -f "$REAL_INDEX" ]; then cp "$REAL_INDEX" "$TMP_INDEX"; else rm -f "$TMP_INDEX"; fi  # git rejects an empty index file
GIT_INDEX_FILE="$TMP_INDEX" git add -A >/dev/null 2>&1
TREE=$(GIT_INDEX_FILE="$TMP_INDEX" git write-tree)
rm -f "$TMP_INDEX"
[ -n "$TREE" ] || { echo "cannot compute tree key" >&2; exit 2; }

KEY="$TREE-${CHANGE:-auto}"
RESULT="$GATES_DIR/$KEY.result"
LOG_DIR="$GATES_DIR/$KEY"

if [ "$FORCE" -eq 0 ] && [ -f "$RESULT" ]; then
  failed=0
  while IFS= read -r line; do
    echo "$line (reused $TREE)"
    case "$line" in FAIL*) failed=1 ;; esac
  done < "$RESULT"
  exit "$failed"
fi

rm -rf "$LOG_DIR"
mkdir -p "$LOG_DIR" || exit 2
: > "$RESULT.tmp"
FAILED=0

emit() {
  echo "$1"
  echo "$1" >> "$RESULT.tmp"
  case "$1" in FAIL*) FAILED=1 ;; esac
}

run() {
  local name=$1
  shift
  bash -c "$*" > "$LOG_DIR/$name.log" 2>&1 < /dev/null
  local rc=$?
  if [ "$rc" -eq 0 ]; then
    emit "PASS $name"
  else
    emit "FAIL $name (exit $rc, log $LOG_DIR/$name.log)"
  fi
}

# config_value <key>: `project.<key>` from config.local.yaml (if it sets it) else config.yaml. Flat scalar keys only.
config_value() {
  python3 - "$1" <<'PY'
import re, sys
key = sys.argv[1]
def read(path):
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError:
        return None
    in_project = False
    for ln in lines:
        if re.match(r"^\S", ln):
            in_project = ln.startswith("project:")
            continue
        m = re.match(r"^  " + re.escape(key) + r":\s*(.*?)\s*(?:#.*)?$", ln) if in_project else None
        if m:
            v = m.group(1)
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            return v
    return None
for p in ("openspec/config.local.yaml", "openspec/config.yaml"):
    v = read(p)
    if v is not None:
        print(v)
        break
PY
}

project_gate() {
  local name=$1 cmd
  cmd=$(config_value "${name}_command")
  if [ -z "$cmd" ]; then
    emit "SKIP $name (project.${name}_command empty)"
  elif [[ $cmd == *"<YOUR_"* ]]; then
    emit "SKIP $name (project.${name}_command is a placeholder — run /flow:init)"
  else
    run "$name" "$cmd"
  fi
}

MERGE_BASE=$(git merge-base HEAD origin/development 2>/dev/null)

changed_paths() {
  if [ -n "$MERGE_BASE" ]; then
    git diff --name-only "$MERGE_BASE" -- "$@"
    git ls-files --others --exclude-standard -- "$@"
  fi
}

artifact_caps() {
  local folders caps over="" file bytes name cap folder
  if [ -n "$CHANGE" ]; then
    folders="openspec/changes/$CHANGE"
    [ -d "$folders" ] || { emit "FAIL artifact-caps (no folder $folders)"; return; }
  elif [ -n "$MERGE_BASE" ]; then
    folders=$(changed_paths openspec/changes/ | awk -F/ '$3 != "archive" && NF > 3 { print $1 "/" $2 "/" $3 }' | sort -u)
  else
    folders=$(find openspec/changes -mindepth 1 -maxdepth 1 -type d ! -name archive 2>/dev/null | sort)
  fi
  # Caps are declared by each authoring skill as: `<name>.md` ≤ <N> B by `wc -c`
  caps=$(grep -ohE '`[A-Za-z0-9_.-]+\.md` ≤ [0-9,]+ B by `wc -c`' .agents/skills/*/SKILL.md 2>/dev/null |
    sed -E 's/^`([^`]+)` ≤ ([0-9,]+) B.*/\1 \2/; s/,//g' | sort -u)
  if [ -z "$folders" ]; then
    emit "SKIP artifact-caps (no change folder differs)"
    return
  fi
  [ -n "$caps" ] || { emit "SKIP artifact-caps (no cap declarations in .agents/skills)"; return; }
  for folder in $folders; do
    while read -r name cap; do
      file="$folder/$name"
      [ -f "$file" ] || continue
      bytes=$(wc -c < "$file")
      [ "$bytes" -gt "$cap" ] && over="$over $file $bytes B > $cap B;"
    done <<< "$caps"
  done
  if [ -n "$over" ]; then
    emit "FAIL artifact-caps${over%;}"
  else
    emit "PASS artifact-caps"
  fi
}

harness() {
  local paths=".agents/ .claude/ CLAUDE.md AGENTS.md openspec/config.yaml openspec/schemas/ scripts/"
  if [ ! -f scripts/check-harness.sh ]; then
    emit "SKIP harness (scripts/check-harness.sh absent)"
  elif [ -n "$MERGE_BASE" ] && [ -z "$(changed_paths $paths)" ]; then
    emit "SKIP harness (no harness path differs)"
  else
    run harness bash scripts/check-harness.sh "$ROOT"
  fi
}

project_gate build
project_gate typecheck
project_gate test
project_gate lint
artifact_caps
harness

mv "$RESULT.tmp" "$RESULT"
exit "$FAILED"
