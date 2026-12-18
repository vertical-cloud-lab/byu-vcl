"""The v2 Dec 18 video's 2D pictures (issue 577), deterministic in t:

* frame(t): the full-frame graphics, 1920 x 1080 RGB, for W1 (printed rocket hardware), W2 (the periodic table), W3
  (the cost of one try, then the size of the space), H1 (ultrasonic against gas), H2 (network_v2.py's hero graphic)
  and the real SEM image at the end of L6. None in the 3D shots.
* overlay(t): what goes over a rendered lab frame, 1920 x 1080 RGBA: the Simulated tag, the network inset with the
  node at work and its name, the day counter, the evaluation counts, the two charts, the number cards, L5's part labels
  and the end card.

Text is 56 px or larger everywhere (28 pt at 1080p), one number or one curve arriving at a time, "Simulated" on every
lab and twin frame and "Real" on real photos and footage. Numbers come from twin_v2.json (round 6c, PR 427's rows)
and ../video-dec18/twin_track.json; images from assets/ and ../out/footage/ (credits in assets/credits.json and
../out/footage/manifest.json).

    python3 graphics_v2.py --stills      # stills/gfx_t*.png and ovl_t*.png at a few times per shot (the repo keeps JPEGs of the gfx ones)
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gfx_v2 as G  # noqa: E402
from gfx_v2 import AUTO, BG, CONV, INK, INK2, INK3, LINE, LIT, NODE, W, H, Canvas, ease, fade, mix, ramp  # noqa
import network_v2 as NW  # noqa: E402
from program_v2 import L6_EDM_END, L6_PULL_END  # noqa: E402  (L6: the tensile beat, then the real SEM image)

LAB = HERE.parent
FOOT = LAB / "out" / "footage"
ASSETS = HERE / "assets"
SHOTS = json.loads((HERE / "shots_v2.json").read_text())
SPAN = {s["id"]: (s["start"], s["end"]) for s in SHOTS["shots"]}
TWIN = json.loads((HERE / "twin_v2.json").read_text())
TRACK = json.loads((LAB / "video-dec18" / "twin_track.json").read_text())
GRAPHIC = ("W1", "W2", "W3", "H1", "H2")
RED = (226, 74, 60)                    # the import-reliance ring (W2 only)
ELEM = (58, 112, 146)                  # an element found in aluminum alloys (W2 only)
FPS = 30


def shot_at(t):
    for s in SHOTS["shots"]:
        if s["start"] <= t < s["end"]:
            return s["id"]
    return SHOTS["shots"][-1]["id"]


def is_graphic(t):
    return shot_at(t) in GRAPHIC or (shot_at(t) == "L6" and t >= L6_PULL_END)


# ------------------------------------------------------------------------------------------------------ images
@lru_cache(maxsize=None)
def img(path: str, crop: tuple | None = None) -> Image.Image:
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    return im


def ken_burns(c: Canvas, im: Image.Image, zoom: float, cx: float, cy: float, a: float = 1.0, box=(0, 0, W, H)):
    """Fill `box` with `im` scaled to cover it, times `zoom`, centred on (cx, cy) in the image's 0-1 coordinates."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    s = max(bw / im.width, bh / im.height) * zoom
    vw, vh = bw / s, bh / s                       # the visible window in image pixels
    left = min(max(cx * im.width - vw / 2, 0), im.width - vw)
    top = min(max(cy * im.height - vh / 2, 0), im.height - vh)
    win = im.resize((int(round(bw)), int(round(bh))), Image.LANCZOS, box=(left, top, left + vw, top + vh))
    c.paste(win, x0, y0, a=a)


def band(c: Canvas, y0, y1, a=0.75, up=False):
    """A dark gradient band for text over a photo (transparent at the top edge unless `up`), in one pass: drawn as 24
    strips overlapping by a pixel, it darkened where they met, a line every 14 px across the photo (r1-r14)."""
    h = max(1, int(round(y1 - y0)))
    u = np.linspace(0.0, 1.0, h)
    f = (1 - u) if up else u
    al = np.clip(255.0 * a * f, 0, 255).astype(np.uint8)
    img = Image.new("RGBA", (W, h), (*BG, 0))
    img.putalpha(Image.fromarray(np.repeat(al[:, None], W, axis=1)))
    c.paste(img, 0, y0)


def text_box(c: Canvas, x, y, s, px, color=INK, weight="Semibold", anchor="la", a=1.0, pad=16, bg_a=0.82):
    """Text on a dark rounded box (anchor as PIL's, of the text)."""
    if a <= 0:
        return
    w = c.text_w(s, px, weight)
    h = px * 1.2
    ax, ay = anchor[0], anchor[1]
    x0 = x - (w / 2 if ax == "m" else w if ax == "r" else 0)
    y0 = y - (h / 2 if ay == "m" else 0 if ay == "a" else h * 0.8)
    c.rect(x0 - pad, y0 - pad * 0.6, x0 + w + pad, y0 + h + pad * 0.4, fill=(*BG, 255), r=12, a=a * bg_a)
    c.text(x0, y0, s, px, color, weight, anchor="la", a=a)


# ------------------------------------------------------------------------------------------------------ W1
def w1(t):
    c = Canvas(bg=BG)
    a_photo = 1.0 - ramp(t, 5.3, 5.9)
    if a_photo > 0:
        ken_burns(c, img(str(ASSETS / "nasa_msfc_1500693_zbaffle.jpg")), 1.0 + 0.06 * ramp(t, 0.0, 5.9),
                  0.36, 0.62, a=1.0)
    a_scan = min(ramp(t, 5.3, 5.9), 1.0 - ramp(t, 7.9, 8.5))
    if a_scan > 0:
        ken_burns(c, img(str(ASSETS / "nasa_pogo_zbaffle_scan_2013.jpg")), 1.08, 0.42 + 0.16 * ramp(t, 5.3, 8.5),
                  0.5, a=a_scan)
    a_ren = min(ramp(t, 7.9, 8.5), 1.0 - ramp(t, 10.45, 10.95))      # out to the dark that W2 fades in from
    if a_ren > 0:
        ren = img(str(ASSETS / "render_rs25_pogo_zbaffle.png"), (95, 95, 1230, 528))   # the two views, no text
        z = 1.0 + 0.06 * ramp(t, 7.9, 11.0)
        w = int(1240 * z)
        h = int(w * ren.height / ren.width)
        x0, y0 = (W - w) / 2, 330 + (700 - h) / 2
        c.rect(x0 - 30, y0 - 30, x0 + w + 30, y0 + h + 30, fill=(250, 250, 250), r=24, a=a_ren)
        c.paste(ren.resize((w, h), Image.LANCZOS), x0, y0, a=a_ren)
    # the text at the top, over a dark band, so the part (low in each picture) stays in view
    band(c, 0, 330, a=0.92, up=True)
    c.text(W / 2, 175, "A vertical lab for alloy discovery", 80, INK, "Bold", anchor="ms", a=fade(t, 0.4, 4.4))
    a_n = fade(t, 4.6, 10.6)
    c.text(W / 2, 170, "127 welds  →  4", 120, INK, "Bold", anchor="ms", a=a_n)
    c.text(W / 2, 255, "printed RS-25 pogo Z-baffle", 56, INK2, "Semibold", anchor="ms", a=a_n)
    a_cr = 1.0 - ramp(t, 7.9, 8.5)
    text_box(c, 40, H - 36, "NASA/MSFC", 56, INK2, "Semibold", anchor="ls", a=a_cr, bg_a=0.7)
    G.tag(c, "Real", a=1.0 - ramp(t, 7.9, 8.5))
    G.tag(c, "Render", a=a_ren)
    return c.image()


# ------------------------------------------------------------------------------------------------------ W2
PT = [
    "H,,,,,,,,,,,,,,,,,He", "Li,Be,,,,,,,,,,,B,C,N,O,F,Ne", "Na,Mg,,,,,,,,,,,Al,Si,P,S,Cl,Ar",
    "K,Ca,Sc,Ti,V,Cr,Mn,Fe,Co,Ni,Cu,Zn,Ga,Ge,As,Se,Br,Kr", "Rb,Sr,Y,Zr,Nb,Mo,Tc,Ru,Rh,Pd,Ag,Cd,In,Sn,Sb,Te,I,Xe",
    "Cs,Ba,,Hf,Ta,W,Re,Os,Ir,Pt,Au,Hg,Tl,Pb,Bi,Po,At,Rn", "Fr,Ra,,Rf,Db,Sg,Bh,Hs,Mt,Ds,Rg,Cn,Nh,Fl,Mc,Lv,Ts,Og",
    ",,La,Ce,Pr,Nd,Pm,Sm,Eu,Gd,Tb,Dy,Ho,Er,Tm,Yb,Lu,", ",,Ac,Th,Pa,U,Np,Pu,Am,Cm,Bk,Cf,Es,Fm,Md,No,Lr,"]
AL_ALLOY = ["Li", "Be", "B", "Na", "Mg", "Al", "Si", "Ca", "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn",
            "Ga", "Sr", "Y", "Zr", "Ag", "Sn", "Sb", "La", "Ce", "Er", "Pb", "Bi"]          # 30, in atomic order
IMPORTED = ["Sc", "Ti", "Mn", "Ga", "Sr", "Y", "Sb", "Bi"]       # >= 80 % net import reliance (USGS MCS 2026)


def pt_cells():
    pitch, cell = 88.0, 82.0
    x0 = (W - (18 * pitch - (pitch - cell))) / 2
    y0 = 128.0
    out = {}
    for r, row in enumerate(PT):
        for col, sym in enumerate(row.split(",")):
            if not sym:
                continue
            y = y0 + r * pitch + (26.0 if r >= 7 else 0.0)
            out[sym] = (x0 + col * pitch, y, x0 + col * pitch + cell, y + cell)
    return out


def w2(t):
    cells = pt_cells()
    # the camera: a slow 4 % push-in, then into scandium from the word itself (about 17.2 s) to 21.5 s
    zs = 1.0 + 0.04 * ramp(t, 11.0, 17.4)
    sc_c = ((cells["Sc"][0] + cells["Sc"][2]) / 2, (cells["Sc"][1] + cells["Sc"][3]) / 2)
    u = ramp(t, 17.4, 21.5)
    z = zs * (1 + 1.6 * u)
    cx = W / 2 + (sc_c[0] - W / 2) * u
    cy = H / 2 + (sc_c[1] - H / 2) * u
    c = Canvas(bg=BG)

    def P(x, y):
        return (x - cx) * z + W / 2, (y - cy) * z + H / 2
    a_tab = ramp(t, 11.0, 12.0)
    for sym, (x0, y0, x1, y1) in cells.items():
        (a0, b0), (a1, b1) = P(x0, y0), P(x1, y1)
        if a1 < -10 or a0 > W + 10 or b1 < -10 or b0 > H + 10:
            continue
        on = 0.0
        if sym in AL_ALLOY:
            on = ramp(t, 12.0 + 0.05 * AL_ALLOY.index(sym), 12.4 + 0.05 * AL_ALLOY.index(sym))
        fill = mix(NODE, ELEM, on)
        c.rect(a0, b0, a1, b1, fill=fill, outline=mix((52, 60, 72), (120, 170, 200), on), width=1.5, r=6 * z,
               a=a_tab)
        c.text((a0 + a1) / 2, (b0 + b1) / 2 + 2 * z, sym, 56 * z * 0.98, mix(INK3, INK, on), "Bold", anchor="mm",
               a=a_tab)
        if sym in IMPORTED:
            k = IMPORTED.index(sym)
            r_on = ramp(t, 14.4 + 0.32 * k, 14.8 + 0.32 * k)
            if r_on > 0:
                g = 7 * z
                c.rect(a0 - g, b0 - g, a1 + g, b1 + g, outline=RED, width=7 * z * 0.9, r=10 * z, a=r_on)
    a_cap = fade(t, 11.3, 21.7) * (1 - ramp(t, 17.4, 18.0))
    # caption at the top; the legend in the table's empty top middle (rows 1-3, columns 3-12)
    c.text(W / 2, 92, "Elements in aluminum alloys", 64, INK, "Bold", anchor="ms", a=a_cap)
    a_leg = fade(t, 14.2, 21.7) * (1 - ramp(t, 17.4, 18.0))
    lx = cells["Sc"][0] + 40
    ly = cells["H"][1] + 30                       # the empty top middle: rows 1-3, columns 3-12
    c.rect(lx + 8, ly + 8, lx + 74, ly + 74, outline=RED, width=7, r=10, a=a_leg)
    c.text(lx + 104, ly + 12, "80 % or more imported", 56, INK, "Semibold", anchor="la", a=a_leg)
    c.text(lx + 104, ly + 86, "(US, 2025)", 56, INK2, "Semibold", anchor="la", a=a_leg)
    return c.image()


# ------------------------------------------------------------------------------------------------------ W3
def person(c, x, y_feet, h_px, a=1.0, color=INK2):
    r = h_px * 0.075
    c.circle(x, y_feet - h_px + r, r, fill=color, a=a)
    c.line([(x, y_feet - h_px + 2 * r), (x, y_feet - h_px * 0.42)], color, width=h_px * 0.07, a=a)
    c.line([(x - h_px * 0.15, y_feet - h_px * 0.72), (x, y_feet - h_px * 0.78), (x + h_px * 0.15, y_feet - h_px * 0.72)],
           color, width=h_px * 0.05, a=a)
    c.line([(x - h_px * 0.1, y_feet), (x, y_feet - h_px * 0.44), (x + h_px * 0.1, y_feet)], color, width=h_px * 0.06,
           a=a)


def w3(t):
    c = Canvas(bg=BG)
    if t < 27.35:
        # a gas atomizer for 50 kg melts: about 8.5 m from the floor to the top of the melt chamber, beside a
        # 1.75 m person; the view pans up the tower (px per m 150)
        k = 150.0
        pan = ramp(t, 22.0, 27.0)
        ground = 1000.0 + 600.0 * pan
        X = 560.0

        def Y(m):
            return ground - m * k
        a = fade(t, 22.0, 27.35, 0.3)
        col, fill = (150, 160, 172), (40, 48, 60)
        c.rect(0, Y(0), W, Y(0) + 6, fill=LINE, a=a)
        c.rect(X - 75, Y(0.9), X + 75, Y(0), fill=fill, outline=col, width=3, a=a)                  # the can
        c.poly([(X - 120, Y(1.9)), (X + 120, Y(1.9)), (X + 22, Y(0.9)), (X - 22, Y(0.9))], (56, 66, 80), a=a)
        c.rect(X - 120, Y(6.8), X + 120, Y(1.9), fill=fill, outline=col, width=3, a=a)               # the tower
        c.rect(X - 200, Y(8.5), X + 200, Y(6.9), fill=(54, 62, 76), outline=col, width=3, r=10, a=a)  # melt chamber
        c.rect(X - 260, Y(7.0), X + 260, Y(6.85), fill=(70, 78, 92), a=a)                            # platform
        for i in range(9):                                                                          # its ladder
            c.line([(X + 250, Y(i * 0.75)), (X + 300, Y(i * 0.75))], col, width=3, a=a)
        c.line([(X + 250, Y(0)), (X + 250, Y(6.85))], col, width=3, a=a)
        c.line([(X + 300, Y(0)), (X + 300, Y(6.85))], col, width=3, a=a)
        c.line([(X + 120, Y(1.4)), (X + 420, Y(1.4)), (X + 420, Y(0.4))], col, width=8, a=a)        # to a cyclone
        c.poly([(X + 360, Y(0.4)), (X + 480, Y(0.4)), (X + 440, Y(0)), (X + 400, Y(0))], (56, 66, 80), a=a)
        person(c, X - 330, Y(0), 1.75 * k, a=a)
        # the plume inside the tower, below the nozzle at 6.8 m
        rng = np.random.default_rng(3)
        for i in range(90):
            f = rng.random()
            yy = 6.6 - f * 4.0
            xx = (rng.random() - 0.5) * 2 * (16 + f * 95)
            c.circle(X + xx, Y(yy), 3.5, fill=(200, 205, 212), a=a * 0.6)
        # the numbers, one at a time
        for (t0, t1, big, small) in ((22.4, 24.9, "≥ 50 kg", "melted for every composition"),
                                     (25.0, 27.3, "≈ $25,000", "for every composition")):
            aa = fade(t, t0, t1)
            c.text(1380, 470, big, 120, INK, "Bold", anchor="ms", a=aa)
            c.text(1380, 560, small, 56, INK2, "Semibold", anchor="ms", a=aa)
        c.text(X - 330, Y(0) + 70, "1.75 m", 56, INK2, "Semibold", anchor="ms", a=a * (1 - pan))
        return c.image()
    # 27.4-31.5: a field of compositions, zooming out until it is a haze
    u = ramp(t, 27.4, 31.4)
    pitch = 120.0 * math.exp(-u * math.log(120.0 / 1.2))
    a_f = fade(t, 27.35, 31.5, 0.25)
    # the dots until they are too dense to draw one by one (8.6 px apart, about 29,000 of them), crossfading from 20 px
    # (29.15-29.55 s) into a haze of the same hue, so the field never drops to an empty frame (it did for one at 29.57 s)
    k_dots = min(1.0, max(0.0, (pitch - 8.6) / (20.0 - 8.6)))
    if k_dots > 0:
        rng = np.random.default_rng(11)
        n_x = int(W / pitch) + 3
        n_y = int(H / pitch) + 3
        ox = (W / 2) % pitch
        oy = (H / 2) % pitch
        r = max(1.2, pitch * 0.18)
        jit = rng.random((n_y, n_x))
        for j in range(n_y):
            for i in range(n_x):
                v = 0.35 + 0.65 * jit[j % jit.shape[0], i % jit.shape[1]]
                c.circle(ox + (i - 1) * pitch, oy + (j - 1) * pitch, r, fill=mix(BG, (140, 168, 196), v),
                         a=a_f * k_dots)
    k_haze = min(1.0, max(0.0, (20.0 - pitch) / (20.0 - 4.0)))
    if k_haze > 0:
        haze = Image.effect_noise((W, H), 40).filter(ImageFilter.GaussianBlur(1.2))
        arr = np.asarray(haze, float) / 255.0
        rgb = np.stack([BG[i] + (np.array((140, 168, 196))[i] - BG[i]) * (0.25 + 0.35 * arr) for i in range(3)],
                       axis=2)
        c.paste(Image.fromarray(rgb.clip(0, 255).astype(np.uint8)), 0, 0, a=a_f * k_haze)
    c.rect(330, 300, W - 330, 760, fill=(*BG, 255), r=28, a=0.86 * a_f)
    a1 = fade(t, 27.4, 29.4)
    G.pow10(c, W / 2, 560, 14, 150, INK, a=a1, suffix="  compositions")
    c.text(W / 2, 680, "15 additions to Al, ≤ 5 wt % in all, 0.1 wt % steps", 56, INK2, anchor="ms", a=a1)
    a2 = fade(t, 29.5, 31.4)
    G.pow10(c, W / 2, 560, 38, 150, INK, a=a2, suffix="  with print settings")
    c.text(W / 2, 680, "20+ process parameters", 56, INK2, anchor="ms", a=a2)
    return c.image()


# ------------------------------------------------------------------------------------------------------ H1
@lru_cache(maxsize=1)
def pour_frames():
    """nab_pour1.mp4 (the lab's own ultrasonic atomizer, run k7m2q9), every frame, as RGB images."""
    out = Path("/tmp/v2/pour")
    out.mkdir(parents=True, exist_ok=True)
    if not any(out.glob("f_*.png")):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(FOOT / "nab_pour1.mp4"), "-vf", "fps=30",
                        str(out / "f_%04d.png")], check=True)
    return sorted(out.glob("f_*.png"))


def h1(t):
    c = Canvas(bg=BG)
    a = fade(t, 31.5, 46.5, 0.3)
    mid = W / 2
    c.line([(mid, 60), (mid, 1020)], LINE, width=2, a=a)
    c.text(mid / 2, 96, "Ultrasonic", 72, INK, "Bold", anchor="ms", a=fade(t, 31.8, 46.2))
    c.text(mid + mid / 2, 96, "Gas", 72, INK, "Bold", anchor="ms", a=fade(t, 31.8, 46.2))
    # left: the lab's footage at 0.49x, so its 7.5 s span the shot without a loop (at 0.6x it jumped back at 43.9 s),
    # with a slow push-in; beside it the drawn principle
    fr = pour_frames()
    ft = min((t - 31.5) * 0.49, len(fr) / 30.0 - 0.05)
    im = Image.open(fr[min(len(fr) - 1, int(ft * 30))]).convert("RGB")
    bx = (70, 150, 70 + 352, 150 + 624)
    c.rect(bx[0] - 4, bx[1] - 4, bx[2] + 4, bx[3] + 4, fill=(60, 66, 76), r=10, a=a)
    ken_burns(c, im, 1.0 + 0.06 * ramp(t, 31.5, 46.5), 0.5, 0.55, a=a, box=bx)
    tw = c.text_w("Real", 56, "Bold") + 28
    c.rect(bx[0] + 10, bx[1] + 10, bx[0] + 10 + tw, bx[1] + 82, fill=(*G.REAL_TAG, 235), r=10, a=a)
    c.text(bx[0] + 10 + tw / 2, bx[1] + 46, "Real", 56, INK, "Bold", anchor="mm", a=a)
    # the principle: melt drips from a crucible onto a plate vibrating at about 40 kHz and leaves as fine droplets
    X, top = 690.0, 170.0
    c.rect(X - 70, top, X + 70, top + 130, fill=(70, 74, 82), outline=(160, 166, 176), width=3, r=8, a=a)
    c.rect(X - 52, top + 40, X + 52, top + 118, fill=(255, 150, 40), r=6, a=a)
    c.poly([(X - 18, top + 130), (X + 18, top + 130), (X + 4, top + 160), (X - 4, top + 160)], (160, 166, 176), a=a)
    ply = 560.0
    for k in range(4):                                                    # drips falling
        f = ((t * 1.6 + k / 4) % 1.0)
        c.circle(X, top + 170 + f * (ply - top - 190), 9, fill=(255, 170, 60), a=a)
    vib = 3.0 * math.sin(2 * math.pi * 9.0 * t)
    c.rect(X - 120, ply + vib, X + 120, ply + 18 + vib, fill=(190, 196, 206), r=4, a=a)       # the plate
    c.rect(X - 28, ply + 18 + vib, X + 28, ply + 150, fill=(130, 138, 150), a=a)               # the horn
    rng = np.random.default_rng(5)
    for i in range(70):                                                   # the spray off the plate's edge
        side = -1 if i % 2 else 1
        ph = (t * 0.9 + rng.random()) % 1.0
        sx = X + side * (110 + ph * (150 + 90 * rng.random()))
        sy = ply - 10 + ph * ph * 240 - ph * (60 + 50 * rng.random())
        hot = 1.0 - ph
        c.circle(sx, sy, 4.5, fill=mix((200, 206, 214), (255, 160, 60), hot), a=a * (1 - 0.6 * ph))
    # each number while the narration names its idea: the plate's frequency during "drips onto a vibrating plate and
    # leaves as fine droplets" (37.1-40.6 s), the melt sizes during "Gas atomization needs a large melt" (40.9-43.5 s),
    # the prices during "for every composition" (43.7-44.8 s)
    c.text(X, ply + 215, "~40 kHz", 56, INK, "Semibold", anchor="ms", a=fade(t, 37.0, 39.95))   # under the horn
    # right: a gas atomizer: the melt stream falls through a ring of gas jets and breaks into a plume
    X2, top2 = 1440.0, 170.0
    c.rect(X2 - 90, top2, X2 + 90, top2 + 120, fill=(70, 74, 82), outline=(160, 166, 176), width=3, r=8, a=a)
    c.rect(X2 - 70, top2 + 30, X2 + 70, top2 + 108, fill=(255, 150, 40), r=6, a=a)
    noz = top2 + 220
    c.rect(X2 - 8, top2 + 120, X2 + 8, noz, fill=(255, 170, 60), a=a)                       # the stream
    for s in (-1, 1):
        c.rect(X2 + s * 40 - 30, noz - 22, X2 + s * 40 + 30, noz + 10, fill=(130, 138, 150), r=4, a=a)
        for k in range(5):                                                                     # the gas jets
            f = ((t * 3.0 + k / 5) % 1.0)
            c.line([(X2 + s * (70 - 50 * f), noz + 10 + 40 * f), (X2 + s * (60 - 50 * f), noz + 22 + 40 * f)],
                   (130, 190, 255), width=4, a=a * (1 - f))
    for i in range(140):                                                  # the plume
        ph = (t * 0.7 + rng.random()) % 1.0
        ang = (rng.random() - 0.5) * 0.9
        rr = 40 + ph * 520
        px_, py_ = X2 + math.sin(ang) * rr, noz + 30 + math.cos(ang) * rr
        c.circle(px_, py_, 4.0, fill=mix((200, 206, 214), (255, 160, 60), 1 - ph), a=a * (1 - 0.7 * ph))
    # the comparisons, one at a time; the gas side a beat after the ultrasonic side
    rows = ((40.0, 43.6, "100–1,000 g", "≥ 50 kg", "per run"), (43.7, 46.2, "$300–1,500", "$8,000–25,000", "per run"))
    for t0, t1, l, r, unit in rows:
        al, ar = fade(t, t0, t1), fade(t, t0 + 0.8, t1)
        c.rect(40, 812, mid - 40, 1040, fill=(26, 32, 42), r=18, a=al)
        c.rect(mid + 40, 812, W - 40, 1040, fill=(26, 32, 42), r=18, a=ar)
        c.text(mid / 2, 940, l, 100, INK, "Bold", anchor="ms", a=al)
        c.text(mid / 2, 1015, unit, 56, INK2, anchor="ms", a=al)
        c.text(mid + mid / 2, 940, r, 100, INK, "Bold", anchor="ms", a=ar)
        c.text(mid + mid / 2, 1015, unit, 56, INK2, anchor="ms", a=ar)
    return c.image()


# ------------------------------------------------------------------------------------------------------ SEM (L6)
def sem(t):
    c = Canvas(bg=BG)
    im = img(str(FOOT / "sem_c3k0n5_1.png"), (0, 0, 1536, 1000))        # the instrument's info bar cropped off
    ken_burns(c, im, 1.0 + 0.10 * ramp(t, L6_PULL_END, 120.5), 0.55, 0.48)
    band(c, 860, H, a=0.9)
    c.text(40, H - 40, "Real SEM: the lab's own Al 4047 powder", 56, INK, "Semibold", anchor="ls",
           a=fade(t, L6_PULL_END + 0.1, 120.3, 0.25))
    G.tag(c, "Real")
    return c


# ------------------------------------------------------------------------------------------------------ frames
def frame(t: float):
    """The full-frame graphic at t (RGB), or None in a 3D shot."""
    s = shot_at(t)
    if s == "W1":
        return w1(t).convert("RGB")
    if s == "W2":
        return _dip(w2(t).convert("RGB"), 1.0 - ramp(t, 21.7, 22.0))     # down to dark, as W3 comes up from it
    if s == "W3":
        return w3(t).convert("RGB")
    if s == "H1":
        return h1(t).convert("RGB")
    if s == "H2":
        return NW.draw(t).convert("RGB")
    if s == "L6" and t >= L6_PULL_END:
        c = sem(t)
        inset(c, t)
        return _dip(c.image().convert("RGB"), 1.0 - ramp(t, 120.05, 120.5))   # down to dark before the years
    return None


def _dip(im: Image.Image, k: float) -> Image.Image:
    """im faded toward the background: k = 1 is im, k = 0 is the background."""
    return im if k >= 1.0 else Image.blend(Image.new("RGB", im.size, BG), im, max(0.0, k))


# ------------------------------------------------------------------------------------------------------ overlays
# L5's labels, one at a time, from "and each shape feeds its own measurement" (101.6-103.5 s), 1.28 s each; the inset
# lights each test-part node with its label
L5_T0, L5_DT = 102.0, 1.28
L5_LABELS = [(L5_T0 + L5_DT * k, key, text) for k, (key, text) in enumerate((
    ("single_tracks", "Single tracks → melt pool"), ("thin_walls", "Thin walls → cracking"), ("cubes", "Cubes → density"),
    ("artifact", "Artifact → geometry"), ("e8_bars", "E8 bars → tensile")))]
INSET_SCHEDULE = ([(75.5, "composition"), (81.9, "ultrasonic"), (93.5, "powder_qc"), (98.5, "lpbf_here")]
                  + [(t0, key) for t0, key, _ in L5_LABELS] + [(L6_EDM_END, "tensile"), (L6_PULL_END, "microscopy")])


def inset_node(t):
    if not (75.5 <= t < 120.5):
        return None, 0.0
    node, since = None, 0.0
    for t0, n in INSET_SCHEDULE:
        if t >= t0:
            node, since = n, t0
    return node, since


@lru_cache(maxsize=64)
def _inset_img(node, pulse_q):
    return NW.draw_inset(active=node, w=560, h=200, pulse=pulse_q / 10.0)


def inset(c: Canvas, t):
    node, since = inset_node(t)
    if node is None:
        return
    pulse = max(0.0, 1.0 - (t - since) / 0.6)
    im = _inset_img(node, int(round(pulse * 10)))
    x0, y0 = W - 24 - 560, 116
    c.paste(im, x0, y0)
    label = NW.ND[node]["label"]
    w = c.text_w(label, 56, "Bold")
    c.rect(W - 24 - w - 64, y0 + 212, W - 24, y0 + 290, fill=(*BG, 255), r=12, a=0.86)
    c.rect(W - 24 - w - 46, y0 + 236, W - 24 - w - 18, y0 + 264, fill=LIT, r=4)
    c.text(W - 24 - 14, y0 + 251, label, 56, INK, "Bold", anchor="rm")


def day_counter(c: Canvas, t, a=1.0):
    import program_v2 as P2
    d = P2.ProgramV2.day(t)
    s = f"Day {int(d):,}"
    text_box(c, 48, 40, s, 80, INK, "Bold", anchor="la", a=a)


COUNT_NODES = TWIN["node_counts"]


def _counts(lab="automated"):
    """Evaluations per node by day 1095, the replay seed (twin_v2.json node_counts; null: no such step)."""
    out = {}
    for k, v in COUNT_NODES["runs"][lab]["nodes"].items():
        n = v.get("count") if isinstance(v, dict) else v
        if isinstance(n, (int, float)):
            out[k] = float(n)
    return out


@lru_cache(maxsize=1)
def counts_img():
    cn = _counts()
    return NW.draw_inset(active=None, counts=cn, w=744, h=266)


def count_panel(c: Canvas, t):
    a = fade(t, 128.6, 135.0, 0.35)
    if a <= 0:
        return
    x0, y0 = W - 24 - 744, 116
    c.paste(counts_img(), x0, y0, a=a)
    cn = _counts()
    # Scheil's count is the twin's background stream on the lab's own 256 cores (122,880 a day at 0.05 core-h each), not
    # $10 booked calls: "Scheil, $10" beside 135 million read as $1.35 billion
    calls = ((129.3, 132.1, "Scheil, in-house HPC", f"{cn.get('scheil', 0) / 1e6:,.0f} million runs"),
             (132.2, 135.0, "Gas atomization, $8k", f"{cn.get('gas', 0):,.0f} runs"))
    for t0, t1, head, val in calls:
        aa = fade(t, t0, t1, 0.25) * a
        if aa <= 0:
            continue
        c.rect(x0, y0 + 282, W - 24, y0 + 282 + 264, fill=(*BG, 255), r=14, a=0.88 * aa)
        c.text(x0 + 28, y0 + 282 + 70, head, 56, INK2, "Semibold", anchor="ls", a=aa)
        c.text(x0 + 28, y0 + 282 + 168, val, 80, INK, "Bold", anchor="ls", a=aa)
        c.text(x0 + 28, y0 + 282 + 236, "in 3 years", 56, INK2, "Semibold", anchor="ls", a=aa)


# the charts: the right 45 % (x 1056-1920)
PX0, PX1 = 1056, 1920


def panel(c: Canvas, a):
    c.rect(PX0, 0, PX1, H, fill=(*BG, 255), a=0.94 * a)
    c.line([(PX0, 0), (PX0, H)], LINE, width=2, a=a)


def right_panel(c: Canvas, t):
    """The right-hand panel under every chart and card from 134.0 s to the end card: one panel, so that the charts
    and cards hand it on without it thinning to the bright lab between them (with a panel each, it did for about
    0.5 s at 147.5 s and at 166.4 s). The end card's dim comes up as it goes (166.3-167.0 s)."""
    pa = fade(t, 134.0, 166.9, 0.4)       # up under the count panel, before the camera's reframe shows the void east
    if pa > 0:
        panel(c, pa)


def _curve(lab, metal):
    """The median of the 16 runs' best-so-far and its quartiles, per day. 0 means no result yet, so it is masked.

    The median, not the replay run (seed 11): seed 11 is the slowest of the 16 automated runs to the hardest copper
    target (857 days, against a median of 349, the number C1 shows), and its aluminum ends well above the
    conventional lab's (0.789 against 0.758) where the medians are level (0.776 and 0.772)."""
    b = TRACK["band"][lab]["best_so_far"][metal]
    f = lambda v: np.array([np.nan if (x is None or x <= 0) else float(x) for x in v])   # noqa: E731
    return f(b["p50"]), f(b["p25"]), f(b["p75"])


# Y2's two charts share one panel and its axes. Aluminum first, while the narration says both labs reach the aluminum
# targets at about the same time (its words run 135.3-141.2 s), then copper from "For copper" (141.9 s). Each has the
# median of 16 runs over the middle 8 of 16, the automated lab first, then the conventional one (one curve at a time).
BEST_SWITCH = 141.5
BEST_METALS = (   # metal, title, y range, automated draw, conventional draw
    ("aluminum", "Best aluminum alloy found", (0.60, 0.80), (135.6, 137.8), (138.0, 140.2)),
    ("copper", "Best copper alloy found", (0.60, 0.78), (141.9, 143.9), (144.0, 146.0)),
)


def best_chart(c: Canvas, t):
    a = fade(t, 135.0, 147.5, 0.4)                # on right_panel
    if a <= 0:
        return
    # the target's key sits under the title, where no curve can cover it
    for xx in range(PX0 + 62, PX0 + 140, 28):
        c.line([(xx, 246), (xx + 14, 246)], INK2, width=3, a=a)
    c.text(PX0 + 158, 265, "hardest target", 56, INK2, anchor="ls", a=a)
    x0, x1, y0, y1 = PX0 + 70, PX1 - 60, 330, 820
    X = lambda d: x0 + (x1 - x0) * d / 1095.0                 # noqa: E731
    c.line([(x0, y1), (x1, y1)], INK3, width=2, a=a)
    for k, lab in ((1, "1 yr"), (2, "2 yr"), (3, "3 yr")):
        c.line([(X(365 * k), y1), (X(365 * k), y1 + 14)], INK3, width=2, a=a)
        c.text(X(365 * k), y1 + 76, lab, 56, INK2, anchor="ms" if k < 3 else "rs", a=a)
    c.text(PX0 + 60, 965, "Bands: middle 8 of 16 runs", 56, INK2, anchor="ls", a=a)
    c.text(PX0 + 60, 1045, "Lines: median of 16 runs", 56, INK2, anchor="ls", a=a)
    for k, (metal, title, (lo, hi), draw_auto, draw_conv) in enumerate(BEST_METALS):
        # aluminum goes out over the 0.3 s before the switch, copper comes in over the 0.3 s after it
        ak = a * ((1.0 - ramp(t, BEST_SWITCH - 0.3, BEST_SWITCH)) if k == 0 else ramp(t, BEST_SWITCH, BEST_SWITCH + 0.3))
        if ak <= 0:
            continue
        _best_content(c, t, ak, metal, title, lo, hi, draw_auto, draw_conv, X, x1, y0, y1)


def _best_content(c, t, a, metal, title, lo, hi, draw_auto, draw_conv, X, x1, y0, y1):
    """One metal's title, hardest-target line, bands, lines and line names."""
    Y = lambda v: y1 - (y1 - y0) * (min(v, hi) - lo) / (hi - lo)   # noqa: E731
    c.text(PX0 + 60, 185, title, 64, INK, "Bold", anchor="ls", a=a)
    t3 = TRACK["targets"]["T3"][metal]
    for xx in np.arange(X(0), x1, 28):
        c.line([(xx, Y(t3)), (min(x1, xx + 14), Y(t3))], INK2, width=3, a=a)
    shown = []
    for lab, col, (ta, tb), name in (("vertical", AUTO, draw_auto, "Automated"),
                                     ("conventional", CONV, draw_conv, "Conventional")):
        prog = ramp(t, ta, tb)
        if prog > 0:
            line, q25, q75 = _curve(lab, metal)
            # the sweep starts at the first day with anything on the axis, so the line shows from its first frame
            d0 = int(np.argmax(np.nan_to_num(line, nan=0.0) >= lo))
            shown.append((lab, col, tb, name, line, q25, q75, max(d0 + 2, int(d0 + (1095 - d0) * prog))))
    # bands first (the middle 8 of 16 runs, from the day most runs have a result on the chart), lines over them
    for lab, col, tb, name, line, q25, q75, n in shown:
        days = [d for d in range(n + 1) if q25[d] >= lo and not np.isnan(q75[d])]
        if len(days) > 1:
            top = [(X(d), Y(q75[d])) for d in days]
            bot = [(X(d), Y(q25[d])) for d in days]
            c.poly(top + bot[::-1], col, a=a * 0.28)
    for lab, col, tb, name, line, q25, q75, n in shown:
        pts = [(X(d), Y(line[d])) for d in range(n + 1) if line[d] >= lo]
        if len(pts) > 1:
            c.line(pts, col, width=5, a=a)
    # names at the right ends, the automated one above its line and the conventional one below its band
    for lab, col, tb, name, line, q25, q75, n in shown:
        al = a * ramp(t, tb - 0.4, tb)
        yl = Y(line[1095]) - 30 if lab == "vertical" else Y(min(q25[1095], line[1095])) + 80
        w = c.text_w(name, 56, "Bold")
        c.rect(x1 - w - 72, yl - 40, x1 - w - 44, yl - 12, fill=col, r=4, a=al)
        c.text(x1, yl, name, 56, INK, "Bold", anchor="rs", a=al)


def policy_chart(c: Canvas, t):
    a = fade(t, 147.5, 155.1, 0.35)               # on right_panel; its sentence ends at 154.8 s
    if a <= 0:
        return
    arms = TWIN["policy_compare"]["arms"]

    def get(name):
        al = arms[name]["days_to_aluminum_T1"]
        return al["median_day"], al.get("q25_day"), al.get("q75_day")
    c.text(PX0 + 60, 185, "Days to the first", 64, INK, "Bold", anchor="ls", a=a)
    c.text(PX0 + 60, 265, "aluminum target", 64, INK, "Bold", anchor="ls", a=a)
    c.text(PX0 + 60, 345, "Conventional lab, 16 runs each", 56, INK2, anchor="ls", a=a)
    x0, x1 = PX0 + 70, PX1 - 70
    X = lambda d: x0 + (x1 - x0) * d / 500.0                 # noqa: E731
    yax = 940
    c.line([(x0, yax), (x1, yax)], INK3, width=2, a=a)
    for d in (0, 100, 200, 300, 400, 500):
        c.line([(X(d), yax), (X(d), yax + 14)], INK3, width=2, a=a)
    c.text(X(0), yax + 76, "0", 56, INK2, anchor="ms", a=a)
    c.text(X(500), yax + 76, "500 days", 56, INK2, anchor="rs", a=a)
    items = ((148.0, "pKGFN", "Network model", INK, 500), (149.4, "GP-BO", "Standard model", INK3, 750))
    for t0, key, name, col, y in items:
        aa = a * ramp(t, t0, t0 + 0.5)
        if aa <= 0:
            continue
        m, q25, q75 = get(key)
        c.text(x1, y - 70, name, 56, INK, "Bold", anchor="rs", a=aa)      # right, clear of the heuristic line
        if q25 is not None and q75 is not None:
            c.line([(X(q25), y), (X(min(q75, 500)), y)], col, width=10, a=aa * 0.6)
        c.circle(X(m), y, 16, fill=col, outline=BG, width=3, a=aa)
        c.text(min(X(m) + 30, x1 - 10), y + 80, f"{m:.0f} days", 56, INK, "Semibold",
               anchor="ms" if X(m) + 200 < x1 else "rs", a=aa)
    hm = get("heuristic")[0]
    ah = a * ramp(t, 150.8, 151.3)
    for yy in range(420, yax, 22):
        c.line([(X(hm), yy), (X(hm), yy + 11)], INK3, width=3, a=ah)
    c.text(X(hm) + 14, yax - 24, f"Heuristic: {hm:.0f} days", 56, INK2, anchor="ls", a=ah)


def number_cards(c: Canvas, t):
    # Each card is up while the narration names it: the alloys during "has tested about eight times as many alloys"
    # (158.1-161.6 s), the cost during "counting what it took to build, each one cost about the same" (162.1-165.5 s).
    # The days, which the narration does not name, go first, during "After three simulated years" (155.9-157.7 s),
    # from 155.1 s, as Y3's chart goes, so that card has time to read. On right_panel.
    a = fade(t, 154.7, 166.4, 0.4)
    if a <= 0:
        return
    cpa = TWIN["cost_per_alloy"]["labs"]
    pc = TWIN.get("conventional_vs_automated", {})
    _ = pc
    alloys = (TRACK["band"]["vertical"]["at_day_1096"], TRACK["band"]["conventional"]["at_day_1096"])

    a_auto, a_conv = alloys[0]["alloys_tested_median"], alloys[1]["alloys_tested_median"]
    cu = TRACK["band"]["vertical"]["targets_by_day_1095"]["copper_T3"]
    cu_c = TRACK["band"]["conventional"]["targets_by_day_1095"]["copper_T3"]
    cards = [
        (155.1, 158.25, ["Days to the hardest", "copper target"],
         (f"{cu['median_day']:.0f}", f"days, {cu['seeds_reached']} of {cu['of']} runs"),
         (f"{cu_c['seeds_reached']} of {cu_c['of']}", "runs reach it")),
        (158.3, 162.0, ["Alloys tested", "in 3 years"],
         (f"{a_auto:,.0f}" if a_auto else "1,579", ""), (f"{a_conv:,.0f}" if a_conv else "197", "")),
        (162.1, 166.3, ["Cost per alloy,", "build-out included"],
         (f"${round(cpa['automated']['usd_per_alloy']['median'], -1):,.0f}", ""),
         (f"${round(cpa['conventional']['usd_per_alloy']['median'], -1):,.0f}", "")),
    ]
    for t0, t1, cap, va, vc in cards:
        aa = a * fade(t, t0, t1, 0.3)
        if aa <= 0:
            continue
        c.text(PX0 + 60, 185, cap[0], 64, INK, "Bold", anchor="ls", a=aa)
        c.text(PX0 + 60, 265, cap[1], 64, INK, "Bold", anchor="ls", a=aa)
        for k, (lab, col, (v, sub)) in enumerate((("Automated lab", AUTO, va), ("Conventional lab", CONV, vc))):
            y = 350 + 330 * k
            c.rect(PX0 + 60, y + 4, PX0 + 92, y + 36, fill=col, r=4, a=aa)
            c.text(PX0 + 112, y + 36, lab, 56, INK, "Semibold", anchor="ls", a=aa)
            c.text(PX0 + 60, y + 170, v, 120, INK, "Bold", anchor="ls", a=aa)
            if sub:
                c.text(PX0 + 60, y + 240, sub, 56, INK2, anchor="ls", a=aa)
        c.text(PX0 + 60, 1040, "Medians of 16 simulated runs", 56, INK2, anchor="ls", a=aa)


def end_card(c: Canvas, t):
    a = ramp(t, 166.3, 167.0)                     # the dim comes up as right_panel goes (166.5-166.9 s)
    if a <= 0:
        return
    c.rect(0, 0, W, H, fill=(*BG, 255), a=0.82 * a)
    c.text(W / 2, 520, "github.com/vertical-cloud-lab/byu-vcl", 72, INK, "Bold", anchor="ms", a=ramp(t, 166.7, 167.5))
    c.text(W / 2, 640, "All results simulated", 64, INK2, "Semibold", anchor="ms", a=ramp(t, 166.9, 167.7))


def l5_labels(c: Canvas, t):
    import program_v2 as P2
    for t0, key, text in L5_LABELS:
        a = fade(t, t0, t0 + L5_DT - 0.02 if key != "e8_bars" else 108.4, 0.18)
        if a <= 0:
            continue
        ax, ay = P2.l5_anchor_px(t)[key]
        w = c.text_w(text, 56, "Bold")
        bx = min(max(ax - w / 2, 40), 1300 - w)
        by = ay - 210 if ay - 210 > 420 else ay + 130
        by = min(by, H - 120)
        c.line([(ax, ay), (bx + w / 2, by + (80 if by < ay else -6))], INK, width=3, a=a)
        c.circle(ax, ay, 9, fill=LIT, outline=BG, width=2, a=a)
        c.rect(bx - 22, by - 6, bx + w + 22, by + 80, fill=(*BG, 255), r=14, a=0.88 * a)
        c.text(bx, by + 56, text, 56, INK, "Bold", anchor="ls", a=a)


def overlay(t: float) -> Image.Image:
    """What goes over the lab frame at t (RGBA)."""
    s = shot_at(t)
    c = Canvas()
    if s in ("L1", "L2", "L3", "L4", "L5", "L6"):
        inset(c, t)
        if s == "L5":
            l5_labels(c, t)
    if s in ("Y1", "Y2"):
        day_counter(c, t, a=fade(t, 120.8, 134.9, 0.3))   # one counter: the picture and the day run on through 128.5 s
    if s in ("Y2", "Y3", "C1", "C2"):
        right_panel(c, t)           # one panel, 134.0-166.9 s, under the charts and cards that follow
    if s == "Y2":
        count_panel(c, t)
        best_chart(c, t)
    if s == "Y3":
        policy_chart(c, t)
    if s in ("Y3", "C1"):
        number_cards(c, t)          # from 155.1 s, as Y3's chart goes (see number_cards)
    if s in ("C1", "C2"):
        end_card(c, t)              # its dim from 166.3 s
    # the tag comes up with Y1's picture (120.5-121.1 s), as it went down with the SEM, never alone on the dark
    G.tag(c, "Simulated", a=ramp(t, 120.5, 121.1) if t >= 120.5 else 1.0)
    return c.image()


def compose(t: float, lab_png: Path | None = None) -> Image.Image:
    """The finished frame at t: the graphic, or the lab frame with its overlay."""
    f = frame(t)
    if f is not None:
        return f
    base = Image.open(lab_png).convert("RGB") if lab_png and Path(lab_png).exists() else \
        Image.new("RGB", (W, H), BG)
    if t >= 120.5:                                             # Y1 comes up from the dark the SEM went down to
        base = _dip(base, ramp(t, 120.5, 121.1))               # (only there: ramp() is 0 before 120.5)
    base = base.convert("RGBA")
    base.alpha_composite(overlay(t))
    return base.convert("RGB")


def stills():
    out = HERE / "stills"
    out.mkdir(exist_ok=True)
    times = [2.5, 7.0, 9.8, 13.5, 17.0, 20.8, 23.5, 26.0, 28.4, 30.6, 35.0, 40.0, 44.0, 117.8]
    for t in times:
        frame(t).save(out / f"gfx_t{t:05.1f}.png")
    for t in (78.0, 104.0, 131.0, 140.0, 146.0, 152.0, 157.0, 161.0, 165.0, 168.5):
        lab = Path(f"/tmp/v2/lab/lab_{int(round(t * FPS)):05d}.png")
        compose(t, lab).save(out / f"ovl_t{t:05.1f}.png")
    return out


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills())
