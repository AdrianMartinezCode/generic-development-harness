#!/usr/bin/env python3
"""Git guard, the PreToolUse Bash arm (.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule").

Refuses (exit 2, reason on stderr) a Bash command that would:
  - force-push anywhere (--force, -f, --force-with-lease, --force-if-includes, a `+` refspec);
  - push to, or delete, `main` / `development` (`git push <remote> main`, `HEAD:main`, `:main`, `--delete main`);
  - delete `main` / `development` locally (`git branch -d/-D main`);
  - commit while the checkout the command runs in is on `main`;
  - merge a PR other than with `--merge` (`gh pr merge --squash|--rebase`), with `--admin`, or into `main`;
  - approve a PR (`gh pr review --approve`) — agents never approve.
A malformed payload fails open with a stderr warning; anything else exits 0. This is a safety net, not a sandbox:
pair it with GitHub branch protection on `main` and `development`.
"""
import json
import os
import re
import shlex
import subprocess
import sys

DOC = '.agents/protocols/git-lifecycle.md § "Main Branch — Hard Safety Rule"'
PROTECTED = {"main", "development"}
SEPARATORS = re.compile(r"\s*(?:&&|\|\||;|\||\n)\s*")
FORCE_FLAGS = {"--force", "-f", "--force-with-lease", "--force-if-includes"}


def segments(cmd):
    """Split a shell command into simple-command token lists (best effort; quotes respected per segment)."""
    out = []
    for seg in SEPARATORS.split(cmd):
        seg = seg.strip()
        if not seg:
            continue
        try:
            toks = shlex.split(seg, comments=True)
        except ValueError:
            toks = seg.split()
        while toks and re.match(r"^\w+=", toks[0]):  # leading VAR=value assignments
            toks = toks[1:]
        if toks:
            out.append(toks)
    return out


def git_args(toks):
    """Return (cwd_override, args after `git` and its global options) or None when not a git call."""
    if not toks or os.path.basename(toks[0]) != "git":
        return None
    i, cwd = 1, None
    while i < len(toks) and toks[i].startswith("-"):
        if toks[i] == "-C" and i + 1 < len(toks):
            cwd = toks[i + 1]
            i += 2
            continue
        if toks[i] == "-c" and i + 1 < len(toks):
            i += 2
            continue
        i += 1
    return cwd, toks[i:]


def ref_name(spec):
    spec = spec.lstrip("+")
    dst = spec.split(":", 1)[1] if ":" in spec else spec
    return re.sub(r"^refs/heads/", "", dst)


def current_branch(cwd):
    try:
        r = subprocess.run(["git", "-C", cwd, "symbolic-ref", "--short", "-q", "HEAD"],
                           capture_output=True, text=True, timeout=5)
        return r.stdout.strip()
    except Exception:
        return ""


def pr_base(pr, cwd):
    gh = os.environ.get("GH_COMMAND", "gh").split()
    try:
        r = subprocess.run(gh + ["pr", "view", pr, "--json", "baseRefName", "-q", ".baseRefName"],
                           capture_output=True, text=True, timeout=15, cwd=cwd)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def check_git(args, cwd):
    if not args:
        return None
    sub, rest = args[0], args[1:]
    if sub == "push":
        if FORCE_FLAGS & set(rest) or any(a.startswith("--force") for a in rest):
            return "force-push is never allowed"
        positional = [a for a in rest if not a.startswith("-")]
        if any(p.startswith("+") for p in positional[1:]):
            return "a `+` refspec is a force-push"
        deleting = "--delete" in rest or "-d" in rest
        for spec in positional[1:]:
            name = ref_name(spec)
            if name == "HEAD":
                name = current_branch(cwd)
            if spec.startswith(":") or deleting:
                if name in PROTECTED:
                    return f"deleting `{name}` is human-only"
            elif name == "main":
                return "pushing to `main` is human-only — main changes land via human-merged release/hotfix PRs"
        if len(positional) <= 1 and current_branch(cwd) == "main":
            return "pushing from a checkout on `main` is human-only"
    elif sub == "branch":
        if any(a in ("-d", "-D", "--delete") for a in rest) and PROTECTED & set(rest):
            return "deleting `main` / `development` is human-only"
    elif sub == "commit":
        if current_branch(cwd) == "main":
            return "committing on `main` is human-only — work in `.worktrees/<change>` off `origin/development`"
    return None


def check_gh(toks, cwd):
    if len(toks) < 3 or os.path.basename(toks[0]) != "gh" or toks[1] != "pr":
        return None
    verb, rest = toks[2], toks[3:]
    if verb == "review" and ("--approve" in rest or "-a" in rest):
        return "agents never approve a PR — approval is the human's"
    if verb == "merge":
        if "--squash" in rest or "-s" in rest or "--rebase" in rest or "-r" in rest:
            return "PRs merge with `--merge` only (never squash or rebase)"
        if "--admin" in rest:
            return "`--admin` bypasses branch protection"
        if "--merge" not in rest and "-m" not in rest:
            return "pass `--merge` explicitly"
        pr = next((a for a in rest if not a.startswith("-")), "")
        if pr and pr_base(pr, cwd) == "main":
            return "merging into `main` is human-only"
    return None


def verdict(cmd, cwd):
    for toks in segments(cmd):
        g = git_args(toks)
        if g is not None:
            gcwd = g[0] if g[0] and os.path.isabs(g[0]) else os.path.join(cwd, g[0]) if g[0] else cwd
            reason = check_git(g[1], gcwd)
        else:
            reason = check_gh(toks, cwd)
        if reason:
            return reason
    return None


def main():
    try:
        d = json.load(sys.stdin)
    except ValueError:
        d = None
    if not isinstance(d, dict):
        print(f"git-guard: malformed hook payload; not enforcing — {DOC}", file=sys.stderr)
        return 0
    if d.get("tool_name") not in (None, "Bash"):
        return 0
    cmd = str((d.get("tool_input") or {}).get("command") or "")
    cwd = d.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    reason = verdict(cmd, cwd)
    if reason:
        print(f"BLOCKED by git guard: {reason} — {DOC}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
