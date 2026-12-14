---
description: "Rules for the image-generation repo — apply when the working directory is /Users/morganwilkinson/Development/image-generation"
trigger: model_decision
---

# image-generation — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md (removed — the rest of that file was the standard global
workflow).

## Package & dependency security

Never install, upgrade, or add a dependency without completing the
vetting checklist in `docs/PACKAGE-SECURITY.md` — `pip install` is
remote code execution; treat every dependency as a security decision.
Repo specifics:

- Exact versions only, committed in `backend/requirements.txt` (use
  `--require-hashes` where practical).
- Approved registries: PyPI + the existing PyTorch CPU index only — no
  unapproved registries, no `curl | sh`.
- Report a vetting summary and get approval before any install not
  already in `requirements.txt`.
- Post-install: run `pip-audit`, review the transitive tree
  (`pipdeptree` / deps.dev), re-run the smoke check.

See `docs/PACKAGE-SECURITY.md` for the full policy, automatic reject
conditions, and handy one-liners.

## Shipping

"Ship to `main`" procedures (including syncing `dev` after the merge)
live in `docs/DEPLOYMENT-CHECKLIST.md`.
