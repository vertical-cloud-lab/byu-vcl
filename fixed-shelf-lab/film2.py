"""The second fixed-shelf film (issue 505, 2026-12-05): safety, price, installation and two simulated years against the
vertical lift module, with PR #318's real models (``real_assets.py``).

    python3 film2.py list
    python3 film2.py still <shot> <t> [out.png]
    python3 film2.py render <shot> <f0> <f1> <out.mp4>

Shots of the first film (``film.py``) are reused for the recap through ``BY_NAME``; the new ones are here. The
numbers on screen come from ``safety/numbers.json`` and the benchmark results (``bench/``), read at build time, so a
change there needs a re-render, not a code change. ``make2.py`` cuts, narrates and mixes.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

import film as F
import geom as G
import layouts as LY
import overlay as O
import world as W
from film import fade, seg, track, clamp, cam_spline, title_item, draw_overlays, Shot, Gantry, build_A
from geom import T, Rz, Asm

HERE = Path(__file__).resolve().parent
FPS, SIZE = F.FPS, F.SIZE


def _json(rel, default):
    p = HERE / rel
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return default


NUM = _json("safety/numbers.json", {})


def num(key, default):
    """A headline number from the safety review (safety/numbers.json: {"numbers": [{"key", "value", ...}]})."""
    for row in NUM.get("numbers", []):
        if row.get("key") == key and row.get("value") is not None:
            return row["value"]
    return default


# ---------------------------------------------------------------- scene helpers
TOP = G.LEVELS - 1                                          # the top level (7): deck about 10.3 m up
H_TOP = G.deck_z(TOP) - 0.18 - G.TRUCK["stand0"] - 0.95     # platform raise for work at waist height there
LIVE = ("r0x0", 1, 0, TOP)                                  # the energized pallet the technician works at
POWDER = ("r0x0", 2, 1, 3)                                  # the powder-handling pallet


def live_pallet():
    a = Asm()
    a.extend(G.pallet())
    a.extend(G.h2d(), T(0.05, 0.06, 0))
    a.extend(G.ot2(with_rack=True), T(0.57, 0.08, 0))
    return a


def powder_pallet():
    """The HR-202i in an exhausted weighing enclosure with its duct fixed to the rack, and powder jars (aluminium alloy
    powders): what PR #318's safety batch puts round every open powder transfer."""
    a = Asm()
    a.extend(G.pallet())
    x0, x1, y0, y1, h = 0.10, 0.86, 0.10, 0.80, 0.62
    a.box("glass", x0, x1, y0, y0 + 0.01, 0.0, h)
    a.box("glass", x0, x0 + 0.01, y0, y1, 0.0, h)
    a.box("glass", x1 - 0.01, x1, y0, y1, 0.0, h)
    a.box("white", x0, x1, y1 - 0.02, y1, 0.0, h)
    a.box("white", x0, x1, y0, y1, h, h + 0.03)
    for (xa, xb) in ((x0, x0 + 0.03), (x1 - 0.03, x1)):
        a.box("grey", xa, xb, y0, y0 + 0.03, 0.0, h)
    a.extend(G.balance(), T(0.32, 0.30, 0))
    for i in range(5):
        a.cyl("alu", (0.20 + 0.11 * (i % 3), 0.22 + 0.13 * (i // 3), 0.0), (0, 0, 1), 0.035, 0.11, 16)
        a.cyl("dark", (0.20 + 0.11 * (i % 3), 0.22 + 0.13 * (i // 3), 0.11), (0, 0, 1), 0.037, 0.025, 16)
    # the exhaust duct: up from the enclosure's roof, through the back of the rack, to the ceiling
    a.cyl("grey", (0.48, 0.55, h + 0.03), (0, 0, 1), 0.075, 0.25, 20)
    return a


def duct_asm(s0):
    """The powder pallet's duct riser behind the rack, to the roof (fixed pallets can be ducted for good)."""
    a = Asm()
    b, pos, k = POWDER[1], POWDER[2], POWDER[3]
    x = G.pallet_x(b, pos) + 0.48
    z0 = G.deck_z(k) + 0.90
    a.rod("grey", s0.to_world((x, 0.55 - G.OVERHANG, z0)), s0.to_world((x, G.DEPTH + 0.25, z0)), 0.075, 16)
    a.rod("grey", s0.to_world((x, G.DEPTH + 0.25, z0)), s0.to_world((x, G.DEPTH + 0.25, G.CEIL + 0.3)), 0.075, 16)
    return a


def build_A2(st, extra=None, **kw):
    """build_A with extra special pallets {(bay, pos, level): Asm} in system r0x0."""
    orig = LY.Layout.static

    def static(self, rng, skip_sys=None, with_gantry_columns=True, levels=G.LEVELS, density=0.92, special=None):
        sp = {k: dict(v) for k, v in (special or {}).items()}
        sp.setdefault("r0x0", {}).update(extra or {})
        return orig(self, rng, skip_sys=skip_sys, with_gantry_columns=with_gantry_columns, levels=levels,
                    density=density, special=sp)
    LY.Layout.static = static
    try:
        return build_A(st, **kw)
    finally:
        LY.Layout.static = orig


def box_asm(mat, x0, x1, y0, y1, z0, z1):
    a = Asm()
    a.box(mat, x0, x1, y0, y1, z0, z1)
    return a


def shell_asm(mat, edge, x0, x1, y0, y1, z0, z1, w=0.025):
    """A translucent box with lit edges (a zone in the air)."""
    a = Asm()
    a.box(mat, x0, x1, y0, y1, z0, z1)
    for (xa, ya) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        a.box(edge, xa - w, xa + w, ya - w, ya + w, z0, z1)
    for z in (z0, z1):
        a.box(edge, x0, x1, y0 - w, y0 + w, z - w, z + w)
        a.box(edge, x0, x1, y1 - w, y1 + w, z - w, z + w)
        a.box(edge, x0 - w, x0 + w, y0, y1, z - w, z + w)
        a.box(edge, x1 - w, x1 + w, y0, y1, z - w, z + w)
    return a


for _k, _v in {"zone_orange": ((1.00, 0.55, 0.15), 0.0, 0.20, False), "edge_orange": ((1.00, 0.55, 0.15), 0.0, 1.0, False),
               "h2": ((0.45, 0.75, 1.00), 0.0, 0.22, False), "h2_edge": ((0.35, 0.65, 1.00), 0.0, 0.9, False),
               "dust": ((0.80, 0.62, 0.40), 0.0, 0.16, False), "drop": ((1.00, 0.30, 0.20), 0.0, 0.18, False),
               "drop_edge": ((1.00, 0.30, 0.20), 0.0, 0.9, False)}.items():
    G.MAT.setdefault(_k, _v)


def pallet_M(spec):
    _, b, pos, k = spec
    return T(G.pallet_x(b, pos), -G.OVERHANG, G.deck_z(k))


def lineman_card(P, a, items_left, items_right):
    """Inset card: a line crew's bucket at a pole beside our order picker at a rack, with what each has."""
    if a <= 0.01:
        return
    s = P.s
    x0, y0 = int(P.W - 1000 * s), int(170 * s)
    w, h = int(960 * s), int(560 * s)
    P.panel((x0, y0, x0 + w, y0 + h), alpha=0.94 * a, r=14)
    P.d.rectangle((x0, y0, x0 + int(7 * s), y0 + h), fill=O._rgba(O.ORANGE, a))
    P.text((x0 + 30 * s, y0 + 18 * s), "THE LINE-WORKER COMPARISON", 20, "Bold", O.ORANGE, a)
    # left: pole, lines, insulated boom and bucket
    gx, gy = x0 + 40 * s, y0 + 70 * s
    d = P.d
    ink = O._rgba(O.INK, a)
    d.rectangle((gx + 150 * s, gy, gx + 162 * s, gy + 230 * s), fill=O._rgba((120, 90, 60), a))
    d.rectangle((gx + 90 * s, gy + 18 * s, gx + 222 * s, gy + 28 * s), fill=O._rgba((120, 90, 60), a))
    for xx in (gx + 95 * s, gx + 156 * s, gx + 215 * s):
        d.ellipse((xx - 5 * s, gy + 8 * s, xx + 5 * s, gy + 18 * s), fill=O._rgba((230, 230, 230), a), outline=ink)
    for yy in (gy + 4 * s,):
        d.line((gx - 10 * s, yy + 9 * s, gx + 330 * s, yy + 9 * s), fill=O._rgba((60, 60, 60), a), width=int(2 * s))
    d.line((gx + 300 * s, gy + 230 * s, gx + 210 * s, gy + 70 * s), fill=O._rgba((240, 240, 240), a), width=int(9 * s))
    d.line((gx + 300 * s, gy + 230 * s, gx + 210 * s, gy + 70 * s), fill=O._rgba((235, 190, 20), a), width=int(5 * s))
    d.rounded_rectangle((gx + 182 * s, gy + 40 * s, gx + 236 * s, gy + 80 * s), radius=int(5 * s),
                        fill=O._rgba((240, 240, 240), a), outline=ink, width=int(2 * s))
    d.ellipse((gx + 198 * s, gy + 22 * s, gx + 216 * s, gy + 40 * s), fill=O._rgba((235, 190, 20), a))
    d.rectangle((gx + 260 * s, gy + 230 * s, gx + 340 * s, gy + 252 * s), fill=O._rgba((240, 240, 240), a),
                outline=ink)
    P.text((gx + 190 * s, gy + 262 * s), "Line crew", 22, "Bold", O.INK, a, anchor="ma")
    # right: order picker at a rack
    rx = x0 + w / 2 + 30 * s
    for i in range(4):
        yy = gy + 20 * s + i * 58 * s
        d.rectangle((rx + 170 * s, yy, rx + 330 * s, yy + 6 * s), fill=O._rgba((235, 120, 25), a))
    d.rectangle((rx + 170 * s, gy, rx + 176 * s, gy + 252 * s), fill=O._rgba((40, 80, 160), a))
    d.rectangle((rx + 324 * s, gy, rx + 330 * s, gy + 252 * s), fill=O._rgba((40, 80, 160), a))
    d.rectangle((rx + 196 * s, gy + 60 * s, rx + 250 * s, gy + 78 * s), fill=O._rgba((120, 120, 120), a))
    d.rectangle((rx + 80 * s, gy + 20 * s, rx + 92 * s, gy + 252 * s), fill=O._rgba((40, 40, 44), a))
    d.rectangle((rx + 92 * s, gy + 80 * s, rx + 160 * s, gy + 92 * s), fill=O._rgba((40, 40, 44), a))
    d.ellipse((rx + 120 * s, gy + 40 * s, rx + 138 * s, gy + 58 * s), fill=O._rgba((220, 235, 50), a))
    d.rectangle((rx + 118 * s, gy + 58 * s, rx + 140 * s, gy + 80 * s), fill=O._rgba((220, 235, 50), a))
    d.rectangle((rx + 40 * s, gy + 236 * s, rx + 165 * s, gy + 252 * s), fill=O._rgba((230, 225, 210), a),
                outline=ink)
    P.text((rx + 170 * s, gy + 262 * s), "Our technician", 22, "Bold", O.INK, a, anchor="ma")
    ty = gy + 300 * s
    for i, txt in enumerate(items_left):
        P.d.ellipse((x0 + 36 * s, ty + i * 34 * s + 7 * s, x0 + 50 * s, ty + i * 34 * s + 21 * s),
                    fill=O._rgba(O.GREEN, a))
        P.text((x0 + 60 * s, ty + i * 34 * s), txt, 21, "Regular", O.INK, a)
    for i, txt in enumerate(items_right):
        P.d.ellipse((x0 + w / 2 + 20 * s, ty + i * 34 * s + 7 * s, x0 + w / 2 + 34 * s, ty + i * 34 * s + 21 * s),
                    fill=O._rgba(O.RED, a))
        P.text((x0 + w / 2 + 44 * s, ty + i * 34 * s), txt, 21, "Regular", O.INK, a)
    P.text((x0 + 36 * s, y0 + h - 44 * s), "Line-work rules (OSHA 1910.269) don't cover lab gear; what carries over is the "
           "height and the rescue.", 17, "Regular", O.SUB, a)


def timer_badge(P, txt, a, color=(30, 36, 46)):
    if a <= 0.01:
        return
    s = P.s
    tw, th = P.tsize(txt, 40, "Bold")
    w, h = tw + int(60 * s), int(78 * s)
    x1 = P.W - int(48 * s)
    y0 = int(150 * s)
    P.panel((x1 - w, y0, x1, y0 + h), fill=color, alpha=0.88 * a, r=18)
    P.text((x1 - w / 2, y0 + h / 2), txt, 40, "Bold", (255, 255, 255), a, anchor="mm")


# ------------------------------------------------------------------------------------------- title
class Title2(F.Title):
    name, dur = "title2", 6.0

    def frame(self, st, t):
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        pos, foc, ang = cam_spline([(0, (-9.0, -19.0, 2.2), (6.0, 0.0, 6.0), 42),
                                    (self.dur, (-5.0, -15.5, 3.2), (8.0, 0.0, 6.4), 40)], t)
        st.camera(pos, foc, ang)

        def card(P):
            s = P.s
            a = fade(t, 0.4, self.dur + 1, 0.7)
            P.d.rectangle((0, 0, P.W, P.H), fill=(255, 255, 255, int(70 * a)))
            x, y = int(110 * s), int(P.H * 0.56)
            P.panel((x - 40 * s, y - 50 * s, x + 1180 * s, y + 260 * s), alpha=0.88 * a, r=16)
            P.d.rectangle((x - 40 * s, y - 50 * s, x - 30 * s, y + 260 * s), fill=O._rgba(O.ACCENT, a))
            P.text((x, y - 22 * s), "BYU VERTICAL CLOUD LAB  ·  ISSUE 505, A SECOND LOOK", 22, "Bold", O.ACCENT, a)
            P.text((x, y + 14 * s), "Fixed shelves: safe? worth it?", 70, "Bold", O.INK, a)
            P.text((x, y + 112 * s), "Safety, price, installation and two simulated years,", 32, "Regular", O.SUB, a)
            P.text((x, y + 154 * s), "against the vertical lift module, with the lab's own equipment", 32, "Regular",
                   O.SUB, a)
            P.text((x, y + 204 * s), "Everything shown is a design study: nothing here is built.", 24, "Regular",
                   O.SUB, a)
        return [("fn", card)]


# ------------------------------------------------------------------------------------------- safety 1: height
class Height(Shot):
    name, dur = "s_height", 30.0
    kicker, title = "Safety · 1", "A person up high, beside live equipment"

    def build(self, st):
        build_A2(st, {LIVE[1:]: live_pallet()})
        L = LY.Layout("A")
        self.s0 = L.systems[0]
        self.g = [Gantry(st, s) for s in L.systems]
        self.truck = W.Truck(st, with_tech=True)
        self.zone = F.zone_box(st)
        Mp = pallet_M(LIVE)
        # the limited approach boundary round the pallet's exposed parts (its instruments and its power box)
        lab = float(num("nfpa70e_limited_approach_fixed_parts_m", 1.0))
        p0 = (Mp @ np.array([0.0, 0.0, 0.0, 1]))[:3]
        p1 = (Mp @ np.array([G.PALLET, G.PALLET, 0.70, 1]))[:3]
        lo, hi = np.minimum(p0, p1), np.maximum(p0, p1)
        self.lab_m = lab
        self.zone_live = W.Dyn(st, shell_asm("zone_orange", "edge_orange", lo[0] - 0.05, hi[0] + 0.05,
                                             lo[1] - lab, hi[1] - 0.2, lo[2] + 0.02, hi[2] + 0.35), visible=False)
        self.live_pt = (Mp @ np.array([0.30, 0.10, 0.45, 1]))[:3]
        # Crown's standard lowering: the mast's full 10.36 m in about 25 s (safety/numbers.json); here from H_TOP
        self.v_low = float(num("platform_top_m", 10.363)) / float(num("descent_time_top_standard_s", 24.8))
        self.t_down = H_TOP / self.v_low

    def frame(self, st, t):
        th_n = math.pi / 2
        Pin = F.pivot_for_face(F.HX, -G.OVERHANG - 0.025, th_n)
        # 0-7 up to the top; 7-21 work and the comparison; 21-30 the descent (time-lapsed by `k`)
        t_down = self.t_down if self.t_down > 0 else 20.0
        k = max(1.0, t_down / 8.0)
        u = seg(t, 21.5, 21.5 + t_down / k)
        h = float(track([(0.0, 3.2), (6.5, H_TOP)], t)) if t < 21.5 else H_TOP * (1 - u) + 0.0 * u
        Mt = self.truck.place(Pin, th_n, h, forks="off")
        hands = None
        if 8.5 < t < 20.5:
            c = self.live_pt
            hands = [c + np.array([0.10, -0.08, 0.0]), c + np.array([-0.10, -0.06, 0.05])]
        self.truck.tech_pose(Mt @ T(0.17, 0.12, 0), hands)
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        F.zone_set(self.zone, "red")
        self.zone_live.show(9.0 < t < 21.5)
        top = self.s0.to_world((F.HX, -0.5, G.deck_z(TOP)))
        cams = [(0, (F.HX + 9.5, -11.5, 3.2), (F.HX, -0.6, 6.0), 48),
                (6.5, (F.HX + 7.0, -9.5, 8.0), (F.HX, -0.6, 8.8), 44),
                (9.0, (F.HX + 3.8, -5.8, 11.6), (F.HX + 0.2, -0.3, 9.7), 46),
                (20.5, (F.HX + 3.4, -5.4, 11.4), (F.HX + 0.2, -0.3, 9.6), 46),
                (23.0, (F.HX + 8.0, -10.5, 7.0), (F.HX, -0.6, 5.5), 50),
                (self.dur, (F.HX + 9.0, -12.0, 4.0), (F.HX, -0.6, 3.6), 50)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        plat_h = h + G.TRUCK["stand0"]
        items = [title_item(self, t, 21.0),
                 self.lab(st, (self.truck.Mplat @ np.array([0.2, -0.6, G.TRUCK["stand0"], 1]))[:3],
                          f"Platform floor {plat_h:.1f} m up ({plat_h / 0.3048:.0f} ft)", t, 2.0, 8.6, dx=150, dy=40,
                          color=O.ORANGE),
                 self.lab(st, self.live_pt, "Mains power at arm's length", t, 9.5, 14.0, dx=160, dy=-90,
                          color=O.RED, sub="120/208 V instruments, live while you work"),
                 self.lab(st, (self.zone_live.M @ np.array([0, 0, 0, 1]))[:3] * 0 + top + np.array([1.2, -1.0, 0.6]),
                          f"NFPA 70E limited approach: {self.lab_m:.1f} m", t, 10.0, 14.0, dx=150, dy=60,
                          color=O.ORANGE, sub="once a cover is off: unqualified people stay outside"),
                 ("fn", lambda P: lineman_card(P, fade(t, 14.0, 22.4, 0.5),
                                               ["Insulated, tested bucket truck",
                                                "A second trained person below",
                                                "Rescue drilled, first aid in 4 min",
                                                "Lines de-energized or covered"],
                                               ["A picking truck, not a work platform",
                                                "Live 120/208 V gear within reach",
                                                "Its power box out of reach (1.2 m)",
                                                "Truck fails: a hand valve below"]))]
        if t >= 21.5:
            left = max(0.0, t_down * (1 - u))
            items.append(("fn", lambda P: timer_badge(P, f"Down to the floor: {t_down - left:4.1f} / {t_down:.0f} s",
                                                       fade(t, 21.6, self.dur + 1, 0.3), (170, 50, 30))))
            if k > 1.01:
                items.append(("badge", f"{k:.1f}× speed", fade(t, 21.6, self.dur + 1, 0.3), 0))
            items.append(("caption", "In a fire or a fall, the way out is the platform's own lowering speed",
                          fade(t, 22.0, 25.9, 0.4)))
            items.append(("caption", "If the truck fails, someone below opens a manual valve: Crown doesn't publish its speed",
                          fade(t, 26.1, self.dur + 1, 0.4)))
        return items


# ------------------------------------------------------------------------------------------- safety 2: powder, H2
class Powder(Shot):
    name, dur = "s_powder", 26.0
    kicker, title = "Safety · 2", "Metal powder, hydrogen and ignition sources"

    def build(self, st):
        build_A2(st, {POWDER[1:]: powder_pallet()})
        L = LY.Layout("A")
        self.s0 = L.systems[0]
        self.g = [Gantry(st, s) for s in L.systems]
        st.static(duct_asm(self.s0))
        Mp = pallet_M(POWDER)
        c = (Mp @ np.array([0.48, 0.45, 0.35, 1]))[:3]
        self.pc = c
        self.dust = W.Dyn(st, shell_asm("dust", "edge_orange", c[0] - 1.0, c[0] + 1.0, c[1] - 1.4, c[1] + 0.9,
                                        c[2] - 0.75, c[2] + 0.95), visible=False)
        x1 = 2 * G.SYS_L + 1.5
        self.h2 = W.Dyn(st, shell_asm("h2", "h2_edge", -1.0, x1, -3.2, G.DEPTH + 0.6, 12.25, G.CEIL), visible=False)
        self.truck = W.Truck(st, with_tech=False)

    def frame(self, st, t):
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        self.dust.opacity(fade(t, 3.0, self.dur + 1, 0.8))
        self.h2.opacity(fade(t, 10.5, self.dur + 1, 1.2))
        P = (F.HX + 6.0, F.LANE_Y)
        self.truck.place(P, math.pi, 0.0, forks="on")
        cams = [(0, (self.pc[0] + 3.8, self.pc[1] - 5.0, self.pc[2] + 1.2), self.pc, 46),
                (8.0, (self.pc[0] + 4.5, self.pc[1] - 6.5, self.pc[2] + 3.5), self.pc + np.array([0, 0, 1.0]), 48),
                (14.0, (self.pc[0] + 6.0, -11.0, 11.5), (self.pc[0] - 1.0, 0.0, 11.8), 50),
                (20.0, (G.SYS_L + 1.0, -21.0, 8.0), (G.SYS_L, 0.0, 6.5), 50),
                (self.dur, (G.SYS_L + 2.5, -22.5, 7.0), (G.SYS_L, 0.0, 6.0), 50)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        gpt = self.s0.to_world((5.0, W.GANTRY_Y, G.PARK_Z))
        tp = (self.truck.Mbase @ np.array([-1.0, 0.0, 1.6, 1]))[:3]
        hd = self.s0.to_world((G.pallet_x(0, 1) + 0.3, 0.2, G.deck_z(2) + 0.4))
        return [title_item(self, t, 25.0),
                self.lab(st, self.pc + np.array([0.0, -1.4, 0.0]), "Aluminium alloy powder: a combustible dust",
                         t, 3.2, 10.5, dx=-150, dy=-110, color=O.ORANGE, sub="classified area round every open transfer"),
                self.lab(st, self.pc + np.array([0.0, 0.3, 1.2]), "Duct fixed to the rack: possible only if it never moves",
                         t, 5.5, 10.5, dx=140, dy=-60, color=O.GREEN),
                self.lab(st, (gpt[0], -2.0, 12.9), "Wet aluminium powder makes hydrogen: it rises",
                         t, 11.0, 19.5, dx=-120, dy=90, color=O.ACCENT),
                self.lab(st, gpt, "The gantry parks right where it collects", t, 13.0, 19.5, dx=140, dy=70,
                         color=O.RED, sub="motors, brakes and cables in the layer"),
                self.lab(st, tp, "A standard truck is not rated for a classified area", t, 19.5, 25.6, dx=120,
                         dy=-80, color=O.RED, sub="NFPA 505 types for hazardous locations"),
                self.lab(st, hd, "Heated beds and nozzles on the printers", t, 20.5, 25.6, dx=-120, dy=-60,
                         color=O.RED)]


# ------------------------------------------------------------------------------------------- safety 3: robots and people
class Robots(Shot):
    name, dur = "s_robots", 18.0
    kicker, title = "Safety · 3", "An arm overhead, people below"

    def build(self, st):
        build_A(st)
        L = LY.Layout("A")
        self.s0, self.s1 = L.systems
        self.g0 = Gantry(st, self.s0)
        self.g1 = Gantry(st, self.s1)
        self.person = W.PersonActor(st, vest=True)
        self.col = W.Dyn(st, shell_asm("drop", "drop_edge", -0.9, 0.9, -0.95, 0.75, 0.0, 1.0, 0.02))
        self.stop = W.Dyn(st, box_asm("hilite", -1.0, 1.0, -0.06, 0.06, 0.0, 0.03))

    def frame(self, st, t):
        # the gantry works levels 2-4, moving along x; the drop zone (a column to the floor) follows the carriage
        xc = float(track([(0.0, 6.6), (5.0, 3.4), (9.0, 3.4), (13.0, 7.2), (self.dur, 7.2)], t))
        lvl = float(track([(0.0, 4.0), (5.0, 2.0), (9.0, 2.0), (13.0, 3.0)], t))
        zb = G.deck_z(0) + 1.15 + G.PITCH * lvl
        B = self.g0.base(zb, xc)
        tcp = B + np.array([0.0, 0.62, -0.55 + 0.08 * math.sin(t * 1.3)])
        self.g0.set(zb, xc, tcp=tcp, td=(0, 0.4, -1.0), grip=0.5)
        self.g1.set(G.PARK_Z, 1.0)
        car = self.s0.to_world((xc, W.GANTRY_Y, 0.0))
        hz = zb - 1.0
        M = T(car[0], car[1], 0.0)
        M[2, 2] = max(hz, 0.5)
        self.col.set(M)
        # a person walks the aisle towards the zone and stops at its edge
        px = float(track([(0.0, 16.0), (8.0, xc + 2.4), (9.0, 3.4 + 2.3), (13.0, 3.4 + 2.3)], t))
        ph = 2 * math.pi * (t / 1.05)
        moving = t < 8.0
        self.person.place(T(px, -2.6, 0.0) @ Rz(math.pi), None, phase=ph if moving else 0.0,
                          amp=1.0 if moving else 0.0)
        self.stop.set(T(xc + 1.2, -2.6, 0.0) @ Rz(math.pi / 2))
        cams = [(0, (13.0, -12.0, 3.6), (6.5, -1.4, 3.6), 48),
                (9.0, (10.5, -11.0, 4.6), (5.0, -1.2, 3.8), 48),
                (self.dur, (11.0, -10.5, 6.0), (5.5, -1.0, 4.0), 48)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        return [title_item(self, t),
                self.lab(st, car + np.array([0, -0.9, 1.0]), "Keep-out zone moves with the arm", t, 2.0, 17.6,
                         dx=-150, dy=-80, color=O.RED, sub="a dropped part falls to the floor"),
                self.lab(st, (xc + 1.2, -2.6, 0.05), "Scanner stops a person at its edge", t, 8.5, 17.6, dx=140,
                         dy=-40, color=O.ORANGE),
                ("badge", "Truck in the aisle = gantry locked out (safety PLC)", fade(t, 11.0, 18.5, 0.4), 0,
                 (170, 50, 30))]


# ------------------------------------------------------------------------------------------- the safer way
class Retrieve(F.Deliver):
    """The delivery played backwards: the truck takes the pallet off the shelf and brings it down to the stand."""
    name, dur = "s_retrieve", 14.4
    kicker, title = "The safer way", "Bring the pallet down, not the person up"
    SPEED = 1.5

    def frame(self, st, t):
        F.Deliver.frame(self, st, max(0.0, 21.6 - self.SPEED * t))
        return [title_item(self, t),
                ("caption", "Forks on: the truck brings the pallet to a bench on the floor", fade(t, 1.0, 14.0, 0.4)),
                ("badge", f"{self.SPEED:.1f}× speed", fade(t, 0.5, 14.2, 0.3), 0)]


class FloorFix(Shot):
    """The spool swap of the maintenance shot, done standing on the floor at the staging stand."""
    name, dur = "s_floor", 12.0
    kicker, title = "The safer way", "The same job, on the floor"
    PERSON = (-4.40, -2.70)                 # north of the stand's pallet, in front of the A1 mini (world)
    TABLE = (-5.25, -2.80)

    def build(self, st):
        build_A(st)
        L = LY.Layout("A")
        self.g = [Gantry(st, s) for s in L.systems]
        fixed, rack, printp = F.hero_parts()
        Mp = F.STAND_PALLET_M
        self.fixed = W.Dyn(st, fixed, Mp)
        self.rack = W.Dyn(st, rack, Mp @ T(*F.RACK_IN_OT2))
        self.old = W.Dyn(st, G.spool_mesh("spool_a"))
        self.new = W.Dyn(st, G.spool_mesh("spool_b"))
        self.so = W.ArmActor(st, G.ArmGeom(**W.SO101), mats=("white", "dark", "dark"))
        self.person = W.PersonActor(st, vest=False)
        x, y = self.TABLE
        a = Asm()
        a.box("grey", x - 0.28, x + 0.28, y - 0.22, y + 0.22, 0.80, 0.84)
        for sx in (-1, 1):
            for sy in (-1, 1):
                a.box("dark", x + sx * 0.25 - 0.02, x + sx * 0.25 + 0.02, y + sy * 0.19 - 0.02, y + sy * 0.19 + 0.02,
                      0.0, 0.80)
        st.static(a)

    def frame(self, st, t):
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        Mp = F.STAND_PALLET_M
        self.fixed.set(Mp)
        F.so_pose(self.so, Mp, t)
        sp_on = Mp @ T(*F.SPOOL_LOCAL)
        x, y = self.TABLE
        put = T(x + 0.10, y + 0.02, 0.84 + 0.10)
        take = T(x - 0.16, y + 0.02, 0.84 + 0.10)
        u_off, u_on = seg(t, 2.0, 4.2), seg(t, 5.0, 7.4)

        def lerp(A, B_, u, lift=0.12):
            M = A.copy()
            M[:3, 3] = A[:3, 3] + (B_[:3, 3] - A[:3, 3]) * u + np.array([0, 0, lift * math.sin(math.pi * u)])
            return M
        Mold = lerp(sp_on, put, u_off)
        Mnew = lerp(take, sp_on, u_on)
        self.old.set(Mold)
        self.new.set(Mnew)
        hands = None
        if 1.6 < t < 4.4:
            c = Mold[:3, 3] + np.array([0.03, 0, 0])
            hands = [c + np.array([-0.06, 0.08, 0.06]), c + np.array([0.06, 0.08, 0.06])]
        elif 4.4 <= t < 7.6:
            c = Mnew[:3, 3] + np.array([0.03, 0, 0])
            hands = [c + np.array([-0.06, 0.08, 0.06]), c + np.array([0.06, 0.08, 0.06])]
        px, py = self.PERSON
        self.person.place(T(px, py, 0.0) @ Rz(-math.pi / 2), hands)
        foc = np.array([-4.55, -3.00, 1.10])
        cams = [(0, (-1.6, -2.35, 1.85), foc, 42), (self.dur, (-1.9, -2.05, 1.75), foc, 42)]
        pos, fo, ang = cam_spline(cams, t)
        st.camera(pos, fo, ang)
        return [title_item(self, t),
                ("caption", "No harness, no live work at height, and the gantry keeps working above",
                 fade(t, 1.0, 7.8, 0.4)),
                ("caption", "But in transit the pallet is unplugged: like a VLM tray, it needs a UPS or a shutdown",
                 fade(t, 8.0, 12.2, 0.4))]


# ------------------------------------------------------------------------------------------- VLM versus fixed
class Versus(Shot):
    name, dur = "versus", 16.0
    kicker, title = "Side by side", "Trays come down, or people go up"

    def build(self, st):
        import real_assets as R
        build_A(st)
        L = LY.Layout("A")
        self.g = [Gantry(st, s) for s in L.systems]
        lo, hi = R.vlm_bounds()
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        self.vlm_x = (G.SYS_L * 2 + 4.0, G.SYS_L * 2 + 4.0 + 3.63)
        a = Asm()
        for x in self.vlm_x:
            a.extend(R.vlm_asm(T(x, -11.0, 0.0) @ T(-cx, -cy, -lo[2])))
        st.static(a)
        self.vlm_top = (self.vlm_x[0] + 1.8, -11.0, hi[2] - lo[2])
        self.person = W.PersonActor(st, vest=False)
        self.truck = W.Truck(st, with_tech=True)

    def frame(self, st, t):
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        th_n = math.pi / 2
        Pin = F.pivot_for_face(F.HX + 3.05, -G.OVERHANG - 0.025, th_n)
        Mt = self.truck.place(Pin, th_n, H_TOP - 1.4, forks="off")
        self.truck.tech_pose(Mt @ T(0.17, 0.12, 0), None)
        x = self.vlm_x[0]
        self.person.place(T(x + 0.2, -13.2, 0.0) @ Rz(math.pi / 2), None)
        cams = [(0, (G.SYS_L * 2 + 14.0, -27.0, 4.0), (G.SYS_L + 6.0, -5.0, 5.0), 46),
                (self.dur, (G.SYS_L * 2 + 10.0, -25.0, 6.0), (G.SYS_L + 5.0, -5.0, 5.0), 48)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        return [title_item(self, t),
                self.lab(st, (self.vlm_x[0] + 1.4, -12.6, 1.6), "Kardex Shuttle (PR #318): the tray comes down",
                         t, 1.0, 15.6, dx=120, dy=-160, color=O.ACCENT, sub="robots and people stay on the floor"),
                self.lab(st, (Mt @ np.array([0, 0, 1.5, 1]))[:3], "Fixed shelves: the person goes up", t, 2.0, 15.6,
                         dx=-160, dy=-90, color=O.ORANGE)]


class Outro2(F.Outro):
    name, dur = "outro2", 7.0

    def frame(self, st, t):
        self.g[0].set(F.zb_for(4), 4.0)
        self.g[1].set(G.PARK_Z, 2.0)
        pos, foc, ang = cam_spline([(0, (-6.0, -21.0, 4.0), (9.0, 0.0, 6.0), 44),
                                    (self.dur, (-8.0, -25.0, 5.0), (9.5, 0.0, 6.2), 44)], t)
        st.camera(pos, foc, ang)

        def card(P):
            s = P.s
            a = fade(t, 0.3, self.dur + 2, 0.6)
            P.d.rectangle((0, 0, P.W, P.H), fill=(14, 20, 30, int(195 * a)))
            P.text((110 * s, 250 * s), "Fixed shelves: a second look", 64, "Bold", (255, 255, 255), a)
            lines = ["Concept animation for vertical-cloud-lab/byu-vcl issue 505. Nothing shown is built.",
                     "Models from PR #318: Opentrons OT-2, Bambu Lab A1 mini and H2D, the CubXL, A&D HR-202i,",
                     "UR12e with a Robotiq 2F-85, Kardex Shuttle XP 500, MakeHuman people.",
                     "Safety: a desk review against OSHA, NFPA and ANSI texts, not an engineering sign-off.",
                     "Costs: USD 2026, undiscounted, sources and stand-ins listed in bench/price.",
                     "Campaigns: the digital twin's two-year logs, replayed through PR #410's queue model.",
                     "Narration: Kokoro, a synthetic voice. Music: synthesized for this video."]
            for i, ln in enumerate(lines):
                P.text((112 * s, (350 + 50 * i) * s), ln, 30, "Regular", (225, 230, 238), a)
            P.text((112 * s, 740 * s), "BYU Vertical Cloud Lab", 34, "Bold", (130, 180, 255), a)
            P.fade((0, 0, 0), clamp((t - (self.dur - 1.2)) / 1.2))
        return [("fn", card)]


SHOTS2 = [Title2(), Height(), Powder(), Robots(), Retrieve(), FloorFix(), Versus(), Outro2()]
BY_NAME = {s.name: s for s in F.SHOTS}
BY_NAME.update({s.name: s for s in SHOTS2})


def nframes(shot):
    return int(round(shot.dur * FPS))


def make_stage(shot):
    st = W.Stage(SIZE)
    shot.build(st)
    return st


def render_range(name, f0, f1, out, t0=0.0):
    shot = BY_NAME[name]
    st = make_stage(shot)
    W_, H_ = SIZE
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
           out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        t = t0 + f / FPS
        items = shot.frame(st, t)
        img = draw_overlays(st.snap(), items)
        ff.stdin.write(np.ascontiguousarray(img[:, :, :3]).tobytes())
    ff.stdin.close()
    ff.wait()


def still(name, t, out):
    from PIL import Image
    shot = BY_NAME[name]
    st = make_stage(shot)
    items = shot.frame(st, t)
    Image.fromarray(draw_overlays(st.snap(), items)).save(out)


def stills(name, times, prefix):
    from PIL import Image
    shot = BY_NAME[name]
    st = make_stage(shot)
    for t in times:
        items = shot.frame(st, t)
        Image.fromarray(draw_overlays(st.snap(), items)).save(f"{prefix}_{name}_{t:05.2f}.png")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "list":
        for s in SHOTS2:
            print(f"{s.name:12s} {s.dur:5.1f}s {nframes(s)} frames")
    elif cmd == "still":
        still(sys.argv[2], float(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else f"/tmp/fsl/{sys.argv[2]}.png")
    elif cmd == "stills":
        stills(sys.argv[2], [float(x) for x in sys.argv[3].split(",")], sys.argv[4])
    elif cmd == "render":
        render_range(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5],
                     float(sys.argv[6]) if len(sys.argv) > 6 else 0.0)
