// Renders the product-page gallery stills (square, 1200px) to public/img/product/*.webp.
// Usage: node scripts/product-images.js   (needs Playwright, esbuild and Pillow)
const { chromium } = require("playwright");
const { buildSync } = require("esbuild");
const { execFileSync } = require("child_process");
const fs = require("fs"), path = require("path"), os = require("os");
const root = path.resolve(__dirname, ".."), pub = path.join(root, "public");
const out = path.join(pub, "img/product");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "product-"));
fs.mkdirSync(out, { recursive: true });
buildSync({ entryPoints: [path.join(root, "client/packref3d.js")], bundle: true, format: "iife", outfile: path.join(tmp, "pack.js"), logLevel: "error" });
const f = (n) => "file://" + path.join(pub, "fonts", n);
const home = fs.readFileSync(path.join(pub, "index.html"), "utf8");
const svg = (cls) => home.match(new RegExp(`<svg class="${cls}"[\\s\\S]*?</svg>`))[0];
const css = `@font-face{font-family:Archivo;font-weight:100 900;src:url(${f("archivo.woff2")})}
@font-face{font-family:Archivo;font-style:italic;font-weight:100 900;src:url(${f("archivo-italic.woff2")})}
@font-face{font-family:"IBM Plex Mono";font-weight:500;src:url(${f("plexmono-500.woff2")})}
@font-face{font-family:"IBM Plex Mono";font-weight:600;src:url(${f("plexmono-600.woff2")})}
*{box-sizing:border-box}body{margin:0;width:1200px;height:1200px;overflow:hidden;color:#f4f1ea;font-family:Archivo;
background:radial-gradient(circle at 50% 46%,#1a6470 0,#0d3a47 38%,#06202b 78%)}
h2{font-size:84px;line-height:1;letter-spacing:-.03em;margin:0}.m{font-family:"IBM Plex Mono";font-weight:500}`;
const pack = `<canvas id="c" width="1200" height="1200"></canvas><script src="file://${path.join(tmp, "pack.js")}"></script>`;
const row = (n, u, name, c) => `<div style="display:flex;align-items:baseline;border-top:2px solid #24505f;padding:34px 0"><b class="m" style="font-size:128px;line-height:1;letter-spacing:-.05em;color:${c};width:440px">${n}<span style="font-size:52px">${u}</span></b><span style="font-size:60px;font-weight:600">${name}</span></div>`;
const slides = {
  "01-pack": { html: pack, pack: { open: false, transparent: true, fov: 27 } },
  "02-tray": { html: pack, pack: { open: true, transparent: true, fov: 42 } },
  "03-inside": { html: `<div style="padding:84px"><h2 style="margin-bottom:56px">In every tab</h2>${row(250, "mg", "Sodium", "#3df5d0")}${row(100, "mg", "Potassium", "#3df5d0")}${row(25, "mg", "Magnesium", "#3df5d0")}${row(0, "g", "Sugar", "#ff6a3d")}</div>` },
  "04-carry": { html: `<div style="padding:84px 60px 0"><h2 style="margin:0 24px 70px">Phone. Wallet.<br>Keys. SeaSurge.</h2><style>.fig-labels{display:none}svg{width:1080px;height:auto}</style>${svg("carry-flatlay")}</div>` },
};
(async () => {
  const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  await Promise.all(Object.entries(slides).map(async ([name, s]) => {
    const file = path.join(tmp, name + ".html"), png = path.join(tmp, name + ".png");
    fs.writeFileSync(file, `<!DOCTYPE html><meta charset="utf-8"><style>${css}</style><body>${s.html}`);
    const p = await b.newPage({ viewport: { width: 1200, height: 1200 } });
    await p.goto("file://" + file);
    await p.evaluate(async () => { await Promise.all([...document.fonts].map((x) => x.load())); });
    if (s.pack) await p.evaluate((o) => renderPack(document.getElementById("c"), o), s.pack);
    await p.screenshot({ path: png });
    execFileSync("python3", ["-c", "import sys;from PIL import Image;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2],quality=86,method=6)", png, path.join(out, name + ".webp")]);
  }));
  await b.close();
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(fs.readdirSync(out).join(" "));
})();
