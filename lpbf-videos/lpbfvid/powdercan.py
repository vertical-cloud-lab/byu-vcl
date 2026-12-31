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
stand-in there, and so here. These are the can's own, so they hold wherever the model hangs it: since PR 318's
refinement of 2026-12-31 the cup hangs 50 mm lower, on the measured KF joint (lpbfvid.atomizer: base at model z 10).

The lift under the container (add_lift) is ours and invented: videos 4a and 4b draw it from here.

video4a ends by setting the rePowder's container down at HANDOFF (on the printer's bench in the enclosure layout,
on the island's top in the old one), lever toward the aisle (yaw HANDOFF_YAW about z); the second half of the cycle
starts with `add_can` at the same spot, and with the two arms where video4a leaves them (A1_END, A2_WAIT).
"""
from __future__ import annotations

import math

import numpy as np

from . import atomizer, base, stage
from .base import R, S, T

import alloy_atomize as AA        # noqa: E402  (PR 318)
import props as P                 # noqa: E402

M = AA.M
BASE_AT = atomizer.CONT_BASE                              # the container's base centre in the rePowder's frame (z 10)
RADIUS = float(M.CONT_R)                                  # 65 mm
HEIGHT = 228.0                                            # base to the top of its valve (model z 10..238)
HANDLE = atomizer.HANDLE_ON_CAN                           # (68, -94, 215): the lever's outer end, can frame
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
# video4a's second cradle on arm 1's cabinet (MiR-local x, y; the first is PR 318's CRADLE_AT): a clean container rides
# in it, valve shut, until the full one is off the rePowder (PR 318 brings the clean one on MiR250 2's cabinet). It
# stands on the arm's mounting plate (x -170..170, 20 mm proud of the cabinet top, props.AMR_TOP), behind the arm's
# base on the side away from the first cradle's lever
CRADLE2 = (90.0, -170.0)
CRADLE2_Z = P.AMR_TOP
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


# the valve's stem, can frame: the lever turns about the can's y axis through it (model.py's boss, PR 318's
# atom_container.LEVER_PIVOT, (CHUTE_X, -94, 275) less the base's z 60 before the cup moved down 50 mm)
STEM = np.array([0.0, -94.0, 215.0])


def lever(shut: float) -> np.ndarray:
    """4x4, can frame: the valve lever's turn. 0 open, as the model draws it during a run (along +x); 1 shut, pulled
    down a quarter turn about the stem (PR 318's atom_container.lever_rot, from DAL's "pull down and move", T2 53:39).
    The lever is a separate actor riding on the can, so it turns on its own: sc.gmat[lever group] = lever(shut)."""
    return R((0, 1, 0), 90.0 * float(shut), tuple(STEM))


def grasp(Tcan: np.ndarray, back: float = 0.0, shut: bool = False, yaw: float = -15.0) -> np.ndarray:
    """4x4 world tool pose on the lever of a can whose frame is `Tcan` (sc.world(group)), level, from the can's -y
    side and `yaw` degrees round from square (negative: from the right; APPROACH's -15 by default); `back` mm drawn
    back along the approach (for the pre-grasp pose). Open (the lever along +x, lever(0)): taken at its outer end,
    fingers closing vertically. Shut (lever(1), pulled down): the bar hangs down the can's front from the stem, so it is
    taken at its lower end, 68 mm under the stem, fingers closing across it level. The can must stand upright."""
    Tcan = np.asarray(Tcan, float)
    h = (lever(1.0) @ np.r_[HANDLE, 1.0])[:3] if shut else HANDLE
    a = np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0.0])
    p = (Tcan @ np.r_[h, 1.0])[:3]
    return P.tcp_frame(p, Tcan[:3, :3] @ a, 0.0 if shut else 90.0) @ T((0.0, 0.0, -float(back)))


# ------------------------------------------------------------------------------------------ the lift (ours, invented)
# A platform on a screw column, on a carriage that rolls out to the front on a pair of floor rails, under the
# container's spot (video4a_powder.py's NOTES say why it is there and that nothing documents one). Its sizes keep it left
# of Audrey's keep-out, 65.97 mm right of the cone's axis (lpbfvid.atomizer.KEEP_OUT): the carriage 116 mm wide, the
# rails 40-56 mm either side of the axis, the platform 60 mm in radius under the 65 mm container. Before 2026-12-31 the
# carriage was 190 mm wide, the rails at 52-68 and the platform 70 mm, which reached 29, 2 and 4 mm into it.
LIFT_R = 60.0                     # the platform's radius
LIFT_OUT = 235.0                  # how far the carriage rolls out to the front, clear of the chamber
LIFT_HALF_W = 58.0                # the carriage's half-width (x)
LIFT_RAILS = (40.0, 56.0)         # each rail's inner and outer edge, from the axis


def add_lift(sc, parent, cb, z_top=None):
    """The lift, home under the container's spot: its carriage and rails on the floor under world point `cb` (the
    container's base centre as it hangs, lpbfvid.atomizer.Atomizer.container_base()), its platform's top at world z
    `z_top` (default: 1 mm under the container's base). Groups "v4a:lift" (the carriage, rolling out along -y),
    "v4a:rails", "v4a:lift col" and "v4a:lift top". Returns lift(z_top, out=0.0), which raises or lowers the platform's
    top to world z `z_top` (the column grows with it) and rolls the carriage `out` mm to the front."""
    import pyvista as pv
    w, (r0, r1) = LIFT_HALF_W, LIFT_RAILS
    plate = pv.Box(bounds=(-w, w, -95, 95, 3.0, 13.0)).triangulate()
    rails = pv.Box(bounds=(-r1, -r0, -LIFT_OUT - 110, 110, 0.0, 2.0)).triangulate().merge(
        pv.Box(bounds=(r0, r1, -LIFT_OUT - 110, 110, 0.0, 2.0)).triangulate())
    column = pv.Cylinder(center=(0, 0, 0.5), direction=(0, 0, 1), radius=16.0, height=1.0, resolution=24).triangulate()
    platform = pv.Cylinder(center=(0, 0, -6.0), direction=(0, 0, 1), radius=LIFT_R, height=12.0,
                           resolution=48).triangulate()
    sc.add("v4a/lift rails", rails, (0.55, 0.57, 0.60), "v4a:rails", specular=0.4)
    sc.add("v4a/lift plate", plate, (0.30, 0.32, 0.36), "v4a:lift", specular=0.3)
    sc.add("v4a/lift column", column, (0.62, 0.64, 0.68), "v4a:lift col", specular=0.5)
    sc.add("v4a/lift platform", platform, (0.30, 0.32, 0.36), "v4a:lift top", specular=0.3)
    sc.parent["v4a:lift"] = sc.parent["v4a:rails"] = parent
    x, y = float(cb[0]), float(cb[1])
    sc.gmat["v4a:lift"] = sc.gmat["v4a:rails"] = T((x, y, 0.0))
    sc.parent["v4a:lift col"] = sc.parent["v4a:lift top"] = "v4a:lift"

    def lift(z, out=0.0):
        sc.gmat["v4a:lift"] = T((x, y - out, 0.0))
        sc.gmat["v4a:lift top"] = T((0, 0, z))
        sc.gmat["v4a:lift col"] = T((0, 0, 13.0)) @ S((1.0, 1.0, max(z - 25.0, 1.0)))
    lift(float(cb[2]) - 1.0 if z_top is None else z_top)
    return lift
