---
description: Open a small, urgent production fix as one PR against main (one human gate; humans merge, deploy, and tag)
argument-hint: "<description of the urgent fix>"
---

You invoked `/flow:hotfix` with arguments: $ARGUMENTS

Standalone, non-adaptive hotfix lifecycle — `.agents/agents.md § "Pipeline — Command Map"` row `/flow:hotfix`; workflow `.agents/workflows/hotfix.md` (`router.hotfix_workflow`); role `.agents/roles/hotfix-surgeon.md`, skill `.agents/skills/hotfix-surgeon/SKILL.md`; the `main`-targeting exception is `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"` and the git steps are `.agents/skills/git-lifecycle-manager/SKILL.md § "Hotfix-PR Path"`.

`$ARGUMENTS` is the free-text description of the urgent production fix. The reserved form **`back-sync <slug>`** invokes Phase 5 instead — a **second, separate invocation** after the human merged the hotfix to `main`.

The binding scope guard, its hard-decline conditions and size ceiling, the single **approve-hotfix** gate and the outputs are the workflow's; the agent's only `main`-targeting action is `gh pr create --base main --head hotfix/<slug>` and it MUST NEVER merge, push, force-push, `gh pr merge`, tag, or deploy — humans do.
