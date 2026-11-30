# Multi-Agent Dispatch Protocol

**Config gate**: Always active.

## Purpose

How the orchestrator spawns sub-agents with the **Agent tool**. **One agent per pipeline step**; any extra round needs a stated reason.

## Agent Tool Invocation Format

> Delegation preamble (read sequence, JSON envelope, Agent-tool parameters): `.agents/contracts/sub-agent-contract.md § "Delegation Preamble Reference"`; placeholders: `.agents/templates/delegation-base.md § "Placeholders"`; `report_path`: `.agents/contracts/sub-agent-contract.md § "Sub-Agent Result Contract (JSON Envelope)"`.

Briefing traps: `.agents/protocols/field-lessons.md § "Runtime"`.

## Parallel Spawning

Independent inputs ⇒ **multiple Agent tool calls in a single message**.

| Pattern | Example |
|---------|---------|
| **Independent Builder tasks** | `[independent]` entries with disjoint file sets — one Builder per task |
| **Dynamic plan parallel steps** | Any micro-DAG steps with no mutual dependencies |

Never parallelize steps with data dependencies, steps that modify the same files, or steps whose output feeds another.

## Named Agents and Follow-Up

Every spawned agent MUST have a `name` following `{role}-{change-name}`.

## Worktree Isolation

**Two distinct mechanisms — do not conflate them:**

- **Canonical change worktree** — `.worktrees/{change-name}` at the repo root, created by `.agents/skills/git-lifecycle-manager/SKILL.md § "Step A1: Branch Setup (Worktree)"` at **change-start** off `origin/development`; the ONE per-change worktree, the target of all cleanup and Branch Hygiene checks. **Hotfix carve-out:** `.worktrees/hotfix-<slug>` on `hotfix/<slug>` off **`origin/main`**, provisioned by the hotfix workflow's own Phase 2 (`.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`).
- **Agent-tool `isolation:"worktree"`** — RESERVED for ephemeral parallel sub-Builders needing a scratch copy DURING one change's BUILD (under `.claude/worktrees/…`, committed back to the change branch, auto-cleaned). Never the canonical worktree, never the cleanup/hygiene target.

A single (non-parallel) Builder operates directly INSIDE `.worktrees/{change-name}` without Agent-tool isolation; parallel Builders that modify source SHOULD use `isolation: "worktree"`.

## Background Execution

`run_in_background: true` for agents whose results are not needed before the next step. **Do NOT poll or sleep** waiting for them — the system notifies you.

## After Each Agent Returns

1. 🛑 **Confirm the envelope's named paths landed before believing it.** For `report_path` and each `artifacts` entry: `ls -la <path>`, `sha256sum <path>`, and read enough to see it is what was claimed. **A `status: "ok"` whose named artifact is absent is `failed`** — surface it per § "Error Handling"; never proceed on its word.
2. Parse the result envelope.
3. **Post-phase metrics hook** (non-blocking): record phase metrics (incl. `model`, `effort`, `dispatch_reason`) per the orchestrator contract.
4. Show the user: `executive_summary` + artifact paths + risks (if any).
5. `next_recommended` holds `respawn` ⇒ spawn a fresh agent of the same role, fed the `## Handoff` at its `report_path`; after 2 re-spawns for one step, ask the user.
6. If `status` is `blocked` or `failed`, stop and surface the issue.
7. If `status` is `ok` or `warning`, proceed to the next step or present a human gate.

## Error Handling

- `status: "failed"` or an agent failure ⇒ surface the error to the user; never attempt the fix yourself.
- A parallel agent fails ⇒ wait for its siblings before reporting.
- Spawn failure ⇒ retry once, then escalate to the user.
