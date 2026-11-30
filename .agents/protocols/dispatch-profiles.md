# Dispatch Profiles

**Config gate**: Always active. The single home of every spawned agent's model, effort, prompt-cache TTL and compaction window; cite it, never restate a value.

## Rubric

Before EVERY Agent call (orchestrator, sub-agent, Misioner, teammate, named or not) read the task, never the role, and set `model` and `effort` as parameters — this rubric is the instruction the Agent tool's `effort` text asks for.

- **Effort** — first line that holds: `max` irreversible or high-impact decision (prod infra, auth/IAM, data migration/deletion, security, money, long-lived architecture) · `xhigh` cross-cutting (several modules or code areas), weakly verified (no test/CI covers it), or judging a risky change · `high` implementation, design or review with a clear spec and CI cover · `medium` read-only exploration, scripted runs, waits, probes · `low` fully specified, mechanical, reversible. Contract authors and graders lean high.
- **Model** — `opus` at `high`+, `sonnet` below, `haiku` for single lookups and helper ingests.
- **Type** — read-only spawns (helpers, Scout's explorers, hotfix grounding explorers) `Explore`; all others `general-purpose`.
- **Who** — the Planner sets each `build.spawns` entry, the orchestrator passes it; any other spawn, the spawning agent.
- **Brief** — first line `Dispatch: <model>/<effort> — <signals>`; model/effort appear nowhere else in prose; the post-phase metrics step records them.
- **Respawn** after a quality failure (rework, failed self-check): one step up; `max` still needs its signal.

Examples: Advocate swapping hard-coded values for config ⇒ `sonnet/low — mechanical, reversible, CI-covered` · Advocate deciding a production auth model ⇒ `opus/max — irreversible, prod infra, auth/IAM` · Builder, spec'd single-module change ⇒ `opus/high`; respawned after a CRITICAL ⇒ `opus/xhigh` · Sentinel on a docs-only diff ⇒ `sonnet/medium` · helper reading a CI log ⇒ `haiku/low`, `Explore`.

Enforcement: the PreToolUse `Agent` guard (`scripts/harness/dispatch-guard.py`) refuses a call missing `model` or `effort`, every `fork` (it ignores both and inherits the parent's tier), and a `max` whose prompt does not open with the `Dispatch:` line; `claude-code-guide` and `statusline-setup` pass. On a refusal, re-issue the same call with both set (a `fork` under its Type, a `max` with the line) — compliance, not a hook workaround. The git-lifecycle skill spawns for Steps A1 and H0–H3 only; its other steps run inside their caller. The rubric changes only through a change proposal.

## TTL and waits

- No per-call TTL exists and the prompt cache lives five minutes, so no tool call — background waits count — blocks longer than 240 s on a wait or poll (CI watch, sleep loop): chunk it and re-issue.
- Forms: `timeout 230 gh pr checks <PR> --watch` and `timeout 230 gh run watch <id> --exit-status`, re-issued on exit 124.
- Compaction: one global `CLAUDE_CODE_AUTO_COMPACT_WINDOW` in `.claude/settings.json` `env`, main session included; `.agents/contracts/sub-agent-contract.md § "Context Budget"` and the Planner's split stay the primary cap.
