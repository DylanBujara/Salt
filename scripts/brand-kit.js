// Generates the social media brand kit (PNG files) into marketing/brand/.
// Run: node scripts/brand-kit.js        (uses the Chromium that Playwright provides)
// To try another name, change BRAND below and run it again.
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const BRAND = {
  light: "Sea",               // first half of the name, set lighter
  bold: "Surge",              // second half, set heavy
  handle: "@seasurge_",       // Instagram (used on the feed posts, which go on Instagram/Facebook)
  tiktok: "@sea_surge",
  tagline: "Sweat to the limit. Surge past it.",
  taglineHtml: "Sweat to the limit. <em>Surge past it.</em>", // banners: second sentence in lime
  line: "Sugar-free electrolyte tabs",
  site: "seasurge.shop",
};
// Palette "Deep Water": abyss navy, salt white, surge aqua (brand accent), flare orange (calls to action, "0g sugar")
const C = { bg: "#06202b", bg2: "#0b2a37", ink: "#f4f1ea", muted: "#8aa3ab", aqua: "#3df5d0", flare: "#ff6a3d", line: "#163845", glow: "rgba(61,245,208,.20)", red: "#ff6a3d" };

const ROOT = path.join(__dirname, "..");
const OUT = path.join(ROOT, "marketing", "brand");
const font = (f) => "data:font/woff2;base64," + fs.readFileSync(path.join(ROOT, "public", "fonts", f)).toString("base64");

const css = `
@font-face{font-family:A;src:url(${font("archivo.woff2")});font-weight:100 900}
@font-face{font-family:A;font-style:italic;src:url(${font("archivo-italic.woff2")});font-weight:100 900}
@font-face{font-family:M;src:url(${font("plexmono-500.woff2")});font-weight:500}
@font-face{font-family:M;src:url(${font("plexmono-400.woff2")});font-weight:400}
*{box-sizing:border-box}html,body{margin:0}
body{font-family:A;color:${C.ink};background:${C.bg};position:relative;overflow:hidden}
.glow{position:absolute;border-radius:50%;background:radial-gradient(closest-side,${C.glow},rgba(61,245,208,.05) 55%,transparent 75%)}
.wm{font:italic 900 1em/1 A;letter-spacing:-.035em;text-transform:uppercase;white-space:nowrap}
.wm .l{font-weight:300;letter-spacing:-.02em}.wm i{color:${C.aqua};font-style:inherit}
.mono{font-family:M;font-weight:500}
em{font-style:normal;color:${C.aqua}}
`;

// --- icon: the breakout wave. A lime drop of sea salt (the tab, the limit) with a wave curling
// through it; the crest shoots past the edge: "Sweat to the limit. Surge past it."
// The curl is cut out with a mask, so the background shows through on any colour.
let iconN = 0;
const ICON_PATH = {
  curl: "M4 70 C22 57 38 51 52 55 C65 59 67 75 56 77 C48 78 45 70 51 66.5",
  body: '<circle cx="46" cy="58" r="34"/><path d="M15 47 C25 19 60 7 97 4 C77 17 67 30 63 47 C51 36 32 36 15 47Z"/>',
};
const icon = (size, { stroke = C.aqua, bg = "none" } = {}) => {
  const id = "cut" + ++iconN;
  return `
<svg width="${size}" height="${size}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  ${bg !== "none" ? `<rect width="100" height="100" fill="${bg}"/>` : ""}
  <mask id="${id}"><rect width="100" height="100" fill="#fff"/>
    <path d="${ICON_PATH.curl}" fill="none" stroke="#000" stroke-width="7.5" stroke-linecap="round"/></mask>
  <g transform="translate(-3 1)" fill="${stroke}"><g mask="url(#${id})">${ICON_PATH.body}</g></g>
</svg>`;
};

const wordmark = (px, color = C.ink, dot = C.aqua) =>
  `<div class="wm" style="font-size:${px}px;color:${color}"><span class="l">${BRAND.light}</span>${BRAND.bold}<svg viewBox="0 0 40 60" style="height:.82em;width:.55em;margin-left:.1em;vertical-align:-.02em;overflow:visible"><path d="M0 60 C6 30 22 10 40 0 C30 14 24 30 20 60Z" fill="${dot}"/></svg></div>`;

// small line icons for highlight covers (stroke = lime)
const hi = {
  dose: `<circle cx="50" cy="50" r="26" fill="none" stroke="${C.aqua}" stroke-width="6"/><path d="M36 50h28" stroke="${C.aqua}" stroke-width="6" stroke-linecap="round"/>`,
  label: `<rect x="28" y="22" width="44" height="56" rx="4" fill="none" stroke="${C.aqua}" stroke-width="6"/><path d="M38 38h24M38 50h24M38 62h14" stroke="${C.aqua}" stroke-width="6" stroke-linecap="round"/>`,
  flavours: `<circle cx="34" cy="58" r="13" fill="none" stroke="${C.aqua}" stroke-width="6"/><circle cx="66" cy="58" r="13" fill="none" stroke="${C.aqua}" stroke-width="6"/><circle cx="50" cy="34" r="13" fill="none" stroke="${C.aqua}" stroke-width="6"/>`,
  faq: `<path d="M38 38a12 12 0 1 1 18 10c-4 2-6 5-6 9v3" fill="none" stroke="${C.aqua}" stroke-width="7" stroke-linecap="round"/><circle cx="50" cy="74" r="4.5" fill="${C.aqua}"/>`,
  waitlist: `<path d="M50 22l8 18 19 2-14 13 4 19-17-10-17 10 4-19-14-13 19-2z" fill="none" stroke="${C.aqua}" stroke-width="6" stroke-linejoin="round"/>`,
};

const assets = [
  // ---------- logos ----------
  { file: "logo-wordmark-dark.png", w: 1600, h: 500, html: `<div style="height:100%;display:grid;place-items:center">${wordmark(170)}</div>` },
  { file: "logo-wordmark-light.png", w: 1600, h: 500, bg: "#ffffff", html: `<div style="height:100%;display:grid;place-items:center">${wordmark(170, C.bg, "#0a9e86")}</div>` },
  { file: "logo-icon.png", w: 1024, h: 1024, html: `<div style="height:100%;display:grid;place-items:center">${icon(760)}</div>` },
  { file: "logo-lockup.png", w: 1600, h: 600, html: `<div style="height:100%;display:flex;align-items:center;justify-content:center;gap:60px">${icon(330)}<div>${wordmark(150)}<div class="mono" style="font-size:40px;color:${C.muted};margin-top:24px">${BRAND.line}</div></div></div>` },

  // ---------- profile pictures (one image works on all four platforms; key art stays inside the circle) ----------
  { file: "profile-icon.png", w: 1080, h: 1080, html: `<div class="glow" style="inset:60px"></div><div style="position:relative;height:100%;display:grid;place-items:center">${icon(620)}</div>` },
  { file: "profile-icon-aqua.png", w: 1080, h: 1080, bg: C.aqua, html: `<div style="height:100%;display:grid;place-items:center">${icon(620, { stroke: C.bg })}</div>` },

  // ---------- banners ----------
  // YouTube: 2560x1440, everything important inside the centre 1546x423 (shows on every device)
  { file: "banner-youtube-2560x1440.png", w: 2560, h: 1440, html: `
    <div class="glow" style="left:1580px;top:380px;width:900px;height:680px"></div>
    <div style="position:absolute;left:507px;top:508px;width:1546px;height:423px;display:flex;align-items:center;gap:56px">
      ${icon(300)}
      <div>${wordmark(150)}<div style="font:600 64px A;letter-spacing:-.02em;margin-top:20px">${BRAND.taglineHtml}</div></div>
    </div>` },
  // Facebook: 1640x624 upload (shows as 820x312 desktop; phones crop the sides, so content sits in the middle)
  { file: "banner-facebook-1640x624.png", w: 1640, h: 624, html: `
    <div class="glow" style="left:980px;top:40px;width:640px;height:560px"></div>
    <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:48px">
      ${icon(250)}
      <div>${wordmark(120)}<div style="font:600 50px A;letter-spacing:-.02em;margin-top:16px">${BRAND.taglineHtml}</div>
      <div class="mono" style="font-size:30px;color:${C.muted};margin-top:18px">Join the waitlist · 20% off at launch</div></div>
    </div>` },

  // ---------- Instagram feed posts 1080x1350 ----------
  { file: "post-01-hook-empty-water.png", w: 1080, h: 1350, html: `
    <div class="glow" style="left:520px;top:380px;width:700px;height:700px"></div>
    <div style="position:absolute;left:80px;top:80px">${wordmark(56)}</div>
    <div style="position:absolute;left:80px;right:80px;top:230px;font:600 104px/1.0 A;letter-spacing:-.04em">Your water is <em>empty.</em></div>
    <div style="position:absolute;left:80px;top:560px;font:500 230px/.8 M;color:${C.aqua};letter-spacing:-.05em">~1<span style="font-size:110px">mg</span></div>
    <div class="mono" style="position:absolute;left:80px;top:790px;font-size:36px;color:${C.muted};line-height:1.45">sodium in 500ml of filtered<br>or purified water</div>
    <div style="position:absolute;left:80px;right:80px;bottom:90px;display:flex;justify-content:space-between;align-items:end">
      <div style="font:600 44px/1.2 A">One tab fixes that.</div><div class="mono" style="font-size:30px;color:${C.muted}">${BRAND.handle}</div></div>` },
  { file: "post-02-how-it-works.png", w: 1080, h: 1350, html: `
    <div style="position:absolute;left:80px;top:80px">${wordmark(56)}</div>
    <div style="position:absolute;left:80px;right:80px;top:220px;font:600 110px/1.0 A;letter-spacing:-.04em"><em>Pop.</em> Drop.<br>Drink.</div>
    <div style="position:absolute;left:80px;right:80px;top:560px;display:grid;gap:22px">
      ${[["01", "Pop", "Push one tab through the foil."], ["02", "Drop", "Into 500ml of water. Swirl."], ["03", "Drink", "Tastes like good mineral water."]].map(([n, h, p]) => `
      <div style="border:2px solid ${C.line};padding:30px 34px;display:grid;grid-template-columns:90px 1fr;align-items:center;background:${C.bg2}">
        <div class="mono" style="color:${C.aqua};font-size:36px">${n}</div>
        <div><div style="font:600 52px A">${h}</div><div style="font:400 32px/1.35 A;color:#c9d3d3;margin-top:6px">${p}</div></div></div>`).join("")}
    </div>
    <div class="mono" style="position:absolute;left:80px;bottom:90px;font-size:30px;color:${C.muted}">${BRAND.handle}</div>` },
  { file: "post-03-ingredients.png", w: 1080, h: 1350, html: `
    <div style="position:absolute;left:80px;top:80px">${wordmark(56)}</div>
    <div class="mono" style="position:absolute;left:80px;top:210px;font-size:34px;color:${C.aqua}">Nothing to hide</div>
    <div style="position:absolute;left:80px;right:80px;top:270px;font:600 96px/1.0 A;letter-spacing:-.04em">Three ingredients. That's it.</div>
    <div style="position:absolute;left:80px;right:80px;top:540px">
      ${[["Sea salt", "250mg sodium"], ["Potassium citrate", "100mg potassium"], ["Magnesium citrate", "25mg magnesium"]].map(([a, b]) => `
      <div style="display:flex;justify-content:space-between;align-items:baseline;border-top:2px solid ${C.line};padding:30px 0">
        <div style="font:600 54px A">${a}</div><div class="mono" style="font-size:34px;color:${C.aqua}">${b}</div></div>`).join("")}
      <div style="border-top:2px solid ${C.line}"></div>
    </div>
    <div style="position:absolute;left:80px;right:80px;bottom:90px;display:flex;flex-wrap:wrap;gap:14px">
      ${["Sugar", "Sweeteners", "Colours", "Flavourings", "Caffeine"].map((x) => `<span class="mono" style="font-size:30px;border:2px solid #1d4352;padding:10px 18px;text-decoration:line-through;text-decoration-color:${C.red};text-decoration-thickness:3px;color:#c9d3d3">${x}</span>`).join("")}
    </div>` },
  { file: "post-04-waitlist.png", w: 1080, h: 1350, bg: C.flare, html: `
    <div style="position:absolute;left:80px;top:80px">${wordmark(56, C.bg, C.bg)}</div>
    <div style="position:absolute;left:80px;right:80px;top:250px;font:600 120px/.98 A;letter-spacing:-.045em;color:${C.bg}">Be first.<br>Pay less.</div>
    <div style="position:absolute;left:80px;top:590px;font:500 260px/.8 M;color:${C.bg};letter-spacing:-.06em">20%</div>
    <div class="mono" style="position:absolute;left:80px;top:830px;font-size:38px;color:#4a1a08">off at launch for founding members</div>
    <div style="position:absolute;left:80px;bottom:90px;background:${C.bg};color:${C.ink};font:600 48px A;padding:28px 40px">Join the waitlist · Link in bio</div>` },

  // ---------- story + video cover 1080x1920 ----------
  { file: "story-waitlist-1080x1920.png", w: 1080, h: 1920, html: `
    <div class="glow" style="left:90px;top:560px;width:900px;height:900px"></div>
    <div style="position:absolute;left:80px;top:220px">${wordmark(72)}</div>
    <div style="position:absolute;left:80px;right:80px;top:360px;font:600 112px/1.0 A;letter-spacing:-.04em">Electrolytes <em>without</em> the sugar.</div>
    <div style="position:absolute;left:0;right:0;top:820px;display:grid;place-items:center">${icon(460)}</div>
    <div style="position:absolute;left:80px;right:80px;bottom:330px;font:500 40px/1.4 M;color:#b8c6c8">250mg sodium · 0g sugar · 3 ingredients</div>
    <div style="position:absolute;left:80px;bottom:200px;background:${C.flare};color:${C.bg};font:600 52px A;padding:30px 44px">Join the waitlist: 20% off</div>` },
  { file: "video-cover-1080x1920.png", w: 1080, h: 1920, html: `
    <div class="glow" style="left:90px;top:520px;width:900px;height:900px"></div>
    <div style="position:absolute;left:80px;top:260px">${wordmark(72)}</div>
    <div style="position:absolute;left:80px;right:80px;top:420px;font:600 150px/.95 A;letter-spacing:-.05em">Your water is <em>empty.</em></div>
    <div style="position:absolute;left:0;right:0;top:900px;display:grid;place-items:center">${icon(520)}</div>` },

  // ---------- website: social share image + iPhone home-screen icon (written to public/img) ----------
  { file: "og-image.png", dir: path.join(ROOT, "public", "img"), w: 1200, h: 630, html: `
    <div class="glow" style="left:600px;top:60px;width:620px;height:560px"></div>
    <div style="position:absolute;left:72px;top:66px">${wordmark(46)}</div>
    <div style="position:absolute;left:72px;top:140px;width:560px;font:600 64px/1.02 A;letter-spacing:-.04em">Electrolytes that aren't sugar water.</div>
    <div style="position:absolute;left:72px;top:300px;font:500 170px/.8 M;color:${C.aqua};letter-spacing:-.05em;border-bottom:18px solid ${C.aqua};padding-bottom:14px">250</div>
    <div class="mono" style="position:absolute;left:72px;top:500px;font-size:24px;color:${C.muted}">mg sodium · 0g sugar · 1 tab = 500ml</div>
    <img src="data:image/svg+xml;base64,${fs.readFileSync(path.join(ROOT, "public", "img", "pack.svg")).toString("base64")}" style="position:absolute;left:600px;top:70px;width:580px">
    <div style="position:absolute;right:60px;bottom:40px;background:${C.flare};color:${C.bg};font:600 24px A;padding:16px 24px">Join the waitlist: 20% off</div>` },
  { file: "apple-touch-icon.png", dir: path.join(ROOT, "public", "img"), w: 180, h: 180, html: `<div style="height:100%;display:grid;place-items:center">${icon(150)}</div>` },

  // ---------- Instagram highlight covers (icon stays inside the centre circle) ----------
  ...Object.entries(hi).map(([k, g]) => ({
    file: `highlight-${k}.png`, w: 1080, h: 1920, html: `
      <div style="position:absolute;left:190px;top:610px;width:700px;height:700px;border-radius:50%;background:${C.bg2};display:grid;place-items:center">
        <svg width="380" height="380" viewBox="0 0 100 100">${g}</svg></div>`,
  })),
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const a of assets) {
    await p.setViewportSize({ width: a.w, height: a.h });
    await p.setContent(`<!doctype html><html><head><style>${css} body{width:${a.w}px;height:${a.h}px;${a.bg ? `background:${a.bg}` : ""}}</style></head><body>${a.html}</body></html>`);
    await p.evaluate(async () => {
      await Promise.all(["italic 900 40px A", "italic 300 40px A", "600 40px A", "500 40px M", "400 40px M"].map((f) => document.fonts.load(f)));
    });
    await p.screenshot({ path: path.join(a.dir || OUT, a.file) });
    console.log("wrote", a.file);
  }
  fs.writeFileSync(path.join(OUT, "logo-icon.svg"), icon(512).trim() + "\n");
  console.log("wrote logo-icon.svg");
  await b.close();
})();
