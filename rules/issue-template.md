---
description: "Standard template for every GitHub issue an agent creates — apply when writing issue bodies. Covers origin, problem, proposed plan, and acceptance criteria."
trigger: model_decision
---

# GitHub Issue Template

Every issue body follows this structure. Drop a section only when it
genuinely doesn't apply — never skip Origin or Problem. The goal: another
session (or the user, weeks later) can pick the issue up cold.

## Title

Short and imperative — "<verb> <thing>", e.g. "Fix empty-state crash on
Cooking Hub" or "Add backup verification to deploy checklist". No "Bug:",
"Feature:" prefixes — the body and labels carry the type.

## Body

```markdown
## Origin
How this issue came about — user request, bug spotted in <session/PR>,
follow-up from #N, automation/scan output. Link the source when one exists.

## Problem
What it's trying to solve, stated as behavior: what happens now vs. what
should happen. For a feature: what capability is missing and who needs it.
Quantify where useful ("fails on every fresh clone", "adds ~4s to deploy").

## Proposed plan
1. Numbered implementation steps — approach and key decisions.
2. Alternatives rejected, one line each, when the choice wasn't obvious.
Enough detail that the work can start without re-deriving the approach.

## Acceptance criteria
- [ ] Observable, checkable outcomes that mean "done"
- [ ] Including test/verification expectations

## Out of scope
Adjacent work deliberately excluded from this issue. (Omit if none.)

## Links
Related issues, PRs, docs. (Omit if none.)
```

## Notes for agents

- Issues are still one-per-piece-of-work, created before branching —
  see "Branching & issues" in AGENTS.md.
- Fill every section with real content, not placeholders — an empty
  "Proposed plan" is worse than an honest "approach TBD, needs discussion".
- When an issue came from a user conversation, say so plainly in Origin —
  "Requested by Morgan in session chat" beats inventing a formal source.
