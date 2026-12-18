# Shared state helpers for the morgan-wilkinson-skills hooks.
# approval-gate.py writes the per-session approval record on UserPromptSubmit;
# worktrees.py reads it to decide whether the current prompt approved a
# main-checkout write.
import json
import os
import re
import tempfile
from pathlib import Path

STATE_DIR = (
    Path(os.environ.get("PLUGIN_DATA") or Path(tempfile.gettempdir()) / "morgan-wilkinson-skills")
    / "approval-gate"
)


def state_path(session_id):
    safe_session_id = re.sub(r"[^\w.-]", "_", str(session_id), flags=re.ASCII)
    return STATE_DIR / f"{safe_session_id}.json"


def approved_this_turn(session_id, prompt_id):
    if not session_id or not prompt_id:
        return False
    try:
        state = json.loads(state_path(session_id).read_text(encoding="utf-8"))
        return state.get("prompt_id") == prompt_id and state.get("approved") is True
    except Exception:
        return False
