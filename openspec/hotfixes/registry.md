# Hotfix Registry

One row per hotfix run, chronological. Appended (Status `pending-human`, Back-sync PR `—`) by the Hotfix-Surgeon at PR-open time per `.agents/workflows/hotfix.md`; the human flips Status to `merged-by-human` after merging with `--merge` (never squash), running any release steps, and applying the tag. The Version cell holds the proposed patch semver.

The **Back-sync PR** cell stays `—` until `/flow:hotfix back-sync <slug>` opens its `development`-targeting PR. An outstanding back-sync means `main` is ahead of `development`; resolve it before the next release.

Hotfix runs advance the same `v*` version axis as releases, so read `openspec/releases/registry.md` too before computing a version. A hotfix never writes a row there.

| Hotfix ID | Date | Slug | Version (proposed) | PR Link | Status | Back-sync PR |
|-----------|------|------|--------------------|---------|--------|--------------|
