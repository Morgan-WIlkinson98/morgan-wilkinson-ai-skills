# Make changelog entries strict and render PR bodies from them

- **Status:** Pending
- **Type:** Feature
- **Issue:** [#58](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/58)
- **Branch:** `feature/58-strict-changelog-entries`

## What changed
The changelog skill now defines a strict, machine-checkable entry format (file name, field lines, ordered sections including a required How to test), identifies a branch's own entries by what it added since the merge base with main, and ships `changelog.py` to check entries and render every PR body to main from them, plus a CI workflow template that repos install through adopt-standards.

## Why
The one-entry-per-branch rule was prose only: an audit of 23 live feature branches found branches with no entry, entries belonging to other issues, and stale Pending entries on main that every new branch inherits, and entries lacked the testing content PR descriptions need, so PR bodies could not be generated from them.

## Approach
`changelog.py` is Python 3 stdlib like `wt.py`. Entries dated before 2026-12-26 may omit How to test so in-flight entries stay valid. The compiled CHANGELOG.md format is unchanged. Repos get a vendored copy of the script so CI never downloads code at run time. Edits avoid the lines PR #57 changes so both PRs merge independently.

## How to test
1. `python3 scripts/test-changelog.py` — all cases pass.
2. In this worktree: `python3 skills/changelog/changelog.py check --mode pending` passes; after the compile commit, `--mode shipped` passes.
3. `python3 skills/changelog/changelog.py pr-body` prints the PR body for this branch.

## Review focus
The strict-format rules in the changelog skill section 4 and their implementation in `parse_entry` and `discover`, especially branch ownership via the merge base and the shipped-mode history lookup.
