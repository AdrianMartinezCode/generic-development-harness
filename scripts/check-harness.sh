#!/usr/bin/env bash
# Harness integrity gate — .agents/rules/harness.md. Run after any edit to .agents/**, .claude/**, CLAUDE.md, AGENTS.md,
# openspec/config.yaml or openspec/schemas/**. One PASS|FAIL|SKIP line per stage; exit 1 when any stage fails.
# Usage: bash scripts/check-harness.sh [<root>] [--verbose]
set -u

ROOT=""
VERBOSE=0
for a in "$@"; do
  case "$a" in
    --verbose|-v) VERBOSE=1 ;;
    --final) ;;  # accepted for compatibility; every run is final
    -*) echo "usage: bash scripts/check-harness.sh [<root>] [--verbose]" >&2; exit 2 ;;
    *) ROOT=$a ;;
  esac
done
[ -n "$ROOT" ] || ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
ROOT=$(cd "$ROOT" && pwd) || exit 2
TOOLS="$ROOT/scripts/harness"
FAILED=0
OUT=$(mktemp)
trap 'rm -f "$OUT"' EXIT

stage() {
  local name=$1
  shift
  "$@" > "$OUT" 2>&1
  local rc=$?
  if [ "$rc" -eq 0 ]; then
    echo "PASS $name"
    [ "$VERBOSE" -eq 1 ] && sed 's/^/    /' "$OUT"
  else
    echo "FAIL $name"
    sed 's/^/    /' "$OUT"
    FAILED=1
  fi
  return 0
}

structure() {
  python3 - "$ROOT" <<'PY'
import glob, os, re, sys
root = sys.argv[1]
bad = []
def read(rel):
    p = os.path.join(root, rel)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""

# 1. Command map (.agents/agents.md § "Pipeline — Command Map") <-> .claude/commands/flow-*.md
agents = read(".agents/agents.md")
m = re.search(r"^## Pipeline — Command Map\n(.*?)(?=^## )", agents, re.S | re.M)
mapped = set(re.findall(r"^\|\s*`/flow:([\w-]+)", m.group(1), re.M)) if m else set()
if not m:
    bad.append('.agents/agents.md: no "## Pipeline — Command Map" section')
files = {os.path.basename(p)[5:-3] for p in glob.glob(os.path.join(root, ".claude/commands/flow-*.md"))}
for c in sorted(mapped - files):
    bad.append(f"command map lists /flow:{c} but .claude/commands/flow-{c}.md is missing")
for c in sorted(files - mapped):
    bad.append(f".claude/commands/flow-{c}.md has no row in the command map")

# 2. Skill catalog <-> folders; SKILL.md frontmatter name == folder, has description
catalog = read(".agents/skills/README.md")
listed = set(re.findall(r"`\.agents/skills/([\w-]+)/SKILL\.md`", catalog))
folders = {os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(root, ".agents/skills/*/SKILL.md"))}
for s in sorted(listed - folders):
    bad.append(f".agents/skills/README.md lists {s} but .agents/skills/{s}/SKILL.md is missing")
for s in sorted(folders - listed):
    bad.append(f".agents/skills/{s}/SKILL.md is not in the .agents/skills/README.md catalog")
for s in sorted(folders):
    txt = read(f".agents/skills/{s}/SKILL.md")
    fm = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
    if not fm:
        bad.append(f".agents/skills/{s}/SKILL.md: no YAML frontmatter")
        continue
    name = re.search(r"^name:\s*(\S+)", fm.group(1), re.M)
    if not name or name.group(1).strip("\"'") != s:
        bad.append(f".agents/skills/{s}/SKILL.md: frontmatter name != folder name")
    if not re.search(r"^description:", fm.group(1), re.M):
        bad.append(f".agents/skills/{s}/SKILL.md: frontmatter has no description")

# 3. Role catalog <-> files
roles_readme = read(".agents/roles/README.md")
listed = set(re.findall(r"^\|\s*\*\*[^|]+\*\*\s*\|\s*`([\w-]+)\.md`", roles_readme, re.M)) - {"README"}
files = {os.path.basename(p)[:-3] for p in glob.glob(os.path.join(root, ".agents/roles/*.md"))} - {"README"}
for r in sorted(listed - files):
    bad.append(f".agents/roles/README.md lists {r}.md but the file is missing")
for r in sorted(files - listed):
    bad.append(f".agents/roles/{r}.md is not in the .agents/roles/README.md catalog")

# 4. Config: framework.mode, router paths exist
cfg = read("openspec/config.yaml")
mode = re.search(r"^framework:\s*\n(?:\s+.*\n)*?\s+mode:\s*\"?(\w+)\"?", cfg, re.M)
if not mode or mode.group(1) not in ("framework", "applied"):
    bad.append('openspec/config.yaml: framework.mode must be "framework" or "applied"')
router = re.search(r"^router:\s*\n((?:[ \t]+.*\n?)+)", cfg, re.M)
if not router:
    bad.append("openspec/config.yaml: no router block")
else:
    for key, path in re.findall(r"^\s+(\w+):\s*\"?([^\"\n#]+?)\"?\s*(?:#.*)?$", router.group(1), re.M):
        if not os.path.isfile(os.path.join(root, path)):
            bad.append(f"openspec/config.yaml router.{key}: {path} does not exist")

for b in bad:
    print(b)
print(f"structure: {len(bad)} problem(s)")
sys.exit(1 if bad else 0)
PY
}

markdownlint() {
  if command -v markdownlint-cli2 >/dev/null 2>&1; then
    (cd "$ROOT" && markdownlint-cli2 ".agents/**/*.md" ".claude/**/*.md" "*.md" "openspec/**/*.md" "#.worktrees" "#**/node_modules")
  else
    echo "markdownlint-cli2 not on PATH — CI runs it (.github/workflows/harness.yml)"
    return 3
  fi
}

stage cites python3 "$TOOLS/check-cites.py" "$ROOT"
stage adapters python3 "$TOOLS/check-adapters.py" "$ROOT"
stage structure structure
stage scripts bash -c "python3 -m py_compile '$TOOLS'/*.py '$ROOT/scripts/archive-teardown.py' && bash -n '$ROOT/scripts/gates.sh' && bash -n '$ROOT/scripts/check-harness.sh'"
markdownlint > "$OUT" 2>&1
case $? in
  0) echo "PASS markdownlint" ;;
  3) echo "SKIP markdownlint ($(cat "$OUT"))" ;;
  *) echo "FAIL markdownlint"; sed 's/^/    /' "$OUT"; FAILED=1 ;;
esac

exit "$FAILED"
