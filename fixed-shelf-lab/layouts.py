"""The six layouts: A, A2, A3 (every face toward its own aisle) and B, B2, B3 (faces paired across an aisle).

A row is two shelf systems side by side along x. Each system is 3 bays x 8 levels x 2 pallets = 48 positions.
"""
from __future__ import annotations

import math
import random

import numpy as np

import geom as G
import world as W
from geom import T, Rz, Asm

ROW_X0 = [0.0, G.SYS_L + G.SYS_GAP]                       # the two systems of a row
PITCH_A = G.PALLET + W.AISLE_A                             # face to face, A rows
AISLE_B_FACES = W.AISLE_B + 2 * G.OVERHANG                 # face to face across a B aisle
PITCH_B = AISLE_B_FACES + 2 * G.DEPTH + 2 * G.OVERHANG + W.FLUE
WALL_Y = 2.0
TRAVEL_SPAN = 3.3
ROW_LEN = ROW_X0[1] + G.SYS_L


class Layout:
    def __init__(self, kind, center_b=True):
        self.kind = kind
        self.systems: list[W.System] = []
        self.fixed_A = []          # systems with their own A-type gantry
        self.travel_A = []         # rows (face y) with one travelling A frame
        self.portals = []          # (x0, aisle centre y, half, span) fixed B portals
        self.travel_B = []         # (aisle centre y, half) travelling B portals
        self.lanes = []            # (lane_y, x0, x1, spur_xs, face_ys)
        self.rows = 0
        if kind in ("A", "A2", "A3"):
            R = 1 if kind == "A" else 4
            self.rows = R
            for r in range(R):
                fy = -r * PITCH_A
                row = []
                for x0 in ROW_X0:
                    s = W.System(T(x0, fy, 0), name=f"r{r}x{x0:.0f}")
                    self.systems.append(s)
                    row.append(s)
                    if kind != "A3":
                        self.fixed_A.append(s)
                if kind == "A3":
                    self.travel_A.append(fy)
                lane = fy - G.OVERHANG - W.LANE_OFF
                xs = [s.to_world((G.pallet_cx(b, p), 0, 0))[0] for s in row for b in range(G.NBAY) for p in range(2)]
                self.lanes.append((lane, -3.0, ROW_LEN + 3.0, xs, [fy - G.OVERHANG - 0.05]))
            self.front = -(R - 1) * PITCH_A - G.OVERHANG - W.AISLE_A
        else:
            P = 1 if kind == "B" else 2
            self.rows = 2 * P
            xs0 = [ROW_X0[0] + (ROW_X0[1]) / 2] if kind == "B" else ROW_X0
            for p in range(P):
                yN = -p * PITCH_B
                yS = yN - AISLE_B_FACES
                yc = (yN + yS) / 2
                half = AISLE_B_FACES / 2 - 0.45
                spur = []
                for x0 in xs0:
                    sN = W.System(T(x0, yN, 0), name=f"p{p}N{x0:.0f}")
                    sS = W.System(T(x0 + G.SYS_L, yS, 0) @ Rz(math.pi), name=f"p{p}S{x0:.0f}")
                    self.systems += [sN, sS]
                    if kind != "B3":
                        self.portals.append((x0, yc, half, G.SYS_L))
                    spur += [sN.to_world((G.pallet_cx(b, q), 0, 0))[0] for b in range(G.NBAY) for q in range(2)]
                if kind == "B3":
                    self.travel_B.append((yc, half))
                x_lo = min(xs0) - 3.0
                x_hi = max(xs0) + G.SYS_L + 3.0
                self.lanes.append((yc, x_lo, x_hi, spur, [yN - G.OVERHANG - 0.05, yS + G.OVERHANG + 0.05]))
            self.front = -(P - 1) * PITCH_B - AISLE_B_FACES - G.DEPTH - G.OVERHANG
        self.depth = G.DEPTH + G.OVERHANG - self.front     # back of the back row to the front of the front aisle

    # ------------------------------------------------------------ geometry
    def static(self, rng, skip_sys=None, with_gantry_columns=True, levels=G.LEVELS, density=0.92,
               special=None):
        """Racks, fillers, lanes, rails, fixed gantry columns, the building."""
        a = Asm()
        for s in self.systems:
            sp = special.get(s.name) if special else None
            sk = skip_sys.get(s.name, ()) if skip_sys else ()
            a.extend(W.system_asm(s, rng, skip=sk, special=sp, density=density, levels=levels))
        for (lane, x0, x1, xs, faces) in self.lanes:
            a.extend(W.line_strip([(x0, lane), (x1, lane)]))
            for x in xs:
                for fy in faces:
                    a.extend(W.line_strip([(x, lane), (x, fy)]))
                a.extend(W.ring((x, lane), 0.22))
        if with_gantry_columns:
            for s in self.fixed_A:
                st, _, _ = W.gantry_A_fixed()
                a.extend(st, s.M)
            for (x0, yc, half, span) in self.portals:
                cols, _, _, _ = W.gantry_B_portal(half, span + 0.84)
                a.extend(cols, T(x0 - 0.42, yc, 0))
        for fy in self.travel_A:
            a.extend(W.travel_rails(-1.5, ROW_LEN + 1.5, fy + W.GANTRY_Y))
        for (yc, half) in self.travel_B:
            for sy in (-1, 1):
                a.extend(W.travel_rails(-1.5, ROW_LEN + 1.5, yc + sy * half))
        return a

    def bounds(self):
        return (-6.0, self.front - 3.0, ROW_LEN + 6.0, WALL_Y)

    # ------------------------------------------------------------ plan view
    def plan(self):
        systems = []
        for s in self.systems:
            c = s.to_world((0, 0, 0))
            e = s.to_world((G.SYS_L, G.DEPTH, 0))
            x0, x1 = sorted((c[0], e[0]))
            y0, y1 = sorted((c[1], e[1]))
            face = "S" if s.face_dir()[1] < 0 else "N"
            systems.append((x0, y0, x1, y1, face))
        gantries, rails = [], []
        for s in self.fixed_A:
            c = s.to_world((-0.42, W.GANTRY_Y, 0))
            gantries.append((c[0], c[1] - 0.25, c[0] + G.SYS_L + 0.84, c[1] + 0.25))
        for fy in self.travel_A:
            y = fy + W.GANTRY_Y
            rails.append((-1.5, ROW_LEN + 1.5, y))
            gantries.append((3.0, y - 0.3, 3.0 + TRAVEL_SPAN, y + 0.3))
        for (x0, yc, half, span) in self.portals:
            gantries.append((x0 - 0.42, yc - half, x0 + span + 0.42, yc + half))
        for (yc, half) in self.travel_B:
            for sy in (-1, 1):
                rails.append((-1.5, ROW_LEN + 1.5, yc + sy * half))
            gantries.append((6.0, yc - half, 6.0 + TRAVEL_SPAN, yc + half))
        lanes = [(x0, lane, x1, lane) for (lane, x0, x1, xs, faces) in self.lanes]
        b = self.bounds()
        return dict(systems=systems, gantries=gantries, rails=rails, lanes=lanes, wall=WALL_Y,
                    bounds=(-2.5, self.front - 0.6, ROW_LEN + 2.5, WALL_Y + 0.4))

    def stats(self):
        n = len(self.systems) * G.NBAY * G.LEVELS * 2
        g = len(self.fixed_A) + len(self.travel_A) + len(self.portals) + len(self.travel_B)
        aisles = len(self.lanes)
        return dict(pallets=n, gantries=g, aisles=aisles, per_gantry=n // g, depth=round(self.depth, 1))
