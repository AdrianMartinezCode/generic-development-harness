---
name: codebase-explorer
description: Investigate the codebase before committing to a change. Analyze current state, compare approaches, and produce exploration.md when tied to a named change.
metadata:
  owner: Scout
  version: "0.1.0"
---
# Codebase Explorer

## Purpose

Explore the areas a proposed change affects — current state, patterns and conventions, 2–4 candidate approaches — and produce the structured exploration document the Advocate's proposal builds on.

## When to Use This Skill

- The Scout via `/flow:explore <topic>` or `/flow:new <name>`; any change needing codebase understanding or an objective approach comparison before a proposal.

## Inputs

Change name (kebab-case, only when producing `exploration.md`) · the topic / description · `openspec/config.yaml` (layout, stack, conventions) · source code.

## Outputs

- `openspec/changes/<change-name>/exploration.md` — only when a change name is given.
- The JSON envelope.

## Algorithm / Steps

1. **Parse the request** — change name (if any) and topic.
2. **Load project context** — `openspec/config.yaml`.
3. **Identify affected areas** — the knowledge-graph verbs per `.agents/protocols/codebase-memory.md § "Read-side — answering codebase questions"` when configured, else Grep/Glob/Read under `project.layout.*` — then confirm and fill gaps by directory inspection.
4. **Analyze current state** — how similar features are implemented; naming, boundaries, patterns; internal and external dependencies.
5. **Compare approaches** — 2–4 alternatives, each with a brief description, pros, cons, complexity (low/medium/high) and conflicts with existing code or architecture.
6. **Recommend** one approach with brief rationale, or note that the Advocate should decide.
7. **Surface risks and open questions** — blockers, unknowns, clarifications needed.
8. **Write exploration.md** (only with a change name) in the structure below.
9. **Return envelope.**

## Task Sizing Rules

- Single phase, one session; `exploration.md` ≤ 8192 B by `wc -c`; enough to inform the proposal, not exhaustive; a trivial topic (1–2 files, no architectural impact) gets a minimal exploration.

## Example Output Headings

### exploration.md

- **Current State** — affected areas (concrete paths), existing patterns and conventions, dependencies and constraints
- **Approach Comparison** — table: Approach | Pros | Cons | Complexity
- **Recommended Approach** — brief rationale
- **Risks**
- **Open Questions** — items to clarify before the proposal
