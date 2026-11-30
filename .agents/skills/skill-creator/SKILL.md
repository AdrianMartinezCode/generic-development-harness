---
name: skill-creator
description: Guide for creating, evaluating, and maintaining domain-knowledge skills for the multi-agent workflow. Covers the full lifecycle — research, authoring, eval, and index registration. Use this skill when creating a new skill, improving an existing one, or building evals for a skill.
---

# Skill Creator

A skill is a structured reference document agents load as context — not a chatbot prompt. The target code area (`project.layout.*`) determines conventions, gates and examples: check which area the skill is for before writing.

## Skill Lifecycle

| Step | Do |
|---|---|
| 1. Research | Official docs and API references for everything covered; existing code in the target area; 3–5 real usage patterns per concept (basic, configured, advanced); pitfalls from issues/troubleshooting docs; conventions of existing `.agents/skills/`. |
| 2. Author | `.agents/skills/{skill-name}/SKILL.md` in the format below. |
| 3. Evaluate | 3–5 concrete scenarios verifying correct output (Evaluation). |
| 4. Register | `.agents/skills/README.md` — index table row + trigger conditions. |
| 5. Adapter (optional) | For a skill Claude Code should auto-load: `.claude/skills/{skill-name}/SKILL.md` — the same frontmatter plus one line pointing at `.agents/skills/{skill-name}/SKILL.md`, nothing else (`bash scripts/check-harness.sh` checks adapters stay thin). |

## Skill File Format

```text
.agents/skills/{skill-name}/
├── SKILL.md              # Main skill document (target < 5,000 tokens)
└── references/           # Optional deep-dive material
    └── advanced.md       # For patterns too detailed for the main file
```

### YAML Frontmatter

```yaml
---
name: {skill-name}
description: Domain knowledge for {topic} — {comprehensive comma-separated list of all covered concepts}. Use this skill when {trigger phrases matching how users naturally describe requests}.
---
```

`description` is the advertisement (~100 tokens): list every concept and pattern covered, include natural-language trigger phrases, be specific enough to avoid false matches.

### Body shapes (two, by kind)

| Kind | Sections, in order |
|---|---|
| Pipeline skill (role-loaded; `metadata.owner`) | `## Purpose` · `## When to Use This Skill` · `## Inputs` · `## Outputs` · `## Algorithm / Steps` · `## Task Sizing Rules` · `## Example Output Headings` |
| Domain-knowledge skill (conditional, e.g. an architecture or framework skill) | `# {Topic}` · `## {Concept} (Basic)` — when/why + minimal example · `## {Concept} (Configured)` — production settings · `## {Advanced Pattern}` · `## Integration with Existing Code` · `## Naming Conventions (follow project standard)` · `## Common Pitfalls` (**bold summary** — explanation with the "why") |

Integration section: how the pattern plugs into the project's shared modules, entry points and naming; cost or performance numbers where they matter.

## Authoring Principles

Show, don't tell (complete, copy-pasteable code in `conventions.code_style.language` per concept) · explain the why (a rule plus its reason beats the bare rule) · prescriptive, not encyclopedic (only patterns this project uses) · progressive disclosure (`SKILL.md` under 5,000 tokens; advanced material in `references/advanced.md`, linked) · match existing style (read the target area first) · grounded in official docs (never guess a signature) · composable (reference other skills, don't duplicate).

## Updating the Catalog

Add to `.agents/skills/README.md` a catalog table row for `{skill-name}` (slug, path `.agents/skills/{skill-name}/SKILL.md`, owner role, trigger / notes).

## Evaluation

Scenarios live in `.agents/skills/{skill-name}-evals/scenarios/{01-basic,02-configured,03-edge-case}.md` + `README.md`. Each scenario: `## User Request` (natural phrasing) · `## Expected Behavior` (skill loaded, files created/modified, key patterns) · `## Acceptance Criteria` (`bash scripts/gates.sh` passes, conventions followed). Run from a clean branch, check each criterion, record pass/fail, repeat ≥ 3 times for reliability.

## Quality Checklist

- [ ] YAML frontmatter has `name` and `description`
- [ ] Description lists all covered concepts and natural trigger phrases
- [ ] Main SKILL.md is under 5,000 tokens
- [ ] Every concept has at least one complete code example
- [ ] Code examples use correct types and library APIs
- [ ] Examples match project conventions (naming, patterns, imports)
- [ ] Common pitfalls section covers known gotchas with explanations
- [ ] Integration section explains how pattern fits with existing code
- [ ] Advanced material is in `references/` with links from main file
- [ ] Catalog (`.agents/skills/README.md`) updated with trigger conditions
- [ ] At least 3 eval scenarios written
- [ ] Evals pass `bash scripts/gates.sh`
