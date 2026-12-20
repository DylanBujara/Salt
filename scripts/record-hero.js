// Records the 3D hero animation to media/salt-hero-1080.mp4 (needs ffmpeg + the dev server running).
//   npm run dev        (in another terminal)
//   node scripts/record-hero.js
const { chromium } = require("playwright");
const { execFileSync } = require("child_process");
const fs = require("fs"), os = require("os"), path = require("path");

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "salt-hero-"));
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 2 });
  await p.goto("http://localhost:8787/?capture=1", { waitUntil: "networkidle" });
  await p.waitForFunction(() => window.__hero3d, null, { timeout: 30000 });
  const el = p.locator("[data-hero3d]");
  const FPS = 30, N = 12 * FPS;
  for (let i = 0; i < N; i++) {
    await p.evaluate((t) => window.__hero3d.renderAt(t), i / FPS);
    await el.screenshot({ path: path.join(dir, String(i).padStart(4, "0") + ".png") });
  }
  await b.close();
  fs.mkdirSync("media", { recursive: true });
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(dir, "%04d.png"),
    "-vf", "scale=1080:1080:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
    "-movflags", "+faststart", "media/salt-hero-1080.mp4"], { stdio: "inherit" });
  fs.rmSync(dir, { recursive: true, force: true });
  console.log("Wrote media/salt-hero-1080.mp4");
})();
