# Feature Validation Protocol

**Config gate**: `pipeline.feature_validation` (default `false`) — when `true`, Phase 1 runs once per BUILD cycle as an **optional gate between BUILD and VERIFY** in `.agents/workflows/adaptive.md`. Local only: no deploy, no cloud test.

## When Active

Both must hold: (1) `pipeline.feature_validation` is `true`; (2) **content predicate** — the change modifies product code (`project.layout.source` / `project.layout.tests`), not harness or docs only. Fires **pre-commit** (after implementation, before commit/push).

---

## Serialization Note (shared-resource lock)

Concurrent validations from different worktrees collide on a shared local port or dev environment. **Run feature-validation one agent at a time.** FIFO file lock at `/tmp/<project.name>-fv-queue/`: create a ticket `$(date +%Y%m%dT%H%M%S)-<change-name>.ticket` before Phase 1, proceed only when your ticket sorts first, `rm -f` it after the Summary Gate (`trap '... EXIT INT TERM'` for crash cleanup). Evict any non-self ticket older than 60 min as abandoned.

---

## Phase 1: Pre-Commit Validation (Local)

### Step 1: Run unit and integration tests

`bash scripts/gates.sh --change <change-name>` (`.agents/skills/gates/SKILL.md`): every check PASS or SKIP; on FAIL the Builder fixes before proceeding — never commit with failing tests.

### Step 2: Design and run ad-hoc e2e tests (local)

Lightweight end-to-end tests of the feature's critical path — **ad-hoc, designed on the fly**, not pre-written suites. Target the locally running app, or the local/dev environment the project documents, with `curl` or a lightweight runner; never deploy to reach one (deploys are human-run). Resolve endpoints and auth from the project config / `.env`; never hardcode URLs or keys. Prefer dry-run / fixture inputs; avoid live external calls unless the test requires them (document why). Cover the **happy path** plus **1–2 edge cases** most likely to break (empty input, missing fields, boundary conditions). Document tests + results; on failure the Builder fixes first.

### Step 3: Commit and push

Only after Steps 1–2 pass: commit per the workflow's git protocol and push to the remote branch.

---

## Summary Gate

After Phase 1, present:

> **Feature validation complete.**
>
> | Phase | Status | Details |
> |-------|--------|---------|
> | Unit & integration tests | {PASS / FAIL} | {N} tests passed |
> | Local e2e tests | {PASS / FAIL} | {N} scenarios |

Then **release the serialization lock** (`rm -f "$TICKET"`).
