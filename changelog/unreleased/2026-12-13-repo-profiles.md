# Per-repo profiles — centralize repo rules into the global ruleset

- **Status:** Pending
- **Type:** Feature
- **Branch:** `chore/rules-centralization`

## What changed
New `rules/repos/<repo-name>.md` profile files hold each repo's
operational context (deploy commands, service tables, security policies,
architecture notes) in one place — the plugin — instead of scattered
repo-level AGENTS.md/CLAUDE.md/.cursor/.devin rule files. AGENTS.md gains
one index line pointing agents at the profile for their working
directory. Repos keep only a short pointer file.

## Why
Repo rule files duplicated the global ruleset and had silently drifted
from it (several repos still required approval for `dev` merges, which
the global pipeline automated). One managed location ends the drift.
