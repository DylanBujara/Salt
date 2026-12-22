// GET /api/export?format=csv|json  — private. Requires header  Authorization: Bearer <ADMIN_TOKEN>
// Add &type=messages for the contact form messages instead.
// Returns every signup plus a market-research summary (use case, current product, price point, referrals).
import { json } from "./_shared.js";

function authorized(request, env) {
  if (!env.ADMIN_TOKEN) return false;
  const h = request.headers.get("authorization") || "";
  const token = h.startsWith("Bearer ") ? h.slice(7) : new URL(request.url).searchParams.get("token");
  if (!token || token.length !== env.ADMIN_TOKEN.length) return false;
  let diff = 0;
  for (let i = 0; i < token.length; i++) diff |= token.charCodeAt(i) ^ env.ADMIN_TOKEN.charCodeAt(i);
  return diff === 0;
}

const csvCell = (v) => {
  let s = v == null ? "" : String(v);
  if (/^[=+\-@]/.test(s)) s = "'" + s; // stop spreadsheet formula injection
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

export async function onRequestGet({ request, env }) {
  if (!authorized(request, env)) return json({ ok: false, error: "Unauthorized" }, 401);
  if (!env.DB) return json({ ok: false, error: "Missing DB binding" }, 503);

  const params = new URL(request.url).searchParams;
  if (params.get("type") === "messages") {
    const { results } = await env.DB.prepare("SELECT * FROM contact_messages ORDER BY id DESC").all();
    if (params.get("format") === "json") return json({ ok: true, total: results.length, rows: results });
    return csvFile(["created_at", "name", "email", "topic", "message", "emailed", "country"], results, "seasurge-messages");
  }

  const { results: rows } = await env.DB.prepare(
    `SELECT s.*, (SELECT COUNT(*) FROM signups r WHERE r.referred_by = s.code) AS referrals
     FROM signups s ORDER BY s.created_at`
  ).all();

  if (params.get("format") === "json") {
    const tally = (k) => rows.reduce((a, r) => ((a[r[k] || "(blank)"] = (a[r[k] || "(blank)"] || 0) + 1), a), {});
    return json({
      ok: true,
      total: rows.length,
      completed_survey: rows.filter((r) => r.use_case || r.price_point || r.tier).length,
      by_use_case: tally("use_case"),
      by_current_product: tally("current_product"),
      by_price_reaction: tally("price_point"),
      by_tier: tally("tier"),
      flavour_votes: rows.reduce((a, r) => { (r.flavour_vote || "").split(",").filter(Boolean).forEach((f) => (a[f] = (a[f] || 0) + 1)); return a; }, {}),
      by_utm_source: tally("utm_source"),
      by_country: tally("country"),
      rows,
    });
  }

  const cols = ["created_at", "name", "email", "use_case", "current_product", "price_point", "tier", "flavour_vote", "consent",
                "code", "referred_by", "referrals", "source", "utm_source", "utm_medium", "utm_campaign", "country"];
  return csvFile(cols, rows, "salt-waitlist");
}

function csvFile(cols, rows, name) {
  const csv = [cols.join(","), ...rows.map((r) => cols.map((c) => csvCell(r[c])).join(","))].join("\n");
  return new Response(csv, {
    headers: {
      "content-type": "text/csv; charset=utf-8",
      "content-disposition": `attachment; filename="${name}-${new Date().toISOString().slice(0, 10)}.csv"`,
      "cache-control": "no-store",
    },
  });
}
