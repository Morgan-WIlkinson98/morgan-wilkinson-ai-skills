# Close the changelog lifecycle to prevent orphaned entries

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#56](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/56)
- **Branch:** `feature/56-close-changelog-cycle`

## What changed
Added a `PreToolUse` `changelog-gate` hook (`hooks/changelog-gate.py`) and `validate.mjs` checks that block PRs to `main` carrying uncompiled `changelog/unreleased/*.md` entries, merge-conflict markers, or unresolved `#<n>` placeholders; updated `wt done --sync-dev` to accept `[gone]` upstreams after GitHub auto-deletes a merged branch; and updated the ship procedure (`skills/changelog/SKILL.md` and `AGENTS.md`) to run `wt merge-dev` right after compiling and filling in the PR number so `dev` drops Pending files before merge.

## Why
Orphaned `changelog/unreleased/*.md` files repeatedly survived merges to `main` and accumulated on `dev` whenever an agent forgot to compile, a user merged from GitHub/mobile without returning to the session, or `wt done --sync-dev` aborted on a deleted remote feature branch. These changes close all three leaks with zero extra GitHub Actions minutes.
