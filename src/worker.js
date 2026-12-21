// Cloudflare Worker: serves the static site from /public and the waitlist API under /api/*
import * as subscribe from "./api/subscribe.js";
import * as stats from "./api/stats.js";
import * as exportApi from "./api/export.js";
import { json } from "./api/_shared.js";

const ROUTES = {
  "/api/subscribe": subscribe,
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
    return env.ASSETS.fetch(request);
  },
};
