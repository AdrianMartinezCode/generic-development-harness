---
name: epic-spawner
description: Compute the next epic-N number and spawn parent + child epic descriptors and matching openspec change folders. Honours the "never touch existing epics" invariant.
metadata:
  owner: Designer
  version: "0.1.0"
---

# Epic Spawner — N+1 Numbering + Parent/Child Spawn

## Purpose

Compute the next available epic number and create parent + child descriptors and matching
`openspec/changes/` folders when PLAN sets `escalate_to_epic: true`; children are seeded with a stub
`INDEX.md` + `epic-*/` task specs from the clusters' remediation stubs, then the workflow hands off
to `.agents/workflows/epic.md` (`/flow:epic`) with no re-planning. Below, `<epic_briefs>` =
`project.layout.epic_briefs`.

## When to Use This Skill

Load this skill ONLY when PLAN sets `escalate_to_epic: true` (the Designer loads it on demand) or
on the epic executor path. Escalation-to-epic is the only mechanism that spawns epics.

## Inputs

- `coherence_report` — from the Designer's same-session TDD work (`.agents/skills/tdd-author/SKILL.md`);
  `clusters`, each with `title`, `affected_sections`, `remediation_stubs`. No TDD tree ⇒ the
  clusters are the independent workstreams `plan.md` names for the escalation.
- `proposal_path` — the change's `proposal.md` (intent / scope copied into the parent descriptor).
- `<epic_briefs>` — for max-N detection (read-only sweep).

## Outputs

- `<epic_briefs>/epic-{N}-{parent-slug}.md` — parent descriptor (write-once, read-only after).
- `<epic_briefs>/epic-{N}{a,b,c,...}-{child-slug}.md` — child descriptors (one per cluster).
- `openspec/changes/epic-{N}{a,b,...}/` — change folders, each seeded with a stub `INDEX.md` plus `epic-*/` task specs (the layout per `.agents/workflows/epic.md § "Artifact Structure (Expected)"`).
- JSON envelope confirming the "never touch existing epics" invariant and the spawned `N`.

## Algorithm / Steps

### Step 1 — Compute N

```text
numeric_ids = []
FOR f IN glob("<epic_briefs>/epic-*.md"):
  # Accept epic-12-foo.md, epic-12a-foo.md; warn + skip epic-foo.md, epic-.md, epic-12b3-foo.md
  match = regex_match(basename(f), r'^epic-(\d+)([a-z]+)?-')
  IF match: numeric_ids.append(int(match.group(1)))
  ELSE: log_warning("Malformed epic filename, skipped: " + f)
N = 1 IF numeric_ids is empty ELSE max(numeric_ids) + 1
```

Edge cases: `epic-1` + `epic-1a` + `epic-1b` all extract `N=1`, `+1` yields `2`; holes in numbering
→ `+1` of MAX, never filled; an `N` once allocated to an archived/deleted epic is **NEVER** reused.

### Step 2 — Compute parent + child slugs

`parent_slug = slugify(coherence_report.title or proposal.title)`; child `i` (0-based) gets suffix
`chr(ord('a') + i)`, `slugify(cluster.title)`, scope `cluster.affected_sections`, stubs
`cluster.remediation_stubs`. More than 26 clusters → `status: "failed"`, "split manually into
separate parents". Letters start at `a` and never skip or repeat within one `N`.

### Step 3 — "Never touch existing epics" guard (pre-write)

`pre_existing` = every `<epic_briefs>/epic-[0-9]*.md` (`M < N`). Any of them in
`git status --porcelain <epic_briefs>` → `status: "failed"`: "A pre-existing epic file is modified
in the working tree. Restore it (`git checkout -- <epic_briefs>`) before retrying." No code path
may modify an already-allocated `epic-{M}*.md`, even to "improve" it.

### Step 4 — Spawn files

```text
Write <epic_briefs>/epic-{N}-{parent_slug}.md        # intent/scope from proposal.md; lists children; "Status: Pending"
FOR child IN children:
  Write <epic_briefs>/epic-{N}{suffix}-{slug}.md      # scope, affected sections, acceptance criteria
  mkdir openspec/changes/epic-{N}{suffix}/            # bare child id, no slug
  Write openspec/changes/epic-{N}{suffix}/INDEX.md    # master plan listing its epics
  Write openspec/changes/epic-{N}{suffix}/epic-1/EPIC.md            # goal, task table, dependency order
  Write openspec/changes/epic-{N}{suffix}/epic-1/E1-T1-{slug}.md    # one per stub, Given/When/Then checklist
```

Descriptors are read-only after this write. The change folders use exactly the layout
`.agents/workflows/epic.md` consumes — NOT a flat tasks.md.

### Step 5 — Re-run the guard (post-write)

Any `pre_existing` file now modified or deleted in `git status --porcelain <epic_briefs>` is a
spawner bug: return `failed` and name it.

### Step 6 — Return JSON envelope

```jsonc
{
  "status": "ok",
  "executive_summary": "Spawned epic-{N} with {count} children: {names}",
  "artifacts": [
    {"name": "parent descriptor", "path": "<epic_briefs>/epic-{N}-{parent-slug}.md"},
    {"name": "child a descriptor", "path": "<epic_briefs>/epic-{N}a-{slug-a}.md"},
    {"name": "child a change folder", "path": "openspec/changes/epic-{N}a/"}
    /* ... one row per child ... */
  ],
  "next_recommended": ["/flow:epic epic-{N}-{parent-slug}"],
  "invariants_verified": {
    "never_touch_existing_epics": true,
    "n_plus_1_correct": true,
    "max_existing_n": "{max-N-from-step-1}",
    "spawned_n": "{N}"
  },
  "risks": []
}
```

The `invariants_verified` block is the canonical Sentinel-greppable confirmation.

## Task Sizing Rules

- One spawn per invocation; more than 26 clusters → error out and ask the human to split.
- The spawner only writes; it never modifies existing files.

## Cross-References

- Escalation triggers and gate options: `.agents/protocols/human-gate.md § "Epic Extensions"`;
  `.agents/templates/workflow-base.md § "On-demand Designer (TDD authoring in BUILD)"`.
- Role file `.agents/roles/designer.md`; companion skill `.agents/skills/tdd-author/SKILL.md`;
  hand-off workflow `.agents/workflows/epic.md`.
