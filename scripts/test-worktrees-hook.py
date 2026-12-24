#!/usr/bin/env python3
# Tests hooks/worktrees.py by feeding it hook payloads against a throwaway
# repo. Exits non-zero on any failure.
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "worktrees.py"
ROOT = Path(tempfile.mkdtemp(prefix="worktrees-hook-test-")).resolve()
ORIGIN = ROOT / "origin.git"
REPO = ROOT / "myrepo"
WT_BASE = ROOT / "myrepo-wt"
STATE = ROOT / "state"
PLUGIN_DATA = ROOT / "plugin-data"
SID = "s1"
failures = 0


def run(payload, env_extra=None):
    env = dict(os.environ)
    env["MW_WORKTREE_STATE_DIR"] = str(STATE)
    env["PLUGIN_DATA"] = str(PLUGIN_DATA)
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload),
        env=env, text=True, capture_output=True, check=False,
    )


def hook(event, **fields):
    payload = {"hook_event_name": event, "session_id": SID, "prompt_id": "p1"}
    payload.update(fields)
    return run(payload)


def g(*args, cwd=None):
    p = subprocess.run(
        ["git", "-C", str(cwd or REPO), *args],
        text=True, capture_output=True, check=False,
    )
    assert p.returncode == 0, f"git {' '.join(args)}: {p.stderr}"
    return p


def commit(path, filename, content, message):
    (path / filename).write_text(content)
    g("add", filename, cwd=path)
    g("commit", "-m", message, cwd=path)


def write_claim(sid, worktrees, ended=None, last_seen=None, nudged=None):
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / f"{sid}.json").write_text(json.dumps({
        "session_id": sid,
        "last_seen": last_seen or datetime.now(timezone.utc).isoformat(),
        "ended": ended,
        "end_reason": None,
        "worktrees": worktrees,
        "nudged_prompt_ids": nudged or [],
    }))


def read_claim(sid=SID):
    return json.loads((STATE / f"{sid}.json").read_text())


def approve_prompt(sid, prompt_id):
    d = PLUGIN_DATA / "approval-gate"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{sid}.json").write_text(json.dumps({"prompt_id": prompt_id, "approved": True}))


def expect(name, cond):
    global failures
    if cond:
        print(f"  ok: {name}")
    else:
        print(f"FAIL: {name}", file=sys.stderr)
        failures += 1


def expect_exit(name, proc, code):
    if proc.returncode != code:
        print(f"    rc={proc.returncode} stdout={proc.stdout[:300]} stderr={proc.stderr[:300]}", file=sys.stderr)
    expect(name, proc.returncode == code)


try:
    g("init", "--bare", str(ORIGIN), cwd=ROOT)
    subprocess.run(["git", "clone", str(ORIGIN), str(REPO)], cwd=ROOT, check=True, capture_output=True)
    g("config", "user.email", "test@example.com")
    g("config", "user.name", "Test")
    g("symbolic-ref", "HEAD", "refs/heads/main")
    commit(REPO, "file.txt", "base\n", "base")
    g("push", "-u", "origin", "main")
    g("branch", "--no-track", "dev")
    g("push", "-u", "origin", "dev")
    WT1 = WT_BASE / "1-feat"
    g("worktree", "add", "--lock", "--reason", "devin:pending", "-b", "feature/1-feat", str(WT1))

    # --- PostToolUse: binding ---
    p = hook("PostToolUse", tool_name="exec",
             tool_input={"command": "wt new"}, tool_response={"success": True, "output": f"noise\nWT_CREATED {WT1}\nmore", "error": None})
    expect_exit("PostToolUse WT_CREATED exits 0", p, 0)
    claim = read_claim()
    expect("claim recorded the worktree", claim["worktrees"][0]["path"] == str(WT1))
    expect("claim recorded repo", claim["worktrees"][0]["repo"] == str(REPO))
    expect("claim recorded branch", claim["worktrees"][0]["branch"] == "feature/1-feat")
    expect(
        "lock reason bound to session",
        "locked devin:s1" in g("worktree", "list", "--porcelain").stdout,
    )

    p = hook("PostToolUse", tool_name="exec",
             tool_input={"command": "ls"}, tool_response={"success": True, "output": "nothing here", "error": None})
    expect_exit("PostToolUse without sentinel exits 0", p, 0)
    expect("claim unchanged", len(read_claim()["worktrees"]) == 1)

    # --- PreToolUse: main-checkout guard ---
    p = hook("PreToolUse", tool_name="exec",
             tool_input={"command": "git commit -m x", "workdir": str(REPO)})
    expect_exit("commit in claimed repo's primary checkout blocked", p, 2)
    expect("block json emitted", '"decision":"block"' in p.stdout)
    expect("block names the worktree", str(WT1) in p.stdout or str(WT1) in p.stderr)

    approve_prompt(SID, "p1")
    p = hook("PreToolUse", tool_name="exec",
             tool_input={"command": "git commit -m x", "workdir": str(REPO)})
    expect_exit("same op allowed when prompt approved", p, 0)

    p = hook("PreToolUse", tool_name="exec", prompt_id="p6",
             tool_input={"command": "git commit -m x", "workdir": str(WT1)})
    expect_exit("commit inside the worktree allowed", p, 0)

    OTHER = ROOT / "other"
    subprocess.run(["git", "clone", str(ORIGIN), str(OTHER)], cwd=ROOT, check=True, capture_output=True)
    g("config", "user.email", "test@example.com", cwd=OTHER)
    g("config", "user.name", "Test", cwd=OTHER)
    p = hook("PreToolUse", tool_name="exec", prompt_id="p7",
             tool_input={"command": "git commit -m x", "workdir": str(OTHER)})
    expect_exit("commit in unclaimed repo allowed", p, 0)

    p = hook("PreToolUse", tool_name="exec", prompt_id="p8",
             tool_input={"command": "git status", "workdir": str(REPO)})
    expect_exit("git status (read) in primary checkout allowed", p, 0)

    p = hook("PreToolUse", tool_name="edit", prompt_id="p5",
             tool_input={"file_path": str(REPO / "file.txt")})
    expect_exit("edit in claimed repo's primary checkout blocked", p, 2)

    p = hook("PreToolUse", tool_name="edit", prompt_id="p6",
             tool_input={"file_path": str(WT1 / "file.txt")})
    expect_exit("edit inside the worktree allowed", p, 0)

    p = hook("PreToolUse", tool_name="exec", prompt_id="p7",
             tool_input={"command": "git -C /nonexistent commit -m x"})
    expect_exit("unresolvable target allowed", p, 0)

    # --- Stop: [gone] upstream nudge ---
    g("push", "-u", "origin", "feature/1-feat", cwd=WT1)
    g("branch", "-rd", "origin/feature/1-feat", cwd=REPO)
    track = g("for-each-ref", "--format=%(upstream:track)", "refs/heads/feature/1-feat", cwd=WT1).stdout
    assert "[gone]" in track, f"fixture broken, track={track!r}"

    claim = read_claim()
    write_claim(SID, claim["worktrees"])  # reset nudged_prompt_ids
    p = hook("Stop", stop_hook_active=False, last_assistant_message="done for now")
    expect_exit("gone upstream blocks stop", p, 2)
    expect("nudge mentions wt done", "wt done" in p.stdout)
    expect("prompt recorded as nudged", "p1" in read_claim()["nudged_prompt_ids"])

    p = hook("Stop", stop_hook_active=False, last_assistant_message="")
    expect_exit("same prompt_id not nudged twice", p, 0)

    p = hook("Stop", stop_hook_active=True, prompt_id="p2", last_assistant_message="")
    expect_exit("stop_hook_active never blocks", p, 0)

    p = hook("Stop", stop_hook_active=False, prompt_id="p3",
             last_assistant_message=f"worktree {WT1} remains — remove it?")
    expect_exit("path already mentioned does not nudge", p, 0)

    # fresh upstream (not gone) does not nudge
    g("push", "origin", "feature/1-feat", cwd=WT1)
    write_claim(SID, read_claim()["worktrees"], nudged=[])
    p = hook("Stop", stop_hook_active=False, prompt_id="p4", last_assistant_message="")
    expect_exit("healthy upstream does not nudge", p, 0)

    p = run({"hook_event_name": "Stop", "session_id": "noclaim", "prompt_id": "p9"})
    expect_exit("no claim file -> stop exits 0", p, 0)

    p = run({"hook_event_name": "Stop", "session_id": SID})  # malformed-ish
    expect_exit("missing fields -> stop exits 0", p, 0)

    # --- SessionStart: stale foreign claims ---
    foreign_wt = str(WT_BASE / "old-orphan")
    os.makedirs(foreign_wt, exist_ok=True)
    write_claim("old-session", [{"path": foreign_wt, "repo": str(REPO), "branch": "feature/x", "created": "x"}],
                ended=datetime.now(timezone.utc).isoformat())
    p = hook("SessionStart", source="startup")
    expect_exit("SessionStart startup exits 0", p, 0)
    expect("orphan notice emitted", "additionalContext" in p.stdout and "abandoned" in p.stdout)
    p = hook("SessionStart", source="resume")
    expect_exit("SessionStart resume exits 0", p, 0)
    expect("resume emits no orphan notice", "additionalContext" not in p.stdout)

    write_claim(SID, [], ended="2026-12-17T00:00:00+00:00")
    p = hook("SessionStart", source="resume")
    expect("resume clears ended", read_claim()["ended"] is None)

    # stale-by-age claim also counts
    old = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
    write_claim("ancient", [{"path": foreign_wt, "repo": str(REPO), "branch": "b", "created": "x"}], last_seen=old)
    p = hook("SessionStart", source="startup")
    expect("stale-by-age claim noticed", "additionalContext" in p.stdout)
    os.rmdir(foreign_wt)
    (STATE / "old-session.json").unlink()
    (STATE / "ancient.json").unlink()

    # --- SessionEnd ---
    p = hook("SessionEnd", reason="prompt_input_exit")
    expect_exit("SessionEnd exits 0", p, 0)
    claim = read_claim()
    expect("SessionEnd records ended", claim["ended"] is not None)
    expect("SessionEnd records reason", claim["end_reason"] == "prompt_input_exit")

    # --- UserPromptSubmit heartbeat ---
    before = read_claim()["last_seen"]
    time.sleep(0.01)
    p = hook("UserPromptSubmit", prompt="hello")
    expect_exit("UserPromptSubmit exits 0", p, 0)
    expect("heartbeat updated", read_claim()["last_seen"] > before)

    # --- WT_REMOVED unbinding ---
    p = hook("PostToolUse", tool_name="exec", tool_input={"command": "wt done"},
             tool_response={"success": True, "output": f"WT_REMOVED {WT1}", "error": None})
    expect("WT_REMOVED drops the claim", read_claim()["worktrees"] == [])

    # --- performance smoke ---
    for event, fields in [
        ("PostToolUse", {"tool_name": "exec", "tool_input": {"command": "x"}, "tool_response": {"success": True, "output": "", "error": None}}),
        ("PreToolUse", {"tool_name": "exec", "tool_input": {"command": "git status", "workdir": str(REPO)}}),
        ("SessionStart", {"source": "startup"}),
        ("Stop", {"stop_hook_active": True}),
        ("SessionEnd", {"reason": "other"}),
    ]:
        t = time.monotonic()
        p = hook(event, **fields)
        ms = (time.monotonic() - t) * 1000
        if ms > 300:
            print(f"    note: {event} took {ms:.0f}ms (>300ms typical target)", file=sys.stderr)
        expect(f"{event} completes <1500ms", ms < 1500)
finally:
    shutil.rmtree(ROOT, ignore_errors=True)

if failures > 0:
    print(f"\n{failures} test(s) failed", file=sys.stderr)
    sys.exit(1)
print("\nAll worktrees-hook tests passed")
