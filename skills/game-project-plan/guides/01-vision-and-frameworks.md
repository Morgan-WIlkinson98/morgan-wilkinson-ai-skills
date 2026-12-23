# 01. Vision and Game Design Frameworks

A strong game plan starts by naming *why* this game should exist, *what* emotional experience it delivers, and *what* it refuses to become. Use these foundational frameworks to stress-test the raw idea before designing content.

## 1. The One-Sentence Hook & Elevator Pitch

Every game needs a hook a stranger can picture in 5 seconds:

> **[Player fantasy / verb] in [distinctive world/twist], where [core tension or unique mechanic].**

Weak: "An open-world RPG with deep combat and crafting."
Strong: "Pilot a creaking lighthouse-mech across a flooded archipelago, trading your own lamp fuel for weapon power while keeping ships alive in the dark."

Test the hook with two questions:
1. Can you picture a 3-second gameplay clip from this sentence alone?
2. Does it explain both the **fantasy** (what players want to feel) and the **tension** (what makes decisions interesting)?

## 2. Design Pillars & The Scope Razor

Define **3 to 5 Design Pillars** — non-negotiable truths about the game. Pillars are decision-making tools, not marketing adjectives.

| Bad Pillar (unusable) | Good Pillar (actionable) |
|-----------------------|--------------------------|
| "Fun combat" | "Every swing commits — positioning beats button-mashing" |
| "Rich story" | "Zero cutscenes — the world tells the story through wreckage and radio chatter" |
| "Replayable" | "No two runs share a map or a build-defining relic" |

**The Scope Razor:** Write one explicit sentence of what the game is *not* (e.g., "Not an open-world crafting sandbox; no base building, no skill trees longer than 3 branches"). Whenever a cool idea appears mid-plan, test it against the pillars. If it doesn't directly amplify at least one pillar, cut or defer it to Stretch.

## 3. The MDA Framework (Hunicke, LeBlanc, Zubek)

Players experience a game from **Aesthetics → Dynamics → Mechanics**, while designers build from **Mechanics → Dynamics → Aesthetics**. Always design *backwards* from Aesthetics first:

- **Mechanics:** Rules, verbs, data structures, economy numbers, inputs.
- **Dynamics:** Run-time behavior emerging when mechanics interact with the player (e.g., kiting, resource hoarding, bluffing, speedrunning, alliance betrayal).
- **Aesthetics:** The emotional responses evoked in the player. Pick **2 primary + 1 secondary** from the 8 Kinds of Fun:
  1. **Sensation** — Game as sense-pleasure (tactile movement, juicy impacts, lush audiovisuals).
  2. **Fantasy** — Game as make-believe (being a pirate captain, detective, cozy baker).
  3. **Narrative** — Game as drama (unfolding story, character arcs, mystery).
  4. **Challenge** — Game as obstacle course (skill tests, bosses, puzzles, mastery).
  5. **Fellowship** — Game as social framework (co-op raids, trading, couch party chaos).
  6. **Discovery** — Game as uncharted territory (secrets, biomes, emergent lore, build combos).
  7. **Expression** — Game as self-discovery (character builds, decorating, fashion, sandbox creations).
  8. **Submission** — Game as pastime (meditative flow, cozy routines, "turn off your brain" loops).

**Failure mode to catch:** Designing Mechanics that accidentally create Dynamics hostile to your target Aesthetics (e.g., wanting *Discovery* and *Submission* in a cozy explorer, but adding a punishing hunger timer that forces *Challenge* stress).

## 4. Jesse Schell's Elemental Tetrad

Check that all four elements reinforce the same vision — none should feel bolted on:

1. **Mechanics** — Rules and procedures.
2. **Story** — Sequence of events, world lore, player-authored anecdotes.
3. **Aesthetics** — Look, sound, feel, UI, atmosphere.
4. **Technology** — Engine, platform hardware, input devices, networking, rendering.

If the technology enables a signature mechanic (e.g., DualSense adaptive triggers for bow tension, iOS haptics for lockpicking, Steam Workshop for player-built puzzles), highlight that alignment explicitly.

## 5. Raph Koster's Theory of Fun (Pattern Mastery)

"Fun" is the brain's reward for **recognizing, learning, and mastering patterns**.
- **Too simple / solved:** Boredom — the player has "grokked" the system and stops learning.
- **Too noisy / illegible:** Frustration — the player cannot see the pattern to learn it.
- **Sweet spot:** Layered patterns where mastering layer 1 (e.g., basic dodge timing) unlocks layer 2 (parrying + stamina management) and layer 3 (build synergies + enemy group composition).

In the project plan, name the **3 mastery layers** (novice → intermediate → expert) so the game stays interesting past hour 1.

## 6. Csikszentmihalyi's Flow Channel

Players stay absorbed in **Flow** when perceived challenge tracks growing player skill:
- Challenge >> Skill → **Anxiety / Rage-quit**
- Skill >> Challenge → **Boredom / Churn**
- Challenge ≈ Skill (with clear goals + immediate feedback) → **Flow**

Never draw a flat linear difficulty line. Design a **sawtooth pacing curve**: intense peaks followed by brief recovery/reward valleys where the player experiments with new tools, spends resources, and breathes before the next spike.

## 7. Target Audience & Player Motivation Profiles

Avoid vague demographics ("gamers 18–35"). Define the audience by **motivation** using **Quantic Foundry's 6 Motivation Clusters** (12 sub-motivations):

| Cluster | Sub-motivations | Design levers |
|---------|-----------------|---------------|
| **Action** | Destruction, Excitement | Fast pacing, explosions, visceral combat, high-stakes timing |
| **Social** | Competition, Community | Leaderboards, PvP, co-op, guilds, trading, shared goals |
| **Mastery** | Challenge, Strategy | Deep systems, tough bosses, tactical planning, optimization |
| **Achievement** | Completion, Power | Collections, 100% checklists, leveling, gear progression |
| **Immersion** | Fantasy, Story | Believable worlds, memorable cast, choices that matter |
| **Creativity** | Design, Discovery | Base/character customization, sandbox tools, exploration, secrets |

Cross-check with **Bartle's Taxonomy** for multiplayer/social games (Achievers, Explorers, Socializers, Killers/Competitors) — especially to ensure one archetype cannot grief another out of the game.

Pick **1–2 primary clusters** and **1 secondary cluster**. Trying to satisfy all 6 produces a muddled, over-scoped game.
