#!/usr/bin/env python3
"""Mark where the safety signs and their supplies go on PR #441's floor plan of CB154 (issue #434).

    python3 SOP/signs/cb154/annotate_plan.py [path/to/plan.png]

The plan is docs/lab-tour/populate/plan.png from PR #441 at 97a1dc3 (fetched from GitHub if no path is given).
It is an orthographic view of the room, so plan metres map straight to pixels: the camera centres the room and
spans its length plus 0.8 m over the image's 1080 px (scene/populate.js, mode=plan). Positions are lab.js's: x right
from the page-left wall, y down from the page-top wall, in metres. Writes plan.png next to this file.

Needs pillow: pip install pillow
"""
from __future__ import annotations

import io
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PREVIEWS = HERE.parent / "previews"
PLAN_URL = ("https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/"
            "97a1dc3c/docs/lab-tour/populate/plan.png")

FT = 0.3048
ROOM_W, ROOM_L = 25.78 * FT, 31.38 * FT  # interior, Facilities plan
IMG_W, IMG_H = 1920, 1080
SCALE = IMG_H / (ROOM_L + 0.8)  # px per metre
ENC_X1, ENC_Y1, ENC_T = 5.2, 10.3 * FT, 0.05  # the enclosure: x 0-5.2, y 0-3.14, sheet 0.05 m


def px(x: float, y: float) -> tuple[float, float]:
    return IMG_W / 2 + (x - ROOM_W / 2) * SCALE, IMG_H / 2 + (y - ROOM_L / 2) * SCALE


FONT_DIR = Path("/usr/share/fonts/truetype/lato")


def font(size: int, weight: str = "Bold") -> ImageFont.FreeTypeFont:
    for f in (FONT_DIR / f"Lato-{weight}.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if f.exists():
            return ImageFont.truetype(str(f), size)
    return ImageFont.load_default()


BLUE, ORANGE, PURPLE, RED, GREEN, INK, GREY = "#1d4ed8", "#c2410c", "#6d28d9", "#dc2626", "#15803d", "#0f172a", "#334155"
FUCHSIA = "#a21caf"
COLOUR = {"gloves": BLUE, "ipa-wipe": ORANGE, "respirator-powder": PURPLE, "respirator-atomizer": FUCHSIA}

# Each sign: code, which sign, marker position (just off the wall, on the side the sign faces), the wall point.
DOOR_ISLAND = (3.615, 4.926)  # x range of the strip doorway in the island-side face (y = 3.14)
DOOR_SINK = (0.55, 2.25)      # y range of the strip doorway in the sink-side face (x = 5.2)
SIGNS = [
    ("G1", "gloves", (3.31, ENC_Y1 + 0.36), (3.31, ENC_Y1 + ENC_T)),
    ("I1", "ipa-wipe", (3.31, ENC_Y1 - 0.30), (3.31, ENC_Y1)),
    ("G2", "gloves", (ENC_X1 + 0.40, 2.69), (ENC_X1 + ENC_T, 2.69)),
    ("I2", "ipa-wipe", (ENC_X1 - 0.34, 2.69), (ENC_X1, 2.69)),
    ("R1", "respirator-powder", (0.80, 1.78), (0.54, 1.42)),
    ("R2", "respirator-powder", (2.71, ENC_Y1 - 1.02), (2.71, ENC_Y1)),
    ("R3", "respirator-atomizer", (2.6, 1.05), (2.6, 0.0)),
]


def rounded_label(d: ImageDraw.ImageDraw, xy, text, f, fill, fg="white", pad=(8, 4), outline=None, anchor="mm"):
    x, y = xy
    l, t, r, b = d.textbbox((x, y), text, font=f, anchor=anchor)
    box = (l - pad[0], t - pad[1], r + pad[0], b + pad[1])
    d.rounded_rectangle(box, radius=8, fill=fill, outline=outline, width=2 if outline else 0)
    d.text((x, y), text, font=f, fill=fg, anchor=anchor)
    return box


def dashed_line(d, a, b, fill, width=3, dash=10, gap=7):
    (x0, y0), (x1, y1) = a, b
    n = max(1, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 // (dash + gap)))
    for i in range(n + 1):
        s0, s1 = i * (dash + gap), i * (dash + gap) + dash
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 or 1
        if s0 > L:
            break
        s1 = min(s1, L)
        d.line([(x0 + (x1 - x0) * s0 / L, y0 + (y1 - y0) * s0 / L), (x0 + (x1 - x0) * s1 / L, y0 + (y1 - y0) * s1 / L)],
               fill=fill, width=width)


def arrow(d, pts, fill, width=5, head=16, dashed=True):
    for a, b in zip(pts, pts[1:]):
        (dashed_line if dashed else lambda d_, a_, b_, **k: d_.line([a_, b_], fill=k["fill"], width=k["width"]))(d, a, b, fill=fill, width=width)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    d.polygon([(x1, y1), (x1 - head * ux + head * 0.55 * uy, y1 - head * uy - head * 0.55 * ux),
               (x1 - head * ux - head * 0.55 * uy, y1 - head * uy + head * 0.55 * ux)], fill=fill)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else None
    if src:
        img = Image.open(src).convert("RGB")
    else:
        with urllib.request.urlopen(urllib.request.Request(PLAN_URL, headers={"User-Agent": "byu-vcl-signs"}), timeout=120) as r:
            img = Image.open(io.BytesIO(r.read())).convert("RGB")
    assert img.size == (IMG_W, IMG_H), img.size
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)

    # the two strip doorways: a translucent green band across each opening
    (ax, ay), (bx, by) = px(DOOR_ISLAND[0], ENC_Y1 - 0.08), px(DOOR_ISLAND[1], ENC_Y1 + ENC_T + 0.08)
    d.rectangle((ax, ay, bx, by), fill=(22, 163, 74, 120))
    (ax, ay), (bx, by) = px(ENC_X1 - 0.08, DOOR_SINK[0]), px(ENC_X1 + ENC_T + 0.08, DOOR_SINK[1])
    d.rectangle((ax, ay, bx, by), fill=(22, 163, 74, 120))

    # where gloves and the respirator are kept now: the consumables desk, inside, at the far corner
    cx, cy = px(0.99, 0.66)
    r = 0.36 * SCALE
    for k in range(0, 360, 20):  # dashed circle
        d.arc((cx - r, cy - r, cx + r, cy + r), k, k + 12, fill=RED, width=5)
    img.paste(Image.alpha_composite(img.convert("RGBA"), over).convert("RGB"))
    d = ImageDraw.Draw(img)

    f_code, f_small, f_tiny = font(22, "Black"), font(19, "Bold"), font(17, "Bold")
    nx, ny = px(2.05, 1.62)
    d.line([(cx + r * 0.7, cy + r * 0.7), (nx - 60, ny - 20)], fill=RED, width=3)
    rounded_label(d, (nx, ny), "NOW: gloves + respirator\nkept here, inside", f_tiny, "white", fg=RED, outline=RED)

    # supplies beside the signs
    sx, sy = px(2.98, ENC_Y1 + ENC_T + 0.11)
    d.rectangle((sx - 15, sy - 9, sx + 15, sy + 9), fill=PURPLE, outline="white", width=2)
    rounded_label(d, px(2.62, ENC_Y1 + 0.98), "respirators + goggles\n(sealed box, outside)", f_tiny, "white", fg=PURPLE,
                  outline=PURPLE)
    d.line([px(2.98, ENC_Y1 + 0.2), px(2.75, ENC_Y1 + 0.78)], fill=PURPLE, width=3)

    # the signs: a coloured tab with its code, joined to the wall point it hangs on
    for code, kind, (mx, my), (wx, wy) in SIGNS:
        c = COLOUR[kind]
        d.line([px(mx, my), px(wx, wy)], fill=c, width=4)
        wxp, wyp = px(wx, wy)
        d.ellipse((wxp - 7, wyp - 7, wxp + 7, wyp + 7), fill=c, outline="white", width=2)
        rounded_label(d, px(mx, my), code, f_code, c, outline="white")

    # suggested route: in at the island-side door, out at the sink-side door, then the sink
    arrow(d, [px(4.27, 4.25), px(4.27, 3.35)], GREEN, width=5)
    arrow(d, [px(4.55, 1.75), px(6.85, 1.75)], GREEN, width=5)
    rounded_label(d, px(4.0, 4.55), "in", f_small, GREEN)
    rounded_label(d, px(6.25, 2.08), "out, then wash", f_small, GREEN)

    # left panel: replace #441's caption with this figure's own
    d.rectangle((0, 0, 512, IMG_H), fill="white")
    y = 30
    d.text((40, y), "Where the safety signs go", font=font(36, "Black"), fill=INK)
    y += 50
    d.text((40, y), "CB154, from PR #441's model (30 Nov walk).", font=font(21, "Regular"), fill=GREY)
    y += 30
    d.text((40, y), "Containment is the atomizer enclosure, top\nleft, entered by two clear strip doors (green).",
           font=font(21, "Regular"), fill=GREY, spacing=6)
    y += 74
    thumbs = [("gloves", ["G1, G2", "Outside each strip door, at eye", "level (centre 60 in), with a glove", "dispenser right under it"]),
              ("ipa-wipe", ["I1, I2", "Inside each door, back to back with", "the gloves sign. Under it: coat hooks,", "brush, IPA, wipes, a self-closing can"]),
              ("respirator-powder", ["R1, R2", "Powder cabinet doors; the steel behind", "the prep table (doser, balance). Half mask", "to weigh a few grams of Al or Si only"]),
              ("respirator-atomizer", ["R3", "The wall beside the atomizer. Full face", "from venting the chamber to the end", "of the cleaning"])]
    for kind, lines in thumbs:
        t = Image.open(PREVIEWS / f"{kind}.png").convert("RGB")
        t.thumbnail((190, 130))
        img.paste(t, (40, y))
        d.rectangle((40, y, 40 + t.width - 1, y + t.height - 1), outline=COLOUR[kind], width=3)
        tx = 40 + t.width + 14
        d.text((tx, y), lines[0], font=font(24, "Black"), fill=COLOUR[kind])
        d.multiline_text((tx, y + 32), "\n".join(lines[1:]), font=font(16, "Medium"), fill=GREY, spacing=4)
        y += max(t.height, 110) + 16
    y += 4
    d.multiline_text((40, y), "Green arrows: an optional one-way route.\nIn by the island door, out by the sink door,\n"
                     "gloves off at the exit, then wash hands at\nthe sink with the eye rinse.",
                     font=font(19, "Medium"), fill=GREEN, spacing=5)
    y += 112
    d.multiline_text((40, y), "Red: where the walk found the gloves and\na respirator: on the desk in the far corner,\n"
                     "beside a powder bag. Move both out to the\ndoors, to put on before going in.",
                     font=font(19, "Medium"), fill=RED, spacing=5)
    y += 112
    d.text((40, y), "Grid 1 m. Seven signs: print the Letter PDF\ntwice. One atomizer sign is spare.", font=font(17, "Regular"),
           fill=GREY, spacing=4)

    out = HERE / "plan.png"
    img.save(out, optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
