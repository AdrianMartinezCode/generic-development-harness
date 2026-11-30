# git-lifecycle-manager — Branch Hygiene Check (H0–H3)

Before any new work (new epic, change, or context switch) — a **hard gate**; new work MUST NOT begin until it passes (`.agents/protocols/git-lifecycle.md § "Branch Hygiene Gate — Context Switch Prerequisite"`).

## Step H0: Name-Independent Base Assertion

Assert the base context carries no unrelated unmerged commits — a branch not named after `{change-name}` is invisible to H1–H3.

```bash
cd {repo_root}
git fetch origin
# Either the base context has no unmerged commits, OR the canonical change worktree already exists off origin/development.
if [ "$(git rev-list --count origin/development..HEAD)" -ne 0 ] && [ ! -d .worktrees/{change-name} ]; then
  echo "BLOCK: base context carries unrelated unmerged commits and no .worktrees/{change-name} exists off origin/development"
  exit 1
fi
```

On block, surface to the human and resolve (merge the unrelated work, or branch a dedicated `.worktrees/{change-name}` off `origin/development`) first.

## Step H1: Detect Open Branches

```bash
cd {repo_root}
git branch --list '*/{change-name}*'          # local branches
git branch -r --list 'origin/*/{change-name}*'  # remote branches
```

Orphaned worktrees:

```bash
git worktree list
ls {repo_root}/.worktrees/
```

## Step H2: Evaluate Status

For each detected branch — merged into `development`, and does a merged PR exist?

```bash
git log origin/development --oneline --merges --grep="{change-name}" | head -5
{config.environment.gh_command} pr list --state merged --head "{branch-name}"
```

## Step H3: Resolve

- **Branch merged + worktree exists** → Run `.agents/skills/git-lifecycle-manager/SKILL.md` Steps R3 + R4 (the teardown script; cleanup only).
- **Branch NOT merged + has commits** → Surface to the human with options:
  - **Complete** — the PR diff-review gate, then R1 (merge after the human's approval), then R2–R4.
  - **Abort** — on the human's explicit confirmation only, delete the branch and worktree without merging: `git worktree remove ... && git branch -D ... && git push origin --delete ...`
- **Branch empty (no commits beyond base)** → Delete it (local + remote + worktree) and report it.
