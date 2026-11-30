# Agents — Index (`.agents/`)

The harness's **delegate-only orchestrator**, **sub-agent roles**, and **skills** (playbooks) for the Spec-Driven Development (SDD) pipeline.

## Quick Links

- **Orchestrator + routing**: `.agents/agents.md` — routing tree, command map, delegation protocol; protocol inventory: `.agents/agents.md § "Conditional Protocols (config-gated and content-gated)"`
- **Project context**: `.agents/context/README.md`
- **Everyone block** (turn 0 of every agent, imported by `CLAUDE.md` / `AGENTS.md`): `.agents/contracts/everyone.md` · **Path-scoped rules**: `.agents/rules/README.md`
- **Design spec (TDD, optional)**: `project.layout.tdd_docs` (`index.md`)
- **Workflows**: router in `openspec/config.yaml § router`; playbooks under `.agents/workflows/`
- **Sub-agent roles**: `.agents/roles/README.md` · **Skills**: `.agents/skills/README.md`
- **Contracts**: `.agents/contracts/sub-agent-contract.md` (JSON envelope, read sequence, conditional skills); **Templates**: thin shells under `.agents/templates/`
- **Durable memory**: `openspec/memory/INDEX.md` · **SDD artifact store + config**: `openspec/`, `openspec/config.yaml`

## How the Orchestrator Works

`agents.md` is a **delegate-only coordinator**: it applies the Routing Decision Tree and spawns sub-agents via the Agent tool — it NEVER executes phase work itself.

## How to Add a New Sub-Agent Role

1. Start from `.agents/templates/role-base.md`.
2. Keep it focused: purpose, responsibilities, inputs/outputs, guardrails, core skills.
3. New procedures go in skills under `.agents/skills/`, listed in `.agents/skills/README.md`.
4. Register the role in `.agents/roles/README.md`; the `agents.md` Command Map references roles by name.
