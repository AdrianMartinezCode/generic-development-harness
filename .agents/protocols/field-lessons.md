# Field Lessons

On-demand lessons from past runs; homes stay authoritative.

## Verification

- **V1** — A check counts only once it went red with the defect injected; green before and after, or equal output for two inputs, means broken. Compare by name, not digest.
- **V2** — Vacuous passes: AC over a filtered subset; negative scan after a rename; key absence on a fixture that never set it; hard-coded synthetic name; a typecheck of untyped code; guard checked at construction, not use.

## Runtime

- **R4** — Name spawn reports `reports/<id>.md` in the change folder (never `build/`), committed via shell: the Write tool may refuse them. Explore helpers reply in text ≤ 3 KB; replies truncate, so grade from evidence. Contract: `.agents/contracts/sub-agent-contract.md § "Sub-Agent Result Contract (JSON Envelope)"`.
- **R2** — SendMessage reaches a running agent only between tool calls, and resumes a finished one; time-critical rules go in the first brief.
- **R1** — A sub-agent stalls awaiting a backgrounded call; calls auto-background at 180 s, so a sub-agent's waits use `timeout 170`.
- **R3** — `isolation:"worktree"` starts at the main checkout HEAD; brief `git switch -c <scratch> <change-tip>` first.
