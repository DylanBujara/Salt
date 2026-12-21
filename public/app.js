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
  const revealEls = $$(".carry-art, .carry-compare, .steps, .when, .dash, .label-grid, .charts, .flavours, .prices, .form-card");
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
      btn.textContent = showTable ? "View as chart" : "View as table";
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
      if (n) n.textContent = votes.size ? `You voted for ${votes.size} flavour${votes.size > 1 ? "s" : ""}. Join the list below to make it count.` : "Your votes are saved with your waitlist signup.";
    });
  });

  // ---- Pricing buttons preselect the pack ----
  $$("[data-tier]").forEach((a) => a.addEventListener("click", () => {
    const sel = $('#join-form select[name="tier"]');
    if (sel) sel.value = a.dataset.tier;
    track("tier_" + a.dataset.tier);
  }));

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

  // Hero quick form: save the email now, then invite the rest
  const quick = $('[data-form="quick"]');
  const joinForm = $("#join-form");
  if (quick) {
    quick.addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = quick.email.value.trim();
      const btn = $("button", quick);
      if (!emailOk(email)) { quick.email.focus(); quick.email.setCustomValidity("Please enter a valid email"); quick.email.reportValidity(); quick.email.setCustomValidity(""); return; }
      if (quick.company.value) return;
      btn.disabled = true; btn.textContent = "Saving…";
      try {
        await submit({ email, source: "hero" });
        track("signup_quick");
        joinForm.email.value = email;
        $(".form-msg", joinForm).textContent = "You're on the list. Add your name to get your personal 20% code.";
        $(".form-msg", joinForm).classList.add("ok");
        $("#join").scrollIntoView({ behavior: "smooth" });
        setTimeout(() => joinForm.name.focus({ preventScroll: true }), 600);
        btn.textContent = "You're in ✓";
      } catch (err) {
        btn.disabled = false; btn.textContent = "Join the waitlist";
        alert(err.message);
      }
    });
  }

  if (joinForm) {
    joinForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const msg = $(".form-msg", joinForm);
      msg.classList.remove("ok");
      msg.textContent = "";
      const f = joinForm;
      const name = f.name.value.trim(), email = f.email.value.trim();
      if (!name) { msg.textContent = "Please add your first name."; f.name.focus(); return; }
      if (!emailOk(email)) { msg.textContent = "Please enter a valid email address."; f.email.focus(); return; }
      if (!f.consent.checked) { msg.textContent = "Please tick the box so we can send your code."; return; }
      if (f.company.value) return;

      const btn = $("button[type=submit]", f);
      btn.disabled = true; btn.textContent = "Saving…";
      try {
        const data = await submit({
          name, email, source: "join",
          use_case: (f.querySelector('input[name="use_case"]:checked') || {}).value || "",
          current_product: f.current_product.value,
          price_point: (f.querySelector('input[name="price_point"]:checked') || {}).value || "",
          tier: f.tier.value,
          flavour_vote: [...votes].join(","),
          consent: true,
        });
        track("signup_full");
        showSuccess(name, data);
        loadStats();
      } catch (err) {
        msg.textContent = err.message;
        btn.disabled = false; btn.textContent = "Claim 20% off";
      }
    });
  }

  // ---- 3D hero: load only after the page has finished loading, so it never slows first paint ----
  const heroBox = $("[data-hero3d]");
  const saveData = navigator.connection && navigator.connection.saveData;
  if (heroBox && heroBox.dataset.hero3dSrc && !saveData) {
    const go = () => { const s = document.createElement("script"); s.type = "module"; s.src = heroBox.dataset.hero3dSrc; document.head.appendChild(s); };
    const later = () => ("requestIdleCallback" in window ? requestIdleCallback(go, { timeout: 2000 }) : setTimeout(go, 600));
    if (document.readyState === "complete") later(); else window.addEventListener("load", later, { once: true });
  }

  function showSuccess(name, data) {
    const card = $(".form-card");
    $("#join-form").hidden = true;
    const s = $(".success", card);
    s.hidden = false;
    $("[data-name]", s).textContent = name;
    const code = data.code || "SURGE-EARLY";
    $("[data-code]", s).textContent = code;
    $("[data-email-note]", s).textContent = data.emailed ? "We've emailed it to you too (check spam). " : data.email_enabled && data.new === false ? "It's also in the email we sent when you joined. " : "Save this code. ";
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
    s.scrollIntoView({ behavior: "smooth", block: "center" });
  }
})();
