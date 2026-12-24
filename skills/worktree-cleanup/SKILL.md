---
name: worktree-cleanup
description: "Review and retire leftover git worktrees under ~/Development — inventory, evidence-cited verdicts, one approval batch, re-verified execution. Invoke when worktrees look stale, when a session-start notice reports abandoned worktrees, or when the user asks to clean up."
allowed-tools:
  - read
  - grep
  - glob
  - exec
---

The sweeper. Inventories every worktree under `~/Development`, assigns each a
verdict with cited evidence, asks the user **once** for a batch of numbered
removals, then re-verifies each approved row immediately before acting.

Removal paths: `wt done` (the `worktree` skill's `wt.py`), `git worktree
prune`, `os.rmdir` for empty wrappers. **Never** `rm -rf`, never
`git worktree remove --force`, never `git branch -D` outside `wt done`, and
remote-branch deletion is always a separate gated question (default: no).

## 1. Inventory

```bash
python3 "$WT" status --all ~/Development --json   # or python / py -3 where python3 isn't usable
```

(`$WT` = the `worktree` skill's `wt.py`.) `wt status` makes no network calls —
refresh remotes yourself first: for each repo that has worktrees,
`git -C <repo> fetch --all --prune` (retry once on lock failures), then **one**
`gh pr list --repo <owner/repo> --state all --json number,state,headRefName,headRefOid,mergedAt --limit 200` per repo with worktrees whose branch isn't `main`/`dev`.

Then read the liveness claims — `~/.local/state/morgan-wilkinson-skills/worktrees/*.json`
(one per session: `session_id`, `last_seen`, `ended`, `worktrees[]`). A
worktree whose `git worktree list` lock reason is `devin:<session_id>` is
owned by the claim with that session id.

## 2. Verdicts — first match wins

| # | Condition | Verdict |
|---|-----------|---------|
| 1 | merge/rebase in progress, or detached HEAD with commits not on any branch | INSPECT (offer `git merge --abort` separately) |
| 2 | dirty | KEEP |
| 3 | commits not on any remote ref and HEAD ≠ any PR `headRefOid` | KEEP (only copy) |
| 4 | lock `devin:<sid>` whose claim has `last_seen` < 24 h ago and no `ended` | KEEP (owned by live session) |
| 5 | open PR | KEEP |
| 6 | merged PR and HEAD == its `headRefOid` | REMOVE worktree + `branch -D` (recoverable via `refs/pull/N/head`) |
| 7 | closed-unmerged PR and HEAD == `headRefOid` | ABANDONED → ask; remote-branch delete is a separate gated question, default no |
| 8 | no PR, pushed & in sync, last commit > 14 days | STALE → ask |
| 9 | checks out `dev`/`main` (legacy) and passes 2–3 | LEGACY → remove OK, unless a process has cwd inside (`lsof -a -d cwd` filtered by path) → KEEP |
| 10 | `prunable` (dir gone) | `git worktree prune` (unlock first if locked; report) |
| — | empty `-wt/` dirs (incl. nested) | `rmdir` candidates |

## 3. Report — one table, cited evidence

Every row cites its evidence and the command it came from:

```
Worktree sweep — <date> (sources: git worktree list --porcelain ×N, gh pr list ×N, claims dir)
 #  Worktree                                  Branch               Evidence                                     Verdict
 1  morganwilkinson-native-wt/handoff-doc    feature/handoff-doc  PR #4 closed unmerged; clean; HEAD = PR head REMOVE local? (remote kept)
 2  finance-mcp-wt/dev                       dev                  legacy; clean; no process cwd inside          LEGACY → remove?
 ...

Remove which? ("1,2,4", "all proposed", "none"). Remote branch deletion for #1 is a separate question.
```

## 4. Execute approved rows only

Approval covers **only** the numbers the user named. For each approved row,
**re-check its state immediately before acting** (dirty? moved? locked by a
now-live session?) — if anything changed, skip that row and report why.

- Rows 6/7: `python3 "$WT" done --path <wt> --delete-branch`
  (`--allow-unpushed-pr-head <oid>` when HEAD isn't on a remote ref but
  equals a verified PR head). `wt done` itself was approved by the batch
  answer.
- Row 9: `wt done --path <wt>` (no `--delete-branch` — never delete
  `dev`/`main`).
- Row 10: `git worktree unlock <path>` if locked, then `git worktree prune`.
- Empty wrappers: `os.rmdir` — it fails on non-empty dirs, which is the
  point; re-check emptiness first.

Stop at the first unexpected failure and report — do not plow through the
rest of the batch.
