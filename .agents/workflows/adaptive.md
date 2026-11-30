# Adaptive Pipeline — the single planning workflow

The **one** adaptive pipeline the router selects for all non-epic planning work: a fixed
three-phase spine whose BUILD shape is authored dynamically at runtime by the Planner in `plan-spec.yaml`.

> **Shared shell:** `.agents/templates/workflow-base.md § "Harness-only Bypass"` (canonical), plus its
> TDD-edit decision checkpoint and on-demand Designer; shared constraints in
> `.agents/contracts/workflow-constraints.md`.

All per-change artifacts are written to `openspec/changes/{change-name}/`.

---

## 1. Pipeline Overview

**Exactly three phases** plus two human gates, then MERGE:

```text
PLAN ──▶ [human gate: approve plan] ──▶ BUILD (dynamic; opens PR) ──▶ VERIFY ──▶ [human gate: review + approve PR] ──▶ MERGE
     └─ if PLAN sets escalate_to_epic: true ──▶ handoff to .agents/workflows/epic.md (BUILD/VERIFY do not run)
```

| Phase | Roles | Default artifacts | Output |
|-------|-------|-------------------|--------|
| **PLAN** | prompt-eval (orchestrator-inline) → Scout (dynamic fan-out) → Advocate → Planner | `exploration.md`, `proposal.md`, `plan.md`, `plan-spec.yaml` | validated BUILD DAG |
| **[approve-plan gate]** | human | — | approve / modify / reject / escalate |
| **BUILD** | Builder(s); Architect/Designer **on-demand only** | code changes, PR to `development` | opened PR |
| **VERIFY** | Sentinel | `verify-report.md` | PASS / PASS_WITH_WARNINGS / FAIL |
| **[PR diff-review gate]** | human | — | review diff, approve in chat |
| **MERGE** | Builder (delegated) | archive PR | merged to `development`, archived |

The spine (`plan-approval`, `build`, `verify`) is **schema-required** in `openspec/schemas/plan-spec.schema.yaml` and **cannot be pruned**; the BUILD spawn shape is authored dynamically — never a preset.

> **Resumability:** the next phase follows from which artifacts exist in `openspec/changes/{change-name}/`: `proposal.md` ⇒ PLAN ongoing; validated `plan-spec.yaml` ⇒ approve-plan gate; an open PR ⇒ VERIFY; `verify-report.md` ⇒ PR diff-review gate; PR approved in chat ⇒ MERGE; merged PR ⇒ the archive step.

---

## 2. PLAN Phase

### 2.1 Prompt evaluation (orchestrator-inline, lightweight)

A cheap evaluation of the prompt that decides **exploration breadth only**, emitted as a **breadth hint** for Scout; it does NOT author a plan or pick a preset (`.agents/protocols/dynamic-planning.md`).

### 2.2 Scout — dynamic explorer fan-out

**Role:** Scout (`.agents/roles/scout.md`). Dispatched with the breadth hint, the Scout fans out N parallel explorers at runtime per `.agents/roles/scout.md § "Dynamic Explorer Fan-Out (PLAN)"` and aggregates into **`exploration.md`** (candidate approaches, blast radius, code trees, uncertainty).

### 2.3 Advocate

**Role:** Advocate (`.agents/roles/advocate.md`). Consumes `exploration.md` and produces **`proposal.md`**: chosen approach, scope, risks, and **acceptance criteria** (the contract VERIFY checks against). Formal specs, where warranted, are a **section of `proposal.md`**.

### 2.4 Planner (= Strategist elevated)

**Role:** Strategist (`.agents/roles/strategist.md`) elevated to dynamic-plan author — **not** a new role. Consumes `proposal.md` (+ `exploration.md`) and produces the **dynamic plan**:

- **`plan.md`** (human-readable): what gets built, in what order, which roles BUILD spawns, what runs in parallel, the chosen-approach rationale, the epic-escalation determination; design/tasks detail lives here as sections.
- **`plan-spec.yaml`** (machine-readable BUILD DAG, §3) — authoring obligations: `.agents/roles/strategist.md § "Author plan-spec.yaml (machine-readable BUILD DAG)"`.

> **TDD context:** PLAN sub-agents load TDD context per `.agents/protocols/tdd-context-loading.md`, EXCEPT when `harness_only: true` (§7).

### 2.5 `plan-spec.yaml` validation + re-prompt-on-fail

After the Planner returns, the orchestrator **validates `plan-spec.yaml`** against **`openspec/schemas/plan-spec.schema.yaml`** before anything else: spine nodes present, `parallel_builders` in `1..max_parallel_builders`, ≥ 1 `role: builder`, `build.pr.base == "development"`.

**On validation failure**, the orchestrator **re-prompts the Planner** with the errors and repeats until the spec validates. Only a validated `plan-spec.yaml` may proceed to the approve-plan gate.

### 2.6 Human gate — approve plan

> **Read `.agents/protocols/human-gate.md`** for the canonical gate format.

**Schema-required** (the `plan-approval` spine node — guardrail #2); fires **before any BUILD work**. Display `plan.md` (and the validated `plan-spec.yaml`) to the human.

> **Ready to proceed with this plan?**
> - **Approve** — proceed to BUILD (orchestrator executes `build.spawns`). If
>   `escalate_to_epic: true`, this approval instead hands off to the epic executor (see §6).
> - **Modify** — re-prompt the Planner with feedback, re-validate, re-display, repeat this gate.
> - **Reject** — stop the workflow; artifacts remain in `openspec/changes/{change-name}/`.

---

## 3. `plan-spec.yaml` — the dynamic BUILD DAG

Authoritative contract: **`openspec/schemas/plan-spec.schema.yaml`**. The Planner authors it; the orchestrator validates it (§2.5) and executes BUILD strictly from it (§4).

Example: `.agents/templates/plan-spec-example.md`; the Planner reads it when authoring.

---

## 4. BUILD Phase

Entering BUILD ⇒ read `.agents/workflows/build.md`.

---

## 5. VERIFY Phase + PR Diff-Review Gate

Entering VERIFY ⇒ read `.agents/workflows/verify.md`.

---

## MERGE

**Trigger:** the human's explicit approval of the PR at the PR diff-review gate, in chat (`/flow:continue` resumes here); agents never submit a GitHub review or approval. The orchestrator delegates to the Builder:

1. `timeout 230 gh pr checks <PR> --watch` — re-run on exit 124; a failing check ⇒ stop, report.
2. `gh pr view <PR> --json baseRefName,headRefOid` — base not `development` ⇒ refuse; `<sha>` = the approved head.
3. `gh pr merge <PR> --merge --match-head-commit <sha>` — never squash, rebase or `--admin`; refused ⇒ `blocked`.
4. The same delegation runs the archive step: `.agents/protocols/auto-archive.md`.

Agents never deploy; post-merge steps in the PR body (`.agents/protocols/git-lifecycle.md § "PR Body Contents"`) go to the human per `.agents/protocols/human-gate.md § "Human-run Steps"`.

---

## 6. Epic Escalation Handoff

Epic escalation is **determined in PLAN** and executed by `.agents/workflows/epic.md`. Entry paths: **direct** (`/flow:epic <name>`, or a change folder with `INDEX.md` + `epic-*/` — routed by `agents.md`), and **from PLAN**: `plan-spec.yaml.escalate_to_epic: true` (criteria: `.agents/roles/strategist.md § "Author plan-spec.yaml (machine-readable BUILD DAG)"`), **surfaced at the approve-plan gate** (§2.6). On approval-to-escalate the orchestrator hands `proposal.md` + `plan.md` to `.agents/workflows/epic.md`; **adaptive BUILD/VERIFY do not run**. PLAN never auto-spawns the epic executor.

---

## 7. Harness-only Bypass

> **Single source of truth:** `.agents/templates/workflow-base.md § "Harness-only Bypass"`. Not copied here.

---

## 8. Constraints

- **NO per-tier preset phase-lists** in this workflow; the small-change lane is a separate router workflow (`router.fast_workflow`).
- Agents never target `main` (`build.pr.base` is schema-pinned to `development`); `main` is human-only.
- `parallel_builders` never exceeds `pipeline.max_parallel_builders` (clamped twice).
- Branch Hygiene Gate (`agents.md` pre-routing guard) applies.
- One change per change folder; never mix unrelated changes.
