# generic-development-harness

A project-agnostic **Spec-Driven Development (SDD) multi-agent harness** for Claude Code (and any agent framework that
reads `AGENTS.md`). Drop it into a repository and every request goes through a delegate-only orchestrator that routes work
to specialised sub-agents, gates it on human approval, and records every change as auditable artifacts under `openspec/`.

Use it as a **GitHub template**: create a repo from it, run `/flow:init`, and start shipping changes.

## How it works

```text
request ─▶ Orchestrator (.agents/agents.md) ── routes, never does phase work
             │
             ├─ /flow:fast ............ Builder ─▶ PR ─▶ [PR gate] ─▶ MERGE
             │
             └─ adaptive pipeline (.agents/workflows/adaptive.md)
                  PLAN    Scout fan-out ─▶ Advocate (proposal.md) ─▶ Planner (plan.md + plan-spec.yaml)
                  ── [approve-plan gate] ──────────────────────────────────────────────  (or escalate to epic)
                  BUILD   Builder(s) in .worktrees/<change>, parallel where independent ─▶ PR to development
                  VERIFY  Sentinel ─▶ verify-report.md   (FAIL ⇒ rework loop)
                  ── [PR diff-review gate] ────────────────────────────────────────────
                  MERGE   gh pr merge --merge ─▶ archive step ─▶ guarded worktree teardown
```

- **Orchestrator** — `.agents/agents.md`: routing decision tree, command map, safety policy, definition of done.
- **Roles** — `.agents/roles/`: Founder, Scout, Advocate, Strategist (Planner), Architect, Designer, Builder, Sentinel,
  Archivist, Misioner (other repos), Hotfix-Surgeon, Release-Planner.
- **Skills** — `.agents/skills/<slug>/SKILL.md`: the playbooks roles execute (proposal writing, planning, task
  execution, verification, git lifecycle, archiving, …).
- **Protocols** — `.agents/protocols/`: dispatch, human gates, rework, reflection, parallel builders, bug fixes,
  auto-archive, git lifecycle, … — each config-gated or content-gated.
- **Contracts** — `.agents/contracts/`: what every agent reads first (`everyone.md`), the sub-agent read sequence and
  JSON result envelope, shared workflow constraints.
- **Artifact store** — `openspec/`: `config.yaml` (project config + pipeline flags), `changes/<change>/` (proposal,
  plan, reports), `changes/archive/` (immutable audit trail), registries for bugs / hotfixes / releases, durable memory.

Every rule has exactly **one home** under `.agents/**`; everything else cites it as `path § "Heading"`.
`CLAUDE.md`, `AGENTS.md` and `.claude/**` are thin adapters only.

## Quick start

1. **Create your repo** from this template (GitHub → *Use this template*), or copy the files into an existing repo:
   `.agents/`, `.claude/`, `.github/workflows/harness.yml`, `openspec/`, `scripts/`, `CLAUDE.md`, `AGENTS.md`,
   `.markdownlint.yaml`, and merge `.gitignore`.
2. **Create the integration branch** — the harness works on `development` and treats `main` as human-only:

   ```bash
   git checkout -b development && git push -u origin development
   ```

3. **Protect the branches** (recommended): on GitHub, require PRs + passing checks on `main` and `development`, and
   disallow force-pushes. The local hooks are a safety net, not a substitute.
4. **Initialise** — open Claude Code in the repo and run:

   ```text
   /flow:init
   ```

   The Founder detects your stack and fills every `<YOUR_*>` placeholder in `openspec/config.yaml`
   (build / typecheck / test / lint commands, layout, code style), `.agents/context/project-overview.md` and the
   `.agents/agents.md` title, then flips `framework.mode` from `"framework"` to `"applied"`. Until then, the router
   sends every request to `/flow:init`.
5. **Work** — describe what you want in plain language, or use a command.

## Commands

| Command | What happens |
|---------|--------------|
| `/flow:init` | Founder bootstraps / refreshes `openspec/config.yaml` from the detected stack |
| `/flow:explore <topic>` | Scout investigates the codebase → `exploration.md` |
| `/flow:new <name>` | PLAN through the proposal (`exploration.md` + `proposal.md`) |
| `/flow:ff <name>` | Fast-forward PLAN to the approve-plan gate (`plan.md` + `plan-spec.yaml`) |
| `/flow:continue` | Run the next step of the in-flight change (an approved PR ⇒ MERGE) |
| `/flow:apply` | BUILD — Builder(s) implement `plan-spec.yaml`'s `build.spawns` |
| `/flow:verify` | VERIFY — Sentinel writes `verify-report.md` |
| `/flow:fast [<name>]` | Small change: one Builder, straight to a PR |
| `/flow:epic <name>` | Execute an epic: per-epic apply → verify loops |
| `/flow:archive` | Archive a merged change into `openspec/changes/archive/` |
| `/flow:release` | Plan a release: artifact PR to `development`, then one `development → main` PR the human merges and tags |
| `/flow:hotfix <description>` | Urgent production fix off `main`, one PR the human merges; `back-sync` PR to `development` |

## Configuration

All project and pipeline settings live in `openspec/config.yaml`; personal overrides (e.g. `environment.gh_command`)
go in the gitignored `openspec/config.local.yaml` (copy `openspec/config.local.example.yaml`).

| Flag (`pipeline.*`) | Default | Effect |
|---------------------|---------|--------|
| `fast_track_enabled` | `true` | Allow the Builder-only fast lane |
| `parallel_tasks` / `max_parallel_builders` | `true` / `3` | Fan out `[independent]` Builders |
| `rework_max_iterations` | `2` | Automatic rework loops after a VERIFY FAIL |
| `reflection_enabled` / `reflection_depth` | `true` / `"full"` | Sub-agent self-review before returning |
| `auto_archive` | `true` | Archive automatically after a clean PASS is merged |
| `feature_validation` | `false` | Extra local test / ad-hoc e2e gate between BUILD and VERIFY |
| `bug_fix_protocol` | `true` | Reproduce-first bug lifecycle + bug registry |

Optional: a Technical Design Document under `project.layout.tdd_docs` (default `technical-design-document/`) — when
the folder exists, planning and building load the relevant sections and the Designer keeps it current.

## Gates and checks

| Script | Purpose |
|--------|---------|
| `bash scripts/gates.sh [--change <name>] [--force]` | Definition-of-done gate: build, typecheck, test, lint (from `project.*_command`), artifact byte caps, harness check. Results cached per tree. |
| `bash scripts/check-harness.sh [--verbose]` | Harness integrity: every cited path and `§ "Heading"` resolves, adapters stay thin, command map ↔ `.claude/commands/`, skill/role catalogs ↔ files, router paths exist, scripts compile, markdownlint (when installed). Run in CI by `.github/workflows/harness.yml`. |
| `scripts/harness/git-guard.py` | PreToolUse hook: blocks force-pushes, pushes/merges/commits to `main`, deleting `main`/`development`, non-`--merge` PR merges, PR approvals. |
| `scripts/harness/dispatch-guard.py` | PreToolUse hook: every sub-agent spawn must set `model` and `effort` (`.agents/protocols/dispatch-profiles.md`). |
| `scripts/archive-teardown.py` | Guarded post-merge cleanup of a change's worktree and branches (dry run by default). |

## Safety model

- Agents edit only inside per-change worktrees (`.worktrees/<change>` off `origin/development`).
- `main` is human-only: release and hotfix PRs into `main` are merged and tagged by a human.
- Agents never approve PRs and never deploy; any deploy steps are listed in the PR body for a human to run.
- Merges into `development` happen only after explicit human approval at the PR diff-review gate, always with `--merge`.
- `.claude/settings.json` denies common destructive / publishing / deploy commands and wires the guard hooks.

## Customising

- **Project skills** (architecture, domain, framework playbooks): add `.agents/skills/<slug>/SKILL.md`, register it in
  `.agents/skills/README.md`; see `.agents/skills/skill-creator/SKILL.md`.
- **Path-scoped rules**: add `.agents/rules/<name>.md`, a row in `.agents/rules/README.md`, and the thin adapter
  `.claude/rules/<name>.md` (`paths:` frontmatter + one pointer).
- **Project context**: short, stable docs under `.agents/context/` (indexed in its `README.md`), injected into
  sub-agents when a request touches that domain.
- **Durable memory**: repo-scoped knowledge in `openspec/memory/`, indexed by `openspec/memory/INDEX.md`.
- After any harness edit, run `bash scripts/check-harness.sh` (`.agents/rules/harness.md`).

## Requirements

`git` (worktrees), [`gh`](https://cli.github.com/) authenticated against your remote, `python3` (3.9+), `bash`, and
Claude Code. Optional: `markdownlint-cli2`, `codebase-memory-mcp` (`.agents/protocols/codebase-memory.md`).
