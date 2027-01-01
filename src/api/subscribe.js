import { sendWelcome } from "./_email.js";
// POST /api/subscribe  — add or update a waitlist signup
import { json, clean, makeCode } from "./_shared.js";

const ALLOWED = {
  use_case: ["daily", "training", "sport", "endurance", "work", "coach", ""],
  current_product: ["nothing", "sports_drink", "powder", "tablet", "salt", "other", ""],
  price_point: ["yes", "maybe", "too_high", ""],
  tier: ["single", "three", "six", "unsure", "monthly", "team", ""],   // monthly and team: retired packs, kept for pages still open
};
const FLAVOURS = ["lemon_lime", "grapefruit", "watermelon"];
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export async function onRequestPost({ request, env, waitUntil }) {
  if (!env.DB) return json({ ok: false, error: "Signups are not connected yet (missing DB binding)." }, 503);

  let body;
  try { body = await request.json(); } catch { return json({ ok: false, error: "Invalid request." }, 400); }

  if (body.company) return json({ ok: true, code: "SURGE-EARLY" }); // honeypot: pretend success

  const email = clean(body.email, 160).toLowerCase();
  if (!EMAIL_RE.test(email)) return json({ ok: false, error: "Please enter a valid email address." }, 400);

  const pick = (k) => (ALLOWED[k].includes(body[k]) ? body[k] : "");
  const rec = {
    name: clean(body.name, 80),
    use_case: pick("use_case"),
    current_product: pick("current_product"),
    price_point: pick("price_point"),
    tier: pick("tier"),
    flavour_vote: String(body.flavour_vote || "").split(",").filter((f) => FLAVOURS.includes(f)).join(","),
    consent: body.consent ? 1 : 0,
    source: clean(body.source, 20),
    ref: clean(body.ref, 40).toUpperCase(),
    utm_source: clean(body.utm_source, 80),
    utm_medium: clean(body.utm_medium, 80),
    utm_campaign: clean(body.utm_campaign, 80),
    country: request.headers.get("cf-ipcountry") || "",
  };

  const existing = await env.DB.prepare("SELECT code FROM signups WHERE email = ?").bind(email).first();

  let code;
  if (existing) {
    code = existing.code;
    // Fill in anything new without wiping earlier answers
    await env.DB.prepare(
      `UPDATE signups SET
         name = COALESCE(NULLIF(?, ''), name),
         use_case = COALESCE(NULLIF(?, ''), use_case),
         current_product = COALESCE(NULLIF(?, ''), current_product),
         price_point = COALESCE(NULLIF(?, ''), price_point),
         tier = COALESCE(NULLIF(?, ''), tier),
         flavour_vote = COALESCE(NULLIF(?, ''), flavour_vote),
         consent = MAX(consent, ?),
         updated_at = datetime('now')
       WHERE email = ?`
    ).bind(rec.name, rec.use_case, rec.current_product, rec.price_point, rec.tier, rec.flavour_vote, rec.consent, email).run();
  } else {
    for (let i = 0; i < 5; i++) {
      code = makeCode();
      try {
        await env.DB.prepare(
          `INSERT INTO signups (email, name, use_case, current_product, price_point, tier, flavour_vote, consent, code,
                                referred_by, source, utm_source, utm_medium, utm_campaign, country)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
        ).bind(email, rec.name, rec.use_case, rec.current_product, rec.price_point, rec.tier, rec.flavour_vote, rec.consent, code,
               rec.ref && rec.ref !== code ? rec.ref : null, rec.source, rec.utm_source, rec.utm_medium,
               rec.utm_campaign, rec.country).run();
        break;
      } catch (e) {
        if (!String(e).includes("UNIQUE")) throw e;
        // code collision (or a race on email): retry
        const again = await env.DB.prepare("SELECT code FROM signups WHERE email = ?").bind(email).first();
        if (again) { code = again.code; break; }
      }
    }
  }

  // Optional: forward to an email tool (Zapier/Make/Mailchimp/ConvertKit webhook)
  if (env.SIGNUP_WEBHOOK_URL) {
    const forward = fetch(env.SIGNUP_WEBHOOK_URL, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ email, ...rec, code, new: !existing }),
    }).catch(() => {});
    waitUntil(forward);
  }

  // Confirmation email with the founder code (first signup only, so repeat submits don't spam)
  let emailed = false;
  if (env.RESEND_API_KEY && !existing) {
    const origin = env.SITE_URL || new URL(request.url).origin;
    waitUntil(sendWelcome(env, email, { name: rec.name, code, origin }).catch((e) => console.log("welcome email error", e)));
    emailed = true;
  }

  return json({ ok: true, code, referral: code, email, new: !existing, emailed, email_enabled: !!env.RESEND_API_KEY });
}

export const onRequest = () => json({ ok: false, error: "Method not allowed" }, 405, { allow: "POST" });
