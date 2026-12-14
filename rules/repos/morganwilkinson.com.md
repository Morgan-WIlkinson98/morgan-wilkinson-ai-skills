---
description: "Rules for the morganwilkinson.com repo — apply when the working directory is /Users/morganwilkinson/Development/morganwilkinson.com (or its .worktrees/* checkouts)"
trigger: model_decision
---

# morganwilkinson.com — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md (removed). `CONTRIBUTING.md` remains the contributor doc.
This repo is the **orchestrator** for the morganwilkinson.com app
family.

## Documentation sync (required)

Any change to code, config, infrastructure, or deploy behavior MUST
update the docs in the **same PR** so they always match the real state:

- `README.md` — service/subdomain tables, stack, workflow
- `docs/ARCHITECTURE.md` — D2 architecture diagram
  (`docs/diagrams/architecture.d2` → `.svg`) + security posture table
- `CONTRIBUTING.md` — if the workflow itself changed

Never leave docs describing retired services, dead URLs, or removed
infrastructure. If you notice stale docs while working, fix them.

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

## Workflow specifics

- `dev` deploys to `staging.morganwilkinson.com` — the only place
  Access-gated features (`/apps`, `/admin`) can be tested before
  production. Staging is fully isolated from prod (`*_STAGING` KV
  namespaces, `*-staging` R2 buckets, `mw-novels-staging` Firestore
  project); `python3 tools/seed-staging.py` refreshes the data subset,
  `python3 tools/staging-isolation-check.py` verifies no binding
  drifted back onto prod. Visitor view (maintenance pages, no admin
  bypass): sign in at staging with `morganwilkinson0+visitor@gmail.com`
  — a real non-admin Access identity.
- Every push to any branch auto-deploys a preview at
  `<branch-alias>.morganwilkinson-staging.pages.dev`; the deploy
  workflow auto-appends a `**Latest deploy:**` marker line.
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

## Agent operating rules

- **Never steal focus on the user's machine** — do not run commands
  that open browser windows or GUI apps: no `devin auth login`, no
  `open`, no `osascript … activate`, no auth/login flows that pop
  Chrome. Several `devin` subcommands open a login page when
  credentials are invalid — prefer programmatic checks (`devin acp` +
  `authenticate` with `meta.api_key`, HTTP API calls) over interactive
  CLI commands. If a browser step is genuinely required, print the URL
  and ask the user to open it themselves.
- **Merges to `main` are scoped literally, never expanded (HARD
  RULE).** An instruction like "merge the PRs" means ONLY the specific
  PRs created or explicitly named in the current conversation. It never
  means "all open PRs", "everything on dev", or a `dev`→`main` release
  train — those are each separate, irreversible production decisions
  that need their own explicit instruction. If the set of PRs to merge
  is even slightly ambiguous, STOP and list the candidates by
  number/title and ask the user to confirm the exact set before merging
  anything. The same scoping applies to production deploys: deploying
  `main` is only justified by the merges the user actually authorized.

## Package & dependency security (required)

Never install, upgrade, or add a dependency without completing the
vetting checklist in `docs/PACKAGE-SECURITY.md` — applies to npm
(`package.json`) and Python (`tools/*.py`) alike. Pin exact versions;
always commit `package.json` + `package-lock.json` together; run
`npm audit` (or `pip-audit`) after installing; agents post a vetting
summary and get approval before any install not already in the
manifest/lockfile — no `--no-save` side installs, no `curl | sh`, no
new registries.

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

## Data safety — deletes (CRITICAL)

Shared rule across the morganwilkinson.com app family (site,
Automated-Novel-Scraper, 3d-printer-workshop, home-server). Any delete
of user data — a UI action, a script or migration, or an agent-run
command — must guarantee no important data is lost:

- **Say exactly what will be deleted and get explicit approval first**
  — which records, how many, and side effects like orphaned
  references. UI confirm dialogs must describe what is actually
  removed; never claim related records are deleted when they aren't.
- **Compound create-then-delete operations must be atomic or strictly
  ordered.** When an action creates a replacement and removes the
  original (convert, migrate, move), the delete must never run unless
  the create succeeded — use a transaction/batch where the store
  supports one, or gate the delete on the write's success. A failed
  operation leaves the original data untouched.
- **Check dependents before deleting** a record other data references —
  preserve what the references need (snapshot metadata, keep ids,
  migrate references) or block the delete.
- **Prefer recoverable deletes** — soft-delete/archive flags, backups,
  export-before-migration — wherever practical.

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
