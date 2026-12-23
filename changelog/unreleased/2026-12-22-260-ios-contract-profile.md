# Native-app contract section in the morganwilkinson.com profile

- **Status:** Pending
- **Type:** Change
- **Issue:** Morgan-WIlkinson98/morganwilkinson.com#260
- **Branch:** `feature/260-ios-contract-profile`

## What changed
`rules/repos/morganwilkinson.com.md` gains a "Native app contract
(required)" section listing the five files the iOS/macOS/Windows apps
consume directly (console state/file APIs, ai-queue limits, cf.js
identity, changelog.json schema) and requiring an **iOS impact:
none/additive/breaking** line on any PR touching them, with a linked
native-repo issue for breaking changes.

## Why
Server and client live in different repos, so a contract break only
surfaces when someone opens the app. The website-side half
(CONTRIBUTING rule, PR template line, reminder workflow) ships as
morganwilkinson.com's own PR for the same issue.
