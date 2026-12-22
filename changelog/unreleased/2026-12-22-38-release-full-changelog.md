# Inline the full changelog list in every release artifact

- **Status:** Pending
- **Type:** Change
- **Issue:** [#38](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/38)
- **Branch:** `feature/38-release-full-changelog`

## What changed
Release PRs and release surfaces (GitHub Release notes, tag messages) must now inline the full compiled text of every changelog entry they ship — title, type, issue, what changed, why — instead of only linking to CHANGELOG.md or the entry files. `crucible`'s repo rules name the same requirement for its CI-published GitHub Releases.

## Why
Links forced reviewers to click through to see what a release carried; the changelog itself is the content a release needs to show.
