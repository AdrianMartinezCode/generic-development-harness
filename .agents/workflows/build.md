BUILD is **fully determined by `plan-spec.yaml`** — the orchestrator does not improvise. After the approve-plan gate:

1. Re-validate `plan-spec.yaml` against the schema.
2. **Execute `build.spawns`** in ascending `group` order; `architect`/`designer` run first and feed the Builders per `interaction`. Within a group, `independent: true` entries spawn as parallel Agent calls in one message (`.agents/protocols/multi-agent-dispatch.md § "Parallel Spawning"`), clamped to `parallel_builders`, re-clamped by `.agents/protocols/parallel-dispatch.md` (guardrail #5); excess queues. Each spawn passes its entry's `model`/`effort` (else the dispatch rubric) and opens with `Dispatch:`.
3. **On-demand roles only:** Architect, Designer and Misioner (`.agents/roles/misioner.md § "In the Pipeline"`) are spawned **iff** the plan names them.
4. **Open the PR.** BUILD ends by opening a PR to `development` (`build.pr.base`) via `gh pr create` per `.agents/protocols/git-lifecycle.md`. Agents NEVER target `main` (guardrail #4) and merge only in `.agents/workflows/adaptive.md § "MERGE"`, after the human approves (guardrail #3).

### 4.1 Feature validation (optional gate, BUILD → VERIFY)

When `.agents/protocols/feature-validation.md § "When Active"` holds, run it before the push that opens the PR. Any failure holds VERIFY until the Builder resolves it.
