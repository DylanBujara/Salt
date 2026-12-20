// GET /api/stats — public signup count for the progress bar
import { json } from "./_shared.js";

export async function onRequestGet({ env }) {
  if (!env.DB) return json({ count: 0 });
  const row = await env.DB.prepare("SELECT COUNT(*) AS count FROM signups").first();
  return json({ count: row?.count ?? 0 }, 200, { "cache-control": "public, max-age=60" });
}
