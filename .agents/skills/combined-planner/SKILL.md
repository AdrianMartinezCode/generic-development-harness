---
name: combined-planner
description: Author the PLAN for the adaptive pipeline — a single narrative plan.md plus the machine-readable plan-spec.yaml BUILD DAG.
metadata:
  owner: Strategist
  version: "0.3.0"
---

# Combined Planner (PLAN -> plan.md + plan-spec.yaml)

## Purpose

Author the PLAN in one pass: `plan.md` plus `plan-spec.yaml` (the BUILD DAG the orchestrator executes verbatim). `/flow:ff` routes here.

## When to Use This Skill

- The orchestrator delegates the Planner step; `/flow:ff <name>`.

## Inputs

Change name · the request · `openspec/changes/<change-name>/proposal.md` and `exploration.md` when present · `openspec/config.yaml` · `openspec/schemas/plan-spec.schema.yaml` (the authoritative contract) · `.agents/skills/change-request-triage/SKILL.md` for scope signals.

## Outputs

`openspec/changes/<change-name>/plan.md` · `openspec/changes/<change-name>/plan-spec.yaml` · the JSON envelope.

## Algorithm / Steps

1. **Read config** — `openspec/config.yaml` (context, `pipeline.max_parallel_builders`, `pipeline.reflection_depth`).
2. **Read scope signals** via `change-request-triage`: size (informs fan-out and `escalate_to_epic`, never a rejection), type, risk.
3. **Gather codebase context** so the plan and DAG name concrete file paths under `project.layout.*`.
4. **Write plan.md** with ALL of the following sections — the canonical `plan.md` shape:

   ```markdown
   # Plan: <change-name>

   ## Classification
   - Size: <rough task count / blast radius>
   - Type: <feature|bugfix|refactor|infrastructure|documentation>
   - Risk: <low|medium|high>

   ## Intent
   <1-2 paragraphs describing the change — collapsed proposal content>

   ## Affected Files
   | File | Action | Purpose |
   |------|--------|---------|

   ## Requirements
   - REQ-1: <requirement with acceptance criteria, using RFC 2119 keywords>
   - REQ-2: <requirement with acceptance criteria>

   ## Design Notes
   <Key design decisions with rationale, if any. Omit for trivial changes.>

   ## Tasks
   - [ ] 1. <task description> in `<file-path>`
   - [ ] 2. <task description> in `<file-path>`

   ## Rollback
   <One-line rollback strategy>
   ```

5. **Write plan-spec.yaml** per `.agents/roles/strategist.md § "Author plan-spec.yaml (machine-readable BUILD DAG)"` (`acceptance_criteria_ref` may point at `proposal.md#acceptance-criteria` or the `plan.md` Requirements section).
6. **TDD-edit decision (MUST)** — run the checkpoint at `.agents/templates/workflow-base.md § "TDD-edit decision checkpoint"`: positive → a `role: designer` spawn in `build.spawns` before the Builders that consume the TDD content; negative → the one-line `"No TDD edit needed because …"` in the plan narrative; skipped when `harness_only: true`.
7. **Validate sufficiency** — Requirements use RFC 2119 keywords with testable acceptance criteria; Tasks are specific, actionable, verifiable, with declared file sets; `plan-spec.yaml` validates.
8. **Return envelope** — artifacts (`plan.md`, `plan-spec.yaml`), `next_recommended` `["apply"]`.

## Task Sizing Rules

- Single pass; `plan.md` ≤ 16384 B by `wc -c`, MUST have all 7 sections; tasks one-session sized with a declared file set. Epic-scale work sets `escalate_to_epic: true` (the strategist home cited in step 5) — PLAN never rejects a change by size.
