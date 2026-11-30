---
name: design-writer
description: Create technical design documents from proposal. Produces design.md with architecture decisions, data flow, file changes, and interfaces.
metadata:
  owner: Architect
  version: "0.1.0"
---
# Design Writer

## Purpose

Turn the proposal into a concrete technical design: read the codebase, decide architecture with rationale and alternatives, define data flow, interfaces, file changes, testing strategy and rollout. The design guides the Builders.

## When to Use This Skill

- The Architect, spawned **on demand in BUILD** by a `plan-spec.yaml` `build.spawns` entry, when `design.md` is missing or incomplete.

## Inputs

`openspec/changes/<change-name>/proposal.md` · the source code in the affected areas · `openspec/config.yaml` (`rules.design`, `conventions.code_style`).

## Outputs

- `openspec/changes/<change-name>/design.md`
- The JSON envelope.

## Algorithm / Steps

1. **Load the proposal** — intent, scope, approach, affected areas.
2. **Read the codebase** — existing patterns, naming, structure in the affected areas.
3. **Apply `rules.design`** from `config.yaml`.
4. **Draft the sections** — **Technical Approach** (2–4 paragraphs) · **Architecture Decisions** (per decision: description, rationale, alternatives considered, choice) · **Data Flow** (ASCII or mermaid diagrams) · **File Changes Table** (`| Path | Action (add/modify/remove) | Purpose |`) · **Interfaces/Contracts** (signatures, types, module boundaries — not implementation) · **Testing Strategy** (unit / integration / E2E; what to mock) · **Migration/Rollout Plan** (phasing, flags, compatibility) · **Open Questions**.
5. **Validate** — every decision has rationale and alternatives; every path is concrete.
6. **Write `design.md`.**
7. **Return envelope** — `next_recommended` `["build"]`.

## Task Sizing Rules

- Single phase, one session; `design.md` ≤ 12288 B by `wc -c`. Follow existing project patterns (`conventions.code_style`) unless the change addresses them; a small change (1–3 files) gets a lightweight design.

## Example Output Headings

### design.md

Technical Approach · Architecture Decisions (Decision N: rationale, alternatives, choice) · Data Flow · File Changes Table · Interfaces/Contracts · Testing Strategy · Migration/Rollout Plan · Open Questions
