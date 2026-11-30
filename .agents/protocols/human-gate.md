# Human Gate Protocol

_Format, options and behaviours of structured human decision points._

## Canonical Gate Format

Every human gate MUST use this blockquote with named options, presented by the orchestrator after a phase produces an artifact needing human review:

```text
> **{Gate prompt question}**
> - **{Option 1}** -- {one-line behaviour description}
> - **{Option 2}** -- {one-line behaviour description}
> - **{Option N}** -- {one-line behaviour description}
```

## Base Options

All gates MUST include at least these three:

- **Approve** -- proceed to the next phase in the workflow
- **Modify** -- update the artifact based on human feedback, re-display the artifact, and repeat this gate
- **Reject** -- stop the workflow; all artifacts remain in `openspec/changes/{change-name}/` for future reference

## Display Convention

Before presenting a gate, display the gated artifact to the human — in full by default; a summary (with the full artifact's path) only when the artifact is too large.

## Gate Placement

The adaptive pipeline has exactly two human gates — **approve-plan** (after PLAN produces `plan.md` + `plan-spec.yaml`) and **PR diff-review** (only the human's own explicit approval in chat approves — agents never submit a GitHub PR review or approval; it starts the MERGE step for that PR alone, `.agents/workflows/adaptive.md § "MERGE"`). Both use the base option set.

## Epic Extensions

The epic executor MAY add options — **additive** only:

- **Skip** -- skip the current epic, proceed to the next
- **Stop** -- pause the pipeline at this point
- **Hold** -- keep the artifact in its current state, defer action
- **Review** -- request additional review before deciding
- **Archive** -- proceed to archive the current epic
- **Close** -- close out the pipeline (final archive gate)
- **Adapt** -- adjust the alignment or plan before proceeding
- **Fix manually** -- the human will address the issue outside the pipeline
- **Proceed** -- continue with the current plan as-is

## Gate Behaviour Table

Per Base Options; epic only: Epic Extensions.

## Human-run Steps

Anything the human must run (deploy per the project's runbook, main-checkout update, manual git step, release merge and tag) is handed over as its exact ready-to-run `! <command>` line (Claude Code runs it in-session), never as prose. Show read-only evidence first (e.g. a dry run or diff); verify read-only after. 🛑 `!` has no TTY: a command that would prompt needs its non-interactive flag.
