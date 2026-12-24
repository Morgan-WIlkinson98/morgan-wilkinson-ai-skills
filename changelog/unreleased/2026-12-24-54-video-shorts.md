# Add video-shorts skill — random scripted prompt generator for AI video series

- **Status:** Pending
- **Type:** Feature
- **Issue:** [#54](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/54)
- **Branch:** `feature/54-video-shorts`

## What changed
New `video-shorts` skill: a random scripted prompt generator for
AI-generated short-form video. Four format banks —
`formats/pick-a-planet.md` (choose-and-survive interactive reels),
`formats/story-horrortelling.md` (vertical micro-horror),
`formats/the-village.md` (serialized village micro-drama),
`formats/quirky-trait.md` (character shorts built on one weird trait) —
each with the series' anatomy and large scenario banks researched from
the real short-form formats. A stdlib-only `roll.py` makes the draw a
real random sample over bank entries. SKILL.md encodes the AI Hub
pipeline contract (episode caps, aspect, KNOWN_MEDIA engines,
auto-script, frame-chaining, render budget) and emits a copy-paste
Episode `scenes[]` spec plus a compressed Video-mode brief with post
packaging (title/description/hashtags).

## Why
Making AI videos through the AI Hub starts from a blank composer —
no repeatable way to get a well-formed, tool-compatible scripted
concept on demand. The series formats have recognizable anatomies and
the episode pipeline enforces hard caps; the skill produces
conforming, varied specs in one invoke.
