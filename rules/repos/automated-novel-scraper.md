---
description: "Rules for the Automated-Novel-Scraper repo — apply when the working directory is /Users/morganwilkinson/Development/Automated-Novel-Scrapper (note the local dir is misspelled 'Scrapper') or its Automated-Novel-Scrapper-wt/* worktrees"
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

## Documentation sync — which docs

The global doc-sync rule applies; the docs that describe this repo's
state and must be updated in the same PR as any behavior change:

- `README.md` — setup, stack, features
- `AGENTS.md` — if rules/processes changed
- Any other docs the change touches

## Secrets discipline

Secrets live only in GitHub Actions secrets — never in source,
`config.py`, tests, or other committed files. This repo's secrets
(names only — never copy values):
`NU_RSS_FEED_URL`, `FIREBASE_SERVICE_ACCOUNT_JSON`, `NU_COOKIES`.

## Package & dependency security

The global vetting rules apply and `docs/PACKAGE-SECURITY.md` is this
repo's authoritative checklist. Repo specifics: PyPI only — no alternate
indexes, no `--no-deps` side installs.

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

## Worktree setup

- TODO(verify): python deps — `requirements.txt` and `pyproject.toml` present; install command not confirmed
