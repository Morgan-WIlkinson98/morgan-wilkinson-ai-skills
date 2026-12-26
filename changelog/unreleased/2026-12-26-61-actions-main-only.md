# Make GitHub Actions main-only in plugin rules and workflows

- **Status:** Pending
- **Type:** Change
- **Issue:** [#61](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/61)
- **Branch:** `feature/61-actions-main-only`

## What changed
The plugin's own `validate.yml` and `diagrams.yml` no longer trigger on `dev` pushes, and AGENTS.md gains the explicit rule: GitHub Actions triggers on `main` pushes and PRs only; betas, previews, and staging deploys are always built/deployed locally via each repo's deployment checklist. The morganwilkinson.com repo profile no longer claims pushes auto-deploy previews, and the README workflow descriptions match.

## Why
Dev-push triggers contradicted the org rule that Actions minutes are reserved for `main` (PR checks + release); rules that told agents to expect auto-deploying previews would keep generating wrong behavior.
