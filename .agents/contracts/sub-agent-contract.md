# Sub-Agent Contract

## Pipeline Optimization Flags — Adaptive-Phase Applicability

Each `pipeline.*` flag's home: `.agents/agents.md § "Conditional Protocols (config-gated and content-gated)"`.

## Orchestrator Anti-Patterns (NEVER DO)

Canonical table: `.agents/agents.md § "Orchestrator Anti-Patterns"`.

## Path References — OS-Agnostic Convention

Every path in any artifact **MUST be relative to the repo root** — never absolute. Write a working directory as `{repo root}` or a relative path within the tree.

## CLI Commands — Platform-Aware

Resolve each platform-variable with the **local-override lookup**: (1) `openspec/config.local.yaml` (gitignored, personal) if it exists and has the key; (2) otherwise `openspec/config.yaml` (shared defaults). Never hardcode a platform-specific path in an artifact.

`{config.environment.gh_command}`: `environment.gh_command`, default `gh`; override off `PATH`.

## Model Selection — Per-Role Override

Home: `.agents/protocols/dispatch-profiles.md`; read it before any spawn.

## Helper Spawns

Home: `.agents/protocols/helper-spawns.md`; read it before spawning a helper.

## Conditional Skills Loading Protocol

Before starting, **always read `.agents/skills/README.md`**: match the request's domain signals against its trigger conditions and load every matching skill alongside your core skills.

## Standard File Read Sequence

Every sub-agent invocation (helpers excepted: § "Helper Spawns") begins with:

1. **Role file**: `.agents/roles/{role}.md`
2. **This contract**: `.agents/contracts/sub-agent-contract.md`
3. **Core skill(s)**: `.agents/skills/{skill}/SKILL.md`
4. **Project config**: `openspec/config.yaml`
5. **TDD context**: per `.agents/protocols/tdd-context-loading.md § "Activation"` — when `harness_only: true` is declared in the change's `proposal.md` / `plan-spec.yaml` header, skip step 5 entirely — then `.agents/protocols/tdd-context-loading.md § "Load Sequence"`.
6. **Context files**: `{context_files}`, read before phase work. Index: `.agents/context/README.md`.

Target-repo mode (a Misioner or its child): steps 4–6 read the brief's rule digest instead — `.agents/roles/misioner.md § "Target-Repo Mode"`; only the orchestrator dispatches a Misioner.

## Verification Run Rule

Before returning code run `bash scripts/gates.sh` (`.agents/skills/gates/SKILL.md`); a FAIL line ⇒ fix it, or return `failed` with the failing lines.

## Knowledge Graph (codebase-memory-mcp)

When the codebase-memory MCP server is configured, apply `.agents/protocols/codebase-memory.md`: read-side for a codebase question, write-side after edits, field metadata before quoting a property. Otherwise use Grep/Glob/Read.

## Delegation Preamble Reference

The standard delegation preamble is `.agents/templates/delegation-base.md`.

## Sub-Agent Result Contract (JSON Envelope)

Every sub-agent returns a structured JSON envelope — **a short receipt, not the deliverable**.

```jsonc
{
  "status": "ok | warning | blocked | failed",
  "executive_summary": "Short decision-grade summary of what was done",
  "report_path": "Path the DISPATCHER named; long-form written there BEFORE this reply",
  "confidence": "high | medium | low",
  "reflection_notes": "Optional: observations from self-review (issues found/corrected, unresolved items)",
  "artifacts": [
    { "name": "<artifact-name>", "path": "<relative path to produced artifact>" }
  ],
  "next_recommended": ["<next phase or action>"],
  "risks": ["Optional: risks, deviations, open questions"]
}
```

### 🛑 The reply is lossy — nothing load-bearing rides only in it

1. **The dispatcher names the path; the sub-agent never chooses it.** It arrives via the `{report_path}` placeholder (`.agents/templates/delegation-base.md § "Placeholders"`); the dispatcher confirms it (`.agents/protocols/multi-agent-dispatch.md § "After Each Agent Returns"`).
2. **Write the long form to `report_path` BEFORE replying.**

### Field Descriptions

- **status**: `ok` done; `warning` caveats; `blocked` needs input; `failed` needs remediation.
- **executive_summary**: 1-2 sentences for the user — what was done + key metrics; must stand alone if `report_path` is never opened.

> **🛑 Single home.** This section is the sole normative statement of the `report_path` obligation; no other file restates it.

## Context Budget

- **Threshold** — 150k tokens used: first `<total_tokens>` reading minus current; no reading ⇒ 50 tool calls.
- **Handoff** — at the threshold write `## Handoff` (done, remaining, files touched, next step) to `report_path`; return `status: "warning"` with `next_recommended: ["respawn"]`.
- **Hygiene** — long output → scratch file, read by `tail`/`grep`; never Read a whole persisted tool result; prose by `grep -n '^#'`, then the section; no re-reads; a script of 20+ lines → a file.
- **Helper** — ingest > ~4 KB, while < ⅓ of the Threshold is used, may go to § "Helper Spawns"; one known file or a pass/fail tail ⇒ inline.
- **Byte cap** — an artifact over its skill's Task Sizing cap is cut before return (narrative first, never decisions or ACs); still over ⇒ `blocked` with the byte count.

## Reflection Protocol

Applied after primary phase work, before the envelope, per `.agents/protocols/reflection.md`; it populates `confidence` and `reflection_notes`.
