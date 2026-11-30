# Delegation Base — Shell

Preamble: `.agents/contracts/sub-agent-contract.md`; each Agent `prompt` is the read sequence + role/skill/artifact paths + change name. This shell declares the placeholders the dispatcher substitutes.

Every prompt also says: create a file in one call, check or run it in another — a guard cannot inspect a file that does not exist yet.

## Placeholders

- `{role_file}` — repo-root-relative path to the role file.
- `{skill_paths}` — comma-separated skill paths the role declares as core (plus any conditional skills the orchestrator pre-loads).
- `{context_files}` — context files from the role's "Recommended Context" section, filtered to the active change.
- `{change_name}` — kebab-case change identifier.
- `{artifacts}` — repo-root-relative paths to producer artifacts the agent needs.
- `{report_path}` — where the spawned agent writes its long-form output before replying; the **dispatcher** names it (`.agents/contracts/sub-agent-contract.md § "Sub-Agent Result Contract (JSON Envelope)"`).
- `{model}`, `{effort}` — Agent parameters, echoed in the prompt's `Dispatch:` first line: `.agents/protocols/dispatch-profiles.md`.
