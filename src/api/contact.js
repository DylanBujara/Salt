// POST /api/contact  — save a message from the contact page, then email it to the owner.
// Needs the RESEND_API_KEY and CONTACT_TO secrets. CONTACT_TO is the inbox that gets the messages; it is a secret so
// the address never appears in this repo. Without them the message is still saved (see /api/export?type=messages).
import { json, clean } from "./_shared.js";
import { postEmail, esc } from "./_email.js";

export const TOPICS = {
  question: "Question",
  waitlist: "Waitlist or founder code",
  team: "Team or wholesale",
  partner: "Partnership or press",
  privacy: "My data",
};
const EMAIL_RE = /^[^\s@,;<>"]+@[^\s@,;<>"]+\.[^\s@,;<>"]{2,}$/;
const PER_SENDER_HOUR = 5;   // more than this from one address in an hour is refused
const EMAILS_PER_DAY = 40;   // after this, messages are saved but not emailed, so spam can't use up the email allowance

export async function onRequestPost({ request, env }) {
  if (!env.DB) return json({ ok: false, error: "The contact form isn't connected yet. Please message us on Instagram." }, 503);

  let body;
  try { body = await request.json(); } catch { return json({ ok: false, error: "Invalid request." }, 400); }
  if (!body || typeof body !== "object") return json({ ok: false, error: "Invalid request." }, 400);
  if (body.company) return json({ ok: true }); // honeypot: pretend success

  const name = clean(body.name, 80).replace(/\s+/g, " ");
  const email = clean(body.email, 160).toLowerCase();
  const message = clean(body.message, 3000);
  const topic = Object.hasOwn(TOPICS, body.topic) ? body.topic : "question";
  if (!name) return json({ ok: false, error: "Please add your name." }, 400);
  if (!EMAIL_RE.test(email)) return json({ ok: false, error: "Please enter a valid email address." }, 400);
  if (message.length < 5) return json({ ok: false, error: "Please write a short message." }, 400);

  let id, sentToday;
  try {
    const recent = await env.DB.prepare(
      `SELECT COALESCE(SUM(email = ? AND created_at > datetime('now', '-1 hour')), 0) AS mine, COALESCE(SUM(emailed), 0) AS sent
       FROM contact_messages WHERE created_at > datetime('now', '-1 day')`
    ).bind(email).first();
    if (recent.mine >= PER_SENDER_HOUR) return json({ ok: false, error: "You've sent a few messages already. Please try again in an hour." }, 429);
    sentToday = recent.sent;
    const row = await env.DB.prepare(
      "INSERT INTO contact_messages (name, email, topic, message, country) VALUES (?, ?, ?, ?, ?) RETURNING id"
    ).bind(name, email, topic, message, request.headers.get("cf-ipcountry") || "").first();
    id = row.id;
  } catch (e) {
    console.log("contact message not saved", String(e));
    return json({ ok: false, error: "We couldn't send that. Please try again, or message us on Instagram." }, 500);
  }

  // The message is safe in the database from here on, so an email problem never loses it or shows an error.
  if (!env.RESEND_API_KEY || !env.CONTACT_TO) console.log("contact email skipped: RESEND_API_KEY or CONTACT_TO is not set");
  else if (sentToday >= EMAILS_PER_DAY) console.log("contact email skipped: daily limit reached");
  else if (await postEmail(env, contactEmail(env, { id, name, email, topic, message }), `contact/${id}`, "contact email")) {
    await env.DB.prepare("UPDATE contact_messages SET emailed = 1 WHERE id = ?").bind(id).run().catch((e) => console.log("contact flag error", String(e)));
  }
  return json({ ok: true });
}

export function contactEmail(env, { id, name, email, topic, message }) {
  const label = TOPICS[topic];
  return {
    from: env.EMAIL_FROM || "SeaSurge <onboarding@resend.dev>",
    to: [env.CONTACT_TO],
    reply_to: email, // hitting Reply answers the visitor
    subject: `SeaSurge website: ${label} from ${name}`,
    text: `${message}\n\n--\nFrom: ${name} <${email}>\nTopic: ${label}\nMessage #${id} from the seasurge.shop contact form. Reply to this email to answer ${name}.`,
    html: `<div style="font:16px/1.6 Arial,sans-serif;color:#06202b;max-width:560px">
<p style="white-space:pre-wrap;margin:0 0 24px">${esc(message)}</p>
<p style="border-top:1px solid #cdd8db;padding-top:14px;font-size:14px;color:#4b6068;margin:0"><b>${esc(name)}</b> &lt;${esc(email)}&gt;<br>Topic: ${esc(label)}<br>Message #${id} from the seasurge.shop contact form. Reply to this email to answer.</p></div>`,
  };
}

export const onRequest = () => json({ ok: false, error: "Method not allowed" }, 405, { allow: "POST" });
