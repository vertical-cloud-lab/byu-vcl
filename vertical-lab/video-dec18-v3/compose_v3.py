"""The v3 fallback cut (issue 577): every frame of v3's timeline (timemap_v3.py) at 1920 x 1080, 30 fps, from
graphics_v3.compose, then H.264 with narration_v3.wav (AAC). narration_v3.srt ships beside it. Also a 9-frame
contact sheet.

    python3 compose_v3.py --out /tmp/v3/fallback_v3.mp4 [--jobs 4]

Where each frame's picture comes from:

* a 2D shot of v2 (W1-W3, H2, L6c): graphics_v2.frame at v2's time (timemap_v3.to_v2), drawn here;
* H1a: the lab's footage (footage_v3.json), drawn here;
* a lab shot v3 keeps from v2 (L1, L2, L4, L5, L6b, Y1-C2): v2's PyVista frame ``--lab-v2``/lab_<v2 frame>.png, the
  same picture v2 showed at that instant (timemap_v3.v2_frame), under v3's overlay;
* a new shot (H1b, L3, L6a): ``--lab-new``/lab_<v3 frame>.png, rendered by the scene server
  (../video-dec18/animatic.py serve) with program_v3.ProgramV3 loaded: ``render`` 37.8-50.6, 88.4-95.6 and
  109.2-116.4 s at 30 fps.

The v2 frames come from the same server with program_v2.ProgramV2 loaded (``render`` 75.5-86.5, 93.5-108.5,
111.8-115.3 and 120.5-170.5 s).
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
import timemap_v3 as TM  # noqa: E402

FPS = TM.FPS
TOTAL = TM.TOTAL
N = int(round(TOTAL * FPS))
SHEET_T = [5.0, 32.0, 44.0, 70.0, 92.5, 104.0, 114.5, 140.0, 162.0]     # one per part, roughly


def lab_png(n, lab_v2, lab_new):
    """The render behind v3's frame n, or None where the frame is a graphic."""
    import graphics_v3 as G3
    t = n / FPS
    if G3.frame_is_graphic(t):
        return None
    if TM.shot3(t) in TM.NEW_SHOTS:
        return Path(lab_new) / f"lab_{n:05d}.png"
    n2 = TM.v2_frame(n)
    return Path(lab_v2) / f"lab_{n2:05d}.png"


def _one(args):
    n, lab_v2, lab_new, frames = args
    import graphics_v3 as G3
    p = Path(frames) / f"f_{n:05d}.jpg"
    if p.exists():
        return n, 0.0
    t0 = time.time()
    im = G3.compose(n / FPS, lab_png(n, lab_v2, lab_new))
    im.save(p, quality=94, subsampling=0)
    return n, time.time() - t0


def missing_lab(lab_v2, lab_new):
    out = []
    for n in range(N):
        p = lab_png(n, lab_v2, lab_new)
        if p is not None and not p.exists():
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
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        n = int(round(t * FPS))
        im = Image.open(Path(frames) / f"f_{n:05d}.jpg").convert("RGB").resize((w, h), Image.LANCZOS)
        x, y = (i % 3) * w, (i // 3) * (h + strip)
        sheet.paste(im, (x, y))
        d.text((x + 10, y + h + 6), f"{int(t // 60)}:{t % 60:04.1f}   {TM.shot3(t)}", fill=(235, 235, 235), font=f)
    sheet.save(out, quality=90)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab-v2", default="/tmp/v3/lab_v2")
    ap.add_argument("--lab-new", default="/tmp/v3/lab_new")
    ap.add_argument("--frames", default="/tmp/v3/frames")
    ap.add_argument("--out", default="/tmp/v3/fallback_v3.mp4")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--sheet", default=str(HERE / "contact_sheet_v3.jpg"))
    ap.add_argument("--audio", default=str(HERE / "narration_v3.wav"),
                    help="the mix; with V3_FOOTAGE=footage_v3_sound.json, narration_v3_sound.wav (H1a with its sound)")
    a = ap.parse_args()
    miss = missing_lab(a.lab_v2, a.lab_new)
    if miss:
        print(f"{len(miss)} lab frames missing, e.g. {miss[:5]}; they would be drawn as a blank frame", flush=True)
        sys.exit(2)
    Path(a.frames).mkdir(parents=True, exist_ok=True)
    import graphics_v3 as G3
    G3.footage_frames()                                  # extract H1a's frames once, before the workers start
    tt = time.time()
    with Pool(a.jobs) as pool:
        done = 0
        for n, dt in pool.imap_unordered(_one, [(n, a.lab_v2, a.lab_new, a.frames) for n in range(N)], chunksize=8):
            done += 1
            if done % 500 == 0:
                print(f"{done}/{N} frames, {time.time() - tt:.0f} s", flush=True)
    print(f"frames done in {time.time() - tt:.0f} s", flush=True)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(Path(a.frames) / "f_%05d.jpg"),
           "-i", str(a.audio),
           "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-metadata:s:a:0", "language=eng",
           # no subtitle track inside (v2's reason: players that show an MP4's always-enabled first subtitle track
           # cover the numbers); narration_v3.srt ships beside the video instead
           "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print("wrote", a.out, flush=True)
    print("sheet", contact_sheet(a.frames, a.sheet), flush=True)


if __name__ == "__main__":
    main()
