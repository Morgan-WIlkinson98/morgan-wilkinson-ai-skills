---
description: "Rules for the morganwilkinson-ios repo — apply when the working directory is /Users/morganwilkinson/Development/morganwilkinson-ios"
trigger: model_decision
---

# morganwilkinson-ios — repo context

Native SwiftUI iPhone app for morganwilkinson.com: AI Hub console, Dev
Toolbox, QR Toolkit, and a curated changelog for those three apps. The
server side lives in `Morgan-WIlkinson98/morganwilkinson.com`
(local: `/Users/morganwilkinson/Development/morganwilkinson.com`).

## Spec first

`docs/SPEC.md` is the implementation spec — scope, architecture,
milestones (M0–M3) and acceptance criteria. Read it before starting
work, and update it in the same PR when a decision changes it. Record
spike outcomes and design decisions in `docs/AUTH.md` /
`docs/DECISIONS.md` as the spec directs.

## Hard constraints

- **Free signing (Personal Team).** v1 must not request any capability
  the paid Apple Developer Program gates (Push Notifications, iCloud,
  Associated Domains, Sign in with Apple). Check Apple's supported
  capabilities table before adding any entitlement.
- **No third-party packages by default.** Apple frameworks only; any
  Swift package goes through the global dependency vetting + owner
  approval.
- **Never embed secrets** — no Access service tokens or API keys in the
  bundle or repo. User Access tokens live only in the Keychain.

## Website contract

The app calls website endpoints directly; verify against the website
repo's current `main` before relying on any shape:

- `functions/apps/ai/console/api/state.js` and `file.js` (AI Hub API)
- `functions/_lib/ai-queue.js` (limits, models, media engines)
- `functions/_lib/cf.js#getIdentity` (Access JWT via cookie or header)
- `public/apps/changelog/changelog.json` (entry schema)

Keep `docs/API-CONTRACT.md` (spec §7.6) in sync, with the website commit
SHA it was verified against. Server-side changes the app needs are
website-repo issues, never edits from this repo.

**KV budget:** a full `GET /apps/ai/console/api/state` costs one KV LIST
against an account-wide 1,000/day cap. Only poll `?thread=<id>`; never
put a full load on a timer.

## Testing

- Unit tests: `xcodebuild test` on a simulator (CI runs the same).
- Authenticated flows: test against `https://staging.morganwilkinson.com`
  (the website's `dev` deploy), never prod-first.
- On-device builds expire every 7 days on the free tier — rebuild from
  Xcode to re-sign.
