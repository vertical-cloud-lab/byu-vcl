"""The UR12e on its MiR250, exactly as PR 318's vertical-lab draws it, without lettering.

`MobileArm` wraps PR 318's own `setup_lab.Unit`: the MiR250 and cabinet (`props.mir250`), the three base cameras
(`props.base_camera_parts`: L and R on posts at the cabinet's ends, M on the mast), the UR arm with its Robotiq
2F-85 and wrist camera (`ur_arm`, `robot.Robot`), and the Amerex B570 Class D extinguisher in its 811 bracket on
the cabinet's back, the side away from the arm (`safety.mir_parts`). None of it is redrawn here.

PR 318's code calls the arm `ur10e`: Universal Robots renamed the UR10e to UR12e in 2025, same arm
(vertical-lab/notes/ur12e.md).

Two changes, because these videos carry no text or logos:
  * The extinguisher's label is a mesh of 3-D letters in PR 318 ("INSTRUCTIONS", "COMBUSTIBLE METALS", the
    maker's name, the D in the star). Those letter parts, the maker's diamond and the label's stand-in print
    lines are left out before the parts are merged. The cylinder, valve, hose, bracket, blank label, its black
    header band and the yellow star stay.
  * The arm maker's mark, a shallow relief on every joint cap in the vendor's meshes, is pressed flat, and the
    gripper maker's name, flat glyphs on both faces of its body, is left out (lpbfvid/nologo.py). The caps keep
    their outline, rim and screw notches; the gripper keeps every pin, screw and plate.

MiR frame (PR 318's): origin on the floor at the centre of the 800 x 580 mm footprint, long side along x, the
arm's side +y, the extinguisher on the -y side. Pose = (x, y, heading in degrees about z).
"""
from __future__ import annotations

import math
import pickle

import numpy as np

from . import base
from .base import R, T

import animate as A           # noqa: E402  (PR 318)
import props as P             # noqa: E402
import robot as RB            # noqa: E402
import safety                 # noqa: E402
import setup_lab as SL        # noqa: E402
import ur_arm                 # noqa: E402

LETTERED = ("B570 label print", "B570 logo", "B570 logo white", "B570 label pictos")
MIR_SPEED = 800.0             # mm/s indoors, well under the MiR250's 2.0 m/s; ramps at PR 318's 0.3 m/s^2
TURN_RATE = 60.0              # deg/s at 60 deg/s^2, as PR 318's clips
PARK = np.radians(A.PARK_DEG)


def _mir_meshes_no_text() -> dict:
    """safety.mir_meshes() with the lettered parts left out (same merge by material, same colours)."""
    path = base.CACHE / "classd_mir_no_text.pkl"
    if path.exists():
        cached = pickle.loads(path.read_bytes())
    else:
        by: dict = {}
        for name, (mesh, mat) in safety.mir_parts().items():
            if name in LETTERED:
                continue
            by.setdefault(mat, []).append(mesh)
        cached = {f"class D {mat}": (safety._merge(ms).clean(), safety.colour(mat)) for mat, ms in by.items()}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(cached))
    return {k: (m.copy(), c) for k, (m, c) in cached.items()}


safety.mir_meshes = _mir_meshes_no_text          # props.mir250() asks safety for the unit's meshes

from . import nologo          # noqa: E402

if not getattr(ur_arm.arm_meshes, "_no_logo", False):       # the maker's mark embossed on the joint caps, pressed flat
    ur_arm.arm_meshes = nologo.arm_meshes_no_logo(ur_arm.arm_meshes)
    ur_arm.arm_meshes._no_logo = True
    ur_arm.gripper_meshes = nologo.gripper_meshes_no_logo(ur_arm.gripper_meshes)   # and the name on the gripper's body


class MobileArm:
    def __init__(self, sc, name, pose=(0.0, 0.0, 0.0)):
        self.sc, self.name = sc, name
        self.unit = SL.Unit(sc, name, pose)
        self.rb = self.unit.robot
        self.cab = f"{name}_cab"                  # things riding on the cabinet top are parented to this group

    # ------------------------------------------------------------------ pose
    @property
    def pose(self):
        return tuple(self.unit.pose)

    def set(self, pose):
        self.unit.set(pose)
        if self.rb.held is not None:
            self.rb.set()

    def names(self):
        return self.unit.all_names()

    def show(self, a=1.0):
        for n in self.names():
            self.sc.alpha[n] = a

    def local(self, p):
        """A point in the MiR's frame -> world."""
        return (self.sc.world(self.name) @ np.array([*p, 1.0]))[:3]

    # ------------------------------------------------------------------ driving: pivot, drive, pivot
    def route(self, pts, end_heading=None, reverse_first=False, speed=MIR_SPEED, on_move=None):
        """Drive through world points `pts` [(x, y), ...] from the current pose: turn on the spot to face each leg,
        drive it straight with PR 318's MiR250 ramp (props.ramp_frac), then turn to `end_heading`.
        -> (update(u), seconds). The pose is read when the move starts, so routes can be queued one after another.
        on_move(pose) is called every frame (e.g. to part a strip curtain)."""
        x, y, hd = self.unit.pose
        segs = []
        for i, (px, py) in enumerate(pts):
            dist = math.hypot(px - x, py - y)
            if dist < 1:
                continue
            want = math.degrees(math.atan2(py - y, px - x)) + (180.0 if reverse_first and i == 0 else 0.0)
            turn = (want - hd + 180.0) % 360.0 - 180.0
            if abs(turn) > 0.5:
                segs.append(("turn", (x, y, hd), (x, y, hd + turn), P.ramp_secs(turn, TURN_RATE, 60.0), turn))
                hd += turn
            segs.append(("drive", (x, y, hd), (px, py, hd), P.ramp_secs(dist, speed), dist))
            x, y = px, py
        if end_heading is not None:
            turn = (end_heading - hd + 180.0) % 360.0 - 180.0
            if abs(turn) > 0.5:
                segs.append(("turn", (x, y, hd), (x, y, hd + turn), P.ramp_secs(turn, TURN_RATE, 60.0), turn))
        total = sum(s[3] for s in segs) or 1e-6
        bounds = np.cumsum([0.0] + [s[3] for s in segs])

        def up(v):
            if not segs:
                return
            t = P.unease(v) * total
            for k, (kind, a, b, secs, d) in enumerate(segs):
                if t <= bounds[k + 1] + 1e-9 or k == len(segs) - 1:
                    f = min(1.0, max(0.0, (t - bounds[k]) / max(secs, 1e-9)))
                    g = P.ramp_frac(f, d, speed if kind == "drive" else TURN_RATE, P.MIR_ACCEL if kind == "drive" else 60.0)
                    a_, b_ = np.array(a), np.array(b)
                    self.set(tuple(a_ + (b_ - a_) * g))
                    if on_move is not None:
                        on_move(self.unit.pose)
                    return
        return up, float(total)

    def end_pose(self, pts, end_heading=None, reverse_first=False):
        """Where route(...) will leave the unit."""
        x, y, hd = self.unit.pose
        for i, (px, py) in enumerate(pts):
            if math.hypot(px - x, py - y) < 1:
                continue
            hd = math.degrees(math.atan2(py - y, px - x)) + (180.0 if reverse_first and i == 0 else 0.0)
            x, y = px, py
        return (x, y, hd if end_heading is None else end_heading)


def tool_down(p, spin=90.0):
    """Tool pose: gripper pointing straight down at world point p (PR 318's animate.down)."""
    return A.down(p, spin)


def tool_level(p, toward=(0, 1, 0), spin=0.0):
    """Tool pose: gripper level, pointing along `toward` (PR 318's animate.level)."""
    return A.level(p, toward, spin)
