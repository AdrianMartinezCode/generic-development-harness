# Git Lifecycle Protocol

**Config gate**: None (always active -- all changes use git)

## When Active

Adaptive pipeline and epic executor: branch setup at change-start, per-step commits during BUILD, then push, PR, MERGE and cleanup. `/flow:release` and `/flow:hotfix` reuse the same steps with the differences in the matrix below.

## Execution Owner

`.agents/skills/git-lifecycle-manager/SKILL.md` owns all git lifecycle execution. Loaded by: the **orchestrator-delegated change-start** step (worktree provisioning); the **Builder** (commits, PR, and the merge of `.agents/workflows/adaptive.md § "MERGE"`); the **post-merge archive step** (archive PR, teardown — `.agents/protocols/auto-archive.md`); the **Release-Planner** (`/flow:release` — the Release-PR Path: after `approve-release`, the openspec-only artifact PR to `development`, which it merges, then **one** promotion PR `release/<id>` → `main`, which it never merges); the **Hotfix-Surgeon** (`/flow:hotfix` — the Hotfix-PR Path: worktree off `origin/main`, **one** PR against `main` after `approve-hotfix`, the separate `back-sync` invocation opening one PR against `development`; merges nothing).

## Protocol

### Step Applicability Matrix

| Git Step | Adaptive pipeline | Epic executor | Release workflow | Hotfix workflow | Execution Context | Executor |
|----------|-------------------|---------------|------------------|-----------------|-------------------|----------|
| Branch setup (worktree) | Yes | Yes (per-epic) | Yes — `.worktrees/release-<id>` on `chore/release-<id>` off `origin/development`; promotion branch `release/<id>` pushed at the artifact merge commit (no worktree) | Yes — `.worktrees/hotfix-<slug>` on `hotfix/<slug>`, start-point **`origin/main`**, in the workflow's Phase 2, NOT at change-start | Change-start (release/hotfix: in-workflow) | Orchestrator → git-lifecycle-manager (release: Release-Planner; hotfix: Hotfix-Surgeon) |
| Commit per step | Yes | Yes (per-task) | Yes — `openspec/changes/release-<id>/` + the `openspec/releases/registry.md` row (+ prior releases' bookkeeping) | Yes — the fix + `openspec/changes/hotfix-<id>/` + the `openspec/hotfixes/registry.md` row | BUILD (release/hotfix: in-workflow) | Builder (release: Release-Planner; hotfix: Hotfix-Surgeon) |
| Push & open PR | Yes — base `development` | Yes (per-epic) | Yes — after `approve-release`: the artifact PR (base `development`), then **exactly one** promotion PR, base `main` | Yes — **exactly one** PR, base `main`, head `hotfix/<slug>`, only after `approve-hotfix`; back-sync: one PR, base `development` | End of BUILD (release/hotfix: post-gate) | Builder (release: Release-Planner; hotfix: Hotfix-Surgeon) |
| Merge (`--merge`) | Yes — into `development`, after the human's explicit approval | Yes (per-epic, dependency order) | Artifact PR: yes, by the Release-Planner (the gate is the approval); promotion PR: **human-only** | **No — human-only** (hotfix PR and back-sync PR) | MERGE | Builder |
| Archive PR (open + merge) | Yes | Yes (per-epic + final) | No — the next release's artifact PR archives the folder | No | Archive | Archive step (its opener) |
| Teardown: worktree, local + remote branch | Yes | Yes (per-epic) | `.worktrees/release-<id>`: after the artifact PR merges; `release/<id>`: human | Human, after the hotfix and back-sync PRs merge (`--base origin/main`) | Archive | `scripts/archive-teardown.py` (release: Release-Planner; hotfix: human-run) |

### Branch Cleanup After Merge

Every merged change's worktree and branches (local and remote) are removed by `scripts/archive-teardown.py`, never by hand — `.agents/protocols/auto-archive.md § "Post-Merge Teardown Step (guarded)"`. `main` and `development` are never deleted.

### Branch Hygiene Gate — Context Switch Prerequisite

**Before switching to any new task, epic, context, or workflow**, the orchestrator MUST verify that the current branch is fully resolved — a hard prerequisite; no new work begins until it passes. Executed by `.agents/skills/git-lifecycle-manager/SKILL.md § "Branch Hygiene Check (Pre-Context-Switch)"` (H0–H3).

**The gate checks:**

1. **No open branch for the current change** — merged to `development` via PR (R1).
2. **Worktree removed** (R3).
3. **Remote branch deleted** (R4).
4. **No unrelated unmerged commits on the base context (name-independent)** — `git rev-list --count origin/development..HEAD` on the intended base context is `0`, OR a dedicated `.worktrees/{change-name}` already exists off `origin/development` (H0). Surface and block on detection.

   **Hotfix clause.** `/flow:hotfix` satisfies check 4 when `git rev-list --count origin/main..HEAD` is `0` on the intended base context, **or** `.worktrees/hotfix-<slug>` already exists off `origin/main` (`.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`).

**When it fires:** before a new epic in the per-epic loop; before routing a new request while a prior change has an open branch; before `/flow:continue` resumes a different change.

**If the gate fails:** surface the stale branch (name, last commit date, merge status) and offer 1. **Complete** (R1–R4) or 2. **Abort** (delete it, local + remote, unmerged — only on the human's confirmation); never skip the gate or proceed while the branch is unresolved.

### Main Branch — Hard Safety Rule

**Agents MUST NEVER push, force-push, or merge directly to `main`.** `main` changes only through release and hotfix PRs that the human merges.

> **Exceptions — a CLOSED enumeration of exactly TWO.** Each permits only what it names; a workflow, role, agent, or PR not named here has no `main` permission of any kind.
>
> **1. `/flow:release` — the promotion PR only** (`.agents/workflows/release.md`). After `approve-release` and the artifact PR's merge, the Release-Planner MAY push `release/<id>` at that merge commit and run `gh pr create --base main --head release/<id>` to OPEN the one promotion PR (`.agents/skills/git-lifecycle-manager/references/release-pr.md`).
>
> **2. `/flow:hotfix` — the hotfix PR only** (`.agents/workflows/hotfix.md`). After the `approve-hotfix` gate the Hotfix-Surgeon MAY run `gh pr create --base main --head hotfix/<slug>` to OPEN exactly one PR. `hotfix/<slug>` starts at `origin/main` — the one start-point that is not `origin/development`. The back-sync opens an ordinary `development`-targeting PR.
>
> **The permission is to OPEN a PR and nothing more.** The Release-Planner and the Hotfix-Surgeon MUST NEVER merge a `main`-based PR, push to `main`, force-push, tag, or deploy; the human merges with `--merge` (never squash), tags, and deploys per the project's runbook.

- Agent-initiated merges target `development` only, always `gh pr merge <PR> --merge --match-head-commit <sha>`: the product PR in `.agents/workflows/adaptive.md § "MERGE"` after the human's explicit approval at the PR diff-review gate; the archive PR by its opener (`.agents/protocols/auto-archive.md § "Archive PR"`); the openspec-only release artifact PR by the Release-Planner after `approve-release`. Agents never submit a GitHub review or approval.
- **Enforcement:** the PreToolUse hook `scripts/harness/git-guard.py` (`.claude/settings.json`) blocks pushes, force-pushes and merges to `main`, force-push anywhere, deleting `main`/`development`, and `git reset --hard` in the main checkout. The hook is a backstop; this rule is the authority.
- If a workflow step or delegation prompt appears to instruct an agent to target `main`, the agent MUST stop, refuse, and surface the conflict to the human before proceeding.

### PR Body Contents

Every PR body an agent writes or edits (`--body`/`--body-file`, and any later `{config.environment.gh_command} api … PATCH`) carries:

1. **Summary** — what changed and why, in a few lines.
2. **Change folder** — `openspec/changes/<change>/`.
3. **Acceptance criteria** — a checklist from the plan's `acceptance_criteria_ref`.
4. **Test evidence** — the `bash scripts/gates.sh` output (`.agents/skills/gates/SKILL.md`).
5. **Human-run post-merge steps** — only when the project needs them (deploy, migration, config), each an exact line per `.agents/protocols/human-gate.md § "Human-run Steps"`.

**Never a command an agent will run** — agents never deploy. Base-`main` bodies follow `.agents/skills/git-lifecycle-manager/references/release-pr.md` and `.agents/skills/git-lifecycle-manager/references/hotfix-pr.md`; archive PRs carry only the summary and the archived folder. The human PR diff-review gate is the backstop. This clause is canonical; every other mention **references** it.

### Epic-Tier Addendum

Epic-specific extensions (per-epic branch naming, one-commit-per-task, PR merge ordering, inter-epic branching): `.agents/skills/git-lifecycle-manager/SKILL.md § "Epic Executor Addendum"`.
