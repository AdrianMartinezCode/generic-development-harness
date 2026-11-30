# Rules (`.agents/rules/`) — path-scoped, cite-only

Each file loads when an agent works on a path matching its globs. It carries one trigger sentence plus reference bullets that cite the rule's home — it restates nothing. The table is the single home of the trigger mapping (a row without globs names the clause that triggers it); any agent framework implements it its own way.

| Rule file | Loads when a touched path matches |
|---|---|
| `harness.md` | (no adapter) the everyone-block clause — `.agents/contracts/everyone.md` |
| `tdd.md` | `technical-design-document/**` |

The `tdd.md` glob is the default `project.layout.tdd_docs`; change both together.

## Adding a project rule

1. Write `.agents/rules/<name>.md`, no frontmatter: one trigger sentence + bullets citing homes (e.g. the project's architecture skill — `.agents/skills/README.md § "Project-specific skills"`).
2. Add its row above, globs backticked and comma-separated (e.g. `` `src/**` ``).
3. Add the adapter `.claude/rules/<name>.md`: frontmatter `paths:` equal to the row's globs, then one line pointing at the home.
4. Run `bash scripts/check-harness.sh`.

## Adapters

`.claude/**` holds only thin Claude Code adapters; every rule's single home is under `.agents/**`. An adapter is frontmatter (a rule's `paths:` from the table above; a skill's `name`, `description`, `paths`, `user-invocable`) plus one pointer — an `@` import line and/or "read `<home>`" — never a copy of a rule sentence. Adapters: `CLAUDE.md` and `AGENTS.md` → `.agents/contracts/everyone.md`; `.claude/rules/<name>.md` (and any `.claude/skills/<slug>/SKILL.md` a project adds) → the same path under `.agents/`; `.claude/commands/*` are prose wrappers over `.agents/agents.md § "Pipeline — Command Map"`. Parity is gated by `bash scripts/check-harness.sh`.
