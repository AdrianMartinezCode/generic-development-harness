---
description: BUILD executes the plan-spec.yaml build.spawns
argument-hint: [change-name]
---

You invoked `/flow:apply` with arguments: $ARGUMENTS

BUILD entry point — `.agents/agents.md § "Pipeline — Command Map"` row `/flow:apply`; workflow `.agents/workflows/build.md`. Runs only after the **approve-plan** gate: re-validate `plan-spec.yaml` against `openspec/schemas/plan-spec.schema.yaml`, then execute `build.spawns` group-by-group (`[independent]` entries in parallel, clamped to `pipeline.max_parallel_builders`; Architect/Designer only if the spec names them). BUILD ends with a PR to `development` (`build.pr.base`) — never `main`, never auto-merged.

`$ARGUMENTS` is an optional kebab-case change name; if empty, infer from the latest active folder under `openspec/changes/<*>/` (skip `archive/`) and ask the user to disambiguate if several remain.
