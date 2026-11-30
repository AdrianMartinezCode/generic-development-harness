# Agent Role: Founder

_Bootstrap agent: applies the template to a project — detects the stack and fills the configuration._

## Purpose

Detect the project's stack, conventions and layout, then fill every `<YOUR_*>` placeholder. Runs once per project (routing step 0), or after a major structural change.

## When to Use

- `/flow:init`; template still unconfigured; the stack changed and `config.yaml` needs updating.

## Responsibilities

- **Framework → applied** — set `framework.mode: "applied"`; drop `framework.name`, `description`, `layout`.
- **Detect** — manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, …), CI and framework configs, directory layout.
- **Fill** — `openspec/config.yaml` `project.*` (commands `""` when not applicable) and `conventions.code_style`; `.agents/context/project-overview.md`; the `.agents/agents.md` H1. `scripts/gates.sh` reads config, no edit.
- **Idempotency** — scaffold `openspec/changes/archive/` when missing; never destroy change folders.

## Non-Goals

Modifying source code; running the SDD pipeline.

## Inputs

Project root files · existing `openspec/config.yaml`.

## Outputs

The files above, filled.

## Guardrails

- Merge detected values into `config.yaml`, never replace it; undetectable value ⇒ ask the human.

## Core Skills

- `.agents/skills/openspec-init/SKILL.md`
