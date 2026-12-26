#!/usr/bin/env python3
# Tests skills/worktree/wt.py against throwaway repos in a temp dir.
# Exits non-zero on any failure.
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WT = Path(__file__).resolve().parent.parent / "skills" / "worktree" / "wt.py"
ROOT = Path(tempfile.mkdtemp(prefix="wt-test-")).resolve()
ORIGIN = ROOT / "origin.git"
REPO = ROOT / "myrepo"
WT_BASE = ROOT / "myrepo-wt"
failures = 0


def run(*args, cwd=None):
    return subprocess.run(
        list(args), cwd=cwd or REPO, text=True, capture_output=True, check=False
    )


def g(*args, cwd=None):
    p = run("git", *args, cwd=cwd)
    assert p.returncode == 0, f"git {' '.join(args)}: {p.stderr}"
    return p


def wt(*args, cwd=None):
    return run(sys.executable, str(WT), *args, cwd=cwd)


def expect(name, cond):
    global failures
    if cond:
        print(f"  ok: {name}")
    else:
        print(f"FAIL: {name}", file=sys.stderr)
        failures += 1


def expect_rc(name, proc, code):
    if proc.returncode != code:
        print(f"    ({proc.args[-len(proc.args)+0:] if False else ''}rc={proc.returncode}) stderr: {proc.stderr.strip()[:400]}", file=sys.stderr)
    expect(name, proc.returncode == code)


def commit(path, filename, content, message):
    (path / filename).write_text(content)
    g("add", filename, cwd=path)
    g("commit", "-m", message, cwd=path)


def branch_of(path):
    return g("branch", "--show-current", cwd=path).stdout.strip()


def porcelain_locks(repo):
    return g("worktree", "list", "--porcelain", cwd=repo).stdout


try:
    # --- fixture: bare origin + clone with main and dev ---
    g("init", "--bare", str(ORIGIN), cwd=ROOT)
    g("clone", str(ORIGIN), str(REPO), cwd=ROOT)
    g("config", "user.email", "test@example.com", cwd=REPO)
    g("config", "user.name", "Test", cwd=REPO)
    g("symbolic-ref", "HEAD", "refs/heads/main", cwd=REPO)
    commit(REPO, "file.txt", "base\n", "base")
    g("push", "-u", "origin", "main", cwd=REPO)
    g("branch", "--no-track", "dev", cwd=REPO)
    g("push", "-u", "origin", "dev", cwd=REPO)

    # --- wt new ---
    p = wt("new", "7", "my-feature")
    wt7 = WT_BASE / "7-my-feature"
    expect_rc("wt new happy path", p, 0)
    expect("prints WT_CREATED sentinel", f"WT_CREATED {wt7}" in p.stdout)
    expect("worktree dir created", wt7.is_dir())
    expect("branch is feature/7-my-feature", branch_of(wt7) == "feature/7-my-feature")
    expect(
        "branch has no upstream",
        run("git", "rev-parse", "--abbrev-ref", "@{u}", cwd=wt7).returncode != 0,
    )
    expect("locked devin:pending", "locked devin:pending" in porcelain_locks(REPO))

    p = wt("new", "7", "my-feature")
    expect_rc("wt new same name fails", p, 1)
    expect("collision mentions asking the user", "ask the user" in p.stderr)

    p = wt("new", "abc", "x")
    expect_rc("non-digit issue fails", p, 1)
    p = wt("new", "7", "Bad_Slug")
    expect_rc("bad slug fails", p, 1)

    g("branch", "feature/9-taken", cwd=REPO)
    p = wt("new", "9", "taken")
    expect_rc("existing local branch fails", p, 1)
    expect("no worktree left on branch collision", not (WT_BASE / "9-taken").exists())
    g("branch", "-D", "feature/9-taken", cwd=REPO)

    p = wt("new", "8", "second", cwd=wt7)
    wt8 = WT_BASE / "8-second"
    expect_rc("wt new run from inside a worktree", p, 0)
    expect("creates sibling, not nested", wt8.is_dir() and not (wt7 / "myrepo-wt").exists())

    # --- wt merge-dev ---
    commit(wt7, "feat.txt", "feature\n", "feature commit")
    p = wt("merge-dev", cwd=wt7)
    expect_rc("wt merge-dev happy path", p, 0)
    expect("prints WT_MERGED_DEV", "WT_MERGED_DEV" in p.stdout)
    expect("back on feature branch", branch_of(wt7) == "feature/7-my-feature")
    dev_log = g("log", "dev", "--format=%s", cwd=ORIGIN).stdout
    expect("merge commit pushed to dev", "Merge feature/7-my-feature into dev" in dev_log)
    expect(
        "dev is not checked out in any worktree",
        "branch refs/heads/dev" not in porcelain_locks(REPO),
    )

    # conflict: dev moves a line the feature also changes
    g("switch", "-c", "tmpdev", "origin/dev", cwd=REPO)
    commit(REPO, "file.txt", "dev wins\n", "dev change")
    g("push", "origin", "HEAD:dev", cwd=REPO)
    g("switch", "main", cwd=REPO)
    g("branch", "-D", "tmpdev", cwd=REPO)
    p = wt("new", "10", "conflict")
    wt10 = WT_BASE / "10-conflict"
    commit(wt10, "file.txt", "feature wins\n", "feature change")
    before = g("rev-parse", "dev", cwd=ORIGIN).stdout.strip()
    p = wt("merge-dev", cwd=wt10)
    expect_rc("merge-dev conflict fails", p, 1)
    expect("conflict names the file", "file.txt" in p.stderr)
    expect("still on feature branch after conflict", branch_of(wt10) == "feature/10-conflict")
    expect("no merge in progress", not (Path(g("rev-parse", "--git-dir", cwd=wt10).stdout.strip()) / "MERGE_HEAD").exists())
    expect("origin/dev untouched by conflict", g("rev-parse", "dev", cwd=ORIGIN).stdout.strip() == before)

    # non-ff push rejection retries and succeeds (first push fails in-process)
    p = wt("new", "11", "retry")
    wt11 = WT_BASE / "11-retry"
    commit(wt11, "r.txt", "x\n", "retry commit")
    spec = importlib.util.spec_from_file_location("wtmod", WT)
    wtmod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wtmod)
    real_git, calls = wtmod.git, {"push": 0}

    class FakeResult:
        returncode, stdout, stderr = 1, "", "! [rejected] HEAD -> dev (non-fast-forward)"

    def flaky_git(repo, *args, **kw):
        if args == ("push", "origin", "HEAD:dev") and calls["push"] == 0:
            calls["push"] += 1
            return FakeResult()
        return real_git(repo, *args, **kw)

    wtmod.git = flaky_git
    try:
        sha = wtmod.merge_and_push_dev(wt11, ["feature/11-retry"], "feature/11-retry")
        expect("non-ff push retried to success", bool(sha) and calls["push"] == 1)
        expect("retry leaves feature branch checked out", branch_of(wt11) == "feature/11-retry")
        dev_log = g("log", "dev", "--format=%s", cwd=ORIGIN).stdout
        expect("retry pushed merge to dev", "Merge feature/11-retry into dev" in dev_log)
    except Exception as e:
        expect("non-ff push retried to success", False)
        print(f"    {e}", file=sys.stderr)

    # --- wt done ---
    (wt8 / "dirty.txt").write_text("x")
    p = wt("done", "--path", str(wt8))
    expect_rc("wt done refuses dirty worktree", p, 1)
    (wt8 / "dirty.txt").unlink()

    commit(wt8, "unpushed.txt", "x\n", "unpushed commit")
    p = wt("done", "--path", str(wt8))
    expect_rc("wt done refuses unpushed HEAD", p, 1)
    expect("refusal suggests the pr-head flag", "--allow-unpushed-pr-head" in p.stderr)

    g("push", "-u", "origin", "feature/8-second", cwd=wt8)
    p = wt("done", "--path", str(wt8))
    expect_rc("wt done removes clean pushed worktree", p, 0)
    expect("prints WT_REMOVED", f"WT_REMOVED {wt8}" in p.stdout)
    expect("worktree dir gone", not wt8.exists())
    expect("non-empty wrapper dir kept", WT_BASE.is_dir())

    p = wt("done", "--path", str(wt11), "--delete-branch")
    expect_rc("wt done --delete-branch", p, 0)
    expect(
        "feature branch deleted",
        run("git", "show-ref", "--verify", "--quiet", "refs/heads/feature/11-retry", cwd=REPO).returncode != 0,
    )

    # --sync-dev: post-merge pipeline folds the dev sync into wt done.
    # Advance main first, the way a merged PR would, so the sync has a real
    # main-side merge to make.
    p = wt("new", "13", "sync")
    wt13 = WT_BASE / "13-sync"
    commit(wt13, "s.txt", "x\n", "sync commit")
    g("push", "-u", "origin", "feature/13-sync", cwd=wt13)
    commit(REPO, "main.txt", "shipped\n", "squashed PR merge")
    g("push", "origin", "main", cwd=REPO)
    p = wt("done", "--path", str(wt13), "--sync-dev", "--delete-branch")
    expect_rc("wt done --sync-dev --delete-branch", p, 0)
    dev_log = g("log", "dev", "--format=%s", cwd=ORIGIN).stdout
    expect("sync merged feature into dev", "Merge feature/13-sync into dev" in dev_log)
    expect("sync merged main into dev", "Merge origin/main into dev" in dev_log)
    expect(
        "sync deleted the branch",
        run("git", "show-ref", "--verify", "--quiet", "refs/heads/feature/13-sync", cwd=REPO).returncode != 0,
    )

    # --sync-dev after GitHub auto-deletes the merged remote branch ([gone] upstream).
    p = wt("new", "15", "gone-sync")
    wt15 = WT_BASE / "15-gone-sync"
    commit(wt15, "g.txt", "x\n", "gone sync commit")
    g("push", "-u", "origin", "feature/15-gone-sync", cwd=wt15)
    g("branch", "-D", "feature/15-gone-sync", cwd=ORIGIN)
    commit(REPO, "main2.txt", "shipped\n", "squashed PR merge 2")
    g("push", "origin", "main", cwd=REPO)
    p = wt("done", "--path", str(wt15), "--sync-dev", "--delete-branch")
    expect_rc("wt done --sync-dev accepts [gone] upstream after PR branch deletion", p, 0)
    expect(
        "gone-sync branch deleted",
        run("git", "show-ref", "--verify", "--quiet", "refs/heads/feature/15-gone-sync", cwd=REPO).returncode != 0,
    )

    # --sync-dev still refuses when local unpushed commits sit ahead of a deleted remote branch.
    p = wt("new", "16", "gone-unpushed")
    wt16 = WT_BASE / "16-gone-unpushed"
    commit(wt16, "g16.txt", "x\n", "pushed commit")
    g("push", "-u", "origin", "feature/16-gone-unpushed", cwd=wt16)
    commit(wt16, "g16-local.txt", "y\n", "unpushed local commit")
    g("branch", "-D", "feature/16-gone-unpushed", cwd=ORIGIN)
    p = wt("done", "--path", str(wt16), "--sync-dev", "--delete-branch")
    expect_rc("wt done --sync-dev refuses unpushed local commits on [gone] upstream", p, 1)
    head16 = g("rev-parse", "HEAD", cwd=wt16).stdout.strip()
    p = wt("done", "--path", str(wt16), "--delete-branch", "--allow-unpushed-pr-head", head16)
    expect_rc("wt done cleanup for 16-gone-unpushed", p, 0)

    # wt10's tip was never pushed (conflict aborted the merge): simulate a
    # verified PR head to allow removal.
    head10 = g("rev-parse", "HEAD", cwd=wt10).stdout.strip()
    p = wt("done", "--path", str(wt10), "--allow-unpushed-pr-head", head10)
    expect_rc("wt done with verified pr-head sha", p, 0)
    p = wt("done", "--path", str(wt7))
    expect_rc("wt done last worktree", p, 0)
    expect("empty wrapper dir removed", not WT_BASE.exists())

    # --- wt status ---
    p = wt("new", "14", "status")
    wt14 = WT_BASE / "14-status"
    p = wt("status", "--repo", str(REPO), "--json")
    expect_rc("wt status --json", p, 0)
    data = json.loads(p.stdout)
    entry = next(w for w in data["repos"][0]["worktrees"] if w["path"] == str(wt14))
    expect("status reports branch", entry["branch"] == "feature/14-status")
    expect("status reports lock", entry["locked"] == "devin:pending")
    expect("status reports clean", entry["dirty"] is False)
    expect("status has primary checkout", any(w["primary"] for w in data["repos"][0]["worktrees"]))
    wrapper = data["repos"][0]["wrapper_entries"]
    expect("status lists wrapper entries", any(w["path"] == str(wt14) and w["registered"] for w in wrapper))

    p = wt("status", "--all", str(ROOT), "--json")
    data = json.loads(p.stdout)
    expect("status --all finds the repo", any(r["path"] == str(REPO) for r in data["repos"]))
    wt("done", "--path", str(wt14))
finally:
    shutil.rmtree(ROOT, ignore_errors=True)

if failures > 0:
    print(f"\n{failures} test(s) failed", file=sys.stderr)
    sys.exit(1)
print("\nAll wt tests passed")
