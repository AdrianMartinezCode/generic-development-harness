# TDD Context Loading Protocol

## Activation

**Optional.** The Technical Design Document (TDD) lives at `project.layout.tdd_docs`; when that folder does not exist, every TDD step anywhere in the harness is skipped.

Otherwise every adaptive-pipeline PLAN/BUILD sub-agent (Scout, Advocate, Planner, any on-demand Architect/Designer under `.agents/workflows/adaptive.md`) reads the TDD index as step 5 of its Standard File Read Sequence — EXCEPT when the change declares `harness_only: true` in its `proposal.md` / `plan-spec.yaml` header (auto-detected or operator-overridden per `.agents/templates/workflow-base.md § "Harness-only Bypass"`), which suppresses the read for every sub-agent of that change. A Builder loads only the TDD sections its `build.spawns` entry names.

## Exclusion

Non-pipeline work (ad-hoc Q&A) loads the TDD index only when the request touches a domain the TOC covers; skip otherwise — when in doubt, load the index.

---

## Load Sequence

### Step 1 — Always load the TDD index

Read `<project.layout.tdd_docs>/index.md`. Never read section subfiles without first loading the index.

### Step 2 — Pick the sections

Match the change domain against § "Domain → Section Heuristics" and the TOC; pick the 1–3 most relevant sections.

### Step 3 — Load section subfiles

Load only the specific subfile(s) listed in the TOC — never a whole section folder.

### Step 4 — Ground decisions in TDD content

**If TDD content contradicts assumptions, the TDD takes precedence.**

---

## Domain → Section Heuristics

**Advisory, not prescriptive** — the TOC in `<project.layout.tdd_docs>/index.md` is the authoritative section list; verify a section exists before loading. Map the request's domain (the components, interfaces, data and runtime concerns it touches) to the TOC entries whose titles and summaries cover them; prefer the section that owns a mechanism over one that merely mentions it.
