# Rename the iOS repo profile to morganwilkinson-native and add macOS

- **Status:** Pending
- **Type:** Change
- **Issue:** [#30](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/30)
- **Branch:** `feature/native-repo-profile-30`

## What changed
The repo profile follows the rename `morganwilkinson-ios` → `morganwilkinson-native` and now covers the Mac app: no restricted entitlements on Mac (no 7-day profile expiry), file-based keychain on Mac, platform code kept in thin shells, tests on both platforms, and the per-platform folder layout for future clients.

## Why
The renamed repo's `AGENTS.md` points at `morganwilkinson-native.md`; without the rename agents there would load no profile and miss the Mac signing constraint, which is easy to break silently.
