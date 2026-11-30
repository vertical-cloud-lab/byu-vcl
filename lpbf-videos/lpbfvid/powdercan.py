"""The container the atomized powder leaves the rePowder in, as a free-standing can.

It is PR 318's own part: the `container` and `container_handle` meshes of `vertical-lab/repowder/model.py`
(a 130 mm steel pot, 228 mm tall with its own valve on top, and the valve's red lever at the front), the one
`alloy_atomize.movie` section 5 takes off the machine by that lever. Nothing is redrawn.

    can = powdercan.add_can(sc, "can")           # base centre at the group's origin, the lever toward the group's -y
    sc.gmat["can"] = T((x, y, z)) @ R((0, 0, 1), yaw)
    Tw = powdercan.grasp(sc.world("can"))        # world tool pose on the lever: PR 318's own grasp
    rb.grip_to(can["open"]) ... rb.line_to(Tw) ... rb.grip_to(can["grip"]); rb.grasp("can")

The can's frame: millimetres, z up, origin at the centre of its base; the lever's bar runs along +x at
y = -94, z = 215, and is taken at its outer end (68, -94, 215), level, from the -y side and 15 degrees from the
right, fingers closing vertically. PR 318 notes that the lever is the valve's handle, not a lifting point: a
stand-in there, and so here.

video4a ends by setting the rePowder's container down at HANDOFF (on the printer's bench in the enclosure layout,
on the island's top in the old one), lever toward the aisle (yaw HANDOFF_YAW about z); the second half of the cycle
starts with `add_can` at the same spot, and with the two arms where video4a leaves them (A1_END, A2_WAIT).
"""
from __future__ import annotations

import math

import numpy as np

from . import base, stage
from .base import R, T

import alloy_atomize as AA        # noqa: E402  (PR 318)
import props as P                 # noqa: E402

M = AA.M
BASE_AT = np.array([M.CHUTE_X, 0.0, M.CONT_Z[0]])        # the container's base centre in the rePowder's frame
RADIUS = float(M.CONT_R)                                  # 65 mm
HEIGHT = 228.0                                            # base to the top of its valve (model z 60..288)
HANDLE = np.array([356.0, -94.0, 275.0]) - BASE_AT        # (68, -94, 215): the lever's outer end, can frame
APPROACH = np.array([math.sin(math.radians(-15.0)), math.cos(math.radians(-15.0)), 0.0])   # the tool's z, can frame
GRIP = AA.GRIP_HANDLE                                     # 2F-85 closure on the 12 mm bar
OPEN = AA.GRIP_CUP                                        # opened only this far near the machine (PR 318)
# where the first half of the cycle leaves the can and the second half finds it, and where it leaves the two arms.
if stage.LAYOUT == "enclosure":
    # on the printer's bench, at its free right-hand end beside the rack module (the printer covers world x 600..2600,
    # the bench 250..2950), toward the back so the front of that end stays free for the fill dock; lever toward the
    # aisle (+y), so an arm standing there can take it
    HANDOFF = np.array([2790.0, -2800.0, stage.BENCH["h"]])
    # arm 1's stop in front of the prep table (outside the enclosure, its front to the room since it was turned
    # round): the MiR parallel to the table, arm side (+y) toward it. video4a owns this value; video4b reads it.
    # x 2240 keeps the arm where it stood relative to the rig and rack before the table was turned (the whole
    # arrangement turned 180 deg); y -4940 is as near the table as the closet's wall allows (72 mm behind the unit)
    DOSER_STOP = (2240.0, -4940.0, 0.0)
    # where video4a leaves arm 1 (inside the enclosure, on the open floor right of the bench, arm folded) and where
    # arm 2 is all through video4a (on its charger outside). video4a owns these; video4b starts from them.
    # (x 3402 is the lane centred in the page-bottom doorway, so 4b can back arm 1 straight out through it)
    A1_END = (3402.0, -2000.0, 90.0)
    A2_WAIT = tuple(stage.PARK[1])
else:
    # on the island's top, at its free end beside the printer's rack; the lever toward the enclosure (+y)
    HANDOFF = np.array([stage.ISLAND["x"] + 1150.0, stage.ISLAND_EDGE_Y - 150.0, stage.ISLAND["h"]])
    DOSER_STOP = (2180.0, -1640.0, 180.0)
    A1_END = (float(HANDOFF[0]), stage.ISLAND_EDGE_Y + 634.0 + 900.0, 270.0)
    A2_WAIT = tuple(stage.PRINTER_DOCK)
HANDOFF_YAW = 180.0
HANDOFF_AT = T(HANDOFF) @ R((0, 0, 1), HANDOFF_YAW)       # 4x4 world: the can's frame at the hand-off


def meshes() -> dict:
    """{"container": (PolyData, rgb), "handle": (PolyData, rgb)} in the can's frame."""
    ms = M.meshes()
    out = {}
    for key, name in (("container", "container"), ("handle", "container_handle")):
        m = ms[name]
        out[key] = (m["whole"].translate(tuple(-BASE_AT), inplace=False), tuple(m["color"]))
    return out


def add_can(sc, group: str, powder: float = 1.0, parent: str | None = None) -> dict:
    """Add the can to Scene `sc` in `group`, base centre at the group's origin. `powder` 0..1 is how full the heap
    inside is drawn (PR 318's own heap meshes; the can is steel, so it only shows if the can is opened or cut).
    Returns its dimensions and how to take it: radius, height, grasp_z (the lever's height), handle (grasp point,
    can frame), approach (the tool's z, can frame), grip / open (2F-85 closures), names (actor names)."""
    names = []
    for key, (mesh, col) in meshes().items():
        n = f"{group}/{key}"
        sc.add(n, mesh, col, group, specular=0.5 if key == "container" else 0.3)
        names.append(n)
    if powder > 0:
        v = M.variant_meshes()
        levels = v["powder_levels"]
        i = int(round(min(max(powder, 0.0), 1.0) * (len(levels) - 1)))
        import charge as C
        n = f"{group}/powder"
        sc.add(n, v["powder"][i].translate(tuple(-BASE_AT), inplace=False), C.POWDERS["Al"][0], group, specular=0.05,
               ambient=0.3)
        names.append(n)
    sc.gmat.setdefault(group, np.eye(4))
    if parent is not None:
        sc.parent[group] = parent
    return dict(radius=RADIUS, height=HEIGHT, grasp_z=float(HANDLE[2]), handle=tuple(HANDLE), approach=tuple(APPROACH),
                grip=GRIP, open=OPEN, names=names, group=group)


def grasp(Tcan: np.ndarray, back: float = 0.0) -> np.ndarray:
    """4x4 world tool pose on the lever of a can whose frame is `Tcan` (sc.world(group)); `back` mm drawn back along
    the approach (for the pre-grasp pose). The can must stand upright."""
    Tcan = np.asarray(Tcan, float)
    p = (Tcan @ np.r_[HANDLE, 1.0])[:3]
    a = Tcan[:3, :3] @ APPROACH
    return P.tcp_frame(p, a, 90.0) @ T((0.0, 0.0, -float(back)))
