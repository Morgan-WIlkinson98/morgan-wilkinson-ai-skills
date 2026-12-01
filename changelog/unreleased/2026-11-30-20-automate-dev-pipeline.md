# Automate dev merges and the post-merge pipeline

- **Status:** Pending
- **Type:** Change
- **Issue:** [#20](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/20)
- **Branch:** `feature/20-automate-dev-pipeline`

## What changed

Merging a finished feature into `dev` and pushing it no longer requires approval, and the whole post-merge pipeline — syncing `dev`, deleting the shipped branch and worktree, running `docs/DEPLOYMENT-CHECKLIST.md` — now runs automatically once a PR to `main` is approved or the user reports they merged it. The approval-gate hook exempts `git push` commands whose only ref is `dev`; pushes of other branches, PR creation, and merges to `main` still need a clear same-turn affirmative.

## Why

Every feature was costing several approval prompts for steps that aren't real decisions — `dev` pushes and post-merge housekeeping are pipeline mechanics, not shipping choices. The meaningful gate (ship to `main`) is unchanged; the prompts around it just stopped interrupting the flow.
