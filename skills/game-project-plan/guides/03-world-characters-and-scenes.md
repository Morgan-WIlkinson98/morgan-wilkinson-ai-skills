# 03. World, Character, and Scene Design

Visuals, characters, narrative, and spaces are not decoration painted onto mechanics — they *are* how players read the rules, form emotional attachment, and remember the game. Because every genre treats "characters" and "scenes" differently, start by matching the game's genre below, then apply the universal principles in Sections 2–5.

## 1. Genre Adaptation Matrix

Every game has **interactive entities** ("characters") and **play spaces** ("scenes"). Translate Sections 3 and 4 through the lens of your genre (combine rows for hybrid genres like *tactics deckbuilder* or *cozy mystery RPG*):

| Genre Family | What "Characters / Entities" Means | What "Scenes / Stages" Means | Primary Design Priorities |
|--------------|------------------------------------|------------------------------|---------------------------|
| **Action / Platformer / Shooter / Metroidvania** | Protagonist, enemy archetypes, bosses, environmental hazards | Spatial levels, combat arenas, interconnected rooms, biomes | Instant silhouette readability, 250–600ms attack telegraphing, sightlines, landmarks, shortcuts, Kishōtenketsu room pacing |
| **RPG / Adventure / Open-World / Survival** | Playable hero/party, companions, factions, wildlife, bosses | Regions, hubs/towns, dungeons, campsites, weather/biome zones | Visual gear/growth expression, faction identity, environmental lore, navigation landmarks, biome-specific survival rules |
| **Puzzle / Abstract / Match / Physics** | Pieces, tiles, blocks, contraptions, optional guide mascot | Boards, grids, single-screen stages, rule-escalation worlds | Colorblind-safe shape + icon coding, zero visual clutter, safe-to-twist Kishōtenketsu rule introduction, crisp chain/clear juice |
| **Card / Deckbuilder / Board / Auto-Battler** | Heroes/commanders, cards, minions/units, relics, enemy intents | Playmat/tabletop layout, visual zones (hand, deck, discard, board), encounter backdrops | Card-frame & cost/keyword hierarchy, unit silhouettes on board, explicit intent icons, targeting arrows, hover previews |
| **Strategy / Tactics / 4X / RTS / Tower Defense** | Units, commanders, factions, buildings, towers, waves | Tactical maps, lanes/chokepoints, terrain tiles, fog-of-war regions | Zoomed-out silhouette & team-color clarity, distinct unit barks, unmistakable terrain affordances (cover, elevation, range, resources) |
| **Simulation / Management / Tycoon / City-Builder / Cozy** | Townsfolk, customers, workers, pets, customizable player avatar | Player-shaped workspace, shop, farm, or city grid across seasons/days | Diegetic mood/need telegraphing (emotes, thought bubbles, animations), satisfying visual growth/prosperity, readable zoning & expansion unlocks |
| **Narrative / Visual Novel / Interactive Fiction / Mystery / Horror** | Cast, suspects, allies, pursuer/threat, player persona | Story locations, dialogue stages, investigation rooms, dread-paced corridors | Distinct expression sprites/portraits, unmistakable dialogue voice/cadence, relationship/trust cues, clue affordances, lighting & tension framing |
| **Racing / Sports / Rhythm / Arcade** | Vehicles, athletes, avatars, note targets/lanes, rivals | Tracks, stadiums/courts, note highways, escalating wave stages | Far-ahead corner/hazard sightlines, braking/timing landmarks, instant speed/beat readability, crowd & audio energy ramp |
| **Social / Party / Sandbox / Creative** | Expressive player avatars, customizable cosmetics, emergent toys/props | Compact mini-game arenas, shared lobbies, modular buildable worlds | 3-second rule legibility, spectator/stream clarity, unmistakable team/status cues, physics & emote expressiveness |

Drop subsections that genuinely do not apply to the genre (e.g., an abstract puzzle game needs no NPC arcs — state why in one line and spend that space on piece readability and board progression instead).

## 2. Worldbuilding & Ludonarrative Harmony

- **Premise & Stakes:** State the world's central conflict or vibe, what changed just before the game starts (the inciting state), and why the player is acting. (For abstract/arcade/sports games, replace "plot" with **Fantasy & Atmosphere** — e.g., *"tactile neon synth-arcade precision"* or *"cozy rainy-day desk tabletop"*.)
- **Ludonarrative Harmony:** Make mechanics *express* the theme instead of contradicting it.
  - Harmony: *Papers, Please* — tedious stamp-checking mechanics create the exact bureaucratic stress the story is about.
  - Dissonance to avoid: A protagonist horrified by violence in cutscenes who casually eliminates 400 enemies in gameplay.
- **Environmental Storytelling:** Show history and mood through space rather than exposition dumps — a barricaded door with claw marks, a half-eaten meal beside a dropped journal, a worn tabletop with coffee rings, faction banners draped over older ruins. Every scene should answer: *"Who belongs here, what happened, and what is happening now?"*

## 3. Character, Cast & Entity Design

Design every key entity (protagonist/avatar, cast/NPCs, enemies/rivals, units, cards, vehicles, or puzzle pieces) across **visual readability**, **gameplay role**, and **identity**:

### Silhouette & Value Readability
- **The Silhouette Test:** Fill an entity solid black at actual gameplay camera distance (or card/board scale). Can a player instantly tell what it is, which way it faces or acts, and what role/tier it belongs to?
- **Figure-Ground Separation:** Interactive entities need stronger contrast (value, saturation, outline, or rim lighting) than backgrounds or playmats so state stays legible during peak intensity.
- **Multi-Channel Coding:** Never rely on color alone — pair color with silhouette, shape, icon, or pattern so colorblind players and small-screen players read every piece/unit/team effortlessly.

### Shape Language & Environment Harmony (Chris Solarski)
Shapes communicate emotion and role instantaneously before a single word is read:
- **Circles / Curves:** Friendly, approachable, nimble, innocent, cozy, restorative (or deceptive).
- **Squares / Rectangles:** Stable, grounded, stubborn, armored, heavy, structural, trustworthy.
- **Triangles / Sharp Angles:** Aggressive, fast, dangerous, cunning, urgent, volatile.
- **Harmony vs. Dissonance:** Echoing an entity's shape language in its home scene creates belonging; placing a circular hero in a sharp, triangular fortress immediately signals danger and foreign territory.

### Entity Specification Table (adapt columns to genre)
For each primary entity archetype in the plan, define:
- **Role / Gameplay Function:** What decision or tactical question does this entity create? (e.g., *Flanker forces movement; High-cost finisher rewards ramp; Impatient VIP customer forces queue triage; Blocker tile reshapes board paths*).
- **Visual Identity & Shape Motif:** Primary shape + silhouette hook + color/icon accent.
- **State / Intent Telegraphing (Visual + Audio):** How the player reads what this entity is about to do or what state it is in (attack wind-up, enemy intent icon, customer mood emote, tile charge glow, corner warning sign).
- **Interaction / Counterplay:** How the player beats, recruits, combines, trades with, or exploits it.
- **Personality & Arc (for narrative/cast/sim NPCs):** Want, flaw, speech voice/cadence, routine, and how they react to player choices.

## 4. Scene, Level & Stage Design

### Nintendo's 4-Step Kishōtenketsu Method (Koichi Hayashida)
Applies equally to platformer levels, puzzle worlds, dungeon chapters, strategy campaigns, racing cups, or story acts — structure each stage or chapter around one featured mechanic or theme:
1. **Ki (Introduction):** Introduce the mechanic/rule in a completely safe setup where failure costs nothing.
2. **Shō (Development):** Expand the mechanic with real stakes, spacing, combinations, or timing challenges.
3. **Ten (Twist):** Flip the mechanic on its head or combine it with another system in an unexpected way.
4. **Ketsu (Conclusion):** A climactic mastery test or joyful payoff using everything learned — then transition cleanly.

### Affordances & Visual Language
Players read spaces, boards, and interfaces through four levels of affordance — prioritize from top to bottom to preserve immersion:
1. **Cultural Affordances (best):** Real-world or universal gaming intuition — a ladder invites climbing, a red barrel signals explosion, a glowing card border signals playable, a worn path guides movement, light draws the eye.
2. **Inferred Affordances (best):** Rules deduced from the game's own established systems (e.g., cracked stone always breaks; jagged borders always mean hazard; dashed lines mean previewed path).
3. **Defined Affordances (use sparingly & consistently):** Deliberate visual conventions taught by the game (e.g., yellow climbable ledges, standardized keyword icons on cards, terrain-type overlays).
4. **Explicit Affordances (last resort):** Floating UI button prompts, pulsing arrows, or tutorial popups.

Establish a **consistent visual grammar** early and never break it arbitrarily (if glowing blue means "heal" or "shield" in Stage 1, never make it mean "damage" in Stage 4).

### Composition, Sightlines & Flow (Spatial and Non-Spatial)
- **Spatial Worlds (Action, RPG, Strategy, Racing, Horror):**
  - *Weenie / Landmark:* One unmistakable distant landmark per zone for natural orientation without staring at a minimap.
  - *Sightlines & Framing:* Frame entryways and corners so the player sees the objective, a point of interest, and the next obstacle in advance.
  - *Leading Lines & Lighting:* Use light pools, architectural lines, trails, and sound to guide the golden path while tucking optional rewards slightly off-axis.
  - *Loops & Shortcuts:* Connect exploration spaces with unlockable shortcuts so backtracking feels rewarding.
- **Board / Table / Workspace / Stage Scenes (Puzzle, Card, Sim, Narrative, Party):**
  - *Focal Hierarchy:* One primary focal zone (the board, clash area, customer counter, or speaker stage) with secondary info (hand, resources, turn order, clues) cleanly anchored at the edges.
  - *State Scannability:* A player glancing at the screen should know whose turn it is, what is playable, what threatens them, and how close they are to winning in under 2 seconds.
  - *Progression Feedback:* Let the scene visibly evolve as the player progresses (upgraded shop decor, changing seasons/time of day, shifting board themes, escalating arena/crowd energy).

### Scene / Stage Catalog
In the project plan, outline the key scenes, biomes, boards, tracks, or story chapters as a compact table:
`Scene / Stage | Narrative or Progression Purpose | Featured Mechanic / Twist | Visual Palette & Lighting | Signature Landmark / Focal Element | Audio / Mood`

## 5. Visual Direction & Audio / Soundscape Plan

- **Visual Direction:** Commit to a deliberate art direction suited to scope (stylized 3D, low-poly, crisp pixel art, hand-drawn/painterly 2D, tactile tabletop/papercraft, clean graphic minimalism). Stylized art ages better and costs far less than photorealism. Define: Palette mood, Camera angle/projection, Lighting role, and UI integration (diegetic vs. HUD).
- **Audio & Soundscape:** Audio carries half of game feel and readability:
  - **SFX hierarchy:** Player actions, state changes, and threats cut cleanly above ambient sound; distinct frequency bands prevent muddiness.
  - **Dynamic Music:** Adaptive stems (calm/planning → action/tension → climax → victory) that respond to gameplay state.
  - **Spatial & Silence Cues:** Directional audio for off-screen threats; deliberate quiet moments to heighten dread, focus, or awe.
