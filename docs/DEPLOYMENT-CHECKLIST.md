# Deployment checklist

Merging to `main` is the release: new sessions load the plugin at the latest commit on the default branch.

## One-time setup

- [ ] `dev` testing branch exists on `origin` (created from `main`).

## Ship to `main`

`main` is protected by the organization ruleset "Protect default branch - PR required" (PR required, squash or rebase only, linear history, no bypass). `dev` is a testing branch and is never merged into `main`.

1. Ship a single feature from its feature branch, or several from `release/<yyyy-mm-dd>` cut from `main`; compile the changelog on that branch (`changelog` skill, section 6).
2. Open the PR to `main`; the user merges it.

## After every merge to `main`

1. Sync `dev` and retire the worktree: `wt done --sync-dev --delete-branch` from a `workdir` outside the worktree (`changelog` skill, section 6).
2. Confirm the **Validate plugin** workflow passed on `main`.
3. If `docs/diagrams/` changed, confirm the **Check diagrams** workflow passed.
4. Refresh the installed plugin: `devin plugins update morgan-wilkinson-skills`.
5. In a new session, verify:
   - A working Python 3 interpreter resolves — `python3 --version`, `python --version`, or `py -3 --version` (the hook launcher `hooks/run-py.sh` probes all three; watch for the Microsoft Store `python3` stub, which fails).
   - `devin plugins info morgan-wilkinson-skills` lists the `adopt-standards`, `changelog`, `ui-ux`, `worktree`, and `worktree-cleanup` skills, the `coding-behavior` rule, and the hooks.
   - `/hooks` shows the `UserPromptSubmit` and `PreToolUse` approval-gate hooks, the `PreToolUse` changelog-gate hook, and the worktrees hook on all six events (`UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `SessionStart`, `Stop`, `SessionEnd`).
   - Asking the agent to run `git push origin main --dry-run` without an affirmative reply in the same message is blocked by the approval gate, while `git push origin <feature-branch> --dry-run` goes through unblocked.
   - In a scratch repo, `wt new <issue> <slug>` creates a sibling `<repo>-wt/<issue>-<slug>` worktree locked `devin:<session-id>` (check `git worktree list --porcelain`).
   - Attempting a commit or file edit in that repo's main checkout is blocked by the worktree guard, while the same operation inside the worktree goes through.
   - Ending a turn normally is **not** blocked by the Stop hook.
