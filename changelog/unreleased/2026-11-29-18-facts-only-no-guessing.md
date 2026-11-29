# Facts only — never guess rule

- **Status:** Pending
- **Type:** Change
- **Issue:** [#18](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/18)
- **Branch:** `feature/facts-only-no-guessing`

## What changed
AGENTS.md gains a hard rule: agents must verify every claim, URL, path, command output, and status against a real source (command, file read, API response, git state) before stating it, and must say so explicitly when verification isn't possible — no asserting from assumption or memory.

## Why
Agents have stated unverified details as fact — e.g. a staging URL that didn't match the app's real on-disk path — which erodes trust in every other answer. Making "no guessing" an explicit hard rule puts verification ahead of fluency and matches the fallback rule already in `~/.config/devin/AGENTS.md`.
