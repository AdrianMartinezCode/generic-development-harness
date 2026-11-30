# Release Registry

One row per release run, chronological, on `development`. Appended (Status `planned`, PR Link `release/<id>`) by the Release-Planner in the release artifact PR per `.agents/workflows/release.md`. The next release run flips a `planned` row to `merged-by-human` — PR Link replaced by the promotion PR URL — once that PR is merged and tag `v<Version>` exists, and archives the release folder; the human never edits this file. The Version cell holds the proposed semver.

**Cross-reference:** hotfix runs also advance the version axis; they are recorded in `openspec/hotfixes/registry.md` and never get a row here — read both ledgers before computing the next version.

| Release ID | Date | Version | PR Link | Status |
|------------|------|---------|---------|--------|
