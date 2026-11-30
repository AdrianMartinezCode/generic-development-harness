# Agent Skills (`.agents/skills/`)

Playbooks at `.agents/skills/<kebab-skill-slug>/SKILL.md`. **Loading:** `.agents/contracts/sub-agent-contract.md § "Conditional Skills Loading Protocol"`.

## Catalog

| Skill (slug) | Path | Owner role | Trigger / notes |
|---|---|---|---|
| `openspec-init` | `.agents/skills/openspec-init/SKILL.md` | Founder | `/flow:init` — bootstrap `openspec/` + `config.yaml` |
| `codebase-explorer` | `.agents/skills/codebase-explorer/SKILL.md` | Scout | PLAN exploration fan-out → `exploration.md` with candidate approaches |
| `proposal-writer` | `.agents/skills/proposal-writer/SKILL.md` | Advocate | PLAN → `proposal.md` with acceptance criteria |
| `combined-planner` | `.agents/skills/combined-planner/SKILL.md` | Strategist (Planner) | PLAN → `plan.md` + `plan-spec.yaml` |
| `task-planner` | `.agents/skills/task-planner/SKILL.md` | Strategist (Planner) | PLAN → phased tasks (a `plan.md` section) |
| `design-writer` | `.agents/skills/design-writer/SKILL.md` | Architect | BUILD (on-demand) → `design.md` |
| `dev-task-executor` | `.agents/skills/dev-task-executor/SKILL.md` | Builder | BUILD → execute `build.spawns` as small diffs and verify |
| `implementation-verifier` | `.agents/skills/implementation-verifier/SKILL.md` | Sentinel | VERIFY → `verify-report.md` |
| `gates` | `.agents/skills/gates/SKILL.md` | Builder, Sentinel | Running build/typecheck/test/lint/artifact-cap/harness gates: `bash scripts/gates.sh` |
| `change-archiver` | `.agents/skills/change-archiver/SKILL.md` | Archivist (post-merge step) | Post-merge archive step from `.agents/protocols/auto-archive.md` |
| `git-lifecycle-manager` | `.agents/skills/git-lifecycle-manager/SKILL.md` | Builder / archive step | Worktree provisioning, BUILD commits + PR, MERGE, post-merge cleanup, release + hotfix PR paths |
| `change-request-triage` | `.agents/skills/change-request-triage/SKILL.md` | Advocate, `combined-planner` | Classify scope (size/type/risk), surface blockers; scope signals for `escalate_to_epic` / fan-out |
| `tdd-author` | `.agents/skills/tdd-author/SKILL.md` | Designer | Editing/creating a TDD subfile under `project.layout.tdd_docs`; TDD change-management / drift |
| `epic-brief-writer` | `.agents/skills/epic-brief-writer/SKILL.md` | Designer | Epic brief from TDD sections; epic-escalation path (with `epic-spawner`) |
| `epic-spawner` | `.agents/skills/epic-spawner/SKILL.md` | Designer | `escalate_to_epic: true` or the epic executor path: epic descriptors under `project.layout.epic_briefs` + `openspec/changes/epic-*/` folders |
| `skill-creator` | `.agents/skills/skill-creator/SKILL.md` | any | Creating or updating skills under `.agents/skills/` |
| `release-planner` | `.agents/skills/release-planner/SKILL.md` | Release-Planner | `/flow:release` (`.agents/workflows/release.md`): plan, `approve-release` gate, **one** PR `development → main` |
| `hotfix-surgeon` | `.agents/skills/hotfix-surgeon/SKILL.md` | Hotfix-Surgeon | `/flow:hotfix <description>` (`.agents/workflows/hotfix.md`): one `approve-hotfix` gate, **one** open PR against `main` |

## Project-specific skills

A project adds its own architecture/domain skills (layering, framework idioms, domain rules) as `.agents/skills/<slug>/SKILL.md` per `.agents/skills/skill-creator/SKILL.md`, plus a Catalog row naming its trigger, plus — optionally — a Claude Code adapter `.claude/skills/<slug>/SKILL.md` (frontmatter + one pointer, `.agents/rules/README.md § "Adapters"`). To load it whenever a path is touched, add a path-scoped rule: `.agents/rules/README.md § "Adding a project rule"`.
