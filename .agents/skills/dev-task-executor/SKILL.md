---
name: dev-task-executor
description: Execute one approved task prompt as a small diff, respecting file allowlists and verification commands.
metadata:
  owner: Builder
  version: "0.1.0"
---

# Dev Task Executor (TASK → diff → verify)

## Purpose

Execute a single approved task — the delegated `build.spawns` entry — as a small, reviewable change set.

## Inputs

The `build.spawns` entry in `openspec/changes/<change-name>/plan-spec.yaml` — its owned AC IDs and `file § heading` pointers, never a whole `proposal.md` or `plan.md` · the exact files the task references.

## Outputs

- A focused code diff touching **only** the files listed in the task prompt.
- Verification results (command outputs / pass-fail) in the PR/review context or chat.
- `openspec/changes/{change-name}/change-summary.md` after all tasks complete (`epic-N/change-summary.md` in epic mode).

## Algorithm / Steps

1. **Read the task prompt fully.**
2. **Extract constraints** — file allowlist, acceptance criteria (testable bullets), verification commands (non-interactive), non-goals.
3. **Gather context** — only the files named as "Context to read first" plus directly adjacent files needed to implement safely (imports/types).
4. **Plan the smallest diff** that satisfies the criteria.
5. **Implement** — incremental, local edits; no unrelated refactors.
6. **Self-review — acceptance criteria**: for each owned AC ID, verify and note briefly how it is met; if one is not, stop and fix or report the gap; vacuous checks: `.agents/protocols/field-lessons.md § "Verification"`.
7. **Self-review — file allowlist**: compare files modified against the declared set; revert or report any extra file (no declared set → limit to files the task references).
8. **Verify** — `.agents/contracts/sub-agent-contract.md § "Verification Run Rule"` (`bash scripts/gates.sh`); capture pass/fail; on failure stop and report with diagnostics before the next task.
9. **Stop conditions** — ambiguous or conflicting requirements → stop and ask specific questions; scope balloons → propose a new task prompt (do not "just do it").
10. **Write `change-summary.md`** once after ALL tasks in the session complete and self-checks pass (`openspec/changes/{change-name}/change-summary.md`, or `epic-N/change-summary.md` per epic alongside `build-log.md`), collecting files modified, deviations, key decisions:

    ```markdown
    # Change Summary: {change-name}

    **Date**: YYYY-MM-DD

    ## What Changed

    {1-3 paragraph summary of the implementation, written in past tense.}

    ## Files Modified

    | File | Action | Description |
    |------|--------|-------------|
    | {path} | {added/modified/removed} | {brief description} |

    ## Deviations from Plan

    {List any deviations from plan.md / proposal.md (adaptive pipeline) or the task
    file (epic). "None" if no deviations.}

    ## Key Decisions

    {Any micro-decisions made during implementation not covered by the plan.
    "None" if no notable decisions.}
    ```

## Task Sizing Rules

- Exactly **one task prompt** at a time.
- Touch **≤ 5 files** unless the prompt explicitly justifies more.
- No "cleanup" outside task scope.

## Example Output Headings

### Execution summary

- Files changed · Acceptance criteria coverage · Verification results · Open questions / follow-ups
