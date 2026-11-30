# Everyone — main session, sub-agents, teammates

Each bullet cites its single home and grants nothing independently.

- Edit only inside `.worktrees/<change>` off `origin/development`, never the main checkout — `.agents/skills/git-lifecycle-manager/SKILL.md § "Step A1: Branch Setup (Worktree)"`.
- `main` is human-only except per `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`.
- PRs target `development`; the body per `.agents/protocols/git-lifecycle.md § "PR Body Contents"`.
- Before returning code apply `.agents/contracts/sub-agent-contract.md § "Verification Run Rule"`; format per `conventions.code_style`; comments per `rules.apply`.
- Editing `.agents/**`, `.claude/**`, `CLAUDE.md`, `AGENTS.md`, `openspec/config.yaml` or `openspec/schemas/**`: read `.agents/rules/harness.md` first.
- Write only under the repo root, the session scratchpad or, for a Misioner and its children, the dispatched checkout's `.git` — `.agents/agents.md § "Safety Policy"`.
- Misioner work in another repo: `.agents/roles/misioner.md § "Target-Repo Mode"` lists which bullets here yield to its rule digest.
- Auto-memory under `~/.claude/projects/**/memory/` is read-only for sub-agents and teammates; anything worth keeping rides the envelope's `risks` or `reflection_notes`.
- Every Agent call sets `model` and `effort` — `.agents/protocols/dispatch-profiles.md § "Rubric"`.
- After a hook denial you judge false: report it; you may re-issue a READ-ONLY action in a form the hook fully checks, never a write via another tool or form.
- End every reply, questions included, with the JSON envelope — `.agents/contracts/sub-agent-contract.md § "Sub-Agent Result Contract (JSON Envelope)"`.

## Main session

Read `.agents/agents.md` FIRST and apply its Routing Decision Tree (steps 0–4 and the Branch Hygiene Gate); never do phase work inline. If it fails to load, proceed and say so.

## Sub-agent or teammate

Do not read `.agents/agents.md`. Read `.agents/roles/<role>.md` FIRST (helpers excepted), even for one question — the role the prompt names, else `builder` for code, `scout` for questions, `sentinel` for review — then follow `.agents/contracts/sub-agent-contract.md § "Standard File Read Sequence"`.
