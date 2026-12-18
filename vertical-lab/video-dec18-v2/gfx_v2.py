"""Drawing helpers for v2's graphics and overlays (issue 577): a 2x-supersampled PIL canvas in 1920 x 1080 units,
Lato text, rounded boxes, tags, easing. Deterministic: the same t always gives the same pixels.

Text sizes follow the storyboard's rule: 56 px is the smallest (28 pt on a 13.33 x 7.5 in slide shown at 1080p),
titles 80 px. Colors: a dark
surface for the graphics (#10141B, v1's panel surface), the automated lab in blue and the conventional lab in orange
(validated with the dataviz skill's validate_palette.js, dark mode, on #10141B: all checks pass), text in light inks.
"""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

W, H, SS = 1920, 1080, 2
FONT_DIR = "/usr/share/fonts/truetype/lato/"
BG = (16, 20, 27)
INK = (239, 241, 244)          # primary text
INK2 = (176, 184, 194)         # secondary text
INK3 = (120, 128, 140)         # recessive (axes, gray nodes)
LINE = (74, 82, 94)
NODE = (31, 39, 51)
AUTO = (51, 140, 237)          # automated (vertical) lab, #338ced
CONV = (231, 102, 36)          # conventional lab, #e76624
LIT = (255, 196, 64)           # a node being evaluated (an accent, not a status color)
REAL_TAG = (46, 160, 67)
SIM_TAG = (60, 70, 84)
MIN_PX = 56                    # 28 pt on a 13.33 x 7.5 in slide shown at 1080p


@lru_cache(maxsize=None)
def font(px: float, weight: str = "Semibold"):
    return ImageFont.truetype(FONT_DIR + f"Lato-{weight}.ttf", max(1, int(round(px * SS))))


def ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def ramp(t: float, t0: float, t1: float) -> float:
    return ease((t - t0) / max(1e-9, t1 - t0))


def fade(t: float, t0: float, t1: float, f: float = 0.35) -> float:
    """1 inside [t0, t1], easing in and out over f seconds."""
    if t < t0 or t > t1:
        return 0.0
    return min(ramp(t, t0, t0 + f), 1.0 - ramp(t, t1 - f, t1))


def mix(a, b, u):
    return tuple(int(round(a[i] + (b[i] - a[i]) * u)) for i in range(len(a)))


class Canvas:
    """RGBA canvas in 1920 x 1080 units, drawn at SS x and reduced on .image()."""

    def __init__(self, bg=None, w=W, h=H):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * SS, h * SS), (*bg, 255) if bg else (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def s(self, *v):
        return [x * SS for x in v]

    def _draw(self, opaque, bbox, fn):
        """fn(draw, dx, dy) draws with its points shifted by (dx, dy). PIL's drawing on an RGBA image replaces
        pixels, alpha included, instead of blending over them, so a translucent shape would punch a hole in a
        panel (and on an opaque canvas flattened to RGB it would come out at full strength). Opaque shapes go
        straight onto the canvas; translucent ones onto a layer the size of their box, composited over it."""
        if opaque:
            fn(self.d, 0, 0)
            return
        x0, y0 = max(0, int(bbox[0]) - 4), max(0, int(bbox[1]) - 4)
        x1, y1 = min(self.im.width, int(bbox[2]) + 5), min(self.im.height, int(bbox[3]) + 5)
        if x1 <= x0 or y1 <= y0:
            return
        layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer, "RGBA"), -x0, -y0)
        self.im.alpha_composite(layer, (x0, y0))

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=2, r=0, a=1.0):
        if a <= 0:
            return
        f = (*fill[:3], int(255 * a * (fill[3] / 255 if len(fill) > 3 else 1))) if fill else None
        o = (*outline[:3], int(255 * a * (outline[3] / 255 if len(outline) > 3 else 1))) if outline else None
        bx = self.s(x0, y0, x1, y1)
        pw = width * SS
        self._draw((f is None or f[3] >= 255) and (o is None or o[3] >= 255),
                   (bx[0] - pw, bx[1] - pw, bx[2] + pw, bx[3] + pw),
                   lambda d, dx, dy: d.rounded_rectangle([bx[0] + dx, bx[1] + dy, bx[2] + dx, bx[3] + dy],
                                                         radius=r * SS, fill=f, outline=o, width=int(width * SS)))

    def line(self, pts, color, width=2, a=1.0):
        if a <= 0 or len(pts) < 2:
            return
        P = [(x * SS, y * SS) for x, y in pts]
        col, w = (*color[:3], int(255 * a)), int(width * SS)
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        self._draw(col[3] >= 255, (min(xs) - w, min(ys) - w, max(xs) + w, max(ys) + w),
                   lambda d, dx, dy: d.line([(x + dx, y + dy) for x, y in P], fill=col, width=w, joint="curve"))

    def poly(self, pts, fill, a=1.0):
        if a <= 0 or len(pts) < 3:
            return
        P = [(x * SS, y * SS) for x, y in pts]
        col = (*fill[:3], int(255 * a))
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        self._draw(col[3] >= 255, (min(xs), min(ys), max(xs), max(ys)),
                   lambda d, dx, dy: d.polygon([(x + dx, y + dy) for x, y in P], fill=col))

    def circle(self, x, y, r, fill=None, outline=None, width=2, a=1.0):
        if a <= 0:
            return
        f = (*fill[:3], int(255 * a)) if fill else None
        o = (*outline[:3], int(255 * a)) if outline else None
        bx = self.s(x - r, y - r, x + r, y + r)
        pw = width * SS
        self._draw(a >= 1.0, (bx[0] - pw, bx[1] - pw, bx[2] + pw, bx[3] + pw),
                   lambda d, dx, dy: d.ellipse([bx[0] + dx, bx[1] + dy, bx[2] + dx, bx[3] + dy],
                                               fill=f, outline=o, width=int(width * SS)))

    def text(self, x, y, s, px=MIN_PX, color=INK, weight="Semibold", anchor="la", a=1.0):
        """anchor as PIL's: l/m/r then a/m/s/d (ascender, middle, baseline, descender)."""
        if a <= 0 or not s:
            return
        fn, col = font(px, weight), (*color[:3], int(255 * a))
        self._draw(col[3] >= 255, self.d.textbbox((x * SS, y * SS), s, font=fn, anchor=anchor),
                   lambda d, dx, dy: d.text((x * SS + dx, y * SS + dy), s, font=fn, fill=col, anchor=anchor))

    def text_w(self, s, px=MIN_PX, weight="Semibold"):
        b = font(px, weight).getbbox(s)
        return (b[2] - b[0]) / SS

    def paste(self, img: Image.Image, x, y, a=1.0):
        """Paste an RGBA/RGB image (already at 1x scale) at (x, y) in 1x units, scaled up to SS."""
        im = img.convert("RGBA").resize((img.width * SS, img.height * SS), Image.LANCZOS)
        if a < 1.0:
            al = im.getchannel("A").point(lambda v: int(v * a))
            im.putalpha(al)
        self.im.alpha_composite(im, (int(x * SS), int(y * SS)))

    def image(self) -> Image.Image:
        return self.im.resize((self.w, self.h), Image.LANCZOS)


def tag(c: Canvas, label: str, a: float = 1.0):
    """The corner tag: "Simulated", "Real" or "Render", top right, 37 px."""
    if not label or a <= 0:
        return
    col = REAL_TAG if label.startswith("Real") else SIM_TAG
    w = c.text_w(label, 56, "Bold") + 40
    x1, y0 = W - 24, 22
    c.rect(x1 - w, y0, x1, y0 + 76, fill=(*col, 235), r=12, a=a)
    c.text(x1 - w / 2, y0 + 38, label, 56, INK, "Bold", anchor="mm", a=a)


def pow10(c: Canvas, x, y, exp: int, px: float, color=INK, a=1.0, anchor_center=True, suffix=""):
    """'10' with a raised exponent, then an optional suffix, centered on x (baseline y)."""
    base, ex = "10", str(exp)
    wb = c.text_w(base, px, "Bold")
    we = c.text_w(ex, px * 0.55, "Bold")
    ws = c.text_w(suffix, px * 0.42, "Semibold") if suffix else 0
    gap = px * 0.18 if suffix else 0
    x0 = x - (wb + we + gap + ws) / 2 if anchor_center else x
    c.text(x0, y, base, px, color, "Bold", anchor="ls", a=a)
    c.text(x0 + wb + 2, y - px * 0.42, ex, px * 0.55, color, "Bold", anchor="ls", a=a)
    if suffix:
        c.text(x0 + wb + we + gap, y, suffix, px * 0.42, INK2, "Semibold", anchor="ls", a=a)


def bezier(p0, p1, n=24):
    """A horizontal S-curve from p0 to p1 (for edges)."""
    (x0, y0), (x1, y1) = p0, p1
    dx = (x1 - x0) * 0.5
    c0, c1 = (x0 + dx, y0), (x1 - dx, y1)
    out = []
    for i in range(n + 1):
        u = i / n
        a, b, cc, d = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        out.append((a * x0 + b * c0[0] + cc * c1[0] + d * x1, a * y0 + b * c0[1] + cc * c1[1] + d * y1))
    return out


def lerp_pts(pts, u):
    """The point a fraction u along a polyline."""
    if u <= 0:
        return pts[0]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(seg) * min(1.0, u)
    for i, s in enumerate(seg):
        if L <= s:
            f = L / s if s else 0
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        L -= s
    return pts[-1]
