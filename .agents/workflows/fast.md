# Workflow — fast (small-change lane)

`router.fast_workflow`, entered from `.agents/agents.md § "Routing Decision Tree"` step 4. A separate router workflow: the adaptive spine and its guardrails do not apply.

## Lane

- Change-name: the argument, else a kebab-case name the orchestrator derives from the prompt, never asked. A bare or name-only `/flow:fast` ⇒ ask what to change (one question) before dispatching.
- Exactly ONE Builder, briefed with the user's prompt verbatim plus the change-name. No Scout, Advocate, Planner or Sentinel; no exploration, proposal, plan, plan-spec, approve-plan gate or VERIFY.
- Terminal gate: the human PR diff review (`.agents/protocols/human-gate.md`), then `.agents/workflows/adaptive.md § "MERGE"`.
- In scope: value, config and literal flips; renames; copy, comment and doc fixes.
- `.agents/protocols/bug-fix.md` does not apply: a defect-shaped request or a `fix-`/`bug-` name brings in none of its Sentinel or Archivist lifecycle; one needing a reproduction is tripwire (1).

## Builder

1. Write `openspec/changes/<change>/change.md`, the lane's only artifact, ≤ 2048 B by `wc -c`: `## Intent` · `## Files` · `## Acceptance criteria` · `## Decisions for reviewer`.
2. Skip the TDD context load. When the `project.layout.tdd_docs` folder exists, grep it for the value or claim you change and correct every statement the change falsifies. Values in docs and comments: `openspec/config.yaml` `rules.apply`.
3. A judgement call: follow the repo's precedent for the same case, list it under Decisions for reviewer, do not stop.
4. Run `bash scripts/gates.sh` (`.agents/skills/gates/SKILL.md`). Commit, push and open the PR to `development` per `.agents/skills/git-lifecycle-manager/SKILL.md § "Step A3: Push and Open PR"`; the body follows `.agents/protocols/git-lifecycle.md § "PR Body Contents"` plus `## Decisions for reviewer`.

## Tripwires

Any one ⇒ STOP: write what you learned into `change.md` and return `status: "blocked"`, `next_recommended: ["adaptive PLAN"]`. Tests, fixtures, comments and docs that need only a literal refresh never count toward (2).

1. New or changed production logic: a branch, function, or type/schema shape, not just a value.
2. More than 3 production source files.
3. A NEW dependency, config or env-var key, infrastructure resource or permission. Changing an existing value is fine; a human-run post-merge step goes in the PR body.
4. A data or schema migration, or a need for deploy ordering or a backfill.
5. A public API or contract change.
6. TDD work beyond correcting statements the change falsifies.

## Escalation

On a tripwire `blocked`, the orchestrator surfaces it in one line (`.agents/protocols/multi-agent-dispatch.md § "After Each Agent Returns"`), then routes to `router.workflow` in the SAME worktree and change-name, handing `change.md` to Scout as its seed.
