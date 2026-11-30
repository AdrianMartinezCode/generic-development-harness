---
name: proposal-writer
description: Create structured change proposals from exploration or user description. Produces proposal.md with intent, scope, approach, risks, and rollback plan.
metadata:
  owner: Advocate
  version: "0.1.0"
---
# Proposal Writer

## Purpose

Turn exploration or a user description into a structured proposal the Planner (and any on-demand Architect) can consume.

## When to Use This Skill

- The Advocate at the Propose step (`/flow:new`, `/flow:continue`, `/flow:ff`) when `proposal.md` does not exist and exploration or user input is available.

## Inputs

`openspec/changes/<change-name>/exploration.md` (when Scout produced it) · the user description · `openspec/config.yaml` (`rules.proposal`).

## Outputs

- `openspec/changes/<change-name>/proposal.md`
- The JSON envelope.

## Algorithm / Steps

1. **Load inputs** — `exploration.md` (if present), the description, `openspec/config.yaml`.
2. **Apply `rules.proposal`** from `config.yaml`.
3. **Draft the sections** — **Intent** (goal and motivation) · **Scope** (in-scope and out-of-scope bullets) · **Approach** (2–4 paragraphs; the exploration's recommended approach when available) · **Affected Areas** (concrete file paths, grouped by code tree, then harness) · **Risks** (with mitigations) · **Rollback Plan** · **Dependencies** · **Success Criteria** (measurable, testable) · **Acceptance Criteria** (the contract VERIFY checks).
4. **Validate** — rollback plan, success criteria, concrete paths and in/out scope present.
5. **Write `proposal.md`.**
6. **Return envelope** — `next_recommended` `["plan"]`.

## Task Sizing Rules

- Single phase, one session; `proposal.md` ≤ 12288 B by `wc -c`. Missing exploration → infer affected areas from the description and project layout, noting assumptions. Ambiguous change → load `change-request-triage` and add a scope assessment (size/type/risk).

## Example Output Headings

### proposal.md

Intent · Scope (In scope / Out of scope) · Approach · Affected Areas · Risks · Rollback Plan · Dependencies · Success Criteria · Acceptance Criteria
