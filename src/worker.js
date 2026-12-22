// Cloudflare Worker: serves the static site from /public and the waitlist API under /api/*
import * as subscribe from "./api/subscribe.js";
import * as contact from "./api/contact.js";
import * as stats from "./api/stats.js";
import * as exportApi from "./api/export.js";
import { json } from "./api/_shared.js";

const ROUTES = {
  "/api/subscribe": subscribe,
  "/api/contact": contact,
  "/api/stats": stats,
  "/api/export": exportApi,
};

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // Any other address (the old *.workers.dev address, www.seasurge.shop) → the main domain, keeping the path and
    // UTM tags. Local dev is left alone, and the API stays reachable everywhere so an open page can still submit.
    // Off unless REDIRECT_TO_SITE_URL = "true" (turn it on only once SITE_URL loads, or every other address breaks too).
    const home = env.REDIRECT_TO_SITE_URL === "true" && env.SITE_URL && new URL(env.SITE_URL).hostname;
    const local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(url.hostname);
    if (home && url.hostname !== home && !local && !url.pathname.startsWith("/api/")) {
      return Response.redirect(env.SITE_URL + url.pathname + url.search, 301);
    }
    const mod = ROUTES[url.pathname.replace(/\/$/, "")];
    if (mod) {
      const context = { request, env, waitUntil: (p) => ctx.waitUntil(p) };
      const method = request.method.toUpperCase();
      const handler = (method === "POST" && mod.onRequestPost) || (method === "GET" && mod.onRequestGet) || mod.onRequest;
      if (handler) return handler(context);
      return json({ ok: false, error: "Method not allowed" }, 405);
    }
    if (url.pathname.startsWith("/api/")) return json({ ok: false, error: "Not found" }, 404);
    const res = await env.ASSETS.fetch(request);
    // A 404 inherits the week-long /img cache rule; never let a browser remember one (e.g. mid-deploy)
    if (res.status === 404) {
      const headers = new Headers(res.headers);
      headers.set("cache-control", "no-store");
      return new Response(res.body, { status: 404, headers });
    }
    return url.pathname.endsWith(".mp4") ? withRange(request, res) : res;
  },
};

// Static assets ignore Range headers, but Safari (every iPhone browser) only plays video served as 206 partial content.
async function withRange(request, res) {
  if (res.status !== 200) return res;
  const headers = new Headers(res.headers);
  headers.set("accept-ranges", "bytes");
  const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get("range") || "");
  if (request.method !== "GET" || !m || (!m[1] && !m[2])) return new Response(res.body, { status: 200, headers });

  const body = await res.arrayBuffer();   // product clips are about 1MB
  const size = body.byteLength;
  const start = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2]));
  const end = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  if (start >= size || start > end) return new Response(null, { status: 416, headers: { "content-range": `bytes */${size}` } });
  headers.set("content-range", `bytes ${start}-${end}/${size}`);
  headers.set("content-length", String(end - start + 1));
  return new Response(body.slice(start, end + 1), { status: 206, headers });
}
