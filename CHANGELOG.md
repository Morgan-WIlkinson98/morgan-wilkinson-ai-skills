# Changelog

Changes merged to `main`, newest first. Changes still in progress are in
[changelog/unreleased/](changelog/unreleased/) with status Pending.

**Archives:** none yet

## 2026

### 2026-12-26 — Make GitHub Actions main-only in plugin rules and workflows

- **Status:** Approved
- **Type:** Change
- **Issue:** [#61](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/61)
- **Pull request:** [#62](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/62) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/62/files)

**What changed:** The plugin's own `validate.yml` and `diagrams.yml` no longer trigger on `dev` pushes, and AGENTS.md gains the explicit rule: GitHub Actions triggers on `main` pushes and PRs only; betas, previews, and staging deploys are always built/deployed locally via each repo's deployment checklist. The morganwilkinson.com repo profile no longer claims pushes auto-deploy previews, and the README workflow descriptions match.

**Why:** Dev-push triggers contradicted the org rule that Actions minutes are reserved for `main` (PR checks + release); rules that told agents to expect auto-deploying previews would keep generating wrong behavior.

### 2026-12-25 — Make changelog entries strict and render PR bodies from them

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#58](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/58)
- **Pull request:** [#59](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/59) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/59/files)

**What changed:** The changelog skill now defines a strict, machine-checkable entry format (file name, field lines, ordered sections including a required How to test), identifies a branch's own entries by what it added since the merge base with main, and ships `changelog.py` to check entries and render every PR body to main from them, plus a CI workflow template that repos install through adopt-standards.

**Why:** The one-entry-per-branch rule was prose only: an audit of 23 live feature branches found branches with no entry, entries belonging to other issues, and stale Pending entries on main that every new branch inherits, and entries lacked the testing content PR descriptions need, so PR bodies could not be generated from them.

### 2026-12-25 — Close the changelog lifecycle to prevent orphaned entries

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#56](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/56)
- **Pull request:** [#57](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/57) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/57/files)

**What changed:** Added a `PreToolUse` `changelog-gate` hook (`hooks/changelog-gate.py`) and `validate.mjs` checks that block PRs to `main` carrying uncompiled `changelog/unreleased/*.md` entries, merge-conflict markers, or unresolved `#<n>` placeholders; updated `wt done --sync-dev` to accept `[gone]` upstreams after GitHub auto-deletes a merged branch; and updated the ship procedure (`skills/changelog/SKILL.md` and `AGENTS.md`) to run `wt merge-dev` right after compiling and filling in the PR number so `dev` drops Pending files before merge.

**Why:** Orphaned `changelog/unreleased/*.md` files repeatedly survived merges to `main` and accumulated on `dev` whenever an agent forgot to compile, a user merged from GitHub/mobile without returning to the session, or `wt done --sync-dev` aborted on a deleted remote feature branch. These changes close all three leaks with zero extra GitHub Actions minutes.

### 2026-12-24 — Add video-shorts skill — random scripted prompt generator for AI video series

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#54](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/54)
- **Pull request:** [#55](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/55) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/55/files)

**What changed:** New `video-shorts` skill: a random scripted prompt generator for AI-generated short-form video. Four format banks — `formats/pick-a-planet.md` (choose-and-survive interactive reels), `formats/story-horrortelling.md` (vertical micro-horror), `formats/the-village.md` (serialized village micro-drama), `formats/quirky-trait.md` (character shorts built on one weird trait) — each with the series' anatomy and large scenario banks researched from the real short-form formats. A stdlib-only `roll.py` makes the draw a real random sample over bank entries. SKILL.md encodes the AI Hub pipeline contract (episode caps, aspect, KNOWN_MEDIA engines, auto-script, frame-chaining, render budget) and emits a copy-paste Episode `scenes[]` spec plus a compressed Video-mode brief with post packaging (title/description/hashtags).

**Why:** Making AI videos through the AI Hub starts from a blank composer — no repeatable way to get a well-formed, tool-compatible scripted concept on demand. The series formats have recognizable anatomies and the episode pipeline enforces hard caps; the skill produces conforming, varied specs in one invoke.

### 2026-12-24 — Run hooks through an interpreter-probing launcher

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#52](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/52)
- **Pull request:** [#53](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/53) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/53/files)

**What changed:** Every `hooks.json` command now invokes its script via a new `hooks/run-py.sh` launcher, which probes `python3`, `python`, then `py -3` by actually executing a trivial Python command — not `command -v`, which the Microsoft Store `python3` stub passes — and caches the winner. A `.gitattributes` keeps `*.sh` at LF so `sh` can't choke on CRLF checkouts. `scripts/validate.mjs` verifies every script path a command references, and the README, deployment checklist, and skills document the fallback.

**Why:** On machines where `python3` is the Windows Store stub (or absent), every hook invocation exited 49 and the fail-open design swallowed it: the approval gate never blocked, and the worktree hook never bound a worktree. Hooks now run on any machine with at least one real Python 3.9+ interpreter reachable as `python3`, `python`, or `py -3`.

### 2026-12-24 — Fix Windows crashes and path handling in wt and hooks

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#50](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/50)
- **Pull request:** [#51](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/51) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/51/files)

**What changed:** `wt.py` and both hooks reconfigure stdout/stderr with `errors="replace"` and use ASCII punctuation in printed strings, so a status print can never crash a finished step on a legacy-code-page console (cp1252). The worktrees hook's `WT_CREATED`/`WT_REMOVED` sentinel regex now captures paths containing spaces — on machines whose profile path has a space it previously truncated at the first space and never bound a worktree. `wt status --json` emits native paths (git's forward slashes were leaking into comparisons). Test scripts invoke the hook under `sys.executable` instead of a hardcoded `python3`, so they run on machines without a `python3` alias.

**Why:** `wt merge-dev` exited non-zero on Windows after succeeding because its status line contained a Unicode arrow cp1252 couldn't encode — a green operation looked like a failure. Testing the fix surfaced two more Windows-only breakages in the same code paths: the sentinel regex never bound worktrees under a spaced profile path (the worktree guard silently did nothing), and `wt status` path comparisons failed on slash direction.

### 2026-12-24 — Add goal-completeness rule to global rules

- **Status:** Approved
- **Type:** Change
- **Issue:** [#48](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/48)
- **Pull request:** [#49](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/49) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/49/files)

**What changed:** New AGENTS.md section "Goal completeness — the goal defines the scope": implementing a feature means making it work end-to-end and shippable, including prerequisites discovered along the way that fall outside the stated scope. `rules/coding-behavior.md` reconciles the rule with simplicity-first (necessary, not speculative) and goal-driven execution (done means works, not checklist ticked).

**Why:** A session finished an issue's listed items but left the feature non-functional — it couldn't serve episodes because a required subcommand was missing. Reporting a gap is not done; the goal defines the scope.

### 2026-12-23 — Add game-project-plan skill

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#46](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/46)
- **Pull request:** [#47](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/47) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/47/files)

**What changed:** Added the `game-project-plan` skill (`skills/game-project-plan/SKILL.md` plus seven progressive-disclosure guides) for turning a game idea into a complete Game Project Plan covering vision and design pillars, core/session/meta loops, character/world/scene design, player acquisition, retention psychology and ethical economy, platform-specific native features (Steam/PC/Deck, iOS, Android, PS5, Xbox, Switch/Switch 2, Web, or General/Cross-Platform), production roadmap, and an optional technical architecture plan.

**Why:** Provide a reusable, theory-grounded workflow for refining raw game concepts into cohesive, platform-aware project plans that address both attracting players and keeping them coming back.

### 2026-12-23 — Add install-cleanup and beta-removal rules

- **Status:** Approved
- **Type:** Change
- **Issue:** [#44](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/44)
- **Pull request:** [#45](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/45) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/45/files)

**What changed:** New rules: a local install of a production build must leave exactly one copy on the machine (with enumeration commands for where strays hide), and any merge that promotes a version to production must remove the beta/preview builds it replaces in the same turn. The morganwilkinson-native repo profile documents the MW-specific cleanup mechanics.

**Why:** Installing the latest MW build left ~32 stray copies across DerivedData, simulators, XCTestDevices, and caches — installs had no cleanup step, and no rule covered removing betas once their version ships to production.

### 2026-12-22 — Native-app contract section in the morganwilkinson.com profile

- **Status:** Approved
- **Type:** Change
- **Issue:** [morganwilkinson.com#260](https://github.com/Morgan-WIlkinson98/morganwilkinson.com/issues/260)
- **Pull request:** [#43](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/43) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/43/files)

**What changed:** `rules/repos/morganwilkinson.com.md` gains a "Native app contract (required)" section listing the five files the iOS/macOS/Windows apps consume directly (console state/file APIs, ai-queue limits, cf.js identity, changelog.json schema) and requiring an **iOS impact: none/additive/breaking** line on any PR touching them, with a linked native-repo issue for breaking changes.

**Why:** Server and client live in different repos, so a contract break only surfaces when someone opens the app. The website-side half (CONTRIBUTING rule, PR template line, reminder workflow) ships as morganwilkinson.com's own PR for the same issue.
### 2026-12-22 — Require feature parity across the app family's platforms

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#41](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/41)
- **Pull request:** [#49](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/42) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/42/files)

**What changed:** Both app-family repo profiles (`morganwilkinson.com.md`, `morganwilkinson-native.md`) gained a "Cross-platform parity (required)" rule: a feature shipped on one platform must ship on every platform that carries the app (web, iOS, macOS, Windows), with same-turn parity tracking issues, recorded form-factor divergences, and owner-picked canonical implementations per conflict.

**Why:** The four clients drifted with no standing obligation to replicate features — a capability lands on one platform and the others silently fall behind, and deliberate divergences go undocumented.

### 2026-12-22 — Inline the full changelog list in every release artifact

- **Status:** Approved
- **Type:** Change
- **Issue:** [#38](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/38)
- **Pull request:** [#39](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/39) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/39/files)

**What changed:** Release PRs and release surfaces (GitHub Release notes, tag messages) must now inline the full compiled text of every changelog entry they ship — title, type, issue, what changed, why — instead of only linking to CHANGELOG.md or the entry files. `crucible`'s repo rules name the same requirement for its CI-published GitHub Releases.

**Why:** Links forced reviewers to click through to see what a release carried; the changelog itself is the content a release needs to show.

### 2026-12-18 — Fix wt.py unlock and rebase-detection bugs

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#36](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/36)
- **Pull request:** [#37](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/37) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/37/files)

**What changed:** `wt done` now removes worktrees that were never locked (it only runs `git worktree unlock` when the worktree is actually locked), and `wt status` no longer reports `merge_in_progress` for a stale `REBASE_HEAD` left behind by a finished rebase.

**Why:** `git worktree unlock` exits 128 on an unlocked worktree, so `wt done` aborted on every pre-hook or manually created worktree. `REBASE_HEAD` can linger after a rebase completes, producing false `merge_in_progress` positives that block LEGACY removal verdicts in the worktree-cleanup sweep.

### 2026-12-17 — Per-session git worktree lifecycle (wt, hooks, sweeper)

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#34](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/34)
- **Pull request:** [#35](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/35) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/35/files)

**What changed:** Sessions that will produce commits now work in a dedicated
`<repo>-wt/<issue>-<slug>` worktree instead of the user's main checkout. A new
`wt` script (`worktree` skill) creates the worktree, merges its branch into
`dev` on a detached HEAD, and retires it (`wt done`, which also runs the
post-merge dev sync). A new `worktrees` hook binds each worktree to its
session (`devin:<session-id>` lock), guards the main checkout against stray
writes, nudges once when a worktree's upstream goes `[gone]`, and notices
abandoned worktrees at session start. The approval gate now also covers
`git worktree remove --force` and `git branch -D`, and a `worktree-cleanup`
skill sweeps leftovers with evidence-cited verdicts and one approval batch.

**Why:** Sessions were leaving worktrees behind — stale feature worktrees for closed
PRs, persistent `dev` checkouts, and empty `-wt/` wrapper dirs — and most
work happened in the user's main checkout, which the human owns. The
concurrent-sessions rule didn't cover it and wasn't even in this plugin's
AGENTS.md.

### 2026-12-16 — Prompts get context; credentials ask-first

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#32](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/32)
- **Pull request:** [#33](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/33) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/33/files)

**What changed:** Two rules added to `AGENTS.md`, merged into existing sections: "Explicit approval" now requires explaining in plain language what an approval-gated action or prompt-triggering command does and why before the prompt fires; "Sensitive data" now requires asking first (naming the credential and why) before any keychain/secrets/`.env` read, forbids secrets in commits/docs/changelogs/PRs, and keeps retrieved secrets out of chat beyond the minimum needed.

**Why:** The rules lived only in the local fallback `~/.config/devin/AGENTS.md`, so sessions running under the plugin missed them — bare permission prompts arrived without context and credential lookups had no explicit etiquette.

### 2026-12-15 — Rename the iOS repo profile to morganwilkinson-native and add macOS

- **Status:** Approved
- **Type:** Change
- **Issue:** [#30](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/30)
- **Pull request:** [#31](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/31) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/31/files)

**What changed:** The repo profile follows the rename `morganwilkinson-ios` → `morganwilkinson-native` and now covers the Mac app: no restricted entitlements on Mac (no 7-day profile expiry), file-based keychain on Mac, platform code kept in thin shells, tests on both platforms, and the per-platform folder layout for future clients.

**Why:** The renamed repo's `AGENTS.md` points at `morganwilkinson-native.md`; without the rename agents there would load no profile and miss the Mac signing constraint, which is easy to break silently.

### 2026-12-15 — Add repo profile for morganwilkinson-ios

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#28](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/28)
- **Pull request:** [#29](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/29) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/29/files)

**What changed:** Agents working in the new `morganwilkinson-ios` repo now get its repo context: spec location, free-signing and no-dependency constraints, the website API contract it relies on, and the KV list-op budget.

**Why:** The iOS repo's `AGENTS.md` points at this profile; without it, agents there would run on the global rules alone and miss constraints that are easy to break.

### 2026-12-14 — Make hidden-by-default the rule for every spawned window

- **Status:** Approved
- **Type:** Change
- **Issue:** [#27](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/27)
- **Pull request:** [#26](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/26) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/26/files)

**What changed:** The "never steal focus" global rule now leads with the general principle: anything an agent runs or leaves behind — commands, scripts, scheduled tasks, daemons, services, installers, dev/test runners — must not surface a window; the only windows allowed are UI the user asked for or must interact with. Hidden-launch mechanisms (`wscript` + `Run …, 0`, PowerShell `-WindowStyle Hidden`, `--headless`, detached processes) are named, and scheduled/recurring jobs must be verified to fire with no visible window.

**Why:** A Task Scheduler job on the Windows agent host ran `cmd /c run-agent.cmd` every minute and flashed a console window + focus steal each time. The rule only covered agent-run commands, not jobs left behind or other tools that spawn windows — every unlisted case meant a new popup.

### 2026-12-13 - Per-repo profiles — centralize repo rules into the global ruleset

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#24](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/24)
- **Pull request:** [#25](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/25) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/25/files)

**What changed:** New `rules/repos/<repo-name>.md` profile files hold each repo's operational context (deploy commands, service tables, security policies, architecture notes) in one place — the plugin — instead of scattered repo-level AGENTS.md/CLAUDE.md/.cursor/.devin rule files. AGENTS.md gains one index line pointing agents at the profile for their working directory, plus six rules promoted from identical copies across the repos: the package vetting checklist + build-vs-install approval, data safety for deletes, documentation sync in the same PR, never stealing focus on the user's machine, and literal scoping of merge/deploy instructions. `rules/issue-template.md` adds a standard GitHub issue template (origin, problem, proposed plan, acceptance criteria) referenced from the Branching & issues section. Repos keep only a short pointer file.

**Why:** Repo rule files duplicated the global ruleset and had silently drifted from it (several repos still required approval for `dev` merges, which the global pipeline automated). One managed location ends the drift; the promoted rules were already enforced identically in most repos, so they belong upstream rather than copied into every profile.


### 2026-11-30 — Automate dev merge and PR creation; gate only merges to main

- **Status:** Approved
- **Type:** Change
- **Issue:** [#22](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/22)
- **Pull request:** [#23](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/23) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/23/files)

**What changed:** Finishing a feature branch now runs the whole pipeline without asking: merge into `dev`, push `dev`, compile the changelog, push the branch, and open the PR to `main`. The approval gate now covers only actions that get code onto `main` (PR merges, main-bound pushes, GitHub MCP writes to `main`) plus the existing safety gates for irreversible or externally visible actions (force pushes, remote deletes, tag/all/mirror pushes).

**Why:** Routine pushes and PR creation were approval-gated even though they are reversible pipeline steps, which added a manual checkpoint to every feature. Narrowing the gate to merge-to-main and genuinely destructive actions keeps the real control while letting the pipeline run end to end.

### 2026-11-30 — Automate dev merges and the post-merge pipeline

- **Status:** Approved
- **Type:** Change
- **Issue:** [#20](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/20)
- **Pull request:** [#21](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/21) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/21/files)

**What changed:** Merging a finished feature into `dev` and pushing it no longer requires approval, and the whole post-merge pipeline — syncing `dev`, deleting the shipped branch and worktree, running `docs/DEPLOYMENT-CHECKLIST.md` — now runs automatically once a PR to `main` is approved or the user reports they merged it. The approval-gate hook exempts `git push` commands whose only ref is `dev`; pushes of other branches, PR creation, and merges to `main` still need a clear same-turn affirmative.

**Why:** Every feature was costing several approval prompts for steps that aren't real decisions — `dev` pushes and post-merge housekeeping are pipeline mechanics, not shipping choices. The meaningful gate (ship to `main`) is unchanged; the prompts around it just stopped interrupting the flow.

### 2026-11-29 — Facts only — never guess rule

- **Status:** Approved
- **Type:** Change
- **Issue:** [#18](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/18)
- **Pull request:** [#19](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/19) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/19/files)

**What changed:** AGENTS.md gains a hard rule: agents must verify every claim, URL, path, command output, and status against a real source (command, file read, API response, git state) before stating it, and must say so explicitly when verification isn't possible — no asserting from assumption or memory.

**Why:** Agents have stated unverified details as fact — e.g. a staging URL that didn't match the app's real on-disk path — which erodes trust in every other answer. Making "no guessing" an explicit hard rule puts verification ahead of fluency and matches the fallback rule already in `~/.config/devin/AGENTS.md`.

### 2026-11-26 — Port approval gate to Python

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#16](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/16)
- **Pull request:** [#17](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/17) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/17/files)

**What changed:** The approval-gate hook and its tests now run with `python3` instead of `node`. Hook behavior is unchanged: pushes, PR creation, and PR merges still require clear same-turn approval.

**Why:** Devin session VMs do not guarantee a Node.js runtime, so the hook exited with code 127 and failed open instead of enforcing the approval gate. Python is already available on those VMs.

### 2026-11-15 — approval-gate: stop voiding "do that / do the X" approvals

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#14](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/14)
- **Pull request:** [#21](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/15) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/15/files)

**What changed:** The gate's BLOCKER regex no longer treats `do that`, `do this`, or `do the <thing>` as status questions. Only the real question forms (`do you`, `do they`) still void approval. A reply like "yes thats good go ahead and do that" now counts as approval instead of being rejected.

**Why:** The `do (you|that|the|they|this)` clause was meant to catch status questions, but `do that`/`do this`/`do the X` are imperative approvals in reply context — after a describe-and-ask they are exactly what approval sounds like. Verified against approval/question/negation cases: imperative approvals pass, questions and negations still block.

### 2026-11-10 — Accept imperative instructions as approval in the gate

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#12](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/12)
- **Pull request:** [#13](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/13) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/13/files)

**What changed:** Direct instructions to perform a gated action now count as approval: "merge into main", "push to origin", "merge pr 145", and one-word commands like "merge" or "go". Permission questions and hypotheticals ("can we merge it", "should I merge", "what if we merge", "when will you merge") are explicitly not approval.

**Why:** A user replied "merge into main" to an approval ask and the gate blocked the merge — the imperative pattern only accepted a verb plus a small object list, so common instruction phrasings were missed. Approval should mean "the user told me to do it", and a direct instruction is exactly that.

### 2026-11-10 — Relax approval gate to accept any clear affirmative

- **Status:** Approved
- **Type:** Change
- **Issue:** [#10](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/10)
- **Pull request:** [#11](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/11) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/11/files)

**What changed:** The approval gate no longer requires the literal phrases "I approve" or "Approved". Any clear positive affirmation in the same turn — "yes", "go ahead", "do it", "push it", "approved", and similar — unlocks the gated action. Negations and status questions still do not count.

**Why:** The exact-phrase requirement was too strict: natural approvals like "yes, push it" were blocked, forcing stilted replies. The gate still requires the agent to describe the specific action and ask first, and approval remains scoped to the same turn — it is just phrased like a human now.

### 2026-11-02 — Make dev a testing branch and ship feature branches to main by PR

- **Status:** Approved
- **Type:** Change
- **Issue:** [#9](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/9)
- **Pull request:** [#8](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/8) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/8/files)

**What changed:** Feature branches start from `main`, are merged into `dev` only for testing, and ship to `main` through their own PR or through a `release/<yyyy-mm-dd>` branch cut from `main` that carries several features. `dev` is never merged into `main` and is never reset unless the user says so. The changelog is compiled on the branch being shipped, and after each merge the shipped branch and `main` are merged into `dev`. Compiled entries link the PR that carried them.

**Why:** `dev` is meant to be a testing branch, not a release line. Releasing from `dev` would ship every feature merged there for testing, including untested ones.

### 2026-11-02 — Add adopt-standards skill for migrating existing repos

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#7](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/7)
- **Pull request:** [#8](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/8) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/8/files)

**What changed:** A new `adopt-standards` skill migrates one existing repo to the branch workflow and changelog standard: eligibility and pre-flight checks, an inventory of rule files, workflows, and branches, local changes on `feature/adopt-standards`, and a single approval request for pushes, merges, PRs, and branch cleanup.

**Why:** The plugin's rules apply only to new work and are not retroactive. Existing repos had no `dev` branch or changelog, repo-level rule files described a different workflow, and many local branches were already merged.

### 2026-11-02 — Fix dev sync leaving shipped entries Pending on dev

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#6](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/6)
- **Pull request:** [#8](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/8) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/8/files)

**What changed:** After a merge to `main`, the shipped branch is merged into `dev` before `main` is, followed by checks that `CHANGELOG.md` matches `main` and that only entries for features still in testing remain in `changelog/unreleased/`.

**Why:** `main` only accepts squash or rebase merges, so merging only `main` into `dev` did not carry the compile commit's deletions to `dev`. Shipped entries stayed Pending on `dev` and would have been compiled again.

### 2026-11-02 — Add pre-flight checks, changelog standard, and approval-gated pushes

- **Status:** Approved — [release 2026-11-02](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/5)
- **Type:** Feature
- **Issue:** [#3](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/3)
- **Changes:** [`6de479b`](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/commit/6de479b692c9c4005dbbf18a4ccd6d09a65d8d15) — merge of `feature/changelog-preflight-approval-gates` into `dev`

**What changed:** Agents now run a pre-flight check of branch, working tree, unpushed commits, and stashes before working, and stop to report pending work. Conversational replies no longer resume a task. Every repo uses `feature/*` → `dev` → `release/<yyyy-mm-dd>` → `main`, with features merged into `dev` without a PR and release PRs as the only PRs, and keeps a fragment-based changelog that is compiled to Approved on the release branch. Pushing and opening or merging PRs require explicit approval, backed by an approval-gate hook. The diagram workflow now checks rendered SVGs instead of pushing to `main`.

**Why:** An agent continued work and opened a PR after a purely conversational reply, and another agent started a task without noticing uncommitted changes left by a different agent. There was also no standard record of changes or of which changes were still untested on `dev`.
