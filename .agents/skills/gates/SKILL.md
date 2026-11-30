---
name: gates
description: Run the repo gates with scripts/gates.sh and read their result.
metadata:
  owner: Builder, Sentinel
---

# Gates

## Purpose

One command for every mechanical gate.

## When to Use This Skill

Before returning code (Builder) and in VERIFY (Sentinel).

## Inputs

`[--change <name>] [--force]`.

## Outputs

One `PASS|FAIL|SKIP <check>` line per check — build, typecheck, test, lint (`project.*_command`), artifact-caps, harness; exit non-zero on any FAIL.

## Algorithm / Steps

1. `bash scripts/gates.sh`; `--change` limits artifact-caps to that change folder.
2. An empty or `<YOUR_` command prints SKIP, never PASS.
3. Results are cached per tree under `$(git rev-parse --absolute-git-dir)/gates`: a reuse prints `(reused <key>)`; `--force` re-runs.
4. Open a FAIL's log.

## Task Sizing Rules

Blind spot: gitignored paths (dependencies, caches) are not in the key — `--force` after changing them.

## Example Output Headings

`PASS build` · `SKIP lint` · `FAIL artifact-caps <file> <bytes> B > <cap> B`
