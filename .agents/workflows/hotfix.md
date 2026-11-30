# Workflow — hotfix

> **Routing**: `router.hotfix_workflow` in `openspec/config.yaml`; the `/flow:hotfix <description>` arm of
> `.agents/agents.md § "Routing Decision Tree"` or its natural-language arm (urgency term AND prod signal — explicit
> prod/production or a named production system — AND an imperative fix request). **Standalone, non-adaptive**; unlike
> release it **produces code**: one small, urgent fix and one PR against `main`.

Takes a small, urgent **production** defect to **one open PR against `main`** through a **single human gate**: scope
guard → read-only grounding → worktree off `origin/main` + fix → version + registry row + PR body → **approve-hotfix** →
one PR → stop. It never merges, pushes to `main`, deploys or tags; output is labeled **"assisted / human-confirmed"**.
The back-sync to `development` is a separate second run (Phase 5).

> **Trigger:** `/flow:hotfix <description>`, or `/flow:hotfix back-sync <slug>` for Phase 5. **Single-role**: one
> Hotfix-Surgeon (`.agents/roles/hotfix-surgeon.md`, skill `.agents/skills/hotfix-surgeon/SKILL.md`) that spawns ≤3
> read-only grounding explorers (type `Explore`, `.agents/protocols/dispatch-profiles.md`) and nothing else.

## When to Use

| Signal | Action |
|--------|--------|
| A small, self-contained defect is live **in production**, inside the Phase 0 guard | `/flow:hotfix <description>` |
| The hotfix merged to `main`; `development` lacks it | `/flow:hotfix back-sync <slug>` |
| Any hard-decline condition or the size ceiling | Phase 0 names it, routes to `/flow:ff <name>`, provisions nothing |
| A prompt that discusses, plans, documents or reviews a hotfix; investigation only | Ordinary work — not this workflow |
| 2 of the 3 natural-language signals | Ask **exactly one** clarifying question ("hotfix — PR to `main` — or investigate first?") |

## Artifacts

`openspec/changes/hotfix-<YYYY-MM-DD-NN>/`: `hotfix-plan.md` (cause, diff summary, scope evidence, drafted PR body) and
`hotfix-spec.yaml` (`openspec/schemas/hotfix-spec.schema.yaml`); one row in `openspec/hotfixes/registry.md`. Git steps:
`.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`.

## Phase Details

These phases are the hotfix algorithm's single home; the skill and role cite them.

### Phase 0: Scope guard

Runs first and **provisions nothing**. Any ONE condition declines:

1. A change to an interface contract other systems or deployables consume.
2. New or changed infrastructure, index, secret or store needing provisioning or pre-seeding.
3. A data migration or backfill.
4. A new service, package or deployable unit.
5. A Technical Design Document content-section edit (only when `project.layout.tdd_docs` exists).
6. A change spanning more than one independently deployed unit.

**Size ceiling:** `> 5 source files OR > 200 changed lines` (added + removed, excluding lockfiles and generated output).
Estimate both now (first measurement) into `scope_evidence`, listing every condition checked in
`decline_conditions_checked[]`. On decline: name the condition, route to `/flow:ff <name>`, stop. The only escape is a
human override at the gate, recorded verbatim in `scope_evidence.override_reason`. Also list open PRs against `main`
(`{config.environment.gh_command} pr list --base main --state open`): an open release PR is a named decision at the gate.

### Phase 1: Ground the cause

≤3 read-only explorers in **exactly one pass**: Read/Grep/Glob, `git log`/`git blame`, and read-only queries of the
logs or metrics the project documents. No mutating command against any environment; summary-only returns, never raw
log dumps. Evidence → `grounding{}`. Not grounded ⇒ **stop and surface what was found — never a second pass**.

### Phase 2: Worktree + fix

Provision `.worktrees/hotfix-<slug>` on `hotfix/<slug>` off `origin/main` (Step HP1). Write a self-contained fix — the
PR carries everything its own merge needs — and run `bash scripts/gates.sh`. **Second measurement:**
`git diff --numstat` into `files_changed` / `lines_changed`; a breach **re-opens the gate**, never continues silently.

### Phase 3: Version + runbook

1. Propose the next **patch** per `.agents/skills/release-planner/SKILL.md § "Version rules"`. **No agent ever writes
   a tag.**
2. **Pending release — a conjunction:** an open release PR against `main`, **or** the newest
   `openspec/releases/registry.md` row on `origin/development` is `planned` **and** its tag does not exist. Then omit `version` and surface it
   at the gate; the human folds the fix in or tags separately.
3. Assign `hotfix-<YYYY-MM-DD-NN>` (next same-day counter in the registry); write both artifacts (validate the spec
   first); append the registry row: Status `pending-human`, Back-sync PR `—`.
4. Draft the PR body per Step HP3: merge with `--merge` (never squash) at the top, the human-run deploy per the
   project's runbook, the exact tag commands, and `/flow:hotfix back-sync <slug>` with the note that `/flow:release`
   will not start while a back-sync is outstanding.

**Human Gate — approve-hotfix** (the only gate; `.agents/protocols/human-gate.md`; display `hotfix-plan.md`):

> **The hotfix plan for `hotfix-<id>` is ready (assisted / human-confirmed). Review the cause, the diff, the scope evidence, the proposed version and any open PR against `main` before one PR is opened against `main`.**
> - **Approve** -- open exactly one PR: `gh pr create --base main --head hotfix/<slug>` (open only — you merge)
> - **Modify** -- adjust fix / scope / version, re-run the Phase 2 `git diff --numstat` check, re-display, repeat this gate
> - **Reject** -- stop; no PR; artifacts stay in `openspec/changes/hotfix-<id>/`, the worktree is left for you to discard

### Phase 4: Open ONE PR

Commit (Step HP2), push, open **exactly one** PR (Step HP3) — the run's sole `main`-targeting action,
`.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`. Backfill the URL into `hotfix-spec.yaml` and
the registry row. **Terminal state: "hotfix PR open + documented"**; print `/flow:hotfix back-sync <slug>`.

**Human steps:** merge with `--merge` → deploy per the project's runbook → tag → registry Status `merged-by-human` →
Phase 5 → teardown from the main checkout root,
`python3 .worktrees/hotfix-<slug>/scripts/archive-teardown.py --change hotfix-<slug> --base origin/main` (dry run, then
`--execute`).

### Phase 5: Back-sync

A **second invocation**, after the human merge: Step HP4 (branch off `origin/main`, merge `origin/development`, one PR
to `development`; `development` wins except within the hotfix's own hunks; hard-stop on any conflict outside its file
set). Record the PR link in the registry's **Back-sync PR** cell.

## Delegation Template

```text
Read your role file: .agents/roles/hotfix-surgeon.md
Read your skill: .agents/skills/hotfix-surgeon/SKILL.md
Read the workflow: .agents/workflows/hotfix.md
Read config: openspec/config.yaml (+ openspec/config.local.yaml if present)

Hotfix description: <description>          (or: back-sync <slug> for Phase 5)

Run the hotfix workflow: scope guard first, provision nothing until it passes; one
read-only grounding pass with at most 3 explorers; hard-stop at approve-hotfix;
end at "hotfix PR open + documented". Never merge, push to main, tag, or deploy.
```

## Error Handling

| Error | Action |
|-------|--------|
| Phase 0 decline · Phase 2 breach | Name it, `/flow:ff <name>`, stop · re-open the gate with the measured numbers |
| Cause not grounded | Stop and surface; never a second pass, never fix an ungrounded cause |
| `hotfix-spec.yaml` invalid · human rejects | Fix before gating, else stop · no PR; artifacts and worktree remain |
| PR create fails | Surface and stop; never retry on another base, never escalate to a push or merge |
| Back-sync conflict outside the hotfix's file set | Hard-stop and surface |

## Constraints

- **Open-only `main` contact**, one PR and one gate per invocation; Phase 5 is its own invocation.
- **`harness_only: false`** — a hotfix edits product source (`.agents/templates/workflow-base.md § "Harness-only Bypass"`).
- **Back-sync is mandatory**; a `—` **Back-sync PR** cell marks it outstanding. Exactly one registry row per run.
