"""The printer's chamber brush and the widened overflow trough (ours): video 4b's answer to Sterling on PR 488.

Sterling (PR 488, 2026-12-03): "I'm not sure what was going on with the vacuuming. There's probably a better way to
collect the leftover powder that reduces cross-contamination. In particular, using a brush of some kind. That might
warrant a modification of the LPBF system itself."

**Why not the vacuum.** Video 4b's first pass cleared the loose powder with DAL PR 266's vacuum wand (eoat.WAND). A
vacuum shared between runs carries powder from one alloy to the next in its hose, its filter and its cyclone, and
none of that can be seen into or shown to be clean. Brushed into the run's own overflow jar, which the arm swaps for
a clean one in the same visit, every gram of the run's loose powder ends up in the run's own container.

**The brush (ours): a build plate with bristles.** A blank of DAL PR 266's M50 build plate (Ø50.5 x 10 mm 6061, its
rim groove and bayonet spigot unchanged) with a pad of conductive carbon-fibre bristles bonded under it, 12 mm long,
held by an orange ferrule. Because it is a plate, the plate fingers the arm already wears for the plate swap take it
by the same rim groove, with no tool change, and it rides on arm 2's cabinet pad-down in a well of its own, at the
cabinet's far end from the plates (the fingers take it from beyond the cabinet's end, along the MiR's length). One pad per alloy, as PR 318's disposable brush heads (atom_brush.py): it is not
washed, so no bristle that touched one alloy touches the next.

**The trough (ours, a change to the printer).** DAL PR 266's overflow slot is 114 mm long, under the end of the
recoater's 104 mm stroke (floor O-ring x 86.5..113.5, y -57..57, printer frame), so powder brushed toward it outside
the blade's lane would pile against the chamber's right wall. Here the slot runs the floor's whole usable width,
y -90..90, at the same x, and the funnel block under the floor is widened to match, still draining into the same
KF-40 port and the same per-run jar. The blade still pushes its excess into the middle of it, as before.

Frames: the puck's meshes are in the build plate's own frame (its top face at z = 0, as lpbf_low draws the plate on
the piston); the trough's in the printer's frame (the floor's top at z = 0).
"""
from __future__ import annotations

import numpy as np
import pyvista as pv

PAD_H = 12.0                      # bristle length under the puck
PAD_R = 23.5                      # the pad's radius (the plate is 25.25)
PLATE_UNDER = -10.0               # the plate's underside (the bayonet spigot hangs 4 mm below it, inside the pad)
FERRULE = (0.93, 0.48, 0.12)      # the replaceable part reads orange (as PR 318's brush heads)
BRISTLE = (0.17, 0.17, 0.18)      # carbon fibre
BRISTLE_USED = (0.42, 0.42, 0.43)  # dusted with the run's powder
TROUGH_X = (88.0, 113.0)          # the slot's span along x, printer frame (inside the old one's 86.5..113.5)
TROUGH_Y = (-90.0, 90.0)          # ... and along y: the old one spans -57..57
FUNNEL = dict(x=(72.0, 122.0), y=(-96.0, 96.0), z=(-42.0, -20.0))   # widened from x 72..122, y -73..59
DARK = (0.06, 0.06, 0.07)
SS = (0.70, 0.71, 0.73)


def puck_meshes() -> dict:
    """{name: (mesh, colour)}: the bristle pad and its ferrule, under a build plate blank (the plate's own mesh is
    added by the caller), plate frame. The pad's tips are at z = PLATE_UNDER - PAD_H (-22)."""
    z1 = PLATE_UNDER
    z0 = z1 - PAD_H
    pad = pv.Cylinder(center=(0, 0, (z0 + z1) / 2), direction=(0, 0, 1), radius=PAD_R, height=PAD_H,
                      resolution=48).triangulate()
    # tufts round the rim, so the pad reads as bristles rather than a disc
    tufts = []
    for k in range(40):
        a = 2 * np.pi * k / 40
        tufts.append(pv.Cylinder(center=((PAD_R - 0.6) * np.cos(a), (PAD_R - 0.6) * np.sin(a), z0 + 3.0),
                                 direction=(0, 0, 1), radius=1.1, height=6.0, resolution=6).triangulate())
    pad = pad.merge(tufts)
    ferrule = pv.Disc(center=(0, 0, z1 - 3.0), inner=PAD_R - 0.5, outer=PAD_R + 0.8, normal=(0, 0, 1), c_res=48)
    ferrule = ferrule.extrude((0, 0, 3.0), capping=True).triangulate()
    return {"bristles": (pad, BRISTLE), "ferrule": (ferrule, FERRULE)}


def seat_mesh(z_floor: float, z_wall: float, r_in: float = 27.0, r_out: float = 31.0) -> pv.PolyData:
    """The puck's seat on arm 2's rack, in its own frame (centre at the origin): a well the bristle pad stands in, on
    its tips at z_floor, its wall up to z_wall, under the plate's rim, so the plate fingers' lips clear it."""
    ring = pv.Disc(center=(0, 0, z_floor), inner=r_in, outer=r_out, normal=(0, 0, 1), c_res=48)
    ring = ring.extrude((0, 0, z_wall - z_floor), capping=True).triangulate()
    floor = pv.Cylinder(center=(0, 0, z_floor - 1.5), direction=(0, 0, 1), radius=r_in, height=3.0,
                        resolution=48).triangulate()
    return ring.merge(floor)


def trough_meshes() -> dict:
    """{name: (mesh, colour)}, printer frame: the widened slot's dark opening flush with the floor, its two long
    walls down through the 20 mm floor plate, and the widened funnel block under the floor."""
    x0, x1 = TROUGH_X
    y0, y1 = TROUGH_Y
    opening = pv.Box(bounds=(x0, x1, y0, y1, -0.6, 0.02)).triangulate()
    walls = pv.Box(bounds=(x0 - 1.0, x0, y0, y1, -20.0, 0.0)).triangulate().merge(
        pv.Box(bounds=(x1, x1 + 1.0, y0, y1, -20.0, 0.0)).triangulate())
    f = FUNNEL
    fx0, fx1 = f["x"]
    fy0, fy1 = f["y"]
    fz0, fz1 = f["z"]
    # a tapered block: full width at the floor, narrowing toward the KF-40 port (y -73..-19) at its bottom
    top = [(fx0, fy0, fz1), (fx1, fy0, fz1), (fx1, fy1, fz1), (fx0, fy1, fz1)]
    bot = [(fx0, -80.0, fz0), (fx1, -80.0, fz0), (fx1, 10.0, fz0), (fx0, 10.0, fz0)]
    pts = np.array(top + bot, float)
    faces = np.hstack([[4, 0, 1, 2, 3], [4, 4, 7, 6, 5], [4, 0, 4, 5, 1], [4, 1, 5, 6, 2], [4, 2, 6, 7, 3],
                       [4, 3, 7, 4, 0]])
    funnel = pv.PolyData(pts, faces).triangulate()
    return {"opening": (opening, DARK), "walls": (walls, SS), "funnel": (funnel, SS)}
