#!/usr/bin/env python3
# wt — the session worktree lifecycle tool (see skills/worktree/SKILL.md).
# Only sanctioned way to create a session worktree (wt new), merge its branch
# into `dev` on a detached HEAD (wt merge-dev), and retire the worktree
# (wt done, optionally doing the post-merge dev sync first). Python 3 stdlib
# only. Prints one sentinel line per completed lifecycle step:
#   WT_CREATED <abs-path> / WT_MERGED_DEV <sha> / WT_REMOVED <abs-path>
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# Windows consoles can run a legacy code page (cp1252): an unencodable
# character in our output -- or git's -- must never crash a finished step.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except AttributeError:
        pass

FAST = 10   # seconds; local git ops
SLOW = 60   # seconds; fetch/push/submodule
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PROTECTED_BRANCHES = {"main", "master", "dev"}
NON_FF = re.compile(r"non-fast-forward|fetch first|stale info")


class WtError(Exception):
    pass


def git(repo, *args, timeout=FAST, ok=(0,)):
    try:
        p = subprocess.run(
            ["git", "-C", str(repo), *args],
            text=True, capture_output=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise WtError(f"git {' '.join(args)} timed out after {timeout}s")
    if p.returncode not in ok:
        msg = (p.stderr or p.stdout).strip()
        raise WtError(f"git {' '.join(args)} failed ({p.returncode}): {msg}")
    return p


def main_checkout(start):
    # --git-common-dir resolves to <main>/.git even inside a linked worktree,
    # so this works no matter where in the repo it is run from.
    try:
        p = subprocess.run(
            ["git", "-C", str(start), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            text=True, capture_output=True, timeout=FAST,
        )
    except subprocess.TimeoutExpired:
        raise WtError("git rev-parse timed out")
    if p.returncode != 0:
        raise WtError(f"{start} is not inside a git repository")
    return Path(p.stdout.strip()).parent


def git_dir(path):
    return Path(git(path, "rev-parse", "--path-format=absolute", "--git-dir").stdout.strip())


def is_linked_worktree(path):
    return git_dir(path) != Path(
        git(path, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
    )


def fetch(repo, *refs):
    try:
        git(repo, "fetch", "origin", *refs, timeout=SLOW)
    except WtError as e:
        if "cannot lock ref" in str(e):
            time.sleep(0.5)
            git(repo, "fetch", "origin", *refs, timeout=SLOW)
        else:
            raise


def merge_in_progress(wt):
    # REBASE_HEAD is not checked: it can linger after a rebase finishes, so
    # the rebase-merge/rebase-apply state dirs are the authoritative signal
    # (same one `git status` uses to report a rebase in progress).
    for ref in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD"):
        if git(wt, "rev-parse", "-q", "--verify", ref, ok=(0, 1)).returncode == 0:
            return True
    gd = git_dir(wt)
    return (gd / "rebase-merge").exists() or (gd / "rebase-apply").exists()


def require_clean(wt):
    if git(wt, "status", "--porcelain").stdout.strip():
        raise WtError(f"{wt} has uncommitted or untracked changes -- commit or stash first")
    if merge_in_progress(wt):
        raise WtError(f"{wt} has a merge/rebase in progress -- finish or abort it first")


def resolve_worktree(path_arg):
    start = Path(path_arg).resolve() if path_arg else Path.cwd()
    p = subprocess.run(
        ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
        text=True, capture_output=True, timeout=FAST,
    )
    if p.returncode != 0:
        raise WtError(f"{start} is not inside a git worktree")
    wt = Path(p.stdout.strip())
    if not is_linked_worktree(wt):
        raise WtError(f"{wt} is a primary checkout, not a linked worktree")
    return wt


def restore_branch(wt, branch):
    try:
        git(wt, "merge", "--abort", ok=(0, 1))
        git(wt, "switch", branch, ok=(0, 1))
    except WtError:
        pass


def merge_and_push_dev(wt, merge_refs, branch):
    # Detach at origin/dev, merge each ref in order, push HEAD:dev. Retries the
    # whole cycle on non-fast-forward rejection; never forces. Always returns
    # HEAD to the feature branch before raising.
    err = ""
    for _ in range(3):
        fetch(wt, "dev")
        git(wt, "switch", "--detach", "origin/dev")
        for ref in merge_refs:
            p = git(wt, "merge", "--no-ff", ref, "-m", f"Merge {ref} into dev", ok=(0, 1))
            if p.returncode != 0:
                files = git(wt, "diff", "--name-only", "--diff-filter=U", ok=(0, 1)).stdout.strip()
                restore_branch(wt, branch)
                raise WtError(
                    f"merge conflict merging {ref} into dev:\n{files}\n"
                    "resolve on the feature branch, then retry"
                )
        sha = git(wt, "rev-parse", "HEAD").stdout.strip()
        p = git(wt, "push", "origin", "HEAD:dev", timeout=SLOW, ok=(0, 1))
        if p.returncode == 0:
            git(wt, "switch", branch)
            return sha
        err = (p.stderr + p.stdout).strip()
        restore_branch(wt, branch)
        if not NON_FF.search(err):
            raise WtError(f"git push origin HEAD:dev failed:\n{err}")
    raise WtError(f"git push origin HEAD:dev rejected after 3 attempts:\n{err}")


def profile_setup(repo):
    roots = [
        os.environ.get("DEVIN_PLUGIN_ROOT"),
        os.environ.get("PLUGIN_ROOT"),
        str(Path(__file__).resolve().parent.parent.parent),
    ]
    for root in roots:
        if not root:
            continue
        rules = Path(root) / "rules" / "repos"
        if not rules.is_dir():
            continue
        for f in sorted(rules.glob("*.md")):
            try:
                head = f.read_text(encoding="utf-8")[:2000]
            except OSError:
                continue
            if str(repo) not in head:
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except OSError:
                return None
            m = re.search(r"^## Worktree setup\n(.*?)(?=^## |\Z)", text, re.M | re.S)
            if m:
                return m.group(1).strip()
            return None
    return None


def cmd_new(args):
    if not args.issue.isdigit():
        raise WtError(f"issue must be digits, got {args.issue!r}")
    slug = args.slug.lower()
    if not SLUG.fullmatch(slug):
        raise WtError(f"slug must match {SLUG.pattern} (lowercase letters, digits, hyphens), got {args.slug!r}")
    name = f"{args.issue}-{slug}"
    branch = f"feature/{name}"
    repo = main_checkout(args.repo or os.getcwd())
    path = repo.parent / f"{repo.name}-wt" / name

    fetch(repo, "main")
    registered = {
        line.split(maxsplit=1)[1]
        for line in git(repo, "worktree", "list", "--porcelain").stdout.splitlines()
        if line.startswith("worktree ")
    }
    if path.exists() or str(path) in registered:
        raise WtError(f"{path} exists; it may belong to another session -- ask the user")
    if git(repo, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}", ok=(0, 1)).returncode == 0:
        raise WtError(f"branch {branch} already exists locally; it may belong to another session -- ask the user")
    if git(repo, "ls-remote", "--heads", "origin", branch, timeout=SLOW).stdout.strip():
        raise WtError(f"branch {branch} already exists on origin; it may belong to another session -- ask the user")

    git(repo, "branch", "--no-track", branch, "origin/main")
    try:
        git(repo, "worktree", "add", "--lock", "--reason", "devin:pending", str(path), branch)
    except WtError:
        git(repo, "branch", "-D", branch, ok=(0, 1))
        raise
    if (path / ".gitmodules").exists():
        git(path, "submodule", "update", "--init", "--recursive", timeout=SLOW)

    print(f"WT_CREATED {path}")
    print(f"Worktree {path} on branch {branch} (cut from origin/main, no upstream).")
    print("Pass this absolute path as `workdir` on every exec and use it for every")
    print("file edit; state it in every subagent task.")
    setup = profile_setup(repo)
    if setup:
        print(f"Worktree setup for {repo.name} (from its repo profile):\n{setup}")


def cmd_merge_dev(args):
    wt = resolve_worktree(args.path)
    require_clean(wt)
    branch = git(wt, "branch", "--show-current").stdout.strip()
    if not branch:
        raise WtError("HEAD is detached; wt merge-dev needs the feature branch checked out")
    try:
        sha = merge_and_push_dev(wt, [branch], branch)
    except Exception:
        restore_branch(wt, branch)
        raise
    print(f"WT_MERGED_DEV {sha}")
    print(f"Merged {branch} into dev and pushed (HEAD:dev -> {sha[:12]}); still on {branch}.")


def cmd_done(args):
    wt = resolve_worktree(args.path)
    repo = main_checkout(wt)
    branch = git(wt, "branch", "--show-current").stdout.strip()
    if args.delete_branch and (not branch or branch in PROTECTED_BRANCHES):
        raise WtError(f"--delete-branch needs this worktree's own feature branch checked out, got {branch or 'detached HEAD'!r}")
    if args.sync_dev and not branch:
        raise WtError("--sync-dev needs the feature branch checked out")
    head = git(wt, "rev-parse", "HEAD").stdout.strip()
    pre_upstream = (
        git(wt, "rev-parse", "--verify", "-q", f"{branch}@{{upstream}}", ok=(0, 1)).stdout.strip()
        if branch
        else ""
    )
    pre_pushed = bool(
        pre_upstream
        and git(wt, "merge-base", "--is-ancestor", head, pre_upstream, ok=(0, 1)).returncode == 0
    )
    try:
        git(repo, "fetch", "--all", "--prune", timeout=SLOW)
    except WtError as e:
        print(f"warning: fetch failed, remote state may be stale: {e}", file=sys.stderr)

    require_clean(wt)
    if not git(wt, "branch", "-r", "--contains", head, ok=(0, 1)).stdout.strip():
        track = (
            git(wt, "for-each-ref", "--format=%(upstream:track)", f"refs/heads/{branch}", ok=(0, 1)).stdout.strip()
            if branch
            else ""
        )
        if args.allow_unpushed_pr_head != head and not (
            args.sync_dev and track == "[gone]" and pre_pushed
        ):
            raise WtError(
                f"HEAD {head[:12]} is not on any remote ref. If it is the head of an open or "
                f"merged PR, verify with gh and re-run with --allow-unpushed-pr-head {head}"
            )

    if args.sync_dev:
        merge_and_push_dev(wt, [branch, "origin/main"], branch)

    if str(Path.cwd()).startswith(str(wt)):
        print(f"warning: this process's cwd is inside {wt}; use a workdir outside it afterwards.", file=sys.stderr)
    # Unlock only when actually locked: `git worktree unlock` exits 128 on an
    # unlocked worktree, and worktrees created before/outside `wt new` have
    # no lock at all.
    locked = {
        os.path.realpath(e["path"])
        for e in worktree_list(repo)
        if e.get("locked") is not None
    }
    if os.path.realpath(wt) in locked:
        git(repo, "worktree", "unlock", str(wt))
    git(repo, "worktree", "remove", str(wt))
    if args.delete_branch:
        git(repo, "branch", "-D", branch)
    if wt.parent.name.endswith("-wt") or wt.parent.name == ".worktrees":
        try:
            os.rmdir(wt.parent)
        except OSError:
            pass
    print(f"WT_REMOVED {wt}")
    print(f"Removed worktree {wt}" + (f" and branch {branch}." if args.delete_branch else "."))


def describe(repo, entry):
    p = Path(entry["path"])
    branch = entry.get("branch", "").removeprefix("refs/heads/")
    info = {
        "path": entry["path"],
        "branch": branch or None,
        "detached": entry.get("detached", False),
        "locked": entry.get("locked"),
        "prunable": entry.get("prunable"),
        "exists": p.is_dir(),
        "primary": p == repo,
        "legacy_in_repo": ".worktrees" in p.parts and p.parent.name == ".worktrees",
    }
    if not p.is_dir():
        return info
    try:
        info["dirty"] = bool(git(p, "status", "--porcelain", ok=(0, 1)).stdout.strip())
        info["merge_in_progress"] = merge_in_progress(p)
        info["last_commit"] = git(p, "log", "-1", "--format=%cI", ok=(0, 1)).stdout.strip() or None
        track = git(
            p, "for-each-ref", "--format=%(upstream)%09%(upstream:track)",
            f"refs/heads/{branch}", ok=(0, 1),
        ).stdout.strip()
        upstream, _, tr = track.partition("\t")
        info["upstream"] = upstream or None
        info["upstream_track"] = tr.strip() or None
        if upstream:
            counts = git(p, "rev-list", "--left-right", "--count", f"HEAD...{upstream}", ok=(0, 1)).stdout.split()
            info["ahead"], info["behind"] = int(counts[0]), int(counts[1])
    except WtError as e:
        info["error"] = str(e)
    return info


def worktree_list(repo):
    entries, cur = [], {}
    for line in git(repo, "worktree", "list", "--porcelain").stdout.splitlines() + [""]:
        if line.startswith("worktree "):
            cur = {"path": str(Path(line.split(maxsplit=1)[1]))}
            entries.append(cur)
        elif line.startswith("branch "):
            cur["branch"] = line.split(maxsplit=1)[1]
        elif line == "detached":
            cur["detached"] = True
        elif line.startswith("locked"):
            cur["locked"] = line.split(maxsplit=1)[1] if " " in line else ""
        elif line.startswith("prunable"):
            cur["prunable"] = line.split(maxsplit=1)[1] if " " in line else ""
    return entries


def cmd_status(args):
    repos, unregistered = [], []
    if args.all:
        root = Path(args.all).expanduser()
        repos = [d for d in sorted(root.iterdir()) if d.is_dir() and (d / ".git").is_dir()]
        known = {r.name for r in repos}
        unregistered = [
            str(d) for d in sorted(root.iterdir())
            if d.is_dir() and d.name.endswith("-wt") and d.name[:-3] not in known
        ]
    else:
        repos = [main_checkout(args.repo or os.getcwd())]

    out = {"repos": [], "unregistered_dirs": unregistered}
    for repo in repos:
        entries = worktree_list(repo)
        registered = {Path(e["path"]).resolve() for e in entries}
        wrapper = repo.parent / f"{repo.name}-wt"
        wrappers = []
        if wrapper.is_dir():
            for child in sorted(wrapper.iterdir()):
                wrappers.append({
                    "path": str(child),
                    "registered": child.resolve() in registered,
                    "empty": child.is_dir() and not any(child.iterdir()),
                })
        out["repos"].append({
            "path": str(repo),
            "worktrees": [describe(repo, e) for e in entries],
            "wrapper_dir": str(wrapper) if wrapper.is_dir() else None,
            "wrapper_entries": wrappers,
        })

    if args.json:
        print(json.dumps(out, indent=2))
        return
    for r in out["repos"]:
        print(f"{r['path']}")
        for w in r["worktrees"]:
            flag = " [primary]" if w["primary"] else ""
            print(f"  {w['path']}{flag}")
            print(
                f"    branch={w.get('branch') or '(detached)'} dirty={w.get('dirty')} "
                f"upstream={w.get('upstream') or '-'} track={w.get('upstream_track') or '-'} "
                f"ahead/behind={w.get('ahead', '-')}/{w.get('behind', '-')}"
            )
            print(
                f"    locked={w.get('locked')} prunable={w.get('prunable')} "
                f"merge_in_progress={w.get('merge_in_progress')} last_commit={w.get('last_commit')}"
            )
        for w in r["wrapper_entries"]:
            state = "empty" if w["empty"] else ("registered" if w["registered"] else "UNREGISTERED")
            print(f"  wrapper: {w['path']} [{state}]")
    for d in out["unregistered_dirs"]:
        print(f"unregistered: {d}")


def main():
    ap = argparse.ArgumentParser(prog="wt", description="Session worktree lifecycle (see skills/worktree/SKILL.md)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("new", help="create a session worktree <repo>-wt/<issue>-<slug>")
    p.add_argument("issue")
    p.add_argument("slug")
    p.add_argument("--repo")
    p.set_defaults(f=cmd_new)

    p = sub.add_parser("merge-dev", help="merge this worktree's branch into dev (detached HEAD, HEAD:dev push)")
    p.add_argument("--path")
    p.set_defaults(f=cmd_merge_dev)

    p = sub.add_parser("done", help="retire a worktree (approval required -- see SKILL.md)")
    p.add_argument("--path")
    p.add_argument("--delete-branch", action="store_true")
    p.add_argument("--sync-dev", action="store_true",
                   help="post-merge pipeline: merge branch + origin/main into dev on a detached HEAD and push first")
    p.add_argument("--allow-unpushed-pr-head", metavar="SHA",
                   help="allow removal when HEAD is this sha (a verified PR head not on any remote ref)")
    p.set_defaults(f=cmd_done)

    p = sub.add_parser("status", help="read-only worktree inventory")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--repo")
    src.add_argument("--all")
    p.add_argument("--json", action="store_true")
    p.set_defaults(f=cmd_status)

    args = ap.parse_args()
    try:
        args.f(args)
    except WtError as e:
        sys.stderr.write(f"wt: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
