# Project Overview — <YOUR_PROJECT_NAME>

> Template: the Founder fills every `<YOUR_*>` marker at `/flow:init` (`.agents/skills/openspec-init/SKILL.md`). Keep it short and stable; deep detail belongs in the TDD.

<YOUR_SYSTEM_SUMMARY — 1–3 short paragraphs: what the system does and for whom, its main runtime pieces, and how requests or data flow through them.>

## Domains

<YOUR_DOMAINS — the main business/technical domains, one line each; cite the ADR under `project.layout.adr` that records the split, if any.>

## Where the code lives

- **`<YOUR_SOURCE_DIR>/`** — <YOUR_SOURCE_SUMMARY> (`project.layout.source`; add a bullet per further logical area).
- **`<YOUR_TESTS_DIR>/`** — tests (`project.layout.tests`).
- **TDD** (optional) — `project.layout.tdd_docs`; start at its `index.md` and follow the TOC.
- **`docs/`** — ADRs, epic briefs (`project.layout.adr`, `project.layout.epic_briefs`). **`openspec/`** — change/proposal/release ledger and project config.

## Pointers for detail

<YOUR_POINTERS — where architecture, contracts and schemas are documented, and the project's deploy runbook (human-run).>
