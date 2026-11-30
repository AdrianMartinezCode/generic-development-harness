# Workflow — release

> **Routing**: `router.release_workflow` in `openspec/config.yaml`; the `/flow:release` arm of
> `.agents/agents.md § "Routing Decision Tree"`. **Standalone, non-adaptive**; promotes existing `development` content,
> produces no code; writes only release artifacts (`.agents/templates/workflow-base.md § "Harness-only Bypass"`).

Prepares the `development → main` promotion as **one PR the human merges and tags**: back-sync check → delta → version and
changelog → plan → **approve-release** → openspec-only artifact PR to `development` (merged by the planner) → one
pinned promotion PR to `main` → stop. No agent merges to `main`, tags or deploys. Output is labeled
**"assisted / human-confirmed"**.

> **Trigger:** `/flow:release` — one Release-Planner (`.agents/roles/release-planner.md`, skill
> `.agents/skills/release-planner/SKILL.md`), spawned per `.agents/protocols/dispatch-profiles.md`.

## When to Use

| Signal | Action |
|--------|--------|
| `development` has commits not yet on `main` | Run this workflow |
| No delta | Self-detected: "nothing to release" — harmless |
| A hotfix merged to `main` without its back-sync | Self-detected stop: run `/flow:hotfix back-sync <slug>` first |
| A change needs building · an urgent production fix | Adaptive pipeline / epic executor · `/flow:hotfix` |

## Artifacts

`openspec/changes/release-<YYYY-MM-DD-NN>/`: `release-plan.md`, `release-spec.yaml`
(`openspec/schemas/release-spec.schema.yaml`); one row in `openspec/releases/registry.md` — all on `development`,
via the artifact PR. The next release run flips the row and archives the folder. Git steps:
`.agents/skills/git-lifecycle-manager/SKILL.md § "Release-PR Path"`.

## Phases

Step numbers: `.agents/skills/release-planner/SKILL.md § "Algorithm / Steps"`, the algorithm's home.

```text
/flow:release
Phase 1 Detect   fetch → back-sync check (STOP if outstanding) → origin/main..origin/development
                 empty → "nothing to release" → STOP                                  (steps 1–2)
Phase 2 Plan     prior rows → version + changelog → worktree (RP1) → plan, spec, row  (steps 3–5)
══ HUMAN GATE: approve-release ══
Phase 3 Record   artifact PR chore/release-<id> → development, merged on green (RP2)   (step 7)
Phase 4 Open     push release/<id> at the merge commit → ONE PR → main (RP3)          (step 8)
TERMINAL: "release PR open + documented"
══ HUMAN: merge with --merge → tag v<semver> → deploy per the project's runbook ══
```

### Human Gate — approve-release

`.agents/protocols/human-gate.md`; display `release-plan.md`:

> **The release plan for `release-<id>` (v<X.Y.Z>) is ready (assisted / human-confirmed). Review the version, the changelog and any open decision; approving also approves the openspec-only artifact PR.**
> - **Approve** -- merge the artifact PR into `development`, then open exactly one PR `release/<id>` → `main` (open only — you merge and tag)
> - **Modify** -- adjust version / changelog / notes per feedback, re-validate the spec, re-display, repeat this gate
> - **Reject** -- stop; no PR; artifacts stay in the worktree `.worktrees/release-<id>` for you to discard

## Delegation Template

```text
Read your role file: .agents/roles/release-planner.md
Read your skill: .agents/skills/release-planner/SKILL.md
Read the workflow: .agents/workflows/release.md
Read config: openspec/config.yaml (+ openspec/config.local.yaml for {config.environment.gh_command})

Run /flow:release: stop on an outstanding back-sync or an empty delta; hard-stop at
approve-release; then merge the artifact PR, open exactly one promotion PR to main
and stop at "release PR open + documented". Never merge into main, push to main,
tag, or deploy.
```

## Error Handling

| Error | Action |
|-------|--------|
| Outstanding back-sync · empty delta | Stop with the named `/flow:hotfix back-sync <slug>` · "nothing to release" |
| Red checks on the artifact PR · `development` moved before its merge | Stop and surface; never open the promotion PR |
| `release-spec.yaml` invalid | Fix before the gate, else stop |
| Reject · PR create fails | Stop; never retry on another base, never escalate to a push or merge |

## Constraints

- **Open-only `main` contact**: exception 1 of `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`.
- **One gate, one release id, one promotion PR per run.** Merging it, tagging and deploying are the human's.
- Writes only `openspec/changes/**` and the release registry; `gh` via
  `.agents/contracts/sub-agent-contract.md § "CLI Commands — Platform-Aware"`.
