#!/usr/bin/env python3
"""Rebuild the vertical lab project page's stills and clips (docs/vertical-lab/static/images and videos).

Every source is a file at a pinned commit of a public vertical-cloud-lab repo, fetched from
raw.githubusercontent.com, so no token is needed. SOURCES.md says what each output shows.

    pip install pillow imageio-ffmpeg
    python docs/vertical-lab/static/make_media.py            # everything
    python docs/vertical-lab/static/make_media.py cb154      # only outputs whose name contains "cb154"

Downloads are cached in /tmp/vcl-page-src (override with VCL_PAGE_CACHE).
"""

import os
import subprocess
import sys
import urllib.request
from pathlib import Path

from PIL import Image

try:
    import imageio_ffmpeg

    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:  # fall back to whatever ffmpeg is on PATH
    FFMPEG = "ffmpeg"

HERE = Path(__file__).resolve().parent  # docs/vertical-lab/static
DOCS = HERE.parents[1]  # docs
IMAGES = HERE / "images"
VIDEOS = HERE / "videos"
CACHE = Path(os.environ.get("VCL_PAGE_CACHE", "/tmp/vcl-page-src"))

# Pinned commits: the head of each pull request when the page was built.
LAB_TOUR = ("byu-vcl", "97a1dc3ce1bfa7f1bb3ac356e6509b1b7c70c61b")  # PR 441, CB154 model and walk
HIGHLIGHT = ("byu-vcl", "7c8ceb02d852550795f5eea7785088714b4e5fc4")  # PR 390, vertical-lab overview
FLOORSPACE = ("byu-vcl", "1807420a4cffda06aa3c3f713cba78adb35c6afc")  # PR 406, three labs on floor space
ROBOT_ARMS = ("robot-arms", "ad19ae354079609d0f2912de10cdff71c8151a64")  # robot-arms PR 97, talk frames
TWIN5 = ("byu-vcl", "4bb91b168d0cdcd9e612bbe420d17e233fd2e28f")  # PR 405, twin round 5
WORTH_IT = ("byu-vcl", "54f49f870175c53d86d61a846ca239bebac6e0c6")  # PR 410, is the vertical lab worth it?


def fetch(src, path):
    repo, sha = src
    out = CACHE / repo / sha[:7] / path
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://raw.githubusercontent.com/vertical-cloud-lab/{repo}/{sha}/{path}"
        print("  fetch", url)
        with urllib.request.urlopen(url, timeout=600) as r, open(out, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
    return out


def jpg(im, name, width=None, quality=84):
    im = im.convert("RGB")
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    IMAGES.mkdir(parents=True, exist_ok=True)
    im.save(IMAGES / name, quality=quality, optimize=True, progressive=True)
    print(f"  {name}: {im.width}x{im.height}, {(IMAGES / name).stat().st_size / 1e3:.0f} kB")


def ffmpeg(*args):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def clip(src, name, vf, ss=None, to=None, crf=30):
    """Silent H.264 clip that plays inline everywhere (yuv420p, faststart)."""
    VIDEOS.mkdir(parents=True, exist_ok=True)
    cut = (["-ss", str(ss)] if ss is not None else []) + (["-to", str(to)] if to is not None else [])
    ffmpeg(*cut, "-i", str(src), "-an", "-vf", vf, "-r", "30", "-c:v", "libx264", "-preset", "slow",
           "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(VIDEOS / name))
    print(f"  {name}: {(VIDEOS / name).stat().st_size / 1e6:.2f} MB")


def frame(video, t, name, width=1280):
    tmp = CACHE / f"frame_{name}.png"
    ffmpeg("-ss", str(t), "-i", str(video), "-frames:v", "1", str(tmp))
    jpg(Image.open(tmp), name, width)


# ---- the outputs ---------------------------------------------------------------------------------------------


def teaser():
    """The vertical-lab design study, every station of the alloy route, at twice speed (a render)."""
    v = fetch(HIGHLIGHT, "vertical-lab/out/highlight/2026-12-02-overview/vertical_lab_overview_2026-12-02.mp4")
    clip(v, "teaser.mp4", "setpts=PTS/2,scale=1280:-2", crf=33)
    frame(v, 9.0, "teaser.jpg")


def vl_route():
    """Four stations of the alloy route, from the overview's stills: charge, atomize, print, characterize."""
    names = ["03_charge", "04_atomize", "06_print", "10_characterize"]
    tiles = [Image.open(fetch(HIGHLIGHT, f"vertical-lab/out/highlight/2026-12-02-overview/stills/{n}.png")).convert("RGB")
             for n in names]
    w, h = tiles[0].size
    gap = 12
    out = Image.new("RGB", (2 * w + gap, 2 * h + gap), "white")
    for i, t in enumerate(tiles):
        out.paste(t, ((i % 2) * (w + gap), (i // 2) * (h + gap)))
    jpg(out, "vl_route.jpg", 1600, quality=86)


def floorspace():
    """Three labs on floor space, text-free cut, at 2.5x (a render)."""
    v = fetch(FLOORSPACE, "vertical-lab/out/floorspace/floorspace_textfree_silent.mp4")
    clip(v, "floorspace.mp4", "setpts=PTS/2.5,scale=960:-2", crf=30)
    frame(v, 53.0, "floorspace.jpg", 960)
    frame(v, 129.0, "floorspace_compare.jpg", 1600)  # the closing comparison of the plans


def twin5():
    """Round 5: days to each target, like with like (a simulation)."""
    jpg(Image.open(fetch(TWIN5, "vertical-lab/out/twin5/fig/twin5_four_ways.png")), "twin5.jpg", 1600, quality=88)


def worth_it():
    """Outside users added to the twin's year, three layouts (a simulation)."""
    jpg(Image.open(fetch(WORTH_IT, "vertical-lab/out/worth_it/worth_it.png")), "worth_it.jpg", 1600, quality=88)


def cb154_model():
    """The walk-based model of CB154: the finished room, three-quarter view, cropped to the room."""
    im = Image.open(fetch(LAB_TOUR, "docs/lab-tour/populate/full.png"))
    jpg(im.crop((250, 20, 1670, 1080)), "cb154_model.jpg", 1420)


def cb154_plan():
    """The walk-based plan, cropped to the drawing (its legend goes in the caption)."""
    im = Image.open(fetch(LAB_TOUR, "docs/lab-tour/populate/plan.png"))
    jpg(im.crop((505, 8, 1450, 1072)), "cb154_plan.jpg", 945)


def cb154_compare():
    """Walk frames beside the model rendered from the same solved pose. Rows 1, 2, 4 and 5 of compare.jpg;
    row 3 (a close-up of the strip door) and row 6 (phone A, blurred) are left out."""
    im = Image.open(fetch(LAB_TOUR, "docs/lab-tour/populate/compare.jpg"))
    rows = 6
    h = im.height // rows
    keep = [0, 1, 3, 4]
    out = Image.new("RGB", (im.width, h * len(keep)), "white")
    for i, r in enumerate(keep):
        out.paste(im.crop((0, r * h, im.width, (r + 1) * h)), (0, i * h))
    jpg(out, "cb154_compare.jpg", 1280)


def cb154_populate():
    """The empty room filled again, 310 objects, at twice speed (a render)."""
    v = fetch(LAB_TOUR, "docs/lab-tour/populate/populate.mp4")
    clip(v, "cb154_populate.mp4", "setpts=PTS/2,scale=960:-2", crf=30)
    frame(v, 86.0, "cb154_populate.jpg", 960)


def air_enclosure():
    """The AirGradient record inside the atomizer enclosure, from this repo's docs/airgradient (on main)."""
    jpg(Image.open(DOCS / "airgradient" / "fig5_enclosure_runs.png"), "air_enclosure.jpg", 1600, quality=88)


def talk():
    """The MRS talk's title frame and its frame at 29:13, click-to-play thumbnails, as robot-arms PR 97 cut them."""
    for name in ("talk_title.jpg", "talk_vertical_lab.jpg"):
        jpg(Image.open(fetch(ROBOT_ARMS, f"docs/static/images/{name}")), name, 1280)


OUTPUTS = [teaser, vl_route, floorspace, twin5, worth_it, cb154_model, cb154_plan, cb154_compare, cb154_populate, air_enclosure,
           talk]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in OUTPUTS:
        if not want or any(w in fn.__name__ for w in want):
            print(fn.__name__)
            fn()
