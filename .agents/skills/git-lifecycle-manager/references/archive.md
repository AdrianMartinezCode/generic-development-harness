# git-lifecycle-manager — Archive-Context Steps (R2–R4)

Reference for `.agents/skills/git-lifecycle-manager/SKILL.md § "Archive-Context Steps (executed by the post-merge archive step)"`; run from `.agents/protocols/auto-archive.md` after the product PR merged (Step R1).

> **SAFETY — `main` is human-only:** every step here targets `development`; anything that appears to target `main` ⇒ stop and surface it — `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"` (the sole authority; this note grants nothing independently).

## Step R2: Archive Commit and Push

```bash
cd {repo_root}
git fetch origin
git worktree add .worktrees/archive-{change-name} -b chore/archive-{change-name} origin/development
cd .worktrees/archive-{change-name}
# change-archiver moves openspec/changes/{change-name}/ → openspec/changes/archive/<date>-{change-name}/
git add openspec/changes
git commit -m "chore: archive {change-name}"
git push -u origin HEAD
{config.environment.gh_command} pr create --base development --title "chore: archive {change-name}" --body "{summary + archived folder}"
```

The archive PR touches only `openspec/changes/**` and the registries the archiver appends; its opener merges it with Step R1's command once checks are green — `.agents/protocols/auto-archive.md § "Archive PR"`.

## Step R3: Worktree Cleanup

> **R3 and R4 are NOT executed by hand.** `scripts/archive-teardown.py --with-archive` (invocation: `.agents/protocols/auto-archive.md § "Archive PR"`, dry run first) performs them for the change and archive worktrees, behind `.agents/protocols/auto-archive.md § "Post-Merge Teardown Step (guarded)"`. The commands below describe **what** it does. Never remove a worktree or branch you did not author; never run `git worktree prune`.

```bash
git worktree remove .worktrees/{change-name}     # never --force; git's refusal is a gate
git branch -d {prefix}/{change-name}             # -D only with a patch-id merge proof
```

A directory left behind after `git worktree remove` is the guard working: surface it, never `--force` or `rm -rf`.

## Step R4: Delete Remote Branch

```bash
git push origin --delete {prefix}/{change-name}
```

The teardown's last step, skipped when the remote head was already deleted on merge; `main` and `development` are never deleted.
