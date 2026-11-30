---
name: git-lifecycle-manager
description: Execute git lifecycle steps (worktree, commit, push, PR, merge, teardown) for the adaptive pipeline, the epic executor, and the release and hotfix PR paths.
metadata:
  owner: Builder, post-merge archive step, Release-Planner, Hotfix-Surgeon (conditional)
  version: "0.1.0"
---

# Git Lifecycle Manager

## Purpose

Own all git lifecycle execution; which step runs where: `.agents/protocols/git-lifecycle.md § "Step Applicability Matrix"`.

## When to Use This Skill

- **Orchestrator-delegated, at change-start**: provision the canonical worktree (A1).
- **Builder**: per-task commits (A2); the PR to `development` (A3); the merge in the MERGE step (R1).
- **Post-merge archive step**: R2–R4. **Release-Planner** (`/flow:release`): RP1–RP3. **Hotfix-Surgeon** (`/flow:hotfix`): HP1–HP4.

## Inputs

Change name; the context (`BUILD`, `MERGE` or `Archive`); `escalate_to_epic` (`true`, or the epic executor path ⇒ Epic Executor Addendum); `environment.gh_command` per `.agents/contracts/sub-agent-contract.md § "CLI Commands — Platform-Aware"`.

## Outputs

Git operations performed; envelope field `git_operations: [...]`.

## Algorithm / Steps

Variables: **`{config.environment.gh_command}`** (local-override lookup; never hardcode) · **`{repo_root}`** (never absolute) · **`{prefix}`** (`feat`, `fix`, `chore`, `refactor`) · **`{change-name}`** · **`{id}`** (`YYYY-MM-DD-NN`; release id `release-{id}`) · **`{slug}`** (hotfix branch `hotfix/{slug}`, worktree `.worktrees/hotfix-{slug}`; the change-folder id `hotfix-<YYYY-MM-DD-NN>` is NOT `{id}`).

---

### Change-Start Step (orchestrator-delegated to git-lifecycle-manager)

#### Step A1: Branch Setup (Worktree)

Provision the canonical per-change worktree at **CHANGE-START**, before any phase work (incl. `/flow:fast` and inline harness/doc edits). Orchestrator-delegated, **skip/attach-if-exists** idempotent.

```bash
cd {repo_root}
# Idempotent: attach if the canonical worktree already exists
git worktree list --porcelain | grep -q "/.worktrees/{change-name}$" && { cd .worktrees/{change-name}; echo "worktree already provisioned — attaching"; } || {
  git fetch origin
  git diff-index --quiet HEAD || { echo "FAIL: dirty working tree — resolve before provisioning"; exit 1; }
  git worktree add .worktrees/{change-name} -b {prefix}/{change-name} origin/development
  cd .worktrees/{change-name}
}
```

- Start-point **pinned** to `origin/development` (carve-outs: Release-PR, Hotfix-PR Paths); branch `{prefix}/{change-name}`; worktree `.worktrees/{change-name}` — `.agents/contracts/workflow-constraints.md § "1. Branch Setup"`.
- A Builder spawned with `isolation:"worktree"` SKIPS the `git worktree add` (scratch copy); a single Builder works directly in `.worktrees/{change-name}` — `.agents/protocols/multi-agent-dispatch.md § "Worktree Isolation"`.

### BUILD-Context Steps (executed by Builder)

#### Step A2: Commit Per Step

After each build step or task that produces changes, commit immediately:

```bash
git add {changed files}
git commit -m "{prefix}: {step description}"
```

Conventional Commits prefixes; one commit per unit of work; explicit paths (never `git add -A`); stage only source files and openspec artifacts.

#### Step A3: Push and Open PR

When BUILD completes and `bash scripts/gates.sh` passes, push the branch and open a pull request to `development`:

```bash
cd {repo_root}/.worktrees/{change-name}
git push -u origin HEAD
{config.environment.gh_command} pr create --base development \
  --title "{prefix}: {change-name}" \
  --body-file {body file}
```

One PR per change; base ALWAYS `development`; body per `.agents/protocols/git-lifecycle.md § "PR Body Contents"`. Never merge here — R1 runs only after the human approves.

---

### MERGE Step (executed by Builder)

#### Step R1: Merge to development (when not already merged)

In `.agents/workflows/adaptive.md § "MERGE"`, only after the human explicitly approved the PR in chat; the same commands merge the archive PR, by its opener (`.agents/protocols/auto-archive.md § "Archive PR"`). `{sha}` = the head the human reviewed.

```bash
[ "$({config.environment.gh_command} pr view {PR} --json baseRefName -q .baseRefName)" = development ] || { echo "REFUSE: base is not development"; exit 1; }
timeout 230 {config.environment.gh_command} pr checks {PR} --watch   # exit 124 ⇒ re-run; red ⇒ stop and surface
{config.environment.gh_command} pr merge {PR} --merge --match-head-commit {sha}
```

Merge commit only — never `--squash`, `--rebase`, `--admin` or `--auto`; a newer head goes back to the PR diff-review gate. Authority: `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`.

---

### Release-PR Path (`/flow:release` context ONLY)

Release-Planner only, `.agents/workflows/release.md`. **Step RP1**: provision `.worktrees/release-{id}` off `origin/development`. **Step RP2** (post-`approve-release`): commit, push, open and merge the openspec-only artifact PR (base `development`). **Step RP3**: push `release/{id}` at that merge commit, open the ONE promotion PR (base `main`) — exception 1 of `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`. Detail: `.agents/skills/git-lifecycle-manager/references/release-pr.md`.

---

### Hotfix-PR Path (`/flow:hotfix` context ONLY)

Hotfix-Surgeon only, `.agents/workflows/hotfix.md`. **Step HP1**: provision `.worktrees/hotfix-{slug}` off `origin/main` (Phase 2). **Step HP2**: commit the fix + hotfix artifacts (Phases 2–3). **Step HP3**: push and open the ONE hotfix PR (base `main`, head `hotfix/{slug}`; Phase 4, post-gate). **Step HP4**: the separate `/flow:hotfix back-sync {slug}` invocation (PR base `development`). Detail: `.agents/skills/git-lifecycle-manager/references/hotfix-pr.md`.

---

### Archive-Context Steps (executed by the post-merge archive step)

After R1 merged the product PR (`.agents/protocols/auto-archive.md`); fences: `.agents/skills/git-lifecycle-manager/references/archive.md`.

#### Step R2: Archive Commit and Push

Commit the archive move in `.worktrees/archive-{change-name}`, push, open the archive PR, merge it with R1's command.

#### Step R3: Worktree Cleanup

Remove the change and archive worktrees and local branches — only via `scripts/archive-teardown.py --with-archive` (`.agents/protocols/auto-archive.md § "Post-Merge Teardown Step (guarded)"`), never by hand.

#### Step R4: Delete Remote Branch

`origin/{prefix}/{change-name}` — the teardown's last step; `main` and `development` are never deleted.

---

## Branch Hygiene Check (Pre-Context-Switch)

Moved to `.agents/skills/git-lifecycle-manager/references/branch-hygiene.md`; read it before any new work.

---

## Epic Executor Addendum

`escalate_to_epic: true` or the epic executor path: one branch `{change-name}/epic-N` per epic, one commit per task, one PR per epic (base `development`), dependency-ordered merges, per-epic cleanup — `.agents/skills/git-lifecycle-manager/references/epic.md`.

---

## Task Sizing Rules

Git operations are woven into BUILD, MERGE and the Archive step, never standalone tasks — except change-start provisioning (A1), an orchestrator-delegated step before any phase work. A2 after each task; A3 at the end of BUILD; R1 in MERGE; R2–R4 in the Archive step; RP1–RP3 only in `/flow:release` (in place of A1–R4); HP1–HP4 only in `/flow:hotfix` (HP1 in place of A1, HP3 in place of A3).
