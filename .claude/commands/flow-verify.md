---
description: Sentinel produces verify-report.md for the named change
argument-hint: [change-name]
---

You invoked `/flow:verify` with arguments: $ARGUMENTS

VERIFY entry point — `.agents/agents.md § "Pipeline — Command Map"` row `/flow:verify`: Sentinel with `implementation-verifier` (`.agents/skills/implementation-verifier/SKILL.md`), producing `verify-report.md` (CRITICAL/WARNING/SUGGESTION per `rules.verify`). The Sentinel reports only — fixes go through rework (`.agents/protocols/rework.md`).

`$ARGUMENTS` is an optional kebab-case change name; if empty, infer from the latest active folder under `openspec/changes/<*>/` (skip `archive/`) and ask the user to disambiguate if several remain.
