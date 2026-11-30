Editing the harness: budget in bytes (`wc -c`), never lines; every rule has exactly one home — cite the home by path and heading, never restate it.
- Gate after any harness edit: `bash scripts/check-harness.sh`.
- `CLAUDE.md`, `AGENTS.md` and `.claude/**` are adapters only; homes live under `.agents/**` — `.agents/rules/README.md § "Adapters"`.
- Harness-only bypass + allow/denylist: `.agents/templates/workflow-base.md § "Harness-only Bypass"`.
- Skills: `.agents/skills/skill-creator/SKILL.md`; catalog `.agents/skills/README.md`. Slash commands in `.claude/commands/` stay in sync with `.agents/agents.md § "Pipeline — Command Map"`.
- Change artifacts live in `.worktrees/<change>/openspec/changes/<change>/`, never in the main checkout; `openspec/changes/archive/**` is immutable — `openspec/config.yaml` `rules.archive`.
