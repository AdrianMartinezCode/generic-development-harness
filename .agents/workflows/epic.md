# Epic Workflow — Pre-Planned Multi-Epic Projects

For **large, pre-planned projects** already broken down into epics and tasks outside the SDD
planning pipeline: the planning artifacts (INDEX.md, epic folders, task files with checklists)
exist, and this workflow drives **execution and verification** through them, one epic at a time —
apply → verify → PR → MERGE → archive. All artifacts are read from and written to
`openspec/changes/{change-name}/`. Shared sections:
`.agents/templates/workflow-base.md § "Harness-only Bypass"`.

## Human Gates

Format, display and the base options every gate below carries: `.agents/protocols/human-gate.md`; epic gates add only `.agents/protocols/human-gate.md § "Epic Extensions"` options.

## When to Use This Workflow

The router selects this workflow when the change folder has a root `INDEX.md` and `epic-*/`
subdirectories whose `EPIC.md` and task files already carry implementation specs (contracts,
checklists, Given/When/Then) — planning is effectively pre-done.

### Entry from PLAN's escalate_to_epic determination

Per `.agents/workflows/adaptive.md § "6. Epic Escalation Handoff"` (always human-confirmed at the
approve-plan gate): the orchestrator hands `proposal.md` + `plan.md` here, expands parent + child
descriptors and change folders with `.agents/skills/epic-spawner/SKILL.md` where needed, and invokes
`/flow:epic epic-{N}-{parent-slug}`. **No re-planning is performed at hand-off.**

## Prerequisites

- A **change name** (kebab-case) matching a folder in `openspec/changes/` with the structure below.
- `openspec/config.yaml` for project context and conventions.

## Artifact Structure (Expected)

```text
openspec/changes/{change-name}/
├── INDEX.md               # master plan — epic list
├── FEATURE_CONTEXT.md     # optional external feature context
├── alignment-report.md    # produced: Scout's alignment scan
├── progress.md            # produced: epic-level progress tracker
└── epic-N/
    ├── EPIC.md            # goal, task table, dependency order
    ├── EN-T1-{slug}.md    # task spec: checklist + acceptance criteria
    ├── build-log.md       # produced: cumulative handoff log
    ├── change-summary.md  # produced: Builder summary (Sentinel input)
    └── verify-report.md   # produced: per-epic verification
```

## Roles

| Phase | Role (`.agents/roles/<role>.md`) | Skill |
|-------|------|-------|
| Alignment scan (once) | Scout | `codebase-explorer` |
| Adapt specs (optional) | Advocate | `proposal-writer` |
| Apply (per task) | Builder | `dev-task-executor` |
| Verify (per epic) | Sentinel | `implementation-verifier` |
| PR + MERGE (per epic, in order) | Builder (delegated) | `git-lifecycle-manager` |
| Per-epic archive · Final archive | post-merge archive step (`.agents/protocols/auto-archive.md`) | `change-archiver` |

## DAG

```text
/flow:epic {change-name} → parse INDEX + progress
  → no alignment-report.md? Alignment Scan (Scout) → [gate: Proceed / Adapt / Fix manually]
  → per epic: branch hygiene → [gate: start epic] → Apply (Builder per task)
              → Verify (Sentinel; FAIL → rework) → epic PR → [gate: PR diff-review]
              → MERGE → per-epic archive → progress.md
  → all epics "Archived" → Final Archive
```

## Step 0: Parse INDEX and Detect Progress

**Role:** Orchestrator (inline). Read INDEX.md and progress.md (create it if absent — § "Progress
Tracker (`progress.md`)"); parse the epic list and task tables; determine completed/pending epics and
the next one; display totals, completed (with verdicts), next, remaining.

## Step 0.5: Alignment Scan (first run only)

**Role:** Scout · **Skill:** `codebase-explorer`. Runs once, when `alignment-report.md` does not
yet exist; skipped on resume.

### Scout Delegation — Alignment Scan

```text
> **Delegation base:** `.agents/templates/delegation-base.md` (standard preamble)

ALIGNMENT SCAN mode:

5. Read the master INDEX: openspec/changes/{change-name}/INDEX.md
6. Read the feature context (if it exists): openspec/changes/{change-name}/FEATURE_CONTEXT.md
7. Read EVERY epic's EPIC.md and ALL task files across ALL epics
8. Explore the actual codebase in the affected areas

Compare what the specs ASSUME with what EXISTS: (1) file paths, (2) naming conventions,
(3) dependency/package gaps, (4) pattern/architecture, (5) open questions from external
planning, (6) cross-epic dependency gaps. Severity: HIGH (blocks Builder), MEDIUM
(inconsistency), LOW (cosmetic). Produce: openspec/changes/{change-name}/alignment-report.md

The change name is: {change-name}
```

### Alignment Report Format (`alignment-report.md`)

Header: change name, date, verdict (READY | NEEDS_ADJUSTMENT), summary. Body: a table per category
(1-6) — item, spec assumes, actual, severity. Footer: adjustments ordered by severity.

### After the Alignment Scan

Display the report and gate:

> **Alignment scan complete.** Verdict: {verdict}. {N} HIGH, {N} MEDIUM, {N} LOW issues.
> - base options, plus:
> - **Proceed** -- Builder silently corrects known mismatches during implementation
> - **Adapt** -- Advocate rewrites task specs to fix HIGH/MEDIUM issues (Step 0.6)
> - **Fix manually** -- human updates specs; delete `alignment-report.md` to re-scan
> - **Review** -- read the full report before deciding

## Step 0.6: Adapt Task Specs (optional — on "Adapt" choice)

**Role:** Advocate · **Skill:** `proposal-writer`

### Advocate Delegation — Spec Adaptation

```text
> **Delegation base:** `.agents/templates/delegation-base.md` (standard preamble)

SPEC ADAPTATION mode:

5. Read the feature context: openspec/changes/{change-name}/FEATURE_CONTEXT.md
6. Read the alignment report: openspec/changes/{change-name}/alignment-report.md
7. Read the master INDEX: openspec/changes/{change-name}/INDEX.md

Edit task specs in place to match the codebase (paths, package names, imports,
dependencies, test patterns) — HIGH and MEDIUM issues only; LOW stays for the Builder.
DO NOT alter intent, scope, acceptance criteria or Given/When/Then (except paths); DO NOT
resolve open questions. Mark each edited file with an adaptation comment; update INDEX.md
if references changed.

The change name is: {change-name}
```

Then display files updated and issues resolved by severity.

## Step 0.9: Branch Hygiene Gate (before each epic)

**Role:** Orchestrator (inline). A **hard prerequisite** before any epic starts or resumes —
`.agents/protocols/git-lifecycle.md § "Branch Hygiene Gate — Context Switch Prerequisite"`, run per
`.agents/skills/git-lifecycle-manager/SKILL.md § "Branch Hygiene Check (Pre-Context-Switch)"`. On an
open branch: gate **Branch hygiene check failed. Found open branch `{branch-name}`.** — base options
plus **Complete** (merge per `.agents/workflows/adaptive.md § "MERGE"`, clean up, continue) and
**Abort** (delete the branch unmerged, continue). Do NOT proceed to Step 1 until all are resolved.

## Step 1: Epic Briefing + Human Gate

**Role:** Orchestrator (inline). For the next incomplete epic, read `epic-N/EPIC.md` (goal, task
count, dependency order), list each task file with its title, and gate:

> **Ready to start Epic N: {title}?** ({task count} tasks, scope: {areas})
> - base options (Approve starts implementation), plus:
> - **Skip** -- move to the next epic
> - **Stop** -- pause the pipeline here

## Step 2: Apply (Per Task) — Cumulative Build-Log Handoff

**Role:** Builder · **Skill:** `dev-task-executor`

### Epic Branch Setup (orchestrator-inline, once per epic)

Before any per-task Builder, provision `.worktrees/{change-name}-epic-N` **once** per epic (branch
`{change-name}/epic-N` off `origin/development` or the prior epic's branch) — **skip/attach-if-exists**
— per `.agents/skills/git-lifecycle-manager/SKILL.md § "Epic Executor Addendum"`. All per-task
Builders work INSIDE that worktree; parallel Builders may take ephemeral `isolation:"worktree"`
scratch copies committing back to the epic branch (`.agents/protocols/multi-agent-dispatch.md § "Worktree Isolation"`).

### Context Continuity Model

One Builder per task; context flows through the cumulative `epic-N/build-log.md` — each Builder
reads prior entries, executes, appends its own.

### Build-Log Format (`epic-N/build-log.md`)

Per entry: task ID + title, date, status; **Key decisions** · **Created / modified files** (paths,
purpose, key exports) · **Interfaces downstream tasks must follow** · **Deviations from task spec**
(or "None").

### Builder Delegation — Epic Mode

```text
> **Delegation base:** `.agents/templates/delegation-base.md` (standard preamble)

EPIC MODE:

5. Read the git lifecycle skill: .agents/skills/git-lifecycle-manager/SKILL.md
   (Epic Executor Addendum — branch setup, one-commit-per-task)
6. Read the feature context: openspec/changes/{change-name}/FEATURE_CONTEXT.md
7. Read the alignment report: openspec/changes/{change-name}/alignment-report.md
8. Read the epic file: openspec/changes/{change-name}/epic-N/EPIC.md
9. Read the task file: openspec/changes/{change-name}/epic-N/{task-file}.md
10. Read the build log (if it exists): openspec/changes/{change-name}/epic-N/build-log.md

- The TASK FILE is the primary input, not a plan-spec. FEATURE CONTEXT = the why.
  ALIGNMENT REPORT = known mismatches: use the ACTUAL convention, record it under
  "Deviations from task spec". BUILD LOG = prior interfaces: do NOT contradict them.
- Mark checklist items [x]; use the task file's commit message.
- AFTER the task, APPEND your entry to build-log.md (create it if absent).

The change name is: {change-name}
The current epic is: epic-N
Execute task: {task-file}
```

### Post-Apply Summary, Order, Parallelism

Follow EPIC.md's dependency order: delegate task file + build-log → Builder implements, marks `[x]`,
appends its entry, runs `.agents/contracts/sub-agent-contract.md § "Verification Run Rule"` →
proceed, or pause on failure. When `pipeline.parallel_tasks` is `true` and EPIC.md marks tasks
independent, dispatch in parallel per `.agents/protocols/parallel-dispatch.md` (each gets the
pre-batch build-log snapshot; merge entries in task-ID order). After the last task the Builder
writes `epic-N/change-summary.md`.

## Step 3: Verify (Per Epic)

**Role:** Sentinel · **Skill:** `implementation-verifier`

### Sentinel Delegation — Epic Mode

```text
> **Delegation base:** `.agents/templates/delegation-base.md` (standard preamble)

EPIC MODE:

5. Read the feature context: openspec/changes/{change-name}/FEATURE_CONTEXT.md
6. Read the epic file: openspec/changes/{change-name}/epic-N/EPIC.md
7. Read ALL task files in openspec/changes/{change-name}/epic-N/
8. Read the build log and change summary in openspec/changes/{change-name}/epic-N/
9. Read the master INDEX: openspec/changes/{change-name}/INDEX.md

- Task files replace the plan-spec: every checklist item [x], every Given/When/Then
  satisfied, every EPIC.md task implemented. BUILD LOG = cross-task coherence.
- Produce: openspec/changes/{change-name}/epic-N/verify-report.md

The change name is: {change-name}
Verify epic: epic-N
```

Verdict and rubric per `.agents/roles/sentinel.md § "Cross-Cutting Verification Checks"`. PASS →
Step 3.5; PASS_WITH_WARNINGS → warnings triage per `.agents/protocols/auto-archive.md § "Protocol"`
first; FAIL → rework the failing task within `epic-N/` per `.agents/protocols/rework.md`, then
re-verify.

## Step 3.5: Per-Epic PR + MERGE

1. **PR** — a delegated Builder pushes `{change-name}/epic-N` and opens its PR to `development`
   (`.agents/skills/git-lifecycle-manager/SKILL.md § "Epic Executor Addendum"`; body per
   `.agents/protocols/git-lifecycle.md § "PR Body Contents"`); record the PR URL in `progress.md`.
2. **PR diff-review gate** — `.agents/protocols/human-gate.md § "Gate Placement"`; only the human's
   explicit approval in chat approves.
3. **MERGE** — `.agents/workflows/adaptive.md § "MERGE"`, base always `development`. A dependent
   epic merges only after every epic it depends on (`INDEX.md` / `EPIC.md`) shows `Merged` in
   `progress.md`; independent epics in any order. Set `Merged`, then Step 4.

## Step 4: Per-Epic Archive

**Step:** post-merge archive step (`.agents/protocols/auto-archive.md`) · **Skill:**
`.agents/skills/change-archiver/SKILL.md § "Epic Per-Epic Archive Steps"`, run as a script step
(NOT an Agent spawn) by the MERGE delegation, scoped to that epic only.
**Pre-conditions:** epic PR merged, `epic-N/verify-report.md` PASS (no CRITICAL), all checklists `[x]`.
**Trigger:** `pipeline.auto_archive: true` ⇒ automatic; otherwise gate: Archive / Hold.

Scope: that one `epic-N/` — no folder move, no other `epic-M/`, no version-bump advisory; it marks
the epic "Archived" in `progress.md`. Archive PR and `--archive-only` teardown per
`.agents/protocols/auto-archive.md § "Archive PR"`. Then display epic title, task count, key
outcomes, deviations, remaining epics → Step 0.9.

## Step 5: Final Archive (After All Epics Archived)

**Step:** post-merge archive step · **Skill:**
`.agents/skills/change-archiver/SKILL.md § "Epic Final Archive Steps"`, a script step (NOT an Agent
spawn) once all epics show "Archived" in `progress.md` (else STOP, failed status).
**Trigger:** `pipeline.auto_archive: true` ⇒ automatic; otherwise gate: Close / Hold. Move the
folder to `openspec/changes/archive/YYYY-MM-DD-{change-name}/`, archive PR and `--archive-only`
teardown per `.agents/protocols/auto-archive.md § "Archive PR"`. Display change name, epic/task
counts, archive path, advisory.

## Progress Tracker (`progress.md`)

The orchestrator creates and maintains `progress.md`: overall status, a table (Epic | Title |
Tasks | Status | Verdict | PR | Merged | Date), current epic pointer, notes. Statuses: Pending,
In Progress, Complete, Archived, FAIL.

## State Detection

| Condition | State |
|-----------|-------|
| `INDEX.md` + `epic-*/` + no `alignment-report.md` | Fresh start — run alignment scan |
| `alignment-report.md` + no `progress.md` | Alignment done — create progress.md, start epic-1 |
| Some epics "Pending" or "In Progress" | Resumable — continue from next pending epic |
| An epic "Complete", PASS, no PR | Open the epic PR (Step 3.5) |
| An epic's PR open, approved in chat | MERGE (Step 3.5) |
| An epic `Merged`, not "Archived" | Per-epic archive (Step 4) |
| An epic shows FAIL | Blocked — needs rework or human decision |
| A dependency epic not `Merged` | The dependent epic's MERGE waits |
| All epics "Archived" | Ready for final archive (Step 5) |

Each epic is a natural breakpoint; `/flow:continue {change-name}` or `/flow:epic {change-name}`
resumes from the next pending step.

## Escalation

- **Task scope exceeds its spec** — pause; flag for re-scoping or spec amendment.
- **Undeclared cross-epic dependency** — pause; flag for an INDEX.md update / epic reordering.
- **Verification fails after rework exhausted** (`pipeline.rework_max_iterations`) — pause; recommend replanning the epic.
- **Alignment scan reveals blocking mismatches** — pause; present the alignment gate (Proceed / Adapt / Fix manually).

## Git Protocol (Epic-Specific)

Shared steps: `.agents/protocols/git-lifecycle.md § "Step Applicability Matrix"`; epic bash:
`.agents/skills/git-lifecycle-manager/SKILL.md § "Epic Executor Addendum"`. Differences:

- **Branch**: one per epic, `{change-name}/epic-N` (not `{prefix}/{change-name}`) — from the previous epic's branch while unmerged, else `development`; independent epics always from `development`.
- **Commit**: one per task, the task file's commit message.

## Epic-Specific Constraints

- Consumes pre-existing planning artifacts; never generates them.
- One branch and one PR per epic; never mix epics on a branch.
- `build-log.md` is the single source of cross-task context: every Builder MUST read it first and append after — **decisions, patterns, interfaces, deviations**, not file contents.
- `progress.md` is the single source of truth for cross-session state; verify reports live in their `epic-N/` folders.
- Agents never deploy; human-run post-merge steps per `.agents/protocols/human-gate.md § "Human-run Steps"`.
