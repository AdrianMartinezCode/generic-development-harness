#!/usr/bin/env python3
"""Harness citation resolver — `bash scripts/check-harness.sh` runs it.

Scans the citer files, extracts (a) repo-relative paths and (b) `path § "Heading"` cites,
and prints the ones that do not resolve, one per line, one per line:

    citers=N paths_ok=N paths_bad=N secs_ok=N secs_bad=N
       PATH <citer> <path>
       SEC  <citer> <target-or-(self)> § "<heading>"
       SEC-NOFILE <citer> <target> § "<heading>"

Usage:
    python3 check-cites.py [repo_root]                     # print; exit 1 if any failure
    python3 check-cites.py [repo_root] --compare BASELINE  # print; exit 1 only on entries NOT in BASELINE
                                                           # (multiset: an entry repeated more often than
                                                           # in the baseline is NEW)

Checkout-independent: targets that are gitignored by design (`openspec/config.local.yaml`,
`node_modules/`, `.worktrees/`, `.codebase-memory/`, `dist/`) and project-owned trees that a fresh template
does not have yet (`docs/`, `technical-design-document/`, `openspec/changes/`) are skipped as PATH targets.
Citers under the gitignored worktree roots `.claude/worktrees/**` and `.worktrees/**` are skipped, and a `§`
target is never resolved into them.
"""
import collections
import glob
import os
import re
import sys

args = [a for a in sys.argv[1:]]
baseline = None
if "--compare" in args:
    i = args.index("--compare")
    baseline = args[i + 1]
    del args[i:i + 2]
root = os.path.abspath(args[0] if args else ".")

CITER_GLOBS = (".agents/**/*", ".claude/**/*", "CLAUDE.md", "AGENTS.md", "README.md", "openspec/config.yaml",
               "openspec/config.local.example.yaml", "openspec/schemas/*", "openspec/*/registry.md",
               "openspec/memory/INDEX.md", "scripts/**/*", ".github/**/*")
CITER_EXT = (".md", ".json", ".yaml", ".yml", ".ts", ".py", ".sh", "")
citers = []
for pat in CITER_GLOBS:
    for p in sorted(glob.glob(os.path.join(root, pat), recursive=True)):
        if os.path.relpath(p, root).startswith((".claude/worktrees/", ".worktrees/")):
            continue  # D-3: gitignored worktree copies of the harness are never citers
        if os.path.isfile(p) and "node_modules" not in p and "/dist/" not in p and os.path.splitext(p)[1] in CITER_EXT:
            citers.append(p)

PATH_RE = re.compile(r'(?<![\w/@.-])((?:\.agents|\.claude|\.github|openspec|scripts)/[\w./@-]+)')
SEC_RE = re.compile(r'`?((?:[\w@.-]+/)*[\w@.-]+\.(?:md|yaml))?`?\s*§\s*"([^"\n]+)"')
SKIP_PREFIX = ("openspec/changes/", ".worktrees/", ".codebase-memory/", ".claude/worktrees/", ".claude/skills/",
               "openspec/memory/feedback/", "openspec/memory/project/", "openspec/memory/reference/")
SKIP_PART = ("node_modules", "/dist/")
SKIP_EXACT = ("openspec/config.local.yaml", ".claude/settings.local.json")
WALK_EXCLUDE = (".worktrees", "worktrees", "node_modules", ".git", "dist", ".codebase-memory")


def headings(path):
    try:
        txt = open(path, encoding="utf-8").read()
    except Exception:
        return set()
    fence = False
    hs = set()
    for ln in txt.split("\n"):
        if ln.startswith("```"):
            fence = not fence
            continue
        if not fence and re.match(r"^#{1,6} ", ln):
            h = re.sub(r"^#{1,6} ", "", ln).strip()
            hs.add(h)
            hs.add(re.sub(r"[*`_]", "", h))
    return hs


OPTIONAL_TREES = ("docs/", "technical-design-document/")
_walk_cache = None


def all_files():
    global _walk_cache
    if _walk_cache is None:
        _walk_cache = []
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in WALK_EXCLUDE]
            for f in files:
                _walk_cache.append(os.path.join(d, f))
    return _walk_cache


def resolve_target(target):
    """Return the citer-independent file for a `path § …` target: exact repo-relative path first,
    then the unique file whose path ends with the target (so `release-planner/SKILL.md` never
    resolves to another skill's SKILL.md), then basename as a last resort. Project-owned optional trees
    (`docs/`, `technical-design-document/`) that do not exist resolve to the sentinel "OPTIONAL"."""
    direct = os.path.join(root, target)
    if os.path.isfile(direct):
        return direct
    if target.startswith(OPTIONAL_TREES) and not os.path.exists(os.path.join(root, target.split("/")[0])):
        return "OPTIONAL"
    suffix = "/" + target
    cands = [f for f in all_files() if f.endswith(suffix)]
    if not cands:
        base = os.path.basename(target)
        cands = [f for f in all_files() if os.path.basename(f) == base]
    cands.sort()
    return cands[0] if cands else None


paths_ok = paths_bad = secs_ok = secs_bad = 0
bad = []
for c in citers:
    try:
        txt = open(c, encoding="utf-8", errors="replace").read()
    except Exception:
        continue
    rel = os.path.relpath(c, root)
    for m in PATH_RE.finditer(txt):
        p = m.group(1).rstrip(".,;:)`'\"")
        if any(ch in p for ch in "{}<>*$") or p.endswith(("/", "-")) or "/N-" in p or "YYYY" in p:
            continue
        if p.startswith(SKIP_PREFIX) or any(s in p for s in SKIP_PART) or p in SKIP_EXACT:
            continue
        if os.path.exists(os.path.join(root, p)):
            paths_ok += 1
        else:
            paths_bad += 1
            bad.append(("PATH", rel, p))
    for m in SEC_RE.finditer(txt):
        target = m.group(1)
        head = m.group(2).strip()
        if head == "Heading" or head.startswith(("<", "{")):
            continue  # illustration of the cite syntax, not a cite
        if target and (target.startswith("<") or "{" in target):
            continue
        if not target:
            tpath = c
        else:
            tpath = resolve_target(target)
            if tpath == "OPTIONAL":
                continue
            if not tpath:
                secs_bad += 1
                bad.append(("SEC-NOFILE", rel, f'{target} § "{head}"'))
                continue
        hs = headings(tpath)
        if head in hs or re.sub(r"[*`_]", "", head) in hs or any(h.startswith(head) for h in hs):
            secs_ok += 1
        else:
            secs_bad += 1
            bad.append(("SEC", rel, f'{target or "(self)"} § "{head}"'))

print(f"citers={len(citers)} paths_ok={paths_ok} paths_bad={paths_bad} secs_ok={secs_ok} secs_bad={secs_bad}")
lines = ["   " + " ".join(b) for b in bad]
for ln in lines:
    print(ln)

if baseline is None:
    sys.exit(1 if bad else 0)

base_counts = collections.Counter()
for ln in open(baseline, encoding="utf-8"):
    ln = ln.rstrip("\n")
    if ln.startswith("   "):
        base_counts[ln] += 1
now_counts = collections.Counter(lines)
new = []
for ln, n in sorted(now_counts.items()):
    if n > base_counts.get(ln, 0):
        new.append((ln, n, base_counts.get(ln, 0)))
gone = sum(1 for ln, n in base_counts.items() if now_counts.get(ln, 0) < n)
print(f"compare: baseline_entries={sum(base_counts.values())} now_entries={len(lines)} new={len(new)} repaired={gone}")
for ln, n, b in new:
    print(f"NEW (now {n}, baseline {b}):{ln}")
sys.exit(1 if new else 0)
