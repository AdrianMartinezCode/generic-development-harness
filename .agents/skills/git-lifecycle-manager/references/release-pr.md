# git-lifecycle-manager — Release-PR Path (RP1–RP3)

**Release-Planner only** (`.agents/skills/git-lifecycle-manager/SKILL.md § "Release-PR Path"`), `.agents/workflows/release.md`: the bookkeeping lands on `development` through an openspec-only artifact PR, then **one** pinned promotion PR to `main` (exception 1 of `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`).

**Step RP1 — provision the release worktree** (before the gate, once a delta exists), at `classified_sha`:

```bash
cd {repo_root}
git fetch origin --tags
git worktree add .worktrees/release-{id} -b chore/release-{id} {classified_sha}
```

**Step RP2 — the artifact PR** (post-`approve-release` only; touches only `openspec/**`). The gate approval is the human approval for this PR.

```bash
cd {repo_root}/.worktrees/release-{id}
git add openspec/changes openspec/releases/registry.md
git commit -m "chore(release): plan v{X.Y.Z}"
git push -u origin HEAD
{config.environment.gh_command} pr create --base development --head chore/release-{id} \
  --title "chore(release): plan v{X.Y.Z}" --body "{summary + release-plan.md link}"
```

Merge it with Step R1's commands (checks green, `--merge --match-head-commit`), then tear down from the main checkout root: `python3 .worktrees/release-{id}/scripts/archive-teardown.py --change release-{id}` (dry run, then `--execute`).

**Step RP3 — pin and open the ONE promotion PR** (base `main`, head `release/{id}`, never moved after the push).

```bash
git fetch origin
merge_sha=$({config.environment.gh_command} pr view {artifact PR} --json mergeCommit -q .mergeCommit.oid)
git rev-list --no-merges {classified_sha}..$merge_sha   # only the artifact commit; anything else ⇒ STOP (development moved)
git push origin $merge_sha:refs/heads/release/{id}
{config.environment.gh_command} pr create --base main --head release/{id} \
  --title "release: v{X.Y.Z}" --body-file {body file}
```

**Body:** version + bump reason, previous tag, `release/{id}` @ `$merge_sha`, the changelog, a link to `openspec/changes/release-{id}/release-plan.md`, and the human-run steps per `.agents/protocols/human-gate.md § "Human-run Steps"`:

1. Merge with `--merge` (never squash or rebase: ancestry).
2. `git fetch origin && git tag -a v{X.Y.Z} origin/main -m "release v{X.Y.Z}" && git push origin v{X.Y.Z}`.
3. Deploy per the project's runbook.
4. `git push origin --delete release/{id}`.

- **Open only.** The Release-Planner MUST NEVER merge the promotion PR, push to `main`, force-push, tag, or deploy. Pushing `release/{id}` is not a `main`-targeting action.
- The registry row stays `planned`; the next release run flips it (`.agents/skills/release-planner/SKILL.md § "Algorithm / Steps"`).
