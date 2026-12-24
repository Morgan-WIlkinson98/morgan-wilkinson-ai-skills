# The Village — format bank

Serialized micro-drama: one fixed village, one fixed small cast, one
ordinary beat per episode. The draw is recognition — same square,
same faces, a new day. Episodes stand alone but reward followers:
running gags, slow-burn subplots, the occasional cliffhanger.

## Anatomy

1. **Establishing (scene 1):** the village's signature wide — the
   shot viewers recognize instantly — with narration or a caption
   setting the day ("Market day.", "The first frost.").
2. **The beat (2-5 scenes):** one small event unfolds through the
   regulars — an errand, a repair, a visitor, a tradition. Dialogue
   carries it; keep it to 2-3 speakers.
3. **Button (last scene):** a warm close (shared meal, the task
   done) or a serialized hook (the letter arrives, a stranger's
   lantern on the ridge).

## Shape for the AI Hub

- Vertical, 4-8 scenes, 30-90s. `dialogue` does the heavy lifting —
  speaker names ARE the voice casting, so keep them short and stable
  ("Gran", "Theo", "Wren"). `caption` for title cards and day stamps.
- **Character cards are the whole trick.** Each regular gets a fixed
  description string (look + wardrobe) that is repeated VERBATIM in
  every scene prompt they appear in — frame-chaining keeps them
  consistent only if the words don't drift. Same for the village's
  anchor shot description.
- Warmth is the default tone; the eerie variant (a village where
  something is quietly wrong — "the village where the dead still
  cry for help" lineage) uses the same structure with a serial
  mystery instead of a daily beat.

## How to assemble

1. Roll a **Village setting** (or reuse one established earlier in
   the session — series want persistence).
2. Roll 2-3 **Cast** archetypes; lock a one-line character card for
   each and reuse it verbatim.
3. Roll an **Episode beat** + optionally a **Serial thread** to seed
   the next episode's hook.
4. Roll a **Tone** — mostly cozy; eerie turns the same skeleton into
   a mystery.
5. Optionally roll a **Village anchor** detail to make the setting's
   signature shot distinct.

## Bank — Village settings

- **Misty mountain tea village** — stone lanes, terraced hillsides, kettle steam, a grandmother's house above the square.
- **The fishing hamlet** — grey harbor, drying nets, one lighthouse, gulls; weather is a character.
- **The walled market town** — medieval walls, a weekly market, a bell tower everyone sets their day by.
- **The floating village** — stilt houses over a calm lake, boats instead of streets, lantern paths on the water.
- **The desert oasis village** — adobe around a spring, palm shade, traders passing through.
- **The snowed-in alpine village** — timber houses, chimney smoke, the road out closed half the year.
- **The canal village** — brick houses on green water, a bicycle on every bridge.
- **The pioneer homestead cluster** — five farms and a chapel on open grassland; sky for miles.
- **The hilltop monastery village** — a working monastery above a dozen cottages; bells mark the hours.
- **The commuter village with a secret** — ordinary houses, one platform station, but the last train never has passengers.
- **The valley between two feuding hills** — one village, two halves, a bridge nobody fully crosses.
- **The village at the forest's edge** — the last cottages before old woods; everyone knows the paths, nobody takes them after dark.

## Bank — Cast archetypes (name + character card)

- **Gran** — the grandmother in a grey bun and red headscarf who knows every story and tells none of them straight.
- **Theo** — grandpa, navy work shirt and flat cap; fixes everything, explains nothing.
- **Wren** — the visiting granddaughter, curly hair and a headband; the audience's eyes.
- **Baker Ilse** — flour to the elbows, up before the bells; feeds the whole square and collects everyone's news.
- **The stationmaster** — precise, kind, guarding a timetable that lists one train too many.
- **The stray** — a shaggy dog everyone feeds and nobody owns; unofficial mayor.
- **The new arrival** — renting the empty cottage; polite, curious, slightly too interested in the locked chapel.
- **Ansel the beekeeper** — speaks mostly to bees; sells honey; notices things before the dogs do.
- **The letter-writer** — an old man who writes letters for villagers who can't; keeps every secret in ink.
- **The night watchman** — walks the lanes with a lantern; cheerful; the only one who's seen the thing on the ridge.
- **The kid gang** — three children on bicycles who know every shortcut and half the secrets.
- **The feud pair** — two neighbors arguing over the same fence for forty years; a comic duet.
- **The herbalist** — cottage at the wood's edge; her remedies work; nobody asks why.
- **The ferryman** — rows the crossing; keeps a list of everyone he's carried and every year they crossed.
- **The teacher** — one-room schoolhouse; young, earnest, writing down the village's stories.
- **The organist** — plays for services and weddings; the church's only other key holder.
- **The candlemaker** — supplies every window on the lane; knows who lights a candle at night and who stopped.
- **The retired sailor** — salt-and-pepper beard, pipe he never lights; tells one true sea story per episode, always the same one with a different ending.

## Bank — Episode beats

- **Market day** — the square fills; one stall is new; something small goes wrong and the village fixes it.
- **The first frost** — everyone brings the harvest in before dark; the last field belongs to the feud pair.
- **The roof repair** — storm damage; half the village ends up on Gran's roof; tea is served on the ridge.
- **The letter** — the letter-writer receives a request he refuses to explain; everyone watches him work.
- **The stranger's car** — a broken-down car at the bridge; the driver joins dinner; leaves the village subtly changed.
- **The well runs low** — a dry week; the village rations; the beekeeper knows where the water went.
- **Festival prep** — lanterns, bunting, an argument over the same song as every year.
- **The power cut** — one dark evening; candles, a shared table, stories nobody tells in daylight.
- **The wedding** — small, outdoors; the feud pair accidentally sit together; it goes fine and nobody admits it.
- **The return** — someone who left years ago comes back with a city coat and an apology.
- **The sick dog** — the stray limps; the village queues outside the herbalist's door.
- **The new fence** — the feud pair's granddaughters replace the contested fence overnight; the war loses its object.
- **The parcel** — a parcel addressed to "the village" sits unclaimed on the platform; theories bloom.
- **The last ferry** — the ferryman announces his last crossing; the village quietly conspires.
- **The exam** — the kid gang's final school day; the teacher is leaving too; the village retaliates with kindness.
- **The harvest share** — first apples down at the press; the story of the oldest tree gets told again.
- **The Christmas window** — one dark window on the lane; the candlemaker makes sure it isn't dark this year.
- **The flooded lane** — rain swallows the lower path; boats in the square; the stray directs traffic.
- **The photograph** — a photographer visits for the anniversary portrait; arranging everyone reveals who won't stand near whom.
- **The swarm** — Ansel's bees settle on the chapel roof; retrieving them takes the whole village and one brave ladder.

## Bank — Serial threads (cliffhanger hooks)

- **The missing bell** — the tower bell was taken years ago; someone just heard it ring once, from the woods.
- **The repainted bench** — the memorial bench keeps being repainted overnight; nobody claims to do it.
- **The locked lighthouse** — the lamp hasn't turned in decades; this week a light moved inside it.
- **The unclaimed parcel** — returned every episode until someone finally signs for it.
- **The ridge lantern** — a light on the ridge on the same three nights each month; the watchman pretends not to see it.
- **The extra grave** — the cemetery has one more plot marker than the records say; the lettering is fresh.
- **The borrowed boats** — each dawn one boat is returned damp that nobody took out.
- **The upstairs window** — the empty cottage's upstairs lamp is lit — only reflected in the canal, never when you look directly.
- **The feud's origin** — each episode reveals one more clue about what the fence argument actually started over.
- **The count** — the stationmaster's passenger list keeps gaining one name that never boards.

## Bank — Tones

- **Cozy** — warm palette, small kindnesses, tidy resolution. The default.
- **Comedic** — the feud pair, the stray, gentle irony; button ends on a laugh.
- **Melancholy** — quieter; the beat is a goodbye or a memory; button is bittersweet.
- **Eerie** — same village, same warmth in daylight — but the serial thread is a slow mystery (empty church at noon, the light on the ridge). Button is a hook, not a scare.

## Bank — Village anchor details (signature shots)

- **The crooked bridge** — a humpbacked stone bridge at the village's center; every establishing shot crosses it.
- **The clock that runs slow** — the tower clock is ten minutes behind, always; villagers set their lives to it.
- **The leaning lamp** — one lamp on the square leans into frame like it's listening.
- **The drying lines** — laundry lines strung across the lane map the village's moods.
- **The painted door** — one blue door repainted a new color every season; nobody admits doing it.
- **The tea terrace** — the hillside terrace where Gran takes evening tea; the episode's punctuation mark.

## Packaging conventions

- Title: `The Village — <beat>` ("The Village — the parcel nobody claims").
- Description: the episode's logline + a thread tease ("the light on the ridge is back").
- Hashtags: `#thevillage #aimicrodrama #aivideo #cozy #serial` (+ `#folkhorror` on eerie runs).
