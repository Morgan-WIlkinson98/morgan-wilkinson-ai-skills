# Fix Windows crashes and path handling in wt and hooks

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#50](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/50)
- **Branch:** `feature/50-cp1252-print-crash`

## What changed
`wt.py` and both hooks reconfigure stdout/stderr with `errors="replace"`
and use ASCII punctuation in printed strings, so a status print can never
crash a finished step on a legacy-code-page console (cp1252). The
worktrees hook's `WT_CREATED`/`WT_REMOVED` sentinel regex now captures
paths containing spaces — on machines whose profile path has a space it
previously truncated at the first space and never bound a worktree. `wt
status --json` emits native paths (git's forward slashes were leaking into
comparisons). Test scripts invoke the hook under `sys.executable` instead
of a hardcoded `python3`, so they run on machines without a `python3`
alias.

## Why
`wt merge-dev` exited non-zero on Windows after succeeding because its
status line contained a Unicode arrow cp1252 couldn't encode — a green
operation looked like a failure. Testing the fix surfaced two more
Windows-only breakages in the same code paths: the sentinel regex never
bound worktrees under a spaced profile path (the worktree guard silently
did nothing), and `wt status` path comparisons failed on slash direction.
