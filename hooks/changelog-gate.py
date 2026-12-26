#!/usr/bin/env python3
# Blocks `gh pr create` (targeting `main`) and `gh pr merge` when the repo's
# changelog is not ready to ship:
#   - any `.md` file remains in `changelog/unreleased/`
#   - `CHANGELOG.md` contains merge-conflict markers (<<<<<<<, =======, >>>>>>>)
#   - on `gh pr merge`: `CHANGELOG.md` still contains `#<n>` or `/pull/<n>`
#     placeholders (allowed on `gh pr create`, since the PR number is filled
#     in immediately after PR creation).
# When `--head <ref>` (create) or a branch ref positional arg (merge) resolves
# in git, inspects that ref's tree instead of the current checkout so running
# from a clean `main` checkout cannot bypass the gate.
# No network, no gh; git lookups have a <=2s timeout. Fail-open on internal errors.
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except AttributeError:
        pass

GIT_TIMEOUT = 2
MAIN_BRANCHES = {"main", "master"}
CD_PREFIX = re.compile(r"^\s*cd\s+(\"([^\"]+)\"|'([^']+)'|(\S+))\s*&&")
CONFLICT_MARKER = re.compile(r"^(?:<{7}|={7}|>{7})(?:\s|$)")
PR_PLACEHOLDER = re.compile(r"\[#<n>\]|/pull/<n>\b")
ENV_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
MERGE_VALUE_FLAGS = {"-A", "-R", "--repo", "-t", "--subject", "-b", "--body", "-F", "--body-file", "--match-head-commit", "--author-email"}


def split_segments(command):
    # Split a shell command on unquoted &&, ||, ;, |, or newlines so strings
    # inside quotes/heredocs (e.g. `gh issue edit --body "... gh pr merge ..."`)
    # are never misidentified as a gh invocation.
    segments = []
    buf = []
    quote = None
    escape = False
    i = 0
    n = len(command)
    while i < n:
        ch = command[i]
        if escape:
            buf.append(ch)
            escape = False
            i += 1
            continue
        if ch == "\\" and quote != "'":
            buf.append(ch)
            escape = True
            i += 1
            continue
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
            i += 1
            continue
        if command[i : i + 2] in ("&&", "||"):
            segments.append("".join(buf))
            buf = []
            i += 2
            continue
        if ch in (";", "|", "\n"):
            segments.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    if buf:
        segments.append("".join(buf))
    return segments


def detect_gh_pr_action(command):
    # Returns (action, target_ref) where action is "create" or "merge" and
    # target_ref is an optional branch/ref argument, or None.
    for seg in split_segments(command):
        seg = seg.strip()
        if not seg:
            continue
        try:
            tokens = shlex.split(seg)
        except ValueError:
            tokens = seg.split()
        idx = 0
        while idx < len(tokens) and (ENV_ASSIGN.match(tokens[idx]) or tokens[idx] == "command"):
            idx += 1
        tokens = tokens[idx:]
        if len(tokens) < 3 or tokens[0] != "gh" or tokens[1] != "pr":
            continue
        subcmd = tokens[2]
        if subcmd not in ("create", "merge"):
            continue
        rest = tokens[3:]
        if any(t in ("-h", "--help") for t in rest):
            continue
        if subcmd == "create":
            base = None
            head = None
            i = 0
            while i < len(rest):
                t = rest[i]
                if t in ("-B", "--base") and i + 1 < len(rest):
                    base = rest[i + 1]
                    i += 2
                    continue
                if t.startswith("--base="):
                    base = t.split("=", 1)[1]
                elif t.startswith("-B") and len(t) > 2:
                    base = t[2:].removeprefix("=")
                elif t in ("-H", "--head") and i + 1 < len(rest):
                    head = rest[i + 1]
                    i += 2
                    continue
                elif t.startswith("--head="):
                    head = t.split("=", 1)[1]
                elif t.startswith("-H") and len(t) > 2:
                    head = t[2:].removeprefix("=")
                i += 1
            if base is not None and base not in MAIN_BRANCHES:
                continue
            return ("create", head)

        target = None
        i = 0
        while i < len(rest):
            t = rest[i]
            if t == "--":
                if i + 1 < len(rest):
                    target = rest[i + 1]
                break
            if t in MERGE_VALUE_FLAGS:
                i += 2
                continue
            if t.startswith("-"):
                i += 1
                continue
            target = t
            break
        return ("merge", target)
    return None


def resolve_start_dir(command, tool_input, payload):
    m = CD_PREFIX.search(command)
    if m:
        cd_target = m.group(2) or m.group(3) or m.group(4)
        if cd_target:
            base = tool_input.get("workdir") or payload.get("cwd") or os.getcwd()
            return str((Path(base) / cd_target).resolve())
    return tool_input.get("workdir") or payload.get("cwd") or os.getcwd()


def run_git(cwd, *args):
    try:
        return subprocess.run(
            ["git", "-C", str(cwd), *args],
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT,
        )
    except Exception:
        return None


def repo_root(start_dir):
    res = run_git(start_dir, "rev-parse", "--show-toplevel")
    if res and res.returncode == 0 and res.stdout.strip():
        return Path(res.stdout.strip())
    return None


def resolve_git_ref(root, target_ref):
    if not target_ref or target_ref.isdigit() or target_ref.startswith("http"):
        return None
    for candidate in (target_ref, f"origin/{target_ref}"):
        res = run_git(root, "rev-parse", "--verify", "-q", f"{candidate}^{{commit}}")
        if res and res.returncode == 0 and res.stdout.strip():
            return candidate
    return None


def check_changelog_text(text, pending, action):
    problems = []
    if pending:
        problems.append(
            f"uncompiled changelog entry file(s) still in changelog/unreleased/: {', '.join(pending)}"
        )
    if text is not None:
        conflict_lines = [
            str(idx)
            for idx, line in enumerate(text.splitlines(), 1)
            if CONFLICT_MARKER.match(line)
        ]
        if conflict_lines:
            problems.append(
                f"CHANGELOG.md contains merge-conflict markers on line(s) {', '.join(conflict_lines[:5])}"
            )
        if action == "merge" and PR_PLACEHOLDER.search(text):
            problems.append(
                "CHANGELOG.md still contains unresolved PR placeholder (#<n> or /pull/<n>)"
            )
    return problems


def check_changelog_ref(root, ref, action):
    cl_res = run_git(root, "show", f"{ref}:CHANGELOG.md")
    cl_text = cl_res.stdout if cl_res and cl_res.returncode == 0 else None
    ls_res = run_git(root, "ls-tree", "--name-only", ref, "changelog/unreleased/")
    entries = []
    if ls_res and ls_res.returncode == 0:
        for line in ls_res.stdout.splitlines():
            name = Path(line.strip()).name
            if name.endswith(".md") and not name.startswith("."):
                entries.append(name)
    if cl_text is None and not entries:
        return []
    return check_changelog_text(cl_text, sorted(entries), action)


def check_changelog(root, action, target_ref=None):
    resolved_ref = resolve_git_ref(root, target_ref)
    if resolved_ref:
        return check_changelog_ref(root, resolved_ref, action)

    changelog = root / "CHANGELOG.md"
    unreleased = root / "changelog" / "unreleased"
    if not changelog.exists() and not unreleased.is_dir():
        return []

    pending = []
    if unreleased.is_dir():
        pending = sorted(
            p.name
            for p in unreleased.iterdir()
            if p.is_file() and p.name.endswith(".md") and not p.name.startswith(".")
        )
    cl_text = changelog.read_text(encoding="utf-8", errors="replace") if changelog.is_file() else None
    return check_changelog_text(cl_text, pending, action)


def block(action, problems):
    joined = "; ".join(problems)
    reason = (
        f'Blocked by morgan-wilkinson-skills changelog gate: "gh pr {action}" cannot proceed because '
        f"{joined}. Compile all changelog/unreleased/*.md entries into CHANGELOG.md (changelog skill, "
        "section 6), resolve any conflict markers or #<n> placeholders, commit, push, and retry."
    )
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason}, separators=(",", ":")))
    sys.stderr.write(reason)
    sys.exit(2)


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        sys.exit(0)

    if payload.get("hook_event_name") != "PreToolUse":
        sys.exit(0)
    if payload.get("tool_name") != "exec":
        sys.exit(0)

    tool_input = payload.get("tool_input") or {}
    command = tool_input.get("command") or ""
    if not command:
        sys.exit(0)

    detected = detect_gh_pr_action(command)
    if not detected:
        sys.exit(0)
    action, target_ref = detected

    root = repo_root(resolve_start_dir(command, tool_input, payload))
    if not root:
        sys.exit(0)

    problems = check_changelog(root, action, target_ref)
    if problems:
        block(action, problems)

    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        # Fail-open: never block on an internal hook error.
        sys.exit(0)
