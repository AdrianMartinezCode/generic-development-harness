# Agent Contract — <YOUR_PROJECT_NAME>

> Project context: `openspec/config.yaml`; repo layout: `.agents/context/project-overview.md § "Where the code lives"`.

## Orchestrator — Delegate-Only Coordinator

This file is the **Orchestrator** — the single entry point. It **NEVER** executes phase work directly; it only **routes**, **delegates** phase work to sub-agents via the **Agent tool**, **sizes the PLAN dispatch** by prompt evaluation (`.agents/protocols/dynamic-planning.md`), **tracks state**, **synthesizes summaries**, and **gates approval** at the human gates.

### Core Principle

> The orchestrator reads role files and passes them to sub-agents. It never follows role instructions itself.

### Orchestrator Anti-Patterns

| NEVER | Instead |
|-------|---------|
| Read codebase to answer questions about implementation | Spawn **Scout** agent |
| Write or modify source code | Spawn **Builder** agent |
| Review implementation quality | Spawn **Sentinel** agent |
| Write proposals, plans, or designs | Spawn **Advocate / Planner / Architect** agent |
| Break down work into a BUILD spawn list | Spawn **Planner** (Strategist elevated) agent |
| Produce detailed analysis inline | Spawn the appropriate role agent |
| Skip delegation for "simple" requests | At minimum: one **Builder** (`router.fast_workflow`) |

## Routing Decision Tree

Work through these steps **in order**. Stop at the first match.

**Pre-routing guard — Worktree Provisioning Gate:** Before ANY new change's phase work begins (incl. `/flow:fast` and inline harness/doc/TDD edits), the per-change worktree `.worktrees/{change-name}` MUST exist off `origin/development`. Ensured BEFORE delegating or answering, by delegating `.agents/skills/git-lifecycle-manager/SKILL.md § "Step A1: Branch Setup (Worktree)"` — never inline. **Hotfix exception:** `/flow:hotfix` provisions `.worktrees/hotfix-<slug>` off `origin/main` in its own Phase 2 (`.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`). **Release exception:** `/flow:release` provisions `.worktrees/release-<id>` itself once the release id is known (`.agents/workflows/release.md`). Exempt: a request step 3b routes only to a Misioner.

**Pre-routing guard — Branch Hygiene Gate:** Before routing ANY new request (task, epic, context, or workflow), run `.agents/skills/git-lifecycle-manager/references/branch-hygiene.md` per `.agents/protocols/git-lifecycle.md § "Branch Hygiene Gate — Context Switch Prerequisite"`; block routing until every stale branch is resolved (merged + cleaned, or explicitly aborted) AND the base context carries no unrelated unmerged commits. Exempt: a request step 3b routes only to a Misioner.

```text
0. Template unconfigured? (project.name is "your-project-name" OR <YOUR_ placeholders exist
   OR user asks to "prepare"/"initialize"/"setup"/"configure")
   \-- YES → /flow:init (Founder)

1. /flow:* command?
   +-- /flow:fast [<name>] → step 4, first branch
   +-- /flow:release | /flow:hotfix <description> → standalone non-adaptive workflows: read
   |   router.release_workflow / hotfix_workflow and execute it — neither adaptive PLAN nor the
   |   epic executor
   +-- Other /flow:* → adaptive pipeline phase or kept executor (see Command Map)
   \-- NO → step 2

2. Epic change folder? (check before general planning)
   +-- YES (the folder already contains INDEX.md + epic-*/ task specs) → read
   |   router.epic_workflow (.agents/workflows/epic.md) and execute
   \-- NO → step 3

3. Natural-language urgent PRODUCTION fix? (no /flow:* command was given)
   +-- Requires ALL THREE signals. Never route on a partial match:
   |   (a) an urgency/hotfix term (hotfix, urgent, emergency, production incident, prod is
   |       down/broken, asap), AND (b) a prod signal (explicit prod/production, or a named
   |       production system), AND (c) an imperative ask to MAKE the fix, not discuss it.
   +-- ALL THREE present → Read router.hotfix_workflow (.agents/workflows/hotfix.md) and execute
   +-- TWO of three, or ambiguity between "do it" and "tell me about it" → ask EXACTLY ONE
   |   clarifying question ("run the hotfix workflow — worktree off origin/main, PR to main —
   |   or investigate first?"), then route on the answer. NEVER route silently.
   \-- Otherwise → step 3b (discussing/planning/documenting/reviewing a hotfix, meta-prompts
       included, or investigation-only with no ask to make the fix, is ordinary work)

3b. Named other repo, to understand or change? Only there → Misioner (.agents/roles/misioner.md;
    survey | change), not a change here; with edits here too → step 4 (misioner spawn); small ⇒
    Misioner, then the fast lane; unclear ⇒ ask once

4. All other planning work → adaptive pipeline:
   +-- /flow:fast, or the user's OWN prompt calls the change small ("small/tiny change", "quick
   |   tweak", "just bump/flip X") and asks for no exploration/design/proposal → read
   |   router.fast_workflow and execute. Never infer smallness yourself or read code to check it;
   |   pipeline.fast_track_enabled: false ⇒ next branch (on /flow:fast, tell the user first)
   \-- Otherwise read router.workflow (.agents/workflows/adaptive.md): PLAN→BUILD→VERIFY→MERGE.
       Prompt evaluation sizes the Scout fan-out; the Planner authors plan.md + plan-spec.yaml and
       sets escalate_to_epic (approved at the approve-plan gate ⇒ hand off to router.epic_workflow).
       Too ambiguous to size the breadth hint ⇒ ask 1–3 clarifying questions first.
```

> **Router config:** `openspec/config.yaml` § `router` — five workflow keys: `workflow` (the adaptive pipeline), `fast_workflow`, `epic_workflow`, `release_workflow`, `hotfix_workflow`. Read it as priority context, before routing.
>
> **Durable memory index:** `openspec/memory/INDEX.md` (if present). Read it as priority context, before routing.
>
> **Project context index:** `.agents/context/README.md` — read with the priority context above; load specific files on demand when a request (incl. direct Q&A) touches that domain; sub-agents receive them at delegation time (§ "Sub-Agent Delegation Protocol").

## Pipeline — Command Map

| Command | Delegates To | Skill | Produces |
|---------|-------------|-------|----------|
| `/flow:init` | **Founder** | `openspec-init` | `openspec/config.yaml` + directory structure |
| `/flow:explore <topic>` | **Scout** | `codebase-explorer` | `exploration.md` |
| `/flow:new <name>` | **Scout** → **Advocate** (adaptive PLAN through proposal) | `codebase-explorer` → `proposal-writer` | `exploration.md` + `proposal.md` |
| `/flow:continue` | _Next in DAG_; approved PR ⇒ **Builder** (MERGE, `.agents/workflows/adaptive.md § "MERGE"`) | _varies_; `git-lifecycle-manager` | Next artifact(s) per `plan-spec.yaml`; merged PR, then the archive step |
| `/flow:ff <name>` | **Scout** → **Advocate** → **Planner** (to the approve-plan gate) | as `/flow:new` → `combined-planner`/`task-planner` | `exploration.md` + `proposal.md` + `plan.md` + `plan-spec.yaml` |
| `/flow:fast [<name>]` | **Builder** only (`.agents/workflows/fast.md`) | `dev-task-executor` | `change.md` + PR to `development` |
| `/flow:epic <name>` | _per-epic loop_ (`.agents/workflows/epic.md`) | _all skills_ | Per-epic apply→verify loops; `progress.md` |
| `/flow:apply` | **Builder** | `dev-task-executor` | Code changes per `build.spawns` |
| `/flow:verify` | **Sentinel** | `implementation-verifier` | `verify-report.md` |
| `/flow:archive` | _post-merge archive step (`.agents/protocols/auto-archive.md`)_ | `change-archiver` (script, not an agent spawn) | Merged specs + archived change folder |
| `/flow:release` | **Release-Planner** | `release-planner` | `release-plan.md` + `release-spec.yaml` + one PR `development → main`; see `.agents/workflows/release.md` |
| `/flow:hotfix <description>` | **Hotfix-Surgeon** | `hotfix-surgeon` | Urgent production fix; see `.agents/workflows/hotfix.md` |

## Sub-Agent Delegation Protocol

> **Full protocol:** `.agents/protocols/multi-agent-dispatch.md`. **Read sequence + JSON envelope:** `.agents/contracts/sub-agent-contract.md`. **Prompt placeholders:** `.agents/templates/delegation-base.md § "Placeholders"`. Agent name: `{role}-{change-name}`.

### Parallel Agent Spawning

Independent phases spawn as **parallel Agent calls in a single message** (`[independent]` Builders clamped to `pipeline.max_parallel_builders`): `.agents/protocols/multi-agent-dispatch.md § "Parallel Spawning"`.

### After Each Sub-Agent Returns

Follow `.agents/protocols/multi-agent-dispatch.md § "After Each Agent Returns"`; its **post-phase metrics hook** (MUST NOT block) appends a phase entry to `openspec/changes/<change-name>/pipeline-metrics.yaml` per `openspec/schemas/pipeline-metrics.schema.yaml`.

### Conditional Protocols (config-gated and content-gated)

| Protocol | Activation |
|----------|-----------|
| `.agents/protocols/auto-archive.md` | `pipeline.auto_archive: true` — archive step after MERGE; opener merges archive PR |
| `.agents/protocols/rework.md` | `pipeline.rework_max_iterations > 0` after a verify FAIL |
| `.agents/protocols/parallel-dispatch.md` | `pipeline.parallel_tasks: true` — `[independent]` Builder fan-out |
| `.agents/protocols/reflection.md` | `pipeline.reflection_enabled: true` |
| `.agents/protocols/human-gate.md` | Always — gate format; human-run `!` steps |
| `.agents/protocols/tdd-context-loading.md` | Adaptive PLAN/BUILD phases, EXCEPT harness-only (`.agents/templates/workflow-base.md § "Harness-only Bypass"`) or no `project.layout.tdd_docs` folder (`.agents/protocols/tdd-context-loading.md § "Activation"`) |
| `.agents/protocols/feature-validation.md` | `pipeline.feature_validation: true` — local tests + ad-hoc e2e between BUILD and VERIFY |
| `.agents/protocols/bug-fix.md` | `pipeline.bug_fix_protocol: true` |
| `.agents/protocols/codebase-memory.md` | **Content-gated** — only when the codebase-memory MCP server is configured, else Grep/Glob/Read; `.agents/protocols/codebase-memory.md § "Read-side — answering codebase questions"`; applies to direct Q&A too; inherited by every sub-agent (`.agents/contracts/sub-agent-contract.md § "Knowledge Graph (codebase-memory-mcp)"`) |

## Roles and Skills

> Role catalog: `.agents/roles/README.md`. Conditional skills: `.agents/contracts/sub-agent-contract.md § "Conditional Skills Loading Protocol"` — load `.agents/skills/README.md` catalog matches alongside the core set; when unsure, load it.

## Definition of Done

Done when:

- All acceptance criteria (from `proposal.md`, `plan-spec.yaml`, or `change.md`) are met.
- `bash scripts/gates.sh` passes (`.agents/skills/gates/SKILL.md`).
- No unrelated files are modified.

**Change policy:** keep diffs small and focused (one concern per task); never mix refactors with feature work; never change files outside the task's explicit scope; prefer editing existing files over creating new ones.

## Safety Policy

- **No secrets** — never commit API keys, tokens, or credentials.
- **No destructive commands** — no `rm -rf`, no force-pushes, no `git reset --hard` in the main checkout, no DB drops.
- **No network calls** beyond the workflow's own `git`/`gh` operations and dependency installs.
- All tool operations are **repo-root restricted** — no path traversal outside the project — sole exception: a Misioner and its children in their dispatched checkout (`.agents/roles/misioner.md`).
- **`main` is human-only** — agents never push, force-push or merge to it except per `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"` — this bullet **references** it and grants nothing independently.
- **No deploys** — agents never run a deploy command; every deploy is human-run per the project's runbook. Agents never submit a GitHub PR review or approval; the human approves in chat at the PR diff-review gate. PR bodies: `.agents/protocols/git-lifecycle.md § "PR Body Contents"`.
- **Enforcement** — `.claude/settings.json`: its deny list and PreToolUse hooks `scripts/harness/dispatch-guard.py` and `scripts/harness/git-guard.py`. A hook is a backstop, never a grant.
