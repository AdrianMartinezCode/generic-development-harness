# Bug-Fix Protocol (Investigation → Fix → Verify → Registry)

**Config gate**: `pipeline.bug_fix_protocol`. One protocol for the full bug lifecycle. Loaded by **Scout** (investigation depth), **Builder** (reproduce gates), **Sentinel** (regression tier gate), and **Archivist** (registry write).

## Classification Signal

A change is a bug fix when ANY hold: the change folder name starts with `fix-`/`bug-`; `proposal.md` identifies the intent as fixing incorrect behavior, a regression, or a defect; the orchestrator explicitly routes the request as a bug fix.

---

## Investigation Depth Is Decided Dynamically by PLAN

**There is no fixed tier.** How many files Scout traces, whether Builder reproduces locally or against a dev environment, how broad the regression coverage is — all **computed at runtime by PLAN** (Scout recon + Planner) and encoded in `plan.md` / `plan-spec.yaml`, scaled to the evidence and blast radius. Inputs:

- **Blast radius** (Scout recon): local (single function) → module boundary → cross-module/API → system-wide.
- **Evidence quality**: a *vague* report (no error text, no reproduction steps, no stack trace/log) warrants a **broader** investigation and stronger reproduce discipline.
- **Registry signal**: read `openspec/bugs/registry.md` (graceful degrade if absent); a prior entry touching the same module or file ⇒ **widen** the investigation.

Scout records the depth + rationale in `exploration.md` under a `## Bug Investigation` heading (blast radius, evidence quality, registry hits, chosen depth, one-sentence rationale); the Planner turns it into the BUILD/VERIFY shape.

---

## Pre-Implementation: Reproduce Gate (Builder, before code changes)

Reproduce the bug with the reported steps (or the closest faithful local/dry-run equivalent) **before** writing any fix, and document in `build-log.md` (or working notes):

```markdown
### Pre-Fix Reproduce Gate
- Entry point: <API endpoint / function / handler / test invocation>
- Inputs: <request body, params, env state>
- State prerequisites: <persisted records, files, queue/cache state, config or feature flags>
- Observed failure: <error / symptom / assertion / "could not reproduce">
```

**If reproduction fails:** do NOT implement. Surface the attempted steps and expected vs actual; implementation begins only when reproduction succeeds OR the human explicitly approves proceeding without it.

---

## Scenario Fidelity (Builder, when writing regression tests)

Every regression test MUST satisfy all three: (1) **same entry point** as the reported repro (the API endpoint / handler / public function — not an internal helper); (2) **same input shape** — not a simplified variant that avoids the edge condition; (3) **same state prerequisites** — replicate the upstream state the bug requires (a specific stored record, a partially processed job, a cached value).

---

## Post-Implementation: Reproduce Gate (Builder, after fix + tests pass)

Re-run the **same** scenario and document:

```markdown
### Post-Fix Reproduce Gate
- Entry point / Inputs / State prerequisites: <same as pre-fix>
- Observed outcome: <failure gone | new error | failure still present>
- Verdict: PASS (failure gone) | FAIL (persists or new error)
```

Distinct from the regression suite — it confirms the user's actual reported path is fixed. **FAIL:** stop, do not commit, surface pre/post observations + the diff.

---

## Sentinel Gate (regression-tier verification)

Before issuing a verdict on a bug fix, the Sentinel:

1. **Sizes the regression scope** from the diff (files, modules, API/service boundaries) and documents the rationale in `verify-report.md` under `## Bug-Fix Protocol`.
2. **Confirms regression tests exist** at a scope proportional to blast radius: local/isolated defect → ≥ 1 new unit test; module-boundary → unit **+** ≥ 1 integration test at the boundary; cross-module / API → ≥ 1 integration test over the full interaction path (unit alone does NOT satisfy); system-wide → integration **+** end-to-end test (or an existing one explicitly extended).
3. **Issues CRITICAL** if regression tests are missing or under-scoped — blocks archival until the Builder adds tests:

   ```markdown
   ### CRITICAL — Bug-Fix Regression Tests: <what is missing>
   **Root cause phase**: build · **Confidence**: high
   **Rationale**: Bug-fix protocol requires <what> for this blast radius. Found: <what exists or "none">.
   ```

4. **Adds the section** to `verify-report.md`:

   ```markdown
   ## Bug-Fix Protocol
   **Blast radius / scope rationale**: <1–2 sentences>
   **Regression tests present**: yes | partial | no
   **Test locations**: <paths or "none">
   **Reproduce gate documented**: yes | no
   **Scenario fidelity confirmed**: yes | partial | no
   ```

---

## Archivist Step (registry write, after the folder move)

After a bug-fix change is archived, the Archivist appends one row to `openspec/bugs/registry.md` **after** the folder is moved to archive (never before):

```text
| YYYY-MM-DD | <change-name> | <blast-radius label> | <root cause in one sentence> | <fix in one sentence> | <test file path(s)> |
```

Date = archive date; root cause and fix each one specific sentence. If the registry does not exist, create it with the standard header first.
