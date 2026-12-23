# 06. Platform Strategy & Native Feature Leverage

A game should feel *native* to the platform it runs on, not like a lazy port. Follow one of two modes based on what the user specifies:
- **Specific Platform(s) Mode:** Go deep on the named platform(s) below and weave at least 3–5 concrete native features directly into gameplay, UX, retention, and launch strategy.
- **General / Cross-Platform Mode:** Keep the core design platform-agnostic, use Section 1 to recommend the best-fit lead platform(s), and flag cross-platform tradeoffs (input parity, session length, UI scaling, cross-save/cross-play).

---

## 1. General / Cross-Platform Mode

### Platform-Fit Matrix (use to recommend a lead platform)

| Game Profile | Best-Fit Lead Platform(s) | Why |
|--------------|---------------------------|-----|
| Deep systemic, strategy, roguelite, crafting, modding | **Steam / PC (+ Steam Deck)** | Precision input, strong indie discovery, Workshop/UGC, premium pricing |
| Bite-sized (2–10m), tactile, daily habit, one-handed | **iOS + Android** | Always-in-pocket sessions, haptics, widgets, massive reach |
| Couch co-op, family/party, hybrid portable | **Nintendo Switch / Switch 2 + Steam** | Docked/handheld flexibility, local multiplayer culture, Remote Play Together |
| Cinematic action, narrative showcase, tactile combat | **PS5 + Xbox Series X\|S + Steam** | DualSense haptics/triggers, big-screen presentation, SSD pacing |
| Instant party/social, prototype validation, zero-friction | **Web / Discord Activities / itch.io** | Click-to-play URLs, instant friend invites, rapid iteration |

### Cross-Platform Engineering & Design Guardrails
- **Session Length:** Support quick-save / suspend-resume if mobile or handheld is ever in scope.
- **Input Abstraction:** Design around semantic actions (`Jump`, `Interact`, `Cancel`), not hardcoded keys or touch zones; dynamically swap button glyphs.
- **UI & Readability:** Design for the smallest target screen first (handheld 720p/800p or phone safe areas) so text and HUD scale cleanly to 4K TVs.
- **Cross-Progression & Cross-Play:** Plan unified save schemas and account/cloud abstraction early; address input parity (mouse vs. controller vs. touch) in any competitive mode.

---

## 2. Steam / PC & Steam Deck

### Native Features to Exploit
- **Steam Input (Action API):** Hardware-abstracted input supporting 200+ controllers (Xbox, PlayStation including wireless DualSense, Nintendo Switch, Steam Deck), gyro aiming, trackpads, automatic per-controller button glyphs, and player/community remapping configs.
- **Steam Workshop (UGC):** Huge retention multiplier for puzzle, strategy, roguelite, sandbox, and sim games — let players build and share levels, characters, items, or mods hosted by Steam.
- **Steam Remote Play Together:** Turns any local shared-screen or split-screen co-op/party game into instant online multiplayer where only one friend needs to own the game — massive viral acquisition lever.
- **Steam Cloud:** Frictionless save sync across desktop PCs and Steam Deck.
- **Achievements, Leaderboards, Rich Presence & Trading Cards:** Rich Presence shows friends what biome/mode/score the player is in ("Floor 7 — Boss Fight"), sparking organic join/buy curiosity.
- **Steam Networking Sockets:** Relay-backed multiplayer networking without exposing player IPs.

### Steam Deck Verified Design Checklist
Design for Steam Deck from day one to unlock a high-engagement handheld PC audience:
- Full controller support with accurate Deck glyphs (Steam Input makes this easy).
- Native 1280×800 (16:10) support with legible text (no tiny 8px desktop tooltips).
- Zero tiny launcher windows or mandatory keyboard text entry without virtual keyboard invocation.
- Smooth frame pacing (40–60 FPS) with sensible battery/thermal defaults.

### Storefront Leverage
- Early Coming Soon page, genre-accurate tags, polished early demo, **Steam Playtest** for beta cohorts, and **Steam Next Fest** as the pre-launch finale.

---

## 3. iOS / Apple Ecosystem

### Native Features to Exploit
- **Game Center & Apple Games App:** Frictionless player identity (nickname/avatar for zero-wall onboarding), Leaderboards with automatic friend-overtake notifications, Achievements with rarity badges, Challenges, and realtime/turn-based matchmaking via **GameKit**. Increases discovery across the Apple Games app, App Store, and Home Screen widgets.
- **Core Haptics (AHAP):** Custom haptic patterns tightly synchronized with audio and dynamically modulated in real time (e.g., intensity and sharpness scaling with impact distance, bow tension, or lockpick clicks).
- **PHASE Spatial Audio:** Geometry- and material-aware spatial audio for atmospheric immersion on AirPods and device speakers.
- **Widgets, Live Activities & Dynamic Island:** Ambient, non-intrusive return triggers (e.g., daily puzzle status, expedition countdown, friend challenge alert, or cozy pet/town state) right on the Home/Lock Screen without nagging push notifications.
- **iCloud / CloudKit Save Sync:** Seamless progression across iPhone, iPad, Mac, and Apple TV.
- **StoreKit 2:** Modern async IAP, subscriptions, and restore flows; or clean IAP-free design if targeting Apple Arcade.
- **GameController Framework:** Native MFi, DualSense, and Xbox controller support alongside touch controls.

### iOS UX & Ergonomics
- Decide **Portrait (one-handed thumb zone)** vs. **Landscape (two-thumb / controller)** intentionally based on session length and genre.
- Respect Dynamic Island / notch / home indicator safe areas, audio interruptions (calls, silent switch), and instant backgrounding/resume.
- Leverage **App Store Custom Product Pages** and **In-App Events** for acquisition and seasonal re-engagement.

---

## 4. Android / Google Play

### Native Features to Exploit
- **Google Play Games Services (PGS):** Zero-click automatic sign-in, cross-device Cloud Save, Achievements, Leaderboards, Friends/Social Graph, **Play Points** monetization integration, and seamless continuity across **Android, ChromeOS, and Google Play Games on PC** (supporting mouse/keyboard where appropriate).
- **Play Games Level Up Program:** Eligible integrated games can tap into platform-level leagues, quests, achievements, and streaks for extra Play Games discovery and retention.
- **Play Asset Delivery (PAD):** Free Google-hosted asset packs with three delivery modes — *install-time*, *fast-follow*, and *on-demand* — plus automatic texture compression targeting and delta patching (critical for keeping initial install size small and reducing install drop-off).
- **Home Screen Widgets & Material You:** Clean return-trigger widgets for daily challenges or timers.
- **Play Integrity API:** Anti-tamper and fair-play verification for competitive/economy games.

### Android UX & Device Reality
- **Wide Hardware & Aspect-Ratio Matrix:** Design scalable quality tiers (low/med/high), thermal throttling awareness (Android Adaptive Performance), and responsive UI for tall phones, tablets, and foldables.
- Leverage **Google Play Promotional Content / LiveOps** cards on the store listing to re-engage lapsed players and boost install conversion.

---

## 5. Consoles (PlayStation 5, Xbox Series X|S, Nintendo Switch / Switch 2)

### PlayStation 5
- **DualSense Haptic Feedback & Adaptive Triggers (L2/R2):** Tactile surface textures (rain, gravel, recoil) and programmable trigger resistance (bow draw, jammed weapon, brake tension) that directly enhance gameplay feel.
- **Activity Cards & Game Help:** Let players jump directly from the PS5 home screen into a specific level, daily run, or co-op lobby — huge friction reducer for returning players.
- **3D Audio, Trophies & SSD Pacing:** Near-instant retries and seamless scene transitions.

### Xbox Series X|S
- **Smart Delivery & Xbox Play Anywhere:** Single purchase with unified Console + Windows PC entitlements and cloud saves.
- **Quick Resume:** Players expect to suspend and resume instantly days later — keep local session state resilient and handle network reconnects gracefully on resume.
- **Xbox Cloud Gaming & Game Pass:** Consider touch-control overlays for cloud play and strong first-30-minute hooks for subscription discovery.

### Nintendo Switch / Switch 2
- **Docked vs. Handheld Dual-Mode:** Verify UI readability, font size, and performance in both 1080p/4K TV docked mode and handheld mode (battery & thermal budgets).
- **Joy-Con Features:** HD Rumble, optional motion/gyro controls, and single-Joy-Con tabletop local multiplayer for co-op/party games.
- **Instant Sleep/Wake:** Seamless pause/resume mid-level is mandatory for handheld play.

### Console Certification Note
Budget dedicated time in Beta/Polish for platform compliance (**PlayStation TRC**, **Xbox XR**, **Nintendo Lotcheck**) — save-data error handling, user-profile switching, controller disconnect prompts, and store/age ratings.

---

## 6. Web / Browser, Discord Activities & itch.io

- **Zero-Install Acquisition:** A single clickable URL is the lowest-friction demo and viral loop in gaming.
- **WebGL / WebGPU Budgets:** Keep initial boot bundle lean (target <15–30 MB for initial playable scene) and stream remaining assets on demand so players are playing within seconds.
- **Discord Activities:** Embedded directly inside Discord voice/text channels — ideal for social, co-op, trivia, board, and party games with built-in voice chat and friend presence.
- **itch.io:** Ideal launchpad for early prototypes, game jams, devlogs, and building an initial community before Steam/mobile release.
