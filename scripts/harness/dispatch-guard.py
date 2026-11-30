#!/usr/bin/env python3
"""Dispatch guard, the PreToolUse Agent arm (.agents/protocols/dispatch-profiles.md § "Rubric"). Refuses (exit 2,
reason on stderr) a `fork`, a call missing `model` or `effort`, and `effort: max` without the `Dispatch:` first line;
a malformed payload fails open with a stderr warning; else exit 0. Values are never checked."""
import json
import re
import sys

DOC = '.agents/protocols/dispatch-profiles.md § "Rubric"'
PASS_THROUGH = {"claude-code-guide", "statusline-setup"}
MAX_LINE = re.compile(r"Dispatch: \S+/max\s+[—-]+\s+\S")


def verdict(ti):
    """None to allow, else the refusal reason."""
    st = str(ti.get("subagent_type") or "").strip()
    if st in PASS_THROUGH:
        return None
    if st == "fork":
        return "subagent_type 'fork' ignores model and effort and inherits the parent's; spawn a type that takes both"
    missing = [k for k in ("model", "effort") if not str(ti.get(k) or "").strip()]
    if missing:
        return f"the call omits {' and '.join(missing)}; set model and effort from the task"
    first = (str(ti.get("prompt") or "").splitlines() or [""])[0]
    if str(ti.get("effort")).strip() == "max" and not MAX_LINE.match(first):
        return "effort max needs the prompt's first line 'Dispatch: <model>/max — <signals>'"
    return None


def main():
    try:
        d = json.load(sys.stdin)
    except ValueError:
        d = None
    ti = (d.get("tool_input") or {}) if isinstance(d, dict) else None
    if not isinstance(ti, dict):
        print(f"dispatch-guard: malformed hook payload; not enforcing — {DOC}", file=sys.stderr)
        return 0
    if d.get("tool_name") not in (None, "Agent", "Task"):
        return 0
    reason = verdict(ti)
    if reason:
        print(f"BLOCKED by dispatch guard: {reason} — {DOC}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
