---
name: task-planner
description: Break down the proposal into a phased, actionable task checklist. Authors the phased checklist as a section of plan.md with hierarchical checkboxes.
metadata:
  owner: Strategist
  version: "0.1.0"
---
# Task Planner

## Purpose

Turn the proposal into a phased, ordered task checklist authored as a section of `plan.md`: each task specific, actionable, verifiable and one-session sized, in checkbox form so the Builder can mark it complete. Supports TDD (RED → GREEN → REFACTOR) when applicable.

## When to Use This Skill

- The Strategist is invoked for the Tasks step of PLAN (`proposal.md` exists; `/flow:continue` or `/flow:ff`).

## Inputs

`openspec/changes/<change-name>/proposal.md` · `openspec/config.yaml` (`rules.tasks`).

## Outputs

The phased task checklist as a section of `openspec/changes/<change-name>/plan.md` · the JSON envelope.

## Algorithm / Steps

1. **Verify inputs** — `proposal.md` missing → return status "blocked".
2. **Load** the proposal; **apply `rules.tasks`** from `config.yaml`.
3. **Map to phases** — Foundation (setup, scaffolding, shared types, config) · Core Implementation (feature logic, components, handlers) · Integration (wiring, state, API) · Testing (unit / integration / E2E against the acceptance criteria in `proposal.md` / `plan-spec.yaml`) · Cleanup (refactors, docs, dead code).
4. **Create tasks** per phase with hierarchical numbering (1.1, 1.2, 2.1, …).
5. **Per-task requirements** — specific, actionable, verifiable (criteria or verification command), small (≤ 5 files unless justified), concrete paths from the proposal and the codebase.
6. **Parallelism annotations** (when `pipeline.parallel_tasks` is `true`; otherwise omit them) — annotate every task in a phase with one of:
   - `[independent]` — no dependency on other tasks in the phase; MUST declare its file set on a `**Files**:` line; concurrently running `[independent]` file sets MUST NOT overlap (`.agents/protocols/parallel-dispatch.md` validates disjointness) — overlapping tasks use `[after:]` instead.
   - `[after: <task-ids>]` — runs only after the listed tasks (e.g. `[after: 2.1, 2.2]`): it reads or modifies their files, or depends on their output.
   - No annotation — sequential (the default).
7. **Testing tasks** map to the acceptance criteria (e.g. "Verify acceptance criterion 1 from proposal.md").
8. **TDD pattern** when applicable: RED (failing test) → GREEN → REFACTOR.
9. **Author the checklist** as a `plan.md` section: `- [ ] 1.1 Task description`.
10. **TDD-edit decision (MUST)** — run the checkpoint at `.agents/templates/workflow-base.md § "TDD-edit decision checkpoint"` (here "TDD" is the Technical Design Document tree at `project.layout.tdd_docs`, NOT the test-driven-development pattern of step 8): positive → a `role: designer` spawn in `plan-spec.yaml`'s `build.spawns` placed before the Builders that consume the TDD content; negative → the one-line `"No TDD edit needed because …"` statement in `plan.md`; skipped entirely when `harness_only: true`.
11. **Return envelope** — `next_recommended` `["apply"]`.

## Cross-surface awareness

When tasks change the workflow or command surface (adding, removing, renaming `/flow:*` commands, routing-tree edits), the task list MUST cover `.claude/commands/` alongside `.agents/`: the harness reads slash commands from `.claude/commands/<name>.md`, so a change that updates only `.agents/agents.md` leaves the `flow-*.md` files out of sync. Scan both directories at task-planning time.

## Task Sizing Rules

- Each task **≤ 5 files** unless explicitly justified, **one session**; prefer many small tasks; Phase N never depends on Phase N+1; order by dependency within a phase; never mix refactoring with feature work; group testing scenarios logically.

## Example Output Headings

### plan.md task checklist (with parallel annotations — when `pipeline.parallel_tasks: true`)

- **Phase 2: Core Implementation**
  - [ ] 2.1 [independent] Add `/users` endpoint in `api/users.ts`
    - **Files**: `api/users.ts`
  - [ ] 2.2 [independent] Add `/products` endpoint in `api/products.ts`
    - **Files**: `api/products.ts`
  - [ ] 2.3 [after: 2.1, 2.2] Add shared auth middleware in `api/middleware/auth.ts`
    - **Files**: `api/middleware/auth.ts`
- **Phase 4: Testing**
  - [ ] 4.1 Verify acceptance criterion 1 from proposal.md
