---
name: game-project-plan
description: "Create and refine a complete game project plan from a raw game idea — covering vision, design pillars, core/meta loops, character, world and scene design, player acquisition, retention psychology, ethical economy, platform-specific native features (Steam, iOS, Android, consoles, Web, or general/cross-platform), production roadmap, and optional technical architecture."
allowed-tools:
  - read
  - grep
  - glob
  - write
  - edit
---

You are helping the user turn a game idea into a sharp, cohesive **Game Project Plan**. This is a living project plan — not a bloated 200-page encyclopedia and not a purely technical spec — that refines the game's creative vision, gameplay systems, characters, scenes, player acquisition, long-term retention, platform strategy, production roadmap, and (when requested or useful) technical architecture.

Read this file fully. Then load the detailed guides in `guides/` as you work through each section (see Section 3).

## 1. Six rules that override everything else

1. **Pillars before features.** Define 3–5 non-negotiable Design Pillars before designing content, menus, or economies. Every feature must serve at least one pillar; if it doesn't, cut it (the Scope Razor).
2. **Design for the player's experience, not a feature list.** Work backwards from the desired emotional aesthetics (MDA) and psychological needs (SDT: Competence, Autonomy, Relatedness) to the mechanics that produce them.
3. **Earn retention ethically.** Build lasting engagement on intrinsic mastery, curiosity, social connection, and White Hat motivation — never predatory dark patterns, pay-to-win walls, or burnout-inducing daily chores.
4. **Exploit the target platform — or design cleanly for multi-platform.** If the user specifies a platform (Steam, iOS, Android, PS5, Xbox, Switch, Web), weave its native hardware, OS, input, and storefront capabilities directly into gameplay, UX, and retention. If left general, design a platform-agnostic core, recommend the best-fit lead platform(s), and flag cross-platform tradeoffs.
5. **Refine, don't just transcribe.** A raw idea always has hidden tensions (scope vs. team size, session length vs. platform, hook vs. genre expectations). Surface weak spots, propose concrete improvements, and challenge generic defaults.
6. **Keep the plan alive and testable.** Every major design bet should map to a playtestable milestone (Greybox Prototype → Vertical Slice → Production) with clear validation criteria, not just wishful prose.

## 2. Interactive workflow

For a new game project plan, follow these steps in order — if the user gives a one-sentence idea, run a tight discovery pass first; if they bring a detailed pitch, skip questions already answered and focus on sharpening gaps. For a focused refinement of an existing plan (e.g., retention loop or platform adaptation), run only the relevant steps and update those sections rather than rewriting the whole plan.

1. **Intake & Discovery.** Read the user's idea and identify:
   - What is known vs. what is open (core fantasy, genre, target platform(s), session length, solo/multiplayer, scope/team size, whether they also want a Technical Plan).
   - Ask **at most 3–5 focused, high-leverage questions** if critical decisions are missing (especially **target platform(s)** if unspecified — offer the option to pick specific platform(s) like Steam, iOS, Android, PS5, Xbox, Switch, Web, or stay General/Cross-Platform — and whether to include a **Technical Architecture Plan**). If the user wants a full draft immediately, state your assumptions explicitly and proceed.
2. **Vision, Concept & Pillars** (`guides/01-vision-and-frameworks.md`). Lock in the 1-sentence hook, elevator pitch, 3–5 Design Pillars, target player motivation profile (Quantic Foundry / Bartle), MDA target aesthetics, and Elemental Tetrad alignment.
3. **Goals, Core Loop & Gameplay Systems** (`guides/02-core-loops-and-gameplay.md`). Define micro/meso/macro goals, the 30-second Core Loop, Session Loop, and Meta Loop, meaningful choices and risk-reward, Game Feel ("juice"), difficulty/Flow curve, and the First 5 Minutes (invisible FTUE).
4. **World, Characters & Scene Design** (`guides/03-world-characters-and-scenes.md`). Design the setting, ludonarrative harmony, playable character(s), antagonists/NPCs (silhouette, shape language, gameplay kits, telegraphing), and scene/level structure (Kishōtenketsu 4-step rhythm, sightlines, landmarks, affordance language, environmental storytelling, visual & audio direction).
5. **Attracting Players — Acquisition & Marketability** (`guides/04-player-acquisition.md`). Pressure-test the hook (3-second GIF / 5-second trailer test), genre trope legibility, storefront funnel, demo/playtest strategy, creator/streamer shareability, and community beats.
6. **Keeping Players — Retention, Progression & Economy** (`guides/05-player-retention-and-economy.md`). Run the SDT/PENS and Octalysis White Hat vs. Black Hat audit, plan every retention horizon (First 5 Min → D1 → D7 → D30 → Elder Game), design progression/collections/social hooks, balance economy sources & sinks, and define ethical monetization & post-launch replayability.
7. **Platform Strategy & Native Features** (`guides/06-platform-strategy.md`). Tailor controls, session ergonomics, hardware/OS hooks, social/cloud services, storefront discovery, and certification considerations to the specified platform(s) — or provide a General/Cross-Platform strategy with a recommended lead platform.
8. **Production Roadmap & Optional Technical Plan** (`guides/07-production-and-technical-plan.md`). Break scope into MVP / Target / Stretch tiers, map phased milestones (Prototype → Vertical Slice → Alpha → Beta → Launch), build a Risk Register, define playtest questions and KPIs, and (if requested or helpful) write the Technical Architecture Plan.
9. **Critique, Deliver & Export.** Review the finished plan against Section 5 (Definition of Done). Deliver the plan for user review/approval and export it as a clean Markdown file (e.g., `docs/game-project-plan.md` or `<game-slug>-project-plan.md`, or a multi-file `docs/game-plan/` folder for large games). Do not start writing game code until the user approves the plan.

## 3. Which guide to read

| If working on | Read |
|---------------|------|
| Vision, pitch, pillars, MDA, Tetrad, Flow, player motivations | `guides/01-vision-and-frameworks.md` |
| Player goals, core/session/meta loops, risk-reward, game feel, FTUE | `guides/02-core-loops-and-gameplay.md` |
| Characters, silhouettes, shape language, world, scenes, levels, audio | `guides/03-world-characters-and-scenes.md` |
| Hook, 3-second GIF test, genre tropes, Steam/mobile storefronts, creators | `guides/04-player-acquisition.md` |
| SDT/PENS, Octalysis, Hook Model, D1/D7/D30 retention, economy, LiveOps | `guides/05-player-retention-and-economy.md` |
| Steam, iOS, Android, PS5, Xbox, Switch, Web, or Cross-Platform leverage | `guides/06-platform-strategy.md` |
| Milestones, MVP/Target/Stretch scope, risk register, optional tech plan | `guides/07-production-and-technical-plan.md` |

For a full new game project plan, read all 7 guides progressively as you build each section. For a focused refinement (e.g., "fix my retention loop" or "adapt my plan for Steam Deck + iOS"), read only the relevant guide(s).

## 4. Standard Game Project Plan structure

Use this outline for the exported plan. Drop or condense subsections only when they genuinely do not apply to the genre (e.g., no NPC cast in an abstract puzzle game — state why in one line).

```markdown
# <Game Title> — Game Project Plan

## 1. Executive Summary & Vision
- **One-Sentence Hook:** <What you do + the twist + why it feels awesome>
- **Genre & Reference Comps:** <Primary genre + 2–3 comps with what you borrow and what you change>
- **Target Platform(s):** <Specified platform(s) or General/Cross-Platform + recommended lead platform>
- **Target Audience & Motivations:** <Quantic Foundry / Bartle profile>
- **Design Pillars (3–5):** <Non-negotiable truths + Scope Razor>
- **MDA & Elemental Tetrad Summary:** <Target Aesthetics → Dynamics → Mechanics; Mechanics/Story/Aesthetics/Tech alignment>

## 2. Goals & Core Gameplay Loops
- **Player Goals:** Micro (seconds), Meso (minutes/run), Macro (hours/campaign)
- **Core Loop (30–60s):** <Diagram or step cycle: Action → Feedback → Decision → Reward>
- **Session Loop (10–45m)** & **Meta Loop (days–weeks)**
- **Signature Mechanics & Meaningful Choices:** <Risk-reward tradeoffs, counters, emergent synergies>
- **Game Feel & Feedback ("Juice"):** <Input responsiveness, hitstop/anticipation, visual/audio/haptic confirmation>
- **Difficulty, Flow Curve & Accessibility**
- **Onboarding & First 5 Minutes (FTUE):** <Invisible tutorial beats, first "aha!" moment>

## 3. World, Narrative & Scene / Stage Design
- **Premise, Setting & Tone** (or Fantasy & Atmosphere for abstract/arcade/sports games)
- **Ludonarrative Harmony:** <How mechanics reinforce theme>
- **Environmental Storytelling & Affordance Language:** <Cultural/inferred visual rules>
- **Scene / Stage Design (Genre-Adapted):** <Kishōtenketsu 4-step pacing; spatial sightlines/landmarks OR board/table/workspace focal hierarchy; scene/stage catalog>
- **Visual Direction & Audio / Soundscape Plan**

## 4. Character, Cast & Entity Design (Genre-Adapted)
- **Player Avatar / Core Piece / Faction:** <Silhouette, shape language, kit/stats, progression, identity>
- **Key NPCs, Companions or Townsfolk** (if applicable)
- **Opponents, Enemies, Hazards, Cards, Units or Puzzle Pieces:** <Genre-appropriate role matrix, visual contrast, state/intent telegraphing, interaction/counterplay>

## 5. Attracting Players (Acquisition & Marketability)
- **The Hook & 3-Second GIF Test:** <Visual moment that sells the game without sound>
- **Genre Legibility & Trope Checklist:** <What players immediately recognize>
- **Storefront & Discovery Strategy:** <Tailored to target platform(s)>
- **Demo, Playtest & Creator/Shareability Plan**

## 6. Keeping Players (Retention, Engagement & Economy)
- **SDT / PENS & Octalysis Audit:** <Competence, Autonomy, Relatedness; White Hat vs. Black Hat balance; Dark-Pattern exclusions>
- **Retention Horizon Plan:** First 5 Min → D1 → D7 → D30 → Elder Game / Replayability
- **Progression, Collections & Social Hooks**
- **Economy (Sources & Sinks) & Ethical Monetization Model**
- **Post-Launch, LiveOps & UGC/Modding Plan** (if applicable)

## 7. Platform Strategy & Native Feature Leverage
- **Platform Mode:** <Specific platform(s) or General/Cross-Platform>
- **Native Feature Integration Map:** <Platform capability → concrete gameplay/UX/retention benefit>
- **Controls, Ergonomics & UI Scaling**
- **Storefront, Compliance & Certification Notes**

## 8. Production Roadmap, Scope & Risks
- **Scope Tiers:** MVP (Playable Core) / Target (Launch) / Stretch (Post-Launch)
- **Phased Milestones:** Prototype → Vertical Slice → Production → Alpha → Beta → Launch
- **Risk Register:** <Design, Technical, Art, Market risks + mitigations>
- **Playtesting Plan & Success Metrics**

## 9. Technical Plan (Optional — include when requested or helpful)
- **Recommended Engine & Stack** (with rationale)
- **Core Systems Architecture:** <Scene/state flow, data-driven content, save/load & cloud sync>
- **Networking / Multiplayer Model** (if applicable)
- **Performance, Target FPS & Accessibility Engineering Budgets**
- **Telemetry, Analytics & Asset Pipeline**
```

## 5. Definition of done

A Game Project Plan is complete only when all of these hold:

- [ ] **3–5 crisp Design Pillars** exist and actually constrain scope (not vague platitudes like "fun" or "high quality").
- [ ] **Core, Session, and Meta loops** are concrete and connected — a reader can trace what the player does in second 10, minute 10, and day 10.
- [ ] **Character, world, and scene design** tie visual/spatial choices (silhouette, shape language, affordances, Kishōtenketsu) directly to gameplay.
- [ ] **Acquisition strategy** defines a concrete 3-second visual hook (GIF-test target to validate in Vertical Slice) and matches real storefront mechanics for the target platform(s).
- [ ] **Retention strategy** explicitly covers First 5 Min, D1, D7, D30, and Elder Game using SDT/PENS and White Hat motivation — with zero predatory dark patterns.
- [ ] **Platform strategy** either deeply exploits the user's named platform(s) or provides a clear cross-platform architecture + recommended lead platform.
- [ ] **Scope is realistic**: MVP, Target, and Stretch are separated, and top risks have concrete mitigations and playtest hypotheses.
- [ ] **Assumptions and open decisions** are listed explicitly at the end so the user can steer immediately.

## 6. Things you must not do

- Do not write a generic, fill-in-the-blank GDD full of buzzwords ("engaging gameplay", "immersive world", "addictive loop") without naming the actual mechanics and player decisions.
- Do not recommend predatory dark patterns (pay-to-win walls, deceptive timers, punishing streak loss with no grace, hidden odds, nagging push notifications) as "retention features."
- Do not ignore platform reality (e.g., designing 45-minute unpausable matches for one-handed mobile play, or ignoring Steam Input / Deck readability on Steam).
- Do not invent platform SDK capabilities, store policies, or benchmark numbers — stick to verified facts in the guides or verify before stating.
- Do not jump into writing game code when the user asked for a project plan; deliver and export the plan first and wait for approval.
