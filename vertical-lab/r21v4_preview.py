"""Round 21, V4 (#518): the check renders of the changed moments, joined into one video with a card before each.

Each change was checked with the audits on its whole clip and a short render of the moment it changes (scene.py's
VIZ3D_ONLY); the clips themselves are drawn in full once the three render runs are merged. This joins those short
renders, in the order below, for one unlisted upload instead of one per moment (the channel's upload quota is shared
with the other two render runs).

    python3 r21v4_preview.py            # -> out/r21v4/v4_checks.mp4 (the parts that exist; says which are missing)
    python3 r21v4_preview.py upload     # unlisted, recorded in out/youtube.json and out/r21v4.json
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
DIR = OUT / "r21v4"
FPS = 15
SIZE = (1280, 720)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TITLE = "Vertical lab, round 21 (V4): the changes, checked"

# (file under out/r21v4/, card title, card lines): the order of the plan's checklist (stalest clip first). The
# machining cell's route (mcell_route.py) is a whole clip, not a check, so it is uploaded on its own
PARTS = [
    ("alloy_charge.mp4", "Chapter 1, the charge",
     ["The multi-doser on powder-doser's current chain carousel,", "and a funnel per powder for the charge cups."]),
    ("vlm_workflow.mp4", "The 9:22 clip", ["The carousel's printed parts in the neutral, not PETG teal."]),
    ("alloy_workflow_45.mp4", "Chapter 5, cut and test",
     ["Four bars printed at 45 degrees (PR 328), cut off their plate", "in one pass of the wire EDM, then lifted along",
      "their own axis onto a stand."]),
    ("waste_clip.mp4", "The waste clip, at the powder point",
     ["Our fittings in the neutral (dark grey and black);", "blue stays for Al, orange for Cu."]),
    ("alloy_atomize.mp4", "Chapter 2, the atomizer",
     ["The shoes' brackets and the plate's landing stage", "in the neutral."]),
    ("alloy_prep.mp4", "Chapter 6, sample prep",
     ["The MiR250 stops 20 mm further east at the press:", "its skirt clears the dock target's foot plate."]),
    ("alloy_powder.mp4", "Chapter 4, the XRF",
     ["Back to park the way it came: the arm now stays", "at least 63.8 mm from the bay cameras (it passed",
      "22.9 mm from one)."]),
]


def card(path: Path, title: str, lines: list[str]) -> None:
    im = Image.new("RGB", SIZE, (24, 26, 30))
    d = ImageDraw.Draw(im)
    d.text((80, 90), TITLE, font=ImageFont.truetype(FONT, 26), fill=(170, 175, 182))
    d.text((80, 250), title, font=ImageFont.truetype(FONT_B, 52), fill=(245, 245, 245))
    f = ImageFont.truetype(FONT, 34)
    for i, ln in enumerate(lines):
        d.text((80, 360 + 52 * i), ln, font=f, fill=(225, 225, 225))
    d.text((80, 640), "github.com/vertical-cloud-lab/byu-vcl/issues/518", font=ImageFont.truetype(FONT, 22),
           fill=(150, 155, 162))
    im.save(path)


def build(parts=None) -> Path:
    parts = parts or [p for p in PARTS if (DIR / p[0]).exists()]
    missing = [p[0] for p in PARTS if not (DIR / p[0]).exists()]
    if missing:
        print("missing (left out):", ", ".join(missing))
    tmp = DIR / "_cards"
    tmp.mkdir(parents=True, exist_ok=True)
    args, filt, n = ["ffmpeg", "-v", "error", "-y"], [], 0
    for k, (fn, title, lines) in enumerate(parts):
        c = tmp / f"card{k}.png"
        card(c, title, lines)
        args += ["-loop", "1", "-t", "3.0", "-framerate", str(FPS), "-i", str(c), "-i", str(DIR / fn)]
        for j in (n, n + 1):
            filt.append(f"[{j}:v]scale={SIZE[0]}:{SIZE[1]},fps={FPS},setsar=1,format=yuv420p[v{j}]")
        n += 2
    filt.append("".join(f"[v{j}]" for j in range(n)) + f"concat=n={n}:v=1:a=0[o]")
    dst = DIR / "v4_checks.mp4"
    args += ["-filter_complex", ";".join(filt), "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)]
    subprocess.run(args, check=True)
    print("->", dst, f"({len(parts)} parts)")
    return dst


def upload() -> None:
    sys.path.insert(0, str(HERE.parent / "youtube"))
    import time

    import keep_r21 as K
    from yt_service import upload_video
    dst = DIR / "v4_checks.mp4"
    digest = K.sha256(dst)
    title = "Vertical lab, round 21 (V4): the changes, checked in short renders"
    desc = ("Round 21's third render run on the vertical lab (byu-vcl issue 518, PR 318): each change checked by the "
            "audits on its whole clip and a short render of the moment it changes. The clips themselves are drawn in "
            "full once round 21's three render runs are merged. Parts: " + "; ".join(p[1] for p in PARTS
                                                                                  if (DIR / p[0]).exists()) + ".")
    vid = upload_video(str(dst), title, desc, privacy="unlisted")
    vid = vid if isinstance(vid, str) else (vid or {}).get("id")
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    entry = dict(id=vid, sha256=digest, bytes=dst.stat().st_size, commit=commit,
                 uploaded=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), title=title, privacy="unlisted",
                 kind="check renders (round 21, V4)", hf=f"{K.REPO}:r21/v4/v4_checks.mp4")
    y = json.loads((OUT / "youtube.json").read_text())
    y["videos"].setdefault("../r21v4/v4_checks.mp4", []).append(entry)
    (OUT / "youtube.json").write_text(json.dumps(y, indent=1, ensure_ascii=False) + "\n")
    rec = K.load("v4")
    if "v4_checks.mp4" in rec["files"]:
        rec["files"]["v4_checks.mp4"]["youtube"] = vid
        K.manifest("v4").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print("uploaded", vid)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "upload":
        upload()
    else:
        build()
