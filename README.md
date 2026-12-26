# morgan-wilkinson-ai-skills

A [Devin](https://devin.ai) plugin that ships personal rules and skills to every Devin session — CLI, Devin Desktop, and cloud sessions.

![Plugin structure](docs/diagrams/plugin-structure.svg)

## What it contains

| Path | Type | When it applies |
|------|------|-----------------|
| `.devin-plugin/plugin.json` | Manifest | Plugin metadata; `name` is the `/<plugin>:` namespace |
| `AGENTS.md` | Always-on rule | Injected into the context of every session |
| `rules/coding-behavior.md` | Triggered rule (`model_decision`) | Loaded when the agent decides it is relevant |
| `skills/ui-ux/` | Skill | Available as `/morgan-wilkinson-skills:ui-ux`; invoked for UI work |
| `skills/game-project-plan/` | Skill | Available as `/morgan-wilkinson-skills:game-project-plan`; turns a game idea into a theory-grounded Game Project Plan (vision, loops, characters/scenes, acquisition, retention, platform-specific native features, production roadmap, optional technical plan) |
| `skills/adopt-standards/` | Skill | Available as `/morgan-wilkinson-skills:adopt-standards`; one-time migration of an existing repo to the branch workflow (`dev` as testing branch) and changelog |
| `skills/changelog/` | Skill | Available as `/morgan-wilkinson-skills:changelog`; changelog templates, strict entry format, pre-flight, compile procedures, `changelog.py` (entry check + PR body renderer), and the per-repo CI workflow template |
| `skills/worktree/` | Skill | Available as `/morgan-wilkinson-skills:worktree`; `wt.py` — session worktree lifecycle (`wt new`, `wt merge-dev`, `wt done`, `wt status`) |
| `skills/worktree-cleanup/` | Skill | Available as `/morgan-wilkinson-skills:worktree-cleanup`; sweeps leftover worktrees under `~/Development` with evidence-cited verdicts |
| `skills/video-shorts/` | Skill | Available as `/morgan-wilkinson-skills:video-shorts`; random scripted prompt generator for AI-generated short-form video — four series formats with big scenario banks, emitting AI-Hub-ready Episode scene specs and Video-mode briefs (`roll.py` does the random draw) |
| `hooks.json` + `hooks/approval-gate.py` | Lifecycle hooks | Local sessions (CLI, Devin Desktop); blocks PR merges, `git push` forms that write or delete remote state beyond routine branch pushes (refspecs targeting `main`, remote deletes, force, `--all`/`--mirror`/`--tags`), destructive local deletes (`git worktree remove --force`, `git branch -D`), and GitHub MCP merge/file-write-to-`main` tools unless the current user message is a clear affirmative ("yes", "go ahead", "approved", …) |
| `hooks/worktrees.py` + `hooks/_common.py` | Lifecycle hooks | Session worktree ownership (`devin:<session-id>` locks), heartbeat claims, main-checkout write guard, `[gone]`-upstream nudge, orphan notice |
| `docs/diagrams/` | Documentation | `.d2` sources plus rendered `.svg` output |
| `scripts/validate.mjs` | Tooling | Structural validation, also run in CI |
| `scripts/test-approval-gate.py` | Tooling | Tests for the approval-gate hook, also run in CI |
| `scripts/test-worktrees-hook.py` | Tooling | Tests for the worktrees hook, also run in CI |
| `scripts/test-wt.py` | Tooling | Tests for `wt.py`, also run in CI |

## Install

```bash
devin plugins install Morgan-WIlkinson98/morgan-wilkinson-ai-skills
```

Installation is recorded in the personal plugin manifest in Devin Cloud, so the plugin loads on every signed-in machine and in cloud sessions.

For local development:

```bash
devin plugins install --local .
```

Local installs are linked to the source folder; edits apply on the next session without `devin plugins update`.

## Repository layout

```
.
├── .devin-plugin/
│   └── plugin.json           # plugin manifest
├── .github/workflows/        # CI: validate + render diagrams
├── changelog/unreleased/     # pending changelog entries (one file per change)
├── docs/changelog/           # archived changelog years
├── docs/diagrams/            # D2 sources + rendered .svg
├── hooks/                    # hook scripts referenced by hooks.json (+ _common.py shared state)
├── rules/                    # triggered rules (frontmatter: description + trigger)
├── skills/                   # skills/<name>/SKILL.md + optional resources
├── AGENTS.md                 # always-on rules
├── CHANGELOG.md              # compiled changelog (entries merged to main)
└── hooks.json                # lifecycle hooks
```

## Worktrees hook

`hooks/worktrees.py` keeps one worktree per session's change (`~/Development/<repo>-wt/<issue>-<slug>`, branch `feature/<issue>-<slug>`) enforceable and tidy. The main checkout belongs to the human — the `AGENTS.md` Worktrees rule forbids sessions committing there, and the hook backstops it:

- `PostToolUse` (`exec`) — sees `wt new`'s `WT_CREATED` sentinel and locks the worktree `devin:<session_id>` (durable, survives restart), and unbinds on `WT_REMOVED`.
- `UserPromptSubmit` / `SessionStart` — heartbeat a per-session claim under `~/.local/state/morgan-wilkinson-skills/worktrees/`; on startup, one `additionalContext` notice if stale sessions left worktrees behind.
- `PreToolUse` (`exec`, `edit`, `write`, `apply_patch`, `notebook_edit`) — blocks git writes and file edits aimed at a repo's primary checkout while the session holds a worktree for it, unless the current prompt approved (shared approval-gate state in `hooks/_common.py`). Unresolvable targets are allowed — unknown never blocks.
- `Stop` — one nudge per prompt when an owned worktree's branch upstream is `[gone]` (PR merged/closed), never when `stop_hook_active` or the path was already mentioned.
- `SessionEnd` — records a clean exit in the claim.

No network, no `gh`, every git call ≤2s, fail-open. `wt.py` in `skills/worktree/` is the agent-facing tool: `wt new` / `wt merge-dev` (detached-HEAD merge + `HEAD:dev` push) / `wt done` (`--sync-dev` post-merge sync, `--delete-branch`) / `wt status` (inventory JSON for `worktree-cleanup`).

## Approval-gate hook

`hooks/approval-gate.py` runs on two events:

- `UserPromptSubmit` — records, per session, whether the current message is a clear affirmative ("yes", "go ahead", "push it", "approved", …; case-insensitive). Negations and status questions do not count. State is stored under `$PLUGIN_DATA/approval-gate/` (falls back to the system temp directory).
- `PreToolUse` (`exec`, `mcp_call_tool`, `mcp__*`) — exits `2` (block) for gated actions unless the approval was recorded for the same `prompt_id`. Approval does not carry over to later turns. Gated actions: `gh pr merge`; `git push` forms beyond routine branch pushes (refspecs targeting `main`, remote deletes, force, `--all`/`--mirror`/`--tags`); destructive local deletes (`git worktree remove -f/--force`, `git branch -D`/`--delete --force`); and the GitHub MCP `merge_pull_request`, `push_files`, and `create_or_update_file` tools when they target `main`. Routine pushes of feature/release/`dev` branches and `gh pr create` are ungated.

Requires a working Python 3.9+ interpreter on `PATH`. Every hook command launches via `hooks/run-py.sh`, which probes `python3`, `python`, then `py -3` — a bare `python3` requirement would break on Windows, where `python3` can resolve to the Microsoft Store alias stub that runs nothing. Plugin hooks are best effort and fail open: if the hook fails to load or run, the session continues without it, and the rules in `AGENTS.md` remain the primary control. Verify the hook is loaded with `/hooks` in a session.

## CI

- **Validate plugin** (`.github/workflows/validate.yml`) — on pushes to `main` and `dev` and every pull request: verifies `plugin.json` parses and has a valid `name`, `AGENTS.md` exists, `hooks.json` parses and its referenced scripts exist, every `skills/*/SKILL.md` has `name` + `description` frontmatter, and every `rules/*.md` has `trigger` + `description` frontmatter; then runs the approval-gate, worktrees-hook, and `wt` tests.
- **Check diagrams** (`.github/workflows/diagrams.yml`) — on pull requests and pushes to `main` and `dev` that touch `docs/diagrams/`: installs `d2` pinned to `v0.9.0` (SHA-256 verified), re-renders every `.d2` to `.svg`, and fails if the committed `.svg` files differ. It never pushes, so it works with the protected `main` branch.

## Development

All changes follow the workflow defined in `AGENTS.md`: GitHub issue → session worktree `<repo>-wt/<issue>-<slug>` on `feature/<issue>-<slug>` created by `wt new` from `origin/main` → `wt merge-dev` merges into `dev` (testing branch, no pull request) to test → changelog compiled on the feature branch (or on a `release/<yyyy-mm-dd>` branch cut from `main` that carries several features) → pull request into `main` → explicit human merge approval → `wt done --sync-dev --delete-branch` syncs `dev` and retires the worktree. Merging to `main` is the release — new sessions pick up the plugin at the latest commit on the default branch. Each change adds a Pending entry under `changelog/unreleased/`; see `docs/DEPLOYMENT-CHECKLIST.md` for the post-merge steps.

Diagrams are authored in [D2](https://d2lang.com/) under `docs/diagrams/`; render with `d2` `v0.9.0` and commit the `.svg` alongside the `.d2` source (CI fails if they are out of date). Do not use mermaid.

## License

MIT
