---
name: changelog
description: "Changelog standard for every repo — bootstrap CHANGELOG.md and changelog/unreleased/, add a Pending entry for each feature or fix, summarize pending entries during pre-flight, compile entries to Approved on the feature or release branch being shipped to main (with yearly archives), and sync the dev testing branch after a merge."
allowed-tools:
  - read
  - grep
  - glob
  - edit
  - write
  - exec
---

Every repo keeps a changelog in two parts:

| Path | Contents | Status |
|------|----------|--------|
| `changelog/unreleased/` | One file per in-flight change | Pending |
| `CHANGELOG.md` | Compiled entries merged to `main`, current year only | Approved |
| `docs/changelog/<yyyy>.md` | Compiled entries from previous years | Approved |

An entry is Pending while it lives on a feature branch or `dev` (the testing branch). It is compiled to Approved on the branch being shipped — the feature branch, or a `release/<yyyy-mm-dd>` branch carrying several features — just before that branch's PR to `main`, and reaches `main` only when the PR is merged. Never compile entries on `dev`.

## 1. Bootstrap (repo has no changelog)

Create on the current feature branch, as part of the first change that needs an entry:

- `CHANGELOG.md` from the template in section 5.
- `changelog/unreleased/.gitkeep` (empty file, keeps the folder when no entries are pending).

## 2. Add an entry (every feature, fix, or user-visible change)

1. Create exactly one file per branch: `changelog/unreleased/<yyyy-mm-dd>-<issue-number>-<short-slug>.md`. The date is the day the entry is created. Use the issue number from the GitHub issue for the work; omit the `<issue-number>-` segment only when there is no issue.
2. Fill it from the entry template in section 4. Status is always `Pending`.
3. The PR to `main` does not exist while the entry is Pending, so the entry has no PR link. The compile adds the PR and Files changed links once the PR is opened.
4. If the branch's scope changes, update the entry before merging into `dev` or opening the PR — the entry must describe what the branch actually does.
5. All links must be clickable: issue, commit, and PR links are full `https://github.com/<owner>/<repo>/...` URLs (GitHub does not autolink `#41` inside `.md` files).
6. The entry must satisfy the strict format in section 4. Validate it before every `wt merge-dev` and before compiling — the command checks the committed branch (`HEAD`), not uncommitted files, and must pass:
   ```bash
   CL="${DEVIN_PLUGIN_ROOT:-$PLUGIN_ROOT}/skills/changelog/changelog.py"
   python3 "$CL" check --mode pending        # run in the worktree
   ```

`Type` is one of: `Feature`, `Fix`, `Change`, `Removal`, `Security`.

## 3. Pre-flight summary (uncommitted or pending work found)

When the pre-flight check in AGENTS.md finds uncommitted, untracked, unpushed, or stashed work:

1. List `changelog/unreleased/` (both committed files and any uncommitted ones in the working tree). Read each entry's title.
2. If the repo has no `changelog/unreleased/`, read the top of `CHANGELOG.md` for any `Pending` entries instead.
3. Report to the user and stop:

   > You have a pending changelog entry for **<title>** (`changelog/unreleased/<file>`) and **<N>** uncommitted files:
   > - `<path>` (modified / untracked / staged / deleted)
   > - ...
   >
   > How do you want to handle these before I start?

   If there is no pending entry, say "No pending changelog entry describes these changes." Never commit, stash, discard, or work around the files on your own.

## 4. Entry template — `changelog/unreleased/<yyyy-mm-dd>-<issue>-<slug>.md`

```markdown
# <Short imperative title>

- **Status:** Pending
- **Type:** Feature
- **Issue:** [#<n>](https://github.com/<owner>/<repo>/issues/<n>)
- **Branch:** `feature/<branch-name>`

## What changed
<One or two sentences describing the behavior change from the user's point of view.>

## Why
<The problem this solves or the reason for the change.>

## Approach
<Optional. Key implementation decisions and alternatives rejected.>

## How to test
<Exact steps or commands, the expected result, and any links or test data.>

## Review focus
<Optional. Risky, subtle, or uncertain parts a reviewer should look at.>
```

### Entry format (strict)

`changelog.py check` enforces exactly these rules; an entry that breaks one is invalid.

**File name.** `<yyyy-mm-dd>-<issue>-<slug>.md`, or `<yyyy-mm-dd>-<slug>.md` when there is no issue. The date is a real calendar date. `<issue>` is digits. `<slug>` is lowercase letters and digits in hyphen-separated groups (`[a-z0-9]+(-[a-z0-9]+)*`).

**Lines 1–7.** Exactly, in this order (trailing whitespace and CRLF line endings are ignored):

1. `# <title>` — a non-empty, single-line title.
2. blank
3. `- **Status:** Pending`
4. `- **Type:** <Feature|Fix|Change|Removal|Security>`
5. `- **Issue:** [#<n>](https://github.com/<owner>/<repo>/issues/<n>)` with the same `<n>` in the text and the URL, or `- **Issue:** none`. The file name's `<issue>` segment equals `<n>`, and is absent when the issue is `none`.
6. ``- **Branch:** `feature/<name>` `` — the feature branch the entry belongs to. No other field lines (a `Pull request` line is added only by the compile).
7. blank

**Sections.** After line 7 only `## ` sections, in this order:

| Section | Required | Content |
|---|---|---|
| `## What changed` | yes | one paragraph — no blank lines, no lists (it compiles to one line) |
| `## Why` | yes | one paragraph — same rule |
| `## Approach` | no | any Markdown |
| `## How to test` | yes, for entries dated 2026-12-26 or later | any Markdown |
| `## Review focus` | no | any Markdown |

No other `## ` headings, no duplicates, no empty sections, no second `# ` heading. Headings inside fenced code blocks are content, not sections; `###` and deeper headings are allowed inside sections.

**Branch ownership.** A branch's own entries are the files *added* under `changelog/unreleased/` between the merge base with `main` and the branch head (`git diff --no-renames --diff-filter=A`). Entries that already exist at the merge base — including stale Pending entries left on `main` — belong to other branches and are never counted.

- A `feature/[<issue>-]<slug>` branch owns **exactly one** entry. Its `Branch` line equals the branch name, the branch's `<slug>` equals the file name's `<slug>`, and when the branch name has an `<issue>` segment it equals the file name's.
- A `release/<yyyy-mm-dd>[-<n>]` branch owns **one or more** entries — one per feature merged into it; each keeps its feature branch in its `Branch` line, and that feature branch name must match its file name by the same rule.
- Entries are valid only on `feature/*` and `release/*` branches.

**Modes.** `check --mode pending` validates the owned entries still in `changelog/unreleased/`. `check --mode shipped` validates a compiled branch: each owned entry was added and later deleted in a regular (non-merge) commit, its last version before deletion passes the rules above, and the branch adds a matching compiled block to `CHANGELOG.md` — heading `### <file-name date> — <title>`, the Status/Type/Issue lines, a `Pull request` line whose three numbers are all the `<n>` placeholder or the PR number (`--pr`), and `**What changed:**`/`**Why:**` text equal to the entry's sections (whitespace-normalized). `--mode auto` (the default) picks pending when owned entries remain, otherwise shipped.

## 5. `CHANGELOG.md` template

```markdown
# Changelog

Changes merged to `main`, newest first. Changes still in progress are in
[changelog/unreleased/](changelog/unreleased/) with status Pending.

**Archives:** none yet

## <yyyy>
```

A compiled entry inside the year section looks like:

```markdown
### <yyyy-mm-dd> — <Title>

- **Status:** Approved
- **Type:** <Type>
- **Issue:** [#<n>](https://github.com/<owner>/<repo>/issues/<n>)
- **Pull request:** [#<n>](https://github.com/<owner>/<repo>/pull/<n>) · [Files changed](https://github.com/<owner>/<repo>/pull/<n>/files)

**What changed:** <text from the entry>

**Why:** <text from the entry>
```

The heading date is the entry's file-name date. The PR is the one that carried the entry to `main` — the feature PR, or the release PR when several features shipped together. The `Branch` line is dropped.

## 6. Ship to `main` and sync `dev`

`dev` is a testing branch: features are merged into it to be tested, it is never merged into `main`, nothing branches from it, and it is never reset unless the user says so. Shipping happens from the feature branch itself, or from a release branch when several features go together. For a single feature, run automatically once the feature branch is finished and merged into `dev`; for a release, run when the user asks to ship several features together.

**Choose the branch to ship**

- **Single feature:** the feature branch, in its session worktree. Update it with `git fetch --all --prune && git switch feature/<name> && git merge --no-ff origin/main`.
- **Several features:** in the session worktree, `git switch -c release/<yyyy-mm-dd> --no-track origin/main`, then `git merge --no-ff feature/<name>` for each feature the user chose (list the Pending entries on `dev` to help them choose). Use `release/<yyyy-mm-dd>-2`, `-3`, … for further releases on the same day.

**Compile on the shipped branch**

1. If `changelog/unreleased/` has no entry files, tell the user there is nothing to ship and stop. Run `python3 "$CL" check --mode pending` (section 2); if it fails, fix the entries before compiling. After the compile commit, `python3 "$CL" check --mode shipped` must pass.
2. Archive first: if `CHANGELOG.md` contains a `## <yyyy>` section older than the current year, move that whole section into `docs/changelog/<yyyy>.md` (title `# Changelog — <yyyy>`), and update the **Archives** line with a link to it, newest year first.
3. Ensure a `## <current yyyy>` section exists directly below the header.
4. Process the entry files on this branch in ascending file-name order. Insert each one at the top of the current year section in the compiled format, so the newest entry ends up first, with `<n>` as the placeholder PR number.
5. Delete each compiled entry file; keep `changelog/unreleased/.gitkeep`.
6. Commit: `docs(changelog): compile <feature-name | release yyyy-mm-dd>`.
7. Push the branch and open the PR to `main` — no approval needed; branch pushes and PR creation are pipeline steps (AGENTS.md, "Pull requests"). The `changelog-gate` `PreToolUse` hook enforces this by blocking `gh pr create` (targeting `main`) and `gh pr merge` whenever any `.md` file remains in `changelog/unreleased/` or `CHANGELOG.md` has merge-conflict markers (and blocks `gh pr merge` if `#<n>` placeholders remain). Show the user the compiled diff (and, for a release, the list of features it carries) and report the PR link. The description follows the PR rules in AGENTS.md; a release PR inlines the full compiled text of every entry it ships (the compiled format from section 5 minus the Status line) — linking to CHANGELOG.md or to the entry files is not a substitute. The same applies to any release surface: GitHub Release notes, tag messages.
8. After the PR is opened, replace the placeholder PR number in the compiled links in a follow-up commit on the same branch, push the branch, and immediately run `wt merge-dev` in the worktree. Merging the compiled branch into `dev` right away removes the Pending file from `dev` *before* the PR is merged — so even if the user merges from GitHub/mobile without returning to the session, no orphaned entry is left behind on `dev`. If `wt merge-dev` conflicts on `CHANGELOG.md` because another open PR already compiled at the top of `dev`, leave `dev` untouched until one PR merges to `main`, then resolve `CHANGELOG.md` against `origin/main` (step 9) and re-run `wt merge-dev`.
9. The user merges the PR (or explicitly tells you to). If another PR to `main` merged first, `CHANGELOG.md` will conflict: merge `origin/main` into the branch, keep both entries with the newest first, push, and re-run `wt merge-dev`.

**After the PR is merged — sync `dev` and retire the worktree**

1. Run, from a `workdir` **outside** the worktree (the repo's main checkout or `~` — the worktree is being deleted under you; `wt done` runs `git fetch --all --prune` itself after verifying `HEAD` was pushed to `@{upstream}`):
   ```
   python3 "$WT" done --path <worktree> --sync-dev --delete-branch
   (`python` or `py -3` where `python3` isn't usable — or `sh
   "${DEVIN_PLUGIN_ROOT:-$PLUGIN_ROOT}/hooks/run-py.sh" "$WT" ...`)
   ```
   (`$WT` = the `worktree` skill's `wt.py`; the worktree is the one that held the shipped branch.) `wt done` merges the shipped branch into `dev`, merges `main` into `dev`, and pushes `HEAD:dev` — all on a detached HEAD at `origin/dev`, so `dev` is never checked out anywhere — then removes the worktree and deletes the shipped branch. All in the same turn as the merge, without asking again (AGENTS.md, "Merging — post-merge checklist").
   If the local shipped branch is missing (its worktree was already removed), recreate it from the PR's head commit (`gh pr view <n> --json headRefOid`) before running `wt done`.
   Both merges are required. `main` only accepts squash or rebase merges, so the squash commit on `main` does not carry the compile commit's deletions to `dev`: merging only `main` leaves the shipped entry files on `dev` as Pending. Merging the shipped branch first applies the deletions and the compiled `CHANGELOG.md`; merging `main` afterwards keeps `dev` in step with `main`. If either merge conflicts, `wt` aborts, reports the conflicted files, and removes nothing — stop and show the user the conflict.
3. Verify the sync afterwards:
   - `git fetch origin dev && git diff origin/main origin/dev -- CHANGELOG.md` is empty.
   - The only files left in `dev`'s `changelog/unreleased/` belong to features still being tested (`git ls-tree --name-only origin/dev changelog/unreleased/`).
4. If the session's worktree is gone and the session itself is over, nothing remains to clean — GitHub removed the remote branch on merge. Then run the repo's `docs/DEPLOYMENT-CHECKLIST.md` if it has one.

Never push to `main` directly, merge `dev` into `main`, or bypass branch protection.

## 7. PR body — rendered from the entries

Every PR to `main` uses the body that `changelog.py pr-body` renders from the branch's own entries, so every PR has the same structure. Render it after the compile (it reads the entries from the branch history) and pass it to `gh pr create --body-file`:

```bash
python3 "$CL" pr-body > /tmp/pr-body.md     # run in the worktree
```

The rendered body is the PR description required by AGENTS.md ("Pull requests"). After the PR exists, re-render with `--pr <n>` and update the description together with the placeholder replacement (`gh pr edit <n> --body-file …`). Add screenshots or extra notes below the rendered body; never rewrite the rendered sections by hand — fix the entry instead.

**Feature branch** (one entry):

| Section | Source |
|---|---|
| `## Summary` | `## What changed` |
| `## Why` | `## Why`, then `Closes #<n>` (or `Closes <owner>/<repo>#<n>` for an issue in another repo) when the entry has an issue |
| `## Approach` | `## Approach` — omitted when the entry has none |
| `## How to test` | `## How to test` |
| `## Review focus` | `## Review focus` — omitted when the entry has none |
| `## Changelog` | the compiled block (section 5) without its Status line |
| `## Checklist` | fixed: tests, docs, migrations/rollback, security/permissions — unchecked boxes |

**Release branch** (several entries, in file-name order): `## Summary` lists `- **<title>** — <What changed>` per feature; `## Features` has one `### <title>` per feature with `#### Why` (plus `Closes …`), `#### Approach`, `#### How to test`, `#### Review focus`; `## Changelog` inlines every compiled block without its Status line; then `## Checklist`.

## 8. CI check in each repo

Agent hooks only run in agent sessions, so each repo also checks PRs in CI. Install (the `adopt-standards` skill does this):

- `skills/changelog/changelog.py` → `.github/scripts/changelog.py` (a vendored copy — CI never downloads code at run time; re-copy to update).
- `skills/changelog/changelog-entry.yml` → `.github/workflows/changelog-entry.yml`. It runs `changelog.py check --mode shipped --pr <n>` on every PR to `main`. The `skip-changelog` label skips it, for PRs that genuinely carry no change entry (for example dependency bots).
