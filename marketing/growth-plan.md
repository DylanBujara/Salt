# SeaSurge pre-launch growth plan: SEO + organic social

**Goal:** get the right people to the site (salt-tabs.crme.workers.dev), teach them why plain filtered water isn't enough, and collect
signups and survey answers that prove (or disprove) demand **before** spending on manufacturing.

Every link you post carries a tag (`utm_source`), and the site saves it with each signup. So you'll know
exactly which platform and which post brought each person in.

---

## 1. What "feasible" looks like: decide this before you start

Write your go / no-go numbers down now, so the data makes the decision and not your mood. Below are
suggested starting targets for a 90-day test. They're judgment calls, so adjust them to your manufacturing
quote (for example, how many units you need to sell to cover the minimum order and equipment).

| Signal | Where to see it | Suggested "go" target (90 days) |
|---|---|---|
| Waitlist signups | `/api/export?format=json` → `total` | **1,000+** |
| Visitor → signup rate | Cloudflare analytics visits vs signups | **10%+** (under 3% means the message or audience is off) |
| Price reaction to $7.99 / 10 tabs | `by_price_reaction` | **60%+ "A fair price"** |
| Wants the monthly pack | `by_tier` | **30%+ choose Monthly** (recurring revenue) |
| Completed the survey | `completed_survey` / `total` | **50%+** |
| Organic reach | Platform analytics | 1 video above 10k views by week 6 |
| **Strongest signal, later:** paid pre-orders | Stripe | **5%+ of the list pays a deposit** |

> Signups are cheap; money is proof. Once the list passes ~500, switch on Stripe pre-orders (a small refundable
> deposit, or a discounted first pack). Pre-order conversion is the number manufacturers and investors take
> seriously.

---

## 2. Set up the accounts (about 1 hour, one time)

Only you can do this part: the platforms need your phone number and your own login.

1. **Handle:** try to get the same name everywhere. First choice `@drinksalt`; backups `@drinksalt_`,
   `@drink.salt`, `@saltdrinks`. Check all four platforms before committing.
2. **Accounts:**
   - **TikTok:** switch to a *Business account* (Settings → Account) for analytics and a clickable bio link.
   - **Instagram:** *Professional → Creator or Business*. Connect it to the Facebook Page.
   - **Facebook:** create a *Page* (not a personal profile) called "SeaSurge | Electrolyte Tabs".
   - **YouTube:** create a channel `@drinksalt`. Shorts need no extra setup.
3. **Profile picture:** `marketing/brand/profile-icon.png` (the aqua breakout wave on navy). See `marketing/brand/README.md`.
4. **Bio (copy-paste):**
   > Sugar-free electrolyte tabs. 1 tab = 1 bottle. 0 sugar, 0 additives.
   > Launching 2027. Founders get 20% off ↓
5. **Bio links: use these exact links**, so the site knows which platform each signup came from:

   | Platform | Bio link |
   |---|---|
   | TikTok | `https://salt-tabs.crme.workers.dev/?utm_source=tiktok&utm_medium=social&utm_campaign=bio`<br>In the bio text: `seasurge.com` (12 characters, once the domain is connected) |
   | Instagram | `https://salt-tabs.crme.workers.dev/?utm_source=instagram&utm_medium=social&utm_campaign=bio` |
   | YouTube | `https://salt-tabs.crme.workers.dev/?utm_source=youtube&utm_medium=social&utm_campaign=bio` |
   | Facebook | `https://salt-tabs.crme.workers.dev/?utm_source=facebook&utm_medium=social&utm_campaign=bio` |
   | Reddit / forums | `https://salt-tabs.crme.workers.dev/?utm_source=reddit&utm_medium=community` |

6. **Scheduling (free):** Meta Business Suite posts to Instagram + Facebook together. TikTok and YouTube
   Studio both have built-in schedulers on desktop. Batch-film on Sunday and schedule the week.

---

## 3. What to post: five content pillars

| Pillar | Why it works | Share of posts |
|---|---|---|
| **Water myths & tests**: "your water is empty", TDS meter tests, bottled water comparisons | Surprising, visual, very shareable. It teaches the problem. | 35% |
| **Sweat & sport**: sweat-loss weigh-ins, sodium per hour, cramp talk | Pulls in athletes, the highest-value buyers | 25% |
| **Founder journey**: building a product from zero, samples, factory quotes, mistakes | Pre-launch audiences love following along, and it builds trust | 20% |
| **Product demo**: the 3D animation, pack mock-ups, "pop drop drink" | Makes the product concrete | 10% |
| **Ask the audience**: polls on price, flavour, pack size | Engagement and free market research; every poll points to the waitlist | 10% |

**Props to buy now (about $40 total):** a **TDS meter** (~$10–15; it shows total dissolved minerals in ppm, the
star of most videos), a few brands of bottled water, a cheap kitchen scale, a clear 500ml bottle, and a phone tripod.

**Claims guardrails:** the product isn't made yet, and health claims get videos removed. Say "helps replace the
sodium you lose in sweat", **not** "cures cramps", "prevents dehydration" or "treats" anything. Always say
"launching 2027 / in development". Don't name competitor brands negatively.

---

## 4. Cadence

- **1 short video a day** (15–35 s), posted to **TikTok, Instagram Reels, YouTube Shorts and Facebook Reels**.
  Same video everywhere; upload the clean file to each app (no TikTok watermark on Reels).
- **2 carousels a week** on Instagram + Facebook (for saves and shares).
- **1 story a day** on Instagram/Facebook: a poll or question sticker with a link sticker to the site.
- **20 minutes a day of engagement:** reply to every comment in the first hour (often as a video reply), and
  leave useful comments on 10 posts by runners, gym creators, keto and fasting accounts.

Ready-made clips in `marketing/videos/` (vertical 1080×1920, 12 s loops, no sound; add a trending sound in-app):
`salt-9x16-empty-water.mp4`, `salt-9x16-no-sugar.mp4`, `salt-9x16-pop-drop-drink.mp4`. Square version:
`media/salt-hero-1080.mp4`.

---

## 5. 30-day calendar

**V** = talking-head or demo video you film · **A** = the ready-made animation clip · **C** = carousel · **P** = poll story.
Every caption ends with: *"Founders get 20% off. Link in bio."*

| Day | Post | Hook (first 2 seconds) | Notes |
|---|---|---|---|
| 1 | V | "I'm making a product. Here's why." | Founder intro: the problem, the tab, the waitlist. **Script 1** |
| 2 | V | "Your bottled water is basically empty." | TDS meter on 3 bottled waters. **Script 2** |
| 3 | A | `empty-water` clip | Caption: what filtering removes |
| 4 | V | "Drinking more water can make you feel *worse*." | Dilution explained. **Script 3** |
| 5 | C | "5 signs your water isn't hydrating you" | Headaches, fog, cramps, peeing it straight out, always thirsty |
| 6 | V | "I weighed myself before and after a workout." | Sweat test. **Script 4** |
| 7 | P | "Would you pay $7.99 for 10 tabs?" | Poll; link sticker to `/#pricing` |
| 8 | V | "Read the back of your sports drink with me." | Label teardown. **Script 5** |
| 9 | A | `no-sugar` clip | Caption: 0g vs ~30g sugar per 500ml |
| 10 | V | "Tap vs filtered vs bottled vs RO, tested." | TDS meter part 2 |
| 11 | V | "How much salt do you actually sweat out?" | Use the site calculator on screen. **Script 6** |
| 12 | C | "Electrolytes 101: sodium, potassium, magnesium" | One slide per mineral |
| 13 | V | "Day 13 of building a hydration brand: factory quotes" | Founder update |
| 14 | P | "Original, Lemon Lime, Grapefruit or Watermelon?" | Flavour vote; link to `/#flavours` |
| 15 | V | "Keto or fasting and feel awful? It might be salt." | Keto/fasting angle. **Script 7** |
| 16 | A | `pop-drop-drink` clip | "This is the whole routine." |
| 17 | V | "Why gum-style packs? Here's the design." | Pack mock-up and 3D render, why blister vs tub |
| 18 | V | "Runners: this is why you cramp at km 30." | Sodium per hour (careful claims). **Script 8** |
| 19 | C | "Sugar in your 'healthy' hydration drinks" | Typical grams per 500ml by drink type |
| 20 | V | Reply to a top comment with a video | Pick the best question of the week |
| 21 | V | "Week 3 numbers: X people joined the waitlist" | Build in public; show progress |
| 22 | V | "Does a pinch of salt in water work?" | Honest answer: sort of, here's why a dosed tab is easier. **Script 9** |
| 23 | A | Remix: green-screen yourself over the animation | React format |
| 24 | V | "Gym bag check: what's in mine" | Pack fits in a pocket |
| 25 | C | "How to hydrate for a hot day / festival / flight" | Save-worthy checklist |
| 26 | V | "Hard truth: most people don't need sports drinks." | Opinion hook (keep it fair) |
| 27 | P | "Single pack, monthly, or team box?" | Tier vote; link to `/#pricing` |
| 28 | V | "Coaches: what would you want for your team?" | Targets team buyers. **Script 10** |
| 29 | V | Best-performing video, re-cut with a new hook | Double down on what worked |
| 30 | V | "Month 1 recap + what's next" | Results, thank-you, push the founder discount |

After day 30, keep the format going and do more of whatever the data shows is working.

---

## 6. Ready-to-film scripts

Keep each one under 35 seconds. Film vertical, face to camera, lots of light, captions on (use the in-app auto captions).

**Script 1: Founder intro** (Day 1)
- HOOK: "I'm about to spend a lot of money making a product. First I need to know if you'd actually buy it."
- "Most bottled and filtered water has almost no minerals left: no sodium, no potassium, no magnesium."
- "Sports drinks fix that with 30 grams of sugar. I'm making a tab instead. Pop it, drop it in your bottle, drink. Zero sugar."
- CTA: "If you'd use it, join the waitlist. Founders get 20% off. Link in bio."
- On-screen text: *Would you use this?*

**Script 2: Your bottled water is empty** (Day 2)
- HOOK (TDS meter in shot): "This measures the minerals in water. Watch."
- Test 3 bottles plus tap. Read the ppm out loud each time; tap usually reads much higher than purified water.
- "Low number = almost nothing in it. Clean, but empty."
- CTA: "I'm making a tab that puts minerals back in. Waitlist link in bio."
- Note: TDS measures *total* dissolved solids, not just sodium. Say "minerals", not "sodium", here.

**Script 3: More water can feel worse** (Day 4)
- HOOK: "If you drink a ton of water and still get headaches, listen."
- "Your body needs salt to hold onto water. Chug plain filtered water while sweating and you dilute what's left."
- "That's why some people pee it straight out and still feel flat."
- "Fix: add electrolytes, ideally without a pile of sugar."
- CTA: "That's what I'm building. Link in bio."

**Script 4: Sweat weigh-in** (Day 6)
- HOOK: "I weighed myself before and after a 1-hour workout."
- Show the scale before, the workout montage, then the scale after. "That's about X kilos: roughly X litres of sweat."
- "Sweat carries salt, often hundreds of milligrams per litre. Water alone doesn't replace that."
- CTA: "Work out your own number with the calculator on our site. Link in bio."

**Script 5: Sports drink label teardown** (Day 8)
- HOOK: "Read the back of your sports drink with me."
- Point to sugar, sweeteners, colours and flavours. "That's a lot of extras to get a bit of salt."
- Show the SeaSurge label graphic: "Three minerals. Nothing else."
- CTA: "Founders get 20% off. Link in bio."

**Script 6: How much salt do you sweat?** (Day 11)
- HOOK: "Here's how much salt you lose at the gym."
- Screen-record salt-tabs.crme.workers.dev/#calculator. Move the sliders to your weight, 60 minutes, hard, warm.
- "About X mg of sodium gone. One tab puts 250 mg back."
- CTA: "Try it with your own numbers: link in bio."

**Script 7: Keto and fasting** (Day 15)
- HOOK: "On keto or fasting and feel terrible? It might not be the carbs."
- "Low-carb and fasting make your body dump more sodium. Lots of people feel tired and foggy."
- "Electrolytes help, but most are full of sugar or sweeteners, which is a problem when you're fasting."
- CTA: "Ours has zero of both. Waitlist in bio."

**Script 8: Runners and sodium** (Day 18)
- HOOK: "Runners: hydration isn't just water."
- "On long runs you can sweat out a lot of sodium every hour. Water alone doesn't put it back."
- "Plan your sodium like you plan your gels."
- CTA: "We're building a pocket tab for exactly this. Link in bio." (Don't claim it prevents cramps.)

**Script 9: Pinch of salt?** (Day 22)
- HOOK: "Can't you just put salt in your water?"
- "You can! But it's hard to dose, it's only sodium, and nobody carries a salt shaker on a run."
- "A tab is measured: 250 sodium, 100 potassium, 25 magnesium. Pop, drop, drink."
- CTA: "Waitlist in bio."

**Script 10: Coaches & teams** (Day 28)
- HOOK: "Coaches, I want your opinion."
- "Imagine a box of tabs, one pack per player: no sugar, no bottles to haul. Would your team use it?"
- "Tell me in the comments what you use now."
- CTA: "There's a Team Box option on the waitlist. Link in bio."

**Hashtags (rotate 3–5, don't stuff):** #hydration #electrolytes #sugarfree #runningtips #gymtok #keto
#fasting #wellnesstips #smallbusiness #buildinpublic #productdevelopment

---

## 7. SEO: getting found on Google

**Be realistic:** a brand-new domain usually takes **3–6 months** to rank for anything competitive. Social and
communities bring visitors in weeks; SEO is the slow compounding channel. Start now so it's working by launch.

### Already done on the site
Fast pages (Lighthouse: performance 99, SEO 100, accessibility 100), titles and descriptions, product and FAQ
structured data, sitemap, robots.txt, share images, mobile layout, one explainer article.

### Do this week (about 30 minutes)
1. **Google Search Console** (search.google.com/search-console): add `https://salt-tabs.crme.workers.dev/` as a
   *URL prefix* property and pick **HTML tag** verification. Send me the `content="..."` value it shows (it is not a
   secret) and I'll add the tag to the page. Then **Sitemaps → submit `https://salt-tabs.crme.workers.dev/sitemap.xml`**.
2. **Bing Webmaster Tools:** import from Search Console in one click (this also covers DuckDuckGo and Yahoo).
3. **Cloudflare Web Analytics:** dashboard → Analytics & Logs → Web Analytics → add the site. Free, cookie-free, and
   gives you visitor numbers for the conversion-rate target.

### Topics to target
Search volumes and difficulty need a keyword tool to measure (Google Keyword Planner is free with a Google Ads
account), so treat this list as *topics matched to buyer intent*, not ranked numbers.

| Stage | Example searches | Page to answer it |
|---|---|---|
| **Problem-aware** | does filtered water have minerals · reverse osmosis water minerals · drinking lots of water but still thirsty · is distilled water bad for you | Articles (below) |
| **Solution-aware** | electrolytes without sugar · sugar free electrolyte tablets · electrolyte tablets for water · electrolytes for keto · electrolytes for fasting | Home page + articles |
| **Athletes** | how much sodium per hour running · sweat rate calculator · electrolytes before or after workout · how many electrolyte tablets a day | Calculator page + articles |
| **Comparison** | electrolyte tablets vs powder · salt tablets vs sports drinks · pinch of salt in water | Articles |

### Content plan: one article a week, each linking to the calculator and the waitlist
1. `/learn/does-filtered-water-have-minerals/`: "Does filtered (and RO) water have minerals? We tested it"
2. `/sweat-calculator/`: a **standalone sweat and sodium calculator** page. Tools earn links and rank well;
   this could be the site's strongest SEO page.
3. `/learn/electrolytes-without-sugar/`: "How to get electrolytes without sugar (and without sweeteners)"
4. `/learn/how-much-sodium-per-hour-running/`: "How much sodium do runners need per hour?"
5. `/learn/electrolytes-for-keto-and-fasting/`: "Electrolytes on keto and fasting: what, why, how much"
6. `/learn/electrolyte-tablets-vs-powder/`: "Tablets vs powder vs sports drinks: an honest comparison"
7. `/learn/pinch-of-salt-in-water/`: "Does a pinch of salt in water work?"
8. `/learn/how-many-electrolyte-tablets-a-day/`: "How many electrolyte tablets a day is safe?"

Each article: one clear answer in the first paragraph, a simple table, an FAQ section, a link to the calculator,
and a waitlist call-to-action. Repurpose each article as 2–3 short videos, and each video's script back into a section.

### Off-site (links and referrals)
- **Reddit and forums:** r/running, r/AdvancedRunning, r/keto, r/fasting, r/loseit, r/Fitness, cycling and hiking
  subs. Answer hydration questions properly, link an *article* (not the sales page) only when it genuinely helps,
  and read each subreddit's self-promotion rules first. Use the `utm_source=reddit` link.
- **Local clubs:** running clubs, CrossFit boxes, rugby/soccer clubs. Offer free samples once you have them, in
  exchange for feedback and a shout-out.
- **Micro-creators** (5k–50k followers, running/gym/keto): gift product at launch; until then, invite them to the founders list.
- **Startup directories:** Product Hunt "upcoming", BetaList, and local startup newsletters. Good backlinks and early adopters.
- **Founder story pitch:** local news, business podcasts, running podcasts ("local founder making a sugar-free hydration tab").

---

## 8. Weekly review (15 minutes, every Monday)

1. Open `https://salt-tabs.crme.workers.dev/api/export?format=json&token=YOUR_PASSWORD` and note `total`, `by_utm_source`,
   `by_price_reaction`, `by_tier`, `flavour_votes`.
2. In each app, note the top 3 videos by views **and** by link clicks.
3. Next week: make 2 more of whatever brought the most *signups* (not just views).
4. Track the numbers week by week in a simple sheet against the targets in section 1.

---

## Who does what

| You | Claude |
|---|---|
| Create the accounts (needs your phone and login) | Write each week's scripts, captions and hashtags |
| Film the talking-head and demo videos | Make animation clips and new cuts from the 3D scene |
| Post / schedule and reply to comments | Write and publish the SEO articles and the calculator page |
| Buy the TDS meter and props | Read the signup export weekly and report against the go / no-go targets |
