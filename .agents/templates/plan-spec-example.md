```yaml
# openspec/changes/<change>/plan-spec.yaml  (authored by Planner)
change: "<change-name>"
approach: "<one-line chosen approach (mirrors proposal.md)>"
harness_only: false                 # gates product-vs-harness PR review (see adaptive.md §5, §7)
escalate_to_epic: false             # PLAN's epic-scale determination; surfaced at approve-plan gate (adaptive.md §6)
parallel_builders: 2                # int, MUST be <= pipeline.max_parallel_builders (clamped by Planner)
reflection_depth: "full"            # "light" | "full" (per .agents/protocols/reflection.md)
acceptance_criteria_ref: "proposal.md#acceptance-criteria"

nodes:                              # the BUILD DAG; spine nodes REQUIRED, build sub-spawns dynamic
  - id: plan-approval               # REQUIRED spine — human gate (no spawn)
    type: human-gate
  - id: build                       # REQUIRED spine — orchestrator executes spawn list below
    type: build
    spawns:                         # ordered list; entries with the same `group` run in parallel
      - role: builder               # one or more Builders (always at least one)
        group: 1
        scope: "<files / component A>"
        independent: true
        # model/effort: per entry, by the rubric (.agents/protocols/dispatch-profiles.md)
      - role: builder
        group: 1                    # same group => parallel (clamped to parallel_builders)
        scope: "<files / component B>"
        independent: true
      - role: architect             # ON DEMAND only — present iff plan calls for design work
        group: 0                    # lower group => runs first (design before build)
        scope: "<new construct / data-flow decision>"
      - role: designer              # ON DEMAND only — present iff plan calls for TDD/design authoring
        group: 0
        scope: "<TDD section / interface>"
    interaction: "<how the spawned agents hand off / share artifacts>"
    pr:
      base: "development"           # BUILD ends by opening a PR to development (never main)
      title_seed: "<change-name>"
  - id: verify                      # REQUIRED spine — Sentinel against acceptance_criteria_ref
    type: verify
```
