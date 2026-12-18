#!/usr/bin/env python3
"""The function network, v2's hero graphic (issue 577, shot H2, 46.5-75.5 s), and its small inset for the lab shots.

    python3 network_v2.py --stills          # stills of the hero graphic into stills/
    python3 network_v2.py --t 66.0 out.png  # one frame

Deterministic: draw(t) gives the same image for the same t. Alloy discovery as a priced function network: an
eight-stage spine (inputs, CALPHAD, atomize, powder QC, print, test parts, measure, qualify) that opens into 18 priced
functions, plus the inputs and the gate. Prices are planning estimates (NODES below; the README reconciles them with
DAL's benchmarks/partial_kgfn and the twin's step costs, PR 427).

All text is 56 px or larger (28 pt on a 13.33 x 7.5 in slide shown at 1080p). At that size the whole network is
4,430 px wide, so the camera pans across it, then pulls back to show its shape (labels off, since they would be too
small) for partial evaluation, with one 56 px callout at a time. The beats:

    46.5-52.5  the spine, two rows of four, draws in order
    52.5-54.5  it gives way to the network, the camera at its left end
    54.5-66.5  a pan left to right in two moves; prices arrive as their columns enter. 54.5-59.2: on to the builds
               and tests, whose prices are in view as the narration says they "can cost a hundred times more"
               (55.9-58.7 s). 59.2-66.5: slowly on to the end; from 60.5 s a small model (mean and band) on
               every node, and uncertainty flowing downstream along the edges
    66.5-68.9  pull back to the whole network
    68.9-75.5  partial evaluation: the $10 Scheil node lights; the $1.8k E8-bar build stays gray; a picker steps
               through nodes one at a time by expected gain per dollar, each pick shrinking its band

The inset (draw_inset) is the same network drawn small with no text; the caller labels the active node at 56 px.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from gfx_v2 import (AUTO, BG, INK, INK2, INK3, LINE, LIT, NODE, Canvas, bezier, ease, fade, lerp_pts, mix, ramp,
                    tag)

HERE = Path(__file__).resolve().parent
T0, T1 = 46.5, 75.5
PX = 56                          # the smallest text

STAGES = ["Inputs", "CALPHAD", "Atomize", "Powder QC", "Print", "Test parts", "Measure", "Qualify"]

# id, stage, label, price (USD per run, planning estimate), price label. Prices are the twin's step costs (PR 427,
# vertical-lab/twin/ on claude/twin-round6: campaign.py, facility.py, round4.py; the README's table has each line)
# where the twin models the step: Scheil $10 a call, AM module $25, in-house ultrasonic lot ~$240 (Al), outside gas
# atomization $8,000, powder QC ~$25 a lot, in-house LPBF $150 a build, outside LPBF ~$1,273 paid, outside DED ~$1,204
# a session, pre-placed tracks ~$410, small DED walls ~$440, a 3-bar E8 plate ~$1,760, sectioning ~$97.50, tensile
# ~$301; density and hardness carry no fee. Binder jet ($4k), 5 mm cubes ($200, inside a build in the twin) and the
# ISO 52902 artifact ($500) are not modeled by the twin: those are the talks' estimates.
NODES = [
    ("composition", 0, "Composition", None, ""),
    ("settings", 0, "Print settings", None, ""),
    ("scheil", 1, "Scheil", 10, "$10"),
    ("am_module", 1, "AM module", 25, "$25"),
    ("ultrasonic", 2, "Ultrasonic", 240, "$240"),
    ("gas", 2, "Gas", 8000, "$8k"),
    ("powder_qc", 3, "Powder QC", 25, "$25"),
    ("lpbf_here", 4, "LPBF, here", 150, "$150"),
    ("lpbf_out", 4, "LPBF, outside", 1300, "$1.3k"),
    ("ded", 4, "DED", 1200, "$1.2k"),
    ("binder_jet", 4, "Binder jet", 4000, "$4k"),
    ("single_tracks", 5, "Single tracks", 410, "$410"),
    ("thin_walls", 5, "Thin walls", 440, "$440"),
    ("cubes", 5, "5 mm cubes", 200, "$200"),
    ("artifact", 5, "ISO 52902", 500, "$500"),
    ("e8_bars", 5, "E8 bars", 1800, "$1.8k"),
    ("density", 6, "Density", 0.01, "$0"),
    ("microscopy", 6, "Microscopy", 100, "$100"),
    ("hardness", 6, "Hardness", 0.01, "$0"),
    ("tensile", 6, "Tensile", 300, "$300"),
    ("gate", 7, "Gate", None, ""),
]
GATE_LINES = ["density ≥ 99 %", "mineral burden", "strength targets"]
EDGES = [
    ("composition", "scheil"), ("composition", "am_module"), ("composition", "ultrasonic"), ("composition", "gas"),
    ("settings", "lpbf_here"), ("settings", "lpbf_out"), ("settings", "ded"), ("settings", "binder_jet"),
    ("scheil", "thin_walls"), ("am_module", "single_tracks"), ("am_module", "cubes"),
    ("ultrasonic", "powder_qc"), ("gas", "powder_qc"),
    ("powder_qc", "lpbf_here"), ("powder_qc", "lpbf_out"), ("powder_qc", "ded"), ("powder_qc", "binder_jet"),
    ("lpbf_here", "single_tracks"), ("lpbf_here", "thin_walls"), ("lpbf_here", "cubes"), ("lpbf_here", "artifact"),
    ("lpbf_here", "e8_bars"), ("lpbf_out", "cubes"), ("lpbf_out", "e8_bars"), ("ded", "cubes"), ("ded", "e8_bars"),
    ("binder_jet", "cubes"),
    ("single_tracks", "microscopy"), ("thin_walls", "microscopy"), ("cubes", "density"), ("cubes", "hardness"),
    ("cubes", "microscopy"), ("e8_bars", "tensile"), ("artifact", "gate"),
    ("density", "gate"), ("microscopy", "gate"), ("hardness", "gate"), ("tensile", "gate"),
]
# partial evaluation: (node, time, lit?) one callout at a time; E8 bars is shown and stays gray
PICKS = [("scheil", 69.2, True), ("e8_bars", 70.4, False), ("am_module", 71.5, True), ("ultrasonic", 72.6, True),
         ("powder_qc", 73.7, True), ("lpbf_here", 74.7, True)]
STAY_GRAY = {"e8_bars", "gas", "lpbf_out", "ded", "binder_jet", "tensile"}

ND = {n[0]: dict(id=n[0], stage=n[1], label=n[2], price=n[3], plabel=n[4]) for n in NODES}
PITCH, BOXW, MARGIN = 575.0, 530.0, 40.0
WORLD_W = 2 * MARGIN + 7 * PITCH + BOXW       # 4,635
HEAD_Y = 150.0


def col_x(st):
    return MARGIN + BOXW / 2 + PITCH * st


def layout(grow: float):
    """Node boxes (x0, y0, x1, y1) in world units (1080 tall); grow 0..1 adds the model glyph's row."""
    hnode = 84.0 + 58.0 * grow
    gap = 26.0 - 6.0 * grow
    out = {}
    for st in range(8):
        ids = [n[0] for n in NODES if n[1] == st]
        hs = [(hnode if i != "gate" else 84.0 + 3 * 66.0 + 20.0) for i in ids]
        tot = sum(hs) + gap * (len(ids) - 1)
        y = 600.0 - tot / 2
        cx = col_x(st)
        for i, h in zip(ids, hs):
            out[i] = (cx - BOXW / 2, y, cx + BOXW / 2, y + h)
            y += h + gap
    return out


def band_sd(nid, t):
    """The model glyph's band half-width (fraction of the glyph's height): wider downstream; a pick collapses it,
    and each pick upstream shrinks it a little."""
    st = ND[nid]["stage"]
    sd = 0.14 + 0.06 * st
    sd *= 0.45 + 0.55 * ramp(t, 60.5 + 0.6 * st, 61.5 + 0.6 * st)
    for pid, tp, lit in PICKS:
        if not lit or t < tp:
            continue
        if pid == nid:
            sd *= 1.0 - 0.7 * ramp(t, tp, tp + 0.6)
        elif ND[pid]["stage"] < st:
            sd *= 1.0 - 0.10 * ramp(t, tp + 0.3, tp + 0.9)
    return sd


# The pan's first move ends with Print and Test parts in full view (their prices at full strength), from Powder QC on
PAN_A = (54.5, 59.2, 1816.0)


def view(t):
    """The camera over the world: (zoom, world x at the frame's left edge, world y at the frame's top)."""
    if t < 54.5:
        return 1.0, 0.0, 0.0
    if t < 66.5:
        t0a, t1a, xa = PAN_A
        if t < t1a:
            return 1.0, xa * ease((t - t0a) / (t1a - t0a)), 0.0
        return 1.0, xa + (WORLD_W - 1920.0 - xa) * ease((t - t1a) / (66.5 - t1a)), 0.0
    zf = (1920.0 - 60.0) / WORLD_W
    u = ramp(t, 66.5, 68.9)
    z = 1.0 + (zf - 1.0) * u
    # keep the frame's center on the world's center x as it pulls back, from the pan's end
    cx_end = (WORLD_W - 1920.0) + 960.0
    cx = cx_end + (WORLD_W / 2 - cx_end) * u
    cy = 540.0 + (600.0 - 540.0) * u
    left = cx - 960.0 / z
    top = cy - 540.0 / z
    if t >= 68.9:                 # a slow drift in on the left half during partial evaluation
        d = ramp(t, 68.9, T1)
        z2 = z * (1.0 + 0.06 * d)
        cx2 = WORLD_W / 2 - 300.0 * d
        return z2, cx2 - 960.0 / z2, cy - 540.0 / z2
    return z, left, top


class View(Canvas):
    """A canvas whose drawing goes through the camera (world -> screen)."""

    def __init__(self, z, left, top):
        super().__init__(bg=BG)
        self.z, self.left, self.top = z, left, top

    def X(self, x, y):
        return ((x - self.left) * self.z, (y - self.top) * self.z)

    def wrect(self, x0, y0, x1, y1, **k):
        a, b = self.X(x0, y0), self.X(x1, y1)
        if b[0] < -50 or a[0] > 1970:
            return
        k["r"] = k.get("r", 0) * self.z
        k["width"] = max(1.0, k.get("width", 2) * min(1.0, self.z * 1.6))
        self.rect(a[0], a[1], b[0], b[1], **k)

    def wline(self, pts, color, width=2, a=1.0):
        self.line([self.X(*p) for p in pts], color, max(1.2, width * min(1.0, self.z * 1.6)), a)

    def wpoly(self, pts, fill, a=1.0):
        self.poly([self.X(*p) for p in pts], fill, a)

    def wcircle(self, x, y, r, **k):
        p = self.X(x, y)
        self.circle(p[0], p[1], max(3.0, r * min(1.0, self.z * 1.6)), **k)

    def wtext(self, x, y, s, px=PX, color=INK, weight="Bold", anchor="la", a=1.0):
        """World text: drawn only while it would be at least 56 px on screen."""
        p = self.X(x, y)
        size = px * self.z
        if size < PX - 0.5 or p[0] < -400 or p[0] > 2320:
            return
        self.text(p[0], p[1], s, size, color, weight, anchor, a)


def glyph(c: View, box, nid, t, a):
    x0, y0, x1, y1 = box
    gx0, gx1, gy0, gy1 = x0 + 22, x1 - 22, y1 - 58, y1 - 12
    k = sum(map(ord, nid)) % 7
    sd = band_sd(nid, t)
    up, dn, mean = [], [], []
    for i in range(33):
        u = i / 32
        m = 0.5 + 0.24 * math.sin(2 * math.pi * (u * (0.8 + 0.1 * k) + 0.13 * k)) + 0.07 * math.sin(7 * u + k)
        s = sd * (0.75 + 0.25 * math.sin(3 * u + k))
        X = gx0 + (gx1 - gx0) * u
        f = lambda v: gy1 - (gy1 - gy0) * min(1.0, max(0.0, v))
        mean.append((X, f(m)))
        up.append((X, f(m + s)))
        dn.append((X, f(m - s)))
    c.wpoly(up + dn[::-1], AUTO, a=0.32 * a)
    c.wline(mean, AUTO, width=3.5, a=a)
    for pid, tp, lit in PICKS:
        if lit and pid == nid and t >= tp:
            c.wcircle(gx0 + (gx1 - gx0) * (0.35 + 0.1 * (k % 3)), gy0 + (gy1 - gy0) * 0.45, 8, fill=LIT,
                      a=a * ramp(t, tp, tp + 0.3))


def draw_spine(c: Canvas, t):
    """46.5-54.1 s: the spine as two rows of four boxes (a snake), in screen space."""
    out = 1.0 - ramp(t, 52.5, 54.1)
    if out <= 0:
        return
    bw, bh = 400.0, 112.0
    xs = [60.0 + 465.0 * i for i in range(4)]
    rows = [(xs[i], 330.0) for i in range(4)] + [(xs[3 - i], 640.0) for i in range(4)]
    for st, name in enumerate(STAGES):
        a = ramp(t, 46.8 + 0.5 * st, 47.3 + 0.5 * st) * out
        if a <= 0:
            continue
        x, y = rows[st]
        c.rect(x, y, x + bw, y + bh, fill=NODE, outline=INK3, width=2.5, r=16, a=a)
        c.text(x + bw / 2, y + bh / 2, name, 64, INK, "Bold", anchor="mm", a=a)
        if st < 7:
            nx, ny = rows[st + 1]
            aa = ramp(t, 47.1 + 0.5 * st, 47.5 + 0.5 * st) * out
            if st == 3:            # the turn down the right side
                pts = [(x + bw, y + bh / 2), (x + bw + 30, y + bh / 2), (x + bw + 30, ny + bh / 2),
                       (nx + bw + 6, ny + bh / 2)]
                c.line(pts, INK3, width=4, a=aa)
                c.poly([(nx + bw, ny + bh / 2), (nx + bw + 14, ny + bh / 2 - 10), (nx + bw + 14, ny + bh / 2 + 10)],
                       INK3, a=aa)
            elif st < 3:
                c.line([(x + bw, y + bh / 2), (nx - 8, ny + bh / 2)], INK3, width=4, a=aa)
                c.poly([(nx, ny + bh / 2), (nx - 14, ny + bh / 2 - 10), (nx - 14, ny + bh / 2 + 10)], INK3, a=aa)
            else:
                c.line([(x, y + bh / 2), (nx + bw + 8, ny + bh / 2)], INK3, width=4, a=aa)
                c.poly([(nx + bw, ny + bh / 2), (nx + bw + 14, ny + bh / 2 - 10), (nx + bw + 14, ny + bh / 2 + 10)],
                       INK3, a=aa)


def callout(c: View, box, text, sub, t0, t, color, dur=1.0):
    """One 56 px callout over a node during partial evaluation."""
    a = fade(t, t0, t0 + dur, 0.2)
    if a <= 0:
        return
    x0, y0, x1, y1 = box
    p = c.X((x0 + x1) / 2, y0)
    w = c.text_w(text, PX, "Bold") + (c.text_w(sub, PX, "Bold") + 30 if sub else 0) + 48
    bx0 = min(max(20.0, p[0] - w / 2), 1900.0 - w)
    by1 = p[1] - 18
    c.rect(bx0, by1 - 84, bx0 + w, by1, fill=(24, 30, 40, 245), outline=color, width=3, r=14, a=a)
    c.text(bx0 + 24, by1 - 42, text, PX, INK, "Bold", anchor="lm", a=a)
    if sub:
        c.text(bx0 + w - 24, by1 - 42, sub, PX, color, "Bold", anchor="rm", a=a)


def draw(t: float, with_tag=True):
    """The hero graphic at time t (46.5-75.5 s), 1920 x 1080 RGB."""
    z, left, top = view(t)
    c = View(z, left, top)
    draw_spine(c, t)
    net_a = ramp(t, 52.9, 54.3)
    if net_a > 0:
        grow = ramp(t, 60.1, 61.3)
        box = layout(grow)
        gray = ramp(t, 68.9, 69.7)
        lit = {pid: ramp(t, tp, tp + 0.35) for pid, tp, L in PICKS if L and t >= tp}
        # column headers
        for st, name in enumerate(STAGES):
            c.wtext(col_x(st), HEAD_Y, name, 64, INK2, "Bold", anchor="mm", a=net_a)
        # edges
        for s, d in EDGES:
            b0, b1 = box[s], box[d]
            pts = bezier((b0[2], (b0[1] + b0[3]) / 2), (b1[0], (b1[1] + b1[3]) / 2), 20)
            dim = gray if (s in STAY_GRAY or d in STAY_GRAY) else 0.0
            c.wline(pts, mix(LINE, (44, 50, 60), dim), width=4, a=net_a)
            if 60.5 <= t < 69.1:
                st = ND[s]["stage"]
                u = ((t - 60.5) / 1.6 - 0.2 * st) % 1.0
                x, y = lerp_pts(pts, u)
                c.wcircle(x, y, 9, fill=AUTO, a=net_a * fade(t, 60.5, 69.1, 0.6))
            for pid, tp, L in PICKS:
                if L and s == pid and tp <= t < tp + 1.0:
                    x, y = lerp_pts(pts, (t - tp) / 1.0)
                    c.wcircle(x, y, 10, fill=LIT, a=1 - (t - tp))
        # nodes
        for n in NODES:
            nid = n[0]
            x0, y0, x1, y1 = box[nid]
            L = lit.get(nid, 0.0)
            g = gray * (nid in STAY_GRAY)
            fill = mix(mix(NODE, (74, 60, 22), L), (22, 26, 32), g)
            out = mix(mix(INK3, LIT, L), (60, 66, 76), g)
            c.wrect(x0, y0, x1, y1, fill=fill, outline=out, width=3 + 3 * L, r=14, a=net_a)
            ink = mix(INK, (120, 126, 136), g)
            if nid == "gate":
                c.wtext(x0 + 24, y0 + 44, "Gate", PX, ink, "Bold", anchor="lm", a=net_a)
                for k, s in enumerate(GATE_LINES):
                    c.wtext(x0 + 24, y0 + 120 + 66 * k, s, PX, INK2, "Semibold", anchor="lm", a=net_a)
                continue
            c.wtext(x0 + 22, y0 + 44, n[2], PX, ink, "Bold", anchor="lm", a=net_a)
            if n[3]:
                # prices arrive as their column comes into view (a cost ladder along the pan)
                sx = c.X(x0, y0)[0]
                pa = net_a * min(1.0, max(0.0, (1650.0 - sx) / 220.0)) if t < 66.5 else net_a
                c.wtext(x1 - 22, y0 + 44, n[4], PX, LIT if L else mix(LIT, (130, 136, 146), g), "Bold",
                        anchor="rm", a=pa)
            if grow > 0 and nid not in ("composition", "settings"):
                glyph(c, box[nid], nid, t, net_a * grow)
        # the picker's ring and one callout at a time
        if t >= 68.7:
            cur, prev = None, None
            for p in PICKS:
                if t >= p[1] - 0.45:
                    prev, cur = cur, p
            if cur:
                pid, tp, L = cur
                b1 = box[pid]
                c1 = ((b1[0] + b1[2]) / 2, (b1[1] + b1[3]) / 2)
                if prev and t < tp:
                    b0 = box[prev[0]]
                    c0 = ((b0[0] + b0[2]) / 2, (b0[1] + b0[3]) / 2)
                    u = ease((t - (tp - 0.45)) / 0.45)
                    cx, cy = c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u
                else:
                    cx, cy = c1
                hw, hh = BOXW / 2 + 16, (b1[3] - b1[1]) / 2 + 16
                col = LIT if L else (150, 156, 166)
                c.wrect(cx - hw, cy - hh, cx + hw, cy + hh, outline=col, width=7, r=22, a=fade(t, 68.7, T1, 0.3))
            for k, (pid, tp, L) in enumerate(PICKS):
                nd = ND[pid]
                dur = (PICKS[k + 1][1] - tp - 0.05) if k + 1 < len(PICKS) else (T1 - tp)
                callout(c, box[pid], nd["label"], nd["plabel"], tp, t, LIT if L else (150, 156, 166), dur)
        cap = fade(t, 54.5, T1 - 0.2, 0.5)
        c.text(40, 1050, "Prices per run: planning estimates", PX, INK2, "Semibold", anchor="ls", a=cap)
    if with_tag:
        tag(c, "Simulated", a=ramp(t, 46.8, 47.3))      # with the first box, not on the empty frame after H1
    return c.image().convert("RGB")


# ------------------------------------------------------------------------------------------------ the inset
def draw_inset(active=None, counts=None, w=560, h=200, pulse=0.0):
    """The network small (RGBA w x h): boxes and edges, no text. `active` (a node id or a set) is lit. With `counts`
    (node id -> evaluations), each box's fill follows log(count)."""
    box = layout(0.0)
    ys = [b[1] for b in box.values()] + [b[3] for b in box.values()]
    wy0, wy1 = min(ys) - 20, max(ys) + 20
    sx, sy = w / WORLD_W, h / (wy1 - wy0)
    c = Canvas(bg=None, w=w, h=h)
    c.rect(0, 0, w, h, fill=(*BG, 228), outline=(70, 78, 90), width=1.5, r=10)
    act = {active} if isinstance(active, str) else set(active or ())
    mx = max(counts.values()) if counts else 1
    P = lambda x, y: (x * sx, (y - wy0) * sy)
    for s, d in EDGES:
        b0, b1 = box[s], box[d]
        pts = [P(*q) for q in bezier((b0[2], (b0[1] + b0[3]) / 2), (b1[0], (b1[1] + b1[3]) / 2), 12)]
        hot = s in act or d in act
        c.line(pts, LIT if hot else LINE, width=2.0 if hot else 1.2, a=0.95)
    for n in NODES:
        x0, y0, x1, y1 = box[n[0]]
        (a0, b0), (a1, b1) = P(x0, y0), P(x1, y1)
        on = n[0] in act
        if counts is not None:
            v = counts.get(n[0], 0)
            f = math.log1p(v) / math.log1p(mx) if mx and v else 0.0
            fill = mix((34, 40, 50), AUTO, f)
        else:
            fill = (120, 96, 30) if on else NODE
        c.rect(a0, b0, a1, b1, fill=fill, outline=LIT if on else (96, 104, 116), width=2.2 if on else 1.0, r=3)
        if on and pulse > 0:
            g = 4 + 10 * pulse
            c.rect(a0 - g, b0 - g, a1 + g, b1 + g, outline=LIT, width=2, r=6, a=1 - pulse)
    return c.image()


def stills():
    out = HERE / "stills"
    out.mkdir(exist_ok=True)
    for t in (50.5, 56.0, 62.0, 65.5, 69.6, 70.9, 75.0):
        p = out / f"network_t{t:05.1f}.png"
        draw(t).save(p)
        print(p.name)


if __name__ == "__main__":
    if "--stills" in sys.argv:
        for f in (HERE / "stills").glob("network_t*.png"):
            f.unlink()
        stills()
    elif "--t" in sys.argv:
        i = sys.argv.index("--t")
        draw(float(sys.argv[i + 1])).save(sys.argv[i + 2])
