# 03. World, Character, and Scene Design

Visuals, characters, narrative, and spaces are not decoration painted onto mechanics — they *are* how players read the rules, form emotional attachment, and remember the game.

## 1. Worldbuilding & Ludonarrative Harmony

- **Premise & Stakes:** State the world's central conflict, what changed just before the game starts (the inciting state), and why the player's character is the one acting.
- **Ludonarrative Harmony:** Make mechanics *express* the theme instead of contradicting it.
  - Harmony: *Papers, Please* — tedious stamp-checking mechanics create the exact bureaucratic stress the story is about.
  - Dissonance to avoid: A protagonist horrified by violence in cutscenes who casually eliminates 400 enemies in gameplay.
- **Environmental Storytelling:** Show history through space rather than exposition dumps — a barricaded door with claw marks, a half-eaten meal beside a dropped journal, faction banners draped over older ruins. Every scene should answer: *"Who lived here, what happened, and what is happening now?"*

## 2. Character & Entity Design

Design every character (protagonist, NPCs, enemies) across **visual readability**, **gameplay role**, and **personality**:

### Silhouette & Value Readability
- **The Silhouette Test:** Fill a character solid black. Can a player instantly tell who it is, which way it faces, and what threat/role it has at gameplay camera distance?
- **Figure-Ground Separation:** Characters and interactive objects need stronger contrast (value, saturation, or rim lighting) than background environments so action stays readable during chaos.

### Shape Language & Environment Harmony (Chris Solarski)
Shapes communicate emotion and role instantaneously before a single word is read:
- **Circles / Curves:** Friendly, approachable, nimble, innocent, harmless (or deceptive).
- **Squares / Rectangles:** Stable, grounded, stubborn, armored, heavy, trustworthy.
- **Triangles / Sharp Angles:** Aggressive, fast, dangerous, cunning, dynamic.
- **Harmony vs. Dissonance:** Echoing a character's shape language in their home environment makes them feel like they belong; placing a circular hero in a sharp, triangular fortress immediately signals danger and foreign territory.

### Character Specification Table (include in plan)
For the protagonist, key NPCs, and each enemy archetype, define:
- **Role / Gameplay Function:** What tactical question does this entity ask the player? (e.g., *Flanker forces movement; Shield-bearer forces positioning or guard-break; Support forces target priority*).
- **Silhouette & Shape Motif:** Primary shape + color/value accent.
- **Telegraphing (Visual + Audio):** How the player reads what this entity is about to do 250–600ms before it happens.
- **Counterplay / Interaction:** How the player beats, helps, or exploits it.
- **Personality / Arc (for cast):** Want, flaw, voice, and how they react to the player's choices.

## 3. Scene & Level Design

### Nintendo's 4-Step Kishōtenketsu Method (Koichi Hayashida)
Structure individual levels, dungeons, or chapters around one featured mechanic or theme:
1. **Ki (Introduction):** Introduce the mechanic in a completely safe environment where failure costs nothing.
2. **Shō (Development):** Expand the mechanic with real stakes, spacing, or timing challenges.
3. **Ten (Twist):** Flip the mechanic on its head or combine it with another mechanic in an unexpected way.
4. **Ketsu (Conclusion):** A climactic mastery test or joyful payoff using everything learned — then let the player move on.

This structure teaches without text tutorials and keeps every scene feeling distinct and authored.

### Spatial Affordances & Environmental Language
Players read spaces through four levels of affordance — prioritize from top to bottom to preserve immersion:
1. **Cultural Affordances (best):** Real-world or universal gaming intuition — a ladder invites climbing, a red barrel signals explosion, a worn dirt path guides movement, light draws the eye.
2. **Inferred Affordances (best):** Rules deduced from the game's own established systems (e.g., cracked stone always breaks under heavy attacks).
3. **Defined Affordances (use sparingly & consistently):** Deliberate visual conventions taught by the game (e.g., yellow paint on climbable ledges, glowing runes on grapple points).
4. **Explicit Affordances (last resort):** Floating UI button prompts, pulsing arrows, or minimap markers.

Establish a **consistent visual grammar** early and never break it arbitrarily (if glowing blue crystals mean "heal" in Scene 1, never make them "explode" in Scene 4).

### Sightlines, Landmarks & Navigation
- **Weenie / Landmark (Disney / open-world design):** Place one unmistakable distant landmark visible from the start of every zone so players orient naturally without staring at a minimap.
- **Sightlines & Framing:** Frame entryways so the player immediately sees the objective, a point of interest, and an obstacle before taking a step.
- **Leading Lines & Lighting:** Use light pools, architectural lines, trails, color contrast, and audio cues to pull attention toward the golden path while tucking rewards slightly off-axis to reward curiosity.
- **Loops & Shortcuts:** In exploration/metroidvania/dungeon scenes, connect areas back with unlockable shortcuts so backtracking feels triumphant instead of tedious.

### Scene / Biome Catalog
In the project plan, outline the key scenes or biomes as a compact table:
`Scene / Biome | Narrative Purpose | Featured Mechanic / Twist | Visual Palette & Lighting | Signature Landmark | Audio / Mood`

## 4. Visual Direction & Audio / Soundscape Plan

- **Visual Direction:** Commit to a deliberate art direction suited to scope (stylized, low-poly, crisp pixel art, painterly 2D, grounded 3D). Stylized art ages better and costs far less than photorealism. Define: Palette mood, Camera angle/projection, Lighting role, and UI integration (diegetic vs. HUD).
- **Audio & Soundscape:** Audio carries half of game feel and spatial awareness:
  - **SFX hierarchy:** Player actions and enemy threats cut cleanly above ambient sound; distinct frequency bands prevent muddiness.
  - **Dynamic Music:** Adaptive stems (exploration → combat → low-health tension → victory) that respond to gameplay state.
  - **Spatial & Silence Cues:** Directional audio for off-screen threats; deliberate quiet moments to heighten dread or awe.
