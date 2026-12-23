# 07. Production Roadmap, Scoping & Optional Technical Plan

A brilliant game design that takes 8 years to build for a solo developer is a bad project plan. Anchor the creative vision to realistic scope, testable milestones, explicit risks, and (when helpful) a clean technical architecture.

## 1. Living Plan vs. Monolithic GDD

Traditional 200-page Game Design Documents go stale the first week of prototyping. Treat the Game Project Plan as a **living contract**:
- Lock the **Design Pillars**, **Core Loop**, and **Scope Tiers** early.
- Expect individual numbers, enemy stats, and level layouts to evolve during playtesting.
- Track open design questions explicitly so prototyping answers them instead of guessing on paper.

## 2. Scope Tiers (MVP / Target / Stretch)

Always separate every major feature and content bucket into three tiers:

| Tier | Purpose | Rule |
|------|---------|------|
| **MVP (Playable Core)** | Smallest complete game that proves the Core Loop and Pillars | 1 biome/scene, 1 playable character, 3–5 enemy/obstacle types, full micro→meso loop, basic UI & audio |
| **Target (Launch 1.0)** | Complete, polished commercial/release experience | Full biome/chapter arc, meta progression, platform native integrations, accessibility, full audio/juice |
| **Stretch (Post-Launch / DLC)** | High-value additions deferred to protect launch quality | Extra characters/biomes, Workshop/UGC, extra platforms, endless/ranked modes, expansions |

If schedule or team size tightens, cut from **Stretch** first, then trim content breadth (fewer biomes, not worse game feel). **Depth and polish beat bloated quantity.**

## 3. Phased Production Milestones

Map the project across concrete, gate-checked phases:

1. **Concept & Design Lock:** Vision, Pillars, Loops, Platform Strategy, and Risk Register approved.
2. **Greybox Prototype ("Find the Fun"):** Placeholder shapes only. Proves the 30-second Core Loop and Game Feel. *Gate: Would a tester play this for 10 minutes with zero art?*
3. **Vertical Slice:** One representative 5–15 minute segment at near-final visual, audio, UI, and platform-integration quality. Proves art pipeline, performance budget, and marketing hook (3-second GIF test).
4. **Production:** Build out remaining content, systems, characters, scenes, and meta progression using proven pipelines.
5. **Alpha (Feature Complete):** All core mechanics, loops, save/cloud systems, and platform SDK hooks work end-to-end; playable start-to-finish.
6. **Beta (Content Complete):** All final assets, scenes, audio, localization, and accessibility options in place. Focus shifts to balancing, bug-fixing, optimization, and external playtesting.
7. **Polish, Certification & Launch:** Performance profiling, platform compliance (Deck Verified / App Review / Play Review / Console TRC-XR-Lotcheck), store assets, demo/Next Fest, release.
8. **Post-Launch & LiveOps:** Day-1 patches, telemetry-driven balance, community feedback, content updates/DLC.

## 4. Risk Register

List the top **5–8 real risks** across four categories — never pretend a game has no risks:
- **Design Risk:** e.g., *"Core twist might be too complex to teach in 5 minutes"* → Mitigation: Greybox FTUE playtest with 5 blind testers before art production.
- **Technical Risk:** e.g., *"Rollback netcode or cross-platform save conflicts"* → Mitigation: Spike prototype in Phase 2 before building content.
- **Art / Content Risk:** e.g., *"Hand-animated 2D cast exceeds solo art budget"* → Mitigation: Modular rig/shader pipeline or reduced cast with stronger silhouette/palette differentiation.
- **Market / Platform Risk:** e.g., *"Genre mismatch on target storefront or weak wishlist velocity"* → Mitigation: Validate capsule/GIF hook early; iterate before committing to full production.

## 5. Playtesting Protocol & Success Metrics

Define **what you will test** and **what "good" looks like** at each phase:
- **Blind Playtesting:** Watch new players silently without explaining anything. Every time they hesitate, misread an affordance, or ask "what do I do?", log a design bug.
- **Key Metrics to Track (appropriate to model):**
  - *FTUE completion rate* (% of players reaching the 5-minute "aha!" moment).
  - *Median session length* and *retry rate* (do players immediately hit "Play Again"?).
  - *Retention* (D1 / D7 / D30) and *completion rate* (for narrative/campaign games).
  - *Store funnel* (wishlist velocity, demo median playtime, review sentiment).

---

## 6. Optional Technical Plan Module

Include this section in the Game Project Plan when the user asks for technical planning or when technical choices materially constrain the design (multiplayer, mobile performance, procedural generation, cross-platform).

### A. Engine & Stack Selection (match to team, genre, and target platforms)
- **Godot (4.x):** Lightweight, open-source (MIT, zero royalties), excellent for 2D and stylized 3D, fast iteration, strong PC/Web/Mobile support (console ports via third-party middleware/porters).
- **Unity:** Mature cross-platform ecosystem (PC, iOS, Android, Switch, PS5, Xbox, Web), official Apple/Google/Steam plugins, strong 2D & 3D tooling.
- **Unreal Engine (5.x):** Best for high-fidelity 3D, complex lighting/VFX, and console/PC action titles; heavier footprint for simple 2D or lightweight mobile/Web games.
- **Web-Native (TypeScript + PixiJS / Phaser / Three.js / PlayCanvas / WebGPU):** Best for instant-load browser games, Discord Activities, and lightweight cross-device 2D/3D experiences.

State **one recommended choice**, why it fits this game and platform(s), and any key plugins/SDKs needed.

### B. Core Systems Architecture
- **Scene & State Management:** Boot → Title → Hub/Menu → Gameplay → Pause → Results/Meta, with clean transition and suspend/resume hooks.
- **Data-Driven Content:** Define characters, enemies, items, relics, levels, and dialogue in structured data (JSON/ScriptableObjects/Resources) so balancing and new content don't require code rewrites.
- **Save/Load & Cloud Sync:** Versioned save schema (`schema_version`), atomic writes (never corrupt saves on crash), conflict resolution policy (newest timestamp / highest progress / user prompt) for Steam Cloud, iCloud, or Play Games Cloud Save.

### C. Networking / Multiplayer Model (only if multiplayer)
- **Async / Ghost / Leaderboards:** Lightweight REST/platform services — lowest cost and complexity, great for retention.
- **Co-op / Casual Realtime:** Client-server (dedicated or listen-server via Steam Networking Sockets / relay) with server-authoritative state for anti-cheat.
- **Fast-Paced Action / Fighting:** **Rollback netcode** (deterministic simulation + state snapshots) for crisp responsiveness.
- **Deterministic Strategy / RTS:** Lockstep with command-stream sync.

### D. Performance, Quality & Accessibility Engineering Budgets
- **Target Frame Rate & Resolution:** Explicit floor per platform (e.g., 60 FPS on Steam Deck / mid-tier mobile; 30/60 FPS modes on Switch; <15–30 MB initial Web bundle).
- **Memory, Load Time & Thermal Budgets:** Object pooling for projectiles/VFX, texture atlasing/compression (ASTC on mobile, BCn on PC), fast retry loops (<1–2s reload).
- **Accessibility by Construction:** Action-based input remapping, UI scale factor slider, colorblind-safe shader/icon pass, audio subtitles/captions channel, screen-shake/flash toggles built into settings from Prototype/Vertical Slice.

### E. Telemetry, Analytics & Asset Pipeline
- **Privacy-respecting Telemetry:** Log anonymous gameplay events (FTUE funnel step, death locations, item pick rates, session length, crash reports) to guide balance — always respect platform privacy/consent rules (ATT on iOS, GDPR/COPPA).
- **Asset & Build Pipeline:** Naming conventions, version control (Git + LFS for binaries), automated CI builds per target platform, and crash symbolication.
