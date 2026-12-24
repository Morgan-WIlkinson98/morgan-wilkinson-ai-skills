#!/usr/bin/env python3
# Session worktree ownership + hygiene hook — one script, dispatched on
# hook_event_name:
#   PostToolUse (exec):   bind WT_CREATED worktrees to this session
#                         (`git worktree lock --reason devin:<session_id>`)
#                         and drop WT_REMOVED ones.
#   UserPromptSubmit:     heartbeat (last_seen).
#   SessionStart:         heartbeat, clear `ended` on resume; on `startup`,
#                         one additionalContext notice when stale foreign
#                         sessions left worktrees behind.
#   PreToolUse:           block git writes / file edits aimed at a repo's
#                         primary checkout while this session holds a
#                         worktree for that repo, unless the current prompt
#                         approved (shared approval-gate state).
#   Stop:                 one narrow nudge per prompt when an owned
#                         worktree's branch upstream is [gone].
#   SessionEnd:           record ended + reason.
# No network, no gh; every git call has a <=2s timeout. Fail-open: any
# internal error exits 0 silently — never block on a hook bug.
import json
import os
import re
import shlex
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Windows consoles can run a legacy code page (cp1252): an unencodable
# character must never crash the block/nudge path.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except AttributeError:
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from _common import approved_this_turn
except Exception:
    def approved_this_turn(session_id, prompt_id):
        return False

GIT_TIMEOUT = 2
STALE_AFTER = timedelta(hours=24)
NUDGE_CAP = 20
STATE_DIR = (
    Path(os.environ["MW_WORKTREE_STATE_DIR"])
    if os.environ.get("MW_WORKTREE_STATE_DIR")
    else Path.home() / ".local/state/morgan-wilkinson-skills/worktrees"
)
SENTINEL = re.compile(r"^WT_(CREATED|REMOVED) (\S[^\r\n]*)", re.M)
# git writes the guard cares about (kept narrow: git only, per plan D9).
GIT_WRITES = {"commit", "merge", "rebase", "reset", "pull", "cherry-pick", "revert", "am", "stash"}
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--exec-path"}
GIT_ANY = re.compile(r"\bgit\b")
CD_PREFIX = re.compile(r"^\s*cd\s+(\"([^\"]+)\"|'([^']+)'|(\S+))\s*&&")
GIT_C = re.compile(r"\bgit\b[^\n&|;]*?-C\s+(\"([^\"]+)\"|'([^']+)'|(\S+))")
PATCH_FILE = re.compile(r"^\*\*\* (?:Update|Add|Delete) File:\s*(\S+)", re.M)


def now():
    return datetime.now(timezone.utc).isoformat()


def claim_path(session_id):
    safe = re.sub(r"[^\w.-]", "_", str(session_id), flags=re.ASCII)
    return STATE_DIR / f"{safe}.json"


def load_claim(session_id):
    try:
        return json.loads(claim_path(session_id).read_text(encoding="utf-8"))
    except Exception:
        return None


def save_claim(claim):
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        claim["nudged_prompt_ids"] = claim.get("nudged_prompt_ids", [])[-NUDGE_CAP:]
        tmp = claim_path(claim["session_id"]).with_suffix(".tmp")
        tmp.write_text(json.dumps(claim, separators=(",", ":")), encoding="utf-8")
        os.replace(tmp, claim_path(claim["session_id"]))
    except Exception:
        pass


def get_claim(session_id):
    claim = load_claim(session_id) or {
        "session_id": session_id,
        "worktrees": [],
        "nudged_prompt_ids": [],
    }
    claim["last_seen"] = now()
    claim.setdefault("ended", None)
    claim.setdefault("end_reason", None)
    return claim


def git(repo, *args):
    try:
        return subprocess.run(
            ["git", "-C", str(repo), *args],
            text=True, capture_output=True, timeout=GIT_TIMEOUT,
        )
    except Exception:
        return None


def rev_parse(path, what):
    p = git(path, "rev-parse", "--path-format=absolute", what)
    return Path(p.stdout.strip()) if p and p.returncode == 0 and p.stdout.strip() else None


def is_linked_worktree(path):
    d, c = rev_parse(path, "--git-dir"), rev_parse(path, "--git-common-dir")
    return bool(d and c and d != c)


def block(reason):
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason}, separators=(",", ":")))
    sys.stderr.write(reason)
    sys.exit(2)


def bind_worktree(claim, path):
    if not is_linked_worktree(path):
        return
    common = rev_parse(path, "--git-common-dir")
    b = git(path, "branch", "--show-current")
    branch = b.stdout.strip() if b and b.returncode == 0 else ""
    git(path, "worktree", "unlock", path)  # clears the devin:pending lock
    git(path, "worktree", "lock", "--reason", f"devin:{claim['session_id']}", path)
    for w in claim["worktrees"]:
        if w["path"] == str(path):
            w.update({"repo": str(common.parent), "branch": branch})
            return
    claim["worktrees"].append(
        {"path": str(path), "repo": str(common.parent), "branch": branch, "created": now()}
    )


def handle_post_tool_use(payload, claim):
    out = (payload.get("tool_response") or {}).get("output") or ""
    for kind, path in SENTINEL.findall(out):
        path = path.rstrip()
        if kind == "CREATED":
            bind_worktree(claim, path)
        else:
            claim["worktrees"] = [w for w in claim["worktrees"] if w["path"] != path]
    save_claim(claim)


def handle_session_start(payload, claim):
    claim["ended"] = None
    claim["end_reason"] = None
    save_claim(claim)
    if payload.get("source") != "startup":
        return
    stale = 0
    cutoff = datetime.now(timezone.utc) - STALE_AFTER
    for f in STATE_DIR.glob("*.json"):
        try:
            other = json.loads(f.read_text(encoding="utf-8"))
            if other.get("session_id") == claim["session_id"]:
                continue
            try:
                is_stale = bool(other.get("ended")) or datetime.fromisoformat(
                    other.get("last_seen") or ""
                ) < cutoff
            except Exception:
                is_stale = bool(other.get("ended"))
            if not is_stale:
                continue
            stale += sum(1 for w in other.get("worktrees", []) if os.path.exists(w.get("path", "")))
        except Exception:
            continue
    if stale:
        sys.stdout.write(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": (
                    f"{stale} agent worktree(s) from earlier sessions look abandoned. "
                    "Mention to the user that the worktree-cleanup skill can review them. "
                    "Do not remove anything unasked."
                ),
            }
        }, separators=(",", ":")))


def exec_target(tool_input):
    if tool_input.get("workdir"):
        return [tool_input["workdir"]]
    command = tool_input.get("command") or ""
    m = CD_PREFIX.search(command)
    if m:
        return [next(g for g in m.groups()[1:] if g)]
    m = GIT_C.search(command)
    if m:
        return [next(g for g in m.groups()[1:] if g)]
    return []


def tool_targets(tool_name, tool_input):
    if tool_name == "exec":
        return exec_target(tool_input)
    if tool_name in ("edit", "write"):
        return [tool_input["file_path"]] if tool_input.get("file_path") else []
    if tool_name == "notebook_edit":
        return [tool_input["notebook_path"]] if tool_input.get("notebook_path") else []
    if tool_name == "apply_patch":
        text = tool_input.get("patch") or tool_input.get("input") or ""
        return PATCH_FILE.findall(text)
    return []


def is_git_write(command):
    for match in GIT_ANY.finditer(command):
        args = re.split(r"[\n&|;]", command[match.end() :], maxsplit=1)[0]
        try:
            tokens = shlex.split(args)
        except ValueError:
            tokens = args.split()
        positionals = []
        skip_value = False
        for token in tokens:
            if skip_value:
                skip_value = False
                continue
            if token in GIT_VALUE_OPTS:
                skip_value = True
                continue
            if token.startswith("-"):
                continue
            positionals.append(token)
        if not positionals:
            continue
        sub = positionals[0]
        if sub in GIT_WRITES:
            return True
        if sub == "switch":
            return True
        if sub == "checkout" and "--" not in tokens:
            return True
        if sub == "worktree" and len(positionals) > 1 and positionals[1] == "add":
            return True
    return False


def handle_pre_tool_use(payload, claim):
    if approved_this_turn(payload.get("session_id"), payload.get("prompt_id")):
        return
    tool_name = payload.get("tool_name") or ""
    tool_input = payload.get("tool_input") or {}
    targets = tool_targets(tool_name, tool_input)
    if not targets:
        return  # unresolvable target: unknown != block
    if tool_name == "exec" and not is_git_write(tool_input.get("command") or ""):
        return
    claimed = {w.get("repo"): w.get("path") for w in claim.get("worktrees", [])}
    if not claimed:
        return
    for target in targets:
        # File-tool targets are file paths; rev-parse from the nearest
        # existing ancestor directory.
        probe = Path(target)
        while not probe.is_dir() and probe != probe.parent:
            probe = probe.parent
        d, c = rev_parse(probe, "--git-dir"), rev_parse(probe, "--git-common-dir")
        if not (d and c) or d != c:
            continue  # not a repo, or inside a linked worktree — both allowed
        repo = str(c.parent)
        if repo in claimed:
            block(
                f"Blocked by morgan-wilkinson-skills worktree guard: this targets the primary "
                f"checkout of {repo}, and this session holds worktree {claimed[repo]} for it. "
                f"Use the worktree as `workdir` (and edit paths under it), or ask the user "
                f"if they want main-checkout work -- an affirmative reply in this turn allows it."
            )


def handle_stop(payload, claim):
    if payload.get("stop_hook_active"):
        save_claim(claim)
        return
    prompt_id = payload.get("prompt_id")
    if prompt_id and prompt_id in claim.get("nudged_prompt_ids", []):
        save_claim(claim)
        return
    last_msg = payload.get("last_assistant_message") or ""
    gone = []
    for w in claim.get("worktrees", []):
        path, branch = w.get("path", ""), w.get("branch", "")
        if not path or not branch or not os.path.exists(path) or path in last_msg:
            continue
        p = git(path, "for-each-ref", "--format=%(upstream:track)", f"refs/heads/{branch}")
        if p and p.returncode == 0 and "[gone]" in p.stdout:
            gone.append((branch, path))
    if gone:
        if prompt_id:
            claim.setdefault("nudged_prompt_ids", []).append(prompt_id)
        save_claim(claim)
        items = "; ".join(f"branch {b} -> worktree {p}" for b, p in gone)
        block(
            f"Worktree branch(es) no longer exist on origin -- the PR was merged or closed ({items}). "
            "Tell the user the worktree remains and ask whether to remove it (`wt done`). "
            "Do not remove it unasked."
        )
    save_claim(claim)


def handle_session_end(payload, claim):
    claim["ended"] = now()
    claim["end_reason"] = payload.get("reason")
    save_claim(claim)


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return
    session_id = payload.get("session_id")
    if not session_id:
        return
    event = payload.get("hook_event_name")
    claim = get_claim(session_id)
    if event == "PostToolUse" and payload.get("tool_name") == "exec":
        handle_post_tool_use(payload, claim)
    elif event == "UserPromptSubmit":
        save_claim(claim)
    elif event == "SessionStart":
        handle_session_start(payload, claim)
    elif event == "PreToolUse":
        handle_pre_tool_use(payload, claim)
    elif event == "Stop":
        handle_stop(payload, claim)
    elif event == "SessionEnd":
        handle_session_end(payload, claim)


try:
    main()
except SystemExit:
    raise
except Exception:
    pass  # fail-open: a hook bug must never block the session
sys.exit(0)
