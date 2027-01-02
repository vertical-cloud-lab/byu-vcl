"""DAL PR 647's twist-collar collection cup in the rePowder model's frame, for the container clip (#303, PR #318).

Sterling on PR #318 (2026-12-24): "Update the atomizer automation plan and the container animation to use the new
twist-lock collection cup ... Use the real CAD from PR 647". The meshes in repowder/twist_cup/ are PR 647's own
(digital-alloy-lab PR 647, commit d5fabf4, atomizer-collection-cup/robot/out/cad/*.stl, written by its cad_r.py) and
DAL's cone (atomizer-collection-cup/cad/out/machine_cone_section.step, its solids 0-3: the KF-50 flange and neck, the
side port, the cone's shell and its water jacket, tessellated by ``python3 twist_cup.py cone <step>``).
repowder/twist_cup/README.md lists every file with its sha256. They are read as data: none of PR 647's code runs
here. The numbers below (the slots' helix, the fingertips, the cycle's offsets) are copied from PR 647's params_r.py
and cad_r.py.

PR 647's frame: z = 0 at the KF joint's mid-plane (the floor at -238), x to the operator's right, y away from the
operator, the cone's axis at x = y = 0. It is the model's frame moved by OFF = (CHUTE_X, 0, 238): PR 647's base rails
(x -388 and +326, their fronts at y -150, 110-175 mm over the floor) and the chamber's front (y -120) are the model's.

The cup (PR 647's README): an adapter on the cone's KF-50 flange with an 80.0 H8 socket, a captive FKM O-ring and
three pins; a steel pot (2.84 kg empty) with an 80.0 f7 spigot; a bronze collar on the pot that locks it by turning
45 deg counterclockwise seen from above (its helical slots draw the pot up 7 mm over 40 deg, then a 2 deg dwell and a
1 mm drop into a notch); a lid with the same socket, O-ring and pins, hung by its flange in a fork on the robot's
cart; a rest stand for the clean pot; and fingertips for the 2F-85 that hold the pot under the collar, their ribs in
two of its eight notches. The cycle: the tool comes in open and 4.5 mm low, touches off upward until its ribs are in
the notches, closes, turns the collar back 45 deg (the pot follows the helix 6 mm down), drops to 18.5 mm below
seated and slides out to y -260; it is carried to the fork, pushed up into the lid, and the collar is turned 45 deg
to lock the lid on. Refit is the same path backward.

    python3 twist_cup.py check        # the meshes' bounds and volumes, the helix, the fingertips on the 2F-85
"""
from __future__ import annotations

import functools
import math
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ur_arm                           # noqa: E402
from scene import T, R                  # noqa: E402

DIR = HERE / "repowder" / "twist_cup"
SOURCE = ("digital-alloy-lab PR 647 (https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647), commit "
          "d5fabf4, atomizer-collection-cup/robot/out/cad/")
OFF = np.array([288.0, 0.0, 238.0])     # PR 647's frame -> the model's (CHUTE_X, 0, the floor at -238)

# ---- PR 647's numbers (params_r.py, cad_r.py)
TWIST = 45.0                            # home (each slot's mouth over its pin) to locked, deg; counterclockwise from above
DWELL = 2.0                             # deg of dwell at the top of the helix
LIFT = 7.0                              # the helix draws the pot up this far over its 40 deg
DIP = 1.0                               # then the collar drops this far onto the pins, into the notch
PIN_D, ENTRY = 6.0, 2.0                 # the pins; the slot's straight entry before the helix
NOTCH_WALL = 20.0                       # deg, the notch's wall
R_SLOT = 53.0                           # the slots' mean radius ((101 + 111) / 4)
PIN_ANGLES = (90.0, 210.0, 330.0)       # the adapter's and the lid's three pins, deg from +x (90: straight back)
NOTCH0 = -22.5                          # the collar's eight notches at -22.5 + 45 k deg, at home
GAP_CLOSED, GAP_OPEN = 79.0, 85.0       # the fingertips work at the top of the 2F-85's stroke
ENGAGE = 4.5                            # the tool comes in this far low, touches off up into the notches; lets go the same
ZC = (-77.0 + -122.0) / 2               # the gripper's mid-plane: halfway between the collar's bottom face and the
#                                         fingertips' bottom (cad_r.GRIP zc)
DROP = 18.5                             # below seated, before the pot slides out (clear of the socket by 3 mm)
PULL_OUT_Y = -260.0                     # and out toward the operator to here (85 mm clear of the chamber's front)
TOOL_IN = 110.0                         # the tool comes in along its own axis from this far back
SEATED_HANG = 0.25                      # vented, the pot hangs on the pins: the collar's pocket rests on them (PR 647's
#                                         CAD leaves the 0.2 mm slot clearance above the pin; ours, 0.05 mm of contact)
POT_BOTTOM = -212.0                     # the pot's bottom, seated (210 mm under the KF face at -2)
RIM = -43.0                             # the spigot's top, seated
BORE_R = 72.9 / 2
POWDER_TOP = RIM - 84.0                 # the top of an 816 g pile sits 84 mm under the rim (PR 647, reactive powder)
LID_VALVE = dict(d=20.0, h=40.0, z0=-19.0)   # the check valve's envelope on the lid's boss (params_r.LID, R11)
MASS = dict(pot_empty=2.84, adapter=0.71)    # kg, PR 647's README ("with the puck, liner, collar and ring")
TORQUE = dict(lock_greased=2.5, lock_dry=6.6, unlock_greased=3.7, unlock_dry=8.9, limit=9.0)   # N m

STEEL = (0.74, 0.75, 0.78)
STEEL_DK = (0.42, 0.43, 0.46)
BRONZE = (0.80, 0.58, 0.30)
ALU = (0.82, 0.83, 0.86)
FKM = (0.12, 0.12, 0.12)
POWDER = (0.45, 0.44, 0.42)
CONE_C = (0.62, 0.64, 0.68)


# ------------------------------------------------------------------------------------------------ the meshes
@functools.lru_cache(maxsize=None)
def mesh(name: str) -> pv.PolyData:
    """One of repowder/twist_cup/<name>.stl, in PR 647's frame (as its cad_r.py placed it: the pot seated, the
    collar at home, the lid where the adapter is, the fingertip the +x one at a 79 mm gap, the rest stand's frame
    with the pot's bottom at z = 0)."""
    return pv.read(str(DIR / f"{name}.stl")).clean().triangulate()


def mirror_x(m: pv.PolyData) -> pv.PolyData:
    out = m.copy()
    out.points[:, 0] *= -1.0
    out.flip_faces(inplace=True)
    return out


def powder_mesh(top: float = POWDER_TOP) -> pv.PolyData:
    """The collected powder in the pot, seated frame (drawn: a level pile in the 72.9 bore, 1.5 mm in from it for
    the liner, from the end cap's 8 mm up)."""
    z0 = POT_BOTTOM + 8.0
    return pv.Cylinder(center=(0, 0, (z0 + top) / 2), direction=(0, 0, 1), radius=BORE_R - 1.5, height=top - z0,
                       resolution=48).triangulate()


def lid_valve_mesh() -> pv.PolyData:
    v = LID_VALVE
    return pv.Cylinder(center=(0, 0, v["z0"] + v["h"] / 2), direction=(0, 0, 1), radius=v["d"] / 2, height=v["h"],
                       resolution=24).triangulate()


# ------------------------------------------------------------------------------------------------ the helix
def slot_angles() -> tuple[float, float, float]:
    """The helix's end, the dwell's end and the pocket, deg turned from the slot's mouth (cad_r.slot_angles)."""
    d_notch = math.degrees((DIP / math.tan(math.radians(NOTCH_WALL))) / R_SLOT)
    a_pocket = TWIST
    a_dwell = a_pocket - d_notch
    return a_dwell - DWELL, a_dwell, a_pocket


def pot_dz(phi: float) -> float:
    """The pot's height above seated (mm) with the collar turned phi deg from home, the pins in the slots
    (cad_r.pot_dz): -6 at home, +1 on the dwell, 0 locked."""
    a_h, a_d, a_p = slot_angles()
    d0 = PIN_D / 2 + ENTRY
    d1 = d0 + LIFT
    ds = d1 - DIP
    if phi <= a_h:
        d = d0 + (d1 - d0) * phi / a_h
    elif phi <= a_d:
        d = d1
    else:
        d = d1 - (d1 - ds) * (phi - a_d) / (a_p - a_d)
    return d - ds


# --------------------------------------------------------------------------------------- the 2F-85 and its tips
def stock_gap(close: float) -> float:
    """The gap between the 2F-85's own pad faces at a closure (0 open, 85 mm)."""
    G = ur_arm.gripper_fk(close)
    xl = (G["left_finger_tip"] @ np.array([-ur_arm._PAD[0], 0, ur_arm._PAD[1], 1.0]))[0]
    xr = (G["right_finger_tip"] @ np.array([ur_arm._PAD[0], 0, ur_arm._PAD[1], 1.0]))[0]
    return float(xl - xr)


@functools.lru_cache(maxsize=None)
def close_for(gap: float) -> float:
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if stock_gap(mid) > gap:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


C_CLOSED = close_for(GAP_CLOSED)
C_OPEN = 0.0                            # 85 mm: the 2F-85 fully open
FINGER_END = 51.0                       # the 2F-85's fingertip ends this far along its own z (ur_arm's mesh)
AXIS_PAST_END = 40.0                    # PR 647's envelope: the fingers end at y -40, the pot's axis at y 0


def z_axis_tool0() -> float:
    """How far along tool0's z the pot's axis is when the fingertips hold it at the 79 mm gap."""
    G = ur_arm.gripper_fk(C_CLOSED)
    return float(G["left_finger_tip"][2, 3] + FINGER_END + AXIS_PAST_END)


Z_AX = z_axis_tool0()
# PR 647's tool frame (closing along x, approaching along +y, z up) -> tool0's (x, approach z): y -> z, z -> -y
RM = np.array([[1.0, 0, 0, 0], [0, 0, -1.0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]])


def tool0_from_pr647() -> np.ndarray:
    """PR 647's tool frame (the pot's axis at the origin, seated heights) -> tool0's, at the 79 mm gap."""
    return T((0.0, 0.0, Z_AX)) @ RM @ T((0.0, 0.0, -ZC))


POCKET_CLEAR = 0.5                      # mm round the stock fingertip's end in the pocket (ours)


@functools.lru_cache(maxsize=None)
def fingertip_meshes(pocket: bool = True) -> dict[str, pv.PolyData]:
    """PR 647's two fingertips, each in its 2F-85 fingertip's own frame (ur_arm.gripper_fk): the +x one on the
    left finger (ur_arm's left knuckle is at +x), the -x one, its mirror, on the right. Placed at the 79 mm gap, so
    their pad faces lie on the 2F-85's own pad faces.

    In PR 647 they replace the stock fingertips, so the last 5 mm of a stock fingertip lies inside one. The clip has the
    arm slip them on over the stock ones from a stand instead (ours), so with `pocket` that end is cut out of each,
    POCKET_CLEAR all round: a pocket the stock fingertip enters along the approach. The quick-change's latch isn't
    designed."""
    G = ur_arm.gripper_fk(C_CLOSED)
    M = tool0_from_pr647()
    stock = ur_arm.gripper_meshes()
    out = {}
    for tip, m in (("left_finger_tip", mesh("fingertip")), ("right_finger_tip", mirror_x(mesh("fingertip")))):
        m = m.transform(np.linalg.inv(G[tip]) @ M, inplace=False)
        if pocket:
            import manifold3d as m3
            body = stock[tip][0][0]                          # the stock fingertip's body, in the same frame
            x0, x1, y0, y1, _, z1 = body.bounds
            mb = m.bounds
            c = POCKET_CLEAR
            box = m3.Manifold.cube((x1 - x0 + 2 * c, y1 - y0 + 2 * c, z1 + c - (mb[4] - 1.0))).translate(
                (x0 - c, y0 - c, mb[4] - 1.0))
            tri = m.triangulate()
            f = np.asarray(tri.faces).reshape(-1, 4)[:, 1:]
            solid = m3.Manifold(m3.Mesh(vert_properties=np.asarray(tri.points, np.float32),
                                        tri_verts=np.asarray(f, np.uint32)))
            cut = (solid - box).to_mesh()
            v, t = np.asarray(cut.vert_properties)[:, :3], np.asarray(cut.tri_verts)
            m = pv.PolyData(v.astype(float), np.c_[np.full(len(t), 3), t].ravel())
        out[tip] = m
    return out


def grasp_frame(S: np.ndarray, psi: float, dy: float = 0.0, dz: float = 0.0, back: float = 0.0,
                low: float = 0.0) -> np.ndarray:
    """The cup's grasp frame in the world: origin on the pot's axis at the gripper's mid-plane, x the closing
    direction, y down, z the approach (horizontal). S is the socket's frame (PR 647's: z up, its origin at the KF
    joint's mid-plane, or the same place on the lid), the pot at (dy, dz) from seated; psi the tool's yaw (deg from
    +y, counterclockwise from above: PR 647's twist - 22.5); `back` mm back along the approach, `low` mm low."""
    a = math.radians(psi)
    base = np.eye(4)
    base[:3, 0] = (math.cos(a), math.sin(a), 0.0)
    base[:3, 1] = (0.0, 0.0, -1.0)
    base[:3, 2] = (-math.sin(a), math.cos(a), 0.0)
    return S @ T((0.0, dy, ZC + dz - low)) @ base @ T((0.0, 0.0, -back))


def tcp_for(C: np.ndarray) -> np.ndarray:
    """The TCP pose (ur_arm.TCP_MM along tool0's z) that puts the fingertips on the cup's grasp frame C."""
    return C @ T((0.0, 0.0, ur_arm.TCP_MM - Z_AX))


def psi_for_twist(phi: float) -> float:
    """The tool's yaw while it turns the collar, phi deg from home (cad_r.path_states: yaw = twist - 22.5)."""
    return phi + NOTCH0


def collar_rot(phi: float) -> np.ndarray:
    """The collar turned phi deg from home about the pot's axis (PR 647's frame)."""
    return R((0, 0, 1), phi)


# ------------------------------------------------------------------------------------------------ the cone
def write_cone(step: str, out: Path = DIR / "machine_cone.stl") -> None:
    """DAL's cone section (machine_cone_section.step) -> machine_cone.stl: solids 0-3 (flange and neck, side port,
    shell, water jacket). Solid 4, the chamber's floor plate, and 5-10, brackets and fittings, are left out."""
    import cadquery as cq
    solids = cq.importers.importStep(step).solids().vals()
    cq.exporters.export(cq.Workplane().add([solids[i] for i in (0, 1, 2, 3)]), str(out), tolerance=0.08,
                        angularTolerance=0.15)


def check() -> None:
    for f in sorted(DIR.glob("*.stl")):
        m = mesh(f.stem)
        b = np.round(m.bounds, 1)
        print(f"{f.stem:18s} {m.n_cells:6d} tris  x {b[0]}..{b[1]}  y {b[2]}..{b[3]}  z {b[4]}..{b[5]}")
    print("slot angles", [round(a, 2) for a in slot_angles()],
          "pot_dz", {p: round(pot_dz(p), 2) for p in (0, 20, 40.03, 41, 42.03, 43.5, 45)})
    print(f"79 mm closure {C_CLOSED:.3f}; stock gap open {stock_gap(0):.1f}; Z_AX {Z_AX:.1f}; TCP_MM {ur_arm.TCP_MM}")
    for tip, m in fingertip_meshes().items():
        G = ur_arm.gripper_fk(C_CLOSED)
        w = m.transform(G[tip], inplace=False)
        print(tip, "in tool0 at 79 mm:", np.round(w.bounds, 1))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "cone":
        write_cone(sys.argv[2])
    else:
        check()
