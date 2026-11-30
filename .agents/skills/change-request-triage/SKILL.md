---
name: change-request-triage
description: Evaluate a change request for size/type/risk and blockers, and emit scope signals consumed by the Planner.
metadata:
  owner: multi-owner   # loaded conditionally by Advocate, Strategist (Planner / combined-planner) — no single role lists this as core
  version: "0.1.0"
---

# Change Request Triage

## Purpose

Evaluate a change request's scope, feasibility and risk, and emit **scope signals** the Planner consumes for `plan-spec.yaml` — chiefly `escalate_to_epic` and the Scout fan-out breadth. It does **not** select a workflow file: the harness runs one adaptive pipeline (`.agents/workflows/adaptive.md`) and the Planner decides scale dynamically.

## When to Use This Skill

- An ambiguous, cross-cutting or risky request needs a scope read in PLAN; sizing work for `escalate_to_epic` and fan-out breadth.

## Inputs

The change request (inline, or a document in the docs area) · repo context.

## Outputs

- A triage assessment appended to the request, or a standalone triage note in the decision records, carrying the Planner's scope signals (size/risk, `escalate_to_epic` recommendation, fan-out breadth).

## Algorithm / Steps

1. Read the request thoroughly.
2. Locate the affected parts of the codebase — `.agents/protocols/codebase-memory.md § "Read-side — answering codebase questions"` when configured, else Grep/Glob/Read.
3. Classify — **Size / scale**: scoped (1–4 tasks), broad (5+ tasks, exploration needed), epic-scale (architecture decisions, multiple workstreams, formal specs) · **Type**: feature, refactor, bugfix, infrastructure, documentation · **Risk**: low (isolated), medium (cross-cutting), high (foundational).
4. Check blockers — missing dependencies/tooling, conflicts with ongoing work, unclear requirements.
5. Recommend — ready for planning · needs clarification (specific questions) · needs prerequisite work (list it).
6. **Scope signals for the Planner** — **`escalate_to_epic` recommendation**: `true` for epic-scale work (the Planner sets `escalate_to_epic: true` and the harness hands off to `.agents/workflows/epic.md`), else `false`; **Explorer fan-out breadth hint**: how many parallel explorers the Scout should spawn, from blast radius / code areas touched.

## Task Sizing Rules

- Single step, no implementation tasks; ≤ **1 page**; list **specific questions** rather than assuming.

## Example Output Headings

### Triage note (`TRIAGE_<slug>.md`)

Change Request Reference · Classification (Size / Scale, Type, Risk) · Affected Areas · Blockers / Open Questions · Scope Signals for the Planner (`escalate_to_epic` recommendation + rationale; Explorer fan-out breadth hint) · Recommendation · Next Steps
