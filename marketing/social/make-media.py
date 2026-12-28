"""Makes the upload-ready files for two-week-plan.md in marketing/social/media/.
Instagram doesn't take WebP, so site photos become JPG. The square dose film gets a 9:16 frame with a headline.
Usage: python3 marketing/social/make-media.py   (needs Pillow, fonttools, brotli and ffmpeg)"""
import os, shutil, subprocess, tempfile
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
at = lambda *p: os.path.join(ROOT, *p)
OUT = at("marketing", "social", "media")
os.makedirs(OUT, exist_ok=True)

for src, dst in [("03-inside", "02b-in-every-tab"), ("pack-minerals", "02c-pack-minerals"),
                 ("pack-gym-bag", "04-gym-bag"), ("pack-in-hand", "08-in-hand")]:
    im = Image.open(at("public/img/product", src + ".webp")).convert("RGB").resize((1080, 1080), Image.LANCZOS)
    if dst.startswith("02"):   # carousel slides must share one shape (4:5) or Instagram crops the sides off
        page = Image.new("RGB", (1080, 1350), "#06202b"); page.paste(im, (0, 135)); im = page
    im.save(f"{OUT}/{dst}.jpg", quality=93)
for src, dst in [("post-03-ingredients", "02a-three-ingredients"), ("post-01-hook-empty-water", "06-empty-water"), ("post-04-waitlist", "10-waitlist")]:
    Image.open(at("marketing/brand", src + ".png")).convert("RGB").save(f"{OUT}/{dst}.jpg", quality=95)
shutil.copy(at("marketing/videos/seasurge-9x16-pocket-sized.mp4"), f"{OUT}/01-pocket.mp4")

with tempfile.TemporaryDirectory() as tmp:
    font = TTFont(at("public/fonts/archivo.woff2")); font.flavor = None; font.save(f"{tmp}/a.ttf")
    def face(size, weight):
        f = ImageFont.truetype(f"{tmp}/a.ttf", size)
        axes = [a["name"] for a in f.get_variation_axes()]
        f.set_variation_by_axes([weight if b"eight" in n else (100 if b"idth" in n else 0) for n in axes])
        return f
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((540, 300), "One tab. One bottle.", font=face(96, 700), fill="#f4f1ea", anchor="mm")
    d.text((540, 410), "Done.", font=face(96, 700), fill="#3df5d0", anchor="mm")
    d.text((540, 1500), "0g sugar. Launching 2027.", font=face(50, 500), fill="#f4f1ea", anchor="mm")
    d.text((540, 1572), "Dissolve sped up", font=face(32, 400), fill="#8aa3ab", anchor="mm")
    im.save(f"{tmp}/t.png")
    # fade the square clip's edges into the page colour so no box shows
    m = Image.new("L", (1080, 1080), 255); p = m.load()
    for y in range(1080):
        v = min(255, min(y, 1079 - y) * 255 // 90)
        for x in range(1080): p[x, y] = v
    m.save(f"{tmp}/m.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-stream_loop", "1", "-i", at("public/img/product/dose-film.mp4"), "-loop", "1", "-i", f"{tmp}/m.png", "-loop", "1", "-i", f"{tmp}/t.png",
                    "-filter_complex", "color=0x06202b:s=1080x1920:r=24[bg];[1]format=gray[m];[0]scale=1080:1080:flags=lanczos,format=rgba[v];[v][m]alphamerge[a];[bg][a]overlay=0:420:shortest=1[b];[b][2]overlay=0:0:shortest=1,format=yuv420p",
                    "-t", "13.9", "-c:v", "libx264", "-crf", "19", "-preset", "fast", "-an", "-movflags", "+faststart", f"{OUT}/03-pop-drop-drink.mp4"], check=True)
print("\n".join(sorted(os.listdir(OUT))))
