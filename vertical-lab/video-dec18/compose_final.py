#!/usr/bin/env python3
"""Composite the Dec 18 video's final cut (issue 577): the Unreal renders of the lab (one video per storyboard part,
rendered on ORC by unreal/render_dec18.sbatch), panels.py's overlays on every frame (S1's title, S2's step labels,
the S3 and S4 twin panels, S5's cards and the "Simulated" tag), and narration.wav -> final_dec18.mp4 (1920 x 1080,
30 fps, H.264 + AAC 48 kHz, 135 s) and final_dec18.srt (narration.srt, whose times the shots keep).

    python3 panels.py --frames 0-4049 --outdir /tmp/vwork/panels --workers 4
    python3 compose_final.py --parts /tmp/vid/parts --panels /tmp/vwork/panels [--fallback fallback_dec18.mp4]

--parts holds dec18_s1.mp4 .. dec18_s5.mp4 (frames 0-299, 300-1349, 1350-2099, 2100-3449, 3450-4049). A part that is
missing, or shorter than its frames, is taken from --fallback (the hosted session's PyVista cut, which already has the
panels on it) for those frames, and the report says which frames came from where.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SHOTS = json.loads((HERE / "shots.json").read_text())
W, H, FPS = 1920, 1080, 30
PARTS = [(f"dec18_{s['id'].lower()}", int(s["frames"][0]), int(s["frames"][1])) for s in SHOTS["shots"]]
N = PARTS[-1][2]


def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


class Reader:
    """Frames of a video as RGB arrays, in order."""

    def __init__(self, path: Path, start: int = 0):
        cmd = [ffmpeg(), "-loglevel", "error"]
        if start:
            cmd += ["-ss", f"{start / FPS:.6f}"]
        cmd += ["-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE)

    def read(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            return None
        return np.frombuffer(b, np.uint8).reshape(H, W, 3)

    def close(self):
        self.p.stdout.close()
        self.p.kill()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--parts", default="/tmp/vid/parts")
    ap.add_argument("--panels", default="/tmp/vwork/panels")
    ap.add_argument("--fallback", default=None)
    ap.add_argument("--out", default=str(HERE / "final_dec18.mp4"))
    ap.add_argument("--crf", type=int, default=17)
    ap.add_argument("--frames", type=int, default=N, help="stop after this many frames (tests)")
    a = ap.parse_args()
    parts, panels, out = Path(a.parts), Path(a.panels), Path(a.out)
    n = min(a.frames, N)
    enc = subprocess.Popen(
        [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(HERE / "narration.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
         "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
         "-t", f"{n / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    fb = None
    src = []                                       # (part, first, last, "unreal" | "fallback")
    t0 = time.time()
    missing_panels = 0
    for name, f0, f1 in PARTS:
        if f0 >= n:
            break
        path = parts / f"{name}.mp4"
        rd = Reader(path) if path.exists() else None
        run_kind, run_start = None, f0
        for f in range(f0, min(f1, n)):
            frame = rd.read() if rd is not None else None
            if frame is not None:
                kind = "unreal"
                img = Image.fromarray(frame).convert("RGBA")
                pp = panels / f"panel_{f:05d}.png"
                if pp.exists():
                    img = Image.alpha_composite(img, Image.open(pp).convert("RGBA"))
                else:
                    missing_panels += 1
                rgb = np.asarray(img.convert("RGB"))
            else:
                kind = "fallback"
                if fb is None:
                    if not a.fallback:
                        raise SystemExit(f"{name}: no Unreal frame {f} and no --fallback")
                    fb = (Reader(Path(a.fallback), start=f), f)
                if fb[1] != f:                     # re-seek the fallback to this frame
                    fb[0].close()
                    fb = (Reader(Path(a.fallback), start=f), f)
                rgb = fb[0].read()
                fb = (fb[0], f + 1)
            if kind != run_kind:
                if run_kind is not None:
                    src.append((name, run_start, f - 1, run_kind))
                run_kind, run_start = kind, f
            enc.stdin.write(np.ascontiguousarray(rgb).tobytes())
        src.append((name, run_start, min(f1, n) - 1, run_kind))
        if rd is not None:
            rd.close()
        print(f"{name}: frames {f0}-{min(f1, n) - 1} done ({time.time() - t0:.0f} s)", flush=True)
    enc.stdin.close()
    enc.wait()
    srt = out.with_suffix(".srt")
    shutil.copyfile(HERE / "narration.srt", srt)
    rep = dict(out=str(out), frames=n, sources=[dict(part=p, first=a_, last=b, source=k) for p, a_, b, k in src],
               missing_panels=missing_panels, seconds=round(time.time() - t0, 1), srt=str(srt))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
