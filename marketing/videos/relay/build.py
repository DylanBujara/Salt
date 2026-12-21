#!/usr/bin/env python3
"""Assemble the looping 9:16 "Pass the Pack" short from generated clips.

Folder layout (default: this folder):
  clips/shot01.mp4 ... clips/shot19.mp4   required, in shot order
  music.mp3                               optional
  captions.txt                            optional, "<shot> <caption>" per line;
                                          defaults to the captions in README.md

Usage:
  python3 marketing/videos/relay/build.py [folder] [--bpm 120] [--out final.mp4]

Writes final.mp4 (with music, if given), final-nomusic.mp4, captions.ass,
contact-sheet.png and prints a QC report.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
README = HERE / "README.md"
LOGO = ROOT / "marketing/brand/logo-icon.png"
FONTS = HERE / "fonts"
W, H, FPS = 1080, 1920, 30
HANDOFFS = {1, 4, 7, 10, 13, 16, 19}
RAMP_FRAMES, RAMP_SPEED = 4, 2.0   # 4 output frames at 2x into and out of each handoff
MIN_SPEED = 0.8


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
             "-of", "json", str(path)])
    j = json.loads(r.stdout)
    return float(j["format"]["duration"]), any(s["codec_type"] == "audio" for s in j["streams"])


def shot_list():
    """Shot number -> (start, end) and default captions, parsed from the README table."""
    times, caps = {}, {}
    for line in README.read_text().splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*([\d.]+)[–-]([\d.]+)\s*\|", line)
        if not m:
            continue
        n = int(m.group(1)); times[n] = (float(m.group(2)), float(m.group(3)))
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 6:
            found = re.findall(r"`([^`]+)`", cells[5])
            if found:
                caps[n] = found
    if len(times) != 19:
        sys.exit(f"README shot list: expected 19 rows, found {len(times)}")
    return times, caps


def read_captions(folder, defaults):
    f = folder / "captions.txt"
    if not f.exists():
        return defaults
    caps = {}
    for line in f.read_text().splitlines():
        m = re.match(r"\s*(?:shot)?0*(\d+)[\s:,.|-]+(.+)", line, re.I)
        if m:
            caps.setdefault(int(m.group(1)), []).append(m.group(2).strip())
    return caps


# ---------- 2. trim / retime one clip ----------
LAST_SHOT = 19


def plan_clip(n, src_dur, target):
    """Returns (segments, note). Each segment: (src_start, src_len, speed).
    The last shot keeps the END of its clip (its final frame is the loop seam); the rest keep the start."""
    segs, note = _plan(n, src_dur, target)
    if n == LAST_SHOT:
        used = sum(ln for _, ln, _ in segs)
        off = max(0.0, src_dur - used)
        segs = [(ss + off, ln, sp) for ss, ln, sp in segs]
        if off:
            note += f", kept last {used:.2f}s"
    return segs, note


def _plan(n, src_dur, target):
    ramp_out = RAMP_FRAMES / FPS              # output seconds per ramp
    ramp_src = ramp_out * RAMP_SPEED          # source seconds per ramp
    if n in HANDOFFS:
        need = target - 2 * ramp_out + 2 * ramp_src
        if src_dur >= need:
            mid = target - 2 * ramp_out
            return [(0, ramp_src, RAMP_SPEED), (ramp_src, mid, 1.0), (ramp_src + mid, ramp_src, RAMP_SPEED)], "ramped"
    if src_dur >= target:
        return [(0, target, 1.0)], "trimmed" if src_dur > target + 0.02 else "exact"
    speed = max(MIN_SPEED, src_dur / target)
    note = f"slowed to {speed:.2f}x"
    if src_dur / speed < target - 0.02:
        note += f", last frame held {target - src_dur / speed:.2f}s"
    return [(0, src_dur, speed)], note


def atempo_chain(speed):
    parts, s = [], speed
    while s > 2.0:
        parts.append("atempo=2.0"); s /= 2.0
    while s < 0.5:
        parts.append("atempo=0.5"); s /= 0.5
    parts.append(f"atempo={s:.5f}")
    return ",".join(parts)


def render_clip(src, has_audio, segments, target, out):
    vf, af, vlabels, alabels = [], [], [], []
    for i, (ss, ln, sp) in enumerate(segments):
        vf.append(f"[0:v]trim=start={ss:.4f}:duration={ln:.4f},setpts=(PTS-STARTPTS)/{sp},"
                  f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v{i}]")
        vlabels.append(f"[v{i}]")
        if has_audio:
            af.append(f"[0:a]atrim=start={ss:.4f}:duration={ln:.4f},asetpts=PTS-STARTPTS,{atempo_chain(sp)}[a{i}]")
            alabels.append(f"[a{i}]")
    graph = vf + af
    k = len(segments)
    graph.append(f"{''.join(vlabels)}concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration=5,"
                 f"trim=duration={target:.4f},format=yuv420p[v]")
    if has_audio:
        graph.append(f"{''.join(alabels)}concat=n={k}:v=0:a=1,apad,atrim=duration={target:.4f},"
                     f"aresample=48000,aformat=channel_layouts=stereo[a]")
        amap = ["-map", "[a]"]
        inputs = ["-i", str(src)]
    else:
        inputs = ["-i", str(src), "-f", "lavfi", "-t", f"{target:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = ["-map", "1:a"]
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph),
         "-map", "[v]", *amap, "-t", f"{target:.4f}", "-r", str(FPS),
         "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-c:a", "pcm_s16le", str(out)])


# ---------- 3. captions ----------
def ass_time(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def write_ass(caps, times, path):
    from PIL import ImageFont
    font_file = FONTS / "Nunito-Black.ttf"
    size, y = 84, round(H * 0.22)
    font = ImageFont.truetype(str(font_file), size)
    asc, desc = font.getmetrics()
    ass_scale = size / (asc + desc)          # libass sizes a font by its full line height, PIL by its em
    pop = r"\fscx100\fscy100\t(0,50,\fscx110\fscy110)\t(50,100,\fscx100\fscy100)"
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        # #f4f1ea text, soft dark shadow so it reads on bright sunny footage
        f"Style: Cap,Nunito Black,{size},&H00EAF1F4,&H00EAF1F4,&H002B2006,&H8C2B2006,0,0,0,0,100,100,1,0,1,0,3,2,40,40,0,1",
        "Style: Bar,Nunito Black,10,&H00D0F53D,&H00D0F53D,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    placed = []
    for n in sorted(caps):
        if n not in times:
            continue
        t0 = times[n][0]
        for i, text in enumerate(caps[n]):
            text = re.sub(r"[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F]", "", text).strip()   # libass draws no colour emoji
            if not text:
                continue
            start, end = t0 + i * 1.0, t0 + i * 1.0 + 1.0
            text_w = font.getlength(text) * ass_scale + max(0, len(text) - 1) * 1
            bar_w = round(text_w)
            lines.append(f"Dialogue: 1,{ass_time(start)},{ass_time(end)},Cap,,0,0,0,,{{\\an2\\pos({W // 2},{y}){pop}}}{text}")
            lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Bar,,0,0,0,,"
                         f"{{\\an8\\pos({W // 2},{y + 16}){pop}\\p1}}m 0 0 l {bar_w} 0 {bar_w} 6 0 6{{\\p0}}")
            placed.append((start, end, text))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return placed


# ---------- 5. music ----------
def loudnorm_filter(src, pre=""):
    """Measure src (after the optional `pre` filter chain) and return a linear -14 LUFS loudnorm filter."""
    chain = (pre + "," if pre else "") + "loudnorm=I=-14:TP=-1:LRA=11:print_format=json"
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", chain, "-vn", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    return (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
            f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")


def estimate_bpm_and_downbeat(music):
    import numpy as np
    sr = 22050
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(music), "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    hop = 64
    frames = len(x) // hop
    env = np.sqrt(np.add.reduceat(x[: frames * hop] ** 2, np.arange(0, frames * hop, hop)) / hop)
    onset = np.maximum(0, np.diff(np.log1p(env * 100)))
    onset -= onset.mean()
    ac = np.correlate(onset, onset, "full")[len(onset) - 1:]
    fps = sr / hop
    bpm_of = lambda lag: 60 * fps / lag
    lo, hi = int(60 * fps / 180), int(60 * fps / 70)
    i = lo + int(np.argmax(ac[lo:hi]))
    # parabolic interpolation for a sub-frame lag
    y0, y1, y2 = ac[i - 1], ac[i], ac[i + 1]
    lag = i + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-12)
    bpm = bpm_of(lag)
    # first beat: strongest onset phase
    beat = i
    phase_scores = [onset[p::beat][:64].sum() for p in range(beat)]
    first_beat = int(np.argmax(phase_scores)) / fps
    return bpm, first_beat


def build_music(music, length, bpm, out):
    est_bpm, start = estimate_bpm_and_downbeat(music)
    bpm = bpm or est_bpm
    bar = 4 * 60 / bpm
    bars = max(1, round(length / bar))
    stretch = (bars * bar) / length            # >1 speeds music up so N bars fit exactly
    note = f"{bpm:.1f} BPM, {bars} bars from {start:.2f}s, tempo x{stretch:.3f}"
    if not 0.94 <= stretch <= 1.06:
        note += " (WARNING: >6% stretch; pick a track nearer the video length or pass --bpm)"
    src_len = bars * bar
    # measure, then normalise to -14 LUFS
    filt = f"atrim=start={start:.4f}:duration={src_len:.4f},asetpts=PTS-STARTPTS,{atempo_chain(stretch)}"
    ln = loudnorm_filter(music, filt)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(music), "-af",
         f"{filt},{ln},aresample=48000,apad,atrim=duration={length:.4f}", "-ac", "2", "-c:a", "pcm_s16le", str(out)])
    return note


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", default=str(HERE))
    ap.add_argument("--bpm", type=float, default=None, help="music tempo; estimated if omitted")
    ap.add_argument("--out", default="final.mp4")
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    times, default_caps = shot_list()
    clips = {n: folder / "clips" / f"shot{n:02d}.mp4" for n in times}
    missing = [p.name for p in clips.values() if not p.exists()]
    if missing:
        sys.exit(f"missing clips in {folder / 'clips'}: {', '.join(missing)}")

    # 1. durations
    print("1. Clip durations")
    print(f"   {'shot':<5}{'source':>8}{'target':>8}  plan")
    info, plans = {}, {}
    for n, p in clips.items():
        d, has_a = probe(p)
        target = round(times[n][1] - times[n][0], 3)
        segs, note = plan_clip(n, d, target)
        info[n], plans[n] = (d, has_a, target), segs
        print(f"   {n:02d}   {d:7.2f}s {target:6.2f}s  {note}{'' if has_a else ', no audio'}")
    total = sum(v[2] for v in info.values())

    tmp = Path(tempfile.mkdtemp(prefix="relay-"))
    try:
        # 2. retime + normalise each clip, then join with hard cuts
        parts = []
        for n in sorted(clips):
            out = tmp / f"s{n:02d}.mov"
            render_clip(clips[n], info[n][1], plans[n], info[n][2], out)
            parts.append(out)
        (tmp / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        body = tmp / "body.mov"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
             "-c", "copy", str(body)])

        # 3. captions
        caps = read_captions(folder, default_caps)
        ass = folder / "captions.ass"
        placed = write_ass(caps, times, ass)

        # 4. captions + logo
        esc = lambda p: str(p).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
        vgraph = (f"[1:v]scale=90:-1,format=rgba,colorchannelmixer=aa=0.7[logo];"
                  f"[0:v]ass='{esc(ass)}':fontsdir='{esc(FONTS)}'[c];[c][logo]overlay=48:48,format=yuv420p[v]")
        enc = ["-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
        nomusic = folder / Path(a.out).with_name(Path(a.out).stem + "-nomusic.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(body), "-i", str(LOGO), "-filter_complex", vgraph,
             "-map", "[v]", "-map", "0:a", *enc, str(nomusic)])

        # 5. music
        final = folder / a.out
        music = folder / "music.mp3"
        mnote = "no music.mp3: final.mp4 is the no-music cut"
        if music.exists():
            mtrack = tmp / "music.wav"
            mnote = build_music(music, total, a.bpm, mtrack)
            # clip ambience 10 dB under the -14 LUFS music, then the mix re-levelled to -14 LUFS
            mix = tmp / "mix.wav"
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(nomusic), "-i", str(mtrack), "-filter_complex",
                 "[0:a]volume=-10dB[amb];[1:a][amb]amix=inputs=2:normalize=0:duration=first[a]",
                 "-map", "[a]", "-c:a", "pcm_s16le", str(mix)])
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(nomusic), "-i", str(mix), "-af",
                 loudnorm_filter(mix) + ",aresample=48000", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)])
        else:
            shutil.copy(nomusic, final)

        # 7. QC
        qc(final, folder, total, placed, mnote, body)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def qc(final, folder, total, placed, mnote, body):
    print("\n7. QC")
    d, _ = probe(final)
    v = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate", "-of", "json", str(final)]).stdout)["streams"][0]
    print(f"   output: {final.name} {v['width']}x{v['height']} @ {v['r_frame_rate']} fps, {d:.2f}s (plan {total:.2f}s)")
    print(f"   music: {mnote}")
    sheet = folder / "contact-sheet.png"
    cols = 8
    rows = -(-int(d) // cols)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final), "-vf",
         f"fps=1,scale=270:-1,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.5,"
         f"tile={cols}x{rows}", "-frames:v", "1", str(sheet)])
    print(f"   contact sheet: {sheet}")
    # last frame vs first frame, on the footage before captions/logo
    tmp = Path(tempfile.mkdtemp())
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(body), "-frames:v", "1", str(tmp / "first.png")])
    run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.2", "-i", str(body), "-update", "1", str(tmp / "last.png")])
    s = subprocess.run(["ffmpeg", "-i", str(tmp / "first.png"), "-i", str(tmp / "last.png"), "-lavfi", "ssim", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.search(r"All:([\d.]+)", s)
    ssim = float(m.group(1)) if m else 0
    print(f"   loop seam (first vs last frame SSIM): {ssim:.3f} -> {'OK' if ssim >= 0.85 else 'CHECK: shot 19 must end on shot 01 first frame'}")
    # black frames
    b = subprocess.run(["ffmpeg", "-i", str(final), "-vf", "blackdetect=d=0.03:pic_th=0.95", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", b)
    print("   black frames: " + ("none" if not blacks else ", ".join(f"{float(x):.2f}-{float(y):.2f}s" for x, y in blacks)))
    print(f"   captions: {len(placed)} placed in the upper third (y=22%); check the contact sheet that none cover a face or the pack:")
    for s0, e0, t in placed:
        print(f"     {s0:5.2f}-{e0:5.2f}s  {t}")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
