"""The fixed-shelf vertical lab film: every shot, rendered off-screen with PyVista, text drawn with PIL.

    python3 film.py list                          # shots and durations
    python3 film.py still <shot> <t> [out.png]    # one frame
    python3 film.py render <shot> <f0> <f1> <out.mp4>   # frames f0..f1-1 of a shot, piped to ffmpeg

`make.py` runs the renders in parallel, joins the shots and lays the audio under them.
"""
from __future__ import annotations

import math
import os
import random
import subprocess
import sys

import numpy as np

import geom as G
import layouts as LY
import overlay as O
import world as W
from geom import T, Rz, Asm

if os.environ.get("FSL_REAL", "1") == "1":       # PR #318's real models in place of the boxes (real_assets.py)
    import real_assets
    real_assets.install()

FPS = int(os.environ.get("FSL_FPS", "30"))
SIZE = tuple(int(v) for v in os.environ.get("FSL_SIZE", "1920x1080").split("x"))

# ---------------------------------------------------------------- easing and tracks


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease2(u):
    u = clamp(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def seg(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def track(keys, t, fn=ease):
    """keys: [(time, value)], eased between consecutive keys, held outside."""
    if t <= keys[0][0]:
        return np.asarray(keys[0][1], float)
    for (ta, va), (tb, vb) in zip(keys[:-1], keys[1:]):
        if t <= tb:
            u = fn((t - ta) / (tb - ta)) if tb > ta else 1.0
            va, vb = np.asarray(va, float), np.asarray(vb, float)
            return va + (vb - va) * u
    return np.asarray(keys[-1][1], float)


def fade(t, a, b, d=0.4):
    """1 between a and b with d-second ramps, 0 outside."""
    return clamp((t - a) / d) * clamp((b - t) / d)


def cam_spline(keys, t):
    """keys: [(time, pos, focal, angle)]. Catmull-Rom through the keys, eased over the whole span."""
    t0, t1 = keys[0][0], keys[-1][0]
    if len(keys) == 1:
        k = keys[0]
        return np.asarray(k[1], float), np.asarray(k[2], float), k[3]
    u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
    n = len(keys) - 1
    s = u * n
    i = min(int(s), n - 1)
    f = s - i

    def cr(vals):
        p0 = np.asarray(vals[max(i - 1, 0)], float)
        p1 = np.asarray(vals[i], float)
        p2 = np.asarray(vals[i + 1], float)
        p3 = np.asarray(vals[min(i + 2, n)], float)
        f2, f3 = f * f, f * f * f
        return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f2 + (-p0 + 3 * p1 - 3 * p2 + p3) * f3)

    pos = cr([k[1] for k in keys])
    foc = cr([k[2] for k in keys])
    ang = float(cr([[k[3]] for k in keys])[0])
    return pos, foc, ang


# ---------------------------------------------------------------- the A world (the scenario's hall)
LANE_Y = -(G.OVERHANG + W.LANE_OFF)
HERO = ("r0x0", 1, 0, 4)                    # system, bay, position, level of the delivered pallet
P2 = ("r0x0", 1, 1, 5)                      # the CubXL pallet one level up
FORK_X, STAGE_X = -8.0, -4.0                # spurs of the fork stand and of the staging stand
FORK_FACE_Y = LANE_Y - 1.0
PICK_FACE_Y = LANE_Y - 1.65
STAND_DECK = 0.89
H_PICK = STAND_DECK - (G.TRUCK["fork0"] + 0.035)          # platform raise at which the forks carry the pallet
HERO_LOCAL = dict(ot2=(0.04, 0.05, 0.0), a1=(0.80, 0.06, 0.0), bal=(0.82, 0.44, 0.0), so=(0.74, 0.40, 0.0),
                  bin=(0.68, 0.03, 0.0))
RACK_IN_OT2 = (0.04 + 0.30, 0.05 + 0.14, 0.10)            # the vial rack's corner, hero-pallet coordinates
RACK_IN_CUBXL = ((0.03 + 0.075, 0.08 + 0.425, 0.08) if os.environ.get("FSL_REAL", "1") == "1"
                 else (0.03 + 0.091, 0.08 + 0.042, 0.058))  # where it goes on P2 (the real CubXL's deck)
PRINT_LOCAL = (0.96, 0.21, 0.087)                         # centre of the A1 mini's bed, hero coordinates
SPOOL_LOCAL = (0.80 + 0.31, 0.06 + 0.12, 0.18)            # side spool origin, hero coordinates
BIN_DROP = (0.73, 0.09, 0.03)


def truck_M(P, theta, h):
    ld = G.TRUCK["load_dist"]
    Ox, Oy = P[0] - ld * math.cos(theta), P[1] - ld * math.sin(theta)
    return T(Ox, Oy, 0) @ Rz(theta) @ T(0, 0, h)


def pallet_on_truck(Mplat):
    return Mplat @ T(0.035, G.PALLET / 2, G.TRUCK["fork0"] + 0.035) @ Rz(-math.pi / 2)


def pivot_for_face(face_x, face_y, theta):
    """Pivot point that puts the fork face at (face_x, face_y) with heading theta."""
    ld = G.TRUCK["load_dist"]
    return (face_x + ld * math.cos(theta), face_y + ld * math.sin(theta))


STAND_PALLET_M = pallet_on_truck(truck_M(pivot_for_face(STAGE_X, PICK_FACE_Y, -math.pi / 2), -math.pi / 2, H_PICK))
FORKS_AT_STAND_M = truck_M(pivot_for_face(FORK_X, FORK_FACE_Y, -math.pi / 2), -math.pi / 2, 0.0)


def hero_parts(spool="spool_a", with_rack=True, with_print=True):
    """The hero pallet's fixed part and its loose parts, each in hero-pallet coordinates."""
    fixed = Asm()
    fixed.extend(G.pallet())
    fixed.extend(G.ot2(with_rack=False), T(*HERO_LOCAL["ot2"]))
    fixed.extend(G.a1mini(spool=None, side_spool=True), T(*HERO_LOCAL["a1"]))
    fixed.extend(G.balance(), T(*HERO_LOCAL["bal"]))
    b = HERO_LOCAL["bin"]
    fixed.box("accent", b[0], b[0] + 0.10, b[1], b[1] + 0.12, 0.0, 0.01)
    for (x0, x1, y0, y1) in ((b[0], b[0] + 0.006, b[1], b[1] + 0.12), (b[0] + 0.094, b[0] + 0.10, b[1], b[1] + 0.12),
                             (b[0], b[0] + 0.10, b[1], b[1] + 0.006), (b[0], b[0] + 0.10, b[1] + 0.114, b[1] + 0.12)):
        fixed.box("accent", x0, x1, y0, y1, 0.0, 0.05)
    rack = G.vial_rack()
    printp = Asm().box("accent", -0.025, 0.025, -0.025, 0.025, 0.0, 0.035)
    return fixed, rack, printp


def build_A(st, rng_seed=7, hero_in_rack=True, gantry_cols=True, special_p2=True):
    """The A hall: one row of two systems at the back wall, the open floor with the staging area in front."""
    L = LY.Layout("A")
    rng = random.Random(rng_seed)
    skip = {"r0x0": {(HERO[1], HERO[2], HERO[3])}}
    special = {}
    if special_p2:
        p2 = Asm()
        p2.extend(G.pallet())
        p2.extend(G.cubxl(slot_rack=False), T(0.03, 0.08, 0))
        p2.extend(W.so101_static((0.95, 0.55, 0), (0.85, 0.30, 0.12)))
        special = {"r0x0": {(P2[1], P2[2], P2[3]): p2}}
    a = L.static(rng, skip_sys=skip, with_gantry_columns=gantry_cols, special=special)
    a.extend(W.building(-16, 36, -18, 3.0, back_wall_y=LY.WALL_Y))
    # staging area: guide lines to the fork stand and to the staging stand
    a.extend(W.line_strip([(-11.0, LANE_Y), (-3.0, LANE_Y)]))
    for x, y in ((FORK_X, FORK_FACE_Y - 0.4), (STAGE_X, PICK_FACE_Y - 0.4)):
        a.extend(W.line_strip([(x, LANE_Y), (x, y)]))
        a.extend(W.ring((x, LANE_Y), 0.22))
    a.extend(G.fork_stand(), FORKS_AT_STAND_M)
    # staging stand under the pallet, and the cart
    c = STAND_PALLET_M @ np.array([G.PALLET / 2, G.PALLET / 2, 0, 1])
    for dx in (-0.45, 0.45):
        a.box("grey", c[0] + dx - 0.05, c[0] + dx + 0.05, c[1] - 0.52, c[1] + 0.52, 0.0, STAND_DECK - G.PALLET_H)
    a.box("dark", c[0] - 0.55, c[0] + 0.55, c[1] - 0.55, c[1] + 0.55, 0.0, 0.01)
    cx = c[0] + 1.55
    a.box("grey", cx - 0.40, cx + 0.40, c[1] - 0.60, c[1] + 0.60, 0.80, 0.85)
    a.box("grey", cx - 0.40, cx + 0.40, c[1] - 0.60, c[1] + 0.60, 0.25, 0.29)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.box("dark", cx + sx * 0.37 - 0.02, cx + sx * 0.37 + 0.02, c[1] + sy * 0.57 - 0.02,
                  c[1] + sy * 0.57 + 0.02, 0.06, 0.82)
            a.cyl("rubber", (cx + sx * 0.33, c[1] + sy * 0.52, 0.06), (0, 1, 0), 0.06, 0.04, 12)
    # floor markings: the truck zone in front of each system is drawn live; walkway stripe by the staging area
    a.box("floor_mark", -13.0, -1.5, -6.2, -6.1, 0.0, 0.006)
    st.static(a)
    return L


class Gantry:
    """An A-type gantry of one system: the X beam, the carriage and the hanging arm."""

    def __init__(self, st, sysobj, zb=G.PARK_Z, xc=1.0):
        _, beam, car = W.gantry_A_fixed()
        self.s = sysobj
        self.beam = W.Dyn(st, beam)
        self.car = W.Dyn(st, car)
        self.arm = W.ArmActor(st, G.ArmGeom())
        self.set(zb, xc)

    def base(self, zb, xc):
        return self.s.to_world((xc, W.ARM_BASE_DY, zb + W.ARM_BASE_DZ))

    def set(self, zb, xc, tcp=None, td=(0, 0, -1), grip=0.6, show=True):
        self.beam.set(self.s.M @ T(0, 0, zb))
        self.car.set(self.s.M @ T(xc, 0, zb))
        B = self.base(zb, xc)
        if tcp is None:
            tcp = B + self.s.M[:3, :3] @ np.array([0.0, 0.12, -0.55])
            td = self.s.M[:3, :3] @ np.array([0.0, 0.4, -1.0])
        J = self.arm.g.solve(B, tcp, td)
        self.arm.pose(J, grip)
        self.J = J
        for d in (self.beam, self.car):
            d.show(show)
        self.arm.show(show)
        return J


def zb_for(level):
    return G.deck_z(level) + 1.15


# ---------------------------------------------------------------- shots
class Shot:
    name = ""
    dur = 5.0
    kicker = ""
    title = ""

    def build(self, st):
        pass

    def frame(self, st, t):
        return []

    # helpers for overlays
    def lab(self, st, p, txt, t, a, b, dx=80, dy=-60, sub=None, color=O.ACCENT):
        f = fade(t, a, b)
        if f <= 0:
            return None
        x, y, z = st.project(p)
        if z <= 0 or z >= 1:
            return None
        return ("label", (x, y), txt, dx, dy, f, color, sub)


def draw_overlays(img, items):
    P = O.Painter(img)
    for it in items:
        if it is None:
            continue
        k = it[0]
        if k == "title":
            P.title(it[1], it[2], it[3])
        elif k == "label":
            _, xy, txt, dx, dy, f, color, sub = it
            P.label(xy, txt, dx, dy, f, color, sub)
        elif k == "badge":
            P.badge(it[1], it[2], it[3] if len(it) > 3 else 0, it[4] if len(it) > 4 else (30, 36, 46))
        elif k == "caption":
            P.caption(it[1], it[2])
        elif k == "inset":
            P.inset(it[1], it[2], it[3], stats=it[4] if len(it) > 4 else None)
        elif k == "fade":
            P.fade(it[1], it[2])
        elif k == "fn":
            it[1](P)
    return P.result()


def title_item(shot, t, hold=None):
    end = shot.dur if hold is None else hold
    return ("title", shot.kicker, shot.title, fade(t, 0.2, end - 0.1, 0.5))


# ------------------------------------------------------------------------------------------- 0 title
class Title(Shot):
    name, dur = "title", 5.0

    def build(self, st):
        build_A(st)
        self.g = [Gantry(st, s) for s in LY.Layout("A").systems]
        self.hero = None

    def frame(self, st, t):
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        pos, foc, ang = cam_spline([(0, (-9.0, -19.0, 2.2), (6.0, 0.0, 6.0), 42),
                                    (self.dur, (-5.0, -15.5, 3.2), (8.0, 0.0, 6.4), 40)], t)
        st.camera(pos, foc, ang)

        def card(P):
            s = P.s
            a = fade(t, 0.5, self.dur + 1, 0.7)
            P.d.rectangle((0, 0, P.W, P.H), fill=(255, 255, 255, int(70 * a)))
            x, y = int(110 * s), int(P.H * 0.58)
            P.panel((x - 40 * s, y - 50 * s, x + 1060 * s, y + 230 * s), alpha=0.86 * a, r=16)
            P.d.rectangle((x - 40 * s, y - 50 * s, x - 30 * s, y + 230 * s), fill=O._rgba(O.ACCENT, a))
            P.text((x, y - 22 * s), "BYU VERTICAL CLOUD LAB  ·  CONCEPT", 22, "Bold", O.ACCENT, a)
            P.text((x, y + 14 * s), "Fixed shelves, moving robots", 70, "Bold", O.INK, a)
            P.text((x, y + 112 * s), "Fixed racks tied to the ceiling, a line-following truck,", 32, "Regular", O.SUB, a)
            P.text((x, y + 154 * s), "and gantry arms that ride X and Z rails", 32, "Regular", O.SUB, a)
        return [("fn", card)]


# ------------------------------------------------------------------------------------------- 1 why
class Why(Shot):
    name, dur = "why", 12.0
    kicker, title = "The premise", "Tall mobile arms sway"

    def build(self, st):
        self.L = build_A(st, gantry_cols=False)
        s0 = self.L.systems[0]
        self.s0 = s0
        base, col = G.mobile_lift(6.6)
        self.lift_pos = (6.9, -1.35)
        self.lbase = W.Dyn(st, base)
        self.lcol = W.Dyn(st, col)
        self.larm = W.ArmActor(st, G.ArmGeom(up=True, scale=1.0))
        # gantry columns grow, beams drop in
        self.cols = []
        for s in self.L.systems:
            stt, _, _ = W.gantry_A_fixed()
            self.cols.append(W.Dyn(st, stt))
        self.g = [Gantry(st, s) for s in self.L.systems]
        hl = Asm()
        for s in self.L.systems:
            for i in range(G.NBAY + 1):
                x0 = i * G.BAY + G.UPW / 2
                for y in (G.UPW / 2, G.DEPTH - G.UPW / 2):
                    p0 = s.to_world((x0, y, G.UP_H))
                    p1 = s.to_world((x0, y, G.CEIL - 0.2))
                    hl.rod("hilite", p0, p1, 0.06, 8)
        self.hl = W.Dyn(st, hl)

    def frame(self, st, t):
        # sway grows as the column rises; then the lift fades and the rails grow
        rise = seg(t, 0.0, 2.6)
        amp = math.radians(2.2) * rise
        phi = amp * math.sin(2 * math.pi * 0.75 * t)
        lift_a = 1.0 - seg(t, 5.6, 6.8)
        x, y = self.lift_pos
        Mb = T(x, y, 0) @ Rz(math.pi / 2)
        self.lbase.set(Mb)
        H = 1.0 + 5.6 * rise
        Mc = Mb @ G.Rx(phi) @ T(0, 0, 0) @ np.diag([1, 1, (0.33 + H + 0.1) / (0.33 + 6.6 + 0.1), 1])
        self.lcol.set(Mc)
        top = (Mb @ G.Rx(phi) @ np.array([0, 0, 0.33 + H + 0.10, 1]))[:3]
        tgt = self.s0.to_world((G.pallet_cx(2, 0), 0.25, G.deck_z(3) + 0.25))
        tgt = tgt + (top - (Mb @ np.array([0, 0, 0.33 + H + 0.10, 1]))[:3]) * 1.0
        J = self.larm.g.solve(top, tgt, (0, 1, -0.3), elbow_up=True)
        self.larm.pose(J)
        for d in (self.lbase, self.lcol):
            d.opacity(lift_a)
        self.larm.show(lift_a > 0.5)
        # ties highlight, then the rails
        hl = fade(t, 6.0, 9.2, 0.5)
        self.hl.opacity(0.9 * hl)
        g = seg(t, 7.4, 9.4)
        for s, c in zip(self.L.systems, self.cols):
            c.set(s.M @ np.diag([1, 1, max(g, 0.002), 1]))
            c.show(g > 0.003)
        drop = seg(t, 9.0, 10.6)
        work = seg(t, 10.6, 12.0)
        for i, gn in enumerate(self.g):
            z = G.PARK_Z + 2.0 * (1 - drop)
            if i == 0:
                z = G.PARK_Z + (zb_for(3) - G.PARK_Z) * work + 2.0 * (1 - drop)
            gn.set(z, 1.0 + 3.0 * work * (i == 0), show=drop > 0.01)
        pos, foc, ang = cam_spline([(0, (1.6, -11.8, 2.4), (6.6, -0.8, 3.6), 50),
                                    (5.2, (0.6, -12.6, 3.4), (6.8, -0.6, 4.4), 50),
                                    (7.4, (-3.0, -15.0, 5.0), (7.5, 0.0, 6.0), 44),
                                    (self.dur, (-5.5, -18.5, 6.5), (9.0, 0.0, 6.8), 44)], t)
        st.camera(pos, foc, ang)
        out = [title_item(self, t, 5.6),
               self.lab(st, top, "Sways more the higher it reaches", t, 1.4, 5.8, dx=110, dy=-40),
               self.lab(st, self.s0.to_world((G.BAY * 2 + 0.04, 0.05, G.CEIL - 0.6)), "Racks tied to the ceiling",
                        t, 6.2, 9.6, dx=120, dy=60),
               self.lab(st, self.s0.to_world((-0.42, W.GANTRY_Y, 5.0)), "Arms on rails instead", t, 9.2, 12.0,
                        dx=-140, dy=-20)]
        if t > 5.6:
            out.append(("title", "The idea", "Fixed shelves, moving robots", fade(t, 5.8, self.dur + 1, 0.5)))
        return out


# ------------------------------------------------------------------------------------------- 2 system
class System(Shot):
    name, dur = "system", 14.5
    kicker, title = "One shelf system", "Fixed racks, a gantry arm"

    def build(self, st):
        self.L = build_A(st)
        self.s0, self.s1 = self.L.systems
        self.g0 = Gantry(st, self.s0)
        self.g1 = Gantry(st, self.s1)

    def frame(self, st, t):
        # gantry 0 drops to level 2, the carriage crosses, then it parks again
        z = track([(6.8, G.PARK_Z), (9.0, zb_for(2)), (11.6, zb_for(2)), (13.8, G.PARK_Z)], t)
        x = track([(9.0, 1.0), (11.4, 7.6), (13.8, 7.6)], t)
        self.g0.set(float(z), float(x))
        self.g1.set(G.PARK_Z, 2.0)
        pos, foc, ang = cam_spline([(0, (-8.5, -17.0, 3.4), (5.0, 0.0, 5.6), 46),
                                    (7.0, (2.5, -16.5, 5.5), (5.0, 0.0, 6.3), 46),
                                    (self.dur, (12.5, -19.0, 7.0), (6.5, 0.0, 6.8), 46)], t)
        st.camera(pos, foc, ang)
        s0 = self.s0
        bx = G.pallet_x(0, 1)
        return [title_item(self, t),
                self.lab(st, s0.to_world((G.BAY * 1 + G.UPW / 2, 0.0, G.UP_H - 0.1)), "8 levels, 11.6 m racks", t,
                         0.8, 7.0, dx=150, dy=60),
                self.lab(st, s0.to_world((bx + 0.6, -0.08, G.deck_z(1) + 0.02)), "Two 48 × 48 in pallets per level",
                         t, 2.0, 7.0, dx=-120, dy=70, sub="on 120 in beams"),
                self.lab(st, s0.to_world((G.BAY * 2 + 1.5, 0.0, G.level_z(0) - 0.1)),
                         "Bottom shelf raised 8 in", t, 3.4, 7.0, dx=120, dy=40),
                self.lab(st, s0.to_world((float(x) + 2.0, W.GANTRY_Y, float(z))), "X rail, belt-driven", t, 7.4,
                         12.6, dx=100, dy=-70),
                self.lab(st, s0.to_world((-0.42, W.GANTRY_Y, 4.0)), "Z rails", t, 7.8, 12.6, dx=-110, dy=10),
                self.lab(st, s0.to_world((G.SYS_L * 0.7, W.GANTRY_Y, G.PARK_Z)), "Parks at 12.9 m, above the truck",
                         t, 12.0, 14.5, dx=60, dy=70)]


# ------------------------------------------------------------------------------------------- 3 load
class Load(Shot):
    name, dur = "load", 16.0
    kicker, title = "Loading a pallet", "Instruments on a 48 × 48 in pallet"

    def build(self, st):
        build_A(st)
        self.g = [Gantry(st, s) for s in LY.Layout("A").systems]
        self.Mp = STAND_PALLET_M
        fixed, rack, _ = hero_parts()
        self.pal = W.Dyn(st, G.pallet(), self.Mp)
        hp = HERO_LOCAL
        self.items = {}
        ot = G.ot2(with_rack=False)
        ot.extend(G.vial_rack(), T(0.30, 0.14, 0.10))
        self.items["ot2"] = W.Dyn(st, ot)
        self.items["a1"] = W.Dyn(st, G.a1mini(spool="spool_a", side_spool=True))
        self.items["bal"] = W.Dyn(st, G.balance())
        b = hp["bin"]
        bin_ = Asm().box("accent", 0, 0.10, 0, 0.12, 0.0, 0.05)
        self.items["bin"] = W.Dyn(st, bin_)
        self.so = W.ArmActor(st, G.ArmGeom(**W.SO101), mats=("white", "dark", "dark"))
        self.so_base = W.Dyn(st, Asm().box("dark", -0.05, 0.05, -0.05, 0.05, 0.0, 0.04))
        self.person = W.PersonActor(st)
        c = self.Mp @ np.array([G.PALLET / 2, G.PALLET / 2, 0, 1])
        self.cart = np.array([c[0] + 1.55, c[1], 0.85])
        self.sched = [("ot2", 1.2, 3.6), ("a1", 4.0, 5.8), ("bal", 6.2, 7.8), ("bin", 8.0, 9.0), ("so", 9.2, 10.6)]

    def item_M(self, key, t):
        hp = HERO_LOCAL
        local = {"ot2": hp["ot2"], "a1": hp["a1"], "bal": hp["bal"], "bin": hp["bin"], "so": hp["so"]}[key]
        final = self.Mp @ T(*local)
        start = final.copy()
        off = {"ot2": (0.0, -0.10), "a1": (0.25, 0.25), "bal": (0.10, -0.35), "bin": (-0.2, 0.3), "so": (0.0, 0.0)}[key]
        start[:3, 3] = self.cart + np.array([-0.35 + off[0], off[1], 0.0])
        a, b = [(s, e) for (k, s, e) in self.sched if k == key][0]
        u = seg(t, a, b)
        p0, p1 = start[:3, 3], final[:3, 3]
        lift = 0.18 * math.sin(math.pi * u)
        M = final.copy()
        M[:3, 3] = p0 + (p1 - p0) * u + np.array([0, 0, lift])
        return M, u, (a, b)

    def frame(self, st, t):
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        hands = None
        active = None
        for key, a, b in self.sched:
            M, u, _ = self.item_M(key, t)
            if key == "so":
                base = M[:3, 3]
                self.so_base.set(T(*base))
                live = seg(t, 11.0, 15.5)
                ph = 2 * math.pi * live
                tgt = (self.Mp @ np.array([0.73 + 0.10 * math.sin(ph), 0.14 + 0.05 * math.cos(ph), 0.12 + 0.05 * math.sin(2 * ph), 1]))[:3]
                if t < 10.6:
                    tgt = base + np.array([0.0, 0.05, 0.30])
                J = self.so.g.solve(base, tgt, (0, 0, -1))
                self.so.pose(J, 0.4)
            else:
                self.items[key].set(M)
            if a - 0.3 <= t <= b + 0.2:
                active = M[:3, 3]
        # the person stands between the cart and the pallet
        c = self.cart
        pp = np.array([c[0] - 0.62, c[1] - 0.15, 0.0])
        face = math.pi
        if active is not None:
            d = active - pp
            face = math.atan2(d[1], d[0])
            hands = [active + np.array([0.0, -0.16, 0.18]), active + np.array([0.0, 0.16, 0.18])]
            if np.linalg.norm(d[:2]) > 0.75:
                hands = None
        self.person.place(T(*pp) @ Rz(face), hands)
        pos, foc, ang = cam_spline([(0, (-6.3, -6.2, 3.0), (-3.75, -3.55, 0.9), 44),
                                    (9.0, (-6.0, -6.0, 3.0), (-3.85, -3.6, 0.95), 40),
                                    (self.dur, (-5.0, -5.05, 3.45), (-4.05, -3.45, 1.0), 32)], t)
        st.camera(pos, foc, ang)
        Mp = self.Mp
        out = [title_item(self, t),
               self.lab(st, (Mp @ np.array([G.PALLET, G.PALLET, -0.07, 1]))[:3], "48 × 48 in pallet", t, 0.6, 4.4,
                        dx=-110, dy=70, sub="the widest standard pallet"),
               self.lab(st, (Mp @ np.array([0.35, 0.30, 0.62, 1]))[:3], "OT-2 liquid handler", t, 3.4, 15.6,
                        dx=170, dy=-150),
               self.lab(st, (Mp @ np.array([0.98, 0.18, 0.36, 1]))[:3], "Bambu A1 mini printer", t, 5.6, 15.6,
                        dx=-150, dy=-170),
               self.lab(st, (Mp @ np.array([0.92, 0.58, 0.14, 1]))[:3], "Balance", t, 7.6, 15.6, dx=-200, dy=30),
               self.lab(st, (Mp @ np.array([0.74, 0.40, 0.22, 1]))[:3], "SO-101 arm", t, 10.4, 15.6, dx=210, dy=150,
                        sub="tends the instruments on this pallet")]
        return out


# ------------------------------------------------------------------------------------------- 4 forks on
class ForksOn(Shot):
    name, dur = "forks_on", 11.0
    kicker, title = "The truck", "Forks clip on"

    def build(self, st):
        build_A(st)
        self.g = [Gantry(st, s) for s in LY.Layout("A").systems]
        self.truck = W.Truck(st)
        self.pal = W.Dyn(st, hero_full(), STAND_PALLET_M)
        self.so = W.ArmActor(st, G.ArmGeom(**W.SO101), mats=("white", "dark", "dark"))
        self.route = W.Dyn(st, route_lines([(FORK_X, LANE_Y), (FORK_X, FORK_FACE_Y - 0.4)],
                                           [(FORK_X, LANE_Y), (STAGE_X, LANE_Y)]))

    def frame(self, st, t):
        th0 = -math.pi / 2
        Pin = pivot_for_face(FORK_X, FORK_FACE_Y, th0)
        P = track([(0.0, (FORK_X, LANE_Y)), (2.8, Pin), (4.2, Pin), (6.4, (FORK_X, LANE_Y)), (7.6, (FORK_X, LANE_Y)),
                   (10.6, (STAGE_X, LANE_Y))], t)
        th = float(track([(6.4, th0), (7.6, 0.0)], t))
        h = float(track([(2.9, 0.0), (3.6, 0.05), (10.0, 0.05), (10.8, 0.0)], t))
        attached = t >= 3.4
        if attached:
            self.truck.place(P, th, h, forks="on")
        else:
            self.truck.place(P, th, h, forks="at", fork_M=FORKS_AT_STAND_M)
        so_pose(self.so, STAND_PALLET_M, t)
        self.route.opacity(fade(t, 0.0, 11.0, 0.3))
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        tp = (self.truck.Mbase @ np.array([-1.0, 0, 0, 1]))[:3]
        pos, foc, ang = cam_spline([(0, (FORK_X + 3.6, FORK_FACE_Y - 4.0, 2.6), (FORK_X - 0.2, FORK_FACE_Y - 0.4, 0.7), 42),
                                    (5.5, (FORK_X + 4.2, FORK_FACE_Y - 3.4, 2.9), (FORK_X + 0.1, FORK_FACE_Y + 0.2, 0.8), 42),
                                    (self.dur, (STAGE_X + 2.0, LANE_Y - 7.0, 3.6), (STAGE_X - 1.5, LANE_Y - 0.4, 1.0), 42)], t)
        st.camera(pos, foc, ang)
        hook = (self.truck.Mplat @ np.array([0.02, -0.42, 0.22, 1]))[:3]
        fk = (FORKS_AT_STAND_M @ np.array([0.8, 0.33, 0.07, 1]))[:3]
        fk_now = (self.truck.Mplat @ np.array([0.9, 0.33, 0.07, 1]))[:3] if attached else fk
        return [title_item(self, t),
                self.lab(st, (self.truck.Mbase @ np.array([-1.6, 0.0, 1.2, 1]))[:3], "Man-up order picker",
                         t, 0.6, 5.4, dx=-90, dy=-110, sub="sized from Crown's SP 1510 spec sheet"),
                self.lab(st, hook, "Hooks onto the platform", t, 2.8, 5.8, dx=-160, dy=-60),
                self.lab(st, fk_now, "Removable forks", t, 6.2, 10.6, dx=110, dy=-90,
                         sub="our proposal: no maker lists them", color=O.ORANGE),
                ("caption", "Guide lines on the floor: the truck follows them", fade(t, 7.6, 11.0))]


def hero_full():
    fixed, rack, printp = hero_parts()
    a = Asm()
    a.extend(fixed)
    a.extend(rack, T(*RACK_IN_OT2))
    a.extend(printp, T(*PRINT_LOCAL))
    a.extend(G.spool_mesh("spool_a"), T(*SPOOL_LOCAL))
    a.box("dark", HERO_LOCAL["so"][0] - 0.05, HERO_LOCAL["so"][0] + 0.05, HERO_LOCAL["so"][1] - 0.05,
          HERO_LOCAL["so"][1] + 0.05, 0.0, 0.04)
    return a


def so_pose(arm, Mp, t, busy=False):
    base = (Mp @ np.array([*HERO_LOCAL["so"], 1]))[:3]
    if busy:
        ph = 2 * math.pi * (t / 6.0)
        tgt = (Mp @ np.array([0.73 + 0.08 * math.sin(ph), 0.16 + 0.04 * math.cos(ph), 0.12 + 0.04 * math.sin(2 * ph), 1]))[:3]
    else:
        tgt = base + Mp[:3, :3] @ np.array([0.0, 0.05, 0.30])
    J = arm.g.solve(base, tgt, (0, 0, -1))
    arm.pose(J, 0.4)


def route_lines(*polylines):
    a = Asm()
    for pl in polylines:
        a.extend(W.line_strip(pl, w=0.11, z=0.012, mat="line"))
        a.extend(W.line_strip(pl, w=0.42, z=0.010, mat="line_glow"))
    return a


# ------------------------------------------------------------------------------------------- 5 deliver
HX = G.pallet_cx(HERO[1], HERO[2])                    # the hero spur (system 0 starts at x = 0)
HERO_M = T(G.pallet_x(HERO[1], HERO[2]), -G.OVERHANG, G.deck_z(HERO[3]))
P2_M = T(G.pallet_x(P2[1], P2[2]), -G.OVERHANG, G.deck_z(P2[3]))


class Deliver(Shot):
    name, dur = "deliver", 22.0
    kicker, title = "Delivery", "Line following into the bay"

    def build(self, st):
        build_A(st)
        L = LY.Layout("A")
        self.s0 = L.systems[0]
        self.g = [Gantry(st, s) for s in L.systems]
        self.truck = W.Truck(st)
        self.pal = W.Dyn(st, hero_full(), STAND_PALLET_M)
        self.so = W.ArmActor(st, G.ArmGeom(**W.SO101), mats=("white", "dark", "dark"))
        self.r1 = W.Dyn(st, route_lines([(STAGE_X, LANE_Y), (STAGE_X, PICK_FACE_Y - 0.4)]))
        self.r2 = W.Dyn(st, route_lines([(STAGE_X, LANE_Y), (HX, LANE_Y)], [(HX, LANE_Y), (HX, -G.OVERHANG - 0.05)]))
        self.zone = zone_box(st)

    def plan(self):
        th_s, th_e, th_n = -math.pi / 2, 0.0, math.pi / 2
        Pp = pivot_for_face(STAGE_X, PICK_FACE_Y, th_s)
        Pl = (STAGE_X, LANE_Y)
        Ph = (HX, LANE_Y)
        Pin = pivot_for_face(HX, -G.OVERHANG - 0.035, th_n)
        hk = G.deck_z(HERO[3]) - (G.TRUCK["fork0"] + 0.035)          # carried deck exactly at the shelf deck
        P = [(0.0, Pl), (1.2, Pl), (3.0, Pp), (3.8, Pp), (5.6, Pl), (6.8, Pl), (10.3, Ph), (11.5, Ph),
             (14.9, Ph), (16.5, Pin), (17.3, Pin), (19.0, Ph)]
        th = [(0.0, th_e), (1.2, th_s), (5.6, th_s), (6.8, th_e), (10.3, th_e), (11.5, th_n)]
        h = [(0.0, 0.05), (1.2, 0.05), (2.6, H_PICK - 0.05), (3.0, H_PICK - 0.05), (3.8, H_PICK + 0.06),
             (6.8, H_PICK + 0.06), (10.3, 0.35), (11.5, 0.35), (14.9, hk + 0.05), (16.5, hk + 0.05),
             (17.3, hk - 0.06), (19.0, hk - 0.06), (21.6, 0.05)]
        return P, th, h, hk

    def frame(self, st, t):
        P, th, h, hk = self.plan()
        p = track(P, t)
        a = float(track(th, t))
        hh = float(track(h, t))
        self.truck.place(p, a, hh, forks="on")
        # the pallet: on the stand until the forks lift it, carried, then on the shelf
        if t < 3.0:
            Mp = STAND_PALLET_M
        elif t < 17.0:
            Mp = pallet_on_truck(self.truck.Mplat)
            Mp = Mp.copy()
            if t < 3.8:
                Mp[2, 3] = max(Mp[2, 3], STAND_PALLET_M[2, 3])
        else:
            Mp = HERO_M
        self.pal.set(Mp)
        so_pose(self.so, Mp, t)
        self.r1.opacity(fade(t, -1, 6.0, 0.4))
        self.r2.opacity(fade(t, 5.2, 19.5, 0.4))
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        zone_set(self.zone, "red" if 9.6 < t < 21.0 else None)
        cams = [(0, (STAGE_X + 4.0, LANE_Y - 6.0, 3.2), (STAGE_X - 0.4, LANE_Y - 1.2, 1.0), 42),
                (5.0, (STAGE_X + 5.5, LANE_Y - 7.5, 3.6), (STAGE_X + 0.5, LANE_Y - 0.6, 1.3), 42),
                (9.0, (HX - 3.0, LANE_Y - 9.5, 3.2), (HX - 3.5, LANE_Y + 0.3, 1.6), 44),
                (12.5, (HX + 7.5, LANE_Y - 10.5, 4.6), (HX, LANE_Y + 0.5, 3.6), 46),
                (16.0, (HX + 8.5, LANE_Y - 7.0, 3.2), (HX, -0.2, 3.0), 50),
                (self.dur, (HX + 9.0, LANE_Y - 8.0, 3.8), (HX, -0.2, 3.4), 50)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        leg = (self.truck.Mbase @ np.array([G.TRUCK["leg_tip"] - 0.05, -(G.TRUCK["width"] / 2 - 0.075), 0.12, 1]))[:3]
        out = [title_item(self, t),
               self.lab(st, (STAGE_X, LANE_Y - 0.2, 0.0), "Guide line", t, 0.6, 5.6, dx=120, dy=-80, color=O.CYAN),
               ("badge", "4× speed", fade(t, 11.6, 15.0, 0.3)),
               self.lab(st, (Mp @ np.array([G.PALLET / 2, 0.0, 0.3, 1]))[:3], "Level 5 of 8", t, 13.2, 17.6,
                        dx=-170, dy=-40),
               self.lab(st, leg, "Baselegs slide under the bottom shelf", t, 14.8, 21.8, dx=120, dy=60,
                        sub="its beams start 8 in up"),
               self.lab(st, (self.s0.to_world((G.pallet_cx(1, 1), -0.1, G.deck_z(HERO[3]) + 0.1))),
                        "Two pallets per level", t, 18.0, 21.8, dx=130, dy=-70)]
        return out


def zone_box(st):
    a = Asm()
    x0, x1 = -0.7, G.SYS_L + 0.7
    y0, y1 = LANE_Y - 1.6, -0.1
    red, green = Asm(), Asm()
    red.box("zone_red", x0, x1, y0, y1, 0.0, 0.02)
    green.box("zone_green", x0, x1, y0, y1, 0.0, 0.02)
    for (asm, m) in ((red, "zone_red"), (green, "zone_green")):
        edge = "hilite" if m == "zone_red" else "face"
        asm.box(edge, x0, x1, y0, y0 + 0.08, 0.0, 0.025)
        asm.box(edge, x0, x0 + 0.08, y0, y1, 0.0, 0.025)
        asm.box(edge, x1 - 0.08, x1, y0, y1, 0.0, 0.025)
    return dict(red=W.Dyn(st, red, visible=False), green=W.Dyn(st, green, visible=False))


def zone_set(z, which):
    z["red"].show(which == "red")
    z["green"].show(which == "green")


# ------------------------------------------------------------------------------------------- 6 technician
H_TECH = G.deck_z(HERO[3]) - 0.18 - G.TRUCK["stand0"] - 0.95       # platform raise for a technician at waist height


class Tech(Shot):
    name, dur = "tech", 20.0
    kicker, title = "Maintenance", "Forks off, technician up"

    def build(self, st):
        build_A(st)
        L = LY.Layout("A")
        self.s0 = L.systems[0]
        self.g = [Gantry(st, s) for s in L.systems]
        self.truck = W.Truck(st, with_tech=True)
        fixed, rack, printp = hero_parts()
        self.fixed = W.Dyn(st, fixed, HERO_M)
        self.rack = W.Dyn(st, rack, HERO_M @ T(*RACK_IN_OT2))
        self.printp = W.Dyn(st, printp, HERO_M @ T(*PRINT_LOCAL))
        self.old = W.Dyn(st, G.spool_mesh("spool_a"))
        self.new = W.Dyn(st, G.spool_mesh("spool_b"))
        self.so = W.ArmActor(st, G.ArmGeom(**W.SO101), mats=("white", "dark", "dark"))
        self.zone = zone_box(st)
        self.r = W.Dyn(st, route_lines([(FORK_X, LANE_Y), (FORK_X, FORK_FACE_Y - 0.4)],
                                       [(FORK_X, LANE_Y), (HX, LANE_Y)], [(HX, LANE_Y), (HX, -G.OVERHANG - 0.05)]))

    def frame(self, st, t):
        th_s, th_e, th_n = -math.pi / 2, 0.0, math.pi / 2
        Pf = pivot_for_face(FORK_X, FORK_FACE_Y, th_s)
        Pl = (FORK_X, LANE_Y)
        Ph = (HX, LANE_Y)
        Pin = pivot_for_face(HX, -G.OVERHANG - 0.025, th_n)
        P = track([(0.0, Pl), (2.0, Pf), (3.0, Pf), (4.6, Pl), (5.6, Pl), (8.4, Ph), (9.4, Ph), (10.8, Pin)], t)
        th = float(track([(0.0, th_s), (4.6, th_s), (5.6, th_e), (8.4, th_e), (9.4, th_n)], t))
        h = float(track([(0.0, 0.05), (1.8, 0.05), (2.6, 0.0), (10.8, 0.0), (13.4, H_TECH)], t))
        forks = "on" if t < 2.6 else "at"
        Mt = self.truck.place(P, th, h, forks=forks, fork_M=FORKS_AT_STAND_M)
        # the technician: arms down, then the spool swap
        Mp = HERO_M
        sp_on = (Mp @ T(*SPOOL_LOCAL))
        floor_r = self.truck.Mplat @ T(-0.15, -0.55, G.TRUCK["stand0"] + 0.01) @ Rz(math.pi / 2)
        floor_l = self.truck.Mplat @ T(-0.15, 0.55, G.TRUCK["stand0"] + 0.01) @ Rz(math.pi / 2)
        u_off = seg(t, 13.8, 15.6)
        u_on = seg(t, 16.0, 18.0)

        def lerpM(A, B, u, lift=0.15):
            M = A.copy()
            M[:3, 3] = A[:3, 3] + (B[:3, 3] - A[:3, 3]) * u + np.array([0, 0, lift * math.sin(math.pi * u)])
            return M
        Mold = lerpM(sp_on, floor_r @ T(0, 0, 0.10), u_off)
        Mnew = lerpM(floor_l @ T(0, 0, 0.10), sp_on, u_on)
        self.old.set(Mold)
        self.new.set(Mnew)
        hands = None
        if 13.4 < t < 15.8:
            c = Mold[:3, 3] + Mold[:3, :3] @ np.array([0.03, 0, 0])
            hands = [c + np.array([0, -0.1, 0.06]), c + np.array([0, 0.1, 0.06])]
        elif 15.8 <= t < 18.2:
            c = Mnew[:3, 3] + Mnew[:3, :3] @ np.array([0.03, 0, 0])
            hands = [c + np.array([0, -0.1, 0.06]), c + np.array([0, 0.1, 0.06])]
        self.truck.tech_pose(Mt @ T(0.17, 0.12, 0), hands)
        self.fixed.set(Mp)
        so_pose(self.so, Mp, t)
        for g in self.g:
            g.set(G.PARK_Z, 1.0)
        zone_set(self.zone, "red" if 7.6 < t else None)
        self.r.opacity(fade(t, -1, 11.5, 0.4))
        cams = [(0, (FORK_X + 4.0, FORK_FACE_Y - 4.2, 2.8), (FORK_X - 0.3, FORK_FACE_Y - 0.1, 0.8), 42),
                (4.6, (FORK_X + 5.0, LANE_Y - 6.0, 3.6), (FORK_X + 1.5, LANE_Y, 1.3), 44),
                (9.0, (HX - 5.5, LANE_Y - 8.0, 4.0), (HX - 1.0, -0.5, 2.6), 46),
                (13.0, (HX + 4.2, LANE_Y - 3.2, 7.6), (HX + 0.3, -0.3, 6.0), 44),
                (self.dur, (HX + 2.9, LANE_Y - 2.0, 7.3), (HX + 0.4, -0.1, 6.1), 46)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        beam_pt = self.s0.to_world((3.0, W.GANTRY_Y, G.PARK_Z))
        return [title_item(self, t),
                self.lab(st, (FORKS_AT_STAND_M @ np.array([0.7, 0.0, 0.1, 1]))[:3], "Forks stay at the stand",
                         t, 2.6, 6.0, dx=120, dy=-80, color=O.ORANGE),
                self.lab(st, (self.truck.Mplat @ np.array([0.0, -0.5, G.TRUCK["stand0"], 1]))[:3],
                         "Platform edge clear for the shelf", t, 4.0, 8.6, dx=120, dy=-60),
                self.lab(st, (Mt @ np.array([0.0, 0.0, 1.3, 1]))[:3], "Harness tethered to the guard", t, 11.0, 19.8,
                         dx=-170, dy=-30, color=O.ORANGE),
                self.lab(st, beam_pt, "Gantry parked: truck in zone", t, 13.0, 19.8, dx=110, dy=60, color=O.RED),
                ("badge", "Zone: truck  ·  AMM locked out", fade(t, 8.0, 20.5, 0.3), 0, (170, 50, 30)),
                ("badge", "4× speed", fade(t, 10.9, 13.4, 0.3), 1)]


# ------------------------------------------------------------------------------------------- 7 amm
class Amm(Shot):
    name, dur = "amm", 13.0
    kicker, title = "Handover", "The truck clears, the arm drops in"

    def build(self, st):
        build_A(st)
        L = LY.Layout("A")
        self.s0 = L.systems[0]
        self.g0 = Gantry(st, self.s0)
        self.g1 = Gantry(st, L.systems[1])
        self.truck = W.Truck(st, with_tech=True)
        fixed, rack, printp = hero_parts()
        self.fixed = W.Dyn(st, hero_after_swap(fixed), HERO_M)
        self.rack = W.Dyn(st, rack, HERO_M @ T(*RACK_IN_OT2))
        self.printp = W.Dyn(st, printp, HERO_M @ T(*PRINT_LOCAL))
        self.so = W.ArmActor(st, G.ArmGeom(**W.SO101), mats=("white", "dark", "dark"))
        self.old = W.Dyn(st, G.spool_mesh("spool_a"))
        self.zone = zone_box(st)

    def frame(self, st, t):
        th_n, th_w = math.pi / 2, math.pi
        Pin = pivot_for_face(HX, -G.OVERHANG - 0.025, th_n)
        Ph = (HX, LANE_Y)
        P = track([(0.0, Pin), (2.6, Pin), (3.8, Ph), (4.8, Ph), (7.6, (-6.0, LANE_Y))], t)
        th = float(track([(3.8, th_n), (4.8, th_w)], t))
        h = float(track([(0.0, H_TECH), (2.6, 0.0)], t))
        Mt = self.truck.place(P, th, h, forks="off")
        self.truck.tech_pose(Mt @ T(0.17, 0.12, 0), None)
        self.old.set(self.truck.Mplat @ T(-0.15, -0.55, G.TRUCK["stand0"] + 0.11) @ Rz(math.pi / 2))
        clear = t > 5.6
        zone_set(self.zone, "green" if clear else "red")
        # gantry: drop to the hero level, then lift the print off the bed and drop it in the bin
        zb = float(track([(5.8, G.PARK_Z), (8.2, zb_for(HERO[3]))], t))
        pr = (HERO_M @ np.array([*PRINT_LOCAL, 1]))[:3]
        bin_ = (HERO_M @ np.array([*BIN_DROP, 1]))[:3]
        xc = float(track([(5.8, 1.0), (8.2, pr[0] - 0.05)], t))
        base = self.g0.base(zb, xc)
        rest = base + np.array([0.0, 0.12, -0.55])
        above_pr = pr + np.array([0, 0, 0.14])
        above_bin = bin_ + np.array([0, 0, 0.16])
        tcp = track([(8.2, rest), (9.4, above_pr), (10.0, pr + np.array([0, 0, 0.03])), (10.4, pr + np.array([0, 0, 0.03])),
                     (11.0, above_pr), (12.0, above_bin), (12.4, bin_ + np.array([0, 0, 0.05]))], t)
        grip = 0.6 if (t < 10.2 or t > 12.5) else 0.15
        self.g0.set(zb, xc, tcp=tcp, td=(0, 0.25, -1.0), grip=grip)
        self.g1.set(G.PARK_Z, 2.0)
        if 10.2 <= t <= 12.4:
            Mprint = T(*(tcp - np.array([0, 0, 0.03])))
        elif t > 12.4:
            Mprint = T(*(bin_ + np.array([0, 0, 0.012])))
        else:
            Mprint = HERO_M @ T(*PRINT_LOCAL)
        self.printp.set(Mprint)
        so_pose(self.so, HERO_M, t)
        cams = [(0, (HX + 6.5, LANE_Y - 9.5, 5.0), (HX - 0.5, -0.3, 4.8), 52),
                (5.0, (HX + 5.5, LANE_Y - 11.5, 7.6), (HX, -0.2, 8.6), 56),
                (8.4, (HX + 3.4, LANE_Y - 5.0, 7.6), (HX + 0.3, -0.1, 6.8), 46),
                (self.dur, (HX + 2.2, LANE_Y - 3.2, 7.3), (HX + 0.4, 0.0, 6.4), 44)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        status = ("badge", "Zone: truck  ·  AMM locked out", fade(t, -1, 5.7, 0.2), 0, (170, 50, 30)) if not clear else \
            ("badge", "Zone clear  ·  AMM released", fade(t, 5.6, 14, 0.2), 0, (30, 130, 70))
        return [title_item(self, t), status,
                ("badge", "4× speed", fade(t, -1, 2.6, 0.3), 1),
                self.lab(st, base, "Gantry AMM", t, 8.0, 12.8, dx=-170, dy=-60),
                self.lab(st, pr, "Print off the bed", t, 9.0, 12.8, dx=150, dy=50)]


def hero_after_swap(fixed):
    a = Asm()
    a.extend(fixed)
    a.extend(G.spool_mesh("spool_b"), T(*SPOOL_LOCAL))
    a.box("dark", HERO_LOCAL["so"][0] - 0.05, HERO_LOCAL["so"][0] + 0.05, HERO_LOCAL["so"][1] - 0.05,
          HERO_LOCAL["so"][1] + 0.05, 0.0, 0.04)
    return a


# ------------------------------------------------------------------------------------------- 8 transfer
class Transfer(Shot):
    name, dur = "transfer", 17.0
    kicker, title = "Pallet to pallet", "The gantry does the moving"

    def build(self, st):
        build_A(st)
        L = LY.Layout("A")
        self.s0 = L.systems[0]
        self.g0 = Gantry(st, self.s0)
        self.g1 = Gantry(st, L.systems[1])
        fixed, rack, printp = hero_parts()
        self.fixed = W.Dyn(st, hero_after_swap(fixed), HERO_M)
        self.rack = W.Dyn(st, rack, HERO_M @ T(*RACK_IN_OT2))
        self.printp = W.Dyn(st, printp, T(*((HERO_M @ np.array([*BIN_DROP, 1]))[:3] + np.array([0, 0, -0.018]))))
        self.so = W.ArmActor(st, G.ArmGeom(**W.SO101), mats=("white", "dark", "dark"))

    def frame(self, st, t):
        rk0 = (HERO_M @ np.array([RACK_IN_OT2[0] + 0.064, RACK_IN_OT2[1] + 0.043, RACK_IN_OT2[2] + 0.045, 1]))[:3]
        rk1 = (P2_M @ np.array([RACK_IN_CUBXL[0] + 0.064, RACK_IN_CUBXL[1] + 0.043, RACK_IN_CUBXL[2] + 0.045, 1]))[:3]
        out_ = np.array([0, -0.30, 0])
        z0, z1 = zb_for(HERO[3]), zb_for(P2[3])
        x0, x1 = rk0[0] - 0.05, rk1[0] - 0.05
        zb = float(track([(3.6, z0), (7.4, z1)], t))
        xc = float(track([(3.6, x0), (7.4, x1)], t))
        base = self.g0.base(zb, xc)
        rest0 = self.g0.base(z0, x0) + np.array([0.0, 0.10, -0.45])
        rel = lambda p, zz, xx: p - self.g0.base(zz, xx)          # noqa: E731
        hold = rk0 + out_ + np.array([0, 0, 0.04])
        keys = [(0.0, rest0), (1.4, rk0 + out_), (2.4, rk0), (2.8, rk0), (3.4, rk0 + out_ + np.array([0, 0, 0.04]))]
        if t <= 3.6:
            tcp = track(keys, t)
        elif t <= 7.4:
            tcp = base + rel(hold, z0, x0)
        else:
            tcp = track([(7.4, base + rel(hold, z0, x0)), (8.6, rk1 + out_ + np.array([0, 0, 0.04])),
                         (9.8, rk1 + np.array([0, 0, 0.0])), (10.4, rk1), (11.4, rk1 + out_), (12.6, base + np.array([0.0, 0.10, -0.45]))], t)
        grip = 0.15 if 2.6 < t < 10.2 else 0.6
        self.g0.set(zb, xc, tcp=tcp, td=(0, 1.0, 0.0), grip=grip)
        self.g1.set(G.PARK_Z, 2.0)
        if t < 2.6:
            Mr = HERO_M @ T(*RACK_IN_OT2)
        elif t < 10.2:
            Mr = T(*(tcp - np.array([0.064, 0.043, 0.045])))
        else:
            Mr = P2_M @ T(*RACK_IN_CUBXL)
        self.rack.set(Mr)
        # the SO-101 weighs the printed part: bin -> balance
        Mp = HERO_M
        base_so = (Mp @ np.array([*HERO_LOCAL["so"], 1]))[:3]
        pan = (Mp @ np.array([HERO_LOCAL["bal"][0] + 0.105, HERO_LOCAL["bal"][1] + 0.22, 0.12, 1]))[:3]
        binp = (Mp @ np.array([*BIN_DROP, 1]))[:3] + np.array([0, 0, 0.02])
        up = np.array([0, 0, 0.09])
        tso = track([(10.5, base_so + np.array([0, -0.05, 0.28])), (11.6, binp + up), (12.1, binp), (12.4, binp),
                     (13.0, binp + up), (14.2, pan + up), (14.7, pan + np.array([0, 0, 0.01])), (15.0, pan),
                     (15.8, pan + up)], t)
        J = self.so.g.solve(base_so, tso, (0, 0, -1))
        self.so.pose(J, 0.15 if 12.2 < t < 14.8 else 0.5)
        if t < 12.2:
            Mpr = T(*(binp - np.array([0, 0, 0.038])))
        elif t < 14.8:
            Mpr = T(*(tso - np.array([0, 0, 0.065])))
        else:
            Mpr = T(*(pan - np.array([0, 0, 0.012])))
        self.printp.set(Mpr)
        cx = (rk0[0] + rk1[0]) / 2
        cams = [(0, (cx - 2.4, -4.4, 8.9), (cx - 0.1, 0.2, 6.6), 44),
                (7.4, (cx - 1.8, -4.6, 10.2), (cx + 0.2, 0.2, 7.9), 44),
                (10.6, (cx - 1.8, -4.6, 10.2), (cx + 0.2, 0.2, 7.9), 44),
                (13.2, (cx - 2.2, -3.4, 8.2), (cx - 0.5, 0.4, 6.3), 42),
                (self.dur, (cx - 2.0, -3.0, 8.0), (cx - 0.6, 0.4, 6.2), 40)]
        pos, foc, ang = cam_spline(cams, t)
        st.camera(pos, foc, ang)
        return [title_item(self, t),
                self.lab(st, (HERO_M @ np.array([0.30, 0.05, 0.55, 1]))[:3], "OT-2, pallet 1", t, 0.4, 7.0,
                         dx=-150, dy=-60),
                self.lab(st, (P2_M @ np.array([0.30, 0.08, 0.48, 1]))[:3], "CubXL, pallet 2, one level up", t, 4.0, 11.0,
                         dx=150, dy=-60, sub="electrochemistry"),
                self.lab(st, tcp, "Rack of 24 vials", t, 3.0, 9.6, dx=-150, dy=50),
                self.lab(st, base_so + np.array([0, 0, 0.25]), "SO-101 weighs the print", t, 11.4, 16.8, dx=-150,
                         dy=60, sub="work within a pallet")]


# ------------------------------------------------------------------------------------------- configs
def stats_line(L):
    s = L.stats()
    return f"{s['pallets']} pallets · {s['gantries']} gantr{'y' if s['gantries'] == 1 else 'ies'} · " \
           f"{s['aisles']} aisle{'s' if s['aisles'] != 1 else ''} · {s['depth']} m deep"


class ConfigShot(Shot):
    kind = "A"

    def build_layout(self, st, kind, gantries=True, travel=True):
        L = LY.Layout(kind)
        rng = random.Random(11)
        a = L.static(rng, with_gantry_columns=gantries)
        b = L.bounds()
        a.extend(W.building(b[0] - 10, b[2] + 10, b[1] - 12, LY.WALL_Y + 1.0, back_wall_y=LY.WALL_Y))
        st.static(a)
        return L


class CfgA(ConfigShot):
    name, dur = "cfgA", 10.0
    kicker, title = "Configuration A", "Two systems side by side"

    def build(self, st):
        self.L = LY.Layout("A")
        build_A(st)
        self.g = [Gantry(st, s) for s in self.L.systems]

    def frame(self, st, t):
        s0, s1 = self.L.systems
        z0 = float(track([(1.0, zb_for(4)), (4.0, zb_for(1)), (7.0, zb_for(6))], t))
        x0 = float(track([(1.0, 4.0), (4.0, 7.5), (7.0, 2.0)], t))
        self.g[0].set(z0, x0)
        z1 = float(track([(2.0, G.PARK_Z), (5.0, zb_for(3)), (8.5, zb_for(7))], t))
        x1 = float(track([(2.0, 2.0), (5.0, 6.0), (8.5, 3.0)], t))
        self.g[1].set(z1, x1)
        pos, foc, ang = cam_spline([(0, (2.0, -6.5, 7.4), (4.6, 0.2, 7.0), 44),
                                    (4.0, (-6.0, -20.0, 10.0), (9.5, 0.0, 5.0), 46),
                                    (self.dur, (-9.0, -27.0, 14.0), (10.0, -2.0, 4.6), 46)], t)
        st.camera(pos, foc, ang)
        return [title_item(self, t),
                ("inset", self.L.plan(), "Plan: A", fade(t, 2.0, 11.0), stats_line(self.L)),
                self.lab(st, (10.0, 1.5, 12.0), "Storage at the back", t, 3.0, 9.6, dx=-120, dy=-50),
                self.lab(st, (10.0, -5.0, 0.0), "Open floor in front", t, 4.0, 9.6, dx=-140, dy=40, color=O.CYAN),
                self.lab(st, s1.to_world((G.SYS_L + 0.42, W.GANTRY_Y, 9.0)), "One gantry per system", t, 5.0, 9.6,
                         dx=110, dy=-40)]


class CfgA2(ConfigShot):
    name, dur = "cfgA2", 9.0
    kicker, title = "Configuration A2", "Many rows, each with its own aisle"

    def build(self, st):
        self.L = LY.Layout("A2")
        rng = random.Random(11)
        b = self.L.bounds()
        st.static(W.building(b[0] - 10, b[2] + 10, b[1] - 12, LY.WALL_Y + 1.0, back_wall_y=LY.WALL_Y, roof=False))
        # each row grows from the floor in turn
        self.rows = []
        for r in range(self.L.rows):
            sub = LY.Layout("A")
            fy = -r * LY.PITCH_A
            a = Asm()
            for s0 in sub.systems:
                s = W.System(T(0, fy, 0) @ s0.M, s0.name)
                a.extend(W.system_asm(s, rng))
                stt, _, _ = W.gantry_A_fixed()
                a.extend(stt, s.M)
            (lane, x0, x1, xs, faces) = sub.lanes[0]
            a.extend(W.guide_network(lane + fy, x0, x1, xs, faces[0] + fy))
            self.rows.append((W.Dyn(st, a), fy))
        self.g = []
        for s in self.L.systems:
            self.g.append(Gantry(st, s))

    def frame(self, st, t):
        for r, (d, fy) in enumerate(self.rows):
            g = 1.0 if r == 0 else seg(t, 0.4 + 0.7 * (r - 1), 1.6 + 0.7 * (r - 1))
            d.set(np.diag([1, 1, max(g, 0.002), 1]))
            d.show(g > 0.003)
        for i, gn in enumerate(self.g):
            r = i // 2
            g = 1.0 if r == 0 else seg(t, 0.4 + 0.7 * (r - 1), 1.6 + 0.7 * (r - 1))
            ph = (i * 0.37) % 1.0
            z = G.PARK_Z + (zb_for(int(2 + 5 * ph)) - G.PARK_Z) * seg(t, 3.0 + ph, 5.5 + ph)
            gn.set(z if g > 0.99 else G.PARK_Z, 1.5 + 6 * seg(t, 4.0 + ph, 7.5 + ph), show=g > 0.98)
        pos, foc, ang = cam_spline([(0, (-9.0, -27.0, 14.0), (10.0, -2.0, 4.6), 46),
                                    (self.dur, (-9.0, -40.0, 20.0), (10.0, -8.0, 2.5), 46)], t)
        st.camera(pos, foc, ang)
        return [title_item(self, t),
                ("inset", self.L.plan(), "Plan: A2", fade(t, 0.6, 10.0), stats_line(self.L)),
                self.lab(st, (-2.5, LANE_Y - LY.PITCH_A, 0.0), "An aisle for every row", t, 3.6, 8.8, dx=-120,
                         dy=50, color=O.CYAN),
                self.lab(st, (G.SYS_L + 0.42, W.GANTRY_Y - 2 * LY.PITCH_A, 8.0), "A gantry for every system", t, 4.4,
                         8.8, dx=140, dy=-50)]


class CfgA3(ConfigShot):
    name, dur = "cfgA3", 11.0
    kicker, title = "Configuration A3", "One travelling gantry per row"

    def build(self, st):
        self.L = LY.Layout("A3")
        L2 = LY.Layout("A2")
        rng = random.Random(11)
        a = self.L.static(rng, with_gantry_columns=False)
        b = self.L.bounds()
        a.extend(W.building(b[0] - 10, b[2] + 10, b[1] - 12, LY.WALL_Y + 1.0, back_wall_y=LY.WALL_Y, roof=False))
        st.static(a)
        # the fixed gantries of A2, fading out
        old = Asm()
        for s in L2.fixed_A:
            stt, beam, car = W.gantry_A_fixed()
            old.extend(stt, s.M)
            old.extend(beam, s.M @ T(0, 0, G.PARK_Z))
        self.old = W.Dyn(st, old)
        self.frames = []
        for fy in self.L.travel_A:
            fr, beam, car = W.gantry_A_travel(LY.TRAVEL_SPAN)
            d = dict(fr=W.Dyn(st, fr), beam=W.Dyn(st, beam), car=W.Dyn(st, car),
                     arm=W.ArmActor(st, G.ArmGeom()), fy=fy)
            self.frames.append(d)

    def frame(self, st, t):
        self.old.opacity(1 - seg(t, 0.2, 1.6))
        grow = seg(t, 1.2, 2.8)
        for i, d in enumerate(self.frames):
            fy = d["fy"]
            ph = i * 0.23
            xf = float(track([(2.6 + ph, 0.6), (6.4 + ph, 14.5), (9.8 + ph, 6.0)], t))
            zb = float(track([(2.6, G.PARK_Z), (4.2 + ph, zb_for(2 + i)), (8.0 + ph, zb_for(2 + i)), (10.4, zb_for(5))], t))
            M = T(xf, fy, 0)
            d["fr"].set(M @ np.diag([1, 1, max(grow, 0.002), 1]))
            d["fr"].show(grow > 0.003)
            d["beam"].set(M @ T(0, 0, zb))
            d["car"].set(M @ T(1.65, 0, zb))
            B = (M @ np.array([1.65, W.ARM_BASE_DY, zb + W.ARM_BASE_DZ, 1]))[:3]
            J = d["arm"].g.solve(B, B + np.array([0, 0.25, -0.6]), (0, 0.4, -1))
            d["arm"].pose(J)
            for k in ("beam", "car"):
                d[k].show(grow > 0.95)
            d["arm"].show(grow > 0.95)
        fy3 = -3 * LY.PITCH_A
        pos, foc, ang = cam_spline([(0, (-9.0, -40.0, 20.0), (10.0, -8.0, 2.5), 46),
                                    (4.5, (-7.0, fy3 - 9.0, 9.0), (8.0, fy3 - 0.5, 5.5), 46),
                                    (self.dur, (-5.0, fy3 - 6.0, 8.0), (12.0, fy3, 5.6), 46)], t)
        st.camera(pos, foc, ang)
        d3 = self.frames[3]
        return [title_item(self, t),
                ("inset", self.L.plan(), "Plan: A3", fade(t, 0.6, 12.0), stats_line(self.L)),
                self.lab(st, (17.0, fy3 + W.GANTRY_Y, 13.5), "Ceiling rail", t, 4.6, 10.6, dx=-60, dy=110, color=O.ORANGE),
                self.lab(st, (17.0, fy3 + W.GANTRY_Y, 0.0), "Floor rail", t, 4.8, 10.6, dx=120, dy=-60, color=O.ORANGE),
                self.lab(st, (d3["fr"].M @ np.array([0, W.GANTRY_Y, 3.0, 1]))[:3], "Whole frame travels the row", t,
                         5.2, 10.6, dx=-150, dy=-30)]


class CfgB(ConfigShot):
    name, dur = "cfgB", 11.0
    kicker, title = "Configuration B", "Faces turned toward each other"

    def build(self, st):
        self.LA = LY.Layout("A")
        self.L = LY.Layout("B")
        rng = random.Random(11)
        b = self.L.bounds()
        st.static(W.building(-16, 36, -18, LY.WALL_Y + 1.0, back_wall_y=LY.WALL_Y, roof=False))
        # the two systems as moving groups (system coordinates), so they can swing round into place
        self.sys = []
        for s in self.LA.systems:
            a = Asm()
            a.extend(W.system_asm(W.System(np.eye(4)), rng))
            self.sys.append(W.Dyn(st, a, s.M))
        aG = Asm()
        for s in self.LA.systems:
            stt, beam, car = W.gantry_A_fixed()
            aG.extend(stt, s.M)
            aG.extend(beam, s.M @ T(0, 0, G.PARK_Z))
        self.oldg = W.Dyn(st, aG)
        self.lanesA = W.Dyn(st, self.lane_asm(self.LA))
        self.lanesB = W.Dyn(st, self.lane_asm(self.L))
        x0, yc, half, span = self.L.portals[0]
        cols, fr, car, sl = W.gantry_B_portal(half, span + 0.84)
        self.portal = (x0 - 0.42, yc, half, span + 0.84)
        self.cols = W.Dyn(st, cols)
        self.fr = W.Dyn(st, fr)
        self.car = W.Dyn(st, car)
        self.sl = W.Dyn(st, sl)
        self.arm = W.ArmActor(st, G.ArmGeom())

    def lane_asm(self, L):
        a = Asm()
        for (lane, x0, x1, xs, faces) in L.lanes:
            a.extend(W.line_strip([(x0, lane), (x1, lane)]))
            for x in xs:
                for fy in faces:
                    a.extend(W.line_strip([(x, lane), (x, fy)]))
                a.extend(W.ring((x, lane), 0.22))
        return a

    def frame(self, st, t):
        u = seg(t, 1.2, 5.0)
        tgt = [self.L.systems[0].M, self.L.systems[1].M]
        for d, s, M1 in zip(self.sys, self.LA.systems, tgt):
            M0 = s.M
            a0 = math.atan2(M0[1, 0], M0[0, 0])
            a1 = math.atan2(M1[1, 0], M1[0, 0])
            if a1 - a0 > math.pi:
                a1 -= 2 * math.pi
            c0 = M0 @ np.array([G.SYS_L / 2, G.DEPTH / 2, 0, 1])
            c1 = M1 @ np.array([G.SYS_L / 2, G.DEPTH / 2, 0, 1])
            ang = a0 + (a1 - a0) * u
            c = c0[:3] + (c1[:3] - c0[:3]) * u + np.array([0, 0, 0.0])
            d.set(T(*c) @ Rz(ang) @ T(-G.SYS_L / 2, -G.DEPTH / 2, 0))
        self.oldg.opacity(1 - seg(t, 0.2, 1.2))
        self.lanesA.opacity(1 - seg(t, 0.2, 1.2))
        self.lanesB.opacity(seg(t, 4.8, 5.6))
        g = seg(t, 5.0, 6.6)
        x0, yc, half, span = self.portal
        self.cols.set(T(x0, yc, 0) @ np.diag([1, 1, max(g, 0.002), 1]))
        self.cols.show(g > 0.003)
        zb = float(track([(6.6, G.PARK_Z), (7.8, zb_for(3))], t))
        xb = float(track([(6.6, span * 0.3), (8.0, span * 0.45)], t))
        side = float(track([(7.8, 1.0), (9.2, -1.0), (10.6, 1.0)], t))
        sly = 0.75 * side
        Mf = T(x0, yc, zb)
        self.fr.set(Mf)
        self.car.set(Mf @ T(xb, 0, 0))
        self.sl.set(Mf @ T(xb, sly, 0))
        for dd in (self.fr, self.car, self.sl):
            dd.show(g > 0.95)
        B = (Mf @ np.array([xb, sly + 0.80 * np.sign(side if abs(side) > 1e-3 else 1), -0.50, 1]))[:3]
        sgn = 1.0 if side >= 0 else -1.0
        B = (Mf @ np.array([xb, sly + 0.80 * sgn, -0.50, 1]))[:3]
        J = self.arm.g.solve(B, B + np.array([0, 0.55 * sgn, -0.55]), (0, sgn, -0.4))
        self.arm.pose(J)
        self.arm.show(g > 0.95)
        pos, foc, ang = cam_spline([(0, (-9.0, -27.0, 14.0), (10.0, -2.0, 4.6), 46),
                                    (5.0, (-4.0, -20.0, 13.0), (10.0, -2.0, 5.0), 46),
                                    (self.dur, (-1.5, -7.6, 10.0), (10.5, -2.1, 5.6), 48)], t)
        st.camera(pos, foc, ang)
        return [title_item(self, t),
                ("inset", self.L.plan(), "Plan: B", fade(t, 5.0, 12.0), stats_line(self.L)),
                self.lab(st, (Mf @ np.array([xb, 0, 0, 1]))[:3], "One gantry works both faces", t, 7.6, 10.8, dx=150,
                         dy=-70),
                self.lab(st, (x0, yc - half, 3.0), "Columns at the aisle corners", t, 8.2, 10.8, dx=-150, dy=40,
                         sub="the truck still drives in")]


class CfgB2(ConfigShot):
    name, dur = "cfgB2", 9.5
    kicker, title = "Configuration B2", "Rows paired face to face"

    def build(self, st):
        self.L = LY.Layout("B2")
        rng = random.Random(11)
        b = self.L.bounds()
        st.static(W.building(b[0] - 10, b[2] + 10, b[1] - 12, LY.WALL_Y + 1.0, back_wall_y=LY.WALL_Y, roof=False))
        self.rows = []
        sysl = self.L.systems
        # group by pair: systems are appended [N, S] per x per pair
        per_pair = len(sysl) // 2
        for p in range(2):
            a = Asm()
            for s in sysl[p * per_pair:(p + 1) * per_pair]:
                a.extend(W.system_asm(s, rng))
            for (x0, yc, half, span) in self.L.portals[p * 2:(p + 1) * 2]:
                cols, _, _, _ = W.gantry_B_portal(half, span + 0.84)
                a.extend(cols, T(x0 - 0.42, yc, 0))
            (lane, x0, x1, xs, faces) = self.L.lanes[p]
            for x in xs:
                for fy in faces:
                    a.extend(W.line_strip([(x, lane), (x, fy)]))
                a.extend(W.ring((x, lane), 0.22))
            a.extend(W.line_strip([(x0, lane), (x1, lane)]))
            self.rows.append(W.Dyn(st, a))
        self.portals = []
        for (x0, yc, half, span) in self.L.portals:
            cols, fr, car, sl = W.gantry_B_portal(half, span + 0.84)
            self.portals.append(dict(x0=x0 - 0.42, yc=yc, half=half, span=span + 0.84, fr=W.Dyn(st, fr),
                                     car=W.Dyn(st, car), sl=W.Dyn(st, sl), arm=W.ArmActor(st, G.ArmGeom())))

    def frame(self, st, t):
        grow = [1.0, seg(t, 0.4, 2.0)]
        for d, g in zip(self.rows, grow):
            d.set(np.diag([1, 1, max(g, 0.002), 1]))
            d.show(g > 0.003)
        for i, p in enumerate(self.portals):
            g = grow[i // 2]
            ph = i * 0.41
            zb = G.PARK_Z + (zb_for(int(2 + 4 * ph) % 8) - G.PARK_Z) * seg(t, 2.6 + ph, 4.6 + ph)
            xb = p["span"] * (0.3 + 0.4 * seg(t, 4.0 + ph, 6.5 + ph))
            side = 1.0 if (i % 2 == 0) == (t < 6.5 + ph) else -1.0
            Mf = T(p["x0"], p["yc"], zb if g > 0.99 else G.PARK_Z)
            p["fr"].set(Mf)
            p["car"].set(Mf @ T(xb, 0, 0))
            p["sl"].set(Mf @ T(xb, 0.75 * side, 0))
            B = (Mf @ np.array([xb, 0.75 * side + 0.80 * side, -0.50, 1]))[:3]
            J = p["arm"].g.solve(B, B + np.array([0, 0.55 * side, -0.55]), (0, side, -0.4))
            p["arm"].pose(J)
            for k in ("fr", "car", "sl"):
                p[k].show(g > 0.98)
            p["arm"].show(g > 0.98)
        pos, foc, ang = cam_spline([(0, (-1.5, -7.6, 10.0), (10.5, -2.1, 5.6), 48),
                                    (self.dur, (-9.0, -36.0, 19.0), (10.0, -5.5, 2.5), 46)], t)
        st.camera(pos, foc, ang)
        return [title_item(self, t),
                ("inset", self.L.plan(), "Plan: B2", fade(t, 0.6, 10.5), stats_line(self.L)),
                self.lab(st, (-1.0, -LY.PITCH_B + G.DEPTH * 0 - 0.0 + 0.0 - LY.AISLE_B_FACES * 0 - 0.0
                              - (G.DEPTH + G.OVERHANG) + 0.0 + 0.3, 6.0), "Backs touch: no aisle here", t, 3.4,
                         9.3, dx=-140, dy=-50, color=O.GREEN),
                self.lab(st, (-2.0, -LY.AISLE_B_FACES / 2, 0.0), "One aisle and gantry per pair", t, 4.2, 9.3,
                         dx=-120, dy=60, color=O.CYAN)]


class CfgB3(ConfigShot):
    name, dur = "cfgB3", 10.0
    kicker, title = "Configuration B3", "One travelling gantry per aisle"

    def build(self, st):
        self.L = LY.Layout("B3")
        L2 = LY.Layout("B2")
        rng = random.Random(11)
        a = self.L.static(rng, with_gantry_columns=False)
        b = self.L.bounds()
        a.extend(W.building(b[0] - 10, b[2] + 10, b[1] - 12, LY.WALL_Y + 1.0, back_wall_y=LY.WALL_Y, roof=False))
        st.static(a)
        old = Asm()
        for (x0, yc, half, span) in L2.portals:
            cols, fr, car, sl = W.gantry_B_portal(half, span + 0.84)
            old.extend(cols, T(x0 - 0.42, yc, 0))
            old.extend(fr, T(x0 - 0.42, yc, G.PARK_Z))
        self.old = W.Dyn(st, old)
        self.trav = []
        for (yc, half) in self.L.travel_B:
            cols, fr, car, sl = W.gantry_B_portal(half, LY.TRAVEL_SPAN)
            self.trav.append(dict(yc=yc, half=half, cols=W.Dyn(st, cols), fr=W.Dyn(st, fr), car=W.Dyn(st, car),
                                  sl=W.Dyn(st, sl), arm=W.ArmActor(st, G.ArmGeom())))

    def frame(self, st, t):
        self.old.opacity(1 - seg(t, 0.2, 1.4))
        grow = seg(t, 1.0, 2.6)
        for i, p in enumerate(self.trav):
            ph = i * 0.5
            xf = float(track([(2.6 + ph, 1.0), (6.2 + ph, 15.0), (9.6, 7.0)], t))
            zb = float(track([(2.6, G.PARK_Z), (4.4 + ph, zb_for(3 + i)), (7.6 + ph, zb_for(6 - i))], t))
            side = 1.0 if (t < 5.5 + ph or t > 8.0 + ph) else -1.0
            sly = float(track([(5.0 + ph, 0.75), (6.0 + ph, -0.75), (7.8 + ph, -0.75), (8.8 + ph, 0.75)], t))
            sgn = 1.0 if sly >= 0 else -1.0
            Mc = T(xf, p["yc"], 0)
            p["cols"].set(Mc @ np.diag([1, 1, max(grow, 0.002), 1]))
            p["cols"].show(grow > 0.003)
            Mf = T(xf, p["yc"], zb)
            p["fr"].set(Mf)
            p["car"].set(Mf @ T(LY.TRAVEL_SPAN / 2, 0, 0))
            p["sl"].set(Mf @ T(LY.TRAVEL_SPAN / 2, sly, 0))
            B = (Mf @ np.array([LY.TRAVEL_SPAN / 2, sly + 0.80 * sgn, -0.50, 1]))[:3]
            J = p["arm"].g.solve(B, B + np.array([0, 0.55 * sgn, -0.55]), (0, sgn, -0.4))
            p["arm"].pose(J)
            for k in ("fr", "car", "sl"):
                p[k].show(grow > 0.95)
            p["arm"].show(grow > 0.95)
        yc1 = self.L.travel_B[1][0]
        pos, foc, ang = cam_spline([(0, (-9.0, -36.0, 19.0), (10.0, -5.5, 2.5), 46),
                                    (4.5, (-7.0, yc1 - 4.5, 10.5), (9.0, yc1, 5.0), 48),
                                    (self.dur, (-4.5, yc1 - 2.5, 9.5), (13.0, yc1, 5.4), 48)], t)
        st.camera(pos, foc, ang)
        p0 = self.trav[0]
        return [title_item(self, t),
                ("inset", self.L.plan(), "Plan: B3", fade(t, 0.6, 11.0), stats_line(self.L)),
                self.lab(st, (self.trav[1]["fr"].M @ np.array([0, -self.trav[1]["half"], -3.0, 1]))[:3],
                         "Travels the aisle, works both sides", t, 3.6, 9.8, dx=140, dy=-80)]


# ------------------------------------------------------------------------------------------- compare and outro
class Compare(Shot):
    name, dur = "compare", 13.0

    def build(self, st):
        build_A(st)
        self.Ls = [LY.Layout(k) for k in ("A2", "A3", "B2", "B3")]

    def frame(self, st, t):
        st.camera((-14.0, -44.0, 27.0), (10.0, -9.5, 2.0), 46)
        Ls = self.Ls

        def card(P):
            s = P.s
            a = fade(t, 0.0, self.dur + 2, 0.5)
            P.d.rectangle((0, 0, P.W, P.H), fill=(246, 248, 251, int(242 * a)))
            P.text((80 * s, 64 * s), "SAME 384 PALLET POSITIONS", 22, "Bold", O.ACCENT, a)
            P.text((80 * s, 96 * s), "Four ways to arrange them", 54, "Bold", O.INK, a)
            colw = (P.W - 160 * s) / 4
            names = ["A2", "A3", "B2", "B3"]
            subs = ["a gantry per system", "a travelling gantry per row", "a gantry per facing pair",
                    "a travelling gantry per aisle"]
            for i, L in enumerate(Ls):
                st_ = L.stats()
                x0 = 80 * s + i * colw
                ai = a * clamp((t - 0.6 - 0.5 * i) / 0.5)
                P.panel((x0 + 10 * s, 190 * s, x0 + colw - 10 * s, P.H - 150 * s), alpha=0.95 * ai, r=14,
                        outline=(215, 222, 232))
                P.text((x0 + 34 * s, 214 * s), names[i], 46, "Bold", O.INK, ai)
                P.text((x0 + 34 * s, 272 * s), subs[i], 22, "Regular", O.SUB, ai)
                O.draw_plan(P.d, L.plan(), (x0 + 30 * s, 320 * s, x0 + colw - 30 * s, 640 * s), s, ai)
                rows = [("Gantries", f"{st_['gantries']}"), ("Truck aisles", f"{st_['aisles']}"),
                        ("Pallets per gantry", f"{st_['per_gantry']}"), ("Floor depth", f"{st_['depth']} m")]
                for j, (k, v) in enumerate(rows):
                    y = 672 * s + j * 50 * s
                    P.text((x0 + 34 * s, y), k, 26, "Regular", O.SUB, ai)
                    P.text((x0 + colw - 34 * s, y), v, 30, "Bold", O.INK, ai, anchor="ra")
            fa = a * clamp((t - 3.5) / 0.6)
            P.text((80 * s, P.H - 112 * s), "Fewer gantries means more pallets wait for each arm, and a truck in an "
                   "aisle parks that aisle's gantry (in B, for both faces).", 26, "Regular", O.SUB, fa)
            P.text((80 * s, P.H - 72 * s), "Floor depth: back wall to the front of the last aisle. Aisles: 3.7 m (A), "
                   "4.1 m (B), estimated from the SP 1510's 77 in turning radius.", 22, "Regular", O.SUB, fa)
        return [("fn", card)]


class Outro(Shot):
    name, dur = "outro", 7.0

    def build(self, st):
        build_A(st)
        self.g = [Gantry(st, s) for s in LY.Layout("A").systems]

    def frame(self, st, t):
        self.g[0].set(zb_for(4), 4.0)
        self.g[1].set(G.PARK_Z, 2.0)
        pos, foc, ang = cam_spline([(0, (-6.0, -21.0, 4.0), (9.0, 0.0, 6.0), 44),
                                    (self.dur, (-8.0, -25.0, 5.0), (9.5, 0.0, 6.2), 44)], t)
        st.camera(pos, foc, ang)

        def card(P):
            s = P.s
            a = fade(t, 0.3, self.dur + 2, 0.6)
            P.d.rectangle((0, 0, P.W, P.H), fill=(14, 20, 30, int(150 * a)))
            P.text((110 * s, 300 * s), "Fixed shelves, moving robots", 64, "Bold", (255, 255, 255), a)
            lines = ["Concept animation for vertical-cloud-lab/byu-vcl issue 505.",
                     "Truck sized from Crown's SP 1500 series spec sheet (SP 1510, 408 in platform height).",
                     "Removable forks, the gantries and the layouts are proposals, not products.",
                     "Aisle widths estimated with VDI 2198 from the published turning radius.",
                     "Narration: Kokoro, a synthetic voice. Music: synthesized for this video."]
            for i, ln in enumerate(lines):
                P.text((112 * s, (400 + 52 * i) * s), ln, 30, "Regular", (225, 230, 238), a)
            P.text((112 * s, 720 * s), "BYU Vertical Cloud Lab", 34, "Bold", (130, 180, 255), a)
            P.fade((0, 0, 0), clamp((t - (self.dur - 1.2)) / 1.2))
        return [("fn", card)]


SHOTS = [Title(), Why(), System(), Load(), ForksOn(), Deliver(), Tech(), Amm(), Transfer(), CfgA(), CfgA2(), CfgA3(),
         CfgB(), CfgB2(), CfgB3(), Compare(), Outro()]
BY_NAME = {s.name: s for s in SHOTS}


def nframes(shot):
    return int(round(shot.dur * FPS))


def make_stage(shot):
    st = W.Stage(SIZE)
    shot.build(st)
    return st


def render_range(name, f0, f1, out):
    shot = BY_NAME[name]
    st = make_stage(shot)
    W_, H_ = SIZE
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p",
           out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        t = f / FPS
        items = shot.frame(st, t)
        img = st.snap()
        img = draw_overlays(img, items)
        ff.stdin.write(np.ascontiguousarray(img[:, :, :3]).tobytes())
    ff.stdin.close()
    ff.wait()


def still(name, t, out):
    from PIL import Image
    shot = BY_NAME[name]
    st = make_stage(shot)
    items = shot.frame(st, t)
    img = st.snap()
    img = draw_overlays(img, items)
    Image.fromarray(img).save(out)


def stills(name, times, prefix):
    from PIL import Image
    shot = BY_NAME[name]
    st = make_stage(shot)
    for t in times:
        items = shot.frame(st, t)
        img = draw_overlays(st.snap(), items)
        Image.fromarray(img).save(f"{prefix}_{name}_{t:05.2f}.png")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "list":
        tot = 0
        for s in SHOTS:
            print(f"{s.name:10s} {s.dur:5.1f}s {nframes(s)} frames")
            tot += s.dur
        print("total", tot)
    elif cmd == "still":
        still(sys.argv[2], float(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else f"/tmp/fsl/{sys.argv[2]}.png")
    elif cmd == "stills":
        stills(sys.argv[2], [float(x) for x in sys.argv[3].split(",")], sys.argv[4])
    elif cmd == "render":
        render_range(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
