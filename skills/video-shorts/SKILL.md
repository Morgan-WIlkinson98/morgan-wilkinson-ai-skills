---
name: video-shorts
description: "Random scripted prompt generator for AI-generated short-form video — four series formats (Pick a Planet choose-and-survive reels, Story Horrortelling micro-horror, The Village serial micro-drama, Quirky Trait character shorts). Emits AI-Hub-ready output: an Episode scene spec (scenes[] JSON within every cap) and/or a one-paragraph Video-mode brief, plus post packaging (title/description/hashtags). Invoke whenever the user wants an AI video idea, script, prompt, or episode generated for the AI Hub pipeline."
allowed-tools:
  - read
  - grep
  - glob
  - exec
---

Generates scripted short-form video concepts for the AI Hub pipeline
(morganwilkinson.com console → `ai-agent` → Phosphene/ComfyUI LTX).
Every run is a real random draw over the format banks — the point is
variety, so never hand-pick the "best" or first entry.

## 1. Choose the run

Read the user's ask first:

- **Series named** ("a Pick a Planet one", "horror story") → use that
  format file only.
- **Seed/theme given** ("something with trains", "a lakeside village")
  → constrain picks to bank entries that fit the seed.
- **"Just ideas"** → emit 5 rolled one-line concepts, no scenes; stop.
- **"Single clip"** → one ~5s scene prompt only (Video mode, no
  script expansion needed).
- **Nothing specified** → full random: roll a series, roll the
  concept, emit the Episode spec AND the compressed Video brief.

Randomness is a real draw, not a vibe:

```bash
python3 skills/video-shorts/roll.py skills/video-shorts/formats/pick-a-planet.md 5
```

It prints N random `- ` bullet entries tagged by bank heading. Roll
against the relevant banks in the chosen format file (2-6 picks per
bank — enough to assemble a concept, not the whole file). Reuse the
format file's own "how to assemble" section for which banks feed which
slot. If the user generates again in the same session, never reuse a
seed already used this session — roll past repeats.

Format files (read only the one(s) the run needs):

| Series | File | Typical shape |
|--------|------|---------------|
| Pick a Planet | `formats/pick-a-planet.md` | Menu hook + per-planet blocks — 5-9 scenes, 30-75s |
| Story Horrortelling | `formats/story-horrortelling.md` | Cold hook → escalation → sting — 4-8 scenes, 30-90s |
| The Village | `formats/the-village.md` | One daily beat, recurring cast — 4-8 scenes, 30-90s |
| Quirky Trait | `formats/quirky-trait.md` | Trait intro → mundane arena → button — 1-6 scenes, 8-45s |

## 2. The pipeline contract (hard rules)

Output must fit what the console and agent actually accept — these
are enforced limits, not guidelines:

- **Scenes per episode:** 1-12. Practical default 4-8 — each clip
  renders serially (~10+ min on the Mac, similar on PC), so a 6-scene
  episode is ~1h+ of render. Warn when a spec exceeds ~90s total.
- **Per scene:** `seconds` 1-30 (unset counts as 5 toward the total);
  `prompt` ≤8000 chars; `narration`/`caption`/dialogue `line` ≤2000
  chars each; `dialogue` ≤8 lines; `speaker` ≤40 chars; `subtitles`
  boolean (spoken lines get SRT subtitles burned in unless
  `subtitles:false`).
- **Episode total:** ≤180s summed.
- **Aspect:** `landscape` or `vertical`. These formats are all
  short-form → default **vertical** (576×1024 at `standard` quality —
  exact 9:16 for Shorts/Reels/TikTok).
- **Engines** (`model` on the record): `ltx-2.5` (Mac Phosphene —
  renders audio in-clip), `ltx-2` / `wan-2.2` / `hunyuan-video`
  (PC ComfyUI — silent clips; all sound comes from narration/dialogue
  VO + captions). Don't pick one for the user; note the default.
- **Continuity:** scenes render frame-chained — clip N's last frame
  seeds N+1's start frame. Keep characters, wardrobe, and locations
  described identically across scenes; a drifting description breaks
  the chain.
- **One attachment** may seed scene 1 as an i2v start frame — mention
  when the concept benefits (e.g. a generated menu or cast frame).

### Writing scene `prompt`s (LTX text-to-video)

Each scene is ONE continuous shot — the model can't cut inside a
scene. Write 1-3 concrete sentences covering: shot type (wide /
medium / close-up / POV / dolly-in / orbit / static locked-off), the
subject with its stable anchor details, the setting, key props,
light + palette, and the one motion in frame. Rules:

- **No audio asks** — never "we hear", "music swells", "a voice says".
  Sound comes from the VO/caption pipeline, not the visual prompt.
- **No rendered text** — never ask for words/letters on screen; the
  `caption` field draws text in assembly. In-world signage is fine
  when it's texture, not a message the viewer must read.
- **Repeat anchors verbatim** — carry the same character/place phrase
  ("the round stone village under the cliff", "a woman in a red
  headscarf and grey apron") into every scene it appears in.
- **Vertical framing** for `aspect: vertical` — centered subject,
  minimal edge-critical action.

### VO fields

- `narration` = one off-screen voice for the scene (the storyteller,
  the countdown voice, the documentary narrator). Rendered once per
  scene.
- `dialogue` = `[{speaker, line}]` — on-screen speech; each distinct
  `speaker` name keeps a stable voice, so reuse the same short names
  ("Gran", "Theo") and keep the cast to 2-3 speakers per episode.
- `caption` = title-card text drawn over the scene (planet numbers,
  rule text, the punchline card). Short — it has to read in seconds.

## 3. Emit the output

Print, in this order:

1. **Header** — series name, episode title, aspect, scene count,
   total seconds, suggested packaging (the post title, description,
   hashtags from the format file's conventions).
2. **Scene table** — one row per scene: # | s | shot/prompt summary |
   VO (narration or dialogue) | caption.
3. **`scenes` JSON** — the exact array the console's Episode action
   accepts (`prompt`, `seconds`, `narration`, `caption`, `dialogue`,
   `subtitles` only when disabling). This is the copy-paste artifact —
   field names must match `state.js` exactly.
4. **Video-mode brief** — one paragraph compressing the concept
   ("<N>-second <style> video: <hook> ..."). The console's Video
   segment sends `script:true` automatically, so the agent's model
   expands it into a scene list on its own — this is the low-effort
   path when the user doesn't want to hand-enter scenes.
5. **How to send** — open `/apps/ai/console` (or the native AI Hub),
   pick the host, Episode segment, enter each scene, pick aspect; or
   Video segment + paste the brief. Estimate render time
   (`~scenes × 10 min`).

Only emit the JSON for specs that fit section 2's caps — validate
before printing, fix by trimming/merging scenes, and say if a concept
had to be cut down.

## 4. Self-check before printing

- [ ] ≤12 scenes, every `seconds` 1-30, sum ≤180.
- [ ] Every scene has a non-empty `prompt` written as one shot.
- [ ] Text fields under caps; ≤8 dialogue lines/scene; speakers ≤40
      chars; ≤3 distinct speakers per episode.
- [ ] Character/place anchors repeated verbatim where reused.
- [ ] No audio or rendered-text asks inside prompts.
- [ ] Output contains header, scene table, JSON, video brief, and
      send instructions.

## 5. Optional: render without the console

On the PC, a single clip can be rendered directly through the
ComfyUI shim (the same CLI contract the agent uses):

```bash
python comfy-video.py video "<scene prompt>" --quality standard \
    --seconds 5 --aspect vertical --wait --json --out <dir>
```

That renders one silent clip — no VO, captions, or assembly. Episodes
always go through the console so `ai-agent` stitches them. Never run
renders without the user asking; the skill's job is generating the
spec.
