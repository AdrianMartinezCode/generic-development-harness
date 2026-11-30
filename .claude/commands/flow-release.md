---
description: Plan a development → main release (one approve-release gate, one release PR; the human merges, tags and deploys)
argument-hint: ""
---

You invoked `/flow:release` with arguments: $ARGUMENTS

Standalone, non-adaptive release lifecycle — `.agents/agents.md § "Pipeline — Command Map"` row `/flow:release`; workflow `.agents/workflows/release.md` (`router.release_workflow`); role `.agents/roles/release-planner.md`, skill `.agents/skills/release-planner/SKILL.md`.

This command is argless. Ignore any string passed in `$ARGUMENTS`.

The workflow stops at the **approve-release** gate, then opens **one** PR `development → main`, or ends at "nothing to release". Agents never merge, tag or deploy it — `.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"`.
