# Require feature parity across the app family's platforms

- **Status:** Pending
- **Type:** Feature
- **Issue:** [#41](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/41)
- **Branch:** `feature/41-cross-platform-parity`

## What changed
Both app-family repo profiles (`morganwilkinson.com.md`, `morganwilkinson-native.md`)
gained a "Cross-platform parity (required)" rule: a feature shipped on one
platform must ship on every platform that carries the app (web, iOS, macOS,
Windows), with same-turn parity tracking issues, recorded form-factor
divergences, and owner-picked canonical implementations per conflict.

## Why
The four clients drifted with no standing obligation to replicate features —
a capability lands on one platform and the others silently fall behind, and
deliberate divergences go undocumented.
