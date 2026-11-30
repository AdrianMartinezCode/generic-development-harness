# Dynamic Planning Protocol

**Config gate**: Always active.

## Purpose

Dynamic planning is the **PRIMARY path**, folded into `.agents/workflows/adaptive.md § PLAN` (Scout fans out N explorers at runtime; the Planner authors the BUILD DAG in `plan-spec.yaml`). This protocol defines the **one piece that runs inline in the orchestrator** — the lightweight **Request Analysis** that sizes the Scout dispatch. It does NOT author a plan, pick a preset, or select roles.

## Step 1 — Request Analysis (orchestrator-inline prompt evaluation)

Before dispatching Scout, one cheap evaluation of the user prompt to decide **exploration breadth only**:

- **Intent**: What is the user trying to accomplish?
- **Domain signals**: Which parts of the codebase are involved? (the `project.layout.*` areas, harness, docs)
- **Blast radius**: Roughly how many files/components/modules are affected?
- **Uncertainty**: How much of the scope is unknown and needs exploration?

The output is an **in-context breadth hint** passed to Scout, which decides its runtime fan-out (`.agents/roles/scout.md § "Dynamic Explorer Fan-Out (PLAN)"`).
