---
description: "Rules for the Automated-Novel-Scraper repo — apply when the working directory is /Users/morganwilkinson/Development/Automated-Novel-Scrapper (note the local dir is misspelled 'Scrapper')"
trigger: model_decision
---

# Automated-Novel-Scraper — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md and `.devin/rules/REPOSITORY_RULES.md` (both removed). Python
RSS feed scraper with Flask web UI; GitHub repo
`Morgan-WIlkinson98/Automated-Novel-Scraper`.

## App isolation (CRITICAL)

Apps hosted under morganwilkinson.com are independent of each other —
this app must never share databases, rules files, secrets, or other
backend infrastructure with other apps (e.g. the 3d-printer-workshop
repo). This app owns its Firebase project (`mw-novels`)
end to end. The only cross-app touchpoint allowed is the orchestrator
repo (morganwilkinson.com), which hosts the hub and Access config.

## Documentation sync (required)

Any change to code, config, infrastructure, or deploy behavior MUST
update the docs in the **same PR** so they always match the real state:

- `README.md` — setup, stack, features
- `AGENTS.md` — if rules/processes changed
- Any other docs the change touches

Never leave docs describing retired behavior, dead URLs, or removed
infrastructure. If you notice stale docs while working, fix them.

## Secrets discipline

Secrets live only in GitHub Actions secrets — never in source,
`config.py`, tests, or other committed files. This repo's secrets
(names only — never copy values):
`NU_RSS_FEED_URL`, `FIREBASE_SERVICE_ACCOUNT_JSON`, `NU_COOKIES`.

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

## Package & dependency security

Never install, upgrade, or add a dependency without completing the
vetting checklist in `docs/PACKAGE-SECURITY.md` — `pip install` is remote
code execution. Any automatic-reject condition in the full policy
(unpatched Critical/High CVE, malicious-package listing, unverifiable
provenance, remote-code-fetch install) means stop. Report a vetting
summary and get approval before any install not already in the manifests;
PyPI only — no alternate indexes, no `curl | sh`, no `--no-deps` side
installs.

## Python code quality

- **NEVER use backslashes in f-string expressions** — SyntaxError on
  Python < 3.12. Move string replacement operations outside f-strings:
  `processed = text.replace('\n', '<br/>'); f"{processed}"`.
- Package imports, not flat-module ones: `from data.export import
  get_statistics`. Avoid circular imports between modules.
- Follow PEP 8; use type hints for function signatures; add docstrings
  for complex functions.
- Database operations need proper error handling; file operations need
  try/except; network requests need timeouts; log errors for debugging.
- Settings go through `core/settings.py` (env → `config.py` → defaults) —
  never read `config.py` directly from app code.
- New scraping code routes through `scraping/politeness.py` — keep
  `robots.txt` checks and rate limits intact; politeness is a feature.

## Data safety rules

- **ALWAYS back up** the database (`chapters.db`) before schema changes —
  it contains the user's reading progress. Use transactions for
  multi-step operations; test migrations on a copy first.
- `config.py` contains sensitive RSS credentials — never commit it with
  real credentials; `config.example.py` is the template.
- EPUB generation requires proper HTML escaping; handle missing chapters
  gracefully; validate export file paths before writing; large exports
  need memory management.
- Backup requirements: always back up the data directory before any data
  structure changes, `config.py` before major configuration changes,
  `export.py` before EPUB export logic changes. Create a final backup
  after user confirmation when finishing work.

## Testing requirements

There is no test suite. Before marking a PR ready:

```bash
python -m compileall . -q                              # syntax
python -c "import main, web_ui, poller, queue_worker"  # imports
python web_ui.py                                        # UI boots on :6110
```

Manual checklist: Python syntax valid (no f-string errors); import
structure correct; scraper handles basic RSS feeds; web UI loads; export
functionality works; database operations don't corrupt data; RSS
authentication works if configured.

## Service facts

- Flask app runs on port 6110 by default.
- Browser automation requires proper timeout handling; Cloudflare
  challenges need user notification; RSS auth credentials live in
  `config.py`; rate limiting is important for politeness.
- Deployment: Docker container rebuild required for code changes;
  configuration changes may require container restart; data directory
  mounts must be preserved; database migrations need backup before
  execution.
- After any merge to `main` or change to the pipeline, secrets, or the
  Cloud Run job, run `docs/DEPLOYMENT-CHECKLIST.md` — a green merge only
  proves CI ran; the checklist proves data still flows.

## Infrastructure facts (verify in docs before assuming)

- `mw-novels` Firebase project is on the **Blaze plan** — billing enabled
  on account `016C4E-045E5A-AED2E2`. Firestore, Cloud Run, and other paid
  APIs can bill on overage; nothing silently upgrades anything.
- Free-tier guardrails for the Cloud Run worker: `novels_meta/worker_usage`
  monthly execution ledger + `WORKER_MAX_MONTHLY_RUNS` cap.
- Always read the repo docs/rules before answering infrastructure or
  billing-state questions — do not infer project state.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate   # Python >= 3.10
pip install -r requirements.txt
python -m playwright install chromium
cp core/config.example.py config.py   # fill in credentials — never commit it
```
