# Add install-cleanup and beta-removal rules

- **Status:** Pending
- **Type:** Change
- **Issue:** [#44](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/44)
- **Branch:** `feature/44-install-cleanup-rules`

## What changed
New rules: a local install of a production build must leave exactly one
copy on the machine (with enumeration commands for where strays hide),
and any merge that promotes a version to production must remove the
beta/preview builds it replaces in the same turn. The
morganwilkinson-native repo profile documents the MW-specific cleanup
mechanics.

## Why
Installing the latest MW build left ~32 stray copies across DerivedData,
simulators, XCTestDevices, and caches — installs had no cleanup step, and
no rule covered removing betas once their version ships to production.
