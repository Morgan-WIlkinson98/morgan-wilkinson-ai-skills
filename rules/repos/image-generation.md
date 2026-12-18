---
description: "Rules for the image-generation repo — apply when the working directory is /Users/morganwilkinson/Development/image-generation or its image-generation-wt/* worktrees"
trigger: model_decision
---

# image-generation — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md (removed — the rest of that file was the standard global
workflow).

## Package & dependency security

The global vetting rules apply and `docs/PACKAGE-SECURITY.md` is this
repo's authoritative checklist. Repo specifics:

- Exact versions only, committed in `backend/requirements.txt` (use
  `--require-hashes` where practical).
- Approved registries: PyPI + the existing PyTorch CPU index only.
- Post-install: run `pip-audit`, review the transitive tree
  (`pipdeptree` / deps.dev), re-run the smoke check.

## Shipping

"Ship to `main`" procedures (including syncing `dev` after the merge)
live in `docs/DEPLOYMENT-CHECKLIST.md`.

## Worktree setup

- TODO(verify): `backend/` and `frontend/` exist and a `requirements.txt` was seen; install commands not confirmed
