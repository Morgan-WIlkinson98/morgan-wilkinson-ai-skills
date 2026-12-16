# Add repo profile for morganwilkinson-ios

- **Status:** Pending
- **Type:** Feature
- **Issue:** [#28](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/28)
- **Branch:** `feature/ios-repo-profile-28`

## What changed
Agents working in the new `morganwilkinson-ios` repo now get its repo context: spec location, free-signing and no-dependency constraints, the website API contract it relies on, and the KV list-op budget.

## Why
The iOS repo's `AGENTS.md` points at this profile; without it, agents there would run on the global rules alone and miss constraints that are easy to break.
