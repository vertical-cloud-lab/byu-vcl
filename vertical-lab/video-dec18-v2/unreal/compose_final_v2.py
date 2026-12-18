#!/usr/bin/env python3
"""v2's final cut (issue 577): the Unreal renders of the lab and close-up shots (render_v2.sbatch on ORC, one video per
shot), under the hosted overlays, with the hosted 2D shots and narration_v2.wav -> final_v2.mp4 (1920 x 1080, 30 fps,
H.264 + AAC, 2:50.5) and final_v2.srt beside it.

Every frame is graphics_v2.compose(t, lab frame), the hosted session's own compositor (the 2D shots W1-H2 and L6c's
SEM image, or a lab frame with its inset, labels, day counter, charts, cards, end card and the Simulated tag), so the
Unreal cut and the fallback cut share every overlay, fade and timing. Only the lab frame differs.

    python3 compose_final_v2.py --parts /tmp/v2u/parts --fallback /tmp/v2u/fallback_v2_r15.mp4 --out /tmp/v2u/final_v2.mp4

--parts holds v2_L1.mp4 ... v2_C2.mp4 (the record's frames; the record starts at global frame 2265). A shot whose
video is missing or short is taken whole from --fallback (the hosted PyVista cut, overlays already on) for the frames
it lacks; the report says which frames came from where.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent
sys.path.insert(0, str(V2))
FPS = 30
F0 = 2265                                   # the record's frame 0
PARTS = {"_L1": (0, 192), "_L2": (192, 330), "_L3": (330, 540), "_L4": (540, 690), "_L5": (690, 990),
         "_L6a": (990, 1089), "_L6b": (1089, 1194), "_Y1": (1350, 1590), "_Y2": (1590, 2160), "_Y3": (2160, 2400), "_C1": (2400, 2730),
         "_C2": (2730, 2850)}
SHEET_T = [5.0, 17.0, 29.0, 40.0, 70.9, 89.0, 101.0, 140.0, 161.0]
# eight stills, one per Unreal process or shot: L1 doser, L3 atomizer, L4 sieves, L5 plate, L6a EDM, L6b the bar
# broken, Y1 build-out, Y2 years
STILL_T = [78.7, 90.0, 96.0, 102.5, 110.0, 115.0, 122.0, 140.0]


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def n_frames(path):
    """Frames in a video (decoded count; no ffprobe needed)."""
    r = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "null", "-"],
                       capture_output=True, text=True)
    r2 = subprocess.run([ffmpeg(), "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "null", "-"],
                        capture_output=True, text=True)
    import re
    m = re.findall(r"frame=\s*(\d+)", r2.stderr)
    return int(m[-1]) if m else 0


def extract(path, out_dir, first_global, prefix, ext="png", count=None):
    """Frames of path as out_dir/prefix_NNNNN.ext from first_global on. count stops at the part's own length: lpbf's
    encode.sh (concat demuxer + fps filter) pads some lengths with a copy of the last frame (99 and 105 frames came
    out as 100 and 106), and that copy would land on the first frame of the next part."""
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(path), "-fps_mode", "passthrough",
                    *(["-frames:v", str(int(count))] if count else []), "-start_number", str(first_global),
                    *(["-q:v", "2"] if ext == "jpg" else []), str(out_dir / f"{prefix}_%05d.{ext}")], check=True)


def _one(args):
    n, lab, fb, frames = args
    import graphics_v2 as G
    p = Path(frames) / f"f_{n:05d}.jpg"
    if p.exists():
        return n, "kept"
    t = n / FPS
    if G.is_graphic(t):
        im, src = G.compose(t, None), "graphic"
    else:
        lp = Path(lab) / f"lab_{n:05d}.png"
        if lp.exists():
            im, src = G.compose(t, lp), "unreal"
        else:
            from PIL import Image
            im, src = Image.open(Path(fb) / f"fb_{n:05d}.jpg").convert("RGB"), "fallback"
    im.save(p, quality=94, subsampling=0)
    return n, src


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--parts", default="/tmp/v2u/parts")
    ap.add_argument("--fallback", default=None)
    ap.add_argument("--work", default="/tmp/v2u/compose")
    ap.add_argument("--out", default="/tmp/v2u/final_v2.mp4")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--crf", type=int, default=17)
    ap.add_argument("--sheet", default=str(HERE / "contact_sheet_unreal_v2.jpg"))
    ap.add_argument("--stills", default=str(HERE / "stills"))
    a = ap.parse_args()
    import graphics_v2 as G
    import compose_v2 as C
    N, TOTAL = C.N, C.TOTAL
    work = Path(a.work)
    lab, fb, frames = work / "lab", work / "fb", work / "frames"
    for d in (lab, fb, frames):
        d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    have = {}
    for tag, (r0, r1) in PARTS.items():
        p = Path(a.parts) / f"v2{tag}.mp4"
        if not p.exists():
            have[tag] = 0
            continue
        if not (lab / f"lab_{F0 + r0:05d}.png").exists():
            extract(p, lab, F0 + r0, "lab", count=r1 - r0)
        have[tag] = sum(1 for n in range(F0 + r0, F0 + r1) if (lab / f"lab_{n:05d}.png").exists())
    # the frames the Unreal parts leave out of a lab shot, from the fallback cut
    need = [n for n in range(N) if not G.is_graphic(n / FPS) and not (lab / f"lab_{n:05d}.png").exists()]
    if need:
        if not a.fallback:
            raise SystemExit(f"{len(need)} lab frames missing (e.g. {need[:3]}) and no --fallback")
        if not (fb / f"fb_{need[0]:05d}.jpg").exists():
            extract(a.fallback, fb, 0, "fb", "jpg")
    print(f"parts: {have}; {len(need)} lab frames from the fallback ({time.time() - t0:.0f} s)", flush=True)
    src = {}
    with Pool(a.jobs) as pool:
        for i, (n, s) in enumerate(pool.imap_unordered(_one, [(n, str(lab), str(fb), str(frames)) for n in range(N)],
                                                       chunksize=8)):
            src[n] = s
            if (i + 1) % 1000 == 0:
                print(f"{i + 1}/{N} frames, {time.time() - t0:.0f} s", flush=True)
    # no subtitle track in the video (as the hosted r15: an MP4's only subtitle track is always enabled, so players
    # that show it would cover the numbers); final_v2.srt ships beside it
    cmd = [ffmpeg(), "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "f_%05d.jpg"),
           "-i", str(V2 / "narration_v2.wav"), "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-metadata:s:a:0", "language=eng",
           "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    shutil.copyfile(V2 / "narration_v2.srt", Path(a.out).with_suffix(".srt"))
    runs, cur = [], None
    for n in range(N):
        s = src.get(n, "?")
        if cur is None or s != cur[2]:
            if cur:
                runs.append(cur)
            cur = [n, n, s]
        else:
            cur[1] = n
    runs.append(cur)
    C.contact_sheet(frames, a.sheet, SHEET_T)
    st = Path(a.stills)
    st.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    for t in STILL_T:
        n = int(round(t * FPS))
        Image.open(frames / f"f_{n:05d}.jpg").save(st / f"final_t{t:05.1f}.jpg", quality=88)
    rep = dict(out=a.out, frames=N, seconds=round(time.time() - t0, 1), parts_frames=have,
               sources=[dict(first=r[0], last=r[1], t0=round(r[0] / FPS, 2), t1=round((r[1] + 1) / FPS, 2), source=r[2])
                        for r in runs])
    print(json.dumps(rep, indent=1))
    (work / "compose_report.json").write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
