---
name: change-archiver
description: Archive completed changes to openspec/changes/archive/ with ISO date prefix. Invoked as the post-merge archive step from .agents/protocols/auto-archive.md.
metadata:
  owner: Archivist (post-merge archive step)
  version: "0.2.0"
---
# Change Archiver

## Purpose

Finalize a completed change by moving the change folder to the archive — a permanent audit trail. This skill is the **post-merge archive step** of `.agents/protocols/auto-archive.md`, run by `.agents/workflows/adaptive.md § "MERGE"`. `roles/archivist.md` and this skill are the library/script body, not a standing agent phase.

## When to Use This Skill

- When `.agents/protocols/auto-archive.md` runs the post-merge archive step for a named change, or `/flow:archive` is invoked for it (same step).
- Only after the PR has been merged to `development` and, where VERIFY ran, it passed (no CRITICAL issues).

## Inputs

- Change name (kebab-case); `openspec/config.yaml` (for rules.archive).

### Adaptive-pipeline change inputs

- `openspec/changes/<change-name>/verify-report.md` (MUST read first), `proposal.md`, `plan.md`, `plan-spec.yaml`.

### Epic executor — Per-Epic Archive Inputs (one epic at a time)

- `openspec/changes/<change-name>/epic-N/verify-report.md` (MUST read first), `epic-N/EPIC.md`, `epic-N/EN-T*-*.md`, `epic-N/build-log.md`; `INDEX.md`, `FEATURE_CONTEXT.md` (read-only); `progress.md` (updated).

### Epic executor — Final Archive Inputs (after all epics archived)

- `openspec/changes/<change-name>/progress.md` (MUST read first), `INDEX.md`.

## Outputs

- Archived folder: `openspec/changes/archive/YYYY-MM-DD-<change-name>/`; original `openspec/changes/<change-name>/` removed (contents moved).
- A bug-registry row for a bug fix (Common Steps 4).
- Teardown outcome: the change and archive worktrees, branches and (when configured) knowledge-graph projects reclaimed, or the refusing guard.
- Advisory prompt: version-bump evaluation checklist (non-blocking).

## Algorithm / Steps

### Archive Mode Detection

Most specific first:
1. **Epic executor (per-epic)**: `INDEX.md` + `epic-*/` exist AND the delegation specifies a single `epic-N` → Epic Per-Epic Archive Steps.
2. **Epic executor (final)**: `INDEX.md` + `epic-*/` exist AND all epics show "Archived" in `progress.md` → Epic Final Archive Steps.
3. **Adaptive change**: `plan-spec.yaml` / `proposal.md`, no `INDEX.md` → Adaptive-Change Steps.
4. **Fast lane**: `change.md` only (`.agents/workflows/fast.md`) → Common Steps; no VERIFY ran; runs after MERGE.

---

### Adaptive-Change Steps

1. **Read verify-report.md first**: FAIL or any CRITICAL → STOP, failed status, do NOT archive; PASS / PASS_WITH_WARNINGS → proceed.
2. **Load config**: `openspec/config.yaml` for `rules.archive` and conventions.
3. **Read full change folder**: `proposal.md`, `plan.md`, `plan-spec.yaml`.
4. Continue to **Common Steps**.

---

### Epic Per-Epic Archive Steps (runs once per epic after its PR merges)

Scope: ONLY the single `epic-N/` folder specified. Do NOT read or modify other epic folders.

1. **Read `epic-N/verify-report.md` first**: PASS or PASS_WITH_WARNINGS, no CRITICAL; else STOP, return failed status.
2. **Load config**: `openspec/config.yaml` for `rules.archive` and conventions.
3. **Read `epic-N/EPIC.md`** (goal, task count, scope) and **ALL task files** (`EN-T*-*.md`): every checklist item `[x]`; collect what was implemented.
4. **Read `epic-N/build-log.md`**: key decisions, interfaces, deviations; `INDEX.md` / `FEATURE_CONTEXT.md` read-only for context.
5. **Update `progress.md`**: this epic's Status → "Archived", with the archive date.
6. **Do NOT** move/delete folders or run the version-bump advisory — those happen in the Final Archive step.

---

### Epic Final Archive Steps (runs once after all epics are "Archived")

1. **Read `progress.md` first**: ALL epics "Archived"; else STOP, return failed status.
2. **Load config**: `openspec/config.yaml` for `rules.archive` and conventions.
3. **Read `INDEX.md`**: total epics and tasks for the summary.
4. Continue to **Common Steps**.

---

### Common Steps (after mode-specific validation)

1. **Create archive folder** in the archive worktree (`.agents/protocols/auto-archive.md § "Archive PR"`): `openspec/changes/archive/YYYY-MM-DD-<change-name>/`, today's ISO date.
2. **Move change folder**: entire `openspec/changes/<change-name>/` into it.
3. **Never modify archived content** after move — archive is immutable.
4. **Registry append** — a bug fix under `pipeline.bug_fix_protocol: true`: one `openspec/bugs/registry.md` row **after** the move, per `.agents/protocols/bug-fix.md § "Archivist Step (registry write, after the folder move)"`.
5. **Surface version-bump advisory** (non-blocking; `framework.mode: "framework"` only — MAY be omitted in applied mode): if the archived change affects the `config.yaml` schema, role contracts, skill interfaces, entry-point structure or the slash-command interface, bump `framework.version` in `openspec/config.yaml`. Never block the return envelope on it.
6. **Open and merge the archive PR, then run the teardown** (§ Teardown below) — `.agents/protocols/auto-archive.md § "Archive PR"`.
7. **Return artifacts**: the archive folder path, any registry row, and the teardown's exit code plus its `TEARDOWN-SUMMARY` record.

---

## Teardown — worktree, branch, knowledge-graph project

Normative contract — guards, ordering, refusal semantics: `.agents/protocols/auto-archive.md § "Post-Merge Teardown Step (guarded)"`. This section is the operating procedure only.

**Run the script. Never do this inline.** The archiver MUST NOT issue `git worktree remove`, `git branch -d`/`-D`, `git push origin --delete`, or `delete_project` on its own judgement.

```sh
# From the main checkout root. ALWAYS the dry run first — it removes nothing.
python3 scripts/archive-teardown.py --change <change-name>
# Only if the dry run exited 0:
python3 scripts/archive-teardown.py --change <change-name> --execute
```

Archive path: `python3 .worktrees/archive-<change-name>/scripts/archive-teardown.py` plus `--with-archive`, or `--archive-only` per epic — `.agents/protocols/auto-archive.md § "Archive PR"`. Other flags: `--base`, `--no-remote`, `--repo`, `--gh` (`environment.gh_command`), `--log`.

**Read the exit code, not the prose:**

| Exit | Meaning | What the archiver does |
|---|---|---|
| `0` | every guard passed | dry run: proceed to `--execute`. execute: report what was removed |
| `10` | **REFUSED** — one guard failed, **nothing was removed** | report the guard code and reason to the human; do **not** retry with different flags; do **not** work around it by hand |
| `20` | **PARTIAL** — one step failed mid-run | report exactly which resources were removed and which survive, verbatim from the log |
| `2` | usage error | fix the invocation |

**Epic mode:** each per-epic archive and the **Final Archive** (once) run `--archive-only`; per-epic worktrees (`.worktrees/<change-name>-epic-N`) go through the same script — `.agents/skills/git-lifecycle-manager/SKILL.md § "Epic Executor Addendum"`.

## Task Sizing Rules

- One change per invocation; CRITICAL issues ⇒ do not proceed. The version-bump advisory never blocks.

## Example Output Headings

### Adaptive-change archive summary (for report_path)

- Archive path: `openspec/changes/archive/YYYY-MM-DD-<change-name>/`

### Epic per-epic archive summary (for report_path)

- Epic: epic-N — {title}; tasks completed (count + titles); key decisions and deviations (from build-log); Progress: epic-N marked as "Archived"

### Epic final archive summary (for report_path)

- Epics archived (count); total tasks; Archive path: `openspec/changes/archive/YYYY-MM-DD-<change-name>/`
