"""Composite the Dec 18 fallback video (issue 577): the PyVista animatic's frames (animatic.py), panels.py's overlays
on top of every frame, and narration.wav, -> fallback_dec18.mp4 (1920 x 1080, 30 fps, H.264 + AAC, 135 s).

The animatic may be rendered at a lower rate where the picture allows it (shots.json's "render_fallback": S4 at
15 fps, every other shot at 30). Each output frame takes the latest lab frame rendered at or before it, so a 15 fps
stretch shows each picture for two frames. Panels are drawn for every one of the 4,050 frames.

    python3 panels.py --frames 0-4049 --outdir /tmp/vwork/panels --workers 4
    python3 compose.py --lab /tmp/vwork/frames --panels /tmp/vwork/panels      # -> fallback_dec18.mp4
    python3 compose.py --preview                                               # -> preview_480p.mp4 from it
"""
from __future__ import annotations

import argparse
import bisect
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SHOTS = json.loads((HERE / "shots.json").read_text())
W, H, FPS = 1920, 1080, 30
N = int(round(SHOTS["video"].get("target_s", 135) * FPS)) if "target_s" in SHOTS["video"] else 4050


def ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:                       # noqa: BLE001
        return "ffmpeg"


def compose(lab: Path, panels: Path, out: Path, n: int = N, crf: int = 18):
    have = sorted(int(p.stem.split("_")[1]) for p in lab.glob("lab_*.png"))
    if not have or have[0] != 0:
        raise SystemExit(f"no lab frame 0 in {lab}")
    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(HERE / "narration.wav"), "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{n / FPS:.3f}",
           str(out)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cur_k, cur = None, None
    t0 = time.time()
    used = []
    for f in range(n):
        k = have[bisect.bisect_right(have, f) - 1]
        if k != cur_k:
            cur = Image.open(lab / f"lab_{k:05d}.png").convert("RGBA")
            if cur.size != (W, H):
                cur = cur.resize((W, H), Image.LANCZOS)
            cur_k = k
        used.append(k)
        pp = panels / f"panel_{f:05d}.png"
        img = Image.alpha_composite(cur, Image.open(pp).convert("RGBA")) if pp.exists() else cur
        enc.stdin.write(np.asarray(img.convert("RGB"), dtype=np.uint8).tobytes())
        if f % 300 == 0:
            print(f"compose: frame {f}/{n} ({time.time() - t0:.0f} s)", flush=True)
    enc.stdin.close()
    enc.wait()
    held = sum(1 for a, b in zip(used[1:], used[:-1]) if a == b)
    return dict(out=str(out), frames=n, lab_frames=len(set(used)), held=held, seconds=round(time.time() - t0, 1))


def preview(src: Path, out: Path):
    """A 480p copy for the repo (kept under 25 MB)."""
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(src), "-vf", "scale=854:480:flags=lanczos",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "96k", "-movflags", "+faststart", str(out)], check=True)
    return dict(out=str(out), mb=round(out.stat().st_size / 1e6, 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", default="/tmp/vwork/frames")
    ap.add_argument("--panels", default="/tmp/vwork/panels")
    ap.add_argument("--out", default=str(HERE / "fallback_dec18.mp4"))
    ap.add_argument("--frames", type=int, default=N)
    ap.add_argument("--preview", action="store_true", help="only make preview_480p.mp4 from --out")
    a = ap.parse_args()
    if a.preview:
        print(preview(Path(a.out), HERE / "preview_480p.mp4"))
        return
    print(compose(Path(a.lab), Path(a.panels), Path(a.out), a.frames))


if __name__ == "__main__":
    main()
