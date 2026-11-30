---
name: epic-brief-writer
description: Generate epic briefs from Technical Design Document sections, populating TDD dependencies with § references and validating section header existence.
metadata:
  owner: Designer
  version: "0.1.0"
---

# Epic Brief Writer (TDD Sections → Epic Brief)

## Purpose

Generate an epic brief from a Technical Design Document: extract key design decisions from specified TDD sections, populate the TDD Dependencies list with explicit `§` references, and validate that every referenced section header exists. Below, `<tdd_docs>` = `project.layout.tdd_docs` and `<epic_briefs>` = `project.layout.epic_briefs`. No `<tdd_docs>` folder ⇒ not applicable (`.agents/protocols/tdd-context-loading.md § "Activation"`).

## When to Use This Skill

- When a task involves creating an epic brief from a TDD, scoping an epic from TDD sections, or when explicitly requested.

This skill is standalone — NOT wired into the `epic.md` SDD workflow. It produces epic brief artifacts in `<epic_briefs>`.

## Dependencies

- `<epic_briefs>/TEMPLATE.md` when the project keeps one; otherwise the frontmatter and sections in Step 4.
- `<tdd_docs>/index.md` first, then the relevant section subfile — `.agents/protocols/tdd-context-loading.md § "Load Sequence"`; numbering per `.agents/skills/tdd-author/SKILL.md § "Section Numbering"`.

## Inputs

- TDD section subfile under `<tdd_docs>` (e.g. `<tdd_docs>/3-architecture/3.2-components.md`).
- Target sections (by `## N. Title` header); epic title and summary; `openspec/config.yaml`.

## Outputs

- Epic brief file at `<epic_briefs>/epic-{N}-{slug}.md`; structured JSON envelope.

## Algorithm / Steps

### 1. Read TDD File

Load `<tdd_docs>/index.md` (full TOC with links), then the target subfile(s). Extract: YAML frontmatter from `index.md` (`title`, `status`, `version`); all section headers matching `## N. Title` or `## N.N Title` in the target subfiles; the content of the target sections.

### 2. Validate Section References

For each target section, confirm the header exists. If not, STOP and report: `"Section '§ {header}' not found in {tdd-filename}. Available sections: {list}"`.

### 3. Extract Design Decisions

From each target section: key design decisions and rationale; technical constraints or requirements; dependencies on other sections (cross-references).

### 4. Generate Epic Brief

Populate (from the template when present):

**YAML frontmatter:**

```yaml
---
title: "{Epic Title}"
status: "Draft"
tdd_source: "<tdd_docs>/index.md"
tdd_section_file: "<tdd_docs>/3-architecture/3.2-components.md"  # example: the subfile actually consulted
tdd_version: "{current version from the frontmatter of <tdd_docs>/index.md}"
created: "YYYY-MM-DD"
completed: null
authors: []
---
```

`tdd_section_file` optionally records the subfile consulted; the `§` references in **TDD Dependencies** remain the primary impact-scan mechanism.

**Sections:** **Summary** (1-3 paragraphs); **TDD Dependencies** (bulleted `§` references, format below — scanned by the impact scan of `.agents/templates/workflow-base.md § "On-demand Designer (TDD authoring in BUILD)"`); **Acceptance Criteria** (testable checkbox items); **Out of Scope**; **Technical Notes**; **Outcome** (left empty, filled on completion).

### 5. Set TDD Version

Set `tdd_version` to the TDD's current `version` frontmatter — a point-in-time reference the impact scan uses to detect drift.

### 6. Write File

Write to `<epic_briefs>/epic-{N}-{slug}.md`: `{N}` the next sequential epic number (scan `<epic_briefs>`), `{slug}` a kebab-case slug of the title.

## TDD Dependencies — `§` Reference Format

`§` is the scannable delimiter between the TDD filename and the section header:

```text
- [{tdd-filename.md}] § {Section Header}
```

- Square brackets contain the TDD filename (basename only, no path); `§` separates filename from section header; the header matches the exact text after the `##` marker (e.g., `3. Target Architecture`); one reference per line.

## Validation Rules

- All `§` references MUST point to existing section headers in the referenced TDD.
- `tdd_source` MUST be `<tdd_docs>/index.md`.
- `tdd_version` MUST match the current version of the referenced TDD; `{N}` MUST be unique within `<epic_briefs>`.

## Task Sizing Rules

- One epic brief per invocation; it may reference multiple TDD sections. If the scope spans the entire TDD (8+ sections), suggest splitting into smaller epics.
