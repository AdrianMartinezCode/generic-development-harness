---
name: implementation-verifier
description: Validate that implementation matches the proposal and plan. Produce verify-report.md with categorized issues and verdict.
metadata:
  owner: Sentinel
  version: "0.1.0"
---
# Implementation Verifier

## Purpose

Verify that the code changes satisfy the proposal's acceptance criteria and the plan, and produce the structured report that gates archival. Read-only — reports issues, never fixes them.

## When to Use This Skill

- Acting as the Sentinel for VERIFY; `/flow:verify` for a named change.

## Inputs

Change name (kebab-case) · `openspec/changes/<change-name>/proposal.md`, `plan.md`, `plan-spec.yaml`, `change-summary.md` · the open PR diff · `openspec/config.yaml` (`rules.verify`). The rubric (completeness, correctness, coherence) is `.agents/roles/sentinel.md § "Cross-Cutting Verification Checks"`.

## Outputs

- `openspec/changes/<change-name>/verify-report.md` — verdict, issue categories, findings.

## Algorithm / Steps

1. **Load config** — `rules.verify`, project layout.
2. **Read all artifacts** — proposal (intent, scope, acceptance criteria), plan (narrative, decisions, paths), plan-spec (`build.spawns`, any on-demand `design.md`).
3. **Identify code changes** — git diff or file reads.
4. **Mechanical checks** — `bash scripts/gates.sh` (`.agents/skills/gates/SKILL.md`): reuse a result whose key matches the head, re-run on a mismatch.
5. **Check completeness** — every plan-spec `build.spawns` entry reflected in the diff; list unaddressed spawns.
6. **Check correctness** — each acceptance criterion in `proposal.md` / `plan-spec.yaml` satisfied; note mismatches.
7. **Check coherence** — each plan decision (and any on-demand `design.md`) followed; note deviations (paths, patterns, skipped rationale).
8. **Check testing** (if tests exist) — criteria covered; note gaps; vacuous checks: `.agents/protocols/field-lessons.md § "Verification"`.
9. **Categorize** — **CRITICAL** (blocks archival: spec not met, design violated, completeness gap, integration failure) · **WARNING** (should fix: non-blocking deviations, missing edge cases, incomplete task coverage) · **SUGGESTION** (style, docs, minor).
10. **Verdict** — **FAIL**: any CRITICAL · **PASS_WITH_WARNINGS**: WARNING(s) only · **PASS**: no CRITICAL, no WARNING.
11. **Root cause (FAIL only)** — annotate each CRITICAL issue with the root-cause phase, confidence, rationale and specific findings per `.agents/roles/sentinel.md § "Rework routing (on FAIL verdict)"`.
12. **Write verify-report.md** in the structure below.
13. **Do NOT fix any issues** — only report.

## Task Sizing Rules

- One report per change, concise but complete (`verify-report.md` ≤ 8192 B by `wc -c`). Missing required artifacts → report BLOCKED, no verdict.

## Example Output Headings

### verify-report.md structure

```markdown
# Verify Report: <change-name>

**Verdict**: PASS | PASS_WITH_WARNINGS | FAIL
**Date**: YYYY-MM-DD

## Summary

- Mechanical checks: `scripts/gates.sh` PASS | FAIL (reused <key> | re-run)
- Build.spawns addressed: Y/N (<n>/<total>)

## Completeness

- [ ] All plan-spec build.spawns reflected in the diff
- Unaddressed spawns: (list or "None")

## Correctness

- Acceptance-criteria coverage: (per-criterion or summary)
- Mismatches: (list or "None")

## Coherence

- Plan decisions followed: (per-decision or summary)
- Deviations: (list or "None")

## CRITICAL Issues

(Block archival. List each with file/line or artifact reference.)

(For each CRITICAL issue when verdict is FAIL, include Root Cause Analysis:)

### CRITICAL Issue: <description>

**Root cause phase**: <build|plan|proposal — enum home: .agents/roles/sentinel.md>
**Confidence**: high | medium | low
**Rationale**: <Why this phase is the root cause>
**Specific findings**: <Which plan decision or acceptance criterion is flawed>

## WARNING Issues

(Should fix. List each.)

## SUGGESTION Issues

(Nice to have. List each.)

## Notes

(Any additional observations or cross-cutting concerns.)
```
