---
description: "Rules for the crucible repo — apply when the working directory is /Users/morganwilkinson/Development/crucible"
trigger: model_decision
---

# crucible — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md (removed). `CONTRIBUTING.md` remains the contributor doc.

## Documentation sync (required)

Any change to code, config, build behavior, or the supported-format
matrix MUST update the docs in the **same PR** so they always match the
real state:

- `README.md` — feature summary, install steps, platform table
- `docs/FEATURES.md` — the conversion/tool/action matrix and platform
  availability markers (✅ / 🍎 / ❌) must mirror `src/shared/*.js`
  exactly — the registry is the source of truth
- `docs/TECH.md` — architecture, engines, packaging notes
- `docs/diagrams/*.d2` + rendered `.svg` — if architecture changed

Never leave docs describing removed formats, retired engines, or dead
build steps. If you notice stale docs while working, fix them.

## Releases

- Bump the `package.json` version on the branch being shipped; after its
  PR merges, tag the squash commit on `main` `v<version>` and push the
  tag (tags are immutable — confirm the commit and version first) — CI
  builds the `.dmg` (arm64+x64) and `.exe` and publishes the GitHub
  Release. Full steps in `docs/DEPLOYMENT-CHECKLIST.md`.

## Agent operating rules

- **Never steal focus on the user's machine** — no commands that open
  browser windows or GUI apps (`open`, `osascript … activate`, auth
  flows). If a browser step is required, print the URL and ask.
- ASCII art is fine inside code comments only.

## Package & dependency security (required)

Never install, upgrade, or add a dependency without completing the
vetting checklist in `docs/PACKAGE-SECURITY.md`. In short: build-first
over install, character-by-character name verification, no unpatched
Critical/High, prefer 7–30+ day old releases, pin exact versions, always
commit `package.json` + `package-lock.json` together, run `npm audit`
after.

Dependencies that ship native binaries (`ffmpeg-static`, `sharp`,
`@napi-rs/canvas`, `ffprobe-static`) have extra packaging implications —
they must be in `asarUnpack` in `electron-builder.yml` and verified to
work inside a packaged build, not just `npm start`.

## Data safety — user files (CRITICAL)

This app **creates, moves, renames, splits, and trashes user files**.
Every operation must be safe by construction:

- **Never delete or overwrite a source file as part of a conversion** —
  outputs are always new files; collision avoidance (`outPath`) is
  mandatory.
- **Move/Trash are the only destructive actions** — Trash must use
  `shell.trashItem` (recoverable), never `fs.rm`.
- **Compound create-then-delete must be strictly ordered** — e.g.
  `joinparts` deletes nothing; `split` never removes the original. A
  failed conversion leaves the source byte-identical.
- **Verify output before reporting success** — the file must exist and
  parse/decode (tests cover this).
- If a rule can't be met, the operation doesn't ship.

## Repo context

- Electron + plain JS (no bundler); main process owns all conversion
  engines so they stay testable in plain Node (`npm test`).
- `crucible-agent` (Swift, `swift/`) is macOS-only — CGEventTap global
  drag detection, drag-pasteboard file capture, Vision OCR,
  NSSharingService. Compiled via `npm run build:agent`.
- Platform gating lives in `src/shared/` registries — never hardcode a
  `darwin` check outside the registry/converters boundary.
- Conversions must be 100% local — no network calls for file content,
  ever. That is the product's identity.
- Local verification: `npm test` (converter smoke tests) + `npm start`
  for UI flows; `npm run dist` for packaging changes.
