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

    // Old address (salt-tabs.crme.workers.dev) → the custom domain, keeping the path and UTM tags.
    // The API stays reachable there so a page already open on the old address can still submit.
    if (env.SITE_URL && url.hostname.endsWith(".workers.dev") && !url.pathname.startsWith("/api/")) {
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
