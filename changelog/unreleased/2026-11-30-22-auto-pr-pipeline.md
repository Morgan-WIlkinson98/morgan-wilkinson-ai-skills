# Automate dev merge and PR creation; gate only merges to main

- **Status:** Pending
- **Type:** Change
- **Issue:** [#22](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/22)
- **Branch:** `feature/22-auto-pr-pipeline`

## What changed
Finishing a feature branch now runs the whole pipeline without asking: merge into `dev`, push `dev`, compile the changelog, push the branch, and open the PR to `main`. The approval gate now covers only actions that get code onto `main` (PR merges, main-bound pushes, GitHub MCP writes to `main`) plus the existing safety gates for irreversible or externally visible actions (force pushes, remote deletes, tag/all/mirror pushes).

## Why
Routine pushes and PR creation were approval-gated even though they are reversible pipeline steps, which added a manual checkpoint to every feature. Narrowing the gate to merge-to-main and genuinely destructive actions keeps the real control while letting the pipeline run end to end.
