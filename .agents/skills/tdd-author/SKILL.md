---
name: tdd-author
description: Author, edit, and govern Technical Design Documents with impact scanning, coherence reporting, version bumping, and drift remediation.
metadata:
  owner: Designer
  version: "0.1.0"
---

# TDD Author (Impact Scan → Coherence Report → Edit → Remediate)

## Purpose

Edit Technical Design Documents with impact scanning and drift detection: diff sections, scan downstream artifacts for references, generate coherence reports, apply edits with version bumps, create remediation stubs on drift. Below, `<tdd_docs>` = `project.layout.tdd_docs` and `<epic_briefs>` = `project.layout.epic_briefs`. TDD structure and load path (`<tdd_docs>/index.md` is the sole entry point; prose lives in numbered subfiles): `.agents/protocols/tdd-context-loading.md § "Load Sequence"`. No `<tdd_docs>` folder ⇒ this skill never runs (`.agents/protocols/tdd-context-loading.md § "Activation"`) unless the task creates the tree.

## When to Use This Skill

- The orchestrator spawns the Designer on demand in BUILD — `.agents/templates/workflow-base.md § "On-demand Designer (TDD authoring in BUILD)"` (a `designer` entry in `plan-spec.yaml`'s `build.spawns`).
- A task edits, creates or updates a TDD subfile under `<tdd_docs>`, or creates the tree.

## Section Numbering

- Tree: `<tdd_docs>/index.md` (frontmatter `title`, `status`, `version`, `updated` + the TOC linking every subfile), `<tdd_docs>/changelog.md` (a `## Changelog` table), one folder per top-level section (`<N>-<slug>/`) holding subfiles `<N>.<M>-<slug>.md`.
- Headers are `## N. Title` / `## N.N Title`; the full header text is the section's identifier (epic briefs cite it).
- Numbers are stable: append a new section with the next free number, never renumber or reuse one — renumbering is a BREAKING edit for every citing brief.

## Inputs

TDD subfile path (e.g. `<tdd_docs>/3-architecture/3.2-components.md`) · target sections by `## N. Title` header · change description and rationale · `openspec/config.yaml`.

## Outputs

- Updated TDD subfile (content + version bump + changelog row).
- `openspec/changes/{change-name}/coherence-report.md` — persisted so Sentinel can compare the applied TDD diff against its classification and auto-archive can include it.
- `openspec/changes/{change-name}/tdd-impact-scan.md` — always (1 page; scanned sections, `additive` or `breaking`).
- Remediation stubs `openspec/changes/tdd-drift-{epic-slug}/proposal.md` — only when BREAKING with affected epic briefs (ADDITIVE short-circuits at Step 2).
- **Envelope field `escalation_required: bool`** — `true` when any trigger fires at the end of Step 6: ≥5 affected epic briefs OR ≥2 independent TDD domains OR aggregate scope (TDD diff covering >20 sections OR remediation list exceeding ~100 lines). The orchestrator then hands the change to `.agents/workflows/epic.md` via PLAN's `escalate_to_epic: true` and re-delegates the Designer with `.agents/skills/epic-spawner/SKILL.md` loaded. Omit when no trigger fires.

## Algorithm / Steps

### 1. Parse TDD File

Load `<tdd_docs>/index.md` to locate the subfile, then read it. Extract: YAML frontmatter (if present — frontmatter lives primarily in `index.md`); section headers matching `## N. Title` / `## N.N Title`; for version and changelog read `index.md` and `<tdd_docs>/changelog.md`.

### 2. Impact Scan

```text
FUNCTION impact_scan(tdd_file, proposed_changes):

  # Step 1: Extract modified sections
  current_sections = parse_section_headers(read(tdd_file))
  proposed_sections = parse_section_headers(apply(tdd_file, proposed_changes))

  added_sections = proposed_sections - current_sections
  removed_sections = current_sections - proposed_sections
  modified_sections = sections_with_content_changes(current_sections ∩ proposed_sections)

  # Step 2: Classify change
  IF removed_sections is empty AND modified_sections is empty:
    classification = ADDITIVE
    RETURN { classification, affected_epics: [] }

  classification = BREAKING

  # Step 3: Scan epic briefs for § references
  affected_epics = []
  FOR EACH file IN glob("<epic_briefs>/*.md"):
    dependencies = extract_tdd_dependencies(file)
    FOR EACH dep IN dependencies:
      IF dep.tdd_file == basename(tdd_file):
        IF dep.section_header IN (removed_sections ∪ modified_sections):
          affected_epics.append({
            epic_file: file,
            section: dep.section_header,
            impact: "removed" if dep.section_header IN removed_sections
                    else "modified"
          })

  RETURN { classification, affected_epics }
```

Identifiers per § "Section Numbering"; epic briefs declare dependencies as `- [tdd-filename.md] § N. Title` (format: `.agents/skills/epic-brief-writer/SKILL.md`).

### 3. Fast Path Logic

| Classification | Coherence report | Human gate | Apply edit | Remediation |
|---|---|---|---|---|
| ADDITIVE | skip | skip | yes | skip |
| BREAKING, no affected epics | minimal ("no downstream dependencies found") | yes (low risk) | yes | skip |
| BREAKING, affected epics | full | yes (review affected artifacts) | yes | one stub per affected epic |

### 4. Coherence Report Generation

```markdown
# Coherence Report: {tdd-filename} v{old} → v{new}

**Date:** YYYY-MM-DD
**Classification:** Additive | Breaking

## Modified Sections

| Section | Change Type | Summary |
|---------|------------|---------|
| § 3. Target Architecture | Modified | Added new API endpoint for batch processing |
| § 12. Migration | Removed | Migration strategy no longer needed |

## Affected Epic Briefs

| Epic Brief | Dependent Section | Impact |
|-----------|-------------------|--------|
| <epic_briefs>/epic-{N}-{slug}.md | § 3. Target Architecture | Needs review — API contract changed |
| <epic_briefs>/epic-{M}-{slug}.md | § 12. Migration | Needs rework — section removed |

## Remediation Required

- [ ] tdd-drift-epic-{N}-{slug} — review epic brief against new API contract
- [ ] tdd-drift-epic-{M}-{slug} — epic brief references removed section; needs rewrite or archival

## Recommendation

{1-2 sentence summary of whether to proceed, with risk assessment}
```

### 5. Apply Edit

1. **Modify content** — apply the changes to the target subfile under `<tdd_docs>`.
2. **Bump version** — bump `version` in `<tdd_docs>/index.md`'s frontmatter: `vM.n` → `vM.(n+1)`, `v(M+1).0` on a restructure (status unchanged unless asked); set `updated` to today.
3. **Append changelog** — add a new row to the `## Changelog` table in `<tdd_docs>/changelog.md`:

```markdown
| v{M.n} | YYYY-MM-DD | {change} | {one-line summary} |
```

### 6. Remediation Stub Generation

For each affected epic brief, create `openspec/changes/tdd-drift-{epic-slug}/proposal.md`:

```markdown
# Proposal: TDD Drift Remediation — {epic-slug}

**Change name:** tdd-drift-{epic-slug}
**Date:** YYYY-MM-DD
**Phase:** Propose
**Status:** Draft
**Affected areas:** docs only
**Triggered by:** TDD edit to {tdd-filename} v{old} → v{new}

## Intent

Remediate drift between the updated Technical Design Document and the completed
epic brief <epic_briefs>/{epic-slug}.md.

## Drift Details

- **TDD file:** <tdd_docs>/{tdd-subfile}
- **Modified section:** § {section-header}
- **Epic brief:** <epic_briefs>/{epic-slug}.md
- **Impact:** {description of the drift}

## Scope

### In Scope
- Review the epic brief against the updated TDD section
- Determine if implementation needs updating
- Update epic brief TDD dependencies if section headers changed

### Out of Scope
- Unrelated TDD sections
- Other epic briefs not referencing the modified section
```

## Task Sizing Rules

- One TDD edit per invocation (may span several sections of one file); 5+ affected epic briefs → flag for human review before generating stubs.
