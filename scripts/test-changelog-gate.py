#!/usr/bin/env python3
# Tests hooks/changelog-gate.py across PR creation, PR merge, non-main bases,
# conflict markers, placeholders, non-changelog repos, and non-gh commands.
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "changelog-gate.py"

failures = 0


def run_hook(command, workdir):
    payload = {
        "hook_event_name": "PreToolUse",
        "tool_name": "exec",
        "tool_input": {"command": command, "workdir": str(workdir)},
    }
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        timeout=10,
    )


def check(label, cond, detail=""):
    global failures
    if cond:
        print(f"  ok: {label}")
    else:
        print(f"FAIL: {label}" + (f" ({detail})" if detail else ""), file=sys.stderr)
        failures += 1


def init_repo(path):
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True)


with tempfile.TemporaryDirectory() as tmp:
    tmp_path = Path(tmp)

    # 1. Repo without changelog files is always allowed
    no_cl = tmp_path / "no-changelog"
    init_repo(no_cl)
    r = run_hook("gh pr create --title test --body test", no_cl)
    check("non-changelog repo allows gh pr create", r.returncode == 0, r.stderr)

    # 2. Standard changelog repo
    repo = tmp_path / "repo"
    init_repo(repo)
    unreleased = repo / "changelog" / "unreleased"
    unreleased.mkdir(parents=True)
    (unreleased / ".gitkeep").write_text("", encoding="utf-8")
    cl = repo / "CHANGELOG.md"
    cl.write_text("# Changelog\n\n## 2026\n\n### 2026-12-25 — Demo\n- **Pull request:** [#<n>](https://github.com/o/r/pull/<n>)\n", encoding="utf-8")

    # Clean unreleased + #<n> placeholder: allowed on create, blocked on merge
    r = run_hook("gh pr create --title demo --body body", repo)
    check("gh pr create allows #<n> placeholder before PR exists", r.returncode == 0, r.stderr)

    r = run_hook("gh pr merge 12 --squash --delete-branch", repo)
    check("gh pr merge blocks unresolved #<n> placeholder", r.returncode == 2 and "placeholder" in r.stderr, r.stderr)

    # Real PR number: allowed on both create and merge
    cl.write_text("# Changelog\n\n## 2026\n\n### 2026-12-25 — Demo\n- **Pull request:** [#12](https://github.com/o/r/pull/12)\n", encoding="utf-8")
    r = run_hook("gh pr merge 12 --squash --delete-branch", repo)
    check("gh pr merge allows compiled CHANGELOG.md with real PR link", r.returncode == 0, r.stderr)

    # Uncompiled entry in changelog/unreleased/: blocks create (default/main) and merge
    entry = unreleased / "2026-12-25-12-demo.md"
    entry.write_text("# Demo\n\n- **Status:** Pending\n", encoding="utf-8")

    r = run_hook("gh pr create --title demo --body body", repo)
    check("gh pr create (default base) blocks uncompiled entry", r.returncode == 2 and "2026-12-25-12-demo.md" in r.stderr, r.stderr)

    r = run_hook("gh pr create --base main --title demo --body body", repo)
    check("gh pr create --base main blocks uncompiled entry", r.returncode == 2, r.stderr)

    r = run_hook("gh pr create --base release/test --title demo --body body", repo)
    check("gh pr create targeting non-main base is allowed", r.returncode == 0, r.stderr)

    r = run_hook("gh pr create --help", repo)
    check("gh pr create --help is allowed", r.returncode == 0, r.stderr)

    r = run_hook("command gh pr merge 12 --squash", repo)
    check("command gh pr merge blocks uncompiled entry", r.returncode == 2 and "2026-12-25-12-demo.md" in r.stderr, r.stderr)

    # Quoted text mentioning gh pr merge in another command is NOT blocked
    r = run_hook('gh issue edit 56 --body "blocks gh pr merge when uncompiled"', repo)
    check("quoted gh pr merge inside gh issue edit is allowed", r.returncode == 0, r.stderr)

    entry.unlink()

    # Conflict markers in CHANGELOG.md: blocks create and merge
    cl.write_text("# Changelog\n\n<<<<<<< HEAD\nfoo\n=======\nbar\n>>>>>>> origin/main\n", encoding="utf-8")
    r = run_hook("gh pr create --title demo --body body", repo)
    check("gh pr create blocks conflict markers in CHANGELOG.md", r.returncode == 2 and "conflict" in r.stderr, r.stderr)

    r = run_hook("gh pr merge 12 --squash", repo)
    check("gh pr merge blocks conflict markers in CHANGELOG.md", r.returncode == 2 and "conflict" in r.stderr, r.stderr)

    # Running from a clean main checkout while targeting an uncompiled branch ref still blocks.
    cl.write_text("# Changelog\n\n## 2026\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "clean main"], check=True)
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "-b", "feature/uncompiled"], check=True)
    (unreleased / "2026-12-25-99-uncompiled.md").write_text("# Uncompiled\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "uncompiled entry"], check=True)
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "-"], check=True)

    r = run_hook("gh pr create --head feature/uncompiled --title demo --body body", repo)
    check("gh pr create --head <uncompiled-branch> from clean main blocks", r.returncode == 2 and "2026-12-25-99-uncompiled.md" in r.stderr, r.stderr)

    r = run_hook("gh pr create -B=main -H=feature/uncompiled --title demo --body body", repo)
    check("gh pr create -B=main -H=<uncompiled-branch> from clean main blocks", r.returncode == 2 and "2026-12-25-99-uncompiled.md" in r.stderr, r.stderr)

    r = run_hook("gh pr create -Hfeature/uncompiled --title demo --body body", repo)
    check("gh pr create -H<uncompiled-branch> from clean main blocks", r.returncode == 2 and "2026-12-25-99-uncompiled.md" in r.stderr, r.stderr)

    r = run_hook("gh pr merge -A dev@example.com feature/uncompiled --squash", repo)
    check("gh pr merge -A <email> <uncompiled-branch> from clean main blocks", r.returncode == 2 and "2026-12-25-99-uncompiled.md" in r.stderr, r.stderr)

    r = run_hook("gh pr merge feature/uncompiled --squash", repo)
    check("gh pr merge <uncompiled-branch> from clean main blocks", r.returncode == 2 and "2026-12-25-99-uncompiled.md" in r.stderr, r.stderr)

if failures:
    print(f"\n{failures} test(s) failed", file=sys.stderr)
    sys.exit(1)
print("\nAll changelog-gate tests passed")
