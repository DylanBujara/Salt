#!/bin/bash
# frames -> website loop and still. Usage: bash encode.sh FRAMES_DIR
set -e
D="$(cd "$1" && pwd)"; O="$(cd "$(dirname "$0")/../.." && pwd)/public/img/product"; L="$D/list.txt"; : > "$L"
for f in $(seq 1 167); do p=$(printf "%s/f%04d.png" "$D" $f); [ -f "$p" ] || continue; n=1; [ $f -ge 62 ] && [ $f -le 122 ] && n=3; echo "file '$p'" >> "$L"; echo "duration $(python3 -c "print($n/24)")" >> "$L"; done
ffmpeg -loglevel error -y -f concat -safe 0 -i "$L" -vf "framerate=fps=24:interp_start=0:interp_end=255:scene=100,scale=720:720:flags=lanczos,format=yuv420p" -an -c:v libx264 -preset slow -crf 21 -movflags +faststart "$O/dose-film.mp4"
ffmpeg -loglevel error -y -i "$D/f0026.png" -vf scale=720:720:flags=lanczos -quality 84 "$O/dose-film.webp"
