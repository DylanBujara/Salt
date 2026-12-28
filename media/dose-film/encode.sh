#!/bin/bash
# frames -> website loop and still. Usage: bash encode.sh FRAMES_DIR
# Missing frames (only where the camera is still) are blended from their neighbours; all others are used untouched.
set -e
D="$(cd "$1" && pwd)"; O="$(cd "$(dirname "$0")/../.." && pwd)/public/img/product"; T="$(mktemp -d)"
python3 - "$D" "$T" <<'P'
import sys, os
from PIL import Image
d, t = sys.argv[1:]; have = sorted(int(f[1:5]) for f in os.listdir(d) if f.endswith(".png")); im = lambda n: Image.open(f"{d}/f{n:04d}.png").convert("RGB")
for n in range(1, have[-1]+1):
    a = max(h for h in have if h <= n); b = min(h for h in have if h >= n)
    (im(n) if a == b else Image.blend(im(a), im(b), (n-a)/(b-a))).save(f"{t}/{n:04d}.png")
P
ffmpeg -loglevel error -y -framerate 24 -i "$T/%04d.png" -vf "scale=720:720:flags=lanczos,format=yuv420p" -an -c:v libx264 -preset slow -crf 21 -movflags +faststart "$O/dose-film.mp4"
ffmpeg -loglevel error -y -i "$D/f0026.png" -vf scale=720:720:flags=lanczos -quality 84 "$O/dose-film.webp"
rm -r "$T"
