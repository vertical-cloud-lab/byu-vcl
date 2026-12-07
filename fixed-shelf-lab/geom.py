"""Geometry for the fixed-shelf vertical lab: racks, pallets, instruments, the truck, gantries, arms and people.

Units are metres. World axes: x along a row of racks, y away from the operating face (into the rack), z up.
Everything is built from boxes, cylinders and spheres, merged per material so a frame is a handful of draw calls.

Dimensions with a source:
* Pallet 48 x 48 in (1219 mm), the widest common US size (previous answer on #505: ISO 6780's largest is
  1140 mm square; the 48 x 48 drum pallet is the largest of the common US sizes).
* Truck: Crown SP 1510 (fixed fork) spec sheet, SP-1500-Spec-Sheet-EN-US.pdf: 408 in (10,363 mm) raised stand
  height with a 171 in (4345 mm) collapsed mast, 490 in (12,450 mm) extended; 64 in (1625 mm) overall and
  platform width at that mast; head length 81.3 in (2065 mm); overhead guard 86 in (2330 mm); stand height
  lowered 8.1 in (206 mm); fork height lowered 3 in (75.5 mm); forks 4 x 2 in, 48 in long (an optional length),
  spread 24-30 in; load distance 13 in (336 mm); 6 in load wheels, 13 in drive wheel.
* Rack: 120 in beams so the 64 in truck's baselegs clear the uprights when it is centred on either of the two
  48 in pallets; 42 in deep frames (the pallets overhang 3 in front and back, the usual practice).
Everything else (the gantries, removable forks, the ceiling ties) is the concept being shown, not a product.
"""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np
import pyvista as pv

IN = 0.0254

# ---------------------------------------------------------------- materials
# name: (rgb, specular 0-1, opacity, lit)
MAT = {
    "floor": ((0.70, 0.715, 0.735), 0.0, 1.0, True),
    "floor_mark": ((0.95, 0.78, 0.15), 0.0, 1.0, True),
    "wall": ((0.93, 0.94, 0.95), 0.0, 1.0, True),
    "roof": ((0.52, 0.55, 0.58), 0.1, 1.0, True),
    "upright": ((0.15, 0.32, 0.62), 0.25, 1.0, True),
    "brace": ((0.30, 0.45, 0.70), 0.1, 1.0, True),
    "beam": ((0.95, 0.46, 0.10), 0.25, 1.0, True),
    "tie": ((0.10, 0.55, 0.52), 0.25, 1.0, True),
    "pallet": ((0.30, 0.32, 0.35), 0.05, 1.0, True),
    "deck": ((0.78, 0.80, 0.82), 0.35, 1.0, True),
    "alu": ((0.76, 0.78, 0.81), 0.45, 1.0, True),
    "dark": ((0.15, 0.16, 0.18), 0.2, 1.0, True),
    "white": ((0.95, 0.95, 0.94), 0.1, 1.0, True),
    "grey": ((0.58, 0.60, 0.63), 0.2, 1.0, True),
    "glass": ((0.72, 0.86, 0.95), 0.7, 0.30, True),
    "accent": ((0.16, 0.40, 0.80), 0.3, 1.0, True),
    "red": ((0.85, 0.20, 0.22), 0.2, 1.0, True),
    "green": ((0.18, 0.68, 0.35), 0.2, 1.0, True),
    "gantry": ((0.82, 0.84, 0.87), 0.45, 1.0, True),
    "carriage": ((0.22, 0.24, 0.28), 0.3, 1.0, True),
    "rail": ((0.95, 0.75, 0.10), 0.3, 1.0, True),
    "arm": ((0.90, 0.91, 0.92), 0.35, 1.0, True),
    "joint": ((0.24, 0.27, 0.32), 0.35, 1.0, True),
    "truck": ((0.92, 0.90, 0.84), 0.2, 1.0, True),
    "truck_accent": ((0.98, 0.60, 0.10), 0.25, 1.0, True),
    "mast": ((0.20, 0.20, 0.22), 0.35, 1.0, True),
    "fork": ((0.32, 0.32, 0.34), 0.45, 1.0, True),
    "rubber": ((0.08, 0.08, 0.09), 0.0, 1.0, True),
    "skin": ((0.76, 0.58, 0.46), 0.1, 1.0, True),
    "vest": ((0.86, 0.95, 0.18), 0.1, 1.0, True),
    "pants": ((0.20, 0.24, 0.33), 0.0, 1.0, True),
    "shirt": ((0.25, 0.42, 0.62), 0.0, 1.0, True),
    "helmet": ((0.97, 0.97, 0.97), 0.3, 1.0, True),
    "harness": ((0.98, 0.42, 0.06), 0.1, 1.0, True),
    "spool_a": ((0.86, 0.22, 0.26), 0.2, 1.0, True),
    "spool_b": ((0.15, 0.62, 0.85), 0.2, 1.0, True),
    "vial": ((0.80, 0.90, 0.98), 0.6, 0.65, True),
    "liquid": ((0.30, 0.55, 0.95), 0.3, 1.0, True),
    "line": ((0.30, 0.98, 1.00), 0.0, 1.0, False),
    "line_dim": ((0.30, 0.72, 0.82), 0.0, 1.0, False),
    "line_glow": ((0.30, 0.95, 1.00), 0.0, 0.22, False),
    "zone_red": ((1.00, 0.45, 0.20), 0.0, 0.16, False),
    "zone_green": ((0.25, 0.90, 0.45), 0.0, 0.16, False),
    "hilite": ((1.00, 0.82, 0.15), 0.0, 1.0, False),
    "hilite_glow": ((1.00, 0.82, 0.15), 0.0, 0.25, False),
    "face": ((0.25, 0.85, 0.55), 0.0, 1.0, False),
}


class Asm:
    """Meshes grouped by material, in some local frame."""

    def __init__(self):
        self.parts: dict[str, list] = defaultdict(list)

    def add(self, mat, mesh):
        self.parts[mat].append(mesh)
        return self

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        self.parts[mat].append(pv.Box(bounds=(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
                                              min(z0, z1), max(z0, z1))))
        return self

    def cyl(self, mat, c, d, r, h, res=24, cap=True):
        self.parts[mat].append(pv.Cylinder(center=c, direction=d, radius=r, height=h, resolution=res,
                                           capping=cap))
        return self

    def rod(self, mat, p0, p1, r, res=12):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        d = p1 - p0
        L = float(np.linalg.norm(d))
        if L < 1e-6:
            return self
        return self.cyl(mat, (p0 + p1) / 2, d / L, r, L, res)

    def sphere(self, mat, c, r, res=16):
        self.parts[mat].append(pv.Sphere(radius=r, center=c, theta_resolution=res, phi_resolution=max(8, res // 2)))
        return self

    def extend(self, other: "Asm", M=None):
        for k, lst in other.parts.items():
            for m in lst:
                self.parts[k].append(m if M is None else m.transform(M, inplace=False))
        return self

    def merged(self):
        return {k: pv.merge(v) if len(v) > 1 else v[0].copy() for k, v in self.parts.items() if v}


def T(x=0.0, y=0.0, z=0.0):
    M = np.eye(4)
    M[:3, 3] = (x, y, z)
    return M


def Rz(a):
    c, s = math.cos(a), math.sin(a)
    M = np.eye(4)
    M[:2, :2] = [[c, -s], [s, c]]
    return M


def Rx(a):
    c, s = math.cos(a), math.sin(a)
    M = np.eye(4)
    M[1:3, 1:3] = [[c, -s], [s, c]]
    return M


def Ry(a):
    c, s = math.cos(a), math.sin(a)
    M = np.eye(4)
    M[0, 0], M[0, 2], M[2, 0], M[2, 2] = c, s, -s, c
    return M


def frame_from(p0, p1):
    """Matrix taking a unit segment along +z from the origin to the segment p0 -> p1 (z scaled to its length)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    z = d / L if L > 1e-9 else np.array([0, 0, 1.0])
    a = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0])
    x = np.cross(a, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2] = x, y, z * L
    M[:3, 3] = p0
    return M


# ---------------------------------------------------------------- rack
PALLET = 48 * IN                  # 1.2192
PALLET_H = 0.14
BEAM_L = 120 * IN                 # 3.048 clear between uprights
UPW = 3 * IN                      # upright post section
DEPTH = 42 * IN                   # frame depth 1.0668
OVERHANG = 3 * IN
SIDE_CLR = (BEAM_L - 2 * PALLET - 6 * IN) / 2     # 0.229 at each upright, 6 in between the pallets
BAY = BEAM_L + UPW
NBAY = 3                           # bays per system
LEVELS = 8
LEVEL0 = 0.33                      # top of the bottom beam: its underside 203 mm up, over the baselegs
PITCH = 1.40
BEAM_H = 5 * IN
UP_H = 11.6                        # upright height
CEIL = 13.7                        # roof steel
SYS_L = NBAY * BAY + UPW           # 9.448
SYS_GAP = 1.0                      # between systems along a row: room for the gantries' Z rails
PARK_Z = 12.95                     # gantry beam centre when parked: above the truck's guard at full lift (12.49)


def level_z(k):
    return LEVEL0 + PITCH * k


def deck_z(k):
    return level_z(k) + PALLET_H


def pallet_x(bay, pos):
    """x of a pallet's left edge in system coordinates."""
    return bay * BAY + UPW + SIDE_CLR + pos * (PALLET + 6 * IN)


def pallet_cx(bay, pos):
    return pallet_x(bay, pos) + PALLET / 2


def rack_system(levels=LEVELS, nbay=NBAY, ties=True):
    """One shelf system in its own frame: front face at y = 0, back at y = DEPTH, from x = 0 to SYS_L."""
    a = Asm()
    for i in range(nbay + 1):
        x0 = i * BAY
        for (y0, y1) in ((0.0, UPW), (DEPTH - UPW, DEPTH)):
            a.box("upright", x0, x0 + UPW, y0, y1, 0, UP_H)
            a.box("dark", x0 - 0.03, x0 + UPW + 0.03, y0 - 0.03, y1 + 0.03, 0, 0.012)   # base plate
        # frame bracing: horizontals and diagonals between the front and back posts
        zs = np.arange(0.15, UP_H, 1.2)
        for j, z in enumerate(zs):
            a.box("brace", x0 + 0.02, x0 + UPW - 0.02, UPW, DEPTH - UPW, z, z + 0.04)
            if j + 1 < len(zs):
                z2 = zs[j + 1]
                ya, yb = (UPW, DEPTH - UPW) if j % 2 == 0 else (DEPTH - UPW, UPW)
                a.rod("brace", (x0 + UPW / 2, ya, z + 0.02), (x0 + UPW / 2, yb, z2), 0.016, 6)
    for b in range(nbay):
        xa, xb = b * BAY + UPW, (b + 1) * BAY
        for k in range(levels):
            z = level_z(k)
            a.box("beam", xa, xb, 0.0, 0.055, z - BEAM_H, z)
            a.box("beam", xa, xb, DEPTH - 0.055, DEPTH, z - BEAM_H, z)
            # pallet supports front to back, one under each pallet's runners
            for pos in range(2):
                for f in (0.18, 0.82):
                    xs = pallet_x(b, pos) + f * PALLET
                    a.box("grey", xs - 0.02, xs + 0.02, 0.055, DEPTH - 0.055, z - 0.04, z - 0.002)
        # row spacer at the top
        a.box("beam", xa, xb, 0.0, 0.055, UP_H - 0.12, UP_H - 0.02)
        a.box("beam", xa, xb, DEPTH - 0.055, DEPTH, UP_H - 0.12, UP_H - 0.02)
    if ties:
        a.extend(ceiling_ties(nbay))
    return a


def ceiling_ties(nbay=NBAY):
    a = Asm()
    for i in range(nbay + 1):
        x0 = i * BAY + UPW / 2
        for y in (UPW / 2, DEPTH - UPW / 2):
            a.rod("tie", (x0, y, UP_H), (x0, y, CEIL - 0.2), 0.03, 8)
            a.box("tie", x0 - 0.09, x0 + 0.09, y - 0.09, y + 0.09, UP_H - 0.02, UP_H + 0.03)
        a.rod("tie", (x0, UPW / 2, UP_H + 0.2), (x0, DEPTH - UPW / 2, CEIL - 0.3), 0.02, 6)
    return a


# ---------------------------------------------------------------- pallet and instruments
def pallet():
    """48 x 48 in pallet with an aluminium deck plate: local origin at the deck's front-left corner (deck top z=0)."""
    a = Asm()
    a.box("pallet", 0, PALLET, 0, PALLET, -PALLET_H, -PALLET_H + 0.025)          # bottom boards
    for f in (0.0, 0.5, 1.0):                                                    # three runners, fork openings between
        x = f * (PALLET - 0.13)
        a.box("pallet", x, x + 0.13, 0, PALLET, -PALLET_H + 0.025, -0.03)
    a.box("pallet", 0, PALLET, 0, PALLET, -0.03, -0.008)
    a.box("deck", 0.005, PALLET - 0.005, 0.005, PALLET - 0.005, -0.008, 0.0)
    # power/data box at the back of the deck
    a.box("dark", PALLET - 0.30, PALLET - 0.06, PALLET - 0.12, PALLET - 0.02, 0.0, 0.09)
    a.box("green", PALLET - 0.10, PALLET - 0.07, PALLET - 0.125, PALLET - 0.12, 0.05, 0.07)
    return a


def ot2(with_rack=True):
    """Opentrons OT-2, about 630 W x 570 D x 660 H mm, open at the front (-y)."""
    a = Asm()
    W, D, H = 0.63, 0.57, 0.66
    a.box("dark", 0, W, 0, D, 0, 0.09)
    a.box("grey", 0.03, W - 0.03, 0.03, D - 0.03, 0.09, 0.10)                  # deck
    for (x0, x1) in ((0, 0.025), (W - 0.025, W)):
        a.box("white", x0, x1, 0.0, D, 0.09, H)
        a.box("glass", x0 + 0.005, x1 - 0.005, 0.10, D - 0.08, 0.20, H - 0.08)
    a.box("white", 0, W, D - 0.025, D, 0.09, H)
    a.box("white", 0, W, 0, D, H - 0.03, H)
    a.box("dark", 0, W, 0.0, 0.035, H - 0.10, H - 0.03)                          # front header
    a.box("dark", 0.03, W - 0.03, D - 0.17, D - 0.12, H - 0.12, H - 0.06)       # gantry x
    a.box("dark", 0.22, 0.34, D - 0.30, D - 0.10, H - 0.30, H - 0.08)           # pipette mount
    a.cyl("grey", (0.26, D - 0.20, H - 0.36), (0, 0, 1), 0.016, 0.12, 10)
    a.cyl("grey", (0.31, D - 0.20, H - 0.36), (0, 0, 1), 0.016, 0.12, 10)
    # deck labware: tip racks, a reservoir, a plate
    for i, (x, y) in enumerate(((0.06, 0.32), (0.20, 0.32), (0.34, 0.32), (0.48, 0.32), (0.48, 0.18))):
        a.box("accent" if i < 2 else "white", x, x + 0.12, y, y + 0.085, 0.10, 0.16)
    if with_rack:
        a.extend(vial_rack(), T(0.30, 0.14, 0.10))
    return a


def vial_rack():
    """24-vial rack on an SBS footprint, origin at its front-left bottom corner."""
    a = Asm()
    a.box("white", 0, 0.128, 0, 0.086, 0, 0.035)
    for i in range(6):
        for j in range(4):
            c = (0.014 + i * 0.020, 0.013 + j * 0.020, 0.055)
            a.cyl("vial", c, (0, 0, 1), 0.0075, 0.045, 10)
            a.cyl("liquid", (c[0], c[1], 0.045), (0, 0, 1), 0.0068, 0.022, 10)
    return a


def a1mini(spool="spool_a", side_spool=False):
    """Bambu Lab A1 mini (open bed-slinger, roughly 350 x 350 x 365 mm with its spool holder).
    side_spool: the spool on a holder at the front right instead of on the column (the hero pallet, so the
    technician can reach it from the platform); spool=None leaves the spool off (drawn separately)."""
    a = Asm()
    if side_spool:
        a.box("dark", 0, 0.30, 0.02, 0.32, 0, 0.07)
        a.box("dark", 0.06, 0.26, 0.07, 0.27, 0.07, 0.08)
        a.box("white", 0.07, 0.25, 0.06, 0.24, 0.08, 0.087)
        a.box("dark", 0.0, 0.05, 0.25, 0.32, 0.07, 0.36)
        a.box("grey", 0.0, 0.30, 0.27, 0.31, 0.27, 0.30)
        a.box("white", 0.13, 0.19, 0.22, 0.30, 0.20, 0.31)
        a.box("grey", 0.30, 0.33, 0.04, 0.10, 0.0, 0.20)                          # side holder post
        a.cyl("grey", (0.345, 0.12, 0.18), (1, 0, 0), 0.012, 0.09, 10)            # spindle
        if spool:
            a.extend(spool_mesh(spool), T(0.31, 0.12, 0.18))
        return a
    a.box("dark", 0, 0.30, 0.02, 0.32, 0, 0.07)
    a.box("dark", 0.06, 0.26, 0.07, 0.27, 0.07, 0.08)
    a.box("white", 0.07, 0.25, 0.06, 0.24, 0.08, 0.087)                          # bed
    a.box("dark", 0.0, 0.05, 0.25, 0.32, 0.07, 0.36)                             # column
    a.box("grey", 0.0, 0.30, 0.27, 0.31, 0.27, 0.30)                             # x arm
    a.box("white", 0.13, 0.19, 0.22, 0.30, 0.20, 0.31)                           # toolhead
    a.extend(spool_mesh(spool), T(0.08, 0.36, 0.30))
    a.box("grey", 0.02, 0.05, 0.31, 0.37, 0.28, 0.32)                            # holder arm
    return a


def spool_mesh(mat="spool_a"):
    """A 1 kg filament spool, axis along x, centred at the origin."""
    a = Asm()
    a.cyl("dark", (0, 0, 0), (1, 0, 0), 0.10, 0.008, 28)
    a.cyl("dark", (0.062, 0, 0), (1, 0, 0), 0.10, 0.008, 28)
    a.cyl(mat, (0.031, 0, 0), (1, 0, 0), 0.085, 0.056, 28)
    return a


def balance():
    a = Asm()
    a.box("white", 0, 0.21, 0, 0.36, 0, 0.09)
    a.box("dark", 0.03, 0.18, -0.005, 0.0, 0.03, 0.07)
    a.box("glass", 0.01, 0.20, 0.10, 0.35, 0.09, 0.32)
    a.box("white", 0.0, 0.21, 0.30, 0.36, 0.09, 0.34)
    a.cyl("alu", (0.105, 0.22, 0.10), (0, 0, 1), 0.045, 0.01, 20)
    return a


def hotplate():
    a = Asm()
    a.box("white", 0, 0.18, 0, 0.30, 0, 0.10)
    a.box("grey", 0.01, 0.17, 0.11, 0.29, 0.10, 0.11)
    a.cyl("glass", (0.09, 0.20, 0.16), (0, 0, 1), 0.04, 0.10, 18)
    a.cyl("liquid", (0.09, 0.20, 0.135), (0, 0, 1), 0.036, 0.05, 18)
    return a


def h2d():
    """Bambu Lab H2D-like enclosed printer, about 490 x 510 x 620 mm."""
    a = Asm()
    W, D, H = 0.49, 0.51, 0.62
    a.box("dark", 0, W, 0.01, D, 0, H)
    a.box("glass", 0.04, W - 0.04, 0.0, 0.012, 0.10, H - 0.06)
    a.box("grey", 0.05, W - 0.05, 0.005, 0.02, 0.03, 0.08)
    a.box("white", 0.10, 0.40, 0.03, 0.40, 0.22, 0.23)
    return a


def cubxl(slot_rack=False):
    """CubXL-like open-frame gantry for electrochemistry, ~600 x 500 x 500 mm, with its potentiostat."""
    a = Asm()
    W, D, H = 0.60, 0.48, 0.50
    for (x, y) in ((0, 0), (W - 0.03, 0), (0, D - 0.03), (W - 0.03, D - 0.03)):
        a.box("alu", x, x + 0.03, y, y + 0.03, 0, H)
    for z in (0.0, H - 0.03):
        a.box("alu", 0, W, 0, 0.03, z, z + 0.03)
        a.box("alu", 0, W, D - 0.03, D, z, z + 0.03)
        a.box("alu", 0, 0.03, 0, D, z, z + 0.03)
        a.box("alu", W - 0.03, W, 0, D, z, z + 0.03)
    a.box("white", 0.03, W - 0.03, 0.03, D - 0.03, 0.03, 0.05)                    # deck
    a.box("dark", 0.03, W - 0.03, 0.20, 0.24, H - 0.09, H - 0.04)                 # x carriage rail
    a.box("dark", 0.36, 0.42, 0.14, 0.30, 0.22, H - 0.04)                         # z head
    a.cyl("alu", (0.39, 0.22, 0.17), (0, 0, 1), 0.006, 0.12, 8)
    for i in range(3):
        a.cyl("glass", (0.42 + i * 0.05, 0.36, 0.09), (0, 0, 1), 0.018, 0.08, 14)
    # the slot the vial rack goes into (front left)
    a.box("accent", 0.08, 0.23, 0.035, 0.135, 0.05, 0.058)
    if slot_rack:
        a.extend(vial_rack(), T(0.091, 0.042, 0.058))
    a.box("dark", W + 0.04, W + 0.26, 0.10, 0.36, 0, 0.11)                       # EZstat-like potentiostat
    a.box("green", W + 0.08, W + 0.12, 0.095, 0.10, 0.07, 0.09)
    return a


# ---------------------------------------------------------------- arms
class ArmGeom:
    """A UR12e-sized arm hanging from a carriage (or, flipped, standing on a deck).

    Joint points are computed from a target tool point by planar IK, so it is drawn as rods between points.
    """

    def __init__(self, d1=0.16, L1=0.61, L2=0.57, wrist=0.12, tool=0.17, r=0.055, up=False, scale=1.0,
                 mats=("arm", "joint", "dark")):
        s = scale
        self.d1, self.L1, self.L2, self.wrist, self.tool, self.r = d1 * s, L1 * s, L2 * s, wrist * s, tool * s, r * s
        self.up = up
        self.mats = mats

    def solve(self, base, tcp, tool_dir, elbow_up=True):
        """Joint positions for a tool centre point and tool direction. Returns dict of points."""
        base = np.asarray(base, float)
        tcp = np.asarray(tcp, float)
        td = np.asarray(tool_dir, float)
        td = td / np.linalg.norm(td)
        sgn = 1.0 if self.up else -1.0
        S = base + np.array([0, 0, sgn * self.d1])
        W = tcp - td * (self.tool + self.wrist)
        v = W - S
        horiz = np.array([v[0], v[1], 0.0])
        hr = np.linalg.norm(horiz)
        if hr < 1e-6:
            u = np.array([1.0, 0, 0])
        else:
            u = horiz / hr
        dz = v[2]
        D = math.hypot(hr, dz)
        Dc = min(D, self.L1 + self.L2 - 1e-4)
        # angle at the shoulder between the S->W line and the upper arm
        cosA = (self.L1 ** 2 + Dc ** 2 - self.L2 ** 2) / (2 * self.L1 * Dc)
        A = math.acos(max(-1.0, min(1.0, cosA)))
        phi = math.atan2(dz, hr)
        cands = []
        for sg in (1, -1):
            ang = phi + sg * A
            E = S + self.L1 * (math.cos(ang) * u + math.sin(ang) * np.array([0, 0, 1.0]))
            cands.append(E)
        if self.up:
            E = max(cands, key=lambda e: e[2]) if elbow_up else min(cands, key=lambda e: e[2])
        else:
            # hanging: elbow away from the work (towards the side opposite the tool's reach) and up
            E = max(cands, key=lambda e: e[2] - 0.6 * np.dot(e - S, u))
        if D > Dc:      # out of reach: stretch towards W
            W = S + (W - S) / D * Dc
        Wt = W + td * self.wrist
        axis = np.cross(u, [0, 0, 1.0])
        if np.linalg.norm(axis) < 1e-6:
            axis = np.array([0, 1.0, 0])
        axis /= np.linalg.norm(axis)
        return dict(B=base, S=S, E=E, W=W, Wt=Wt, T=tcp, td=td, axis=axis, u=u)


# ---------------------------------------------------------------- truck
TRUCK = dict(
    head=2.065, width=64 * IN, guard=2.33, stand0=0.206, fork0=0.0755, load_dist=0.336,
    fork_len=48 * IN, fork_w=4 * IN, fork_t=2 * IN, spread=30 * IN, plat_depth=0.95,
    mast_collapsed=4.345, raise_max=408 * IN - 0.206, leg_tip=0.50,
)


def truck_parts():
    """The truck in pieces that move separately, each in the truck frame: x forward (towards the forks),
    origin at the fork face on the floor. Returns dict name -> Asm."""
    t = TRUCK
    hw = t["width"] / 2
    base, st2, st3, plat, forks = Asm(), Asm(), Asm(), Asm(), Asm()
    # power unit at the back
    x0, x1 = -t["head"], -1.17
    base.box("truck", x0 + 0.05, x1, -hw + 0.04, hw - 0.04, 0.10, 1.05)
    base.box("truck_accent", x0 + 0.08, x1 - 0.02, -hw + 0.06, hw - 0.06, 1.05, 1.12)
    base.box("dark", x0 + 0.02, x0 + 0.06, -hw + 0.10, hw - 0.10, 0.12, 0.30)       # bumper
    base.cyl("rubber", (x0 + 0.45, 0, 0.165), (0, 1, 0), 0.165, 0.14, 24)          # drive wheel 13 in
    # baselegs, straddling the load, with 6 in load wheels at the load distance
    for sy in (-1, 1):
        yc = sy * (hw - 0.075)
        base.box("truck", x1, t["leg_tip"], yc - 0.07, yc + 0.07, 0.03, 0.15)
        base.box("truck_accent", t["leg_tip"] - 0.06, t["leg_tip"], yc - 0.07, yc + 0.07, 0.03, 0.15)
        base.cyl("rubber", (t["load_dist"], yc, 0.076), (0, 1, 0), 0.076, 0.10, 18)
    # mast: three stages of channels at the back of the platform
    for (asm, w, z0, z1) in ((base, 0.46, 0.12, t["mast_collapsed"]), (st2, 0.40, 0.14, t["mast_collapsed"] - 0.05),
                             (st3, 0.34, 0.16, t["mast_collapsed"] - 0.10)):
        for sy in (-1, 1):
            asm.box("mast", -1.17, -1.05, sy * w - 0.05, sy * w + 0.05, z0, z1)
        asm.box("mast", -1.17, -1.07, -w, w, z1 - 0.08, z1)
    # platform (operator compartment), z = 0 at its lowest position
    pd = t["plat_depth"]
    s0 = t["stand0"]
    plat.box("dark", -pd, 0.0, -hw, hw, s0 - 0.08, s0)                               # floor
    plat.box("truck_accent", -0.04, 0.0, -hw, hw, s0 - 0.08, s0 - 0.02)             # front edge stripe
    plat.box("truck", -pd - 0.10, -pd + 0.02, -0.40, 0.40, s0, s0 + 1.45)           # back panel against the mast
    plat.box("dark", -pd + 0.02, -pd + 0.12, -0.30, 0.30, s0 + 0.95, s0 + 1.20)     # control console
    plat.box("accent", -pd + 0.12, -pd + 0.125, -0.12, 0.12, s0 + 1.05, s0 + 1.16)  # display
    for sy in (-1, 1):
        yc = sy * (hw - 0.03)
        plat.box("mast", -pd, -pd + 0.06, yc - 0.03, yc + 0.03, s0, t["guard"])     # guard posts
        plat.box("mast", -pd + 0.06, -0.06, yc - 0.02, yc + 0.02, s0 + 1.00, s0 + 1.05)   # side gate rails
        plat.box("mast", -pd + 0.06, -0.06, yc - 0.02, yc + 0.02, s0 + 0.55, s0 + 0.59)
        plat.box("mast", -0.08, -0.04, yc - 0.02, yc + 0.02, s0, s0 + 1.05)
    plat.box("mast", -pd, -0.05, -hw, hw, t["guard"] - 0.06, t["guard"])            # overhead guard
    for f in np.linspace(-pd + 0.1, -0.15, 6):
        plat.box("dark", f - 0.015, f + 0.015, -hw, hw, t["guard"] - 0.08, t["guard"] - 0.06)
    plat.box("dark", -0.02, 0.0, -0.46, 0.46, 0.06, 0.20)                           # fork mount plate (fixed)
    # the removable fork assembly: carriage plate with hooks + two 48 in forks, origin at the fork face
    forks.box("fork", 0.0, 0.035, -0.45, 0.45, 0.02, 0.24)
    forks.box("truck_accent", 0.0, 0.036, -0.45, -0.40, 0.20, 0.24)
    forks.box("truck_accent", 0.0, 0.036, 0.40, 0.45, 0.20, 0.24)
    for sy in (-1, 1):
        yc = sy * (t["spread"] / 2 - t["fork_w"] / 2)
        forks.box("fork", 0.035, t["fork_len"], yc - t["fork_w"] / 2, yc + t["fork_w"] / 2,
                  t["fork0"] - t["fork_t"], t["fork0"])
        forks.box("fork", 0.035, 0.09, yc - t["fork_w"] / 2, yc + t["fork_w"] / 2, t["fork0"], 0.24)
    return dict(base=base, st2=st2, st3=st3, plat=plat, forks=forks)


def fork_stand():
    """A floor stand that holds the fork assembly by its hooks, forks at their lowered height."""
    a = Asm()
    a.box("dark", -0.25, 1.35, -0.62, 0.62, 0.0, 0.02)
    for sy in (-1, 1):
        a.box("floor_mark", -0.25, 1.35, sy * 0.60 - 0.02, sy * 0.60 + 0.02, 0.02, 0.025)
    for x in (0.25, 1.0):
        for sy in (-1, 1):
            a.box("grey", x - 0.03, x + 0.03, sy * 0.33 - 0.05, sy * 0.33 + 0.05, 0.0, 0.024)
    return a


# ---------------------------------------------------------------- people
def person_parts(vest=True, harness=False, shirt="shirt"):
    """A standing person in their own frame: feet at the origin, facing +x, 1.76 m tall.
    Arms are drawn separately (rods), so this is the body only."""
    a = Asm()
    for sy in (-1, 1):
        a.box("pants", -0.07, 0.07, sy * 0.10 - 0.065, sy * 0.10 + 0.065, 0.06, 0.88)
        a.box("dark", -0.08, 0.15, sy * 0.10 - 0.06, sy * 0.10 + 0.06, 0.0, 0.07)
    a.box("pants", -0.09, 0.09, -0.17, 0.17, 0.80, 0.98)
    a.box(shirt, -0.10, 0.10, -0.20, 0.20, 0.96, 1.42)
    if vest:
        a.box("vest", -0.11, 0.11, -0.205, 0.205, 1.00, 1.40)
    a.cyl("skin", (0, 0, 1.47), (0, 0, 1), 0.05, 0.08, 12)
    a.sphere("skin", (0.01, 0, 1.60), 0.105, 18)
    a.sphere("helmet", (0.01, 0, 1.64), 0.118, 18)
    a.box("helmet", -0.10, 0.17, -0.11, 0.11, 1.62, 1.635)
    if harness:
        for sy in (-1, 1):
            a.box("harness", -0.115, 0.115, sy * 0.10 - 0.025, sy * 0.10 + 0.025, 1.00, 1.405)
        a.box("harness", -0.115, 0.115, -0.21, 0.21, 0.98, 1.03)
        a.box("harness", -0.115, 0.115, -0.21, 0.21, 1.18, 1.22)
        a.cyl("grey", (-0.13, 0, 1.33), (1, 0, 0), 0.03, 0.02, 12)                # D-ring
    return a


def arm_points(shoulder, hand, upper=0.30, fore=0.30, out=np.array([0, 0, -1.0])):
    """Elbow position for a person's arm reaching from shoulder to hand (elbow bends towards `out`)."""
    shoulder, hand = np.asarray(shoulder, float), np.asarray(hand, float)
    d = hand - shoulder
    D = np.linalg.norm(d)
    D = min(D, upper + fore - 1e-3)
    u = d / (np.linalg.norm(d) + 1e-9)
    a = (upper ** 2 - fore ** 2 + D ** 2) / (2 * D)
    h = math.sqrt(max(upper ** 2 - a ** 2, 0.0))
    o = out - np.dot(out, u) * u
    if np.linalg.norm(o) < 1e-6:
        o = np.array([0, 0, -1.0])
    o /= np.linalg.norm(o)
    E = shoulder + u * a + o * h
    H = shoulder + u * D
    return E, H


# ---------------------------------------------------------------- mobile lift (the opening shot)
def mobile_lift(height=7.0):
    """A MiR-sized mobile base with a telescoping column, returns (base, column) Asm; the arm is drawn live."""
    base, col = Asm(), Asm()
    base.box("dark", -0.55, 0.55, -0.36, 0.36, 0.03, 0.40)
    base.box("truck_accent", -0.55, 0.55, -0.365, 0.365, 0.30, 0.34)
    base.box("accent", -0.45, 0.45, -0.295, -0.285, 0.12, 0.20)
    base.box("accent", -0.45, 0.45, 0.285, 0.295, 0.12, 0.20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            base.cyl("rubber", (sx * 0.30, sy * 0.24, 0.06), (0, 1, 0), 0.06, 0.05, 14)
    widths = [0.34, 0.29, 0.24, 0.19, 0.15]
    seg = height / len(widths)
    for i, w in enumerate(widths):
        z0 = 0.33 + i * seg
        col.box("accent" if i % 2 == 0 else "gantry", -w / 2, w / 2, -w / 2, w / 2, z0, z0 + seg + 0.05)
    col.box("carriage", -0.15, 0.15, -0.15, 0.15, 0.33 + height, 0.33 + height + 0.10)
    return base, col
