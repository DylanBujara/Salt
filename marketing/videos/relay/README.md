# SeaSurge: "Pass the Pack" (looping 9:16 relay)

This is a production package for a 38-second looping short for TikTok, Reels and Facebook.

One SeaSurge pack travels from person to person through a sunny day: a pro athlete, a runner, a businessman, a delivery driver, a factory worker and a 9th grader. Then it goes back to the athlete. Each person uses a tab in a few seconds, and every handoff gets a close-up of the pack. The last frame cuts straight back into the first frame, so the video plays as an endless loop.

The look is an original, warm, 3D animated feature-film style with big expressive eyes, soft skin and golden sunlight. The characters are original. Don't name or imitate any studio or film in the prompts.

**Format:** 3D Family Moment style, organic brand content. It has no voice-over: music, ambient sound and small captions only.
**Length:** 38 s, 19 shots. A 20 s cut is at the bottom.
**Needs:** an image model (for example GPT Image, Midjourney or Flux), an image-to-video model with first/last-frame or reference support (for example Veo, Kling or Runway), and an editor or the ffmpeg prompt at the bottom.

---

## 1. Titles (on-screen hook / post caption)

1. **Follow the pack 👀☀️**
2. **One pack. Six very different days. ☀️**
3. **Where does the SeaSurge pack go next? 👀**

## 2. The cast (original characters)

Generate one style-lock image per person, using the prompt in section 4. Then reuse that image in **every** shot that person is in.

| # | Who | Design (keep identical every shot) | Where they carry the pack |
|---|---|---|---|
| A | **Pro athlete:** Nia, 27 | A tall woman with deep brown skin and box braids in a high bun. She wears an aqua-and-white football kit with no logos and the number 7, white boots and a navy wristband. | Shorts side pocket |
| B | **Runner:** Theo, 44 | A lean man with a short salt-and-pepper beard. He wears a flame-orange running vest, black shorts and a navy running belt. | Running-belt pouch |
| C | **Businessman:** Raj, 34 | Glasses and neat black hair. He wears a slim navy suit with no tie and carries a tan leather messenger bag. | Suit breast pocket, next to a pen |
| D | **Delivery driver:** Danny, 26 | Curly red hair and freckles. He wears a navy cap, a high-vis orange-and-navy polo and a lanyard with a card holder. | Clipped to his lanyard |
| E | **Factory worker:** Big Gus, 52 | A huge, broad man with a shaved head and a thick grey beard. He wears navy overalls, ear defenders round his neck and big yellow work gloves. | Overalls bib pocket |
| F | **9th grader:** Milo, 14 | A small, skinny boy with big round glasses and messy brown hair. He wears a gym T-shirt two sizes too big and carries a huge backpack. He is Gus's son. | Front pocket of the huge backpack |

**The hero prop.** The SeaSurge pack is the reference image `reference/pack-closed.png` (and `pack-open.png` with the blister tray out). Both are rendered in the same sunny 3D look as the film. Use the `-cutout` versions (transparent background) for compositing in the edit. The pack has:
- a rounded navy pack the size of a pack of gum, with two aqua racing stripes and one flare-orange stripe;
- a stats row reading 250mg sea salt sodium · 100mg potassium · 0g sugar;
- a white SEASURGE wordmark and an aqua ELECTROLYTE TABS band;
- a foil blister tray of white tablets that slides out.

Re-render the reference images any time with `node scripts/pack-reference.js`.

Attach the pack reference to **every** shot.

> **Logo text tip.** AI video models garble small printed text. Keep the pack angled or in motion in the character shots, so the label reads as a shape. For the 6 handoff close-ups, either generate with `pack-closed.png` as the first frame, or generate an empty hand and composite the real pack PNG in the edit (a simple tracked overlay). That way the label stays sharp exactly where the camera looks at it.

## 3. Shot list (38 s)

The day moves forward through the video. It starts in morning sun and passes through midday brightness and golden afternoon, then cycles back to morning, which hides the loop.

| # | Sec | Shot | What we see | Camera | Caption | Cut on |
|---|---|---|---|---|---|---|
| 1 | 0.0–1.6 | **HANDOFF → Nia** | A small hand (Milo's) slaps the pack into Nia's taped palm, in extreme close-up. Lens flare. | Macro, locked | `FOLLOW THE PACK 👀` | Her fingers close |
| 2 | 1.6–3.6 | Nia · sideline | She slides the pack from her shorts pocket and thumbs one tab into her squeeze bottle with one hand, eyes on the pitch. | Medium, slight push-in | `ATHLETE` | Tab drops |
| 3 | 3.6–5.6 | Nia · on the pitch | She takes a big swig, tosses the bottle to the bench and sprints back on. Confetti of sunlight. | Low angle, tracking | — | She runs out of frame |
| 4 | 5.6–7.2 | **HANDOFF → Theo** | Nia jogs past the touchline fence and flips the pack to Theo running by outside. It spins through the air in slow motion. | Close-up on the pack mid-air | — | He catches it |
| 5 | 7.2–9.2 | Theo · park path | Mid-stretch at a fountain, he unzips his running belt, pops a tab into his bottle and holds it under the fountain. | Medium | `RUNNER` | The bottle fills |
| 6 | 9.2–11.2 | Theo · city run | He runs over a bridge at sunrise, sips, and zips the pack back into his belt, still smiling. | Wide tracking | — | Crossing a street |
| 7 | 11.2–12.8 | **HANDOFF → Raj** | At a coffee cart, Raj drops his pen. Theo hands it back with the pack on top: "Try one." | Close-up of two hands, the pack in focus | — | Raj's hand takes it |
| 8 | 12.8–14.8 | Raj · pocket | He slips the pack into his suit breast pocket next to the pen. It fits perfectly. He gives a tiny satisfied nod. | Chest close-up | `BUSINESSMAN` | The pocket pats flat |
| 9 | 14.8–16.8 | Raj · before the pitch | In a sunny glass meeting room, he drops a tab into his water bottle. Fizz. He straightens his jacket and walks in confidently. | Medium over the shoulder | — | The door swings |
| 10 | 16.8–18.4 | **HANDOFF → Danny** | In the office lobby, Danny holds out a parcel; Raj signs and slides the pack across the counter onto the parcel. | Top-down close-up on the pack sliding | — | Danny pinches it |
| 11 | 18.4–20.4 | Danny · van cab | He clips the pack to his lanyard, pops a tab into the bottle in the cupholder and pulls out. | Inside the cab, dashboard angle | `DELIVERY` | The van moves |
| 12 | 20.4–22.4 | Danny · hot street | He carries a stack of boxes up front steps, puts them down, swigs and wipes his brow. Bright midday sun. | Medium, handheld feel | — | He turns to the dock |
| 13 | 22.4–24.0 | **HANDOFF → Gus** | At a loading dock, Danny tosses the pack up and Gus catches it in his huge gloved hand. The tiny pack sits in the giant glove. | Close-up of the glove, the pack centred | — | His fist closes |
| 14 | 24.0–26.0 | Gus · factory floor | He tucks the pack into his overalls bib pocket. On his break, his giant fingers delicately pop one tiny tab into his big flask. | Medium; warm light through high windows | `FACTORY` | The tab plops |
| 15 | 26.0–28.0 | Gus · the drink | He drinks, gives a satisfied "ahh", and gives a mini flex to his crew, who laugh. | Low hero angle | — | He looks at his watch |
| 16 | 28.0–29.6 | **HANDOFF → Milo** | At the school gate, Gus crouches down and presses the pack into Milo's small hand. A dad moment: he ruffles Milo's hair. | Close-up of the two hands; the pack is between big and small | — | Milo grins |
| 17 | 29.6–31.6 | Milo · PE class | He tucks the pack into his giant backpack's front pocket, then on the track pops a tab into his bottle, looking nervous. | Medium | `9TH GRADE` | He takes a breath |
| 18 | 31.6–34.4 | Milo · the lap | He finishes the lap way behind but proud. Classmates cheer and he throws a tiny fist pump. | Wide, then push-in on his face | — | He spots someone |
| 19 | 34.4–38.0 | **Back to Nia (loop)** | Nia is visiting the school for a sports clinic. Milo runs up and holds out the pack, and the camera pushes into his small hand slapping it into her palm. | Push-in to a macro that matches shot 1 exactly | `ONE PACK. EVERYONE.` then `seasurge.shop` | Hard cut to shot 1 |

**The loop trick.** The last frame of shot 19 and the first frame of shot 1 are the same macro of the hand slap. Generate shot 1 first, then use **its first frame as the last frame** of shot 19 (first/last-frame mode).

## 4. Style lock prompts (image model, 9:16, high resolution)

**Character sheet.** Make one per character, swapping in the design text from the cast table:

```
High-end 3D animated feature film style character, original design. [DESIGN FROM CAST TABLE]. Joyful, warm expression, soft subsurface skin, stylized proportions with big expressive eyes, detailed hair and fabric, bright sunny golden-hour light, soft warm bounce light, shallow depth of field, cinematic. Full body and close-up portrait on one sheet, 9:16. No text, no logos, no watermark.
```

**Hero prop sheet.** Attach `reference/pack-closed.png` and `reference/pack-open.png`:

```
High-end 3D animated feature film prop render of the pocket-sized electrolyte tab pack in the reference images: rounded navy pack the size of a pack of chewing gum, two aqua diagonal racing stripes and one flare-orange stripe, white wordmark, aqua label band, foil blister tray of white round tablets sliding out of the side. Match colours and layout to the reference exactly. Bright sunny light, soft shadow, three angles on one sheet, 9:16. No other text, no watermark.
```

**World look.** Add this to every shot prompt:

```
Sunny, joyous, saturated but soft colours, warm golden sunlight with lens flare, clean blue sky, high-end 3D animated feature film style, original characters, shallow depth of field. No on-screen text, no watermark, no logos except the pack from the reference.
```

## 5. Shot prompts (image-to-video, 9:16)

Each shot works the same way:
1. Generate the key frame with the image model, using that person's character sheet plus the pack reference.
2. Animate it with image-to-video.
3. Append the **world look** line to both prompts.

**Handoff template.** Shots 1, 4, 7, 10, 13, 16 and 19 are the close-ups:

```
Extreme close-up, 3D animated feature film style. [HAND A] passes the SeaSurge pack from the reference image into [HAND B]. The pack is the hero, centred, sharp, label facing camera, catching a sun glint. Background is a soft sunny blur of [LOCATION]. Slow motion, gentle push-in, 1.5 seconds. Keep the pack exactly as the reference. No on-screen text.
```

**The character shots:**

```
02 · Animate: Nia (reference) on a sunny football sideline slides the SeaSurge pack (reference) from her shorts pocket and pushes one white tablet into her squeeze bottle with her thumb, one-handed, eyes on the game. Quick, effortless, confident smile. Slight push-in. 2 s.
```
```
03 · Animate: Nia takes a big swig from the bottle, tosses it onto the bench and sprints back onto the pitch, joyful. Low-angle tracking shot, sun flare, grass and sparkling light. 2 s.
```
```
04 · Animate: Nia jogs past the touchline fence and flips the SeaSurge pack (reference) over it to Theo (reference) running past outside. The pack spins through the air in slow motion, close-up, sunlit; Theo catches it mid-stride, grinning. 1.6 s.
```
```
05 · Animate: Theo (reference) at a park drinking fountain at sunrise unzips his running belt, pops one tablet from the SeaSurge pack (reference) into his bottle and fills it at the fountain. Medium shot, dewy morning light. 2 s.
```
```
06 · Animate: Theo runs across a sunny city bridge, takes a sip, zips the pack back into his running belt without breaking stride, smiling. Wide tracking shot. 2 s.
```
```
07 · Animate: At a sunny street coffee cart, Raj (reference) drops his pen; Theo (reference) hands the pen back with the SeaSurge pack (reference) resting on top, a friendly nod. Close-up on the two hands, the pack in sharp focus. 1.6 s.
```
```
08 · Animate: Raj slides the SeaSurge pack into his navy suit breast pocket next to his pen; it fits perfectly; he pats the pocket flat and gives a tiny satisfied nod. Chest-level close-up, warm office-window light. 2 s.
```
```
09 · Animate: In a bright glass meeting room, Raj drops one tablet into his clear water bottle, a gentle fizz of bubbles, then straightens his jacket and walks confidently toward the door. Over-the-shoulder medium shot. 2 s.
```
```
10 · Animate: In a sunny office lobby, Danny (reference) holds out a parcel; Raj signs and slides the SeaSurge pack across the parcel to him. Top-down close-up, the pack sliding into focus; Danny pinches it with a surprised grin. 1.6 s.
```
```
11 · Animate: Inside a delivery van cab, Danny clips the SeaSurge pack to his lanyard, pops a tablet into the water bottle in the cupholder and pulls away. Dashboard angle, sun streaming through the windscreen. 2 s.
```
```
12 · Animate: On a hot sunny street, Danny sets down a stack of parcels at a front door, takes a big swig, wipes his brow and grins. Medium handheld-feel shot, bright midday sun. 2 s.
```
```
13 · Animate: At a factory loading dock, Danny tosses the SeaSurge pack up and Big Gus (reference) catches it in his huge yellow work glove; the tiny pack sits comically small in the giant glove. Close-up, sunlight through the dock door. 1.6 s.
```
```
14 · Animate: On a bright factory floor with sun shafts through high windows, Big Gus tucks the pack into his overalls bib pocket; on his break he delicately pops one tiny tablet into his big steel flask with giant careful fingers. Medium shot, gentle comedy. 2 s.
```
```
15 · Animate: Big Gus drinks from the flask, a big satisfied "ahh", then does a playful mini flex for his laughing crew. Low hero angle, warm light. 2 s.
```
```
16 · Animate: At a sunny school gate, Big Gus crouches and presses the SeaSurge pack into his son Milo's (reference) small hand, then ruffles his hair. Close-up on the big and small hands with the pack between them, then Milo's grin. 1.6 s.
```
```
17 · Animate: Milo tucks the pack into his huge backpack's front pocket; then on a sunny school running track he pops a tablet into his bottle, nervous but determined, pushing up his glasses. Medium shot. 2 s.
```
```
18 · Animate: Milo finishes a lap far behind the others but proud; classmates cheer and he throws a tiny fist pump, beaming. Wide shot pushing in to his face, golden afternoon light. 2.8 s.
```
```
19 · Animate (first/last frame): Nia (reference), visiting the school for a sports clinic, kneels as Milo runs up and holds out the SeaSurge pack; the camera pushes into an extreme close-up of his small hand slapping the pack into her taped palm. LAST FRAME = first frame of shot 01. 3.6 s.
```

## 6. Voice

None. It plays like a silent short film: music plus small sound effects (tab plop, fizz, pack slap, the crowd cheer in shot 18).

## 7. Music bed

```
Bright, sunny, feel-good acoustic pop: claps, ukulele and light percussion, 120 BPM, joyful, building slightly toward the end, no vocals, loopable so the last bar flows into the first.
```

On TikTok and Reels, posting with a **trending sound** usually beats custom music, so export one version without music as well.

## 8. Edit instructions

- **Captions:** small, bold, rounded sans in salt white `#f4f1ea` with an aqua `#3df5d0` underline bar, placed in the upper third (TikTok's own text covers the bottom third). The role labels (ATHLETE, RUNNER, BUSINESSMAN, DELIVERY, FACTORY, 9TH GRADE) pop in for 1 s on each person's first shot.
- **Brand bug:** a small SeaSurge wave mark (`marketing/brand/logo-icon.png`), top-left, at 70% opacity for the whole video.
- **Handoffs:** 4-frame speed ramps into and out of each close-up, plus a soft "whoosh" or "slap" sound. If you are compositing the real pack, track `reference/pack-closed.png` onto the hand here.
- **Loop:** no fade at the end. The last frame of shot 19 equals the first frame of shot 1 for a hard cut, and the music loops on the bar.
- **Export:** 1080×1920, 30 fps, H.264 CRF 18, AAC 192k, music at −14 LUFS.

Paste this into Claude Code once the clips are in one folder:

```
Use ffmpeg and Python to build a finished looping 9:16 short from this folder:
clips/shot01.mp4 ... shot19.mp4 (in order), music.mp3 (optional), captions.txt (shot number + caption text, one per line).

1. ffprobe every clip and report durations first.
2. Trim each clip to the shot-list duration in marketing/videos/relay/README.md (slow to min 0.8x if short). Hard cuts; add a 4-frame speed ramp into and out of the handoff shots (1,4,7,10,13,16,19).
3. Burn in captions as an .ass file: bold rounded sans, #f4f1ea text, a 6px #3df5d0 bar under the text, upper third (y = 22% of height), quick pop-in (100% -> 110% -> 100% in 0.1 s), 1 s on screen.
4. Overlay marketing/brand/logo-icon.png at 90px, top-left, 70% opacity, whole video.
5. Music at -14 LUFS, cut so the last bar loops into the first; no fade-out.
6. Export 1080x1920, 30 fps, H.264 CRF 18, AAC 192k, final.mp4, plus final-nomusic.mp4.
7. QC: 1-frame-per-second contact sheet; check the last frame matches the first frame, captions stay clear of faces and the pack, no black frames.
```

## 9. 20-second cut

For an ad or a faster loop, keep only these shots: **1, 2, 4, 5, 7, 8, 10, 11, 13, 14, 16, 17, 19**. That is one moment per person plus every handoff. Trim each to about 1.5 s.

## What to generate first

1. The six character sheets and the pack prop sheet: 7 images. Check that faces and outfits are locked.
2. Shot 1, the loop macro. Draft it at low resolution and get the pack looking right here first.
3. Draft all 19 shots cheaply, fix any drift, then render the finals. Budget 2–3 takes for the handoffs and shot 19.

The full version is about 19 clips and 38 s of footage, or 13 clips and about 20 s for the short cut.
