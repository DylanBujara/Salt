/* SeaSurge landing page */
(() => {
  "use strict";

  // ---- Settings you will want to change ----
  const CONFIG = {
    apiBase: "/api",
    launchGoal: 1000,          // size of the "launch batch" progress bar
    showCountAbove: 25,        // hide the live count until it looks credible
    discountPct: 20,
    stripePaymentLink: "",     // paste a Stripe Payment Link here to switch on pre-orders
  };

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const fmt = (n) => n.toLocaleString("en-US");

  // ---- Year, sticky nav ----
  $$("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));
  const nav = $(".nav");
  const onScroll = () => nav && nav.classList.toggle("scrolled", window.scrollY > 10);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // ---- Referral capture (?ref=CODE) ----
  const params = new URLSearchParams(location.search);
  if (params.get("ref")) localStorage.setItem("salt_ref", params.get("ref").slice(0, 40));
  const utm = {};
  ["utm_source", "utm_medium", "utm_campaign"].forEach((k) => { if (params.get(k)) utm[k] = params.get(k).slice(0, 80); });
  // No UTM tags (e.g. a short link typed into a bio)? Credit the app the visitor came from.
  if (!utm.utm_source && document.referrer && !sessionStorage.getItem("salt_utm")) {
    let host = "";
    try { host = new URL(document.referrer).hostname; } catch {}
    const apps = { tiktok: /tiktok\.com$/, instagram: /instagram\.com$/, facebook: /(facebook\.com|fb\.com|fb\.me)$/, youtube: /(youtube\.com|youtu\.be)$/ };
    const hit = Object.keys(apps).find((k) => apps[k].test(host));
    if (hit) Object.assign(utm, { utm_source: hit, utm_medium: "social", utm_campaign: "referrer" });
  }
  if (Object.keys(utm).length) sessionStorage.setItem("salt_utm", JSON.stringify(utm));

  // ---- Reveal on scroll ----
  const revealEls = $$(".carry-art, .steps, .when, .dash, .label-grid, .charts, .flavours, .packs, .form-card");
  revealEls.forEach((el) => el.classList.add("reveal"));
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: 0, rootMargin: "0px 0px -6% 0px" });
    revealEls.forEach((el) => io.observe(el));
  } else revealEls.forEach((el) => el.classList.add("in"));

  // ---- Tooltip ----
  const tip = document.createElement("div");
  tip.className = "tip";
  tip.setAttribute("aria-hidden", "true"); // values are also in each chart's table view and label
  document.body.appendChild(tip);
  const showTip = (e, html) => {
    tip.innerHTML = html;
    const r = e.currentTarget.getBoundingClientRect();
    tip.style.left = r.left + r.width / 2 + "px";
    tip.style.top = r.top + "px";
    tip.classList.add("on");
  };
  const hideTip = () => tip.classList.remove("on");

  // ---- Charts ----
  const MINERALS = [
    { label: "Purified / RO", note: "bottled", na: 1, k: 0, mg: 0 },
    { label: "Spring water", note: "typical", na: 5, k: 1, mg: 8 },
    { label: "Tap water", note: "typical city", na: 10, k: 1, mg: 4 },
    { label: "+ 1 SeaSurge tab", note: "target formula", na: 250, k: 100, mg: 25, us: true },
  ];
  const SERIES = [
    { key: "na", name: "Sodium", color: "var(--s1)" },
    { key: "k", name: "Potassium", color: "var(--s2)" },
    { key: "mg", name: "Magnesium", color: "var(--s3)" },
  ];
  const SUGAR = [
    { label: "Sports drink", note: "typical", g: 30 },
    { label: "Coconut water", note: "typical", g: 25 },
    { label: "Electrolyte mix", note: "typical sachet", g: 11 },
    { label: "SeaSurge tab", note: "per tab", g: 0, us: true },
  ];

  function hbar(container, rows, series, unit, maxVal) {
    if (!container) return;
    container.innerHTML = "";
    rows.forEach((row) => {
      const total = series.reduce((s, x) => s + row[x.key], 0);
      const r = document.createElement("div");
      r.className = "hbar-row" + (row.us ? " is-us" : "");
      r.innerHTML = `<div class="hbar-label">${row.label}<small>${row.note}</small></div><div class="hbar-track hbar-axis"></div>`;
      const track = $(".hbar-track", r);
      series.forEach((s) => {
        const v = row[s.key];
        if (!v) return;
        const seg = document.createElement("span");
        seg.className = "hbar-seg";
        seg.style.background = s.color;
        seg.style.width = "0%";
        seg.dataset.w = Math.max((v / maxVal) * 88, 0.6) + "%";
        seg.tabIndex = 0;
        const html = `${row.label}<br>${series.length > 1 ? s.name + ": " : ""}<b>${fmt(v)} ${unit}</b>`;
        seg.addEventListener("mouseenter", (e) => showTip(e, html));
        seg.addEventListener("focus", (e) => showTip(e, html));
        seg.addEventListener("mouseleave", hideTip);
        seg.addEventListener("blur", hideTip);
        track.appendChild(seg);
      });
      const val = document.createElement("span");
      val.className = "hbar-val";
      val.textContent = `${fmt(total)} ${unit}`;
      track.appendChild(val);
      container.appendChild(r);
    });
    // animate in when visible
    const grow = () => $$(".hbar-seg", container).forEach((s) => (s.style.width = s.dataset.w));
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver((en) => { if (en[0].isIntersecting) { grow(); io.disconnect(); } }, { threshold: 0.3 });
      io.observe(container);
    } else grow();
  }

  function fillTable(id, rows, cols) {
    const tb = $(`#${id}-table tbody`);
    if (!tb) return;
    tb.innerHTML = rows.map((r) => `<tr><td>${r.label}</td>${cols.map((c) => `<td>${fmt(r[c])}</td>`).join("")}</tr>`).join("");
  }

  hbar($("#minerals-chart"), MINERALS, SERIES, "mg", 375);
  fillTable("minerals", MINERALS, ["na", "k", "mg"]);
  hbar($("#sugar-chart"), SUGAR, [{ key: "g", name: "Sugar", color: "var(--lime)" }], "g", 30);
  fillTable("sugar", SUGAR, ["g"]);

  $$("[data-toggle-table]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.toggleTable;
      const table = $(`#${id}-table`), chart = $(`#${id}-chart`);
      const showTable = table.hidden;
      table.hidden = !showTable;
      chart.hidden = showTable;
      btn.textContent = showTable ? "Chart" : "Table";
    });
  });

  // ---- Hydration calculator ----
  const calc = $("#calc");
  const SODIUM_PER_L_SWEAT = 900, SODIUM_PER_TAB = 250, BASE_TABS = 2;
  function runCalc() {
    const w = +$("#weight").value, mins = +$("#mins").value;
    const inten = +$('input[name="intensity"]:checked').value;
    const clim = +$('input[name="climate"]:checked').value;
    $("#o-weight").textContent = `${w} kg`;
    $("#o-mins").textContent = mins >= 60 ? `${(mins / 60).toFixed(mins % 60 ? 2 : 0).replace(/\.?0+$/, "")} hr` : `${mins} min`;
    const sweat = (mins / 60) * inten * (w / 70) * clim;
    const sodium = Math.round((sweat * SODIUM_PER_L_SWEAT) / 10) * 10;
    const activityTabs = Math.ceil(sweat / 0.5 - 0.05);
    const tabs = BASE_TABS + Math.max(activityTabs, 0);
    const pct = sodium ? Math.min(100, Math.round((activityTabs * SODIUM_PER_TAB / sodium) * 100)) : 100;
    $("#t-sweat").textContent = sweat.toFixed(1);
    $("#t-sodium").textContent = fmt(sodium);
    $("#t-tabs").textContent = tabs;
    $("#t-pct").textContent = pct + "%";
    $("#meter").style.width = pct + "%";
    $("#meter-label").setAttribute("aria-label", `Your tabs replace about ${pct}% of the sodium you lose in sweat`);
  }
  if (calc) { calc.addEventListener("input", runCalc); runCalc(); }

  // ---- Live signup count ----
  async function loadStats() {
    try {
      const res = await fetch(`${CONFIG.apiBase}/stats`, { headers: { accept: "application/json" } });
      if (!res.ok) return;
      const { count } = await res.json();
      if (typeof count !== "number") return;
      if (count >= CONFIG.showCountAbove) $$("[data-count]").forEach((el) => (el.textContent = `${fmt(count)} people`));
      const pct = Math.min(100, Math.max(2, (count / CONFIG.launchGoal) * 100));
      $$("[data-goal-fill]").forEach((el) => (el.style.width = pct + "%"));
      $$("[data-goal-label]").forEach((el) => (el.textContent = `${fmt(count)} / ${fmt(CONFIG.launchGoal)}`));
    } catch { /* stats are a nice-to-have */ }
  }
  loadStats();

  // ---- Flavour votes (saved locally, sent with signup) ----
  let joined = null, voteTimer;   // name + email of a signup made on this page view (kept in memory only)
  const votes = new Set(JSON.parse(localStorage.getItem("salt_votes") || "[]"));
  $$("[data-vote]").forEach((b) => {
    const k = b.dataset.vote;
    const paint = () => { const on = votes.has(k); b.setAttribute("aria-pressed", on); b.textContent = on ? "Voted ✓" : "Vote"; };
    paint();
    b.addEventListener("click", () => {
      votes.has(k) ? votes.delete(k) : votes.add(k);
      localStorage.setItem("salt_votes", JSON.stringify([...votes]));
      paint();
      const n = $(".vote-note");
      const said = `You voted for ${votes.size} flavour${votes.size > 1 ? "s" : ""}.`;
      if (!n) return;
      if (!votes.size) { n.textContent = "Your votes are saved with your waitlist signup."; return; }
      if (!joined) { n.innerHTML = `${said} <a href="#join">Join the waitlist</a> to make it count.`; return; }
      // Already joined on this visit: the flavours sit below the form, so add the vote to that signup
      n.textContent = said;
      clearTimeout(voteTimer);
      voteTimer = setTimeout(() => submit({ ...joined, flavour_vote: [...votes].join(",") })
        .then(() => { n.textContent = `${said} Saved to your signup.`; })
        .catch(() => { n.textContent = "We couldn't save your vote. Please try again."; }), 700);
    });
  });

  // ---- Signups ----
  const emailOk = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);

  async function submit(payload) {
    const res = await fetch(`${CONFIG.apiBase}/subscribe`, {
      method: "POST",
      headers: { "content-type": "application/json", accept: "application/json" },
      body: JSON.stringify({
        ...payload,
        ref: localStorage.getItem("salt_ref") || "",
        ...JSON.parse(sessionStorage.getItem("salt_utm") || "{}"),
        page: location.pathname,
      }),
    });
    let data = {};
    try { data = await res.json(); } catch { /* non-JSON */ }
    if (!res.ok || !data.ok) throw new Error(data.error || "Something went wrong. Please try again.");
    return data;
  }

  function track(name) {
    // Hook for analytics, e.g. Plausible or GA4
    if (window.plausible) window.plausible(name);
    if (window.gtag) window.gtag("event", name);
  }

  // Every signup form is just an email box. The optional questions come after, one tap each.
  const forms = $$("form[data-signup]");
  forms.forEach((f) => f.addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = $(".form-msg", f), email = f.email.value.trim();
    msg.textContent = "";
    if (!emailOk(email)) { msg.textContent = email ? "That email doesn't look right. Please check it." : "Please type your email first."; f.email.focus(); return; }
    if (f.company.value) return;
    const btn = $("button[type=submit]", f);
    btn.disabled = true; btn.textContent = "Saving…";
    try {
      const tier = f.elements.tier ? f.elements.tier.value : "";
      const data = await submit({ email, source: f.dataset.source || "join", tier, flavour_vote: [...votes].join(","), consent: true });
      joined = { email, source: "vote", consent: true };
      track("signup");
      showSuccess(f, email, tier, data);
      loadStats();
    } catch (err) {
      msg.textContent = err.message;
      btn.disabled = false; btn.textContent = "Join";
    }
  }));

  // Phones: a Join bar stays at the bottom whenever no signup form is on screen
  // Phones: the keyboard covers the lower half of the page without changing its layout, so
  // put the form just under the header, and again once the keyboard has finished opening.
  const toForm = (f, calm) => {
    const go = (behavior) => scrollTo({ top: f.getBoundingClientRect().top + scrollY - (($(".nav") || {}).offsetHeight || 0) - 20, behavior });
    go(calm ? "auto" : "smooth");
    const vv = window.visualViewport;
    if (!vv) return;
    let t;
    const settle = () => { clearTimeout(t); t = setTimeout(() => { if (f.contains(document.activeElement)) go("auto"); }, 120); };
    vv.addEventListener("resize", settle);
    setTimeout(() => vv.removeEventListener("resize", settle), 1500);
  };
  // The bottom bar would sit on top of the box being typed in, so it steps aside while typing
  const typing = (e) => e.target.matches("input[type=email], input[type=text], textarea");
  let back;
  document.addEventListener("focusin", (e) => { if (typing(e)) { clearTimeout(back); document.body.classList.add("typing"); } });
  // Wait before bringing it back: tapping Join ends typing, and the bar must not land under that tap
  document.addEventListener("focusout", (e) => { if (typing(e)) { clearTimeout(back); back = setTimeout(() => document.body.classList.remove("typing"), 600); } });
  const bar = $("[data-bar]");
  if (bar && forms.length && "IntersectionObserver" in window) {
    const seen = new Set();
    const io = new IntersectionObserver((es) => {
      es.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)));
      bar.hidden = seen.size > 0 || !!joined;
    }, { rootMargin: "-56px 0px -72px 0px" });
    forms.forEach((f) => io.observe($(".quick-row", f)));
    $("[data-go-join]", bar).addEventListener("click", () => {
      const f = $("#join-form"), calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
      f.email.focus({ preventScroll: true });
      toForm(f, calm);
    });
  }

  // ---- Headline: words light up one after another at reading speed, once per visit to the page ----
  const line = $(".hero h1");
  if (line && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    let at = 250;
    const plain = line.innerHTML;
    const wrap = (node) => [...node.childNodes].forEach((c) => {
      if (c.nodeType !== 3) return wrap(c);
      const out = document.createDocumentFragment();
      c.textContent.split(/(\s+)/).forEach((w) => {
        if (!w.trim()) return out.append(w);
        const s = document.createElement("span");
        s.className = "w"; s.textContent = w; s.style.animationDelay = at + "ms";
        at += 130 + w.length * 14 + (/[.,]$/.test(w) ? (w.endsWith(".") ? 320 : 120) : 0);   // longer words and pauses take longer to read
        out.append(s);
      });
      c.replaceWith(out);
    });
    wrap(line);
    setTimeout(() => { line.innerHTML = plain; }, at + 700);   // back to ordinary text, so it can never be left faint
  }

  // ---- Homepage photo carousel: native swipe, plus arrows and arrow keys. It never moves by itself. ----
  const hc = $("[data-carousel]");
  if (hc) {
    const track = $(".hc-track", hc), links = $$("a", track), dots = $$(".hc-dots i", hc), last = links.length - 1;
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let now = 0;
    const go = (i, how) => track.scrollTo({ left: Math.max(0, Math.min(last, i)) * track.clientWidth, behavior: how || (calm ? "auto" : "smooth") });
    track.addEventListener("scroll", () => {
      const i = Math.round(track.scrollLeft / track.clientWidth);
      if (i === now) return;
      now = i;
      dots.forEach((d, k) => d.classList.toggle("on", k === i));
      links.forEach((l, k) => (l.tabIndex = k === i ? 0 : -1));
      $(".prev", hc).disabled = i === 0;
      $(".next", hc).disabled = i === last;
    }, { passive: true });
    addEventListener("resize", () => go(now, "auto"));
    $$("[data-hc]", hc).forEach((b) => b.addEventListener("click", () => go(now + +b.dataset.hc)));
    track.addEventListener("keydown", (e) => {
      const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
      if (d) { e.preventDefault(); go(now + d); }
    });
    // Fetch the other photos once the page has finished loading, so a swipe never shows a blank slide
    const rest = () => $$("img[loading=lazy]", track).forEach((m) => (m.loading = "eager"));
    if (document.readyState === "complete") rest(); else addEventListener("load", rest);
  }

  // ---- Dose film: loads and plays only while it is on screen ----
  const film = $("[data-loop]");
  if (film) {
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches || (navigator.connection && navigator.connection.saveData);
    if (still || !("IntersectionObserver" in window)) film.controls = true;
    else new IntersectionObserver(([e]) => {
      if (e.isIntersecting) film.play().catch((err) => { if (err.name === "NotAllowedError") film.controls = true; });   // e.g. iPhone low power mode
      else film.pause();
    }, { threshold: .25 }).observe(film);
  }

  function showSuccess(form, email, tier, data) {
    const s = $("#signup-done").content.cloneNode(true).firstElementChild;
    form.replaceWith(s);
    // Any other form on the page would only confuse someone who has just joined
    forms.forEach((f) => { if (f !== form) { const p = document.createElement("p"); p.className = "quick-title"; p.textContent = "You're on the list. Thank you."; f.replaceWith(p); } });
    if (bar) bar.hidden = true;
    const code = data.code || "SURGE-EARLY";
    $("[data-code]", s).textContent = code;
    $("[data-email-note]", s).textContent = data.emailed ? "We've emailed it to you too (check spam)." : data.email_enabled && data.new === false ? "You'd already joined. It's also in the email we sent then." : "Save this code.";
    const asks = $$("[data-ask]", s).filter((a) => !(tier && a.dataset.ask === "tier"));
    asks[0].hidden = false;
    asks.forEach((a, i) => a.addEventListener("click", (e) => {
      const v = e.target.dataset.v;
      if (!v) return;
      submit({ email, [a.dataset.ask]: v }).catch(() => {});   // optional answers: never bother the visitor about a failed one
      a.hidden = true;
      const next = asks[i + 1];
      if (next) { next.hidden = false; $(".ask-q", next).focus({ preventScroll: true }); }
      else { $("[data-ask-head]", s).hidden = true; $("[data-ask-done]", s).hidden = false; }
    }));
    const link = `${location.origin}/?ref=${encodeURIComponent(data.referral || code)}`;
    $("[data-ref-link]", s).value = link;
    const copy = async (text, el, label) => {
      try { await navigator.clipboard.writeText(text); const t = el.textContent; el.textContent = label; setTimeout(() => (el.textContent = t), 1500); } catch { /* ignore */ }
    };
    $("[data-code]", s).onclick = (e) => copy(code, e.currentTarget, "Copied!");
    $("[data-copy-ref]", s).onclick = (e) => copy(link, e.currentTarget, "Copied!");
    if (CONFIG.stripePaymentLink) {
      const p = $("[data-preorder]", s);
      p.hidden = false;
      p.href = CONFIG.stripePaymentLink + (CONFIG.stripePaymentLink.includes("?") ? "&" : "?") + "prefilled_email=" + encodeURIComponent(data.email || "");
    }
    s.focus({ preventScroll: true });
    s.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  // links to a folded answer open it on arrival
  const openHash = () => {
    const d = location.hash && document.getElementById(location.hash.slice(1));
    if (d && d.tagName === "DETAILS") d.open = true;
  };
  window.addEventListener("hashchange", openHash);
  document.addEventListener("click", (e) => {
    const a = e.target.closest && e.target.closest('a[href="#guarantee"]');
    if (a) document.getElementById("guarantee").open = true;
  });
  openHash();
})();
