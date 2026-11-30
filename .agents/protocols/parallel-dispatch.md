# Parallel Task Dispatch Protocol

**Config gate**: `pipeline.parallel_tasks` and `pipeline.max_parallel_builders`

**Execution mechanism**: Agent tool (`.agents/protocols/multi-agent-dispatch.md`)

## When Active

The adaptive pipeline's BUILD phase, when `pipeline.parallel_tasks` is `true` and `build.spawns` entries share a `group` and are annotated `independent: true`.

## Max-parallel-builders invariant (defense-in-depth)

**Parallel Builder spawns MUST NOT exceed `pipeline.max_parallel_builders` (default 3).** Excess `independent: true` entries in a `group` **queue** for subsequent batches. The Planner already clamps `plan-spec.yaml.parallel_builders` (guardrail #5); the orchestrator **re-clamps at dispatch** as a second, independent enforcement point: effective batch size = `min(plan-spec.yaml.parallel_builders, pipeline.max_parallel_builders)`.

## Protocol

**Disjointness validation** (MUST complete before any parallel Builder is spawned):

1. For all `independent: true` entries within the same `group`, extract the declared file set (`scope`).
2. Check that no file path appears in more than one entry's file set.
3. **Disjoint** ⇒ parallel dispatch (clamped to `max_parallel_builders`).
4. **Overlap** ⇒ sequential execution for those entries; warn the user.

**Dispatch protocol** (Agent tool — multiple calls in a single message):

1. Each parallel Builder receives exactly one `build.spawns` entry with its isolated file scope.
2. Each is spawned with `isolation: "worktree"` — **scratch** copies branched from the change branch (under `.claude/worktrees/…`), committed back, **distinct** from the canonical `.worktrees/{change-name}` (`.agents/protocols/multi-agent-dispatch.md § "Worktree Isolation"`).
3. Each is named `builder-{change-name}-{spawn-id}`.
4. Up to `min(plan-spec.yaml.parallel_builders, pipeline.max_parallel_builders)` Builders per **single message**; excess entries queue for the next batch.
5. Each Builder reads only the files in its assigned entry's file set.
6. PR / artifact updates are serialized per the BUILD contract; each Builder commits only its own scope.
7. After all parallel Builders in a `group` complete, proceed to the next `group` (ascending) or, after the final group, open the PR per the BUILD contract.

**Group barrier semantics**: `build.spawns` entries execute group-by-group in ascending `group` order; a higher-numbered group waits for ALL entries in lower-numbered groups. On-demand `architect`/`designer` (typically `group: 0`) run first and feed the Builders.

**Phase boundary rule**: parallel dispatch MUST NOT cross phase boundaries — all `build.spawns` entries complete before VERIFY begins.

**Sequential fallback**: on any error (disjointness violation, Builder failure, infrastructure limitation) the pipeline falls back to sequential execution for the remaining entries.

**When `pipeline.parallel_tasks` is `false` or absent**: all entries execute sequentially; `independent` annotations are ignored (groups still execute in ascending order).
