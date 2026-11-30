# Workflow Constraints — Shared Contract

_Common constraints for the adaptive pipeline (PLAN → BUILD → VERIFY) and the epic executor; consumed via `.agents/templates/workflow-base.md`._

1. All artifacts go to `openspec/changes/{change-name}/`.
2. Use Conventional Commits prefixes (`feat:`, `fix:`, `chore:`, `refactor:`).
3. Stage only source files and openspec artifacts.

---

## Git Protocol — Standardised

> **Execution details**: `.agents/skills/git-lifecycle-manager/SKILL.md`. **Step applicability**: `.agents/protocols/git-lifecycle.md § "Step Applicability Matrix"`. **Step mapping**: sections 1-2 → skill steps A1-A2 (A1 at change-start, orchestrator-delegated; A2 BUILD-context); 3 → A3; 4 → R1-R2; 5 → R3-R4.

The adaptive pipeline and the epic executor follow the **same** git protocol.

### 1. Branch Setup

Each change gets its own branch via `git worktree`. Branch name, worktree path, change-start timing and the pinned start-point: `.agents/skills/git-lifecycle-manager/SKILL.md § "Step A1: Branch Setup (Worktree)"`; the hotfix carve-out: `.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`.

### 2. Commit Per Step

Commit immediately after each phase/step that produces changes.

### 3. Before Archive — Push & Open PR

BUILD ends by pushing the branch and opening a PR against `development`.

### 4. After Archive — Commit, Push & Merge to Development

Merged in `.agents/workflows/adaptive.md § "MERGE"`, always `--merge` (never `--squash` or `--rebase`); full branch history is kept.

### 5. Worktree Cleanup

After the PR is merged to `development`, the canonical `.worktrees/{change-name}` worktree and local branch **must** be removed; `isolation:"worktree"` copies are not the cleanup target — `.agents/protocols/multi-agent-dispatch.md § "Worktree Isolation"`.
