# Workflow Base — Shell

Home of the harness-only bypass, reused by `.agents/workflows/adaptive.md`; common constraints: `.agents/contracts/workflow-constraints.md`.

---

## Harness-only Bypass

Exempts changes confined to the harness's own surface (`.agents/`, adapters, `openspec/`, `docs/`, TDD meta files) from the default TDD context load and, in VERIFY/auto-archive, from product-PR gating (`.agents/protocols/auto-archive.md`).

### Allowlist + Denylist (glob patterns, repo-root-relative)

Paths are **repo-root-relative** (`.agents/contracts/sub-agent-contract.md § "Path References — OS-Agnostic Convention"`); fnmatch semantics (`*` never crosses `/`; `**` does). TDD globs assume the default `project.layout.tdd_docs`.

```yaml
# Harness allowlist — a path qualifies as harness when it matches ANY pattern.
harness_allowlist:
  - ".agents/**"
  - ".claude/commands/**"
  - ".claude/rules/**"
  - ".claude/skills/**"
  - "openspec/**"
  - "docs/**"
  - "CLAUDE.md"
  - "AGENTS.md"
  - ".gitignore"
  - ".markdownlint.yaml"
  - "README.md"
  - "LICENSE"
  - ".github/**"
  - "technical-design-document/index.md"
  - "technical-design-document/changelog.md"

# Product / TDD-content denylist — a path disqualifies harness when it matches ANY pattern.
harness_denylist:
  - "technical-design-document/*/**"
  - ".claude/settings.json"                       # an edit here MUST NEVER be auto-archivable without the human PR diff-review gate
  - ".claude/settings.local.json"                 # same
  - ".claude/agents/**"
```

### Path-matcher algorithm

```text
FUNCTION is_harness_only(affected_paths):
  # affected_paths: from proposal/plan "Affected Areas"

  disqualifying_paths = []
  unmatched_paths = []

  FOR path IN affected_paths:
    in_denylist = any(fnmatch(path, pat) FOR pat IN harness_denylist)
    in_allowlist = any(fnmatch(path, pat) FOR pat IN harness_allowlist)

    IF in_denylist:
      disqualifying_paths.append(path)
    ELSE IF NOT in_allowlist:
      unmatched_paths.append(path)

  IF disqualifying_paths is not empty:
    RETURN (false, disqualifying_paths)
  IF unmatched_paths is not empty:
    RETURN (false, ["unmatched paths (allowlist needs update): " + unmatched_paths])

  RETURN (true, [])
```

**Symlinks are NOT followed** — the literal Affected-Areas path is matched. **Case-sensitive.** An unmatched path ⇒ `harness_only = false`; when adding a new top-level directory, update the allowlist or denylist explicitly.

### Symmetric reason-tracking (opt-out and opt-in)

Both **opt-out** (force-bypass when auto-detect says product) AND **opt-in** (force-TDD-load when auto-detect says harness) MUST be recorded as a one-sentence `harness_only_override_reason` on a **top-level YAML data key** — never a YAML comment. Two carriers:

| File | Carrier | Validated by |
|------|---------|--------------|
| `openspec/changes/<change>/plan-spec.yaml` | top-level YAML key | `openspec/schemas/plan-spec.schema.yaml` § `properties.harness_only_override_reason` — optional, `type: string`, `minLength: 1` |
| `openspec/changes/<change>/proposal.md` | key in the fenced YAML header block | not schema-validated |

```yaml
harness_only: true                   # auto-detected (no override reason required)
harness_only: true                   # opt-out override
harness_only_override_reason: "Affects only .agents/context/project-overview.md; TDD load not needed."
harness_only: false                  # opt-in override
harness_only_override_reason: "Touches a docs page product agents read; load TDD."
```

When the key is absent, the auto-detect result applies; when present, the override applies AND the reason is logged in `pipeline-metrics.yaml`.

---

## On-demand Designer (TDD authoring in BUILD)

When a change needs TDD authoring, the Planner names a `designer` entry in `plan-spec.yaml`'s `build.spawns` (typically `group: 0`); the orchestrator spawns the Designer **on demand** in BUILD — agent name `designer-tdd-{change-name}`, role `.agents/roles/designer.md`, core skill `.agents/skills/tdd-author/SKILL.md`. It consumes the upstream artifacts the plan names in its `scope` and produces the TDD-impact / coherence output, feeding the Builders per `interaction`. Not spawned when the change is harness-only or when `plan-spec.yaml` names no `designer` entry; epic-scale TDD planning belongs to `.agents/workflows/epic.md` via `escalate_to_epic: true`.

**Worktree placement:** the Designer writes into the canonical `.worktrees/{change-name}` — `.agents/skills/git-lifecycle-manager/SKILL.md § "Step A1: Branch Setup (Worktree)"`.

### TDD-edit decision checkpoint

Single home of the TDD-edit-scheduling decision.

> **Terminology guard:** "TDD" here = the **Technical Design Document** tree (`project.layout.tdd_docs`), NOT test-driven development.

Before finalizing the plan, the Planner MUST decide whether a Technical Design Document edit is needed.

**Trigger.** A TDD edit is **necessary** when the change is **NOT harness-only** (`harness_only: false`) AND **either** (1) an Affected-Areas path matches a **TDD content subfile** (the `harness_denylist` glob `technical-design-document/*/**`; the allowlisted meta files alone do **not** trigger it); **OR** (2) the change alters a contract that a TDD section documents — map the domain to the section via `.agents/protocols/tdd-context-loading.md § "Domain → Section Heuristics"`.

**Positive action — placement.** The Planner MUST add a `role: designer` spawn to `build.spawns`, positioned **before the implementation Builders that consume the TDD content** — any preceding `group` (`group: 0` is valid but NOT mandatory), never **after** them. For trivial design work the Planner MAY instead schedule a dedicated **Builder TDD-edit task**, likewise before the implementation Builders; the `designer` spawn is canonical and SHOULD be preferred.

**Intrinsic version bump.** The `index.md` version bump and the `changelog.md` row are **intrinsic to the `tdd-author` skill** — never scheduled as a separate task.

**Negative-record requirement.** When no TDD edit is needed, the Planner MUST record a one-line *"No TDD edit needed because …"* in `plan.md`.

**Harness-only exemption.** When `harness_only: true`, or no `project.layout.tdd_docs` folder exists (`.agents/protocols/tdd-context-loading.md § "Activation"`), this checkpoint is **skipped entirely** — no designer spawn, no negative-record requirement.
