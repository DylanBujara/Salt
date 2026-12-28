# SeaSurge electrolyte tabs: pre-launch landing page

Landing page and waitlist for **SeaSurge** (working brand name; renamed from SALT. in December 2026), sugar-free, additive-free electrolyte tablets in a blister pack
(one tab per 500ml of water). The goal is to explain the product, collect names and emails, run light market
research (use case, current product, pack choice, price reaction, flavour votes), and later take pre-orders with Stripe.

## What's here

```
public/                      static site (no build step)
  index.html                 landing page: hero → 01 dose (how/when + calculator) → 02 label (facts panel + charts)
                             → 03 pocket-sized → email signup → 04 pricing → FAQ
  learn/why-add-electrolytes-to-water/   SEO explainer article
  privacy.html               privacy policy template (served at /privacy)
  app.js                     charts, hydration calculator, email-only signup with one-tap questions after, Join bar, referral links  ← CONFIG at top
  styles.css
  robots.txt, sitemap.xml, site.webmanifest, _headers
  img/pack.svg               product art (also inlined in index.html's hero so it uses the web fonts;
                             if you edit one, copy it into the other)
  img/                       OG share image, icons
src/worker.js                Cloudflare Worker: serves public/ and routes /api/*
src/api/
  subscribe.js               POST: saves signup to D1, issues a personal SALT-XXXXXX 20% code
  stats.js                   GET: public signup count (drives the "launch batch" progress bar)
  export.js                  GET: private CSV / JSON export + market-research summary
schema.sql                   D1 (SQLite) table (already applied to the live salt-waitlist database)
wrangler.toml                Worker config: name, static assets, D1 binding
```

## Deploy (Cloudflare Workers, Git-connected)

The Worker `salt` is connected to this GitHub repo in Cloudflare (Workers & Pages → salt →
Settings → Build). Every push to the production branch builds and deploys automatically.

- Build command: none · Deploy command: `npx wrangler deploy` · Root directory: `/`
- The Worker's name in the dashboard must match `name` in `wrangler.toml` (`salt`).
- Secret: add `ADMIN_TOKEN` (a long random password) under Settings → Variables and Secrets.
- Live at `https://seasurge.shop` (custom domain, attached under Settings → Domains & Routes). Every canonical link,
  sitemap entry, share image and email link uses it. When `REDIRECT_TO_SITE_URL = "true"` in `wrangler.toml`, the old workers.dev address (and `www.seasurge.shop`, if attached) redirects
  (301, keeping the path and UTM tags) to seasurge.shop; only `/api/*` still answers there. The redirect lives in
  `src/worker.js`, which is why `run_worker_first = true` in `wrangler.toml`.
- Changing domain again: attach the new one under Settings → Domains & Routes, find & replace `https://seasurge.shop`
  across `public/`, `marketing/`, `scripts/brand-kit.js` and `wrangler.toml` (`SITE_URL`), then redeploy.

If a build fails at "Cloning repository", give the **Cloudflare Workers and Pages** GitHub App access to this
repo (GitHub → Settings → Applications → Installed GitHub Apps → Configure), then reconnect the repo under
the Worker's Settings → Build.

## Run locally

```bash
npm install
npm run db:local
npm run dev            # http://localhost:8787  (ADMIN_TOKEN=dev-token)
```

## 3D hero animation

The hero is a live three.js scene (`client/hero3d.js`): gum-style pack → blister slides out → a tab pops →
drops into a 500ml bottle → fizzes, with Pop / Drop / Drink captions. It's bundled into `public/hero3d.js`
(about 140 KB gzipped, loaded after the page). The static pack SVG shows first, and stays as the fallback
for browsers without WebGL. Visitors with "reduce motion" switched on see a still frame.

- **After editing `client/hero3d.js`, `public/styles.css` or `public/app.js`, run `npm run build` and commit the
  results.** It rebuilds `public/hero3d.js` and stamps `?v=<hash>` onto CSS/JS links so visitors never get a stale
  cached file. Cloudflare doesn't run a build step.
- The 3D only starts after the page has fully loaded, lowers its resolution on slow devices, and is skipped
  (still art shown) for reduced-motion visitors, browsers without WebGL, and machines with no graphics chip
  (software rendering, which includes speed-test robots). Add `?force3d=1` to the URL to force it on.
- Fonts are self-hosted in `public/fonts/` (latin subset) and preloaded; no Google Fonts requests.
- MP4 for social/ads: `media/salt-hero-1080.mp4` (1080×1080, 12s loop). Re-record with
  `npm run dev` then `node scripts/record-hero.js` (needs ffmpeg).

## Confirmation email (founder code)

New signups get an email with their founder code and referral link, sent through [Resend](https://resend.com)
(free for 3,000 emails a month). The code is in `src/api/_email.js`. It sends with an idempotency key
(`welcome/<email>`, so a double-submitted form sends one email) and retries network errors, 429 and 5xx.
Nothing is sent until the key exists, and the page only says "we've emailed it" when an email actually went out.

- **Sending domain:** `mail.seasurge.shop` (Resend, region us-east-1). It needs Resend's DNS records (DKIM, SPF MX
  and TXT, and a CNAME) in Cloudflare, plus a DMARC record on the root: `_dmarc.seasurge.shop` TXT `v=DMARC1; p=none;`.
- **Sender:** `EMAIL_FROM = "SeaSurge <hello@mail.seasurge.shop>"` in `wrangler.toml`.
- **Key:** a *sending-only* key restricted to mail.seasurge.shop, stored as the `RESEND_API_KEY` secret on the `salt`
  Worker (Settings → Variables and Secrets). Never commit it.
- **Replies (optional):** set `EMAIL_REPLY_TO` to an inbox you read; mail.seasurge.shop itself can't receive.
- **Check a send:** Resend → Emails shows each email and its status; the Worker logs `welcome email sent <id>`.

## Contact form

`/contact/` posts to `/api/contact` (`src/api/contact.js`). Every message is saved in the `contact_messages` table, then
emailed through Resend with the visitor as Reply-To.

- **Inbox:** the `CONTACT_TO` secret on the `salt` Worker (Settings → Variables and Secrets, type *Secret*). Until it is
  set, messages are saved but not emailed.
- **Limits:** 5 messages an hour per sender, and 40 emails a day (the rest are saved only), plus a hidden spam-trap field.
- **All messages:** `https://YOUR-SITE/api/export?type=messages&token=YOUR_ADMIN_TOKEN`

## Getting your data

- CSV of all signups: `https://YOUR-SITE/api/export?token=YOUR_ADMIN_TOKEN`
- Market-research summary (counts by use case, current product, pack choice, reaction to the $7.99 price,
  flavour votes, traffic source, country):
  `https://YOUR-SITE/api/export?format=json&token=YOUR_ADMIN_TOKEN`
- Each signup has a `code` (their 20% code + referral code), `referred_by` and a `referrals` count.

Optional: set a `SIGNUP_WEBHOOK_URL` env var (Zapier / Make / Mailchimp / ConvertKit / Klaviyo webhook) and
every signup is forwarded there, so the welcome email with the code is sent automatically.

## Switching on Stripe pre-orders

1. In Stripe, create a Product + Price and a **Payment Link**. Enable "Allow promotion codes".
2. Create a 20% coupon. Either bulk-import the `SALT-XXXXXX` codes from the export as promotion codes,
   or make one shared code for founders.
3. Paste the Payment Link into `stripePaymentLink` in `public/app.js`. A "Pre-order now" button then
   appears after signup with the email pre-filled.

## Prices on the page

The flavour-vote section was removed in December 2026 to keep the message to three minerals and nothing else. It is in
git history, and the vote code in `app.js` and the API still works if it returns.

Pricing ($7.99 single / $39 monthly 6-pack / $149 team box) are
placeholders for research. Change them in `public/index.html` (Pricing section), and keep the
`$7.99` survey question and the `tier` options in sync with `functions/api/subscribe.js`.

## SEO checklist

- [x] Title/description, canonical, Open Graph + Twitter image, favicon/manifest
- [x] JSON-LD: Organization, Product, FAQPage, Article, Breadcrumbs
- [x] robots.txt + sitemap.xml, semantic headings, fast static pages, accessible charts
- [ ] Point a real domain at it and update URLs (above)
- [ ] Submit the sitemap in Google Search Console and Bing Webmaster Tools
- [ ] Add analytics (Plausible or GA4; `app.js` already fires `signup_quick` / `signup_full` events)
- [ ] Publish more `/learn/` articles that target searches like "electrolytes without sugar",
      "salt tablets for athletes", "does RO water need minerals", "how much sodium per hour running"

## Before launch: claims and formula

Nutrition values on the page (250mg sodium / 100mg potassium / 25mg magnesium) are a **target formula**
and labelled as such. Confirm them with your manufacturer, and have health wording reviewed for your market
(e.g. TGA/FSANZ, FDA/FTC, EFSA) before you sell.

## Product page

`public/products/electrolyte-tabs/` (linked as **Products** in the nav). Checkout is locked: the button is disabled and there is no payment link. The waitlist form under it saves the chosen pack with `source = product`.

- Pack photos (`pack-*.webp`) are AI-generated; check every number on the label before adding a new one. The facts card comes from `node scripts/product-images.js`. Videos in `public/img/product/` come from `scripts/record-hero.js` and `marketing/videos/src/render.js`.
- Prices, pack sizes and part numbers are the `data-*` values on the pack radio buttons. Keep them in step with the pricing section on the homepage.
