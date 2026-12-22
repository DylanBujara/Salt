/* SeaSurge product page: gallery, pack picker, waitlist reveal. Signup itself lives in app.js. */
(() => {
  "use strict";
  const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---- Gallery: native swipe, plus thumbnails, arrows and arrow keys ----
  const track = $(".pg-track"), slides = $$(".pg-slide"), thumbs = $$("[data-thumb]");
  let now = -1;
  const go = (i) => track.scrollTo({ left: Math.max(0, Math.min(slides.length - 1, i)) * track.clientWidth, behavior: calm ? "auto" : "smooth" });
  const sync = () => {
    const i = Math.round(track.scrollLeft / track.clientWidth);
    if (i === now) return;
    now = i;
    $("[data-pg-now]").textContent = i + 1;
    thumbs.forEach((t, k) => (k === i ? t.setAttribute("aria-current", "true") : t.removeAttribute("aria-current")));
    const strip = $(".pg-thumbs"), t = thumbs[i];
    strip.scrollTo({ left: t.offsetLeft - strip.offsetLeft - (strip.clientWidth - t.offsetWidth) / 2, behavior: calm ? "auto" : "smooth" });
    $(".pg-arrow.prev").disabled = i === 0;
    $(".pg-arrow.next").disabled = i === slides.length - 1;
    slides.forEach((s, k) => {
      const v = s.querySelector("video");
      if (!v) return;
      if (k === i && !calm) v.play().catch(() => {}); else v.pause();
    });
  };
  track.addEventListener("scroll", sync, { passive: true });
  addEventListener("resize", () => track.scrollTo({ left: now * track.clientWidth, behavior: "auto" }));
  thumbs.forEach((t) => t.addEventListener("click", () => go(+t.dataset.thumb)));
  $$("[data-pg]").forEach((b) => b.addEventListener("click", () => go(now + +b.dataset.pg)));
  track.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (d) { e.preventDefault(); go(now + d); }
  });
  sync();

  // ---- Pack picker: price, part number and waitlist preference ----
  const pick = () => {
    const d = $('input[name="pack"]:checked');
    for (const k of ["was", "now", "per", "sku", "label"]) $$(`[data-${k}]:not(input)`).forEach((el) => (el.textContent = d.dataset[k]));
    $("[data-picked]").textContent = d.dataset.label;
    $("#join-form").tier.value = d.value;
  };
  $$('input[name="pack"]').forEach((r) => r.addEventListener("change", pick));
  // Homepage price cards link here with ?pack=single, monthly or team
  const want = new URLSearchParams(location.search).get("pack");
  const match = $$('input[name="pack"]').find((r) => r.value === want);
  if (match) match.checked = true;
  pick();

  // ---- Waitlist: both buttons open the form ----
  const card = $("#join"), openers = $$("[data-open-join]"), bar = $("[data-bar]");
  const open = () => {
    card.hidden = false;
    openers[0].hidden = true;
    bar.hidden = true;
    openers.forEach((b) => b.setAttribute("aria-expanded", "true"));
    card.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" });
    const f = $("#join-form");
    if (!f.hidden) f.name.focus({ preventScroll: true });
  };
  openers.forEach((b) => b.addEventListener("click", open));
  if (location.hash === "#join") open();

  // Sticky bar on phones once the main button has scrolled off the top
  new IntersectionObserver(([e]) => { if (card.hidden) bar.hidden = e.isIntersecting || e.boundingClientRect.top > 0; }).observe(openers[0]);
})();
