---
description: "Rules for the morganwilkinson-native repo — apply when the working directory is /Users/morganwilkinson/Development/morganwilkinson-native or its morganwilkinson-native-wt/* worktrees"
trigger: model_decision
---

# morganwilkinson-native — repo context

Native apps for morganwilkinson.com. v1 is one multiplatform SwiftUI
app for **iPhone and Mac** under `apple/`: AI Hub console, Dev Toolbox,
QR Toolkit, a curated changelog for those three apps, and a Mac menu
bar extra. The name is platform-neutral — future clients get their own
top-level folder (`windows/`, `android/`) and `docs/SPEC-<platform>.md`.
Formerly `morganwilkinson-ios` (GitHub redirects the old URL). The
server side lives in `Morgan-WIlkinson98/morganwilkinson.com`
(local: `/Users/morganwilkinson/Development/morganwilkinson.com`).

## Spec first

`docs/SPEC.md` is the implementation spec — scope, architecture,
milestones (M0–M4) and acceptance criteria; §17 covers the Mac. Read it
before starting work, and update it in the same PR when a decision
changes it. Record spike outcomes and design decisions in
`docs/AUTH.md` / `docs/DECISIONS.md` as the spec directs.

## Cross-platform parity (required)

This repo ships one app family on several platforms: iOS and macOS under
`apple/`, Windows under `windows/` — alongside the web versions hosted
in `morganwilkinson.com`. Within the features this family ships —
currently AI Hub console, Dev Toolbox, QR Toolkit, and the curated
changelog — **a feature shipped on one platform must be shipped on all
platforms that carry it**, and it must look and behave the same on each:

- Adding or changing a feature on any platform means filing a parity
  tracking issue for each other platform in the same turn, and updating
  the parity spec (`docs/PARITY-*.md`) so the target stays written down
  rather than tribal.
- Divergence is allowed only where the form factor requires it (iPhone
  tab bar vs. Mac sidebar, camera vs. no camera, menu bar extra). Feature
  availability and the visual language stay equivalent. Record every
  deliberate divergence in the parity spec with its reason.
- When platforms disagree on look or behavior, the owner picks the
  canonical implementation per conflict — never pick silently. Record
  the decision in the parity spec.
- Site apps that exist only on the web (pets, pantry, novels, …) are out
  of scope — the rule binds only the platforms that ship a given
  feature. Adding a new app to the family means committing to all four
  platforms.

## Hard constraints

- **Free signing (Personal Team).** Neither platform may request a
  capability the paid Apple Developer Program gates (Push Notifications,
  iCloud, Associated Domains, Sign in with Apple). Check Apple's
  supported-capabilities tables before adding any entitlement.
- **Mac: no restricted entitlements at all** (Apple TN3125) — that is
  what keeps the Mac build free of a provisioning profile and its 7-day
  expiry. Only App Sandbox + hardened-runtime entitlements. The Mac uses
  the **file-based keychain** (`SecItem` without
  `kSecUseDataProtectionKeychain`); data protection keychain access
  groups need a profile (Apple TN3137). iOS uses the data protection
  keychain. Both behind one `Keychain` protocol.
- **Platform code stays in shells.** `#if os(...)` only in `apple/.../iOS/`,
  `apple/.../macOS/`, and small adapters — never in feature stores/models.
- **No third-party packages by default.** Apple frameworks only; any
  Swift package goes through the global dependency vetting + owner
  approval.
- **Never embed secrets** — no Access service tokens or API keys in the
  bundle or repo. User Access tokens live only in the Keychain.
- **No offline AI data** — thread content is in memory only on both
  platforms (spec §15).

## Website contract

The apps call website endpoints directly; verify against the website
repo's current `main` before relying on any shape:

- `functions/apps/ai/console/api/state.js` and `file.js` (AI Hub API)
- `functions/_lib/ai-queue.js` (limits, models, media engines)
- `functions/_lib/cf.js#getIdentity` (Access JWT via cookie or header)
- `public/apps/changelog/changelog.json` (entry schema)

Keep `docs/API-CONTRACT.md` (spec §7.6) in sync, with the website commit
SHA it was verified against. Server-side changes the apps need are
website-repo issues, never edits from this repo.

**KV budget:** a full `GET /apps/ai/console/api/state` costs one KV LIST
against an account-wide 1,000/day cap. Only poll `?thread=<id>`; never
put a full load on a timer — including the Mac menu bar extra.

## Testing

- Unit tests: `xcodebuild test` for the iOS simulator **and** the macOS
  destination (CI runs both).
- Authenticated flows: test against `https://staging.morganwilkinson.com`
  (the website's `dev` deploy), never prod-first.
- iPhone builds expire every 7 days on the free tier — rebuild from
  Xcode to re-sign. Mac builds don't expire (no profile) — if one stops
  launching, a restricted entitlement slipped in.

## Local installs

Installing a build on Morgan's Mac or iPhone ends with exactly one copy:
`/Applications/MW.app` on the Mac, the device's single
`com.morganwilkinson.app` on iPhone. Find strays before and after
installing:

- `mdfind "kMDItemCFBundleIdentifier == 'com.morganwilkinson.app'"`
- `fd -t d '^MW.app$' ~/Library/Developer /tmp ~/Downloads ~/Applications /Applications`
- Sims: `xcrun simctl uninstall <udid> com.morganwilkinson.app`; boot
  shutdown sims headless first. Cloned test devices under
  `~/Library/Developer/XCTestDevices` are removed by path.
- iPhone: `xcrun devicectl device info apps --device <udid>` — a matching
  bundle ID replaces in place, so the device never holds two copies.
- Clear stale `DerivedData/MorganWilkinson-*` folders and the CoreDevice
  delta cache `~/Library/Containers/com.apple.CoreDevice.CoreDeviceService/**/AppInstallationBinaryDeltas/com.morganwilkinson.app`.
- Keep `~/Library/Containers/com.morganwilkinson.app` and
  `~/Library/Caches/com.morganwilkinson.app` — the live app's own data.

## Worktree setup

- nothing to install — Xcode project (`apple/MorganWilkinson.xcodeproj`)
