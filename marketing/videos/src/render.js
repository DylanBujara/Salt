// Renders pocket.html (or another page given as argv[2]) to a 1080x1920 30fps MP4.
// Usage: node marketing/videos/src/render.js [page.html] [out.mp4] [--stills t1,t2,...]
const { chromium } = require("playwright");
const { execFileSync } = require("child_process");
const fs = require("fs"), path = require("path"), os = require("os");
const page_ = path.resolve(process.argv[2] || path.join(__dirname, "pocket.html"));
const out = path.resolve(process.argv[3] || path.join(__dirname, "..", "seasurge-9x16-pocket-sized.mp4"));
const stillsArg = process.argv.indexOf("--stills");
const FPS = 30;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto("file://" + page_);
  await page.evaluate(() => document.fonts.ready);
  const svg = await page.$("svg");
  if (stillsArg > 0) {
    for (const t of process.argv[stillsArg + 1].split(",").map(Number)) {
      await page.evaluate(t => render(t), t);
      await svg.screenshot({ path: path.join(path.dirname(out), `still-${t}.png`) });
    }
    await browser.close(); return;
  }
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "frames-"));
  const total = Math.round((await page.evaluate(() => DURATION)) * FPS);
  const WORKERS = 4;   // render frames on several pages at once
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const p = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    await p.goto("file://" + page_);
    await p.evaluate(() => document.fonts.ready);
    const el = await p.$("svg");
    for (let i = w; i < total; i += WORKERS) {
      await p.evaluate(t => render(t), i / FPS);
      await el.screenshot({ path: path.join(dir, String(i).padStart(4, "0") + ".png") });
    }
  }));
  await browser.close();
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(dir, "%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", out]);
  fs.rmSync(dir, { recursive: true });
  console.log("wrote", out, total, "frames");
})();
