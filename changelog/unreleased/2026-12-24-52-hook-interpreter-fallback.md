# Run hooks through an interpreter-probing launcher

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#52](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/52)
- **Branch:** `feature/52-hook-interpreter-fallback`

## What changed
Every `hooks.json` command now invokes its script via a new
`hooks/run-py.sh` launcher, which probes `python3`, `python`, then `py -3`
by actually executing a trivial Python command — not `command -v`, which
the Microsoft Store `python3` stub passes — and caches the winner. A
`.gitattributes` keeps `*.sh` at LF so `sh` can't choke on CRLF checkouts.
`scripts/validate.mjs` verifies every script path a command references,
and the README, deployment checklist, and skills document the fallback.

## Why
On machines where `python3` is the Windows Store stub (or absent), every
hook invocation exited 49 and the fail-open design swallowed it: the
approval gate never blocked, and the worktree hook never bound a
worktree. Hooks now run on any machine with at least one real Python 3.9+
interpreter reachable as `python3`, `python`, or `py -3`.
