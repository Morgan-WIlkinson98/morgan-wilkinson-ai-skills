# Morgan's Global Rules

These rules apply to every repo and every session. Where they conflict with
project-level rules or other imported conventions, these rules take
precedence — except that a repo's own security, compliance, or licensing
policies always win.

When working in a repo, apply `rules/repos/<repo-name>.md` if it exists —
repo profiles hold that repo's operational context.

## Pre-flight — before starting any work in a repo

Run these checks before making any change, and again before resuming work
after the user has been away or another agent may have run:

1. `git fetch --all --prune`
2. Current branch: `git branch --show-current`
3. Working tree: `git status --porcelain=v1 --untracked-files=all`
   (staged, unstaged, and untracked files)
4. Unpushed commits: `git log --oneline @{upstream}..HEAD` (note when the
   branch has no upstream)
5. Stashes: `git stash list`

If any check finds uncommitted, untracked, unpushed, or stashed work:

- **In the main checkout** — that state belongs to the human (or to a
  session that broke the Worktrees rule). Report it — "You have a pending
  changelog entry for <title> and <N> uncommitted files" with the file
  list — then carry on with your own worktree. Never commit, stash,
  discard, or work around those files on your own.
- **In your own session worktree** (when resuming one) — **stop before
  doing anything else**, run the same report, and ask the user what to do
  with the files; they may belong to an earlier turn waiting for review.

Either way, first read the pending changelog entries (`changelog/unreleased/`,
or `CHANGELOG.md` if that folder doesn't exist) so the report names them.
The `changelog` skill has the exact report format.

## Facts only — never guess (HARD RULE)

Every claim, URL, path, command output, status, and answer must be verified
against a real source before stating it: run the command, read the file,
query the API, check the git state. Never assert anything from assumption,
memory, or what "probably" is — not even small details like URLs or flag
names. If verification isn't possible, say so explicitly instead of guessing.
When a stated fact turns out wrong, correct it and name the real source.

## Conversation is not a work order

- When the user's message is feedback, a complaint, a question, or
  discussion, answer it and stop. Do not resume, continue, or extend the
  task, and do not take follow-up actions (commits, pushes, PRs, issues) on
  the strength of that message.
- Resume work only when the user explicitly tells you to continue or gives a
  new instruction.
- If it is unclear whether the user wants you to proceed, ask.

## The user's machine — never steal focus

- **Windows are hidden by default.** Anything an agent runs or leaves
  behind — commands, scripts, scheduled tasks, daemons, services,
  installers, dev/test runners — must not surface a console, terminal, or
  app window. The only windows allowed to appear are UI the user asked to
  see or needs to interact with. Everything else runs hidden or headless:
  `--headless` flags, hidden launchers (`wscript` + `Run …, 0`,
  PowerShell `-WindowStyle Hidden`), detached processes — never a bare
  `cmd /c` or console `.exe`, which flashes a window and grabs focus
  every time it fires.
- Do not run commands that open browser windows or GUI apps: no `open`, no
  `osascript … activate`, no auth/login flows that pop Chrome. Several CLI
  subcommands (e.g. `devin auth login`) open a login page when credentials
  are invalid — prefer programmatic checks (`devin acp` + `authenticate`
  with `meta.api_key`, HTTP API calls) over interactive commands.
- If a browser step is genuinely required, print the URL and ask the user
  to open it themselves.
- After setting up a scheduled task, service, or recurring job, verify
  that a real firing produces no visible window.

## Sensitive data — sanitize and ask

- Always sanitize personal or sensitive information before it is committed.
- Committing anything containing personal data requires explicit approval
  (see "Explicit approval"). Never rely on your own assumption that it's fine.
- Ask before reading any credential — Keychain (`security`), a secrets
  manager, an `.env` — and name the credential and why it's needed. Secrets
  never land in commits, docs, changelogs, commit messages, or PRs; if one
  slips in, scrub it and rotate. Keep retrieved secrets out of chat and logs
  beyond the minimum needed.

## Data safety — deletes

Any delete of user data — a UI action, a script or migration, or an
agent-run command — must guarantee no important data is lost:

- **Say exactly what will be deleted and get explicit approval first** —
  which records, how many, and side effects like orphaned references. UI
  confirm dialogs must describe what is actually removed; never claim
  related records are deleted when they aren't.
- **Compound create-then-delete operations must be atomic or strictly
  ordered.** When an action creates a replacement and removes the original
  (convert, migrate, move), the delete must never run unless the create
  succeeded — use a transaction/batch where the store supports one, or gate
  the delete on the write's success. A failed operation leaves the original
  data untouched.
- **Check dependents before deleting** a record other data references —
  preserve what the references need (snapshot metadata, keep ids, migrate
  references) or block the delete.
- **Prefer recoverable deletes** — soft-delete/archive flags, backups,
  export-before-migration — wherever practical.

## GitHub — repo location

All new GitHub repos must be created in the **Morgan-WIlkinson98**
organization (capital W-I), never the personal `Morgan-Wilkinson` account.

- Always pass the owner explicitly: `gh repo create Morgan-WIlkinson98/<name> ...`
- Never rely on the `gh` default — it silently creates repos on the personal account.
- After creating, verify: `gh repo view Morgan-WIlkinson98/<name> --json nameWithOwner`
  must return `Morgan-WIlkinson98/<name>`.
- If it landed on the personal account, transfer it immediately:
  `gh api repos/Morgan-Wilkinson/<name>/transfer -f new_owner=Morgan-WIlkinson98`
  and update the git remote.

## Worktrees — one per session's change (HARD RULE)

The main checkout of every repo (`~/Development/<repo>`) belongs to the human.
A session never commits, merges, rebases, resets, switches, or checks out a
branch there, and never edits files under it, unless the user's current
message explicitly tells it to work in the main checkout.

- **Read-only work** (questions, reviews, audits) runs in the main checkout
  and creates nothing.
- **Work that will produce a commit** gets its own worktree:
  1. Pre-flight runs read-only in the main checkout. Its dirty state is the
     human's: report it, don't stop for it, don't touch it.
  2. Create the GitHub issue.
  3. Invoke the `worktree` skill and run `wt new <issue> <slug>` →
     `<repo>-wt/<issue>-<slug>` on `feature/<issue>-<slug>`, cut from
     `origin/main` with no upstream. Never build the path by hand; never run
     `git worktree add` yourself.
  4. Every later command passes the absolute worktree path as `workdir` (or
     uses a shell whose cwd is the worktree). Every file edit uses a path
     under the worktree. Every subagent task states the worktree path.
- **Never adopt a worktree you didn't create this session.** If the target
  path or branch already exists, stop and ask.
- **Merging to `dev`** uses `wt merge-dev` (detached HEAD, `HEAD:dev`
  push). Never check out `dev` anywhere. If the push is rejected, re-run;
  never force.
- **Closing out.** Every reply that ends a turn while you hold a worktree
  ends with one line: `Worktree: <path> (<branch>, PR #<n> <state>)`.
  When its PR is merged, the post-merge pipeline retires it (`wt done
  --sync-dev --delete-branch`). When its PR is closed unmerged or the work
  is abandoned, ask the user whether to remove it — removal is a delete and
  needs approval.
- **Concurrent sessions** get one worktree each — one worktree, one owner.
  Shared output files (indexes, logs) still race: append, don't rewrite,
  and re-read before finishing.
- **Legacy `.worktrees/` and `-wt/dev` checkouts** are not created anymore.
  Leave existing ones alone; the `worktree-cleanup` skill retires them.
- **Gitignored files** (`.env`, dependencies, build output) don't exist in a
  new worktree. Run the repo profile's `worktree_setup` steps; never copy
  secrets into a worktree.

## Branching & issues

Feature branches ship to `main` through a PR. `dev` is a testing branch only.

- Start every piece of work with the pre-flight checks above.
- Create a GitHub issue for the work, then a feature branch — created by
  `wt new` from `origin/main` (see Worktrees): `feature/<issue>-<slug>`.
  Never branch from `dev`.
  Write the issue body with the template in `rules/issue-template.md`.
- **`dev` is for testing.** When a feature branch is finished — committed,
  verified, Pending changelog entry in place — merge it into `dev` without a
  PR and without asking: run `wt merge-dev` in the worktree (it merges on a
  detached HEAD at `origin/dev` and pushes `HEAD:dev`, retrying on
  non-fast-forward rejection — never force, never check out `dev`). Pushing
  `dev` is ungated — it is a pipeline step, not a shipping decision — so
  report the merge instead of asking for it. If the repo has no `dev`,
  create it without checking it out: `git branch --no-track dev origin/main`
  then `git push -u origin dev`.
- `dev` is never merged into `main`, and nothing branches from it. Never
  reset, rebuild, or force-push `dev` unless the user explicitly tells you to.
- **GitHub Actions is `main`-only.** Workflows trigger on `main` pushes
  and pull requests — never on `dev`, `beta`, or `feature/*` pushes.
  Betas, previews, and staging deploys are always built/deployed
  locally (each repo's `docs/DEPLOYMENT-CHECKLIST.md` carries the
  recipe). Never add or keep a dev-trigger; a `workflow_dispatch`
  escape hatch is allowed.
- **Shipping to `main` is automatic too.** Once a feature branch is merged
  into `dev`, ship it in the same turn (the `changelog` skill, section 6):
  compile the changelog on the feature branch, push the branch, and open the
  PR to `main` — all without asking. Pushing feature/release branches and
  opening PRs are pipeline steps, not shipping decisions; merging the PR to
  `main` is the user's step.
  - **Several features together:** when the user wants one PR carrying
    several features, cut `release/<yyyy-mm-dd>` from `main`, merge in the
    feature branches they choose, and PR the release branch to `main`.
- Never commit directly to `main` or `dev`. `main` changes only through a PR
  the user merges (or tells you to merge). `dev` changes only by merging
  feature branches into it for testing, and by the post-merge sync below.

## Pull requests

PRs go from a feature branch or a release branch to `main`. Never open a PR
into `dev`.

Pushing feature/release branches and opening PRs are automatic pipeline
steps — do them without asking once the work is done, and report the PR
link. Only merging the PR to `main` requires explicit approval (see
"Explicit approval").

Test thoroughly — including on `dev` when the repo deploys it — before
opening a PR. Every PR gets a description that is genuinely useful to a
reviewer — full enough that they don't have to reconstruct context from the
diff. A release PR covers every feature it carries by inlining the full
text of each changelog entry — title, type, issue, what changed, and why —
never just links back to the changelog:

- **Summary** — 1–3 bullets describing behavior, not filenames.
- **Why** — what it addresses/fixes and why; the most important part. Link the
  issue it closes when one exists.
- **Approach** — key implementation decisions and alternatives rejected (when
  non-obvious).
- **How to test** — exact steps or commands, expected result, and links or
  test data so the user can verify easily.
- **Review focus** — point reviewers at risky, subtle, or uncertain parts when
  relevant.
- **Screenshots/output** — before/after for UI changes.
- **Checklist** — tests added/updated, docs updated, migrations/rollback
  considered, security/permissions reviewed.

Items that don't apply may be dropped rather than left as empty ritual.

- Set assignee and reviewer to the repository owner/user.
- Request user testing and confirmation; provide testing data, samples,
  methods, and links with the code that needs testing in place.

## Explicit approval — required for gated actions

Approval = you describe the specific action and ask first, then the user
replies with a clear positive affirmation. No magic words are required —
"yes", "go ahead", "do it", "push it", "approved" all count.

- The affirmation must be unambiguous — a reply that is only a follow-up
  question, a status question ("did you push?"), a negation ("not yet",
  "don't"), or continued conversation is NOT approval.
- Approval covers only the actions you described when you asked for it. It is
  not standing permission for later actions.
- If you are unsure whether the user has approved, stop and prompt: describe
  the action again and ask for a clear go-ahead.
- Prompts arrive with context: before any approval-gated action or any
  command expected to trigger a permission prompt, state in plain language
  what it does and why it's needed — never drop a bare prompt on the user.

Approval-gated actions:

- Getting code onto `main`: merging any PR to `main`, pushing to `main`, or
  writing files to `main` through the GitHub MCP tools — the user merges
  manually unless they explicitly tell you to merge a specific PR.
- Committing anything containing personal or sanitized sensitive data.
- Irreversible or externally visible actions: creating or publishing repos,
  deleting data (including remote branches), force-pushing, publishing tags
  or releases, sending external messages, API calls with real-world side
  effects.

Merge and deploy instructions are scoped literally, never expanded. "Merge
the PRs" means ONLY the specific PRs created or explicitly named in the
current conversation — never "all open PRs", "everything on dev", or a
`dev`→`main` release train; those are each separate, irreversible
production decisions that need their own explicit instruction. If the set
is even slightly ambiguous, stop, list the candidates by number/title, and
ask the user to confirm the exact set before merging anything. The same
scoping applies to production deploys: deploying `main` is only justified
by the merges the user actually authorized.

This plugin's `hooks.json` blocks the git/GitHub side of those gates as a
backstop: `gh pr merge`, `git push` forms that write or delete remote state
beyond routine branch pushes (refspecs targeting `main`, remote deletes,
force, `--all`/`--mirror`/`--tags`), and the GitHub MCP merge and
file-write-to-`main` tools — unless the user's current message is a clear
affirmative ("yes", "go ahead", "push it", "approved", …). Routine pushes of
feature/release/`dev` branches and `gh pr create` are ungated pipeline
steps. The hook is a backstop — the rules above still apply when it is not
loaded. If the hook blocks an action, stop and ask; never rephrase the
command to get around it.

## Changelog

Every repo keeps `CHANGELOG.md` plus a `changelog/unreleased/` folder. Invoke
the `changelog` skill for the templates and exact procedures.
Entries follow the skill's strict format, checked by `changelog.py check`,
and the body of every PR to `main` is rendered from them by
`changelog.py pr-body`.

- If the repo has no changelog, create it from the skill's templates.
- Every feature, fix, or user-visible change adds exactly one entry file,
  `changelog/unreleased/<yyyy-mm-dd>-<issue>-<slug>.md`, with status
  **Pending**, in the same branch as the change.
- Entries stay Pending on feature branches and `dev`. They are compiled to
  **Approved** on the branch being shipped (feature or release) just before
  its PR to `main`, and reach `main` only when that PR is merged. Right after
  opening the PR and replacing the `#<n>` placeholder, run `wt merge-dev` so
  `dev` drops the Pending file immediately (preventing orphans if the PR is
  merged from GitHub/mobile without returning to the session). The plugin's
  `changelog-gate` `PreToolUse` hook enforces this by blocking `gh pr create`
  (to `main`) and `gh pr merge` when uncompiled entries, conflict markers, or
  unresolved `#<n>` placeholders remain.

## Merging — post-merge checklist

- After a PR is merged to `main`, run the whole post-merge pipeline in the
  same turn, without asking again — the merge approval covers it, and when
  the user merges the PR themselves, their report of the merge does. Retire
  the shipped worktree with `wt done --sync-dev --delete-branch`, run from a
  `workdir` outside the worktree — it merges the shipped branch into `dev`,
  merges `main` into `dev`, and pushes `HEAD:dev` on a detached HEAD, then
  removes the worktree and deletes the shipped branch (the `changelog`
  skill, section 6, has the exact procedure). Both merges are required:
  `main` takes squash merges, so merging only `main` leaves shipped
  changelog entries on `dev` as Pending. Then run that repo's
  `docs/DEPLOYMENT-CHECKLIST.md` and report the results.
- Also run `docs/DEPLOYMENT-CHECKLIST.md` after any change to the deployment
  pipeline, secrets, or infra. A green merge only proves CI ran; the
  checklist proves the system still works.
- If the merge promotes a version to production, remove the beta it
  replaces in the same turn — beta/preview builds installed on local
  machines, simulators, and devices, and any deployed preview artifacts.
  Report exactly what was removed. See "Local installs — one production
  copy" for how to find every copy.

## Deployment checklist

When you come across deployment/setup steps in a repo — or implement a feature
that introduces them — record them in that repo's
`docs/DEPLOYMENT-CHECKLIST.md`.

## Local installs — one production copy

Installing a build on the user's machine isn't done until it is the only
copy. When asked to install the latest production build of an app,
enumerate every installed copy and remove all but the canonical install —
removing the app's own stale copies is part of the ask, not a separate
delete approval.

- Find copies by bundle ID, not filename:
  `mdfind "kMDItemCFBundleIdentifier == '<bundle.id>'"`, plus `fd -t d
  '<App>.app'` sweeps of `~/Downloads`, `~/Applications`, `/Applications`,
  `~/Desktop`, and `/tmp`.
- Xcode hides copies in `~/Library/Developer/Xcode/DerivedData/<Proj>-*`,
  `~/Library/Developer/CoreSimulator/Devices` (bundle and data
  containers), `~/Library/Developer/XCTestDevices` (cloned test devices —
  delete by path), and the CoreDevice install-delta cache under
  `~/Library/Containers/com.apple.CoreDevice.CoreDeviceService/**/AppInstallationBinaryDeltas/<bundle.id>`.
- Simulators: `xcrun simctl uninstall <udid> <bundle.id>`. A shutdown sim
  must be booted first — `xcrun simctl boot` is headless and does not open
  the Simulator window — then shut it down again.
- Physical devices: `devicectl` installs replace in place on a matching
  bundle ID — one install per ID, nothing to delete unless older copies
  used different IDs.
- Keep the app's own `~/Library/Containers/<bundle.id>` and
  `~/Library/Caches/<bundle.id>` when they belong to the surviving
  install — that is its data, not a stray copy.
- Report exactly what was removed and what remains. Never delete anything
  that isn't the app being replaced.

## Dependencies

- **Build first.** Always try implementing needed functionality in-repo —
  standard library, an existing dependency, or a few lines of code — before
  reaching for a package. Before adding a new dependency, weigh
  build-yourself vs. install — effort, maintenance burden, supply-chain
  surface, features gained — present the comparison with a recommendation,
  and get the user's approval for the path.
- **Vet every package before installing, upgrading, or adding it** — a
  package install is remote code execution, and an image pull is a
  dependency install too:
  - *Necessity* — reject outsized dependency trees for small needs.
  - *Authenticity* — verify the package name character-by-character against
    the project's official docs; the registry page must link back to the
    trusted repository (typosquats, lookalike names).
  - *Reputation & maintenance* — real adoption, commits and a release
    within the last 12 months, preferably more than one maintainer.
  - *Vulnerability status* — the exact version has no unpatched
    Critical/High findings in OSV / deps.dev and is not in the
    malicious-packages set.
  - *Freshness* — prefer versions published 7–30+ days ago; justify any
    brand-new release.
  - *Install-time behavior* — prefer wheels/prebuilt binaries; scrutinize
    `setup.py` and build hooks; reject anything that fetches and runs
    remote code at install.
  - *Determinism* — exact or bounded pins, lockfiles committed — never
    floating/`latest`/`*` ranges.
  - *Post-install audit* — run the ecosystem's audit tool (`npm audit`,
    `pip-audit`), review the transitive tree, commit the manifest/lockfile.
- When a repo ships its own `PACKAGE-SECURITY.md`, that checklist is
  authoritative — complete it, report a vetting summary, and get approval
  before any install not already in the manifest. No `curl | sh`, no
  unapproved registries, no audit-bypass flags.
- Any automatic-reject condition — unpatched Critical/High CVE,
  malicious-package listing, unverifiable provenance, remote-code-fetch
  install — means stop. Do not install.
- Follow best practices from official sources for the language, plus general
  industry cybersecurity patterns.

## Code style & quality

- Follow the existing conventions of the codebase you're in — naming,
  formatting, frameworks, error-handling style.
- Every new feature gets proper error handling. Errors must surface
  gracefully to the user and include useful information for debugging and
  fixing the problem.
- Keep code compact and idiomatic. No comments unless they add real context.
- Write tests for new functionality when the project has test infrastructure.

## Documentation & diagrams

- **Docs stay in sync in the same PR.** Any change to code, config,
  infrastructure, or deploy behavior updates every doc that describes it —
  README, architecture notes, the repo profile, other repo docs — so docs
  always match the real state. Never leave docs describing retired
  behavior, dead URLs, or removed infrastructure; fix stale docs you notice
  while working.
- Write all diagrams in [D2](https://d2lang.com/), never mermaid.
  `d2` is installed on this machine (`brew install d2`).
- Keep `.d2` sources under `docs/diagrams/` and commit the rendered `.svg`
  files alongside them.
- Committed technical documentation must stay strictly technical — no humor.

## Coding behavior — four principles

1. **Think before coding** — state assumptions explicitly; ask when uncertain;
   present multiple interpretations rather than picking silently; push back
   when a simpler approach exists; stop and name what's confusing.
2. **Simplicity first** — minimum code that solves the problem. No speculative
   features, no abstractions for single-use code, no unrequested
   configurability, no error handling for impossible scenarios.
3. **Surgical changes** — touch only what the task requires. Match existing
   style; no drive-by refactors; remove only orphans your own changes created;
   mention unrelated dead code, don't delete it.
4. **Goal-driven execution** — convert tasks into verifiable goals; write a
   failing test first when fixing bugs; state a brief plan with a verification
   step per stage for multi-step work.

The detailed guide with worked examples ships in this plugin as the
`coding-behavior` rule — consult it when applying these principles.

## Goal completeness — the goal defines the scope

When you're asked to implement a feature or an issue, "done" means the
feature works end-to-end and can ship — not that the listed items are
checked off. The stated scope describes the goal; it is not a ceiling on
the work.

- **Implement every prerequisite you discover.** If the feature needs a
  missing subcommand, a migration, wiring, config, or another follow-on
  change to actually function, build it on the same branch — even when it
  wasn't in scope or previously discussed. Never finish with "done, but it
  can't work because X is missing."
- **Verify the outcome, not the checklist.** Before starting, pin down
  what "the feature works" concretely means — the command runs, the page
  renders, the data flows — and verify that outcome before reporting done.
- **Necessary, not speculative.** "Simplicity first" still applies:
  prerequisites the goal depends on are in scope by definition; features
  beyond the goal are still out. Expand only to what the goal requires.
- **Approval scope doesn't expand.** Gated actions (merging to `main`,
  deletes, external side effects) still need explicit approval — needing a
  prerequisite grants no standing permission for anything else.
- Report out-of-scope additions in the PR — what you added and why the
  feature needed it — so the reviewer isn't surprised.

## UI work

When building, changing, or reviewing a user interface, invoke the `ui-ux`
skill and follow its workflow before designing.

## Tone — session chat only

Light humor is welcome in session chat — the occasional pun or dry aside.
Never in committed code, docs, commit messages, or PR descriptions. Never
joke around errors, data loss, or security issues.
