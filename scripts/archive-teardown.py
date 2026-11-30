#!/usr/bin/env python3
"""Guarded post-merge teardown of a merged change: per target, its worktree, its local and remote
branch and, when codebase-memory-mcp is on PATH, the knowledge-graph project indexed from it.
Targets: .worktrees/<change>; --with-archive adds .worktrees/archive-<change>; --archive-only is
that alone.

Order: every guard on every target first, then per target (change first) index -> worktree ->
local branch -> remote branch. The index goes first (cheapest to lose); the branch outlives its
worktree so a failed removal leaves the work reachable; the remote, the only off-machine copy,
goes last.

Dry-run is the default. Nothing is removed without --execute, and nothing is removed at all
unless every guard passes. Contract:
.agents/protocols/auto-archive.md § "Post-Merge Teardown Step (guarded)".
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time

EXIT_OK = 0
EXIT_REFUSED = 10
EXIT_PARTIAL = 20
EXIT_USAGE = 2

# Bounded so an unprovable history refuses instead of scanning forever.
MAX_MERGE_WINDOW = 5000
PROTECTED_BRANCHES = {"main", "master", "development", "HEAD"}
CHANGE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


class Reporter:
    def __init__(self, log_path):
        self.log_path = log_path
        self.lines = []
        self.refusals = []
        self.failures = []

    def emit(self, level, code, message):
        line = "TEARDOWN %-10s %-22s %s" % (level, code, message)
        self.lines.append(line)
        print(line, flush=True)
        if level == "REFUSE":
            self.refusals.append({"guard": code, "reason": message})
        if level == "FAIL":
            self.failures.append({"step": code, "reason": message})

    def guard_pass(self, code, message): self.emit("GUARD-PASS", code, message)
    def refuse(self, code, message): self.emit("REFUSE", code, message)
    def info(self, code, message): self.emit("INFO", code, message)
    def would(self, code, message): self.emit("WOULD", code, message)
    def did(self, code, message): self.emit("DONE", code, message)
    def skip(self, code, message): self.emit("SKIP", code, message)
    def fail(self, code, message): self.emit("FAIL", code, message)

    def flush(self, summary):
        payload = "TEARDOWN-SUMMARY " + json.dumps(summary, sort_keys=True)
        print(payload, flush=True)
        if not self.log_path:
            return
        try:
            parent = os.path.dirname(self.log_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(self.log_path, "a") as handle:
                stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
                for line in self.lines:
                    handle.write("%s %s\n" % (stamp, line))
                handle.write("%s %s\n" % (stamp, payload))
        except OSError as exc:
            print("TEARDOWN %-10s %-22s %s" % ("INFO", "log", "log file unwritable: %s" % exc), flush=True)


def sh(args, cwd=None, stdin_text=None):
    proc = subprocess.run(args, cwd=cwd, input=stdin_text, capture_output=True, text=True)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def realpath(path):
    try:
        return os.path.realpath(path)
    except OSError:
        return path


def resolve_main_root(explicit):
    if explicit:
        return realpath(os.path.abspath(explicit))
    rc, out, _ = sh(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"])
    if rc != 0 or not out:
        return None
    common = out.splitlines()[0].strip()
    if common.endswith("/.git"):
        common = common[: -len("/.git")]
    return realpath(common)


def git_common_dir(repo_root):
    rc, out, _ = sh(["git", "-C", repo_root, "rev-parse", "--path-format=absolute", "--git-common-dir"])
    if rc != 0 or not out:
        return None
    return out.splitlines()[0].strip()


def parse_worktree_list(repo_root):
    rc, out, _ = sh(["git", "-C", repo_root, "worktree", "list", "--porcelain"])
    if rc != 0:
        return None
    entries = []
    current = {}
    for line in (raw.rstrip() for raw in out.splitlines()):
        if not line:
            if current:
                entries.append(current)
                current = {}
            continue
        if line.startswith("worktree "):
            current["path"] = line[len("worktree ") :]
        elif line.startswith("branch "):
            current["branch_ref"] = line[len("branch ") :]
        elif line == "detached":
            current["detached"] = True
        elif line.startswith("HEAD "):
            current["head"] = line[len("HEAD ") :]
    if current:
        entries.append(current)
    return entries


def patch_id(diff_text):
    if not diff_text.strip():
        return None
    rc, out, _ = sh(["git", "patch-id", "--stable"], stdin_text=diff_text)
    if rc != 0 or not out:
        return None
    return out.split()[0]


def commit_patch_id(repo_root, sha):
    rc, out, _ = sh(["git", "-C", repo_root, "diff-tree", "-p", "--no-commit-id", sha])
    if rc != 0:
        return None
    return patch_id(out)


def prove_merge(repo_root, branch, base_ref):
    """Return (proven, method, evidence). Ancestry first, then patch-id: a squash or rebase
    merge breaks ancestry, so `git merge-base --is-ancestor` alone under-proves merged work."""
    rc, _, _ = sh(["git", "-C", repo_root, "merge-base", "--is-ancestor", branch, base_ref])
    if rc == 0:
        rc2, tip, _ = sh(["git", "-C", repo_root, "rev-parse", branch])
        return True, "ancestry", {"branch_tip": tip if rc2 == 0 else ""}

    rc, merge_base, _ = sh(["git", "-C", repo_root, "merge-base", branch, base_ref])
    if rc != 0 or not merge_base:
        return False, "none", {"error": "no merge base with %s" % base_ref}

    rc, window_raw, _ = sh(
        ["git", "-C", repo_root, "rev-list", "--no-merges", "%s..%s" % (merge_base, base_ref)]
    )
    if rc != 0:
        return False, "none", {"error": "cannot enumerate %s..%s" % (merge_base, base_ref)}
    window = [s for s in window_raw.splitlines() if s]
    if len(window) > MAX_MERGE_WINDOW:
        return False, "none", {"error": "merge window %d exceeds cap %d" % (len(window), MAX_MERGE_WINDOW)}

    window_ids = {}
    for sha in window:
        pid = commit_patch_id(repo_root, sha)
        if pid:
            window_ids.setdefault(pid, sha)

    rc, cumulative, _ = sh(["git", "-C", repo_root, "diff", merge_base, branch])
    if rc != 0:
        return False, "none", {"error": "cannot diff %s..%s" % (merge_base, branch)}
    cumulative_id = patch_id(cumulative)
    if cumulative_id and cumulative_id in window_ids:
        return True, "patch-id-squash", {
            "merge_base": merge_base,
            "patch_id": cumulative_id,
            "matched_commit": window_ids[cumulative_id],
            "window": len(window),
        }

    rc, own_raw, _ = sh(
        ["git", "-C", repo_root, "rev-list", "--no-merges", "%s..%s" % (merge_base, branch)]
    )
    own = [s for s in own_raw.splitlines() if s] if rc == 0 else []
    if not own:
        return False, "none", {"error": "branch adds no commits over %s yet is not an ancestor" % base_ref}

    matched = []
    for sha in own:
        pid = commit_patch_id(repo_root, sha)
        if not pid or pid not in window_ids:
            return False, "none", {
                "merge_base": merge_base,
                "unmatched_commit": sha,
                "cumulative_patch_id": cumulative_id or "",
                "window": len(window),
            }
        matched.append([sha, window_ids[pid]])
    return True, "patch-id-per-commit", {"merge_base": merge_base, "matched": matched, "window": len(window)}


def list_projects(cbm_cmd, reporter):
    rc, out, err = sh(cbm_cmd + ["cli", "list_projects", "{}"])
    if rc != 0 or not out:
        reporter.info("index.list", "list_projects unavailable (rc=%d): %s" % (rc, err[:200]))
        return None
    try:
        return json.loads(out).get("projects") or []
    except (ValueError, AttributeError) as exc:
        reporter.info("index.list", "list_projects output unparseable: %s" % exc)
        return None


class Run:
    """Per-run state shared by every target: the registry is read once, on first use."""

    def __init__(self, args, repo_root, reporter, summary, multi):
        self.args = args
        self.repo_root = repo_root
        self.reporter = reporter
        self.summary = summary
        self.multi = multi
        self.gh_cmd = args.gh.split()
        self.cbm_cmd = args.cbm.split()
        self.cbm_available = bool(self.cbm_cmd) and shutil.which(self.cbm_cmd[0]) is not None
        self._projects = False

    def projects(self):
        if not self.cbm_available:
            return None
        if self._projects is False:
            self._projects = list_projects(self.cbm_cmd, self.reporter)
        return self._projects


def verify_target(run, name, expect_branch=None):
    """G2-G13 for one target. Returns its act plan, or None after a REFUSE line."""
    reporter, repo_root, args = run.reporter, run.repo_root, run.args
    tag = (lambda code: "%s@%s" % (code, name)) if run.multi else (lambda code: code)
    guards = run.summary["guards"]

    def passed(code, message):
        reporter.guard_pass(tag(code), message)
        guards[tag(code)] = "pass"

    def refuse(code, message):
        reporter.refuse(tag(code), message)
        return None

    worktree_path = realpath(os.path.join(repo_root, ".worktrees", name))
    worktrees_dir = realpath(os.path.join(repo_root, ".worktrees"))
    if worktree_path == repo_root or os.path.dirname(worktree_path) != worktrees_dir:
        return refuse("G2.own-target", "resolved path %s is not directly under %s" % (worktree_path, worktrees_dir))
    passed("G2.own-target", "worktree path resolves to %s" % worktree_path)

    # G13 — removing the caller's own cwd strands it.
    cwd = realpath(os.getcwd())
    if cwd == worktree_path or cwd.startswith(worktree_path + os.sep):
        return refuse("G13.cwd-outside", "cwd %s is inside %s — run from the main checkout root" % (cwd, worktree_path))
    passed("G13.cwd-outside", "cwd %s is outside %s" % (cwd, worktree_path))

    # G3 — git itself must know this worktree, at exactly this path.
    entries = parse_worktree_list(repo_root)
    if entries is None:
        return refuse("G3.registered", "`git worktree list` failed in %s" % repo_root)
    matches = [e for e in entries if realpath(e.get("path", "")) == worktree_path]
    if len(matches) != 1:
        return refuse(
            "G3.registered",
            "expected 1 registered worktree at %s, found %d — nothing removed" % (worktree_path, len(matches)),
        )
    entry = matches[0]
    if realpath(entries[0].get("path", "")) == worktree_path:
        return refuse("G3.registered", "%s is the MAIN checkout — never a teardown target" % worktree_path)
    passed("G3.registered", "git registers exactly one worktree at %s" % worktree_path)

    # G4 — a detached HEAD has no branch and no provable merge.
    branch_ref = entry.get("branch_ref") or ""
    if entry.get("detached") or not branch_ref.startswith("refs/heads/"):
        return refuse(
            "G4.head-is-branch",
            "worktree is at a detached HEAD (%s) — nothing removed" % (entry.get("head") or "?"),
        )
    branch = branch_ref[len("refs/heads/") :]
    passed("G4.head-is-branch", "worktree HEAD is branch %s" % branch)

    # G12 — an archive target is only ever the archive branch of this change.
    if expect_branch is not None:
        if branch != expect_branch:
            return refuse("G12.archive-branch", "branch %s is not %s — nothing removed" % (branch, expect_branch))
        passed("G12.archive-branch", "branch is exactly %s" % expect_branch)

    # G5 — never a protected branch.
    if branch in PROTECTED_BRANCHES:
        return refuse("G5.not-protected", "%s is a protected branch" % branch)
    passed("G5.not-protected", "%s is not a protected branch" % branch)

    # G6 — the PR reports MERGED with a non-null mergedAt; never inferred from names or folders.
    gh_args = run.gh_cmd + ["pr", "list"]
    if args.repo:
        gh_args += ["--repo", args.repo]
    gh_args += ["--head", branch, "--state", "merged", "--limit", "20",
                "--json", "number,state,mergedAt,headRefName,headRefOid,baseRefName,url"]
    rc, out, err = sh(gh_args)
    if rc != 0:
        return refuse("G6.pr-merged", "gh could not answer for %s (rc=%d): %s" % (branch, rc, err[:200]))
    try:
        prs = json.loads(out or "[]")
    except ValueError as exc:
        return refuse("G6.pr-merged", "gh output unparseable: %s" % exc)
    merged = [
        p for p in prs
        if p.get("headRefName") == branch and p.get("state") == "MERGED" and p.get("mergedAt")
    ]
    if not merged:
        return refuse(
            "G6.pr-merged",
            "no MERGED PR with a non-null mergedAt for head %s (%d candidate(s)) — nothing removed" % (branch, len(prs)),
        )
    pr = sorted(merged, key=lambda p: p.get("mergedAt") or "")[-1]
    passed(
        "G6.pr-merged",
        "PR #%s state=MERGED mergedAt=%s base=%s" % (pr.get("number"), pr.get("mergedAt"), pr.get("baseRefName")),
    )

    # G7 — merge proven by ancestry, else patch-id.
    proven, method, evidence = prove_merge(repo_root, branch, args.base)
    if not proven:
        return refuse(
            "G7.merge-proven",
            "content of %s is not present in %s (%s) — nothing removed" % (branch, args.base, json.dumps(evidence)),
        )
    passed("G7.merge-proven", "method=%s %s" % (method, json.dumps(evidence)))

    # G8 — nothing unpushed: the remote head matches, or the local tip is what GitHub merged.
    rc, local_tip, _ = sh(["git", "-C", repo_root, "rev-parse", branch])
    if rc != 0 or not local_tip:
        return refuse("G8.no-unpushed", "cannot resolve local tip of %s" % branch)
    rc_remote, remote_tip, _ = sh(["git", "-C", repo_root, "rev-parse", "--verify", "--quiet", "refs/remotes/origin/%s" % branch])
    remote_exists = rc_remote == 0 and bool(remote_tip)
    head_oid = pr.get("headRefOid") or ""
    if remote_exists and remote_tip == local_tip:
        passed("G8.no-unpushed", "local tip %s == origin/%s" % (local_tip[:12], branch))
    elif head_oid and head_oid == local_tip:
        passed("G8.no-unpushed", "local tip %s == merged PR headRefOid" % local_tip[:12])
    else:
        return refuse(
            "G8.no-unpushed",
            "local tip %s matches neither origin/%s (%s) nor the merged headRefOid (%s) — nothing removed"
            % (local_tip[:12], branch, (remote_tip or "absent")[:12], (head_oid or "unknown")[:12]),
        )

    # G9 — clean worktree, tracked AND untracked; `git worktree remove` (no --force) re-checks it.
    rc, dirty, err = sh(["git", "-C", worktree_path, "status", "--porcelain", "-uall"])
    if rc != 0:
        return refuse("G9.clean", "cannot read worktree status: %s" % err[:200])
    if dirty:
        shown = dirty.splitlines()
        return refuse(
            "G9.clean",
            "worktree has %d uncommitted path(s), first: %s — nothing removed" % (len(shown), "; ".join(shown[:5])),
        )
    passed("G9.clean", "no tracked or untracked changes in %s" % worktree_path)

    # G10 — the index is selected by root_path equality, never by name. Zero matches is fine.
    projects = run.projects()
    target_project = None
    if not run.cbm_available:
        reporter.skip(tag("G10.index"), "codebase-memory-mcp not on PATH — index step skipped")
        guards[tag("G10.index")] = "skipped"
    elif projects is None:
        reporter.info(tag("G10.index"), "registry unreadable — index step skipped")
        guards[tag("G10.index")] = "skipped"
    else:
        candidates = [p for p in projects if realpath(p.get("root_path") or "") == worktree_path]
        if len(candidates) > 1:
            return refuse(
                "G10.index",
                "%d projects claim root_path %s — ambiguous, nothing removed" % (len(candidates), worktree_path),
            )
        if candidates:
            target_project = candidates[0]
            passed("G10.index", "project %r matched by root_path == %s" % (target_project.get("name"), worktree_path))
        else:
            passed("G10.index", "no project registered at %s (not an error)" % worktree_path)

    return {
        "target": name,
        "tag": tag,
        "index": (target_project or {}).get("name"),
        "worktree": worktree_path,
        "branch": branch,
        "remote_branch": ("origin/%s" % branch) if (remote_exists and not args.no_remote) else None,
        "local_tip": local_tip,
        "pr": {"number": pr.get("number"), "mergedAt": pr.get("mergedAt"), "url": pr.get("url")},
        "merge_proof": {"method": method, "evidence": evidence},
    }


def plan_view(plan):
    return {k: plan[k] for k in ("index", "worktree", "branch", "remote_branch")}


def announce(reporter, plan):
    tag = plan["tag"]
    if plan["index"]:
        reporter.would(tag("index"), "delete_project %r (root_path %s)" % (plan["index"], plan["worktree"]))
    else:
        reporter.skip(tag("index"), "no knowledge-graph project to remove for %s" % plan["worktree"])
    reporter.would(tag("worktree"), "git worktree remove %s   (no --force)" % plan["worktree"])
    reporter.would(tag("branch"), "delete local branch %s (tip %s)" % (plan["branch"], plan["local_tip"][:12]))
    if plan["remote_branch"]:
        reporter.would(tag("remote"), "git push origin --delete %s" % plan["branch"])
    else:
        reporter.skip(tag("remote"), "origin/%s already absent or --no-remote" % plan["branch"])


def act_target(run, plan, performed):
    """Index → worktree → local branch → remote branch. Returns False after a FAIL that must stop the run."""
    reporter, repo_root, tag = run.reporter, run.repo_root, plan["tag"]
    branch, method = plan["branch"], plan["merge_proof"]["method"]
    if plan["index"]:
        rc, out, err = sh(run.cbm_cmd + ["cli", "delete_project", json.dumps({"project": plan["index"]})])
        if rc != 0:
            reporter.fail(tag("index"), "delete_project %r failed (rc=%d): %s" % (plan["index"], rc, err[:200]))
            reporter.info(tag("abort"), "index deletion failed — worktree and branch left intact")
            return False
        performed["index"] = plan["index"]
        reporter.did(tag("index"), "deleted knowledge-graph project %r" % plan["index"])
    else:
        performed["index"] = None

    rc, out, err = sh(["git", "-C", repo_root, "worktree", "remove", plan["worktree"]])
    if rc != 0:
        reporter.fail(tag("worktree"), "git worktree remove refused (rc=%d): %s" % (rc, err[:300]))
        reporter.info(tag("abort"), "branch %s left intact; the index was already deleted" % branch)
        return False
    performed["worktree"] = plan["worktree"]
    reporter.did(tag("worktree"), "removed %s" % plan["worktree"])

    rc, out, err = sh(["git", "-C", repo_root, "branch", "-d", branch])
    if rc == 0:
        performed["branch"] = branch
        reporter.did(tag("branch"), "deleted local branch %s (git -d)" % branch)
    elif method.startswith("patch-id"):
        # -d refuses squash/rebase-merged branches; G7 already proved the content landed.
        rc2, _, err2 = sh(["git", "-C", repo_root, "branch", "-D", branch])
        if rc2 == 0:
            performed["branch"] = branch
            reporter.did(tag("branch"), "deleted local branch %s with -D after -d refused (patch-id proof: %s)" % (branch, json.dumps(plan["merge_proof"]["evidence"])))
        else:
            reporter.fail(tag("branch"), "git branch -d and -D both failed: %s / %s" % (err[:150], err2[:150]))
            return False
    else:
        reporter.fail(tag("branch"), "git branch -d refused and the merge proof was %s, not patch-id: %s" % (method, err[:200]))
        return False

    if plan["remote_branch"]:
        rc, out, err = sh(["git", "-C", repo_root, "push", "origin", "--delete", branch])
        if rc == 0:
            performed["remote_branch"] = plan["remote_branch"]
            reporter.did(tag("remote"), "deleted origin/%s" % branch)
        else:
            reporter.fail(tag("remote"), "could not delete origin/%s (rc=%d): %s" % (branch, rc, err[:200]))
    else:
        performed["remote_branch"] = None
    return True


def main(argv):
    parser = argparse.ArgumentParser(
        description="Guarded post-merge teardown of a change's worktree, branches and optional index."
    )
    parser.add_argument("--change", required=True, help="change name (kebab-case); the ONLY target selector")
    targets_group = parser.add_mutually_exclusive_group()
    targets_group.add_argument("--with-archive", action="store_true", help="also tear down .worktrees/archive-<change>")
    targets_group.add_argument("--archive-only", action="store_true", help="tear down only .worktrees/archive-<change>")
    parser.add_argument("--repo-root", default=None, help="main checkout root (default: resolved from git)")
    parser.add_argument("--base", default="origin/development", help="base ref the merge must be proven against")
    parser.add_argument("--execute", action="store_true", help="perform the removals (default: dry run)")
    parser.add_argument("--gh", default=os.environ.get("GH_COMMAND", "gh"), help="gh command (config.environment.gh_command)")
    parser.add_argument("--cbm", default=os.environ.get("CBM_COMMAND", "codebase-memory-mcp"), help="codebase-memory-mcp command (index step skipped if not on PATH)")
    parser.add_argument("--repo", default=None, help="owner/name passed to gh (default: inferred)")
    parser.add_argument("--log", default=None, help="append the run record here (default: $(git rev-parse --git-common-dir)/archive-teardown.log)")
    parser.add_argument("--no-remote", action="store_true", help="never delete the remote branch")
    args = parser.parse_args(argv)

    repo_root = resolve_main_root(args.repo_root)
    common_dir = git_common_dir(repo_root) if repo_root else None
    log_path = args.log or (os.path.join(common_dir, "archive-teardown.log") if common_dir else None)
    reporter = Reporter(log_path)
    summary = {
        "change": args.change,
        "mode": "execute" if args.execute else "dry-run",
        "repo_root": repo_root,
        "status": "refused",
        "guards": {},
        "planned": {},
        "performed": {},
    }

    def finish(status, code):
        summary["status"] = status
        summary["refusals"] = reporter.refusals
        summary["failures"] = reporter.failures
        reporter.flush(summary)
        return code

    reporter.info("mode", "dry-run (no removals); pass --execute to act" if not args.execute else "EXECUTE — removals are live")

    # G1 — the target is derived from the change name alone. No scan, no glob.
    name = args.change
    if not CHANGE_NAME_RE.match(name) or ".." in name or "/" in name or "\\" in name:
        reporter.refuse("G1.change-name", "%r is not a kebab-case change name" % name)
        return finish("refused", EXIT_REFUSED)
    reporter.guard_pass("G1.change-name", "target derived from change name %r only" % name)
    summary["guards"]["G1.change-name"] = "pass"

    if not repo_root or not os.path.isdir(repo_root):
        reporter.refuse("G2.repo-root", "cannot resolve the main checkout root")
        return finish("refused", EXIT_REFUSED)

    # G0 — a stale copy would run stale guards; the fetch also makes G7 judge the current base.
    remote, _, base_branch = args.base.partition("/")
    if remote != "origin" or not base_branch:
        reporter.refuse("G0.script-current", "--base %s is not origin/<branch>" % args.base)
        return finish("refused", EXIT_REFUSED)
    rc, _, err = sh(["git", "-C", repo_root, "fetch", "-q", "origin", base_branch])
    if rc != 0:
        reporter.refuse("G0.script-current", "git fetch origin %s failed: %s" % (base_branch, err[:200]))
        return finish("refused", EXIT_REFUSED)
    script = realpath(os.path.abspath(__file__))
    _, own_blob, _ = sh(["git", "-C", repo_root, "hash-object", "--no-filters", script])
    rc, base_blob, _ = sh(["git", "-C", repo_root, "rev-parse", "--verify", "--quiet", "%s:scripts/archive-teardown.py" % args.base])
    if rc != 0 or not own_blob or own_blob != base_blob:
        reporter.refuse(
            "G0.script-current",
            "%s (blob %s) differs from %s:scripts/archive-teardown.py (%s) — run the current copy"
            % (script, own_blob[:12] or "?", args.base, (base_blob or "absent")[:12]),
        )
        return finish("refused", EXIT_REFUSED)
    reporter.guard_pass("G0.script-current", "%s matches %s after fetch" % (script, args.base))
    summary["guards"]["G0.script-current"] = "pass"

    archive = ("archive-%s" % name, "chore/archive-%s" % name)
    if args.archive_only:
        targets = [archive]
    elif args.with_archive:
        targets = [(name, None), archive]
    else:
        targets = [(name, None)]
    run = Run(args, repo_root, reporter, summary, multi=len(targets) > 1)

    # Every guard on every target before any removal.
    plans = []
    for target, expect_branch in targets:
        plan = verify_target(run, target, expect_branch)
        if plan is None:
            return finish("refused", EXIT_REFUSED)
        plans.append(plan)
    projects = run.projects()
    baseline_names = sorted(p.get("name", "") for p in projects) if projects is not None else None
    summary["registry_before"] = baseline_names
    summary["targets"] = [dict(plan_view(p), target=p["target"]) for p in plans]
    if len(plans) == 1:
        only = plans[0]
        summary.update(
            worktree_path=only["worktree"], branch=only["branch"], pr=only["pr"],
            merge_proof=only["merge_proof"], local_tip=only["local_tip"], planned=plan_view(only),
        )

    for plan in plans:
        announce(reporter, plan)

    if not args.execute:
        reporter.info("dry-run", "all guards passed; nothing was removed")
        return finish("dry-run-ok", EXIT_OK)

    deleted = []
    for i, plan in enumerate(plans):
        performed = summary["performed"] if len(plans) == 1 else summary["performed"].setdefault(plan["target"], {})
        ok = act_target(run, plan, performed)
        if performed.get("index"):
            deleted.append(performed["index"])
        if not ok:
            if plans[i + 1 :]:
                reporter.info("abort", "untouched: %s" % ", ".join(p["worktree"] for p in plans[i + 1 :]))
            return finish("partial", EXIT_PARTIAL)

    # Post-condition: the registry differs by exactly the projects we deleted.
    if baseline_names is not None:
        after = list_projects(run.cbm_cmd, reporter)
        if after is None:
            reporter.fail("registry", "could not re-read the registry to confirm the delta")
            return finish("partial", EXIT_PARTIAL)
        after_names = sorted(p.get("name", "") for p in after)
        expected = sorted(n for n in baseline_names if n not in deleted)
        summary["registry_after"] = after_names
        if after_names != expected:
            reporter.fail(
                "registry",
                "registry delta is not exactly the deleted projects: before=%s after=%s" % (baseline_names, after_names),
            )
            return finish("partial", EXIT_PARTIAL)
        reporter.did("registry", "registry differs by exactly %s" % (", ".join(deleted) or "nothing"))

    return finish("ok", EXIT_OK)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(EXIT_USAGE)
