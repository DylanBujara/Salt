// Sends the "you're on the list" email through Resend (https://resend.com).
// Needs the RESEND_API_KEY secret. EMAIL_FROM is optional and must use a domain verified in Resend.
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

export function welcomeEmail({ name, code, origin }) {
  const hi = name ? `Hi ${esc(name.split(" ")[0])},` : "Hi,";
  const link = `${origin}/?ref=${encodeURIComponent(code)}`;
  const text = `${name ? `Hi ${name.split(" ")[0]},` : "Hi,"}

You're on the SeaSurge founding list.

Your founder code: ${code}
It takes 20% off your first order when we launch. Keep this email.

Share your link and move up the list:
${link}

What you signed up for: sugar-free, additive-free electrolyte tabs. One tab, one 500ml bottle, 250mg sodium.

No spam. One email when we launch, plus the odd update on flavours and pricing.
Not you? Ignore this email and you won't hear from us again.

SeaSurge · ${origin.replace(/^https?:\/\//, "")}`;

  const html = `<!doctype html><html><body style="margin:0;background:#06202b;color:#f4f1ea;font-family:Arial,Helvetica,sans-serif">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#06202b"><tr><td align="center" style="padding:32px 16px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px">
<tr><td style="font:italic 900 28px Arial,sans-serif;color:#fff;padding-bottom:28px"><span style="font-weight:300">SEA</span>SURGE<span style="color:#3df5d0">/</span></td></tr>
<tr><td style="font-size:16px;line-height:1.6;color:#c9d3d3">${hi}<br>You're on the SeaSurge founding list.</td></tr>
<tr><td style="padding:24px 0">
  <div style="border:1px solid #3df5d0;padding:22px;text-align:center">
    <div style="font:12px 'Courier New',monospace;color:#9a9a9a;letter-spacing:1px">YOUR FOUNDER CODE</div>
    <div style="font:bold 30px 'Courier New',monospace;color:#3df5d0;padding:8px 0">${esc(code)}</div>
    <div style="font-size:14px;color:#c9d3d3">20% off your first order at launch. Keep this email.</div>
  </div>
</td></tr>
<tr><td style="font-size:15px;line-height:1.6;color:#c9d3d3">Share your link and move up the list:<br>
<a href="${esc(link)}" style="color:#3df5d0">${esc(link)}</a></td></tr>
<tr><td style="padding-top:28px">
  <a href="${esc(origin)}/#dose" style="display:inline-block;background:#ff6a3d;color:#06202b;text-decoration:none;font-weight:bold;padding:14px 22px">How SeaSurge works</a>
</td></tr>
<tr><td style="padding-top:32px;font-size:12px;line-height:1.6;color:#8f8f8f">No spam. One email when we launch, plus the odd update on flavours and pricing.<br>Not you? Ignore this email and you won't hear from us again.</td></tr>
</table></td></tr></table></body></html>`;
  return { subject: `Your SeaSurge founder code: ${code}`, text, html };
}

export async function sendWelcome(env, to, data) {
  const msg = welcomeEmail(data);
  // one welcome email per address, even if the form is submitted twice
  return postEmail(env, {
    from: env.EMAIL_FROM || "SeaSurge <onboarding@resend.dev>",
    to: [to],
    reply_to: env.EMAIL_REPLY_TO || undefined,
    subject: msg.subject,
    text: msg.text,
    html: msg.html,
  }, `welcome/${to.toLowerCase()}`, "welcome email");
}

export async function postEmail(env, message, idempotencyKey, label) {
  const body = JSON.stringify(message);
  const headers = {
    authorization: `Bearer ${env.RESEND_API_KEY}`,
    "content-type": "application/json",
    "idempotency-key": idempotencyKey.slice(0, 256),
  };
  // Retry network errors, 429 and 5xx (respecting retry-after); never retry other 4xx.
  for (let attempt = 1; attempt <= 3; attempt++) {
    let res;
    try {
      res = await fetch("https://api.resend.com/emails", { method: "POST", headers, body });
    } catch (e) {
      console.log(`${label} network error`, attempt, String(e));
      if (attempt < 3) { await new Promise((r) => setTimeout(r, 500 * 2 ** attempt)); continue; }
      return false;
    }
    if (res.ok) {
      const out = await res.json().catch(() => ({}));
      console.log(`${label} sent`, out.id);
      return true;
    }
    const text = await res.text().catch(() => "");
    console.log(`${label} failed`, res.status, text);
    if ((res.status === 429 || res.status >= 500) && attempt < 3) {
      const wait = Math.min(Number(res.headers.get("retry-after")) * 1000 || 500 * 2 ** attempt, 5000);
      await new Promise((r) => setTimeout(r, wait));
      continue;
    }
    return false;
  }
  return false;
}
