"""Round 18 (#303, PR #318): the same moment of a clip before and after this round, side by side.

The "before" frame is round 16's, cut from its long-form as YouTube serves it (r15_recover.py fetched the 720p stream to
$R15_YT/r15.ts; round 16's out/longform.json at R16_COMMIT says where each clip starts); the "after" frame is this
round's render (out/r18/<clip>.mp4). -> out/r18_compare_<clip>.png

    python3 r18_compare.py alloy_print 245.0 [label]     # seconds into the clip
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
R16_COMMIT = os.environ.get("R16_COMMIT", "c59d73ad")
TS = Path(os.environ.get("R15_YT", "/tmp/r16yt")) / "r15.ts"


def _font(n):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            continue
    return ImageFont.load_default()


def frame_at(src: Path, t: float, dst: Path, start_time: float | None = None):
    args = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1",
            "-vf", "scale=1280:720", str(dst)]
    subprocess.run(args, check=True)


def main(clip: str, t: float, label: str = "") -> Path:
    meta = json.loads(subprocess.run(["git", "show", f"{R16_COMMIT}:./out/longform.json"], capture_output=True,
                                     text=True, cwd=HERE, check=True).stdout)
    part = next(r for r in meta["parts"] if r["kind"] == "mp4" and Path(r["src"]).stem == clip)
    t0 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time", "-of", "csv=p=0",
                               str(TS)], capture_output=True, text=True).stdout)
    tmp = Path(tempfile.mkdtemp(prefix="r18cmp_"))
    # as r15_recover.cut does: on the stream's own timestamps (-copyts), from t0, so its 1.43 s start offset doesn't
    # shift the frame (a plain input seek on the .ts landed 1.4 s late)
    ta = t0 + part["start_s"] + t
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, part['start_s'] + t - 6.0):.3f}", "-copyts", "-i",
                    str(TS), "-vf", f"select='gte(t,{ta:.4f})',scale=1280:720", "-frames:v", "1",
                    str(tmp / "before.png")], check=True)
    frame_at(OUT / "r18" / f"{clip}.mp4", t, tmp / "after.png")
    a, b = Image.open(tmp / "before.png").convert("RGB"), Image.open(tmp / "after.png").convert("RGB")
    W, H = a.size
    head = 64
    im = Image.new("RGB", (2 * W + 24, H + head), (255, 255, 255))
    im.paste(a, (0, head))
    im.paste(b, (W + 24, head))
    d = ImageDraw.Draw(im)
    f = _font(30)
    d.text((16, 16), f"Round 16 (its YouTube copy), {t:.1f} s into {clip}", font=f, fill=(25, 25, 25))
    d.text((W + 40, 16), f"Round 18, the same moment{': ' + label if label else ''}", font=f, fill=(25, 25, 25))
    path = OUT / f"r18_compare_{clip}.png"
    im.save(path, optimize=True)
    return path


if __name__ == "__main__":
    print("->", main(sys.argv[1], float(sys.argv[2]), " ".join(sys.argv[3:])))
