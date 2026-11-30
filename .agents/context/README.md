# Context Index

These files are **supplementary reads** — NOT part of the mandatory `.agents/contracts/sub-agent-contract.md § "Standard File Read Sequence"`. The orchestrator injects the relevant file(s) via the `{context_files}` placeholder when a request touches that domain. Authoritative detail (architecture, contracts, schemas): the Technical Design Document when the project keeps one (`project.layout.tdd_docs`, start at its `index.md`).

| File | What it covers |
|------|----------------|
| [project-overview.md](project-overview.md) | The system at a glance: what it is, its domains, where the code lives, pointers for detail. Filled by the Founder at `/flow:init`. |

## Maintenance

Add a row whenever a new context file is created. Keep these files short and stable — deep or fast-moving detail belongs in the TDD or `project.layout.docs`.
