# 02. Goals, Core Loops, Game Feel, and Onboarding

A game is a nested clockwork of loops. If the innermost 30-second loop does not feel good in greybox, no amount of story, art, or meta-progression will save it.

## 1. Player Goal Hierarchy

Always give the player three clear, simultaneous goals:
- **Micro goal (5–60 seconds):** Immediate action ("clear this room", "line up the combo", "land the jump").
- **Meso goal (5–30 minutes):** Session or run objective ("beat the biome boss", "finish this day's orders", "solve the temple").
- **Macro goal (hours–weeks):** Long-term aspiration ("escape the underworld", "complete the museum", "reach Diamond rank").

When a player finishes a micro goal, the next micro goal must already be visible; when they finish a meso goal, they should see tangible progress toward a macro goal (the **Goal-Gradient** and **Zeigarnik** bridge).

## 2. Nested Game Loops

Map all three loops explicitly in the project plan:

### Core Loop (30–60 seconds)
The atomic heartbeat the player repeats hundreds of times:
`Perceive / Plan → Execute Action → Receive Feedback → Collect Reward / Consequence → Re-evaluate`
- Test: Can you describe the core loop in 3–5 verbs? (e.g., *Explore → Fight → Loot → Upgrade*).
- Every verb in the core loop must feel great on its own.

### Session Loop (10–45 minutes, tuned to platform)
How one sitting begins, peaks, and concludes cleanly:
- **Mobile / Handheld:** 2–10 minute natural stopping points, instant pause/resume.
- **PC / Console:** 20–60 minute arcs with clear save/checkpoint boundaries.
- End every session with a **cliffhanger or next-step tease** ("You unlocked Blueprint X — try it next run") rather than a dead stop.

### Meta / Dual Loop (Days to Weeks)
How completed sessions feed permanent or semi-permanent growth:
- **Vertical progression:** Stats, gear, higher-tier unlocks (feels powerful, risks power creep).
- **Horizontal progression:** New characters, playstyles, cosmetics, side-grades, build options (extends longevity without breaking balance).
- **Skill / Knowledge progression:** Shortcuts, enemy tells, crafting recipes, puzzle rules (the purest form of mastery — works even in games with zero stat upgrades like *Outer Wilds* or *Celeste*).

## 3. Meaningful Choices & Risk-Reward

Sid Meier defined a game as "a series of interesting decisions." A choice is *not* interesting if one option is always mathematically superior (dominant strategy) or if the outcome is blind luck.

Design choices using:
- **Tradeoffs:** Speed vs. armor, greed vs. safety, short-term survival vs. long-term scaling.
- **Push-your-luck / Risk-Reward:** Let players wager current gains for bigger rewards (e.g., extract now with loot vs. push one floor deeper).
- **Synergies & Counters:** Mechanics that multiply each other (buildcrafting) and enemies/obstacles that force switching tactics so no single strategy solves the whole game.
- **Cost of failure:** Failure should feel fair, legible ("I know why I died"), and fast to retry. High friction on retry kills experimentation.

## 4. Game Feel & "Juice" (Swink, Nijman, Jonasson & Purho)

Game feel is the tactile pleasure of controlling the game even in an empty test room. Specify concrete feel targets in the plan:

1. **Input Responsiveness:**
   - **Input buffering:** Accept jump/attack presses ~80–150ms before the character can act.
   - **Coyote time:** Allow jumping ~80–120ms after walking off a ledge.
   - **Snappy acceleration & cancel windows:** Clear animation commitment without sluggishness.
2. **Anticipation, Impact & Follow-Through:**
   - Brief wind-up/telegraph → **hitstop / freeze-frame** (30–80ms on heavy hits) → screen shake (directional, subtle, toggleable) → particles/knockback/flash → audio punch + haptic thump.
3. **Micro-Feedback:**
   - Hover states, pickup magnets, pitch-escalating combo chimes, squash-and-stretch, floating numbers or diegetic wear/damage.
4. **Camera Feel:**
   - Look-ahead in movement direction, subtle zoom on tension/impact, smooth damping, zero nauseating jitter.

## 5. Difficulty, Pacing & Accessibility

- **Sawtooth Pacing:** Alternate *Tension → Release → Curiosity → Mastery* across each scene and chapter.
- **Dynamic Difficulty Adjustment (DDA) vs. Player-Controlled Assist:**
  - Invisible DDA (e.g., *Resident Evil 4*, *Left 4 Dead* AI Director) smooths extremes by adjusting drop rates or spawn pressure subtly. Never rubber-band so obviously that players feel cheated.
  - Explicit Assist Modes (e.g., *Celeste*, *Hades* God Mode, Nintendo's White Tanooki suit) let players tune game speed, damage taken, or invincibility without shaming them — broadening the audience without diluting the intended challenge.
- **Baseline Accessibility:** Remappable controls, subtitle sizing/speaker tags, colorblind-safe iconography (never color alone), screen-shake/flash toggles, readable font sizes (especially on handhelds/TVs).

## 6. Onboarding & The First 5 Minutes (FTUE)

Most player churn happens in the first 5 minutes. Treat the FTUE as the highest-leverage part of the game:

- **Play within 30 seconds:** Avoid front-loading 5 minutes of lore text, account creation walls, or 12 modal popups before the player moves.
- **Invisible Tutorial ("Show, Don't Tell"):** Follow *Half-Life 2* / *Super Mario Bros.* 1-1 / *Portal*:
  1. Put the player in a **safe space** where the only way forward requires trying the core verb.
  2. Give an immediate, juicy **first win** within 60 seconds.
  3. Introduce **one mechanic at a time**; never dump a wall of text explaining systems the player won't touch for 20 minutes.
- **Just-in-time prompts:** Teach a system at the exact moment the player needs it, using diegetic cues or brief non-blocking prompts.
- **The 5-Minute Promise:** Within 5 minutes, the player must experience a miniature version of the full game's core loop and feel the signature fantasy.
