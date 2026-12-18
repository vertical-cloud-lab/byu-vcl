"""The v2 fallback cut (issue 577): every frame of shots_v2.json at 1920 x 1080, 30 fps, from graphics_v2.compose
(the 2D shots, or a PyVista lab frame with its overlay), then H.264 with narration_v2.wav (AAC) and the subtitles
(narration_v2.srt, soft). Also a 9-frame contact sheet.

    python3 compose_v2.py --lab /tmp/v2/lab --frames /tmp/v2/frames --out /tmp/v2/fallback_v2.mp4 [--jobs 4]

The lab frames come from the scene server (../video-dec18/animatic.py serve, with program_v2.ProgramV2 loaded):
``render`` from 75.5 to 115.3 s and from 120.5 to 170.5 s at 30 fps, files lab_<frame>.png.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FPS = 30
SHOTS = json.loads((HERE / "shots_v2.json").read_text())
TOTAL = SHOTS["shots"][-1]["end"]
N = int(round(TOTAL * FPS))
SHEET_T = [5.0, 17.0, 29.0, 40.0, 70.9, 89.0, 104.0, 140.0, 161.0]     # one per part, roughly


def _one(args):
    n, lab, frames = args
    import graphics_v2 as G
    p = Path(frames) / f"f_{n:05d}.jpg"
    if p.exists():
        return n, 0.0
    t0 = time.time()
    t = n / FPS
    im = G.compose(t, Path(lab) / f"lab_{n:05d}.png")
    im.save(p, quality=94, subsampling=0)
    return n, time.time() - t0


def missing_lab(lab):
    import graphics_v2 as G
    out = []
    for n in range(N):
        t = n / FPS
        if not G.is_graphic(t) and not (Path(lab) / f"lab_{n:05d}.png").exists():
            out.append(n)
    return out


def contact_sheet(frames, out, times=SHEET_T):
    """Nine frames, 3 x 3, each with its time and shot in a strip below it, so no label covers the picture."""
    from PIL import Image, ImageDraw, ImageFont
    w, h, strip = 640, 360, 40
    sheet = Image.new("RGB", (3 * w, 3 * (h + strip)), (0, 0, 0))
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/lato/Lato-Bold.ttf", 26)
    except OSError:
        f = None
    shots = json.loads((HERE / "shots_v2.json").read_text())["shots"]
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        n = int(round(t * FPS))
        im = Image.open(Path(frames) / f"f_{n:05d}.jpg").convert("RGB").resize((w, h), Image.LANCZOS)
        x, y = (i % 3) * w, (i // 3) * (h + strip)
        sheet.paste(im, (x, y))
        sid = next((s["id"] for s in shots if s["start"] <= t < s["end"]), "")
        d.text((x + 10, y + h + 6), f"{int(t // 60)}:{t % 60:04.1f}   {sid}", fill=(235, 235, 235), font=f)
    sheet.save(out, quality=90)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", default="/tmp/v2/lab")
    ap.add_argument("--frames", default="/tmp/v2/frames")
    ap.add_argument("--out", default="/tmp/v2/fallback_v2.mp4")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--sheet", default=str(HERE / "contact_sheet_v2.jpg"))
    a = ap.parse_args()
    miss = missing_lab(a.lab)
    if miss:
        print(f"{len(miss)} lab frames missing, e.g. {miss[:5]}; they would be drawn as a blank frame", flush=True)
        sys.exit(2)
    Path(a.frames).mkdir(parents=True, exist_ok=True)
    tt = time.time()
    with Pool(a.jobs) as pool:
        done = 0
        for n, dt in pool.imap_unordered(_one, [(n, a.lab, a.frames) for n in range(N)], chunksize=8):
            done += 1
            if done % 500 == 0:
                print(f"{done}/{N} frames, {time.time() - tt:.0f} s", flush=True)
    print(f"frames done in {time.time() - tt:.0f} s", flush=True)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(Path(a.frames) / "f_%05d.jpg"),
           "-i", str(HERE / "narration_v2.wav"), "-i", str(HERE / "narration_v2.srt"),
           "-map", "0:v", "-map", "1:a", "-map", "2:s",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
           "-metadata:s:a:0", "language=eng",
           # subtitles off until chosen: players that show a default track (VLC, QuickTime) would cover the numbers
           "-disposition:s:0", "0",
           "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print("wrote", a.out, flush=True)
    print("sheet", contact_sheet(a.frames, a.sheet), flush=True)


if __name__ == "__main__":
    main()
