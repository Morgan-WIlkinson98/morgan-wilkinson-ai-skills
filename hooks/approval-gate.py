#!/usr/bin/env python3
# Blocks the remote-state changes the rules reserve for explicit approval —
# PR merges, pushes whose destination is `main`, force pushes, remote branch
# or tag deletes, and --all/--mirror/tag pushes — plus GitHub MCP file writes
# aimed at `main`, unless the user's current message gives a clear positive
# affirmation ("yes", "go ahead", "push it", "approved"). Routine pushes of
# feature, release, and `dev` branches and `gh pr create` are ungated
# pipeline steps.
#   UserPromptSubmit: records whether the current prompt approves.
#   PreToolUse:       blocks gated actions when the current prompt did not approve.
import json
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import STATE_DIR, approved_this_turn, state_path  # noqa: E402

# Windows consoles can run a legacy code page (cp1252): an unencodable
# character must never crash the block path.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except AttributeError:
        pass

# Python's re.ASCII makes both \w and \s ASCII-only. JavaScript \w is ASCII-only,
# but \s also matches Unicode whitespace, so expand whitespace classes explicitly.
JS_WHITESPACE_CHARS = r"\t\n\v\f\r \u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"


def compile_js_regex(pattern, flags=0):
    pattern = pattern.replace(r"\s", f"[{JS_WHITESPACE_CHARS}]")
    pattern = pattern.replace(r"\S", f"[^{JS_WHITESPACE_CHARS}]")
    return re.compile(pattern, flags | re.ASCII)


# Clear affirmatives answering "may I <action>?". Weak fillers ("ok", "sure")
# are included intentionally: in context of a just-asked question they are
# approval, and the blocker patterns below still catch negations/questions.
AFFIRMATIVE = compile_js_regex(
    r"\b(approv\w*|affirmative|yes|yeah|yep|yup|go ahead|go for it|proceed|do it|ship it|send it|lgtm|looks good|sounds good|good to go|works for me|make it so|ok(?:ay)?|sure|fine|absolutely|definitely|of course|certainly|please do)\b",
    re.IGNORECASE | re.ASCII,
)
# Direct imperatives naming the action: "push it", "merge into main", "open a PR".
IMPERATIVE = compile_js_regex(
    r"\b(push|merge|open|create|ship|deploy|publish|send)\s+(it|them|this|that|these|those|the|an?|in|into|to|up|now|away|ahead|prs?|pull requests?|branches?)\b",
    re.IGNORECASE | re.ASCII,
)
# One-word commands replying to an approval ask: "merge", "go", "proceed".
SOLO_IMPERATIVE = compile_js_regex(
    r"^\s*(push|merge|ship|send|deploy|publish|proceed|go)\s*[.!]?\s*$",
    re.IGNORECASE | re.ASCII,
)
# Negations, status questions, permission-seeking, and hypotheticals void
# approval even if an affirmative appears — false negatives just re-ask.
BLOCKER = compile_js_regex(
    "|".join(
        [
            r"\b(?:don'?t|do not|didn'?t|doesn'?t|can'?t|cannot|won'?t|wouldn'?t|shouldn'?t|haven'?t|hasn'?t|hadn'?t|not yet|not now|wait|hold (?:off|on)|stop|cancel|never ?mind)\b",
            r"\b(?:did|have|has|had|is|are|was|were|does) (?:you|it|that|the|they|this)\b",
            r"\bdo (?:you|they)\b",
            r"\b(?:should|shall|may) (?:i|we|you)\b",
            r"\b(?:can|could) (?:i|we)\b",
            r"\b(?:when|why|how) (?:will|did|do|does|are|is|was|were|have|has|had|would|should|can|could|must)\b",
            r"\b(?:what if|if (?:i|we|you|it))\b",
        ]
    ),
    re.IGNORECASE | re.ASCII,
)

GH_PR_MERGE = compile_js_regex(r"\bgh\s+pr\s+merge\b")
GIT_PUSH = compile_js_regex(r"\bgit\s+(?:-\S+\s+(?:\S+\s+)?)*push\b")
GIT_ANY = compile_js_regex(r"\bgit\b")
# Global git options that consume the following token.
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--exec-path"}

MAIN_REFS = {"main", "master", "refs/heads/main", "refs/heads/master"}
# Push options that delete, overwrite, or publish beyond a single branch.
PUSH_DESTRUCTIVE = compile_js_regex(
    r"--(?:force|force-with-lease|force-if-includes|delete|prune|all|mirror|tags|follow-tags)\b"
)
PUSH_OPTION_VALUES = {"-o", "--push-option", "--exec", "--receive-pack"}
# merge_pull_request always gates; push_files/create_or_update_file gate only
# when they target `main` (an absent branch means the repo's default branch).
GATED_MCP_TOOLS = compile_js_regex(r"(^|_)(merge_pull_request|push_files|create_or_update_file)$")

def approves(text):
    return bool(
        (AFFIRMATIVE.search(text) or IMPERATIVE.search(text) or SOLO_IMPERATIVE.search(text))
        and not BLOCKER.search(text)
    )


def push_gate(args):
    # Returns a label when this `git push` invocation is gated, else None.
    # Gated: destructive flags, remote deletes, forced refspecs, tag pushes,
    # wildcards, and any refspec whose destination is `main` (or bare `HEAD`,
    # which resolves to the current branch and cannot be told from `main`).
    # A push with no refspecs has nothing to inspect — the org ruleset and the
    # no-direct-commits-to-main rule cover it — so it stays ungated.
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
        if token == "--":
            continue
        if token.startswith("-"):
            if PUSH_DESTRUCTIVE.search(token) or re.fullmatch(r"-[a-zA-Z]*[fd][a-zA-Z]*", token):
                return f"git push ({token})"
            if token in PUSH_OPTION_VALUES:
                skip_value = True
            continue
        positionals.append(token)
    # The first positional is the remote; the rest are refspecs.
    for refspec in positionals[1:]:
        if refspec.startswith("+"):
            return "git push (forced refspec)"
        if refspec == "tag" or refspec.startswith("refs/tags/"):
            return "git push (publishes a tag)"
        src, sep, dst = refspec.partition(":")
        if not sep:
            dst = src
        if not src or not dst:
            return "git push (remote delete)"
        if dst in MAIN_REFS or dst == "HEAD" or "*" in dst:
            return f"git push ({dst})"
    return None


def git_invocations(command):
    # Yields the shlex-split token list of each `git ...` invocation (up to the
    # next command separator), with leading global options preserved.
    for match in GIT_ANY.finditer(command):
        args = re.split(r"[\n&|;]", command[match.end() :], maxsplit=1)[0]
        try:
            tokens = shlex.split(args)
        except ValueError:
            tokens = args.split()
        yield tokens


def git_subcommand(tokens):
    # First positional after global options = the git subcommand.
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
        return token
    return None


def local_delete_gate(tokens):
    # Gates destructive local deletes that can drop commits existing nowhere
    # else: `git worktree remove -f/--force` and `git branch -D` (or
    # `--delete`/`rm` combined with force). Plain `git branch -d` stays ungated.
    sub = git_subcommand(tokens)
    i = tokens.index(sub) + 1 if sub else 0
    rest = tokens[i:]
    short = "".join(t[1:] for t in rest if re.fullmatch(r"-[a-zA-Z]+", t))
    longs = {t.split("=", 1)[0] for t in rest if t.startswith("--")}
    if sub == "worktree" and rest[:1] in (["remove"], ["rm"]):
        if "--force" in longs or "f" in short:
            return "git worktree remove --force"
    if sub == "branch":
        if "D" in short or (("d" in short or "--delete" in longs) and ("f" in short or "--force" in longs)):
            return "git branch -D"
    return None


def gated_action(tool_name="", tool_input=None):
    tool_input = tool_input or {}
    if tool_name == "exec":
        command = tool_input.get("command") or ""
        if GH_PR_MERGE.search(command):
            return "gh pr merge"
        for match in GIT_PUSH.finditer(command):
            push_args = re.split(r"[\n&|;]", command[match.end() :], maxsplit=1)[0]
            gate = push_gate(push_args)
            if gate:
                return gate
        for tokens in git_invocations(command):
            gate = local_delete_gate(tokens)
            if gate:
                return gate
        return None

    if tool_name == "mcp_call_tool":
        mcp_tool = tool_input.get("tool_name") or ""
        mcp_args = tool_input.get("arguments") or {}
    elif tool_name.startswith("mcp__"):
        mcp_tool = tool_name
        mcp_args = tool_input
    else:
        return None
    if not GATED_MCP_TOOLS.search(mcp_tool):
        return None
    if mcp_tool.endswith("merge_pull_request"):
        return f"MCP {mcp_tool}"
    branch = (mcp_args.get("branch") or "").rsplit("/", 1)[-1]
    if not branch or branch in ("main", "master"):
        return f"MCP {mcp_tool} (targets {branch or 'the default branch'})"
    return None


def block(action):
    reason = (
        f'Blocked by morgan-wilkinson-skills approval gate: "{action}" requires explicit approval '
        "-- it either changes remote state (merging to main, pushing to main, force pushes, remote "
        "deletes, or tag/all/mirror pushes) or deletes local state irreversibly (worktree remove "
        "--force, branch -D) and can destroy commits that exist nowhere else. Stop, describe exactly "
        'what it will do, and ask the user to confirm. Any clear affirmative reply ("yes", "go ahead", '
        '"push it", "approved") counts -- but only in the same message turn as the action.'
    )
    sys.stdout.write(json.dumps({"decision": "block", "reason": reason}, separators=(",", ":")))
    sys.stderr.write(reason)
    sys.exit(2)


try:
    payload = json.loads(sys.stdin.read() or "{}")
except json.JSONDecodeError as e:
    sys.stderr.write(f"approval-gate: could not parse hook payload ({e})")
    sys.exit(1)

event = payload.get("hook_event_name")
if event == "UserPromptSubmit":
    if payload.get("session_id"):
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        state_path(payload["session_id"]).write_text(
            json.dumps(
                {
                    "prompt_id": payload.get("prompt_id"),
                    "approved": approves(payload.get("prompt") or ""),
                },
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
elif event == "PreToolUse":
    action = gated_action(payload.get("tool_name", ""), payload.get("tool_input"))
    if action and not approved_this_turn(payload.get("session_id"), payload.get("prompt_id")):
        block(action)

sys.exit(0)
