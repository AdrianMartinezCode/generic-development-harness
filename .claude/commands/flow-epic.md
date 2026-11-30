---
description: Per-epic apply→verify loops over pre-planned task specs
argument-hint: <change-name>
---

You invoked `/flow:epic` with arguments: $ARGUMENTS

Per-epic apply→verify loop dispatcher — `.agents/agents.md § "Pipeline — Command Map"` row `/flow:epic`, the epic routing pre-step of `.agents/agents.md § "Routing Decision Tree"`; workflow `.agents/workflows/epic.md` (role sequence, skills and `progress.md` per that file).

`$ARGUMENTS` MUST be a kebab-case change name; if empty, ask the user. The folder MUST contain `INDEX.md` and `epic-N/` task specs — if missing, the work is not yet epic-scale: start from `/flow:new <name>`, where PLAN determines `escalate_to_epic` and hands off to this executor on approval.
