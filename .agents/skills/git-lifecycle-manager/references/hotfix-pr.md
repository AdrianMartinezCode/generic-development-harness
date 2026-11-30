# git-lifecycle-manager — Hotfix-PR Path (HP1–HP4)

Reference for `.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`. **Hotfix-Surgeon only**, `.agents/workflows/hotfix.md`: own worktree in Phase 2 (off `origin/main`); after the single `approve-hotfix` gate, **exactly one** PR against `main` (`.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`).

**Step HP1 — provision the hotfix worktree off `origin/main`** (Phase 2, after the scope guard) — the carve-out from Step A1's `origin/development` start-point.

```bash
cd {repo_root}
git fetch origin --tags
git worktree add .worktrees/hotfix-{slug} -b hotfix/{slug} origin/main
cd .worktrees/hotfix-{slug}
```

**Step HP2 — commit the fix and the hotfix artifacts** (Phases 2–3); explicit paths, never `git add -A`.

```bash
git add {changed source files} openspec/changes/hotfix-<YYYY-MM-DD-NN> openspec/hotfixes/registry.md
git commit -m "fix: {hotfix summary}"
```

**Step HP3 — push and open the ONE hotfix PR** (Phase 4, post-gate only; base `main`, head `hotfix/{slug}`).

```bash
cd {repo_root}/.worktrees/hotfix-{slug}
git push -u origin HEAD
{config.environment.gh_command} pr create --base main --head hotfix/{slug} \
  --title "fix: {hotfix summary}" \
  --body-file {body file}
```

Body: `.agents/protocols/git-lifecycle.md § "PR Body Contents"` items 1–4, then the human-run steps — merge with `--merge` (never squash: ancestry) at the top, deploy per the project's runbook, `git tag -a v{X.Y.Z} -m "hotfix {slug}"` + `git push origin v{X.Y.Z}`, then `/flow:hotfix back-sync {slug}`.

**Step HP4 — back-sync (a SECOND INVOCATION: `/flow:hotfix back-sync {slug}`)**, only after the human merged the hotfix into `main`: branch off `origin/main`, merge `origin/development` in, open one PR with base `development`.

```bash
cd {repo_root}
git fetch origin
git worktree add .worktrees/hotfix-{slug}-backsync -b hotfix/{slug}-backsync origin/main
cd .worktrees/hotfix-{slug}-backsync
git merge origin/development
git push -u origin HEAD
{config.environment.gh_command} pr create --base development --head hotfix/{slug}-backsync \
  --title "chore: back-sync hotfix/{slug} into development" \
  --body "{hotfix PR URL + how each conflict was resolved}"
```

- **Open only.** The Hotfix-Surgeon MUST NEVER merge, push to `main`, force-push, `gh pr merge`, tag, or deploy. Pushing `hotfix/{slug}` (HP3) is required and not a `main`-targeting action. The back-sync PR is an ordinary `development` PR: merged in the MERGE step after the human's approval, or by the human.
- **Conflict policy (HP4):** resolve in favour of `development` except within the hotfix's own hunks; hard-stop and surface any conflict outside the hotfix's file set.
- **Back-sync is not bookkeeping.** Until it lands, `main` carries commits `development` lacks; `/flow:release` refuses to start (`.agents/skills/release-planner/SKILL.md § "Algorithm / Steps"`).
