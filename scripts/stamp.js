// Adds ?v=<content hash> to CSS, JS and product media links in every HTML page so browsers always fetch fresh files after a deploy.
// Run after changing public/styles.css, public/app.js or public/hero3d.js:  npm run build
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const root = path.join(__dirname, "..", "public");
const assets = ["styles.css", "app.js", "product.js", "contact.js", "hero3d.js"];
const hash = (f) => crypto.createHash("sha1").update(fs.readFileSync(path.join(root, f))).digest("hex").slice(0, 10);
const versions = Object.fromEntries(assets.map((a) => [a, hash(a)]));
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : e.name.endsWith(".html") ? [path.join(d, e.name)] : []);
for (const file of walk(root)) {
  let html = fs.readFileSync(file, "utf8"), before = html;
  for (const a of assets) html = html.replace(new RegExp(`(["'])/${a.replace(".", "\\.")}(\\?v=[\\w]+)?(["'])`, "g"), `$1/${a}?v=${versions[a]}$3`);
  // Product photos and videos, including inside srcset
  html = html.replace(/\/(img\/product\/[\w-]+\.(?:webp|mp4))(\?v=\w+)?/g, (_, f) => `/${f}?v=${hash(f)}`);
  if (html !== before) { fs.writeFileSync(file, html); console.log("stamped", path.relative(root, file)); }
}
console.log(versions);
