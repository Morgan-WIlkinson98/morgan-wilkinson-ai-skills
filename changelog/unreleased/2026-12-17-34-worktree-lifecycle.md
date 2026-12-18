# Per-session git worktree lifecycle (wt, hooks, sweeper)

- **Status:** Pending
- **Type:** Feature
- **Issue:** [#34](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/34)
- **Branch:** `feature/34-worktree-lifecycle`

## What changed

Sessions that will produce commits now work in a dedicated
`<repo>-wt/<issue>-<slug>` worktree instead of the user's main checkout. A new
`wt` script (`worktree` skill) creates the worktree, merges its branch into
`dev` on a detached HEAD, and retires it (`wt done`, which also runs the
post-merge dev sync). A new `worktrees` hook binds each worktree to its
session (`devin:<session-id>` lock), guards the main checkout against stray
writes, nudges once when a worktree's upstream goes `[gone]`, and notices
abandoned worktrees at session start. The approval gate now also covers
`git worktree remove --force` and `git branch -D`, and a `worktree-cleanup`
skill sweeps leftovers with evidence-cited verdicts and one approval batch.

## Why

Sessions were leaving worktrees behind — stale feature worktrees for closed
PRs, persistent `dev` checkouts, and empty `-wt/` wrapper dirs — and most
work happened in the user's main checkout, which the human owns. The
concurrent-sessions rule didn't cover it and wasn't even in this plugin's
AGENTS.md.
