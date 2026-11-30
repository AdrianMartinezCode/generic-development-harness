# Protocol — codebase-memory-mcp Knowledge Graph

> **Optional, content-gated.** Applies only when the `codebase-memory-mcp` MCP server is configured for the
> session (its verbs, e.g. `search_code`, are in your tool list); otherwise this protocol is dormant — use
> Grep/Glob/Read. Installation and registration are operator-initiated; no agent installs or configures the tool.

`codebase-memory-mcp` keeps a persistent code knowledge graph of the repo. **An MCP server, not a slash
skill**; a `cli` subcommand is the scripting fallback. The index is per checkout and never committed.
Applies to the orchestrator and every sub-agent (`.agents/contracts/sub-agent-contract.md § "Knowledge Graph (codebase-memory-mcp)"`).

## Read-side — answering codebase questions

For a codebase question, substitute the fitting verb rather than reaching for grep: `search_code` for
text or a pattern, `search_graph` with `query` (BM25) or `semantic_query` (an array of keywords) for a
concept, `trace_path` for callers and callees, `get_architecture` for shape, `detect_changes` with
`depth: 1` for blast radius, `get_code_snippet` to read one symbol instead of a whole file. **Once you
have run one of those and it came back thin, grep freely**. Prose is the exception: Markdown is indexed as
edgeless `Section` nodes (headings only), so for documents use `search_code` with `file_pattern` or
`search_graph` with `label: "Section"` to locate the heading, then read the file.

**One graph per checkout.** Every checkout — main and every `.worktrees/<change>/` worktree — is its
**own** project, named after its path. Resolve yours once: `list_projects`, pick the entry whose
`root_path` equals your checkout root; none ⇒ `index_repository` with `{"repo_path":"<checkout root>"}`
first. Inspect verbs take `{"project":"<name>"}`; only `index_repository` takes `repo_path`. STDOUT is
data, STDERR is logs (`2>/dev/null`). The `cli` fallback outside an MCP tool call:

```sh
codebase-memory-mcp cli search_code '{"project":"<name>","pattern":"<text>","file_pattern":"*.md","mode":"files","limit":5}' 2>/dev/null
```

Quote `file_path` / `start_line` from the tool output when citing a fact.

| Need | Verb | Required args | Notes and caveats |
|---|---|---|---|
| Text or pattern | `search_code` | `pattern`, `project` | Greps, then ranks hits by the graph. `mode`: `compact` (default) / `full` / `files`; `file_pattern` scopes; `regex` for regex patterns. `limit` **defaults to 10**, **no `offset`** — compare `total_grep_matches` with `total_results`. |
| Keyword discovery | `search_graph` + `query` | `project`, `query` | BM25; camelCase splits into words. **Supplying `query` makes `name_pattern` ignored.** |
| Bridging vocabulary | `search_graph` + `semantic_query` | `project`, `semantic_query` | **`semantic_query` MUST be an ARRAY of keyword strings** (`["send","pubsub","publish"]`), never a single string; results in `semantic_results`, not `results`. |
| Exact / regex name | `search_graph` + `name_pattern` | `project`, `name_pattern` | Combine with `label`, `file_pattern`; `limit` defaults to 200, page with `offset` while `has_more`. |
| Callers and callees | `trace_path` | `project`, `function_name` | `direction: "both"`. |
| One symbol, not a file | `get_code_snippet` | `project`, `qualified_name` | A **read** verb: `search_graph` first for the exact `qualified_name`. |
| Shape, hotspots, clusters | `get_architecture` | `project` | `aspects: ["all"]`. |
| Blast radius | `detect_changes` | `project` | **Always pass `depth: 1`** — the default `2` can exceed the tool-result cap. **`scope` does NOT filter `changed_files`**. Reports the **git** working-tree diff — an untracked file yields zero drift; not an index-freshness oracle. |
| Structural query | `query_graph` | `project`, `query` | openCypher **subset** (`MATCH … RETURN … LIMIT`); `get_graph_schema` lists labels. |
| Refresh the index | `index_repository` | `repo_path` | The **only** verb taking `repo_path`. |
| List projects | `list_projects` | — | Resolves your project name; never hardcode it. |

**The graph is a snapshot** as of the last index that **completed**: edits made since — including anything
written by a shell command — are absent. Before trusting a graph answer about code you just changed, read
the file or re-index (§ "Write-side — keeping the graph current").

## Field metadata you must not trust at face value

Each of these returned **properties** fails silently — cross-check before you quote:

- `base_classes` is truncated on a class with several bases. Remedy: re-derive the bases from its `INHERITS` edges.
- `INHERITS` conflates `extends` with `implements`. Remedy: resolve the base node — `Interface` ⇒ `implements`, `Class` ⇒ `extends`.
- **`Method.is_exported` is `true` for every method** — never a visibility filter; read the declaration.
- **`is_test` can read `false` for classes inside test folders.** Remedy: filter on `file_path`.

## Write-side — keeping the graph current

No hook refreshes the graph; `auto_index` never refreshes a registered project. After modifying code, refresh
your **own** checkout with `index_repository` before relying on the graph again:

```sh
codebase-memory-mcp cli index_repository '{"repo_path":"<abs checkout root>"}'
```

A worktree's project is deleted by the post-merge teardown (`.agents/protocols/auto-archive.md § "Post-Merge Teardown Step (guarded)"`); no agent calls `delete_project` inline.
