# Auto-Archive Protocol

**Config gate**: `pipeline.auto_archive`

## When Active

After the product PR is merged in the MERGE step (`.agents/workflows/adaptive.md § "MERGE"`); never when the merge fails or is refused. An archive PR merges per § "Archive PR"; every other PR merges only in the MERGE step, after the human's explicit approval.

## Protocol

After the Sentinel returns:

1. **PASS** → the human PR diff-review gate, then MERGE; the archive step runs once the PR is merged (`pipeline.auto_archive` not `true` ⇒ ask the human first).
2. **PASS_WITH_WARNINGS** → never auto-archives. Pause for human approval and warnings triage — each warning classified as **fix** (address this cycle), **accept-as-spec** (document as intentional), or **won't-fix** (defer with rationale); re-verify after fixes.
3. **FAIL** → rework protocol (if enabled) or human remediation. Auto-archive NEVER triggers on FAIL.

## Post-Merge Archive Step (Archivist demoted to script)

**Trigger:** the product PR merged in the MERGE step, or `/flow:archive`.

**Action:** the **`change-archiver` skill as a script step** (`.agents/skills/change-archiver/SKILL.md`): (1) move `openspec/changes/<change-name>/` to `openspec/changes/archive/<date>-<change-name>/`; (2) surface any conflict or partial-merge condition to the human (a script failure never gates the pipeline); (3) § "Archive PR".

## Archive PR

Its opener — the MERGE-step Builder, `/flow:archive` (post-FAIL too), the epic executor — merges it; no human gate. It may touch only `openspec/changes/**` and the registries the archiver appends.

1. Worktree `.worktrees/archive-<c>` on `chore/archive-<c>` off `origin/development` (per epic: `archive-<c>-epic-<N>`, `chore/archive-<c>-epic-<N>`); the move lands there. Commit, push, open the PR to `development`.
2. `timeout 230 gh pr checks <PR> --watch` (re-run on exit 124), then `gh pr merge <PR> --merge --match-head-commit <sha>`; red checks or a refusal are reported, never worked around.
3. Teardown, from the main checkout root: `python3 .worktrees/archive-<c>/scripts/archive-teardown.py --change <c> --with-archive`, dry run, then `--execute`. Epics: `--archive-only` (per epic, `<c>-epic-<N>` for `<c>`).

## Post-Merge Teardown Step (guarded)

Reclaims, per target, its worktree, its branch (local and remote) and — only when codebase-memory-mcp is installed — the knowledge-graph project rooted at it (absent ⇒ that step is skipped). Targets: `.worktrees/<change-name>`; `--with-archive` adds `.worktrees/archive-<change-name>`; `--archive-only` is that alone. **Trigger:** the archive PR merged (§ "Archive PR"); never before a merge, never on FAIL or PASS_WITH_WARNINGS.

### Implementation — a script, never an inline agent action

The teardown MUST be performed by `scripts/archive-teardown.py` (invocation: § "Archive PR"); an agent MUST NOT issue `git worktree remove`, `git branch -d`/`-D`, `git push origin --delete`, or `delete_project` inline.

### Guards — ALL must hold; any failure means REFUSE and remove nothing

**No agent prunes, deletes or resets work it did not author.** Each guard is a separate, individually-failing check on every target.

- **G0 — the script is current.** After fetching the base, its blob equals `origin/development:scripts/archive-teardown.py`.
- **G1 — own target only.** Worktree path and branch derived deterministically from the change name (kebab-case, no path separator, no `..`); never scan, glob, pattern-match, run `git worktree prune`, or "clean up stale branches".
- **G2 — the resolved path is under this repo's `.worktrees/`.** A direct child of `<main checkout>/.worktrees/`, never the main checkout itself.
- **G3 — git registers exactly one worktree at that path.** Zero or more than one ⇒ REFUSE.
- **G4 — the worktree HEAD is a named branch.** Detached HEAD ⇒ REFUSE, never skipped.
- **G5 — the branch is not protected.** `main`, `master`, `development` ⇒ REFUSE.
- **G6 — the PR is verifiably MERGED.** `gh pr list --head <branch> --state merged` MUST return a PR whose `headRefName` equals the branch, `state` is `MERGED`, `mergedAt` non-null; never inferred from a name, a folder location or a `verify-report.md`; `gh` cannot answer ⇒ REFUSE.
- **G7 — the merge is proven by PATCH-ID, not by SHA.** Proof, in order: (a) ancestry (true merge commit); else (b) the patch-id of the branch's cumulative diff against the merge base matches a commit added to `origin/development` since that base; else (c) every branch commit matches a patch-id in that window. No match, or a window too large to search ⇒ REFUSE.
- **G8 — nothing unpushed.** Local tip equals `origin/<branch>` if it exists, else the merged PR's `headRefOid`; neither ⇒ REFUSE.
- **G9 — the worktree is clean.** `git status --porcelain -uall` empty (tracked **and** untracked); `git worktree remove` then runs **without `--force`**.
- **G10 — the index is matched by ROOT_PATH** (codebase-memory-mcp only; registry unreadable ⇒ skipped). `delete_project` only for the project whose `root_path` realpath-equals the worktree path; matching by name, pattern, or `.worktrees` substring is FORBIDDEN. Zero matches is normal; two or more ⇒ REFUSE.
- **G11 — nothing else is touched.** No other worktree, branch, or project may be read-modified; with an index, `list_projects` after execution differs from before by exactly the deleted projects — any other delta is a failure.
- **G12 — the archive branch.** An archive target's branch is exactly `chore/archive-<change-name>`.
- **G13 — the caller is outside.** The cwd is neither a target nor under one.

### Order of operations, and why

Verify **everything** on every target first, then act per target, change first, in the order **index → worktree → local branch → remote branch**; `git branch -d` before `-D`, and `-D` only when G7's proof was a patch-id match, with the proof written to the deletion log line.

### Refusal and reporting semantics

- **Dry run is the default.** Nothing is removed without `--execute`; the archive step MUST run the dry run first and pass `--execute` only if it exited 0.
- **Exit codes:** `0` = all guards passed (dry run: would remove; execute: removed); `10` = REFUSED, nothing was removed; `20` = PARTIAL, some steps completed and one failed; `2` = usage error.
- **Every guard emits one line** of the form `TEARDOWN <LEVEL> <guard-code> <message>` on stdout; the run appends the same lines plus a `TEARDOWN-SUMMARY <json>` record to `$(git rev-parse --git-common-dir)/archive-teardown.log` (override: `--log`).
- **On REFUSE the step reports and stops** — not an archive failure: surface the guard code and reason to the human. **On PARTIAL** report precisely which resources were removed and which survive.
