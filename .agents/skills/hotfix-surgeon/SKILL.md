---
name: hotfix-surgeon
description: Ship a small, urgent production fix — binding scope guard, one read-only grounding pass, worktree off origin/main, patch-version proposal, one human gate, one PR against main; back-sync is a second invocation.
metadata:
  owner: Hotfix-Surgeon
  version: "0.1.0"
---

# Hotfix Surgeon (scope guard → ground → fix → version → human gate → one PR → back-sync)

## Purpose

Carry a small production defect from grounded diagnosis to **one open PR against `main`** through a **single human
gate**, then emit the back-sync invocation. Output is **assisted / human-confirmed**; the skill never merges, deploys,
or tags. The only standalone-workflow skill that **produces product code** (`harness_only: false`). The algorithm's
home is `.agents/workflows/hotfix.md`, cited by phase below.

## When to Use This Skill

- `/flow:hotfix <description>` delegated to the Hotfix-Surgeon; `/flow:hotfix back-sync <slug>` as the second
  invocation after the human merges to `main`.
- Never for any other lane, nor for a prompt that merely discusses a hotfix.

## Inputs

`.agents/workflows/hotfix.md` (read fully first);
`.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`;
`.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`;
`.agents/skills/release-planner/SKILL.md § "Version rules"`; `openspec/schemas/hotfix-spec.schema.yaml`;
`openspec/hotfixes/registry.md`; `openspec/releases/registry.md` on `origin/development` (read-only);
`openspec/config.yaml` (+ local).

## Outputs

The fix on `hotfix/<slug>` in `.worktrees/hotfix-<slug>`; `openspec/changes/hotfix-<YYYY-MM-DD-NN>/hotfix-plan.md` +
`hotfix-spec.yaml`; one `openspec/hotfixes/registry.md` row (`pending-human`); **one** PR against `main` — **opened,
never merged** — plus the back-sync invocation. OR the decline naming the **triggered condition** and the
`/flow:ff <name>` route, nothing provisioned. OR an ungrounded-cause stop. Back-sync invocation: one PR against
`development` from a `main`-based branch; registry `Back-sync PR` cell filled.

## Algorithm / Steps

1. **Scope guard — binding, before anything is provisioned:** `.agents/workflows/hotfix.md § "Phase 0: Scope guard"`.
   Every condition checked → `scope_evidence.decline_conditions_checked[]`; the only escape is a human override at
   the gate, recorded verbatim in `scope_evidence.override_reason`.
2. **Ground the cause — ≤3 read-only explorers in exactly ONE pass:**
   `.agents/workflows/hotfix.md § "Phase 1: Ground the cause"`. Never iterate; no mutating command against any
   environment. Evidence → `grounding{}`.
3. **Worktree + fix:** `.agents/workflows/hotfix.md § "Phase 2: Worktree + fix"` — `.worktrees/hotfix-<slug>`, branch
   `hotfix/<slug>`, start-point `origin/main`; `bash scripts/gates.sh`. Second measurement: `git diff --numstat` →
   `scope_evidence`; a breach **re-opens the gate**.
4. **Version + runbook:** `.agents/workflows/hotfix.md § "Phase 3: Version + runbook"`. Next patch; the pending-release
   case is a **conjunction** — surface it, never invent a version. **No agent ever writes a tag.** Write both
   artifacts (validate first), append the registry row, draft the PR body.
5. **HARD STOP — approve-hotfix gate** (canonical blockquote per `.agents/protocols/human-gate.md`), labeled
   **"assisted / human-confirmed"**. On Reject: stop; no PR.
6. **Open exactly ONE PR** (post-approval only): `.agents/workflows/hotfix.md § "Phase 4: Open ONE PR"` —
   `gh pr create --base main --head hotfix/<slug>`, the sole sanctioned `main`-targeting action; `--head` explicit.
7. **Record + terminate.** Backfill the PR URL; report **"hotfix PR open + documented"** and print
   `/flow:hotfix back-sync <slug>`. **No agent merge, deploy, or tag step exists.**
8. **Back-sync — a SECOND INVOCATION, not a continuation:** `.agents/workflows/hotfix.md § "Phase 5: Back-sync"`.

**Standing prohibition, in every step above:** the Hotfix-Surgeon **MUST NEVER merge, push to `main`, force-push,
`gh pr merge`, tag, or deploy.** Pushing `hotfix/<slug>` to `origin` (step 6) is not a `main`-targeting action.

## Task Sizing Rules

- One hotfix run, one hotfix id, **one PR per invocation**. The fix stays inside `> 5 source files OR > 200 changed
  lines` — measured twice, binding; larger is declined, not trimmed. **One grounding pass, ≤3 explorers.**
- Touch: the fix's source files, the `hotfix-<id>` change folder, `openspec/hotfixes/registry.md`. Never
  `openspec/releases/registry.md`.

## Example Output Headings

### Hotfix run summary

- Scope-guard result · grounded cause · worktree + branch · version proposal · PR opened (base `main`) or "declined,
  routed to `/flow:ff`" · human next actions (review → merge `--merge` → deploy → tag →
  `/flow:hotfix back-sync <slug>`)
