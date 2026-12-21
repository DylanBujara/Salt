// Renders sunny 3D reference images of the SeaSurge pack for AI video tools.
// Usage: node scripts/pack-reference.js   -> marketing/videos/relay/reference/*.png
const { chromium } = require("playwright");
const { buildSync } = require("esbuild");
const fs = require("fs"), path = require("path"), os = require("os");
const root = path.resolve(__dirname, "..");
const outDir = path.join(root, "marketing/videos/relay/reference");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "packref-"));
buildSync({ entryPoints: [path.join(root, "client/packref3d.js")], bundle: true, format: "iife", outfile: path.join(tmp, "packref.js"), logLevel: "error" });
const font = f => "file://" + path.join(root, "public/fonts", f);
const html = (bg) => `<!DOCTYPE html><html><head><style>
@font-face{font-family:"Archivo";font-style:normal;font-weight:100 900;src:url(${font("archivo.woff2")})}
@font-face{font-family:"Archivo";font-style:italic;font-weight:100 900;src:url(${font("archivo-italic.woff2")})}
@font-face{font-family:"IBM Plex Mono";font-weight:500;src:url(${font("plexmono-500.woff2")})}
@font-face{font-family:"IBM Plex Mono";font-weight:600;src:url(${font("plexmono-600.woff2")})}
html,body{margin:0;width:1600px;height:1200px;overflow:hidden;background:${bg ? "transparent" : ""}}
#bg{position:absolute;inset:0;${bg ? "display:none" : ""};
 background:
  radial-gradient(circle at 18% 8%, rgba(255,248,214,.95) 0 6%, rgba(255,226,150,.55) 14%, rgba(255,226,150,0) 34%),
  linear-gradient(180deg,#7cc9f5 0%,#bfe6fb 38%,#ffe9c4 64%,#ffd39a 100%)}
.b{position:absolute;border-radius:50%;filter:blur(6px)}
canvas{position:absolute;inset:0;width:1600px;height:1200px}
</style></head><body><div id="bg">
<div class="b" style="left:1180px;top:120px;width:170px;height:170px;background:rgba(255,255,255,.35)"></div>
<div class="b" style="left:1350px;top:300px;width:90px;height:90px;background:rgba(255,240,200,.5)"></div>
<div class="b" style="left:120px;top:420px;width:120px;height:120px;background:rgba(255,255,255,.28)"></div>
<div class="b" style="left:1420px;top:60px;width:60px;height:60px;background:rgba(61,245,208,.35)"></div>
<div class="b" style="left:300px;top:150px;width:70px;height:70px;background:rgba(255,106,61,.22)"></div>
</div><canvas id="c" width="1600" height="1200"></canvas>
<script src="file://${path.join(tmp, "packref.js")}"></script></body></html>`;
(async () => {
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const page = await browser.newPage({ viewport: { width: 1600, height: 1200 } });
  for (const [name, open, transparent] of [["pack-closed", false, false], ["pack-open", true, false], ["pack-closed-cutout", false, true], ["pack-open-cutout", true, true]]) {
    const file = path.join(tmp, name + ".html");
    fs.writeFileSync(file, html(transparent));
    await page.goto("file://" + file);
    await page.evaluate(async () => { await Promise.all([...document.fonts].map(f => f.load())); await document.fonts.ready; });
    await page.evaluate(([open, transparent]) => renderPack(document.getElementById("c"), { open, transparent }), [open, transparent]);
    await page.screenshot({ path: path.join(outDir, name + ".png"), omitBackground: transparent });
  }
  await browser.close();
  fs.rmSync(tmp, { recursive: true });
  console.log("done");
})();
