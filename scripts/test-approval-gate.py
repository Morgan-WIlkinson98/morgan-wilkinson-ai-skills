#!/usr/bin/env python3
# Tests hooks/approval-gate.py by feeding it hook payloads. Exits non-zero on any failure.
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GATE = Path(__file__).resolve().parent.parent / "hooks" / "approval-gate.py"
DATA_DIR = Path(tempfile.mkdtemp(prefix="approval-gate-test-"))
failures = 0


def run(payload):
    env = dict(os.environ)
    env["PLUGIN_DATA"] = str(DATA_DIR)
    return subprocess.run(
        [sys.executable, str(GATE)],
        input=json.dumps(payload),
        env=env,
        text=True,
        capture_output=True,
        check=False,
    ).returncode


def prompt(prompt_id, text):
    return run({"hook_event_name": "UserPromptSubmit", "session_id": "s1", "prompt_id": prompt_id, "prompt": text})


def exec_hook(prompt_id, command):
    return run(
        {
            "hook_event_name": "PreToolUse",
            "session_id": "s1",
            "prompt_id": prompt_id,
            "tool_name": "exec",
            "tool_input": {"command": command},
        }
    )


def mcp_hook(prompt_id, tool_name, arguments=None):
    tool_input = {"server_name": "github-mcp-server", "tool_name": tool_name}
    if arguments is not None:
        tool_input["arguments"] = arguments
    return run(
        {
            "hook_event_name": "PreToolUse",
            "session_id": "s1",
            "prompt_id": prompt_id,
            "tool_name": "mcp_call_tool",
            "tool_input": tool_input,
        }
    )


def expect(name, actual, expected):
    global failures
    if actual == expected:
        print(f"  ok: {name}")
    else:
        print(f"FAIL: {name} (exit {actual}, expected {expected})", file=sys.stderr)
        failures += 1


try:
    expect("prompt without approval is recorded", prompt("p1", "interesting, tell me more"), 0)

    # Routine pushes are ungated pipeline steps.
    expect("bare git push allowed", exec_hook("p1", "git push"), 0)
    expect("git push -u origin feature/x allowed", exec_hook("p1", "git push -u origin feature/x"), 0)
    expect("git push origin dev allowed", exec_hook("p1", "git push origin dev"), 0)
    expect("git push origin dev:dev allowed", exec_hook("p1", "git push origin dev:dev"), 0)
    expect("git push origin HEAD:dev allowed", exec_hook("p1", "git push origin HEAD:dev"), 0)
    expect("git push origin HEAD:feature allowed", exec_hook("p1", "git push origin HEAD:feature/x"), 0)
    expect("git push local main to remote feature allowed", exec_hook("p1", "git push origin main:feature/x"), 0)
    expect("git -C <dir> push origin feature allowed", exec_hook("p1", "git -C /repo push origin feature/x"), 0)
    expect("git push -o option origin feature allowed", exec_hook("p1", "git push -o ci.skip origin feature/x"), 0)
    expect("chained commit and bare push allowed", exec_hook("p1", "git add . && git commit -m x && git push"), 0)
    expect("two routine pushes allowed", exec_hook("p1", "git push origin dev && git push origin feature/x"), 0)
    expect("ungated commands allowed", exec_hook("p1", 'git status && git commit -m "push docs"'), 0)

    # PR creation and reads are ungated; only merges gate.
    expect("gh pr create allowed", exec_hook("p1", "gh pr create --title t --body b"), 0)
    expect("gh pr view allowed", exec_hook("p1", "gh pr view 3"), 0)
    expect("gh pr merge blocked", exec_hook("p1", "gh pr merge 3 --squash"), 2)

    # Pushes that write main gate — the merge-to-main approval.
    expect("git push origin main blocked", exec_hook("p1", "git push origin main"), 2)
    expect("git push -u origin main blocked", exec_hook("p1", "git push -u origin main"), 2)
    expect("git push origin dev main blocked", exec_hook("p1", "git push origin dev main"), 2)
    expect("git push origin dev:main blocked", exec_hook("p1", "git push origin dev:main"), 2)
    expect("git push origin HEAD:main blocked", exec_hook("p1", "git push origin HEAD:main"), 2)
    expect("git push origin main:main blocked", exec_hook("p1", "git push origin main:main"), 2)
    expect("bare HEAD push blocked", exec_hook("p1", "git push origin HEAD"), 2)
    expect("git -C <dir> push origin main blocked", exec_hook("p1", "git -C /repo push origin main"), 2)
    expect("dev push chained to main push blocked", exec_hook("p1", "git push origin dev && git push origin main"), 2)
    expect("dev push after main push blocked", exec_hook("p1", "git push origin main && git push origin dev"), 2)
    expect("dev push piped to main push blocked", exec_hook("p1", "git push origin dev | git push origin main"), 2)
    expect("multiline dev+main push blocked", exec_hook("p1", "git push origin dev\ngit push origin main"), 2)

    # Remote deletes, force, and multi-ref publishes gate as
    # irreversible/externally visible actions.
    expect("remote delete of dev blocked", exec_hook("p1", "git push origin :dev"), 2)
    expect("--delete of dev blocked", exec_hook("p1", "git push origin --delete dev"), 2)
    expect("-d delete blocked", exec_hook("p1", "git push -d origin feature/x"), 2)
    expect("forced dev push blocked", exec_hook("p1", "git push -f origin dev"), 2)
    expect("-fd bundle blocked", exec_hook("p1", "git push -fd origin dev"), 2)
    expect("force-with-lease push blocked", exec_hook("p1", "git push --force-with-lease origin dev"), 2)
    expect("forced refspec blocked", exec_hook("p1", "git push origin +feature/x"), 2)
    expect("--all push blocked", exec_hook("p1", "git push --all origin"), 2)
    expect("--mirror push blocked", exec_hook("p1", "git push --mirror origin"), 2)
    expect("--tags push blocked", exec_hook("p1", "git push --tags origin"), 2)
    expect("tag keyword push blocked", exec_hook("p1", "git push origin tag v1"), 2)
    expect("refs/tags push blocked", exec_hook("p1", "git push origin refs/tags/v1"), 2)
    expect("wildcard refspec push blocked", exec_hook("p1", "git push origin 'refs/*:refs/*'"), 2)
    expect("empty dst refspec blocked", exec_hook("p1", "git push origin feature/x:"), 2)

    # Destructive local deletes gate too — they can drop commits that exist
    # nowhere else.
    expect("git worktree remove --force blocked", exec_hook("p1", "git worktree remove --force /repo-wt/x"), 2)
    expect("git worktree remove -f blocked", exec_hook("p1", "git worktree remove -f /repo-wt/x"), 2)
    expect("git worktree remove -ff blocked", exec_hook("p1", "git worktree remove -ff /repo-wt/x"), 2)
    expect("git -C worktree remove -f blocked", exec_hook("p1", "git -C /repo worktree remove -f x"), 2)
    expect("git branch -D blocked", exec_hook("p1", "git branch -D feature/x"), 2)
    expect("git -C branch -D blocked", exec_hook("p1", "git -C /repo branch -D feature/x"), 2)
    expect("git branch -df blocked", exec_hook("p1", "git branch -df feature/x"), 2)
    expect("git branch --delete --force blocked", exec_hook("p1", "git branch --delete --force feature/x"), 2)
    expect("git branch -d allowed", exec_hook("p1", "git branch -d feature/x"), 0)
    expect("git branch -f allowed", exec_hook("p1", "git branch -f feature/x"), 0)
    expect("git worktree remove allowed", exec_hook("p1", "git worktree remove /repo-wt/x"), 0)
    expect("git worktree add allowed", exec_hook("p1", "git worktree add /repo-wt/x feature/x"), 0)
    expect("git branch (list) allowed", exec_hook("p1", "git branch --list"), 0)

    # MCP: merges and main-bound file writes gate; PR creation and
    # feature-branch writes do not.
    expect("MCP merge_pull_request blocked", mcp_hook("p1", "merge_pull_request", {"pullNumber": 3}), 2)
    expect("MCP push_files to main blocked", mcp_hook("p1", "push_files", {"branch": "main"}), 2)
    expect("MCP push_files to master blocked", mcp_hook("p1", "push_files", {"branch": "master"}), 2)
    expect("MCP create_or_update_file default branch blocked", mcp_hook("p1", "create_or_update_file"), 2)
    expect("MCP create_or_update_file main blocked", mcp_hook("p1", "create_or_update_file", {"branch": "main"}), 2)
    expect("MCP push_files to feature allowed", mcp_hook("p1", "push_files", {"branch": "feature/x"}), 0)
    expect("MCP create_or_update_file dev allowed", mcp_hook("p1", "create_or_update_file", {"branch": "dev"}), 0)
    expect("MCP create_pull_request allowed", mcp_hook("p1", "create_pull_request"), 0)
    expect("MCP read tools allowed", mcp_hook("p1", "get_pull_request"), 0)

    # Affirmatives that count as approval in the same turn.
    for prompt_id, text in [
        ("a1", "yes"),
        ("a2", "go ahead"),
        ("a3", "do it"),
        ("a4", "push it"),
        ("a5", "sounds good"),
        ("a6", "ok"),
        ("a7", "yes, merge the branch"),
        ("a8", "can you open a pr"),
        ("a9", "approve"),
        ("a10", "Approved"),
        ("a11", "I approve"),
        ("a12", "merge into main"),
        ("a13", "push to origin"),
        ("a14", "merge pr 145"),
        ("a15", "merge it into main"),
        ("a16", "merge"),
        ("a17", "go"),
        ("a18", "push it up"),
        ("a19", "can you merge into main"),
        ("a20", "will you merge it"),
        ("a21", "merge into main"),
    ]:
        prompt(prompt_id, text)
        expect(f'"{text}" allows main push', exec_hook(prompt_id, "git push origin main"), 0)

    # Replies that still do not count.
    for prompt_id, text in [
        ("n1", "don't push"),
        ("n2", "not yet"),
        ("n3", "did you push?"),
        ("n4", "why did you do that?"),
        ("n5", "yes but don't merge yet"),
        ("n6", "hold off on that"),
        ("n7", "interesting"),
        ("n8", "no"),
        ("n9", "should I merge into main?"),
        ("n10", "when will you merge into main?"),
        ("n11", "what if we merge into main?"),
        ("n12", "why did you merge it?"),
        ("n13", "can we merge it?"),
        ("n14", "the push failed, do not retry"),
    ]:
        prompt(prompt_id, text)
        expect(f'"{text}" does not allow main push', exec_hook(prompt_id, "git push origin main"), 2)

    prompt("w1", 'please repeat "go\nahead" exactly')
    expect("line-wrapped quoted affirmation does not allow main push", exec_hook("w1", "git push origin main"), 2)
    prompt("w2", "yes, push it because this is\nthe right approach")
    expect("line-wrapped prose does not void approval", exec_hook("w2", "git push origin main"), 0)

    prompt("d1", "yes")
    expect("approved prompt allows branch -D", exec_hook("d1", "git branch -D feature/x"), 0)
    prompt("d2", "yes")
    expect("approved prompt allows worktree remove --force", exec_hook("d2", "git worktree remove --force /repo-wt/x"), 0)

    prompt("x1", "yes")
    expect("approval does not carry to the next turn", exec_hook("x2", "git push origin main"), 2)
    prompt("x3", "yes")
    expect(
        "approval in another session does not count",
        run(
            {
                "hook_event_name": "PreToolUse",
                "session_id": "s2",
                "prompt_id": "x3",
                "tool_name": "exec",
                "tool_input": {"command": "git push origin main"},
            }
        ),
        2,
    )
    expect(
        "missing prompt_id fails closed",
        run(
            {
                "hook_event_name": "PreToolUse",
                "session_id": "s1",
                "tool_name": "exec",
                "tool_input": {"command": "git push origin main"},
            }
        ),
        2,
    )
    expect(
        "missing prompt_id still allows routine push",
        run(
            {
                "hook_event_name": "PreToolUse",
                "session_id": "s1",
                "tool_name": "exec",
                "tool_input": {"command": "git push origin feature/x"},
            }
        ),
        0,
    )
    expect(
        "malformed payload errors without blocking",
        subprocess.run([sys.executable, str(GATE)], input="{", text=True, capture_output=True, check=False).returncode,
        1,
    )
finally:
    shutil.rmtree(DATA_DIR, ignore_errors=True)

if failures > 0:
    print(f"\n{failures} test(s) failed", file=sys.stderr)
    sys.exit(1)
print("\nAll approval-gate tests passed")
