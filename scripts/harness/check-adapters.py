#!/usr/bin/env python3
"""Adapter parity — `.agents/` is canonical, adapters are thin (.agents/rules/README.md § "Adapters").

  CLAUDE.md                     <= 600 B; has the line `@.agents/contracts/everyone.md`; repeats no everyone.md line
  AGENTS.md                     <= 600 B; names `.agents/contracts/everyone.md`; repeats no everyone.md line
  .agents/rules/README.md table every `.agents/rules/<x>.md` (README excepted) has a row and every row a home;
                                a PATH row (second column = backticked globs) has `.claude/rules/<x>.md`
                                (<= 300 B, `paths:` == the row's globs, pointer `.agents/rules/<x>.md`, no home line);
                                a CLAUSE row (anything else) has no adapter
  .claude/rules/*.md            each one belongs to a PATH row
  .claude/skills/<s>/SKILL.md   (optional) <= 600 B; frontmatter `name` + `description`; pointer to an existing
                                `.agents/skills/<s>/SKILL.md`; no home line
Exit 1 on any problem; prints one line per check."""
import glob
import os
import re
import sys

root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
bad = 0


def say(ok, msg):
    global bad
    print(f"  {'ok  ' if ok else 'FAIL'} {msg}")
    if not ok:
        bad += 1


def read(rel):
    p = os.path.join(root, rel)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else None


def size(rel):
    return os.path.getsize(os.path.join(root, rel))


def frontmatter(txt):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)\Z", txt, re.S)
    return (m.group(1), m.group(2)) if m else ("", txt)


def paths_of(fm):
    m = re.search(r"^paths:\s*\[(.*)\]\s*$", fm, re.M)
    if m:
        return sorted(x.strip().strip("\"'") for x in m.group(1).split(",") if x.strip())
    m = re.search(r"^paths:\s*\n((?:\s+-\s+.*\n?)+)", fm, re.M)
    if m:
        return sorted(x.strip()[1:].strip().strip("\"'") for x in m.group(1).splitlines() if x.strip())
    return None


def body_lines(txt):
    """Content lines long enough to be a rule sentence (a repeated one is a copy, not a pointer)."""
    return [ln.strip() for ln in frontmatter(txt)[1].splitlines() if len(ln.strip()) > 40]


def no_copy(adapter_txt, home_txt, label):
    copied = [ln for ln in body_lines(home_txt) if ln in adapter_txt]
    say(not copied, f"{label}: {len(copied)} home line(s) copied" if copied else f"{label}: zero home lines copied")


everyone = read(".agents/contracts/everyone.md")
say(everyone is not None, ".agents/contracts/everyone.md exists")

# ---- CLAUDE.md / AGENTS.md
for name, need in (("CLAUDE.md", "@.agents/contracts/everyone.md"), ("AGENTS.md", ".agents/contracts/everyone.md")):
    txt = read(name)
    if txt is None:
        say(False, f"{name} exists")
        continue
    say(size(name) <= 600, f"{name}: {size(name)} B <= 600 B")
    if name == "CLAUDE.md":
        say(any(ln.strip() == need for ln in txt.splitlines()), f"{name}: has the line `{need}`")
    else:
        say(need in txt, f"{name}: names `{need}`")
    if everyone:
        no_copy(txt, everyone, name)

# ---- rules table
readme = read(".agents/rules/README.md") or ""
rows = {}
for ln in readme.splitlines():
    m = re.match(r"^\|\s*`([\w.-]+\.md)`\s*\|\s*(.*?)\s*\|\s*$", ln)
    if not m:
        continue
    col = m.group(2)
    globs = re.findall(r"`([^`]+)`", col)
    is_path = bool(globs) and re.fullmatch(r"(?:`[^`]+`\s*,?\s*)+", col) is not None
    rows[m.group(1)] = sorted(globs) if is_path else None

homes = sorted(os.path.basename(p) for p in glob.glob(os.path.join(root, ".agents/rules/*.md"))
               if os.path.basename(p) != "README.md")
for h in homes:
    say(h in rows, f".agents/rules/{h}: has a row in .agents/rules/README.md")
for name, globs in sorted(rows.items()):
    home = read(f".agents/rules/{name}")
    say(home is not None, f".agents/rules/{name}: row has a home")
    adapter_rel = f".claude/rules/{name}"
    adapter = read(adapter_rel)
    if globs is None:
        say(adapter is None, f"{adapter_rel}: clause row has no adapter")
        continue
    if adapter is None:
        say(False, f"{adapter_rel}: path row has an adapter")
        continue
    fm, body = frontmatter(adapter)
    say(size(adapter_rel) <= 300, f"{adapter_rel}: {size(adapter_rel)} B <= 300 B")
    say(paths_of(fm) == globs, f"{adapter_rel}: paths {paths_of(fm)} == README row {globs}")
    say(f".agents/rules/{name}" in body, f"{adapter_rel}: points to .agents/rules/{name}")
    if home:
        no_copy(adapter, home, adapter_rel)

for p in sorted(glob.glob(os.path.join(root, ".claude/rules/*.md"))):
    name = os.path.basename(p)
    say(rows.get(name) is not None, f".claude/rules/{name}: belongs to a PATH row")

# ---- optional skill adapters
for p in sorted(glob.glob(os.path.join(root, ".claude/skills/*/SKILL.md"))):
    rel = os.path.relpath(p, root)
    slug = os.path.basename(os.path.dirname(p))
    txt = read(rel)
    fm, body = frontmatter(txt)
    home_rel = f".agents/skills/{slug}/SKILL.md"
    home = read(home_rel)
    say(size(rel) <= 600, f"{rel}: {size(rel)} B <= 600 B")
    say(re.search(r"^name:", fm, re.M) is not None and re.search(r"^description:", fm, re.M) is not None,
        f"{rel}: frontmatter has name + description")
    say(home is not None and home_rel in body, f"{rel}: points to existing {home_rel}")
    if home:
        no_copy(txt, home, rel)

print(f"check-adapters: {'FAIL' if bad else 'PASS'} ({bad} problem(s))")
sys.exit(1 if bad else 0)
