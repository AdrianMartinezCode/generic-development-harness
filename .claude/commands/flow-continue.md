---
description: DAG-aware next-phase dispatcher per agents.md Command Map
argument-hint: [change-name]
---

You invoked `/flow:continue` with arguments: $ARGUMENTS

DAG-aware next-phase dispatcher — `.agents/agents.md § "Pipeline — Command Map"` row `/flow:continue`; workflow `.agents/workflows/adaptive.md` (an epic folder — `INDEX.md` + `epic-*/` — routes to `.agents/workflows/epic.md` instead). Dispatch follows the produced artifacts and `plan-spec.yaml`:

| State | Next |
|---|---|
| `change.md` only (`/flow:fast` lane) | PR open ⇒ PR diff-review gate, then MERGE; a tripwire ⇒ `.agents/workflows/fast.md § "Escalation"`; neither ⇒ re-spawn the lane Builder, `change.md` as its brief |
| No `exploration.md` | Scout (PLAN) |
| `exploration.md`, no `proposal.md` | Advocate (PLAN) |
| `proposal.md`, no `plan.md` + `plan-spec.yaml` | Planner (PLAN) |
| `plan-spec.yaml`, approve-plan gate not passed | fire the approve-plan gate; `escalate_to_epic: true` approved → `.agents/workflows/epic.md` |
| Approved, BUILD spawns incomplete | next `build.spawns` group (Builders + on-demand Architect/Designer), clamped to `pipeline.max_parallel_builders`; BUILD ends with a PR to `development` |
| PR open, no `verify-report.md` | Sentinel (VERIFY) |
| `verify-report.md` PASS | surface the PR diff-review gate |
| Human approved the PR in chat; or PR merged, not archived | MERGE (`.agents/workflows/adaptive.md § "MERGE"`), then the archive step; merged ⇒ archive step only |

`$ARGUMENTS` is an optional kebab-case change name; if empty, infer from the latest active folder under `openspec/changes/<*>/` (skip `archive/`) and ask the user to disambiguate if several remain.
