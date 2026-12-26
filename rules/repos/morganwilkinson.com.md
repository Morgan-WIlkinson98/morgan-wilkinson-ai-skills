---
description: "Rules for the morganwilkinson.com repo — apply when the working directory is /Users/morganwilkinson/Development/morganwilkinson.com or its morganwilkinson.com-wt/* worktrees"
trigger: model_decision
---

# morganwilkinson.com — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md (removed). `CONTRIBUTING.md` remains the contributor doc.
This repo is the **orchestrator** for the morganwilkinson.com app
family.

## Documentation sync — which docs

The global doc-sync rule applies; the docs that describe this repo's
state and must be updated in the same PR as any change:

- `README.md` — service/subdomain tables, stack, workflow
- `docs/ARCHITECTURE.md` — D2 architecture diagram
  (`docs/diagrams/architecture.d2` → `.svg`) + security posture table
- `CONTRIBUTING.md` — if the workflow itself changed

## Changelog sync (required)

Beyond the standard `changelog/unreleased/` Pending entry: any PR that
changes user-facing behavior on the site — new apps, features, fixes,
visible infra changes, retired services — MUST add an entry to
`public/apps/changelog/changelog.json` in the **same PR**, tagged
`feature` / `fix` / `infra` / `retired`. This is the public-facing
sibling of Documentation sync: docs explain the system, the changelog
tells people what moved.

Docs-only, CI, test, and internal-refactor PRs are exempt. When
unsure, add the entry — a boring extra line beats a silent change.

## Native app contract (required)

The native apps (iOS / macOS / Windows —
Morgan-WIlkinson98/morganwilkinson-native) consume these files
directly; the repos ship separately, so a breaking change here breaks
every shipped client:

- `functions/apps/ai/console/api/state.js` — `GET`/`POST` actions,
  thread/turn shapes, limits
- `functions/apps/ai/console/api/file.js` — upload/download
- `functions/_lib/ai-queue.js` — limits and model/media lists surfaced
  via `state`
- `functions/_lib/cf.js` — `getIdentity` (Access JWT) + `sameOrigin()`
- `public/apps/changelog/changelog.json` — entry schema

Any PR touching these files must state **iOS impact: none / additive /
breaking** in its description (the PR template carries the line). A
breaking change also needs a linked issue in
Morgan-WIlkinson98/morganwilkinson-native before merge — see the
cross-platform parity rule. `ios-contract-reminder.yml` comments a
nudge on PRs whose diff touches these paths; it is a reminder, not a
gate.

## Workflow specifics

- `dev` deploys to `staging.morganwilkinson.com` — the only place
  Access-gated features (`/apps`, `/admin`) can be tested before
  production. The deploy is always a local `wrangler pages deploy`
  (the repo's docs/DEPLOYMENT-CHECKLIST.md §1) — GitHub Actions is
  `main`-only and never deploys `dev`. Staging is fully isolated from prod (`*_STAGING` KV
  namespaces, `*-staging` R2 buckets, `mw-novels-staging` Firestore
  project); `python3 tools/seed-staging.py` refreshes the data subset,
  `python3 tools/staging-isolation-check.py` verifies no binding
  drifted back onto prod. Visitor view (maintenance pages, no admin
  bypass): sign in at staging with `morganwilkinson0+visitor@gmail.com`
  — a real non-admin Access identity.
- Branch previews deploy locally to
  `<branch-alias>.morganwilkinson-staging.pages.dev` via the
  DEPLOYMENT-CHECKLIST.md §1 wrangler recipe — pushes no longer
  auto-deploy. A manually dispatched `deploy.yml` run on the branch
  still posts/syncs the `**Latest deploy:**` marker line.
- Every PR must include a `## Preview` section with **both** links: the
  branch preview alias and `https://staging.morganwilkinson.com`
  (deep-linked to the affected path) for authenticated testing.
- Preview links must deep-link the page(s) being tested — one link per
  affected page; prefer branch-alias URLs over pinned `<hash>` URLs.
- After a PR merges to `main`, the local shipped branch is deleted
  without asking (`git branch -D`) — squash merges mean `-d` refuses;
  `-D` is correct. Repo also has auto-delete-on-merge enabled.
- After any deploy or PR, run `docs/DEPLOYMENT-CHECKLIST.md` — it
  proves the site is actually healthy (bindings populated, gated apps
  live, workers ticking), not just green in CI. A bound-but-emptied
  secret looks fine until the runtime checks say otherwise (issue #98).

## Development workflow specifics

- Run `npm test` when changing Cooking Hub — Node's built-in test
  runner, lives under `tests/recipe-box/`.
- Secrets live only in GitHub Actions secrets.

## Package & dependency security (required)

The global vetting rules apply and `docs/PACKAGE-SECURITY.md` is this
repo's authoritative checklist — it covers npm (`package.json`) and
Python (`tools/*.py`) alike. Repo specifics: always commit
`package.json` + `package-lock.json` together; run `npm audit` (or
`pip-audit`) after installing; no `--no-save` side installs.

## Same-apex links (required)

Code must never hardcode `https://morganwilkinson.com` (or
`https://staging.morganwilkinson.com`) when generating a link on the
site's own apex — share links, invite links, email bodies, redirects,
API responses. A URL minted on staging that points at prod silently
defeats the whole isolation setup (issue #119 follow-up).

- In a request handler, use `siteBase(env, request)` from
  `functions/_lib/cf.js` — returns the request's own origin, so prod,
  staging, and every branch preview each get the right host for free.
- In requestless contexts, `siteBase(env)` falls back to `SITE_BASE`
  (plain env var on both Pages projects), then the prod apex.
- Static HTML/JS should use root-relative paths (`/apps/...`).
- Links to *other* subdomains (workshop, ha, bambu, ...) may stay
  absolute — they have no staging twins and are external services.

## UI conventions (required)

- **Every page must be reachable by a direct link or button** — no
  orphan pages. A new page under `/apps/*` ships with its entry in the
  owning app's nav/hub (e.g. the pets registry in
  `public/apps/pets/pets.js`) in the same PR.
- **User-facing copy stays plain and descriptive — no cute or playful
  terminology.** Labels say what they do ("Take offline", "maintenance
  mode"), not metaphors ("parked", "unpark"). Applies to buttons,
  badges, prompts, flash messages, and user-visible docs.
- New in-repo app pages (`/apps/*`, `/admin`, or future children) size
  their main card container to **`max-width: 1240px`** — the
  established width (`novels-card`, `admin-card` on top of brand.css
  `.card`). Match it rather than inventing a new width.
- **Printable pages** (e.g. `/apps/pets/print`): `@page` margin `0.6in`,
  body type `9pt`, ink-friendly black-on-white (no fills, hairline
  rules only). Multi-column layouts use CSS multi-column in
  `@media print` (`column-count`, `display: contents` on the grid's
  column wrappers) — a CSS grid cannot fragment across pages. Keep
  sections whole at breaks (`break-inside: avoid` on blocks/items,
  `break-after: avoid` on section labels), put trailing footers inside
  the column flow, and reset the shared `body { min-height: 100vh;
  padding }` in `@media print` (it mints a blank trailing page). Verify
  every printable with a generated Letter PDF before shipping: page
  count, no blank pages, no orphaned footers/labels.

## App isolation (required)

Apps hosted under morganwilkinson.com are **independent of each
other**. They must never share databases, rules files, secrets, or
other backend infrastructure — each app owns its own resources end to
end (its own Firebase/GCP project, KV namespaces, Workers, etc.).

The single exception is this repo — the **orchestrator**: it hosts the
`/apps` hub, shared brand assets (`brand.css`/`brand.js`/`theme-core.js`
— vendored copies in the workshop repo stay in sync), the site theme
APIs (`/api/theme`, `/theme.js`, `/apps/api/settings/*`,
`/admin/api/theme`), and Cloudflare Access configuration, and may
reference apps' public URLs. Coordination flows through here, never
app → app.

## Cross-platform parity (required)

The apps this repo hosts that also ship natively — currently AI Hub
console (`/apps/ai/console`), Dev Toolbox (`/tools`), QR Toolkit
(`/apps/qr`), and the curated changelog (`/apps/changelog`) — belong to
a cross-platform app family spanning web, iOS, macOS (`apple/`), and
Windows (`windows/`) in `morganwilkinson-native`. **A feature shipped on
one platform must be shipped on every platform that carries the app**,
and it must look and behave the same on each:

- Changing a shared app here means filing a parity tracking issue in
  `morganwilkinson-native` for each affected client in the same turn —
  including the web side when the change lands elsewhere first — and
  keeping this repo aligned with the parity spec in that repo's
  `docs/PARITY-*.md`.
- Divergence is allowed only where the form factor requires it; feature
  availability and the visual language stay equivalent, and every
  deliberate divergence is recorded in the parity spec with its reason.
- When platforms disagree on look or behavior, the owner picks the
  canonical implementation per conflict — never pick silently.
- Apps that exist only here (pets, pantry, novels, admin, …) are out of
  scope. Adding a new app to the family means committing to all four
  platforms.

## Repo context

- Static site in `public/` on Cloudflare Pages — project
  `morganwilkinson` (prod, `main`) and `morganwilkinson-staging`
  (`dev` + branch previews).
- `README.md` has the full subdomain map: 6 home services behind the
  `home-server` Cloudflare Tunnel (nginx → `*.local` → Docker), plus
  the Cloudflare-hosted workshop/Pages/Workers apps that live in the
  3d-printer-workshop repo.

## Cloudflare API access

A Cloudflare API token ("devin-agent", Access: Apps and Policies +
Pages edit) lives at `~/.cloudflare-api-token` on the Mac — path only,
never copy the value into the repo or chat. Use it for Access
app/policy management, Pages env vars, etc. `tools/site-users.py`
wraps the common allowlist operations; `tools/pages-secrets.py` wraps
Pages env var/secret changes.

A Cloudflare Access service token pair for the staging app
(`CF_ACCESS_CLIENT_ID` / `CF_ACCESS_CLIENT_SECRET`) lives at
`~/.cf-access-service-auth.env` (600 perms, dotenv format) — path only,
never copy values into the repo or chat. Use it for programmatic
requests to `staging.morganwilkinson.com`.

**Pages `deployment_configs` footgun (learned the hard way, issue
#98):** `env_vars` PATCHes merge per key — send only the keys you mean
to change, and NEVER echo a GET's `env_vars` back into a PATCH: the API
blanks secret values on read, so writing the map back empties every
secret (that's what wiped the site's secrets on 2026-10-12).
`{KEY: null}` deletes a var.

## Worktree setup

- install: `npm ci`   # package-lock.json present
- secrets: Cloudflare-side env vars/secrets — see this profile's secrets notes; never copy secret values into the worktree
