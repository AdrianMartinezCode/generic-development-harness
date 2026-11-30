# git-lifecycle-manager — Epic Executor Addendum

Reference for `.agents/skills/git-lifecycle-manager/SKILL.md § "Epic Executor Addendum"` (`escalate_to_epic: true` or `.agents/workflows/epic.md`); only what differs from the shared steps.

## Branch Naming — One Branch Per Epic

Each epic gets its own branch: `{change-name}/epic-N`.

```bash
cd {repo_root}
git fetch origin
git worktree add .worktrees/{change-name}-epic-N -b {change-name}/epic-N origin/development
```

**Inter-epic branching:** a dependent epic branches from the previous epic's branch while it is unmerged, from `development` once merged; independent epics always from `development`.

## Commit Convention — One Commit Per Task

Each task file specifies its commit message; one commit per task, not per phase.

## Push and Open PR — Per Epic

After epic verification passes:

```bash
git push -u origin HEAD
{config.environment.gh_command} pr create --base development \
  --title "{change-name}/epic-N: {epic title}" \
  --body-file {body file}
```

Body: "Epic N — {epic title}. Part of: {change-name} ({current}/{total} epics)", then `.agents/protocols/git-lifecycle.md § "PR Body Contents"` — this line **references** it and grants nothing independently. Update `progress.md` with the PR URL.

## Archive Commit and Merge — Per Epic

Per epic PR: after the human's explicit approval, Step R1 merges it; the archive PR (commit `chore: archive {change-name}/epic-N`) is merged by its opener, then the `--archive-only` teardown — `.agents/protocols/auto-archive.md § "Archive PR"`. No squash; always `development`, NEVER `main`.

## PR Merge Order

Dependent epics merge in dependency order (`INDEX.md` / `EPIC.md`); independent epics in any order.

## Worktree Cleanup — Per Epic

`python3 scripts/archive-teardown.py --change {change-name}-epic-N` from the main checkout root (dry run, then `--execute`) — `.agents/protocols/auto-archive.md § "Post-Merge Teardown Step (guarded)"`; never by hand.
