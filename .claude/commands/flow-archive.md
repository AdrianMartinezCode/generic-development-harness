---
description: Run the post-merge archive step (move change folder to the archive store)
argument-hint: <change-name>
---

You invoked `/flow:archive` with arguments: $ARGUMENTS

Archival is not an agent phase but the post-merge archive step of `.agents/protocols/auto-archive.md` (`.agents/agents.md § "Pipeline — Command Map"` row `/flow:archive`), which runs the `change-archiver` skill (`.agents/skills/change-archiver/SKILL.md`) as a script — NOT an Agent spawn — after MERGE (`.agents/workflows/adaptive.md § "MERGE"`), moving it to `openspec/changes/archive/<YYYY-MM-DD>-<change-name>/`. You open, merge and tear down the archive PR yourself, post-FAIL too — `.agents/protocols/auto-archive.md § "Archive PR"`.

If `$ARGUMENTS` is empty, list `openspec/changes/<*>/` candidates and ask the user which to archive.

Do NOT spawn an Archivist agent.
