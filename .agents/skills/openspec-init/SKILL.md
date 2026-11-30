---
name: openspec-init
description: Apply the template to a project — detect the stack, fill the <YOUR_*> placeholders in openspec/config.yaml and the entry-point files, set framework.mode to applied.
metadata:
  owner: Founder
  version: "0.2.0"
---

# OpenSpec Init

## Purpose

Detect the project's stack, layout and commands into `openspec/config.yaml` — the source every other file reads — and fill the remaining entry-point placeholders.

## When to Use This Skill

- `/flow:init` (Founder): template state per `.agents/agents.md § "Routing Decision Tree"` step 0, a stale `config.yaml`, or a (re)configure request.

## Inputs

Project root (read-only) · `openspec/config.yaml`.

## Outputs

- `openspec/config.yaml`; `openspec/changes/archive/` if missing
- `<YOUR_*>` filled in `.agents/context/project-overview.md` and the H1 of `.agents/agents.md`

## Algorithm / Steps

1. **Detect** (any stack, read-only) — manifests (`package.json`, `pyproject.toml`, `requirements*.txt`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle*`, `*.csproj`, `Gemfile`, `composer.json`), task runners (`Makefile`, `justfile`, `Taskfile.yml`), lint/format configs, CI workflows (commands the project already runs), directory layout, README.
2. **Derive** — `project.name`, `description`, `stack`, `layout.source` / `tests` (add areas as needed), `project.{build,typecheck,test,lint}_command` (existing scripts, targets or CI steps; `""` when the stack has no such step), `conventions.code_style`. Undetectable or ambiguous → ask the human; never invent a command.
3. **Framework mode** — only when `framework.mode: "framework"`: set `"applied"`, keep `framework.version`, drop `framework.name` / `description` / `layout` and the template-state header comment.
4. **Write or merge `config.yaml`** — replace every `<YOUR_*>` and `"your-project-name"`; never overwrite user-customized `rules`, `pipeline` or `conventions`; keep exactly the five `router` keys; re-initialization never overwrites `framework.version`.
5. **Entry points** — fill `<YOUR_*>` in the other Outputs from the written `config.yaml`; a file without `<YOUR_` is skipped. `scripts/gates.sh` reads the config — nothing to edit.
6. **Check** — no `<YOUR_` left; `bash scripts/gates.sh --force` SKIPs a command check only for `""`; a FAIL is the project's own state — report it, never fix it.
7. **Return the envelope** — `artifacts: [{ "name": "config", "path": "openspec/config.yaml" }]`, `next_recommended: ["explore"]`.

## Task Sizing Rules

- Always a single task; never touches source code or any file outside Outputs.
