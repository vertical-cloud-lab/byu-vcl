"""2-D text and diagrams drawn over the rendered frames with PIL: titles, leader-line labels, badges, the plan-view
inset of each layout, and the full-frame cards."""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/usr/share/fonts/truetype/lato/Lato-{}.ttf"
INK = (22, 28, 38)
SUB = (80, 90, 104)
ACCENT = (40, 102, 204)
CYAN = (40, 190, 215)
GREEN = (40, 170, 95)
ORANGE = (235, 120, 25)
RED = (220, 70, 45)
YELLOW = (240, 190, 20)


@lru_cache(maxsize=64)
def font(size, weight="Semibold"):
    return ImageFont.truetype(FONT.format(weight), int(size))


def _rgba(c, a):
    return (int(c[0]), int(c[1]), int(c[2]), int(max(0, min(1, a)) * 255))


class Painter:
    def __init__(self, img: np.ndarray):
        self.base = Image.fromarray(img).convert("RGBA")
        self.W, self.H = self.base.size
        self.s = self.H / 1080.0
        self.layer = Image.new("RGBA", self.base.size, (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.layer)

    def result(self):
        return np.asarray(Image.alpha_composite(self.base, self.layer).convert("RGB"))

    # ------------------------------------------------------------ primitives
    def panel(self, box, fill=(255, 255, 255), alpha=0.88, r=10, outline=None):
        s = self.s
        self.d.rounded_rectangle(box, radius=int(r * s), fill=_rgba(fill, alpha),
                                 outline=None if outline is None else _rgba(outline, alpha), width=max(1, int(2 * s)))

    def text(self, xy, txt, size, weight="Semibold", color=INK, alpha=1.0, anchor="la"):
        self.d.text(xy, txt, font=font(size * self.s, weight), fill=_rgba(color, alpha), anchor=anchor)

    def tsize(self, txt, size, weight="Semibold"):
        b = font(size * self.s, weight).getbbox(txt)
        return b[2] - b[0], b[3] - b[1]

    # ------------------------------------------------------------ elements
    def title(self, kicker, title, alpha=1.0):
        if alpha <= 0.01:
            return
        s = self.s
        x, y = int(48 * s), int(40 * s)
        tw, th = self.tsize(title, 44, "Bold")
        kw, kh = self.tsize(kicker.upper(), 19, "Bold")
        w = max(tw, kw) + int(56 * s)
        self.panel((x, y, x + w, y + int(108 * s)), alpha=0.86 * alpha)
        self.d.rectangle((x, y, x + int(7 * s), y + int(108 * s)), fill=_rgba(ACCENT, alpha))
        self.text((x + int(30 * s), y + int(18 * s)), kicker.upper(), 19, "Bold", ACCENT, alpha)
        self.text((x + int(30 * s), y + int(44 * s)), title, 44, "Bold", INK, alpha)

    def label(self, p2d, txt, dx=80, dy=-60, alpha=1.0, color=ACCENT, sub=None):
        """A leader line from a projected point to a label box offset by (dx, dy) (pixels at 1080p)."""
        if alpha <= 0.01 or p2d is None:
            return
        s = self.s
        x0, y0 = p2d[0], p2d[1]
        if not (-50 < x0 < self.W + 50 and -50 < y0 < self.H + 50):
            return
        x1, y1 = x0 + dx * s, y0 + dy * s
        tw, th = self.tsize(txt, 27, "Semibold")
        sw = self.tsize(sub, 21, "Regular")[0] if sub else 0
        w = max(tw, sw) + int(30 * s)
        h = int((48 if not sub else 78) * s)
        bx0 = x1 if dx >= 0 else x1 - w
        by0 = y1 - h / 2
        # keep it on screen
        bx0 = min(max(bx0, 10 * s), self.W - w - 10 * s)
        by0 = min(max(by0, 10 * s), self.H - h - 10 * s)
        ax = bx0 if dx >= 0 else bx0 + w
        ay = by0 + h / 2
        self.d.line((x0, y0, ax, ay), fill=_rgba(color, alpha), width=max(2, int(3 * s)))
        r = 7 * s
        self.d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=_rgba((255, 255, 255), alpha),
                       outline=_rgba(color, alpha), width=max(2, int(3 * s)))
        self.panel((bx0, by0, bx0 + w, by0 + h), alpha=0.92 * alpha, r=8)
        self.d.rectangle((bx0, by0, bx0 + int(5 * s), by0 + h), fill=_rgba(color, alpha))
        self.text((bx0 + int(17 * s), by0 + int(9 * s)), txt, 27, "Semibold", INK, alpha)
        if sub:
            self.text((bx0 + int(17 * s), by0 + int(45 * s)), sub, 21, "Regular", SUB, alpha)

    def badge(self, txt, alpha=1.0, slot=0, color=(30, 36, 46)):
        if alpha <= 0.01:
            return
        s = self.s
        tw, th = self.tsize(txt, 24, "Bold")
        w, h = tw + int(36 * s), int(46 * s)
        x1 = self.W - int(48 * s)
        y0 = int(44 * s) + slot * int(58 * s)
        self.panel((x1 - w, y0, x1, y0 + h), fill=color, alpha=0.86 * alpha, r=23)
        self.text((x1 - w / 2, y0 + h / 2), txt, 24, "Bold", (255, 255, 255), alpha, anchor="mm")

    def caption(self, txt, alpha=1.0):
        """A one-line key point at the bottom centre."""
        if alpha <= 0.01 or not txt:
            return
        s = self.s
        tw, th = self.tsize(txt, 30, "Semibold")
        w, h = tw + int(60 * s), int(62 * s)
        x0 = (self.W - w) / 2
        y0 = self.H - int(96 * s)
        self.panel((x0, y0, x0 + w, y0 + h), fill=(20, 26, 36), alpha=0.80 * alpha, r=12)
        self.text((self.W / 2, y0 + h / 2), txt, 30, "Semibold", (255, 255, 255), alpha, anchor="mm")

    def inset(self, plan, title, alpha=1.0, w=560, h=372, stats=None):
        """Plan view in the lower-right corner."""
        if alpha <= 0.01:
            return
        s = self.s
        W, H = int(w * s), int(h * s)
        x0 = self.W - W - int(40 * s)
        y0 = self.H - H - int(40 * s)
        self.panel((x0, y0, x0 + W, y0 + H), alpha=0.90 * alpha, r=12)
        self.text((x0 + int(20 * s), y0 + int(14 * s)), title, 23, "Bold", INK, alpha)
        top = y0 + int(50 * s)
        bottom = y0 + H - int((48 if stats else 16) * s)
        draw_plan(self.d, plan, (x0 + int(16 * s), top, x0 + W - int(16 * s), bottom), s, alpha)
        if stats:
            self.text((x0 + int(20 * s), y0 + H - int(38 * s)), stats, 21, "Semibold", SUB, alpha)

    def fade(self, color=(0, 0, 0), a=1.0):
        if a > 0.001:
            self.d.rectangle((0, 0, self.W, self.H), fill=_rgba(color, a))


# ---------------------------------------------------------------- plan views
def draw_plan(d, plan, box, s, alpha=1.0):
    """plan: dict(systems=[(x0,y0,x1,y1,face)], gantries=[...], rails=[...], lanes=[...], bounds=(x0,y0,x1,y1)).
    face: 'S' (operating face on the low-y side) or 'N'. World +y is drawn upwards (back of the hall at the top)."""
    bx0, by0, bx1, by1 = plan["bounds"]
    X0, Y0, X1, Y1 = box
    sc = min((X1 - X0) / (bx1 - bx0), (Y1 - Y0) / (by1 - by0))
    ox = X0 + ((X1 - X0) - sc * (bx1 - bx0)) / 2
    oy = Y0 + ((Y1 - Y0) - sc * (by1 - by0)) / 2

    def P(x, y):
        return ox + (x - bx0) * sc, oy + (by1 - y) * sc

    # back wall
    if plan.get("wall") is not None:
        wy = plan["wall"]
        a, b = P(bx0, wy), P(bx1, wy)
        d.line((a[0], a[1], b[0], b[1]), fill=_rgba((120, 128, 140), alpha), width=max(2, int(4 * s)))
    for (x0, y0, x1, y1) in plan.get("lanes", []):
        a, b = P(x0, y0), P(x1, y1)
        d.line((a[0], a[1], b[0], b[1]), fill=_rgba(CYAN, alpha), width=max(1, int(3 * s)))
    for (x0, y0, x1, y1, face) in plan["systems"]:
        a, b = P(x0, y1), P(x1, y0)
        d.rectangle((a[0], a[1], b[0], b[1]), fill=_rgba((60, 92, 150), alpha), outline=_rgba((30, 50, 90), alpha))
        fy = y0 if face == "S" else y1
        p, q = P(x0, fy), P(x1, fy)
        d.line((p[0], p[1], q[0], q[1]), fill=_rgba(GREEN, alpha), width=max(2, int(5 * s)))
    for (x0, x1, y) in plan.get("rails", []):
        a, b = P(x0, y), P(x1, y)
        d.line((a[0], a[1], b[0], b[1]), fill=_rgba(YELLOW, alpha), width=max(2, int(4 * s)))
    for g in plan.get("gantries", []):
        x0, y0, x1, y1 = g
        a, b = P(x0, max(y0, y1)), P(x1, min(y0, y1))
        if abs(b[1] - a[1]) < 4 * s:
            a = (a[0], a[1] - 3 * s)
            b = (b[0], b[1] + 3 * s)
        # ImageDraw replaces pixels instead of blending them, so a translucent fill would punch a hole in the
        # panel and let the scene show through: use an opaque tint instead.
        tint = tuple(int(0.35 * c + 0.65 * 255) for c in ORANGE)
        d.rectangle((a[0], a[1], b[0], b[1]), outline=_rgba(ORANGE, alpha), width=max(2, int(4 * s)),
                    fill=_rgba(tint, alpha))


def plan_from_layout(L):
    """Plan dict from a world.Layout."""
    return L.plan()
