# Pick a Planet — format bank

The "choose a planet, you must survive here" interactive reel. The
viewer commits to a numbered pick on a 5-second countdown, then each
planet gets revealed with perks, a hidden catch, and a survival rule.
The safe/best one is revealed last — that's the payoff.

## Anatomy

1. **Menu hook (scene 1):** four numbered planets in a 2x2 grid or a
   slow pan across them. Narration states the stakes and counts down.
   Viewer must "pick" before hearing details.
2. **Per-planet block (1-3 scenes each):** name + what it is → two
   perks → where you'd live → "but…" catch → one survival rule.
3. **Order matters:** three flawed planets first, the secretly-best
   (or least-bad) one last. Alternative twist orders in Twists bank.
4. **Optional button:** narrator reveals which planet the countdown
   "chose" for the viewer, or asks them to defend their pick.

## Shape for the AI Hub

- Vertical. Menu scene + 2 scenes per planet × 4 planets = **9 scenes
  (~50-75s)** — the standard. Compact: menu + 1 scene/planet = 5
  scenes (~30s). Max: 4 planets × 3 scenes + menu = 13 — **over cap,
  never emit it.**
- Every planet's pitch fits one `narration` per scene; the survival
  rule lands as `caption` ("RULE: …").
- The menu can also be a generated image attached to the send as the
  i2v start frame for scene 1 — flag it in the output when a
  hand-built menu frame would help.

## How to assemble

1. Roll a **Stakes** entry (or honor the user's).
2. Roll 4 **Planets** — all from one Tone column, or mix per the
   variant note below. Place the safest/kindest one at slot 04.
3. Optionally roll one **Twist** — changes ordering or the ending.
4. Optionally roll a **Countdown flavor** for the menu scene's VO.
5. Write each planet's fixed five-beat pitch; survival rules roll from
   **Survival rules** or write planet-specific ones in the same shape.

## Bank — Stakes (what the viewer must survive)

- **One year** — the classic; long enough that perks and catches both matter.
- **One night** — sleep-the-night variant; the planet is judged by whether you'd wake up.
- **One week** — short stay; perks are comfort, catches are slower-burn.
- **One winter** — seasonal survival; cold/dark planets get harder, cozy ones get cozier.
- **One school year** — the planets are weird schools/academies; "survive" = make it to graduation.
- **One dinner** — you only have to survive the meal; everything is food-adjacent and the catch is digestive.
- **One nap** — pure sleep-quality judgment; the dream is the danger.
- **The rest of your life** — no time limit, so the catch must be existential, not dangerous.

## Bank — Countdown flavor (scene-1 VO shape)

- **Stern host** — "Choose a planet. You must survive one year here. You have five seconds. Five. Four…"
- **Game-show warmth** — "Welcome back to the only quiz where the wrong answer is a year of your life."
- **Flat corporate** — "Per resettlement policy, select one of four approved worlds. Selection window: five seconds."
- **Bedtime-story calm** — "Pick a planet to sleep on tonight. Choose carefully — some dreams don't let go."
- **Mission control** — "Your ship is failing. Four worlds in range. Choose. Five seconds."
- **Deadpan local TV** — "Tonight on Planetary Housing: four new listings. Legally, you have to pick one."

## Bank — Planets: cozy

- **The Long Afternoon** — a world where it's always 4:40pm in September; perks: golden light, it's always almost-weekend; catch: nothing ever ripens or finishes; rule: mark your own endings, or stay forever.
- **Grandmother's Kitchen Weather** — the atmosphere smells like baking and the rain is warm broth; perks: food climate, clouds that form soft furniture; catch: it rains stew every Tuesday whether you want it or not; rule: keep bowls ready.
- **Pillow Meridian** — a soft equatorial world of stacked quilts and slow rivers of warm milk; perks: perfect sleep, gentle climate; catch: the softness is addictive — people stop standing up; rule: one fully upright hour daily.
- **The Ember Orchard** — orchards of low glowing lanterns growing candied fruit; perks: free fruit, permanent twilight; catch: the lanterns dim when you're unhappy; rule: never let the orchard think you're sad.
- **Bluebell Shallows** — knee-deep warm ocean world with glassy calm water to the horizon; perks: wade anywhere, bioluminescent fish; catch: the tide only comes in while you sleep; rule: sleep on a tethered raft.
- **The Library Planet** — one continuous library across the whole surface, climate-controlled and quiet; perks: every book that was never written, free tea taps; catch: silence is enforced — the shelves rearrange to follow noise; rule: whisper everything, including your thoughts.
- **Marmalade Hills** — rolling farmland that grows itself back overnight; perks: endless harvests, kind soil; catch: the soil remembers feet — paths you take become permanent; rule: never walk the same route twice.
- **The Greenhouse Moon** — a small moon inside a planet-sized terrarium; perks: eternal spring, manageable size; catch: you can see dead space through the glass ceiling; rule: don't look up for too long.
- **Kettle World** — geothermal springs planet, all steam and warm pools; perks: free heat, spa geology; catch: the pools whisper relax back in your own voice; rule: never answer the pools.
- **Sunday Village** — an endless cobbled village where every door is a bakery; perks: all bread, all day; catch: every resident is a version of you who gave up; rule: never break bread with yourself.

## Bank — Planets: survival

- **The Tidy Ocean** — a water world where waves arrive in alphabetical order; perks: predictable tides, sunken-civilization salvage; catch: the last wave of each day is the largest and is named "You"; rule: be ashore before the alphabet reaches Y.
- **Static Snow** — a snowfield world where the snow is warm but the sky shows television static; perks: hot springs, aurora-like sky; catch: the static narrates your choices one minute early; rule: never follow its advice.
- **The Trains That Never Stop** — a planet of rails; food, water, and shelter are all aboard passing trains; perks: all travel is free, endless motion; catch: the trains never brake — boarding is a jump; rule: count the freight cars, the tenth one is always the safe door.
- **Termite Cathedral** — a desert of carved tower-mounds, cool inside; perks: pre-built shelter, deep wells; catch: something maintains the towers and it inspects them at dusk; rule: leave each mound cleaner than you found it.
- **The Knife-Grass Steppe** — a prairie of grass sharp as blades that only lies flat at noon; perks: noon grazing herds, edible roots; catch: at dawn and dusk the grass stands up; rule: be off the ground before the light shifts.
- **Carrion Bloom** — a jungle where everything smells sweet and nothing is safe to eat; perks: beauty, abundant water; catch: the flowers feed on attention — they bloom harder when watched; rule: travel with your eyes half-closed.
- **The Shallow Sky** — a world with crushing low pressure where the sky sits at 40 meters; perks: you can touch the weather, low-gravity leaps; catch: sometimes the sky lowers a little more; rule: never sleep without a roof.
- **The Bone Orchard** — a white desert where petrified trees grow marrow-like fruit; perks: the fruit is edible and rich; catch: the orchard grows one new tree per visitor; rule: find your tree before it finishes growing.
- **Pack Ice Meridian** — a frozen sea that migrates; perks: you ride the land instead of walking; catch: the ice decides where you're going; rule: live light enough to abandon home daily.
- **The Chimney Fields** — a volcanic plain dotted with warm chimney stacks; perks: free heat, glowing nightscape; catch: every chimney is a throat; rule: feed yours before it asks.

## Bank — Planets: liminal / horror

- **The Waiting Room** — an endless planet of beige lobbies and humming vending machines; perks: infinite snacks, no weather; catch: the vending machines only vend things you lost in childhood; rule: never buy back the tooth.
- **Planet Backrooms** — the surface is one continent of empty yellow office corridors; perks: climate-controlled, safe from predators; catch: the fluorescent hum stops for one minute at local midnight — that's when it walks; rule: stand still until the hum returns.
- **The Uncanny Suburb** — an infinite 1950s suburb where every lawn is perfect; perks: every house is stocked and yours to take; catch: all the neighbors are mannequins and they move only when unobserved; rule: always wave back.
- **Echo Basin** — a canyon planet that repeats every sound you make one hour later; perks: beautiful echoes, easy water; catch: the echoes are starting to say things first; rule: never reply to a sound you didn't make.
- **The Inverted Lake** — a world where the lake hangs from the sky and rain falls up; perks: swimming in the sky, impossible views; catch: things from the lake sometimes fall down instead; rule: watch the sky when it drips.
- **Static Bloom** — a flower world where every petal is a tiny screen showing someone else's memory; perks: endless entertainment, pretty; catch: eventually you find a screen showing yours; rule: don't watch the memory that watches back.
- **The Long Hallway** — the whole planet is one hotel corridor, doors on both sides, forever; perks: every room is furnished; catch: every door is locked except the ones behind you; rule: never check whether the door at the end is locked.
- **Mouth of Sky** — a dusk-purple world where the horizon is one slow-breathing seam; perks: mild weather, rich soil; catch: the horizon opens a little wider each solstice; rule: count the days, and keep a bag packed.
- **The Overlit Plain** — a flat white planet with no shadow anywhere except yours; perks: nothing can hide from you; catch: your shadow starts standing a half-second late; rule: look away before it looks up.
- **Occupied** — a green, perfect Earth-like world with one catch: one other resident; perks: true paradise, all food; catch: the other resident leaves one fresh footprint outside your door each morning — always closer; rule: never sleep in the same place twice.

## Bank — Planets: absurd

- **Everything Bagel** — a world made of breakfast foods with sesame-seed deserts; perks: edible landscape, cream-cheese rivers; catch: the lox are predators; rule: respect the lox.
- **The Bureaucracy** — a planet that is one endless municipal office; perks: all problems can be filed; catch: it takes a year to get a permit to leave; rule: keep your forms in triplicate.
- **Planet Slightly Wrong** — everything is almost normal but 8% off; perks: familiar, survivable; catch: you slowly stop noticing the difference; rule: keep one true memory written down.
- **The Inflatable World** — a bouncy planet of warm rubber continents; perks: can't fall, can't drown; catch: one puncture somewhere deflates a bit of everything; rule: find the leak before the horizon sags.
- **Garage Sale Prime** — a junk world where every object ever misplaced on Earth landed here; perks: find anything you ever lost; catch: so did everyone else's; rule: never open boxes labeled with your name.
- **The Permitted Planet** — a world run by signage: everything allowed and forbidden is posted; perks: total clarity; catch: the signs update in real time; rule: re-read every sign before you act.
- **Hamster Wheel World** — a small planet that rotates fast enough to feel alive under your feet; perks: infinite jogging track, strange physics; catch: stopping makes it spin faster; rule: pace yourself literally.
- **The Understated Planet** — a modest world that describes itself as "fine"; perks: nothing tries to kill you; catch: nothing is remarkable, and the tedium is a slow poison; rule: manufacture one small wonder per day.

## Bank — Survival rules (drop-in captions)

- **Water first** — "Rule one: the water here is always exactly 36.8°. If it's ever cold, leave."
- **The third bell** — "Be in your room by the third bell. There is no fourth."
- **Feed it** — "Leave an offering at the boundary every Sunday. It doesn't matter what. It matters that it's regular."
- **Never name it** — "The locals have no word for the thing in the lake. Keep it that way."
- **Count the doors** — "Your house has four doors. If you count five, sleep somewhere else."
- **Mirrors off** — "Cover the mirror after sunset. Not for what it shows — for what it takes notes on."
- **The quiet hour** — "One hour a day, everything stops. That's your hour to move — and its hour to watch."
- **Bread debt** — "The bakery is free, but the flour is remembered. Bake back what you take."
- **Lights on** — "The streetlamps choose who they shine for. If yours goes dark, go home the long way."
- **The polite rule** — "Always answer the knock politely. The impolite version of you is already outside."

## Bank — Twists (ordering & ending)

- **The safest one is last** — classic order; planet 04 is the quiet keeper. The reveal is relief.
- **All four are traps** — the countdown ends, then the narrator admits: "Number two. It's always number two — it asks the least of you." A purgatory ending.
- **The countdown lied** — the viewer's pick is revealed to have been chosen *for* them: the reel ends "you picked 03 — everyone picks 03."
- **The fifth planet** — after the four pitches, a fifth unnumbered world fades in: "…there's also this one. Nobody survives a year here. Everybody volunteers."
- **Occupied** — each planet is fine except one is already taken; the last scene shows the occupant's window light turning on.
- **The return** — the safest planet turns out to be Earth, badly described; the joke lands when the viewer recognizes their street.
- **Swap the catch** — three planets have horror catches, the fourth's catch is just "the rent is due"; deadpan relief ending.
- **Viewer's planet calls back** — the last caption: "Number 03 has been notified of your interest."

## Packaging conventions

- Title: `Pick a Planet — <stakes>` or `Choose one. <stakes> — <theme>`.
- Description: one line restating the stakes + "which one are you taking?"
- Hashtags: `#chooseaplanet #wouldyourather #liminalspaces #aivideo #survivalgame` (+ `#horror` / `#cottagecore` / `#dreamcore` by tone).
