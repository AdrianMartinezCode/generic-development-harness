---
name: release-planner
description: Plan a development → main release — back-sync check, commit delta, semver from Conventional Commits, changelog, approve-release gate, openspec-only artifact PR to development, then ONE pinned promotion PR to main (open only).
metadata:
  owner: Release-Planner
  version: "0.1.0"
---

# Release Planner (delta → version → plan → approve-release → artifact PR → promotion PR)

## Purpose

Prepare the `development → main` promotion as **one PR the human merges and tags**; this skill opens it and executes
nothing on `main`. Home of the release algorithm and of the version rules; `.agents/workflows/release.md` cites it.

## When to Use This Skill

- `/flow:release`, delegated to the Release-Planner. Never for feature, bug, epic or hotfix work.

## Inputs

The repo (read-only `git`); `openspec/schemas/release-spec.schema.yaml`; `openspec/releases/registry.md` and
`openspec/hotfixes/registry.md` as on `origin/development`; `openspec/config.yaml` (+ local) for
`{config.environment.gh_command}`.

## Outputs

`openspec/changes/release-<YYYY-MM-DD-NN>/release-plan.md` + validated `release-spec.yaml` and a `planned` registry
row, merged to `development` by the artifact PR; **one** promotion PR `release/<id>` → `main`, opened only. OR
"nothing to release" / a back-sync stop — nothing provisioned.

## Algorithm / Steps

1. **Fetch + back-sync check.** `git fetch origin --tags`; `git rev-list --no-merges origin/development..origin/main`
   prints anything ⇒ STOP: an outstanding hotfix back-sync — name the commits and the `/flow:hotfix back-sync <slug>`
   to run (`openspec/hotfixes/registry.md`, `—` in Back-sync PR).
2. **Delta.** `classified_sha=$(git rev-parse origin/development)`;
   `git log --no-merges --format='%H %s' origin/main..$classified_sha`. Empty ⇒ **"nothing to release"**, STOP.
3. **Prior releases.** For each `planned` row: promotion PR merged
   (`{config.environment.gh_command} pr list --head release/<id> --base main --state merged`) **and** tag
   `v<Version>` exists ⇒ flip it to `merged-by-human` with the PR URL and archive its folder
   (`openspec/changes/release-<id>/` → `openspec/changes/archive/<date>-release-<id>/`,
   `.agents/skills/change-archiver/SKILL.md`). Otherwise — and for a `pending-human` hotfix row or an open PR
   against `main` — a named decision at the gate, never folded in silently.
4. **Version + changelog** per § "Version rules"; group the subjects into Breaking · Features · Fixes · Other, each
   with its PR number when the subject carries one.
5. **Write the artifacts** in the Step RP1 worktree: `release-plan.md` — version + bump reason, previous tag,
   `classified_sha`, changelog, gate decisions, the drafted promotion-PR body; `release-spec.yaml` — validate, fix
   before gating; the registry row (Status `planned`, PR Link `release/<id>`). Release id
   `release-<YYYY-MM-DD-NN>` (next same-day counter).
6. **HARD STOP — approve-release** (`.agents/workflows/release.md`); label the plan **"assisted / human-confirmed"**.
   Reject ⇒ stop, no PR.
7. **Artifact PR** (Step RP2): commit, push, open (base `development`), merge once checks are green, teardown.
8. **Promotion PR** (Step RP3): pin `release/<id>` at the artifact merge commit, open the ONE PR to `main`. Report
   **"release PR open + documented"** with the human-run steps.

## Version rules

- **Axis:** annotated `v<MAJOR>.<MINOR>.<PATCH>` tags on `main`. Probe
  `git describe --tags --match 'v[0-9]*' --abbrev=0 origin/main` — never bare `git describe` (other tags are not the
  axis). No `v*` tag ⇒ the first release proposes `0.1.0`; the human may choose `1.0.0` at the gate.
- **Bump** from Conventional Commits in the delta: any `!` or `BREAKING CHANGE:` ⇒ major (minor while `0.y.z`); else
  any `feat` ⇒ minor; else patch. A hotfix is always patch.
- **Pending tag:** a newer registry row (either registry) whose version has no tag yet is surfaced at the gate, never
  computed past. Agents propose versions; **only the human tags.**

## Task Sizing Rules

- One release run, one release id, one promotion PR. Touch only `openspec/changes/**` and
  `openspec/releases/registry.md` on `chore/release-<id>` — never product source.

## Example Output Headings

### Release summary

- Back-sync check · delta (commit count, `classified_sha`) · prior rows flipped · version + bump reason · changelog ·
  artifact PR merged · promotion PR opened or "nothing to release" · human next actions (merge `--merge` → tag →
  deploy)
