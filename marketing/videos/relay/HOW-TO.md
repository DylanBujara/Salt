# How to make "Pass the Pack": step by step

This guide uses **Nano Banana** (Google's Gemini image model) for every still image and **Kling 4.0** for every video clip. The finished clips then go through `build.py` for the edit.

**Why this combination:**
- Nano Banana is currently the cheapest image model that keeps a character's face and outfit consistent across many images (about $0.03–0.07 per image on the API, and free for a handful a day in the Gemini app).
- Kling is one of the best-value video models for a stylised 3D look. Its **Keyframes** mode animates *your* still image, which is what keeps the cast on-model.

Prices change often. Check the live credit cost in Kling before you generate.

---

## Step 0. Set up (10 minutes)

1. **Images:**
   - Open **gemini.google.com**, or **aistudio.google.com** for higher daily limits.
   - Choose the image model (Nano Banana / "Gemini … Image").
   - The free tier is enough to start. Pay as you go only if you hit the daily cap.
2. **Video:**
   - Sign up at **kling.ai** and buy **one month of the Pro plan** (about $33 for 3,000 credits). Standard (660 credits) is too small for 19 shots plus retakes.
   - Turn **audio off** in every generation. Sound costs extra credits, and the music goes on in the edit.
3. On your computer, make a folder `PassThePack/` with three subfolders: `1-sheets`, `2-keyframes` and `3-clips`.
4. Save the two pack images I sent into `1-sheets`: `pack-closed.png` and `pack-open.png`. The `-cutout` versions are for the edit.

**Budget:**

| Item | Amount | Cost |
|---|---|---|
| Images: 7 sheets + 19 keyframes + retakes | about 60 images | $0–4 |
| Kling drafts: 19 × 5 s on 4.0 Flash, 720p | about 600 credits | — |
| Kling finals: 19 × 5 s on 4.0, 1080p, plus about 30% retakes | about 1,900 credits | — |
| Kling total | about 2,500 credits | fits in one Pro month (about $33) |
| **Everything** | | **about $35–40** |

---

## Step 1. Make the six character sheets (Nano Banana)

Make one chat per character, so the model doesn't mix people up. Paste the prompt, generate 3–4 versions, and keep the best. Save it as, for example, `1-sheets/A-nia.png`.

**A · Nia, pro athlete**
```
Create a character reference sheet in a high-end 3D animated feature film style (original character, not from any existing film). Character: Nia, a 27-year-old professional women's football player, tall and athletic, deep brown skin, box braids tied in a high bun, big expressive eyes, warm confident smile. Outfit: aqua-and-white football kit with no logos and the number 7, white football boots, navy wristband, white athletic tape on her right palm. On one sheet, show: a full-body front view, a full-body three-quarter view, a side view, and a large head-and-shoulders close-up. Soft subsurface skin, stylized proportions, detailed hair and fabric, bright sunny golden-hour lighting, plain warm cream background. Vertical 9:16. No text, no labels, no logos, no watermark.
```

**B · Theo, runner**
```
Create a character reference sheet in a high-end 3D animated feature film style (original character). Character: Theo, a 44-year-old lean distance runner, light tan skin, short salt-and-pepper beard, short grey-flecked hair, friendly crinkly eyes, big grin. Outfit: flame-orange running vest, black running shorts, navy running belt with a small zip pouch at the front, grey running shoes. Show full-body front, three-quarter, side views and a large close-up portrait on one sheet. Soft subsurface skin, stylized proportions, bright sunny morning light, plain warm cream background. Vertical 9:16. No text, no labels, no logos, no watermark.
```

**C · Raj, businessman**
```
Create a character reference sheet in a high-end 3D animated feature film style (original character). Character: Raj, a 34-year-old South Asian businessman, neat short black hair, thin dark-rimmed glasses, clean-shaven, charming half-smile. Outfit: slim navy suit, white open-collar shirt with no tie, a silver pen in the suit breast pocket, brown leather shoes, tan leather messenger bag. Show full-body front, three-quarter, side views and a large close-up portrait on one sheet. Soft subsurface skin, stylized proportions, bright sunny daylight, plain warm cream background. Vertical 9:16. No text, no labels, no logos, no watermark.
```

**D · Danny, delivery driver**
```
Create a character reference sheet in a high-end 3D animated feature film style (original character). Character: Danny, a 26-year-old delivery driver, curly red hair, lots of freckles, pale skin, cheeky friendly grin. Outfit: navy baseball cap, high-visibility orange-and-navy polo shirt, navy cargo shorts, work trainers, a navy lanyard round his neck with a clear card holder. Show full-body front, three-quarter, side views and a large close-up portrait on one sheet. Soft subsurface skin, stylized proportions, bright sunny midday light, plain warm cream background. Vertical 9:16. No text, no labels, no logos, no watermark.
```

**E · Big Gus, factory worker**
```
Create a character reference sheet in a high-end 3D animated feature film style (original character). Character: Big Gus, a 52-year-old factory worker, huge and broad like a gentle giant, shaved head, thick grey beard, warm kind eyes, big laugh lines. Outfit: navy work overalls with a bib pocket on the chest, grey T-shirt underneath, orange ear defenders around his neck, big yellow work gloves, steel-toe boots. Show full-body front, three-quarter, side views and a large close-up portrait on one sheet. Soft subsurface skin, stylized proportions (very large frame, big hands), bright sunny light, plain warm cream background. Vertical 9:16. No text, no labels, no logos, no watermark.
```

**F · Milo, 9th grader**
```
Create a character reference sheet in a high-end 3D animated feature film style (original character). Character: Milo, a 14-year-old high-school freshman, small and skinny for his age, messy brown hair, big round glasses, big hopeful eyes, slightly nervous smile. He is Big Gus's son (same warm eyes). Outfit: a plain grey gym T-shirt two sizes too big, navy gym shorts, white trainers, and a huge navy backpack with a front pocket. Show full-body front, three-quarter, side views and a large close-up portrait on one sheet. Soft subsurface skin, stylized proportions (large head and eyes), bright sunny afternoon light, plain warm cream background. Vertical 9:16. No text, no labels, no logos, no watermark.
```

**Check before moving on.** In each chat, ask for a test image:
```
Now show the same character from the sheet, unchanged, waving in a sunny park. Keep the face, hair and outfit exactly the same.
```
If the face or outfit drifts, regenerate the sheet now. Fixing it later costs video credits.

---

## Step 2. Make the pack sheet (Nano Banana)

New chat. Upload `pack-closed.png` and `pack-open.png`, then:
```
These two images show the exact same product. Create a prop reference sheet of this pocket-sized electrolyte tab pack in a high-end 3D animated feature film style: the same rounded navy pack the size of a pack of chewing gum, two aqua diagonal stripes and one flare-orange stripe, the SEASURGE wordmark and aqua ELECTROLYTE TABS band, and a foil blister tray of white round tablets that slides out of the side. Show it closed from the front, closed at a three-quarter angle, open with the tray out, and held in an adult hand for scale. Keep the colours, stripes and layout exactly like the uploaded images. Bright sunny light, warm cream background, 9:16. No extra text or watermark.
```
Save the result as `1-sheets/pack-sheet.png`.

---

## Step 3. Make the 19 keyframes (Nano Banana)

A keyframe is the **first frame** of each video clip. Making it as a still first is the main way to save money: you fix the composition for about 4 cents instead of re-rolling a video.

For each shot:
1. Open a new chat.
2. Upload the character sheet(s) for that shot **plus** `pack-closed.png`.
3. Paste the shot's prompt. Each one starts with a common opening and ends with a common closing line, both given below.
4. Save the result as `2-keyframes/k01.png` … `k19.png`.

**Start every keyframe prompt with:**
```
Using the uploaded character sheet(s) and the uploaded SeaSurge pack image, create one vertical 9:16 still frame in a high-end 3D animated feature film style. Keep every character's face, hair and outfit exactly as on their sheet, and keep the pack's colours and stripes exactly as in the pack image. Scene:
```
**End every keyframe prompt with:**
```
Sunny, joyous, warm golden sunlight, soft lens flare, saturated but soft colours, shallow depth of field. Leave the top fifth of the frame free of faces and the pack (captions go there). No added text, no watermark.
```

**The scenes.** Paste the scene text between the opening and the closing:

| Shot | Upload | Scene |
|---|---|---|
| k01 | Nia + Milo + pack | Extreme close-up: a small boy's hand slapping the SeaSurge pack into a woman's athletic-taped palm, pack centred and sharp with its label facing camera, sunny school field blurred behind. |
| k02 | Nia + pack | Nia on a sunny football sideline, sliding the SeaSurge pack out of her shorts pocket with one hand, holding a squeeze water bottle in the other, eyes on the pitch. Medium shot. |
| k03 | Nia | Low angle: Nia mid-swig from her squeeze bottle on the touchline, about to sprint back onto a bright green pitch, sparkles of sunlight. |
| k04 | Nia + Theo + pack | Close-up: the SeaSurge pack spinning in mid-air in sunlight above a touchline fence, Nia's hand just releasing it on the left, Theo jogging past outside the fence on the right reaching for it. |
| k05 | Theo + pack | Theo at a park drinking fountain at sunrise, the open SeaSurge pack in one hand pushing a white tablet into his water bottle, running belt unzipped. Medium shot, dewy morning light. |
| k06 | Theo | Wide shot: Theo running across a sunny city bridge, sipping from his bottle, zipping his running belt pouch, big smile. |
| k07 | Theo + Raj + pack | Close-up at a sunny street coffee cart: Theo's hand passing Raj a silver pen with the SeaSurge pack resting on top of it, Raj's hand reaching in, both slightly blurred behind. |
| k08 | Raj + pack | Chest-level close-up: Raj sliding the SeaSurge pack into his navy suit breast pocket next to his silver pen, a small satisfied smile. |
| k09 | Raj | Bright glass meeting room: Raj dropping a white tablet into his clear water bottle with a little fizz, about to walk to a meeting. Over-the-shoulder medium shot. |
| k10 | Raj + Danny + pack | Top-down close-up on an office lobby counter: Raj's hand sliding the SeaSurge pack across a cardboard parcel towards Danny's freckled hand. |
| k11 | Danny + pack | Inside a delivery van cab, dashboard angle, sun through the windscreen: Danny clipping the SeaSurge pack onto his lanyard, a water bottle in the cupholder. |
| k12 | Danny | Sunny residential street at midday: Danny setting down a stack of parcels at a front door, taking a big swig from his bottle. |
| k13 | Danny + Gus + pack | Close-up at a factory loading dock: the tiny SeaSurge pack resting in Big Gus's huge yellow work glove, Danny's hand just let go of it, sunlight through the dock door. Funny size contrast. |
| k14 | Gus + pack | Bright factory floor with sunbeams through high windows: Big Gus on his break, delicately pushing one tiny white tablet into his big steel flask with giant careful fingers, the pack peeking from his bib pocket. |
| k15 | Gus | Low hero angle: Big Gus drinking from his steel flask, eyes closed in satisfaction, workmates laughing behind him. |
| k16 | Gus + Milo + pack | Close-up at a sunny school gate: Big Gus crouching, his big hand pressing the SeaSurge pack into Milo's small hand, both smiling. |
| k17 | Milo + pack | Sunny school running track: Milo pushing up his glasses and dropping a white tablet into his water bottle, the pack in his other hand, huge backpack on the bench behind him. |
| k18 | Milo | Wide shot: Milo crossing the finish line far behind the others, classmates cheering him on, golden afternoon light. |
| k19 | Nia + Milo + pack | Sunny school field: Nia, in her kit, kneeling at a kids' sports clinic as Milo runs up holding out the SeaSurge pack, both beaming. Medium shot. |

**For the loop:** `k01.png` doubles as the **last frame** of shot 19.

---

## Step 4. Set up Kling "Elements" (once)

In Kling, open **Element Library** and create one element per character, plus one for the pack. For each, upload the sheet as the main (front) image and 1–3 extra angles, cropped from the same sheet. Name them **Nia, Theo, Raj, Danny, Gus, Milo** and **Pack**. Binding these to each shot keeps the faces steady.

---

## Step 5. Draft every shot cheaply (Kling 4.0 Flash, 720p)

For each shot 01–19:

1. **Create Video → Kling 4.0 → Keyframes** (image to video).
2. **First frame:** upload `k01.png` … `k19.png`.
   - **Shot 19 only:** turn on first-and-last frame and set the **last frame to `k01.png`**. That is what makes the loop seamless.
3. **Bind elements:** the characters in the shot, plus **Pack**.
4. **Settings:**
   - Model: **4.0 Flash**
   - Resolution: **720p**
   - Aspect: **9:16**
   - Length: **5 s** (the edit trims it)
   - Audio: **off**
5. **Prompt:** paste that shot's motion prompt from **README.md section 5**, then add this line:
   ```
   Keep the characters and the pack exactly as in the first frame and the bound elements. Bright, sunny, joyful. No on-screen text.
   ```
6. Save the clip as `3-clips/shot01.mp4` … `shot19.mp4`.

**Review:** watch all 19 in order. Re-roll any shot where a face drifts, a hand melts or the pack changes colour. Changing the keyframe usually fixes it faster than changing the prompt.

---

## Step 6. Final renders (Kling 4.0, 1080p)

Re-generate only the approved shots with the **same keyframe, elements and prompt**, switching the model to **Kling 4.0** (not Flash) at **1080p**. Replace the drafts in `3-clips/` with these.

**Optional saving:** Kling 4.0's *Multiple Keyframes* mode takes up to 10 keyframes in one clip of up to 30 s. You can make each person's two or three shots as **one** generation (for example k02 → k03 → k04), which cuts the number of jobs and makes the motion between shots smoother. Try it on one person first.

---

## Step 7. Music

- **TikTok / Reels:** post the no-music version and add a trending sound in the app, which helps reach.
- **For your own copy:** download a royalty-free track (for example from YouTube Audio Library or Pixabay Music): bright acoustic pop, around 120 BPM, no vocals. Name it `music.mp3`.

---

## Step 8. Assemble

Send me the 19 clips (and `music.mp3` if you have one) in this chat, or commit them to `marketing/videos/relay/clips/`. I'll run:
```bash
python3 marketing/videos/relay/build.py
```
That gives you `final.mp4` and `final-nomusic.mp4`, with captions, the logo, speed ramps, a looped music bed and a QC report.

---

## Where the pack label might break

Video models smear small printed text. If the SEASURGE label wobbles in a handoff close-up (shots 1, 4, 7, 10, 13, 16 and 19), tell me which shots. I can track the sharp `pack-closed-cutout.png` over the pack in those shots during the edit.
