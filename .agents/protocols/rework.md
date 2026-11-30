# Rework Protocol

**Config gate**: `pipeline.rework_max_iterations`

## When Active

The Sentinel returns `status: "failed"` with `root_cause_phase` annotations on CRITICAL issues and `pipeline.rework_max_iterations` > `0`.

## Protocol

1. **Check rework config**: `pipeline.rework_max_iterations` = `0` ⇒ skip rework, pause for the human.
2. **Track iteration count** for this change (starts at 0).
3. **Check loop limit**: if count >= `pipeline.rework_max_iterations`, pause for the human with:
   "Rework limit reached. Sentinel still reports FAIL after N rework iteration(s). Root cause phase: <phase>. Please review verify-report.md and intervene."
4. **Determine rework target**: almost always **BUILD** — the `build.spawns` entry responsible for the failing criterion. CRITICAL issues in different phases ⇒ the **earliest** phase in the DAG.
5. **Request human approval**: present the rework plan (phase, entry to re-spawn, findings, cascade) and wait.
6. **Increment iteration count** and route on `root_cause_phase`:

| Root Cause Phase | Re-run Sub-Agent | Then Cascade Through |
|-----------------|-----------------|---------------------|
| `PLAN` (explore) | Scout (with Sentinel findings) | Advocate -> Planner -> BUILD -> VERIFY |
| `PLAN` (propose) | Advocate (with Sentinel findings) | Planner -> BUILD -> VERIFY |
| `PLAN` (plan) | Planner (with Sentinel findings) | BUILD -> VERIFY |
| `BUILD` | the failing `build.spawns` entry (Builder / on-demand Architect or Designer), with Sentinel findings | VERIFY |

   **Targeted re-spawn**: only the responsible entry, not the whole DAG; the same PR is updated. **Epic-escalation scoping**: a change handed to `.agents/workflows/epic.md` is reworked by the epic executor, scoped to the current `epic-N/`.

7. **Rework input context**: pass verify-report.md (or the CRITICAL details) to the re-run sub-agent with the directive "Rework: address the findings in verify-report.md."
8. **Downstream cascade**: subsequent phases MUST use the updated artifacts.
9. **Re-VERIFY**: PASS or PASS_WITH_WARNINGS ⇒ PR diff-review gate; FAIL ⇒ loop back to step 2.
10. **Recurring issue detection**: the same CRITICAL issue (same phase, same description) recurring after rework halts automated rework; present it with the rework history.
