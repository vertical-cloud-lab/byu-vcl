"""Rebuild every image and clip the lab page serves, from pinned sources.

    python3 docs/static/make_media.py            # all of it
    python3 docs/static/make_media.py --only yt  # names containing "yt"

Needs ffmpeg (or `pip install imageio-ffmpeg`) and Pillow. Downloads go to a
fresh temporary directory, never into this checkout; outputs are written to
docs/static/images and docs/static/videos. SOURCES.md says what each file is.

Rules this script keeps:
- No photos of students. YouTube thumbnails that show a student are left out
  or covered (see YT below), and the frugal-twin clip is cropped to the
  hardware, away from its headshot and contributor names.
- Thumbnails are stored here, so the page makes no request to YouTube until
  someone presses play.
"""

import argparse
import pathlib
import shutil
import subprocess
import tempfile
import urllib.request

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
IMG = HERE / "images"
VID = HERE / "videos"

RAW = "https://raw.githubusercontent.com/vertical-cloud-lab"
ORG_PROFILE = f"{RAW}/.github/1826b95415d8db04891df899a9292ba22bf456da"
POWDER_DOSER = f"{RAW}/powder-doser/8fc099fbc022d20e6287d086accbc2bfd41757ea"
TENSEGRITY = f"{RAW}/tensegrity-optimization/ece1bd89db40a254153af4af9cf7b4029bce57f8"
DAL = f"{RAW}/digital-alloy-lab/32d39ed0e0b2ef3ac2d0daba801babd60303c008"
# The vertical lab and CB 154 page: the branch of byu-vcl PR 501.
VERTICAL_LAB = f"{RAW}/byu-vcl/9dfe373f786c780e27e9c6b5e12e561da7e40727"
CALIBER = f"{RAW}/caliber/760a992ad19b358d0b74b29dccfb4878920829c5"
ROBOT_ARMS = f"{RAW}/robot-arms/83e343a4435ebeea49f5f21d9b5e41ad2fa2db43"

# Org-profile GIFs -> short H.264 loops plus a poster frame.
# name: (source URL, fps, poster time in s, ffmpeg crop or None)
CLIPS = {
    "vertical-lab": (f"{ORG_PROFILE}/profile/vertical-lab.gif", 25, 9, None),
    "cloud-lab": (f"{ORG_PROFILE}/profile/cloud-lab.gif", 15, 0, None),
    # Cropped to the deck: the full frame carries a student's headshot,
    # contributor names and a caption across the top.
    "frugal-twin": (f"{ORG_PROFILE}/frugal-twin-480p-3.gif", 14.29, 22, "crop=542:374:310:105"),
    "am-alloy": (f"{ORG_PROFILE}/am-alloy-2.gif", 12.5, 0, None),
    "honegumi": (f"{ORG_PROFILE}/profile/honegumi.gif", 15, 12, None),
}

# Stills: name -> (source URL, width)
STILLS = {
    "echem-cell": (f"{ORG_PROFILE}/profile/3d-printed-cell.png", 960),
    "proj-powder-doser": (f"{POWDER_DOSER}/docs/static/images/teaser_al4047_dose.jpg", 640),
    "proj-tensegrity": (f"{TENSEGRITY}/docs/static/images/teaser.jpg", 640),
    "proj-dal": (f"{DAL}/docs/static/images/teaser.jpg", 640),
    "proj-vertical-lab": (f"{VERTICAL_LAB}/docs/vertical-lab/static/images/teaser.jpg", 640),
    "proj-caliber": (f"{CALIBER}/docs/static/images/nab_spectrum.png", 640),
    "proj-robot-arms": (f"{ROBOT_ARMS}/docs/static/images/teaser.jpg", 640),
}
# Crops applied to a still before resizing: name -> (left, top, right, bottom)
# in source pixels. The vertical lab teaser's poster loses its captions: the
# clip title and slide counter along the top and the title bar along the bottom.
# The robot arm teaser keeps the cell camera's frame only: its caption goes,
# and so does the inset of the leader arm, which shows a person's hands and arm.
CROPS = {
    "proj-vertical-lab": (106, 40, 1174, 640),
    "proj-robot-arms": (0, 56, 880, 551),
}

# YouTube thumbnails: id -> list of boxes (fractions of width/height) to
# paint over with the slide's own background color, or [] for none.
YT = {
    "eUNQRj4TdqA": [],  # MRS Fall 2026 talk (the PI)
    "YmvaeqOQAU4": [],  # MS&T 2026 talk (the PI)
    "ka0Jadq1s9I": [],  # vertical cloud lab, Dec 2026 (render)
    "b3kamYpyCpo": [],  # vertical cloud lab, Nov 2026 (render)
    "s2SrsYvCxkE": [],  # LPBF build planning study (render)
    # IDETC-CIE 2026: the corner inset is the student speaker's webcam.
    "EhCbsQ58AGo": [(0.855, 0.69, 1.0, 1.0)],
}
# 6uJP2CKMbEM (MRS Fall 2025) is not here: its thumbnail shows a student by
# name, so the page uses a generated title card (title_card below) instead.
TITLE_CARDS = {
    "yt-6uJP2CKMbEM": ("MRS Fall 2025", "Towards an Autonomous Vertical Cloud Lab for Additively Manufactured Aerospace Alloys"),
}

LOGO = f"{ORG_PROFILE}/profile/vcl-lockup-one-line-outcrop-white-bg.png"


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg  # pip install imageio-ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "lab-page-media/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return dest


def run(*args):
    subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def clip(name, src, fps, poster_t, crop, tmp):
    gif = fetch(src, tmp / f"{name}.gif")
    vf = ",".join(x for x in (crop, f"fps={fps}", "scale=640:-2:flags=lanczos", "format=yuv420p") if x)
    run("-i", str(gif), "-an", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "30",
        "-movflags", "+faststart", str(VID / f"{name}.mp4"))
    vf = ",".join(x for x in (crop, "scale=640:-2:flags=lanczos") if x)
    run("-ss", str(poster_t), "-i", str(gif), "-frames:v", "1", "-vf", vf, "-q:v", "4",
        str(IMG / f"{name}.jpg"))


def still(name, src, width, tmp):
    p = fetch(src, tmp / pathlib.Path(src).name)
    im = Image.open(p)
    if name in CROPS:
        im = im.crop(CROPS[name])
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    h = round(im.height * width / im.width)
    im.resize((width, h), Image.LANCZOS).save(IMG / f"{name}.jpg", quality=82, optimize=True, progressive=True)


def yt_thumb(vid, boxes, tmp):
    p = tmp / f"{vid}.jpg"
    try:
        fetch(f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg", p)
    except Exception:
        fetch(f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", p)
    im = Image.open(p).convert("RGB")
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in boxes:
        box = (round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height))
        # The slide's own background, sampled just left of the box.
        fill = im.getpixel((max(box[0] - 4, 0), box[1]))
        d.rectangle(box, fill=fill)
    im.resize((640, 360), Image.LANCZOS).save(IMG / f"yt-{vid}.jpg", quality=82, optimize=True, progressive=True)


def font(size, bold=False):
    for f in (
        f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf",
        f"/usr/share/fonts/truetype/liberation/LiberationSans-{'Bold' if bold else 'Regular'}.ttf",
    ):
        if pathlib.Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size=size)


def title_card(name, kicker, title):
    """A plain card: kicker at the top, title at the bottom, the middle left
    clear for the page's play button."""
    W, H = 640, 360
    im = Image.new("RGB", (W, H), (54, 54, 54))
    d = ImageDraw.Draw(im)
    d.text((36, 30), kicker, font=font(26, bold=True), fill=(255, 255, 255))
    f = font(25)
    words, lines, line = title.split(), [], ""
    for w in words:
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > W - 72:
            lines.append(line)
            line = w
        else:
            line = t
    lines.append(line)
    y = H - 22 - 35 * len(lines)
    for ln in lines:
        d.text((36, y), ln, font=f, fill=(235, 235, 235))
        y += 35
    im.save(IMG / f"{name}.jpg", quality=85, optimize=True)


def logo(tmp):
    p = fetch(LOGO, tmp / "logo.png")
    im = Image.open(p).convert("RGBA")
    w = 1200
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    bg = Image.new("RGB", im.size, "white")
    bg.paste(im, mask=im.split()[-1])
    bg.quantize(colors=64).save(IMG / "vcl-lockup.png", optimize=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", default="", help="rebuild only outputs whose name contains this")
    a = ap.parse_args()
    IMG.mkdir(parents=True, exist_ok=True)
    VID.mkdir(parents=True, exist_ok=True)
    want = lambda n: a.only in n  # noqa: E731
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        if want("vcl-lockup"):
            logo(tmp)
        for n, (src, fps, pt, crop) in CLIPS.items():
            if want(n):
                clip(n, src, fps, pt, crop, tmp)
        for n, (src, w) in STILLS.items():
            if want(n):
                still(n, src, w, tmp)
        for vid, boxes in YT.items():
            if want(f"yt-{vid}"):
                yt_thumb(vid, boxes, tmp)
        for n, (kicker, title) in TITLE_CARDS.items():
            if want(n):
                title_card(n, kicker, title)
    for p in sorted(list(IMG.iterdir()) + list(VID.iterdir())):
        print(f"{p.stat().st_size:>9,}  {p.relative_to(HERE)}")


if __name__ == "__main__":
    main()
