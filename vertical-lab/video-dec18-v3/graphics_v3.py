"""The v3 Dec 18 video's 2D pictures and overlays (issue 577), deterministic in v3's time t.

v3 plays v2's graphics (graphics_v2.py) through the time map (timemap_v3.py) wherever a shot is v2's, and adds:

* H1a: the lab's real atomizer footage, full frame and at its own frame rate (footage_v3.json names the clip: by
  default DAL's real-time excerpt of the Nov 10 run, cropped to its middle panel). "Real" tag and a caption.
* H1b: the gas side of the comparison (the right 45 %, a drawing as in v2's H1) beside the real machine cut away
  (program_v3.py, the left 55 %); "~40 kHz" pinned to the plate in the render; the two comparisons as v2's.
* L3 and L6a: the network inset at the node in use, one leader label at a time pinned to a point of the render
  (projected with the shot's own camera), and the "Simulated" tag.
* L5: v2's part labels at 1.0 s each (v2: 1.28 s), since v3's L5 is 1.4 s shorter.
* Y2, Y3, C1: every number from numbers_v3.json (numbers_v3.py), so new twin numbers drop in from that one file.

Text 56 px or larger everywhere (28 pt at 1080p).

    python3 graphics_v3.py --stills       # /tmp/v3/gstills: a few frames of each new piece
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
V2 = HERE.parent / "video-dec18-v2"
for _p in (str(V2), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import gfx_v2 as G  # noqa: E402
from gfx_v2 import BG, INK, INK2, LINE, LIT, W, H, Canvas, fade, mix, ramp  # noqa: E402
import graphics_v2 as G2  # noqa: E402
import network_v2 as NW  # noqa: E402
import timemap_v3 as TM  # noqa: E402

FPS = 30
SPAN3 = {s: (a, b) for s, a, b in TM.shots()}
import footage_v3 as FV  # noqa: E402

FOOT = FV.SPEC
DAL_CACHE = Path("/tmp/v3/dal")
DAL_SHA = "9a6deb637f3460eeaa9537e0d7b14a981966f7fd"
PX0 = 1056                         # the right panel's left edge (v2's charts and H1b's gas side: the right 45 %)


def _shots_timing():
    """Narration word times measured by narrate_v3.py (shots_v3.json), {key: seconds}, or {} before the first run."""
    p = HERE / "shots_v3.json"
    if not p.exists():
        return {}
    d = json.loads(p.read_text())
    return d.get("cues", {})


CUES = _shots_timing()


def cue(key, default):
    return float(CUES.get(key, default))


# ------------------------------------------------------------------------------------------------- H1a footage
def _video_path() -> Path:
    return FV.path("video")


@lru_cache(maxsize=1)
def footage_frames():
    """H1a's frames: the clip from t_in for H1a's length plus a frame, cropped, at the clip's own rate (no resampling
    when it is 30 fps), as PNGs in /tmp/v3/h1a."""
    out = Path("/tmp/v3/h1a" + (f"_{FV.VARIANT}" if FV.VARIANT else ""))
    out.mkdir(parents=True, exist_ok=True)
    t0, t1 = SPAN3["H1a"]
    n = int(round((t1 - t0) * FPS)) + 2
    stamp = out / "spec.json"
    spec = json.dumps({k: FOOT[k] for k in ("video", "crop", "t_in", "fps")}, sort_keys=True)
    if not (stamp.exists() and stamp.read_text() == spec and len(list(out.glob("f_*.png"))) >= n):
        for f in out.glob("f_*.png"):
            f.unlink()
        vf = []
        if FOOT.get("crop"):                     # in the clip's displayed frame (after its rotation, if any)
            x0, y0, x1, y1 = FOOT["crop"]
            vf.append(f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}")
        if int(FOOT.get("fps", 30)) != FPS:
            vf.append(f"fps={FPS}")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(FOOT["t_in"]), "-i", str(_video_path()),
                        "-frames:v", str(n)] + (["-vf", ",".join(vf)] if vf else []) + [str(out / "f_%04d.png")],
                       check=True)
        stamp.write_text(spec)
    return sorted(out.glob("f_*.png"))


def h1a(t):
    t0, t1 = SPAN3["H1a"]
    fr = footage_frames()
    k = min(len(fr) - 1, max(0, int(round((t - t0) * FPS))))
    im = Image.open(fr[k]).convert("RGB")
    # behind: the same frame, cover-scaled, blurred and darkened; in front: the clip at full height, centered
    sc = max(W / im.width, H / im.height)
    bg = im.resize((int(im.width * sc) + 2, int(im.height * sc) + 2), Image.BILINEAR)
    bx, by = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(Image.new("RGB", (W, H), BG), bg, 0.42)
    fh = H
    fw = int(round(im.width * fh / im.height))
    fg = im.resize((fw, fh), Image.LANCZOS)
    bg.paste(fg, ((W - fw) // 2, 0))
    out = bg.convert("RGBA")
    ov = Canvas()
    a = ramp(t, t0, t0 + 0.3)
    # the caption, on a band at the foot of the frame
    cap = FOOT.get("caption", "")
    w = ov.text_w(cap, 56, "Semibold")
    ov.rect((W - w) / 2 - 28, H - 128, (W + w) / 2 + 28, H - 40, fill=(*BG, 255), r=14, a=0.86 * a)
    ov.text(W / 2, H - 66, cap, 56, INK, "Semibold", anchor="ms", a=a)
    # the spec's notes: [from, to (s into H1a), text], top left, e.g. what the camera pans to
    for n0, n1, note in FOOT.get("notes") or []:
        na = a * fade(t - t0, n0, n1, 0.3)
        if na > 0:
            nw = ov.text_w(note, 56, "Semibold")
            ov.rect(40, 36, 40 + nw + 56, 124, fill=(*BG, 255), r=14, a=0.86 * na)
            ov.text(68, 98, note, 56, INK, "Semibold", anchor="ls", a=na)
    G.tag(ov, "Real", a=a)
    out.alpha_composite(ov.image())
    out = out.convert("RGB")
    return G2._dip(out, a)


# ------------------------------------------------------------------------------------------------- labels
def project(camera, p):
    import program_v2 as P2
    return P2.project(camera, np.asarray(p, float))[0]


def leader(c: Canvas, ax, ay, text, a, side="left", dy=-170, px=56, avoid=()):
    """A label in a dark box, joined by a line to a dot at the anchor (ax, ay) px. avoid: boxes (x0, y0, x1, y1)
    the label's box keeps 16 px clear of, by moving left of them (the network inset)."""
    if a <= 0 or not (np.isfinite(ax) and np.isfinite(ay)):
        return
    w = c.text_w(text, px, "Bold")
    if side == "left":
        bx = ax - 120 - w
    elif side == "right":
        bx = ax + 120
    else:
        bx = ax - w / 2
    bx = min(max(bx, 40), W - 40 - w)
    by = min(max(ay + dy, 40), H - 120)
    for x0, y0, x1, y1 in avoid:
        if bx + w + 22 > x0 - 16 and bx - 22 < x1 + 16 and by - 6 < y1 + 16 and by + 80 > y0 - 16:
            bx = max(40.0, x0 - 16 - 22 - w)
    tx = bx + w / 2
    ty = by + 80 if by + 40 < ay else by - 6
    c.line([(ax, ay), (tx, ty)], INK, width=3, a=a)
    c.circle(ax, ay, 9, fill=LIT, outline=BG, width=2, a=a)
    c.rect(bx - 22, by - 6, bx + w + 22, by + 80, fill=(*BG, 255), r=14, a=0.88 * a)
    c.text(bx, by + 56, text, px, INK, "Bold", anchor="ls", a=a)


def _tag_at(c: Canvas, label, x1, a=1.0):
    """gfx_v2.tag with its right edge at x1 (H1b: over the render, left of the gas side)."""
    col = G.REAL_TAG if label.startswith("Real") else G.SIM_TAG
    w = c.text_w(label, 56, "Bold") + 40
    y0 = 22
    c.rect(x1 - w, y0, x1, y0 + 76, fill=(*col, 235), r=12, a=a)
    c.text(x1 - w / 2, y0 + 38, label, 56, INK, "Bold", anchor="mm", a=a)


# ------------------------------------------------------------------------------------------------- H1b
def h1b_overlay(t):
    import program_v3 as P3
    c = Canvas()
    t0, t1 = SPAN3["H1b"]
    a = fade(t, t0, t1, 0.3)
    # the gas side: an opaque panel, the right 45 %
    c.rect(PX0, 0, W, H, fill=(*BG, 255), a=1.0)
    c.line([(PX0, 0), (PX0, H)], LINE, width=2, a=1.0)
    ta = fade(t, t0 + 0.2, t1 - 0.2, 0.35)
    lw = c.text_w("Ultrasonic", 72, "Bold")
    xl = 40 + 26                                    # left-aligned, clear of the tag at the panel's top right
    c.rect(xl - 26, 30, xl + lw + 26, 124, fill=(*BG, 255), r=14, a=0.80 * ta)
    c.text(xl, 104, "Ultrasonic", 72, INK, "Bold", anchor="ls", a=ta)
    X2 = (PX0 + W) / 2
    c.text(X2, 104, "Gas", 72, INK, "Bold", anchor="ms", a=ta)
    _tag_at(c, "Simulated", PX0 - 24, a=a)
    # a gas atomizer (v2's drawing): the melt stream falls through a ring of gas jets and breaks into a plume. Dimmed
    # while the ultrasonic side is described, full from "Gas atomization ..." (r5: a first viewer found it pulled
    # the eye from the plate for 7 s before gas was named)
    g0 = cue("h1b_droplets_end", 45.62)
    ga = a * (0.35 + 0.65 * ramp(t, g0 - 0.15, g0 + 0.45))
    top2 = 170.0
    c.rect(X2 - 90, top2, X2 + 90, top2 + 120, fill=(70, 74, 82), outline=(160, 166, 176), width=3, r=8, a=ga)
    c.rect(X2 - 70, top2 + 30, X2 + 70, top2 + 108, fill=(255, 150, 40), r=6, a=ga)
    noz = top2 + 220
    c.rect(X2 - 8, top2 + 120, X2 + 8, noz, fill=(255, 170, 60), a=ga)
    for s in (-1, 1):
        c.rect(X2 + s * 40 - 30, noz - 22, X2 + s * 40 + 30, noz + 10, fill=(130, 138, 150), r=4, a=ga)
        for k in range(5):
            f = ((t * 3.0 + k / 5) % 1.0)
            c.line([(X2 + s * (70 - 50 * f), noz + 10 + 40 * f), (X2 + s * (60 - 50 * f), noz + 22 + 40 * f)],
                   (130, 190, 255), width=4, a=ga * (1 - f))
    rng = np.random.default_rng(5)
    for i in range(140):
        ph = (t * 0.7 + rng.random()) % 1.0
        ang = (rng.random() - 0.5) * 0.9
        rr = 40 + ph * 380
        px_, py_ = X2 + math.sin(ang) * rr, noz + 30 + math.cos(ang) * rr
        c.circle(px_, py_, 4.0, fill=mix((200, 206, 214), (255, 160, 60), 1 - ph), a=ga * (1 - 0.7 * ph))
    # "~40 kHz" on the plate while the narration names it
    k0, k1 = cue("h1b_plate", 42.4), cue("h1b_droplets_end", 45.9)
    la = fade(t, k0, k1, 0.3)
    if la > 0:
        ax, ay = project(P3.cam_h1b(t), P3.rp_point(P3.PLATE_C_MODEL))
        leader(c, ax, ay, "Plate, ~40 kHz", la, side="right", dy=-230, avoid=((PX0, 0, W, H),))   # clear of the gas side
    # the comparisons, one at a time (v2's rows), the gas side after the ultrasonic side: the batch sizes' ultrasonic
    # side 1 s before "melt" (r4: v2 showed that row for 3.6 s, v3 for 2.1 s until then), the gas side on "melt";
    # the prices' gas side a beat after theirs (0.6 s in r2, 0.3 s since r3)
    r0 = cue("h1b_melt", 46.5)
    r1 = cue("h1b_composition", 48.4)
    rows = ((r0 - 1.0, r0, r1 - 0.1, "100–1,000 g", "≥ 50 kg", "per run"),
            (r1, r1 + 0.3, t1 - 0.15, "$300–1,500", "$8,000–25,000", "per run"))
    for q0l, q0r, q1, lft, rgt, unit in rows:
        al, ar = fade(t, q0l, q1), fade(t, q0r, q1)
        c.rect(40, 812, PX0 - 40, 1040, fill=(26, 32, 42), r=18, a=0.92 * al)
        c.rect(PX0 + 40, 812, W - 40, 1040, fill=(26, 32, 42), r=18, a=ar)
        c.text(PX0 / 2, 940, lft, 100, INK, "Bold", anchor="ms", a=al)
        c.text(PX0 / 2, 1015, unit, 56, INK2, anchor="ms", a=al)
        c.text(X2, 940, rgt, 100, INK, "Bold", anchor="ms", a=ar)
        c.text(X2, 1015, unit, 56, INK2, anchor="ms", a=ar)
    return c.image()


# ------------------------------------------------------------------------------------------------- insets
# the network inset in v3's time: v2's nodes, with L5's labels at 1.0 s each and L3 / L6a (new) in between
L5_T0_V2, L5_DT = 102.0, 1.0


def l5_label_times():
    """[(v3 t0, v3 t1, key, text)]: v2's labels from v2 102.0 s, 1.0 s each, the E8 label until v2 107.0 s."""
    out = []
    for k, (_, key, text) in enumerate(G2.L5_LABELS):
        a2 = L5_T0_V2 + L5_DT * k
        b2 = a2 + L5_DT - 0.02 if key != "e8_bars" else 107.0
        out.append((TM.from_v2(a2, "L5"), TM.from_v2(b2, "L5"), key, text, a2))
    return out


def inset_schedule():
    s = SPAN3
    sched = [(s["L1"][0], "composition"), (s["L2"][0], "ultrasonic"), (s["L4"][0], "powder_qc"),
             (s["L5"][0], "lpbf_here")]
    sched += [(a, key) for a, _, key, _, _ in l5_label_times()]
    sched += [(s["L6a"][0], "e8_bars"), (s["L6b"][0], "tensile"), (s["L6c"][0], "microscopy")]
    return sorted(sched)


INSET3 = inset_schedule()
# the inset steps aside while L6a's robot reaches in under it (its arm comes in from the upper right; with the
# inset up, a third of the arm's points fell inside the inset from 112.75 s on), and is back for L6b
INSET_OFF = [(cue("l6a_inset_off", SPAN3["L6a"][0] + 3.2), SPAN3["L6a"][1])]


INSET_BOX = (W - 24 - 560, 116, W - 24, 406)     # the network inset and its node's name below it


def inset3(c: Canvas, t):
    if not (SPAN3["L1"][0] <= t < SPAN3["Y1"][0]):
        return
    node, since = None, 0.0
    for t0, n in INSET3:
        if t >= t0:
            node, since = n, t0
    if node is None:
        return
    a = 1.0
    for o0, o1 in INSET_OFF:
        if o0 <= t < o1:
            a = min(a, max(0.0, 1.0 - (t - o0) / 0.3))
    if a <= 0:
        return
    pulse = max(0.0, 1.0 - (t - since) / 0.6)
    im = G2._inset_img(node, int(round(pulse * 10)))
    x0, y0 = W - 24 - 560, 116
    c.paste(im, x0, y0, a=a)
    label = NW.ND[node]["label"]
    w = c.text_w(label, 56, "Bold")
    c.rect(W - 24 - w - 64, y0 + 212, W - 24, y0 + 290, fill=(*BG, 255), r=12, a=0.86 * a)
    c.rect(W - 24 - w - 46, y0 + 236, W - 24 - w - 18, y0 + 264, fill=LIT, r=4, a=a)
    c.text(W - 24 - 14, y0 + 251, label, 56, INK, "Bold", anchor="rm", a=a)


def l5_labels3(c: Canvas, t):
    import program_v2 as P2
    t2 = TM.to_v2(t)
    for a3, b3, key, text, _ in l5_label_times():
        a = fade(t, a3, b3, 0.18)
        if a <= 0:
            continue
        ax, ay = P2.l5_anchor_px(t2)[key]
        w = c.text_w(text, 56, "Bold")
        bx = min(max(ax - w / 2, 40), 1300 - w)
        by = ay - 210 if ay - 210 > 420 else ay + 130
        by = min(by, H - 120)
        c.line([(ax, ay), (bx + w / 2, by + (80 if by < ay else -6))], INK, width=3, a=a)
        c.circle(ax, ay, 9, fill=LIT, outline=BG, width=2, a=a)
        c.rect(bx - 22, by - 6, bx + w + 22, by + 80, fill=(*BG, 255), r=14, a=0.88 * a)
        c.text(bx, by + 56, text, 56, INK, "Bold", anchor="ls", a=a)


def l3_labels(c: Canvas, t):
    import program_v3 as P3
    cm = P3.cam_l3(t)
    for key, default, text, p, side in (("l3_melt", (88.8, 90.5), "Melt", (0.0, 30.0, 1245.0), "right"),
                                        ("l3_plate", (91.0, 93.1), "Plate, ~40 kHz", P3.PLATE_C_MODEL, "right"),
                                        ("l3_powder", (93.7, 95.4), "Powder, to the cup", (288.0, 30.0, 60.0),
                                         "right")):
        a0, a1 = cue(key + "_0", default[0]), cue(key + "_1", default[1])
        a = fade(t, a0, a1, 0.25)
        if a > 0:
            ax, ay = project(cm, P3.rp_point(p))
            leader(c, ax, ay, text, a, side=side, dy=-200, avoid=(INSET_BOX,))


@lru_cache(maxsize=1)
def _l6a_cut():
    """l6a_cut_v3.json: per L6a frame, the wire's x and the sparks (world mm), dumped from program_v3."""
    p = HERE / "l6a_cut_v3.json"
    return json.loads(p.read_text()) if p.exists() else None


@lru_cache(maxsize=1)
def _spark_sprite(r=34):
    """A soft blue-white glow, r px in radius, white at its center."""
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(float)
    d = np.clip(np.hypot(xx, yy) / r, 0.0, 1.0)
    al = (1.0 - d) ** 2.2
    core = np.clip(1.0 - d / 0.35, 0.0, 1.0)
    rgb = np.stack([150 + 105 * core, 205 + 50 * core, 255 + 0 * core], -1)
    im = np.dstack([rgb, 255 * al]).astype(np.uint8)
    return Image.fromarray(im, "RGBA")


def l6a_sparks(c: Canvas, t):
    """The cut's light: the sparks sit in the kerf, behind the bars, where the render can't show them, so their glow
    is drawn over the frame (in the Unreal render, look_v3.json's light on the wire adds to it): a glow per spark,
    flickering, and the kerf's line along the wire where it is inside a bar."""
    import program_v3 as P3
    d = _l6a_cut()
    if d is None:
        return
    k = int(round(t * FPS)) - d["first_v3_frame"]
    if not (0 <= k < len(d["frames"])):
        return
    wx, sparks = d["frames"][k]
    if not sparks:
        return
    cm = P3.cam_l6a(t)
    rng = np.random.default_rng(int(round(t * FPS)) + 7)
    z0, z1 = d["bars_z"]
    (xa, ya), (xb, yb) = project(cm, (wx, d["wire_y"], z0)), project(cm, (wx, d["wire_y"], z1))
    c.line([(xa, ya), (xb, yb)], (150, 205, 255), width=16, a=0.18 + 0.08 * rng.random())     # its halo
    c.line([(xa, ya), (xb, yb)], (215, 235, 255), width=4, a=0.6 + 0.25 * rng.random())
    sp = _spark_sprite()
    for q in sparks:
        x, y = project(cm, q)
        if np.isfinite(x) and np.isfinite(y):
            c.paste(sp, x - sp.width / 2, y - sp.height / 2, a=0.55 + 0.45 * rng.random())


def l6a_labels(c: Canvas, t):
    import program_v3 as P3
    cm = P3.cam_l6a(t)
    e = P3.EDM_C
    # the wire, just above the bars, while "Wire EDM cuts the bars free" is said
    d = _l6a_cut()
    if d is not None:
        a = fade(t, cue("l6a_wire_0", 109.45), cue("l6a_wire_1", 110.85), 0.25)
        k = min(max(int(round(t * FPS)) - d["first_v3_frame"], 0), len(d["frames"]) - 1)
        if a > 0:
            ax, ay = project(cm, (d["frames"][k][0], d["wire_y"], d["bars_z"][1] + 18.0))
            leader(c, ax, ay, "Wire, cutting the bars off the plate", a, side="left", dy=-150, avoid=(INSET_BOX,))
    # "Catch" until just after the word; then "Ejector pin" at the picked bar's foot while the pin, hidden in the comb,
    # lifts it (r4: a first viewer saw the bar rise by itself)
    for key, default, text, p, side in (("l6a_catch", (110.9, 112.05), "Catch", (43.0, -12.0, -22.0), "left"),
                                        ("l6a_pin", (112.05, 113.0), "Ejector pin", "pin", "left"),
                                        ("l6a_grip", (114.0, 116.1), "Grip end", None, "left")):
        a0, a1 = cue(key + "_0", default[0]), cue(key + "_1", default[1])
        a = fade(t, a0, a1, 0.25)
        if a <= 0:
            continue
        if p is None:     # the picked bar's upper grip end, wherever the arm has it
            p_w = _grip_world(t)
        elif p == "pin":  # the pin's top: the picked bar's foot, as the pin lifts it
            p_w = _pin_world(t)
        else:
            p_w = e + np.asarray(p, float)
        ax, ay = project(cm, p_w)
        leader(c, ax, ay, text, a, side=side, dy=-190)


_GRIP = {}


def _pin_world(t):
    """The ejector pin's top (world) at t: the picked bar's foot, 50 mm under the plate's center (the bars span
    850-950 mm), settled 0.5 mm into its slot and lifted by the pin (program_v3.ProgramV3.PIN, 65 mm)."""
    import program_v3 as P3
    tl = t - SPAN3["L6a"][0]
    p0, p1 = P3.ProgramV3.PIN
    lift = 65.0 * P3.smooth((tl - p0) / (p1 - p0))
    return P3.EDM_C + np.array([56.0, -3.0, -50.0 - 0.5 + lift])


def _grip_world(t):
    """The picked bar's grasp point (world) at t: from program_v3's plan, cached per frame by the renderer's
    program if it is loaded; else the grasp point the plan aims for, moved by the lift and the draw out."""
    import program_v3 as P3
    pr = _GRIP.get("program")
    if pr is not None:
        f = int(round((t - SPAN3["L6a"][0]) * FPS))
        f = min(max(f, 0), len(pr.pick_q) - 1)
        return pr._grasp_world(f)[:3, 3]
    tl = t - SPAN3["L6a"][0]
    g = P3.EDM_C + np.array([56.0, -3.0, 50.0 - 0.5 + 65.0 - 13.0])
    lift = 75.0 * P3.ease((tl - P3.ProgramV3.LIFT[0]) / (P3.ProgramV3.LIFT[1] - P3.ProgramV3.LIFT[0]))
    out = 160.0 * P3.ease((tl - P3.ProgramV3.OUT[0]) / (P3.ProgramV3.OUT[1] - P3.ProgramV3.OUT[0]))
    return g + np.array([0.0, -out, lift])


# ------------------------------------------------------------------------------------------------- frames
GRAPHIC3 = ("W1", "W2", "W3", "H1a", "H2", "L6c")


def frame_is_graphic(t: float) -> bool:
    """True where v3's frame is drawn whole here (no render behind it)."""
    return TM.shot3(t) in GRAPHIC3


def frame(t: float):
    """The full-frame graphic at v3's t (RGB), or None where the frame is a render."""
    s = TM.shot3(t)
    if s == "H1a":
        return h1a(t)
    if s in ("H1b", "L3", "L6a"):
        return None
    t2 = TM.to_v2(t)
    return G2.frame(t2)


def overlay(t: float) -> Image.Image:
    """What goes over the render at v3's t (RGBA)."""
    s = TM.shot3(t)
    if s == "H1b":
        return h1b_overlay(t)
    c = Canvas()
    if s in ("L1", "L2", "L3", "L4", "L5", "L6a", "L6b"):
        inset3(c, t)
        if s == "L5":
            l5_labels3(c, t)
        if s == "L3":
            l3_labels(c, t)
        if s == "L6a":
            l6a_sparks(c, t)
            l6a_labels(c, t)
        G.tag(c, "Simulated")
        return c.image()
    import numbers_draw_v3 as ND
    return ND.overlay(TM.to_v2(t))


def compose(t: float, lab_png: Path | None = None) -> Image.Image:
    """The finished frame at v3's t: the graphic, or the render with its overlay."""
    f = frame(t)
    if f is not None:
        return f
    base = Image.open(lab_png).convert("RGB") if lab_png and Path(lab_png).exists() else Image.new("RGB", (W, H), BG)
    if TM.shot3(t) == "H1b":                     # down to dark as the overlay goes, into H2's dark start
        b1 = SPAN3["H1b"][1]
        base = G2._dip(base, 1.0 - ramp(t, b1 - 0.35, b1))
    t2 = TM.to_v2(t)
    if t2 is not None and t2 >= 120.5:
        base = G2._dip(base, ramp(t2, 120.5, 121.1))
    base = base.convert("RGBA")
    base.alpha_composite(overlay(t))
    return base.convert("RGB")


def stills(times=(29.5, 33.0, 37.5, 40.0, 43.5, 47.5, 49.5, 89.5, 92.0, 94.5, 104.6, 108.5, 111.5, 115.0, 140.0,
                  155.0, 162.0)):
    out = Path("/tmp/v3/gstills")
    out.mkdir(parents=True, exist_ok=True)
    for t in times:
        lab = Path(f"/tmp/v3/stills/s_{t}.png")
        compose(t, lab if lab.exists() else None).save(out / f"g_{t:05.1f}.png")
    return out


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills())
