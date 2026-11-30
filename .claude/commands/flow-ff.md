---
description: Advocate → Planner; full PLAN fast-forward to the approve-plan gate
argument-hint: <change-name>
---

You invoked `/flow:ff` with arguments: $ARGUMENTS

PLAN fast-forward — `.agents/agents.md § "Pipeline — Command Map"` row `/flow:ff`; workflow `.agents/workflows/adaptive.md § "2. PLAN Phase"`: Advocate → Planner (= Strategist elevated; emits `plan.md` + `plan-spec.yaml` with `parallel_builders` clamped and `escalate_to_epic` set). Architect/Designer are on-demand BUILD roles, not spawned here. After the Planner returns, validate `plan-spec.yaml` against `openspec/schemas/plan-spec.schema.yaml` (re-prompt on failure), then fire the **approve-plan** gate.

`$ARGUMENTS` MUST be a kebab-case change name; if empty, ask the user.
