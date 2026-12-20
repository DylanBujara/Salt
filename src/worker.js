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
