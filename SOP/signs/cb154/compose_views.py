#!/usr/bin/env python3
"""Label the signs and supplies in render.mjs's four views: views/<name>.jpg, and all four in views.jpg.

    python3 SOP/signs/cb154/compose_views.py [folder with view_*.png]

Each sign's centre is projected with the same camera as render.mjs (three.js PerspectiveCamera, vertical fov,
16:9, looking at the target with Y up), so its code lands on it. Needs pillow.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1920, 1080
FT, IN = 0.3048, 0.0254
EYE = 1.52
ENC_X1, ENC_Y1, ENC_T = 5.2, 10.3 * FT, 0.05
OUTZ, INZ = ENC_Y1 + ENC_T + 0.004, ENC_Y1 - 0.004
OUTX, INX = ENC_X1 + ENC_T + 0.004, ENC_X1 - 0.004
# the same as render.mjs: code, kind, x, y (plan), centre height
SIGNS = [("G1", "gloves", 3.31, OUTZ, EYE), ("I1", "ipa-wipe", 3.31, INZ, EYE), ("G2", "gloves", OUTX, 2.69, EYE),
         ("I2", "ipa-wipe", INX, 2.69, EYE), ("R1", "respirator", 0.539, 1.28, EYE), ("R2", "respirator", 2.71, INZ, 1.62),
         ("R3", "respirator", 2.6, 0.004, EYE)]
VIEWS = [("door_island", (3.95, 1.62, 5.35), (3.55, 1.3, 3.15), 52, "Outside the island door: G1, a glove dispenser, respirator storage"),
         ("door_sink", (6.95, 1.62, 3.75), (5.25, 1.3, 2.05), 55, "Outside the sink door: G2 and a glove dispenser (G1 on the left)"),
         ("inside", (4.35, 1.68, 1.15), (1.4, 1.25, 2.55), 62, "Inside: I1 by the island door, R2 over the doser, R1 on the cabinet"),
         ("inside_atomizer", (1.25, 1.65, 2.05), (4.3, 1.3, 1.05), 70, "Inside: R3 by the rePowder, I2 by the sink door, I1 at right")]
# supplies, as render.mjs places them: label, x, y (plan), height, inside the enclosure?
# supplies, as render.mjs places them: label, x, y (plan), height, inside the enclosure?, facing (None: free-standing),
# label offset in px (to keep neighbouring labels apart)
SUPPLIES = [("gloves", 3.31, OUTZ + 0.055, 1.2, False, (0, 1), -18), ("respirators", 2.98, OUTZ + 0.08, 1.12, False, (0, 1), 42),
            ("brush, IPA, wipes", 3.31, INZ - 0.07, 1.05, True, (0, -1), 0), ("gloves", OUTX + 0.055, 2.69, 1.2, False, (1, 0), 0),
            ("brush, IPA, wipes", INX - 0.07, 2.69, 1.05, True, (-1, 0), 0), ("can", 3.3, 2.93, 0.42, True, None, 0),
            ("can", 4.98, 2.5, 0.42, True, None, 0)]
COLOUR = {"gloves": "#1d4ed8", "ipa-wipe": "#c2410c", "respirator": "#6d28d9"}


def font(size, weight="Black"):
    for f in (Path(f"/usr/share/fonts/truetype/lato/Lato-{weight}.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if f.exists():
            return ImageFont.truetype(str(f), size)
    return ImageFont.load_default()


def project(p, cam, at, fov):
    sub = lambda a, b: [a[i] - b[i] for i in range(3)]
    dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    norm = lambda a: [v / math.sqrt(dot(a, a)) for v in a]
    z = norm(sub(cam, at))
    x = norm(cross([0, 1, 0], z))
    y = cross(z, x)
    d = sub(p, cam)
    xc, yc, zc = dot(d, x), dot(d, y), dot(d, z)
    if zc >= -0.05:
        return None
    t = math.tan(math.radians(fov) / 2)
    nx, ny = (xc / -zc) / (t * W / H), (yc / -zc) / t
    return (nx + 1) / 2 * W, (1 - ny) / 2 * H


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    tiles = []
    for name, cam, at, fov, caption in VIEWS:
        im = Image.open(src / f"view_{name}.png").convert("RGB")
        d = ImageDraw.Draw(im)
        for code, kind, x, y, h in SIGNS:
            q = project((x, h, y), cam, at, fov)
            if not q or not (0 <= q[0] < W and 0 <= q[1] < H):
                continue
            # only label signs that face the camera
            facing = {"G1": (0, 1), "I1": (0, -1), "G2": (1, 0), "I2": (-1, 0), "R1": (1, 0), "R2": (0, -1), "R3": (0, 1)}[code]
            if (cam[0] - x) * facing[0] + (cam[2] - y) * facing[1] <= 0:
                continue
            cam_inside = 0 < cam[0] < ENC_X1 and 0 < cam[2] < ENC_Y1   # the steel hides the other side's signs
            if cam_inside != (kind != "gloves"):
                continue
            lx, ly = q[0], q[1] - 95
            d.line([(q[0], q[1] - 40), (lx, ly + 18)], fill=COLOUR[kind], width=5)
            f = font(44)
            l, t, r, b = d.textbbox((lx, ly), code, font=f, anchor="mm")
            d.rounded_rectangle((l - 12, t - 8, r + 12, b + 8), radius=10, fill=COLOUR[kind], outline="white", width=3)
            d.text((lx, ly), code, font=f, fill="white", anchor="mm")
        cam_inside = 0 < cam[0] < ENC_X1 and 0 < cam[2] < ENC_Y1
        for label, x, y, h, inside, facing, dy in SUPPLIES:
            q = project((x, h, y), cam, at, fov)
            if not q or inside != cam_inside or not (60 <= q[0] < W - 60 and 40 <= q[1] < H - 110):
                continue
            if facing and (cam[0] - x) * facing[0] + (cam[2] - y) * facing[1] <= 0:
                continue   # on the far side of a face: hidden by the steel
            q = (q[0], q[1] + dy)
            f = font(30, "Bold")
            l, t, r, b_ = d.textbbox(q, label, font=f, anchor="mm")
            d.rounded_rectangle((l - 8, t - 5, r + 8, b_ + 5), radius=7, fill=(15, 23, 42))
            d.text(q, label, font=f, fill="white", anchor="mm")
        d.rectangle((0, H - 70, W, H), fill=(15, 23, 42))
        d.text((30, H - 35), caption, font=font(38, "Bold"), fill="white", anchor="lm")
        (HERE / "views").mkdir(exist_ok=True)
        im.resize((1600, 900), Image.LANCZOS).save(HERE / "views" / f"{name}.jpg", quality=88)
        tiles.append(im.resize((W // 2, H // 2), Image.LANCZOS))
    out = Image.new("RGB", (W, H), "white")
    for i, t in enumerate(tiles):
        out.paste(t, ((i % 2) * W // 2, (i // 2) * H // 2))
    out.save(HERE / "views.jpg", quality=88)
    print("wrote", HERE / "views.jpg", "and", HERE / "views")


if __name__ == "__main__":
    main()
