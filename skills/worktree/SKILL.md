---
name: worktree
description: "Session git worktree lifecycle — use whenever starting work that will produce a commit (wt new), merging a feature branch into the dev testing branch (wt merge-dev), or retiring a worktree (wt done, with the post-merge dev sync folded in). Keeps the user's main checkout untouched."
allowed-tools:
  - read
  - grep
  - glob
  - exec
---

`wt` (`skills/worktree/wt.py`, Python 3 stdlib only) is the only sanctioned way
to create, merge, and retire session worktrees. Never run `git worktree add`,
a `dev` checkout, or a hand-built `-wt` path yourself — run `wt`. The rule
this implements is "Worktrees — one per session's change" in `AGENTS.md`.

Resolve the script by its absolute path in the installed plugin (or, when
developing the plugin itself, in the current repo):

```bash
WT="${DEVIN_PLUGIN_ROOT:-$PLUGIN_ROOT}/skills/worktree/wt.py"
python3 "$WT" <subcommand>
```

If `python3` isn't usable (a Windows machine with only `python` or the `py`
launcher, or the Microsoft Store `python3` stub), run it through the
plugin's launcher instead — it probes all three for a real interpreter:

```bash
sh "${DEVIN_PLUGIN_ROOT:-$PLUGIN_ROOT}/hooks/run-py.sh" "$WT" <subcommand>
```

## `wt new <issue> <slug>` — start commit-bound work

Run once, right after creating the GitHub issue and before the first edit:

```bash
python3 "$WT" new 34 worktree-lifecycle --repo /Users/morganwilkinson/Development/<repo>
```

- Creates `<repo>-wt/<issue>-<slug>` beside the repo's main checkout on
  `feature/<issue>-<slug>`, cut from `origin/main` with no upstream.
- Fails with no side effects if the path or branch already exists — that
  means another session may own it; **stop and ask the user**, never adopt it.
- Prints `WT_CREATED <abs-path>`; a hook then locks the worktree to this
  session. Prints the repo profile's `Worktree setup` block when one exists —
  follow it (gitignored files like `.env` don't exist in a new worktree;
  never copy secrets in).

From then on: every `exec` uses the worktree path as `workdir` (or a shell
already cd'd into it), every file edit uses a path under it, and every
subagent task states the worktree path — subagents don't inherit your cwd.

## `wt merge-dev` — merge the feature branch into `dev`

```bash
python3 "$WT" merge-dev            # run with workdir = the worktree
```

- Refuses when the worktree is dirty or mid-merge, or when HEAD is detached.
- Merges on a **detached HEAD** at `origin/dev` and pushes `HEAD:dev` — `dev`
  is never checked out anywhere. Non-fast-forward rejection refetches and
  retries up to 3 times; it never force-pushes. Conflicts abort cleanly back
  to the feature branch: fix them there, then re-run.
- Prints `WT_MERGED_DEV <sha>` on success.

## `wt done` — retire the worktree

**Approval required.** Except when running inside the already-approved
post-merge pipeline, ask the user before calling `wt done` — it deletes
data. Describe the worktree, its branch, and whether the branch is deleted.

```bash
# Normal case: PR merged, post-merge pipeline (run from a workdir OUTSIDE
# the worktree, e.g. the repo's main checkout or ~):
python3 "$WT" done --path <wt> --sync-dev --delete-branch

# Abandoned work (PR closed unmerged), after the user approves removal:
python3 "$WT" done --path <wt> --delete-branch
```

- `--sync-dev` performs the post-merge dev sync first: merges the shipped
  branch and `origin/main` into a detached `origin/dev`, pushes `HEAD:dev`
  (both merges, same order and semantics as the changelog skill section 6 —
  needed because squash merges leave the shipped entries Pending on `dev`).
- Refuses when the worktree is dirty, mid-merge, or HEAD is on no remote ref.
  If HEAD is a verified PR head (`gh pr list --json headRefOid`), pass it as
  `--allow-unpushed-pr-head <sha>`.
- `--delete-branch` runs `git branch -D` on the worktree's own branch only
  (never `main`/`dev`). The approval-gate can't see subprocesses of `wt`, so
  the approval for `wt done` itself is the gate — that's why this skill
  requires asking first.
- Never forced. If removal fails (untracked files, etc.) report it and stop.
- Prints `WT_REMOVED <abs-path>`; the empty `<repo>-wt/` wrapper is removed
  too when it ends up empty.

## `wt status` — inventory for review and cleanup

```bash
python3 "$WT" status --repo /path/to/repo          # one repo
python3 "$WT" status --all ~/Development --json    # every repo (used by worktree-cleanup)
```

Read-only; makes no network calls (fetch first yourself when freshness
matters). Reports per worktree: branch, dirty, ahead/behind, upstream track
(`[gone]` marks a PR merged/closed and remote branch deleted), lock reason,
merge-in-progress, last commit date; plus `<repo>-wt/` wrapper entries and
unregistered dirs.

## Turn-end footer

Every reply that ends a turn while you hold a worktree ends with one line:

```
Worktree: <abs-path> (<branch>, PR #<n> <state>)
```
