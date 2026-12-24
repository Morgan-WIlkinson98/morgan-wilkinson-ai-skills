# Add goal-completeness rule to global rules

- **Status:** Pending
- **Type:** Change
- **Issue:** [#48](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/48)
- **Branch:** `feature/48-goal-completeness`

## What changed
New AGENTS.md section "Goal completeness — the goal defines the scope":
implementing a feature means making it work end-to-end and shippable,
including prerequisites discovered along the way that fall outside the
stated scope. `rules/coding-behavior.md` reconciles the rule with
simplicity-first (necessary, not speculative) and goal-driven execution
(done means works, not checklist ticked).

## Why
A session finished an issue's listed items but left the feature
non-functional — it couldn't serve episodes because a required subcommand
was missing. Reporting a gap is not done; the goal defines the scope.
