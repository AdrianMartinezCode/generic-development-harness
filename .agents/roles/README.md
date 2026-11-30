# Agent Roles (`.agents/roles/`)

Sub-agent roles are specialized personas delegated by the orchestrator (`.agents/agents.md`). The harness runs a single adaptive pipeline (`.agents/workflows/adaptive.md`: `PLAN → [approve-plan gate] → BUILD → VERIFY → [PR diff-review gate] → MERGE`) with an epic-escalation branch to `.agents/workflows/epic.md`.

## Active Roles (Adaptive Pipeline)

| Role | File | Phase | Purpose |
|------|------|-------|---------|
| **Founder** | `founder.md` | Init | Bootstrap `openspec/` structure and `config.yaml` |
| **Scout** | `scout.md` | PLAN | Dynamic explorer fan-out (count decided at runtime from blast radius / code trees / domains) → `exploration.md` with candidate approaches |
| **Advocate** | `advocate.md` | PLAN | Structured change proposals (`proposal.md`) carrying acceptance criteria |
| **Strategist** | `strategist.md` | PLAN | Elevated to **Planner**: `plan.md` + `plan-spec.yaml` (BUILD DAG) |
| **Architect** | `architect.md` | BUILD (on-demand) | Technical design documents when a BUILD node requires design work; spawned per `plan-spec.yaml` |
| **Designer** | `designer.md` | BUILD (on-demand) | Author and govern Technical Design Documents and epic briefs; spawned per `plan-spec.yaml` |
| **Misioner** | `misioner.md` | BUILD (on-demand) or direct | Surveys or changes ONE named other repo under its rule digest; draft target PRs |
| **Builder** | `builder.md` | BUILD, MERGE | Implement `plan-spec.yaml`'s `build.spawns`; opens the PR to `development`; merges it in MERGE after the human's approval |
| **Sentinel** | `sentinel.md` | VERIFY | Validate implementation quality; `verify-report.md` |
| **Archivist** | `archivist.md` | Archive (post-merge) | Runs as the post-merge archive step of `.agents/protocols/auto-archive.md` (a script, not a spawn) — moves the change folder to the archive |

## Standalone Workflow Roles (non-adaptive)

Dispatched by standalone workflows; never PLAN/BUILD/VERIFY phases.

| Role | File | Lifecycle | Purpose |
|------|------|-----------|---------|
| **Release-Planner** | `release-planner.md` | Release | `/flow:release` (`.agents/workflows/release.md`): `origin/main..origin/development` delta, semver from Conventional Commits, `release-plan.md` + `release-spec.yaml`, one `approve-release` gate, **one** PR `development → main`, a `planned` row in `openspec/releases/registry.md` — the human merges and tags; core skill `release-planner` |
| **Hotfix-Surgeon** | `hotfix-surgeon.md` | Hotfix | `/flow:hotfix <description>` (`.agents/workflows/hotfix.md`): binding scope guard, one read-only grounding pass, `.worktrees/hotfix-<slug>` off `origin/main`, patch-version proposal + `openspec/hotfixes/registry.md` row, one `approve-hotfix` gate, **one** open PR against `main` — the human merges with `--merge` and tags; `/flow:hotfix back-sync <slug>` targets `development`; core skill `hotfix-surgeon` |
