"""Round 19 (#303, PR #318): the same moment of a clip in round 18's long-form and in this round's render, side by side.

The "before" frame is the clip as round 18's long-form had it, cut back out of that video as YouTube serves it
(r15_recover.py into out/r18/; for the turnaround and floor cleaning those are round 16's frames); the "after" frame is
this round's render (out/r19/<clip>.mp4), drawn with the lab's floor props (lab_props.py). -> out/r19_compare_<clip>.png

    python3 r19_compare.py atom_latch 2.0 [label]      # seconds into the clip
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from r18_compare import _font, frame_at

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
BEFORE: dict = {}                    # every part round 18's video had is cut into out/r18/ by its own name


def main(clip: str, t: float, label: str = "") -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="r19cmp_"))
    src_b = OUT / BEFORE.get(clip, "r18") / f"{clip}.mp4"
    frame_at(src_b, t, tmp / "before.png")
    frame_at(OUT / "r19" / f"{clip}.mp4", t, tmp / "after.png")
    a, b = Image.open(tmp / "before.png").convert("RGB"), Image.open(tmp / "after.png").convert("RGB")
    W, H = a.size
    head = 64
    im = Image.new("RGB", (2 * W + 24, H + head), (255, 255, 255))
    im.paste(a, (0, head))
    im.paste(b, (W + 24, head))
    d = ImageDraw.Draw(im)
    f = _font(30)
    d.text((16, 16), f"Round 18's long-form (round 16's frames), {t:.1f} s into {clip}", font=f, fill=(25, 25, 25))
    d.text((W + 40, 16), f"Round 19, the lab's floor props{': ' + label if label else ''}", font=f, fill=(25, 25, 25))
    path = OUT / f"r19_compare_{clip}.png"
    im.save(path, optimize=True)
    return path


if __name__ == "__main__":
    print("->", main(sys.argv[1], float(sys.argv[2]), " ".join(sys.argv[3:])))
