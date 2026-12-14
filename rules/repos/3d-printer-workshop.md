---
description: "Rules for the 3d-printer-workshop repo — apply when the working directory is /Users/morganwilkinson/Development/3d-printer-workshop or /Users/morganwilkinson/Development/A 3D Printer Workshop (two local clones of the same GitHub repo)"
trigger: model_decision
---

# 3d-printer-workshop — repo context

Repo-specific operational context moved here from the repo's former AGENTS.md.
Behavioral/workflow rules come from the global ruleset; everything below is
what is unique to this repo.

## App isolation (required)

Apps hosted under morganwilkinson.com are independent of each other —
this app must never share databases, rules files, secrets, or other
backend infrastructure with other apps (e.g. the Automated-Novel-Scraper
repo). This app owns its Firebase project (`a-3d-printer-workshop`)
end to end. The only cross-app touchpoint allowed is the orchestrator
repo (morganwilkinson.com), which hosts the hub and Access config.

## Preview & deploy

- `dev` deploys to its own preview: `dev.workshop-preview-3bx.pages.dev`.
- PRs that change pages must include a `Preview` section that links
  directly to the page(s) being tested, not the site root — e.g.
  `https://<branch>.workshop-preview-3bx.pages.dev/pages/price-monitor.html`.
  One link per affected page when a feature spans multiple pages/steps.
- The deploy-preview workflow auto-upserts a `**Latest deploy:** <branch-alias>`
  marker line into the Preview section on every push; prefer the branch-alias
  form (`<branch truncated to 28 chars>`) over pinned `<hash>` URLs so links
  don't go stale. The auto-comment on the PR does not replace deep links in
  the PR body.
- Every PR also needs numbered "How to use / test" steps a reviewer can
  follow on the preview link(s), written for someone with zero context.
- After any deploy or worker push, run `dev-docs/DEPLOYMENT-CHECKLIST.md` —
  a green deploy proves files uploaded, not that the workshop works.
- PR review checklist extras for this repo: responsive design maintained,
  dark mode compatibility preserved, accessibility considered.

## Development guidelines

- Data structure changes: update export/import version numbers, provide
  migration logic for existing data, test with existing user data,
  document schema changes in README.
- Analytics: maintain three-tier complexity (Simple, Medium, Advanced);
  ensure all new data fields are included in analytics; test queries with
  various data combinations; give clear user feedback for query errors;
  maintain export functionality for all query types.

## Package & dependency security

This repo is currently dependency-free (no `package.json`, no
`requirements.txt`), so every dependency added is a new-dependency security
decision — complete the vetting checklist in `PACKAGE-SECURITY.md` before
any install/upgrade/add. Any automatic-reject condition (known
Critical/High vuln, malicious-package listing, unverifiable authenticity,
remote-code install) stops the install — see the full policy in
`PACKAGE-SECURITY.md`.

## Data Safety — Deletes (CRITICAL)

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

## Package Policy — Build vs. Install (approval required)

Shared rule across the morganwilkinson.com app family (site,
Automated-Novel-Scraper, 3d-printer-workshop, home-server). Before
reaching for a third-party package, always try to build the
functionality in-repo first:

1. **Attempt a hand-rolled solution first** — standard library, an
   already-installed dependency, or a modest amount of new code.
2. **Weigh build vs. install and present both options to the user**
   before implementing — implementation effort and complexity,
   long-term maintenance burden, security/supply-chain surface, what
   the third-party package actually buys — plus your recommendation.
3. **Proceed only after the user approves the path** — never add a new
   dependency unilaterally.

## Project context

### Terminology
- **Spool**: A complete filament spool with plastic housing and filament
  ready for printing
- **Refill**: A roll of filament without the spool housing - can be
  purchased independently and used to refill empty spools
- **Refills are independent**: Can be purchased and tracked without any
  existing spool of that color or material
- **Conversion**: Refills can be converted to spools when loaded onto
  empty spool housing, and filament spools back to refills — the
  converted item keeps its id so print history stays attached
- **Build Plates**: The X2D printer has 3 distinct build plates - Cool
  Plate, Engineering Plate, and Textured PEI Plate (the standard plate
  that comes with the printer)

### Design Philosophy
- Single-file architecture for simplicity
- Offline-first with localStorage persistence
- Optional cloud sync via Firebase
- Privacy-focused (no accounts required)
- Progressive enhancement approach

## Print tracking

### Available tools (`tools/print-tracker/`)

- **bambu-poller Worker** (`workers/bambu-poller/`): production print
  detection — cron-polls Bambu Cloud task history and appends to
  `pending-prints.json` in KV. Re-auth every ~90 days via its admin UI
  (see its README).
- **auto-print-tracker.py** (retired 2026-09-29): Polled
  Moonraker/OctoPrint/Bambu (LAN MQTT) for completed prints and produced
  `pending-prints.json`. Live config + state live in
  `home-server/shared-storage/secrets/` (gitignored, not web-served). An
  AES-256-encrypted backup of the config is committed at
  `tools/print-tracker/print-tracker-config.json.enc` — never commit the
  plaintext config.
- **migrate-v5-to-v6.py**: Migrates v5 (spool-centric usage) data to v6
  (print-centric prints).

### Workflow for adding print logs
1. **Auto prints** — click "Auto prints" in the Printventory Usage log
   tab to import prints detected by the tracker
2. **Manual entry** — add print logs directly in the Printventory app

### Print-centric data model (v6)

Printventory v6 stores print jobs as `prints`, where each print has one
project, date/time, build plate, plate name, status
(`completed`/`failed`/`cancelled`, export v10), and a `filaments` array.
Each filament entry is `{spoolId, amount}` plus a `label`/`colorHex`
display snapshot (export v8) so history stays readable after the
inventory record is deleted — deleting a spool/refill never removes
prints. This replaces the old v5 `usage` array which stored one spool
entry per log line. The app will automatically migrate v5 backups to v6
on import.

### Important notes
- Printventory app is the source of truth for filament inventory
- Always check for duplicates before adding new print logs

## Build plate compatibility system

The Printventory app includes build plate compatibility tracking for the
Bambu Lab X2D printer:

- **Cool Plate** (SuperTack): Low-temp materials only — PLA, PETG, PET,
  PVA, BVOH. CF/GF variants and TPU damage the coating and are excluded
- **Engineering Plate**: High-temp/engineering materials — PLA, PET-CF,
  PETG-CF/GF, ABS, ASA, HIPS, PC/Polycarbonate, Nylon/PA family
  (PA6/11/12, PAHT, PPA), PPS, TPU/TPE, PP/Polypropylene (PP requires PP
  glue)
- **Textured PEI Plate**: All-rounder — PLA, PET/PETG, ABS, ASA,
  HIPS, TPU/TPE/TPC, PC/Polycarbonate, Nylon/PA family, PVA/BVOH/PVB,
  including CF/GF variants
- Matching is substring-based per material family (`PA` catches
  PA6/PA12/PPA, `PET` catches PETG/PET-CF); `excludeMaterials` lists per
  plate remove false positives, and materials containing "resin" get no
  badges

Compatibility features: automatic badge display per spool card,
build-plate filtering, real-time form feedback on material entry, and
build-plate/plate-number fields on print logs. Compatibility is derived
automatically from material type — no manual assignment.
