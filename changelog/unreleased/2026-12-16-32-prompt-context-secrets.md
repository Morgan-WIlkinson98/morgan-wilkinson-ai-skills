### 2026-12-16 — Prompts get context; credentials ask-first

- **Status:** Approved
- **Type:** Feature
- **Issue:** [#32](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/32)
- **Pull request:** [#33](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/33) · [Files changed](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/pull/33/files)

**What changed:** Two rules added to `AGENTS.md`, merged into existing sections: "Explicit approval" now requires explaining in plain language what an approval-gated action or prompt-triggering command does and why before the prompt fires; "Sensitive data" now requires asking first (naming the credential and why) before any keychain/secrets/`.env` read, forbids secrets in commits/docs/changelogs/PRs, and keeps retrieved secrets out of chat beyond the minimum needed.

**Why:** The rules lived only in the local fallback `~/.config/devin/AGENTS.md`, so sessions running under the plugin missed them — bare permission prompts arrived without context and credential lookups had no explicit etiquette.
