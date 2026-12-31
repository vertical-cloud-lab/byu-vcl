"""digital-alloy-lab PR 647's catalog-cup clip, redone to the real-path rule (byu-vcl issue 610): the fixed UR10e takes
the full pot out from under the cone and sets it in the stand, with the arm and gripper from the makers' CAD, along
the planned path, checked for collisions and reach before anything is rendered.

The original (YouTube cgjIHmbLaeo, DAL PR 647 at 2698066) drew the arm as capsules on UR's DH frames and the 2F-85 as
an envelope of cylinders and boxes, and two of its moves in this stretch were cross-fades marked "NOT WORKED OUT
YET" (the arm changes configuration between the lever and the pot, and again between the lift and the carry). Here:

* **The arm** is the UR10e from Universal Robots' ROS 2 description and **the gripper** the Robotiq 2F-85 from
  PickNik's ros2_robotiq_gripper (both BSD-3-Clause), through byu-vcl's ``vertical-lab/ur_arm.py`` at 0f56c89,
  which fetches the meshes at pinned commits and checks their sha256. UR's URDF chain matches DAL's DH kinematics to
  under 0.0001 mm (and 1e-15 in rotation) on all 55 of DAL's solved poses, so DAL's joint angles mean the same thing here.
* **The machine, the cup, the clamp, the support, the pedestal and the stand** are DAL's own models
  (``atomizer-collection-cup/robot/catalog/video/scene_v.py`` and the CAD it tessellates, at 2698066).
* **The path** is DAL's planned tool path (``robot/catalog/clamp_ur.py``'s frames, ``out/clamp_ur_path.json``):
  reach in, grip, slide 160 mm, lift 100 mm, carry out, up, round the base and down into the stand's nest. Every
  video frame is an IK solution for the real tool on that path. DAL's path put the fingertips 200 mm from the
  flange; the real 2F-85 on its UR coupling, behind DAL's 30 mm tool changer, has its pad center 174.6 mm out at the
  tube's 76.2 mm, so the joint angles are re-solved for the real tool (DAL's own would leave the pads 25 mm short).
* **The first configuration change** (lever to pot) is a joint move: the straight joint line if it is collision-free,
  otherwise RRT-Connect in joint space (every edge checked at 1 degree steps), shortcut. **The second** (lift to
  carry, holding the open pot) is not needed: the carry is solved on the lift's own branch, frame to frame, and
  checked like the rest.
* **Checks, on every frame, before rendering** (FCL on the drawn meshes): the arm against itself; the arm, changer,
  gripper and wrist camera against everything else; the held pot against everything but what it rests on; joint
  limits (UR: +-360 deg, the elbow +-180 deg as UR's ROS description has it); reach (IK must solve); the pot's tilt
  (it is open at the top, full of powder). The problems found are written to ``out/checks.json`` and ``checks.md``.

Approximate, and labeled so on screen: the tool changer (DAL's 30 mm "WINGMAN class", drawn as a 63 mm disc), the
D405's bracket (``ur_arm``'s layout), the clamp's lever, latch and hinge sizes (DAL's estimates; the makers don't
publish them), the stand's nests (drawn for DAL's video), and the room's schematic boxes.

**The measured atomizer (2026-12-31).** The machine round the cone is now byu-vcl's refined rePowder model
(``vertical-lab/repowder/model.py`` at ``REPOWDER_SHA``, the one line to change for a newer version), built from
Audrey Christiansen's Dec 29-30 readings, with the room (the 400 mm walkway line, the mat) and three zones: Audrey's
stay-out zone right of the couplings, the handles' sweep and the cone's swing-out circle. ``REDO_MACHINE=dal`` brings
back DAL's older machine for comparison. The arm's base is one setting, ``BASE_MARK_A`` (or ``REDO_BASE=x,y,z``), in
Mark A's frame. **The clip's path was planned from DAL's base, 1050 mm in front of Mark A, which is ruled out:** nothing
fixed may stand more than 400 mm in front (Audrey, F1). ``recheck`` checks the existing path (``out/plan.npz``) against
whichever machine is set, without planning again.

    python redo.py fetch                       # DAL at 2698066 (sparse), ur_arm.py at 0f56c89, rePowder at REPOWDER_SHA
    python redo.py plan                        # -> out/plan.npz, out/checks.json, out/checks.md
    python redo.py recheck                     # the existing plan against the machine set -> out/recheck_<machine>.json
    xvfb-run -a python redo.py stills          # before and after images -> out/recheck_*.png
    xvfb-run -a python redo.py render [a:b]    # PNG frames -> /tmp/redo_frames
    python redo.py encode                      # -> out/catalog_cup_ur10e_real.mp4, out/contact_sheet.png
    python redo.py upload                      # unlisted, with the problems in the description
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CACHE = HERE / ".cache"
FRAMES = Path(os.environ.get("REDO_FRAMES", "/tmp/redo_frames"))

DAL_SHA = "26980662d55a4c7c794f384936fc301b4589c432"          # digital-alloy-lab PR 647's head, 2026-12-29
BYU_SHA = "0f56c8944e328acdd63046c8fb85291b8838a203"          # byu-vcl PR 318's head (vertical-lab/ur_arm.py)
UR_ARM_SHA256 = "49a459eec93703c936e9fe58edda53489abc9325a558629a45cf2f91f6050abe"
DAL = Path(os.environ.get("DAL_DIR", CACHE / "dal")) / "atomizer-collection-cup"
ORIGINAL = "cgjIHmbLaeo"

# The measured atomizer: byu-vcl PR 318's rePowder model. Pinned here only, so a newer version is a one-line change.
REPOWDER_SHA = "e80a9256e319b5fd753796754903086a032157b9"     # 2026-12-31: refined with Audrey's Dec 29 readings
REPOWDER = CACHE / "repowder" / REPOWDER_SHA
# Known errors in the model at REPOWDER_SHA, put right here until the model has them (each is skipped once it does):
REPOWDER_FIXES = {
    # Audrey, Dec 30: the 166 mm is to the hose's near side, so the loop's far leg spans 166-184 (center 175)
    "couplings.loop_far_r": 175.0,
}
MACHINE = os.environ.get("REDO_MACHINE", "repowder")          # "dal": DAL's older machine at DAL_SHA, for comparison
# The arm's base (the UR10e's base frame), mm in Mark A's frame: x to the operator's right, y back into the machine,
# z up from the concrete. DAL's planned base, 450 left and 1050 in front, is RULED OUT: nothing fixed may stand more
# than 400 mm in front of Mark A (the walkway; Audrey, F1, Dec 29). It stays here only because the clip's path was
# planned from it. The 406 (not DAL's 400) keeps that path where it was on the cup: the measured KF face is 246 mm up,
# not DAL's 240. The new base waits on a floor measurement (F1); set it here, or REDO_BASE=x,y,z, then plan again.
BASE_MARK_A = (-450.0, -1050.0, 406.0)
if os.environ.get("REDO_BASE"):
    BASE_MARK_A = tuple(float(v) for v in os.environ["REDO_BASE"].split(","))
WALKWAY_Y = -400.0                    # Mark A: nothing fixed in front of this (Audrey, F1)
# Audrey's stay-out zone (Dec 30): everything right of the couplings, from their closest edge (65.97 mm right of the
# axis, on the 0 deg line) down to the floor. The readings give its left edge and its bottom; the rest is this script's
# reading of "everything": out to the right wall, from the walkway line back to the cabinet's front, up to the
# chamber's underside. (x0, x1, y0, y1, z0, z1), Mark A.
STAY_OUT_RIGHT = (65.97, 1730.0, WALKWAY_Y, 148.0, 0.0, 425.0)

FPS = 30
CHANGER_H, CHANGER_R = 30.0, 31.5     # DAL params_r.CHANGER (30 mm); ISO 9409-1-50-4-M6 flange, 63 mm across
GAP_OPEN, GAP_LEVER, GAP_POT = 85.0, 10.0, 76.2   # mm between the pads: open; round the lever's tip; on the 3 in tube
TILT_MAX = 5.0                        # deg: the open pot's axis from vertical, anywhere on the path
STEP_DEG = 1.0                        # joint-move edges are checked at this step
OPOT = "pot"
LEAF = "support: alarm thermocouple's leaf (spring steel)"   # DAL draws it in one pose, pressed by the pot
PLATE_OK = ("support: slide plate (UHMW)", "support: post with V stop (6061)",     # the pot slides on these
            "support: alarm thermocouple's leaf (spring steel)", "clamp fixed half and bracket")
NEST_OK = ("stand 1", "stand 2", "stand 3", "stand 4", "stand 0")                 # and lands in these


# ------------------------------------------------------------------------------------------------ sources
def fetch():
    CACHE.mkdir(exist_ok=True)
    byu = CACHE / "byu"
    byu.mkdir(exist_ok=True)
    f = byu / "ur_arm.py"
    if not f.exists():
        url = f"https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/{BYU_SHA}/vertical-lab/ur_arm.py"
        f.write_bytes(urllib.request.urlopen(url, timeout=60).read())
    got = hashlib.sha256(f.read_bytes()).hexdigest()
    if got != UR_ARM_SHA256:
        raise SystemExit(f"ur_arm.py sha256 {got} != {UR_ARM_SHA256}")
    dal = CACHE / "dal"
    if os.environ.get("DAL_DIR"):
        print("DAL_DIR set: using", DAL)
    elif not (dal / ".git").exists():
        run = lambda *a: subprocess.run(a, check=True, cwd=dal if dal.exists() else None)   # noqa: E731
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout",
                        "https://github.com/vertical-cloud-lab/digital-alloy-lab.git", str(dal)], check=True)
        run("git", "sparse-checkout", "set", "--no-cone", "/atomizer-collection-cup/",
            "!/atomizer-collection-cup/edison/", "!/atomizer-collection-cup/analysis/out/thermal/")
        run("git", "checkout", "-q", DAL_SHA)
    REPOWDER.mkdir(parents=True, exist_ok=True)
    for fn in ("model.py", "dims.json"):         # the live model, so a dimension can be put right (REPOWDER_FIXES)
        p = REPOWDER / fn
        if not p.exists():
            url = f"https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/{REPOWDER_SHA}/vertical-lab/repowder/{fn}"
            p.write_bytes(urllib.request.urlopen(url, timeout=60).read())
    print("sources ready:", f, dal, REPOWDER)


def _paths():
    for p in (CACHE / "byu", DAL, DAL / "cad", DAL / "robot", DAL / "robot" / "catalog",
              DAL / "robot" / "catalog" / "video"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))


def mods():
    _paths()
    import ur_arm
    import scene_v as S
    import storyboard_v as SB
    import clamp_ur as CU
    return ur_arm, S, SB, CU


# ------------------------------------------------------------------------------------------------ geometry
def Tr(x, y, z):
    T = np.eye(4)
    T[:3, 3] = (x, y, z)
    return T


def tcp_real(ua, gap):
    """Flange to the pads' center (mm) for the real stack: DAL's changer, then the 2F-85 on its UR coupling."""
    return CHANGER_H + ua.tcp_mm(ua.close_for(gap)) if gap < GAP_OPEN else CHANGER_H + ua.tcp_mm(0.0)


def close_of(ua, gap):
    return 0.0 if gap >= GAP_OPEN else ua.close_for(gap)


def real_flange(T_dal_m, CU, tcp):
    """DAL's flange target (m, TOOL_L behind the tool point) -> the real flange (mm) for a tool tcp mm long."""
    T = T_dal_m.copy()
    T[:3, 3] = T[:3, 3] * 1000.0 + T[:3, 2] * (CU.TOOL_L * 1000.0 - tcp)
    return T


class Robot:
    """The UR10e on DAL's pedestal, with the changer and the 2F-85 (and byu-vcl's D405 on its coupling)."""

    LINKS = ("base", "shoulder", "upper_arm", "forearm", "wrist1", "wrist2", "wrist3")

    def __init__(self, ua, base):
        import pyvista as pv
        self.ua = ua
        self.base = np.asarray(base, float)
        self.arm = {k: [(m.triangulate(), c, s) for m, c, s in v] for k, v in ua.arm_meshes("ur10e").items()}
        self.grip = {k: [(m.triangulate(), c, s) for m, c, s in v] for k, v in ua.gripper_meshes().items()}
        ch = pv.Cylinder(center=(0, 0, CHANGER_H / 2), direction=(0, 0, 1), radius=CHANGER_R, height=CHANGER_H,
                         resolution=48).triangulate()
        self.changer = [(ch, (0.32, 0.33, 0.36), 0.3)]
        self.lim = np.radians([360, 360, 180, 360, 360, 360])

    def T_base(self):
        return Tr(*self.base)

    def poses(self, q, gap):
        """{body: 4x4 (mm, machine frame)} for every drawn body: arm links, the changer, the gripper's parts."""
        F = self.ua.fk("ur10e", q)
        B = self.T_base()
        out = {k: B @ F[k] for k in self.LINKS}
        flange = B @ F["tool0"]
        out["changer"] = flange
        G = self.ua.gripper_fk(close_of(self.ua, gap))
        for k in self.grip:
            out["g_" + k] = flange @ Tr(0, 0, CHANGER_H) @ G[k]
        out["flange"] = flange
        return out

    def meshes(self):
        d = {k: v for k, v in self.arm.items()}
        d["changer"] = self.changer
        d.update({"g_" + k: v for k, v in self.grip.items()})
        return d

    def tcp(self, q, gap):
        F = self.T_base() @ self.ua.fk("ur10e", q)["tool0"]
        return F @ Tr(0, 0, tcp_real(self.ua, gap))

    def wrap(self, q):
        """Each joint into its limits by whole turns (DAL's elbow angles run past +-180 deg: -276.6 is 83.4)."""
        q = np.array(q, float)
        for i in range(6):
            while q[i] > self.lim[i] + 1e-9:
                q[i] -= 2 * math.pi
            while q[i] < -self.lim[i] - 1e-9:
                q[i] += 2 * math.pi
        return q

    def ik(self, T_flange_mm, seed):
        Tb = T_flange_mm.copy()
        Tb[:3, 3] -= self.base
        return self.ua.ik("ur10e", Tb, self.wrap(seed), tcp_mm=0.0)


# ------------------------------------------------------------------------------------------------ the measured atomizer
def kf_mid_mark_a():
    """Height (mm above the concrete) of the KF joint's mid-plane, z = 0 in DAL's frame: the measured KF face (246) less
    half the clamped centering ring, as DAL's params.py has it (DAL's own face was 240, so its floor is at -238)."""
    _paths()
    import params as P
    return repowder_model().dim("cone.kf_face_z") - P.JOINT.ring_thk / 2


def dal_from_mark_a(p):
    """A point in Mark A's frame -> DAL's machine frame (same axes; z = 0 at the joint's mid-plane, on the cone's axis)."""
    return np.asarray(p, float) - np.array([0.0, 0.0, kf_mid_mark_a()])


_RP = {}


def repowder_model():
    """byu-vcl's rePowder model at REPOWDER_SHA, with REPOWDER_FIXES put right. Returns the module."""
    if "M" in _RP:
        return _RP["M"]
    if not (REPOWDER / "model.py").exists():
        raise SystemExit("run `python redo.py fetch` first (the rePowder model at REPOWDER_SHA)")
    sys.path.insert(0, str(REPOWDER))
    import model as M
    sys.path.remove(str(REPOWDER))
    _RP["fixed"] = {}
    for k, v in REPOWDER_FIXES.items():
        was = M.DIMS[k]["value"]
        if was != v:
            M.DIMS[k]["value"] = v
            _RP["fixed"][k] = (was, v)
    _RP["M"] = M
    return M


def repowder_meshes():
    """[(name, PolyData in DAL's frame, color, opacity, group, status)] for the machine (cup off), the room and the
    model's two zones, tessellated once into .cache/repowder/<sha>/meshes-<fixes>/."""
    import pyvista as pv
    M = repowder_model()
    key = hashlib.sha1(json.dumps(sorted(_RP["fixed"].items())).encode()).hexdigest()[:8]
    d = REPOWDER / f"meshes-{key}"
    idx = d / "index.json"
    dz = kf_mid_mark_a()
    if not idx.exists():
        d.mkdir(parents=True, exist_ok=True)
        items = []
        for k, p in enumerate(M.parts(cup=False, room=True, zones=True)):
            m = M.tess(p.shape, p.tol)
            if m is None:
                continue
            m = m.translate((-float(M.MARK_A[0]), -float(M.MARK_A[1]), -float(M.MARK_A[2]) - dz), inplace=False)
            fn = f"p{k:03d}.vtp"
            m.save(str(d / fn))
            items.append([p.name, fn, [float(c) for c in p.color[:3]], float(p.opacity), p.group,
                          M.part_status(p.name)])
        idx.write_text(json.dumps(items))
    return [(n, pv.read(str(d / fn)), tuple(c), op, g, st) for n, fn, c, op, g, st in json.loads(idx.read_text())]


def cell(S):
    """The fixed cell (DAL's frame, mm): the arm's base from BASE_MARK_A, and the pot stand where DAL's rule puts it
    from the base (750 mm further left, its nests' floor 150 mm under the base's top). With REDO_MACHINE=dal, DAL's own
    cell (robot/out/ur_path.json), as the clip was planned."""
    c = S.cell()
    if MACHINE == "dal":
        return c
    b = dal_from_mark_a(BASE_MARK_A)
    c["base"] = [float(v) for v in b]
    c["stand_center"] = [float(b[0]) - 750.0, float(b[1])]
    c["nest_z"] = float(b[2]) - 150.0
    return c


def floor_z(S):
    """The floor in DAL's frame: the concrete under the measured KF face, or DAL's own (-238)."""
    return S.ZF if MACHINE == "dal" else -kf_mid_mark_a()


def pedestal_meshes(S, c):
    """DAL's pedestal (scene_v.pedestal_meshes: a 450 mm foot plate, a 200 mm column, a 240 mm top plate), standing on
    this machine's floor under the base."""
    import pyvista as pv
    bx, by, bz = c["base"]
    zf = floor_z(S)
    return [pv.Box((bx - 225, bx + 225, by - 225, by + 225, zf, zf + 20)),
            pv.Box((bx - 100, bx + 100, by - 100, by + 100, zf + 20, bz - 20)),
            pv.Box((bx - 120, bx + 120, by - 120, by + 120, bz - 20, bz))]


def zones():
    """{name: (kind, geometry in DAL's frame, rule)}: the volumes the arm and the fixed parts are checked against
    besides the solids. kind "box": (x0, x1, y0, y1, z0, z1); "cyl": (r, z0, z1) about the cone's axis. rule: "never"
    (no part of the arm, the pot or a fixed part), "fixed" (nothing fixed; the arm may pass), "in use" (nothing fixed,
    and the arm keeps out while a person works the handles), "if it swings" (only matters if the cone swings out,
    which is open)."""
    if MACHINE == "dal":
        return {}
    M = repowder_model()
    dz = kf_mid_mark_a()
    x0, x1, y0, y1, z0, z1 = STAY_OUT_RIGHT
    reach = M.dim("chamber.depth") / 2 + M.dim("handles.clear_beyond")
    fy = M.dim("chamber.front_y")
    kf, under = M.dim("cone.kf_face_z"), M.dim("chamber.underside_z")
    return {
        "stay-out zone right of the couplings (Audrey, Dec 30)": ("box", (x0, x1, y0, y1, z0 - dz, z1 - dz), "never"),
        "walkway, more than 400 mm in front of Mark A (Audrey, F1)":
            ("box", (-3685.0, 1730.0, -3000.0, WALKWAY_Y, -dz, 2743.0 - dz), "fixed"),
        "handles' sweep when a person works them (x +-300)":
            ("box", (-reach, reach, fy - 40.0, fy + 40.0, kf - dz, under - dz), "in use"),
        "cone's swing-out circle (r 111), if it swings":
            ("cyl", (M.dim("cone.swing_clear_r"), -dz, kf - dz), "if it swings"),
    }


def zone_sdf(kind, g, V):
    """Signed distance (mm) of the points V (N x 3) to a zone, at the point deepest in or nearest: negative is inside
    (how far in), positive is the clearance. From the mesh's vertices: exact for a box's flat faces against a part's
    flat faces, within the tessellation's sag elsewhere."""
    if kind == "box":
        lo, hi = np.array(g[0::2]), np.array(g[1::2])
        d = np.maximum(lo - V, V - hi)
        out = np.linalg.norm(np.maximum(d, 0.0), axis=1)
        inside = np.minimum(d.max(axis=1), 0.0)
        s = np.where(out > 0, out, inside)
    else:
        r, z0, z1 = g
        dr = np.hypot(V[:, 0], V[:, 1]) - r
        dzz = np.maximum(z0 - V[:, 2], V[:, 2] - z1)
        d = np.column_stack([dr, dzz])
        out = np.linalg.norm(np.maximum(d, 0.0), axis=1)
        s = np.where(out > 0, out, np.minimum(d.max(axis=1), 0.0))
    return float(s.min())


DRAW_ONLY = ("floor", "room: room_floor", "room: room_walkway_line", "room: room_mark_a")


# ------------------------------------------------------------------------------------------------ the scene
def static_scene(S, SB):
    """[(name, mesh, color, opacity, approximate?)] of everything that doesn't move in this stretch: the machine,
    the room, the adapter, the support, the clamp (open, its free half swung clear), the pedestal, the stand and the
    clean pot waiting in it. The machine and the room are the measured rePowder (REPOWDER_SHA), or with
    REDO_MACHINE=dal, DAL's older machine and its room's estimated boxes."""
    import pyvista as pv
    M = S.meshes()
    c = cell(S)
    out = []
    if MACHINE == "dal":
        for n, m, col in M["world"]:
            if n.startswith(("chamber", "blue cabinet")):
                continue
            op = 0.35 if n.startswith("base rail") else 0.55 if n.startswith(("cone outlet", "joint")) else 0.45
            out.append((n, m, col, op, False))
        for n, m, col, op in S.room_meshes():
            out.append((n, m, col, min(op, 0.35), True))
    else:
        for n, m, col in M["world"]:                # DAL's KF joint hardware stays: it is the cup's, not the machine's
            if n.startswith("joint"):
                out.append((n, m, col, 0.55, False))
        for n, m, col, op, g, st in repowder_meshes():
            if g == "zones":
                continue                             # drawn by the stills from zones(), checked by zone_sdf()
            if g == "room":
                if n in ("room_walls", "room_ceiling"):
                    continue                         # far off; the stills would only see their backs
                out.append(("room: " + n, m, col, 0.9 if n != "room_mat" else 0.75, st not in ("measured",)))
                continue
            near = n in ("chute", "cone_couplings", "cone_hoses") or n.startswith("cone_latch")
            op = 0.6 if near else 0.3 if n in ("chamber", "cabinet", "base_frame", "feet") else 0.22
            out.append(("atomizer: " + n, m, col, op, st not in ("measured",)))
    for n, m, col in M["adapter"]:
        out.append((n, m, col, 0.8, False))
    for n, m, col in M["support"]:
        out.append((n, m, col, 0.95, False))
    for k, m in enumerate(pedestal_meshes(S, c)):
        out.append((f"pedestal {k}", m, S.GRAY, 0.95, False))
    for k, m in enumerate(S.stand_meshes(c)):
        out.append((f"stand {k}", m, S.GRAY, 0.95, k > 0))
    P = SB.solved()
    dm = S.dixon_meshes(P["states"][-1])
    approx = True                                   # the lever, latch and hinge sizes are DAL's estimates
    out.append(("clamp fixed half and bracket", S.dixon_meshes((0.0, 0.0, 0.0))["fixed"], S.HIGHLIGHT, 1.0, approx))
    out.append(("clamp free half (swung clear)", dm["free"], S.HIGHLIGHT, 1.0, approx))
    out.append(("clamp lever", dm["lever"], (0.78, 0.33, 0.05), 1.0, approx))
    out.append(("clamp latch link", dm["link"], (0.25, 0.25, 0.28), 1.0, approx))
    out.append(("floor", pv.Plane(center=(-450, -700, floor_z(S) - 0.6), direction=(0, 0, 1), i_size=3800,
                                  j_size=2800).triangulate(), (0.91, 0.91, 0.89), 1.0, False))
    return out


def pot_meshes(S):
    M = S.meshes()
    return [(n, m, col) for n, m, col in M["upper_gasket"] + M["pot"]]


# ------------------------------------------------------------------------------------------------ collisions
class Checker:
    """FCL on the drawn meshes. Statics are one broad-phase manager; the robot's bodies and the held pot move."""

    SELF = [(a, b) for a in ("g", "changer", "pot") for b in ("base", "shoulder", "upper_arm", "forearm")] + \
           [("wrist2", "base"), ("wrist2", "shoulder"), ("wrist2", "upper_arm"), ("wrist3", "base"),
            ("wrist3", "shoulder"), ("wrist3", "upper_arm"), ("wrist1", "base"), ("wrist1", "shoulder"),
            ("forearm", "base"), ("pot", "wrist1"), ("pot", "wrist2")]

    def __init__(self, statics, robot, pot):
        import fcl
        self.fcl = fcl
        self.statics, self.gid, self._keep = {}, {}, []
        objs = []
        for n, m, *_ in statics:
            if n in DRAW_ONLY:
                continue
            g = self._bvh(m)
            o = fcl.CollisionObject(g, fcl.Transform())
            self._keep.append(g)
            self.gid[id(g)] = n
            self.statics[n] = o
            b = m.bounds
            self.sbox = getattr(self, "sbox", {})
            self.sbox[n] = (np.array(b[0::2]), np.array(b[1::2]))
            objs.append(o)
        self.mgr = fcl.DynamicAABBTreeCollisionManager()
        self.mgr.registerObjects(objs)
        self.mgr.setup()
        self.floor_z = None
        self.robot = robot
        self.bodies = {}
        for k, items in robot.meshes().items():
            import pyvista as pv
            m = pv.merge([mm for mm, _, _ in items]).triangulate()
            self.bodies[k] = fcl.CollisionObject(self._bvh(m), fcl.Transform())
        import pyvista as pv
        self.pot = fcl.CollisionObject(self._bvh(pv.merge([m for _, m, _ in pot]).triangulate()), fcl.Transform())

    def _bvh(self, m):
        fcl = self.fcl
        m = m.triangulate()
        tris = m.faces.reshape(-1, 4)[:, 1:]
        b = fcl.BVHModel()
        b.beginModel(m.n_points, len(tris))
        b.addSubModel(np.asarray(m.points, float), np.asarray(tris, np.int32))
        b.endModel()
        return b

    def _set(self, o, T):
        o.setTransform(self.fcl.Transform(T[:3, :3], T[:3, 3]))

    def _hits(self, o, ignore=()):
        """Names of the statics o touches (minus ignore)."""
        fcl = self.fcl
        req = fcl.CollisionRequest(num_max_contacts=200, enable_contact=True)
        hits = set()
        for n, s in self.statics.items():
            if n in ignore:
                continue
            res = fcl.CollisionResult()
            if fcl.collide(o, s, req, res):
                hits.add(n)
        return hits

    def _broad(self, o):
        fcl = self.fcl
        cdata = fcl.CollisionData(request=fcl.CollisionRequest(num_max_contacts=50, enable_contact=True))
        self.mgr.collide(o, cdata, fcl.defaultCollisionCallback)
        names = set()
        for c in cdata.result.contacts:
            for g in (c.o1, c.o2):
                n = self.gid.get(id(g))
                if n is not None:
                    names.add(n)
        return names

    def clearance(self, o, ignore=(), box=None):
        """Smallest distance (mm) from o to any static except ignore, and to which. box: o's world bounds (lo, hi),
        to visit the statics nearest first and stop once their bounding boxes are farther than the best found."""
        fcl = self.fcl
        best = (1e9, None)
        order = [(0.0, n) for n in self.statics]
        if box is not None:
            lo, hi = box
            order = sorted((float(np.linalg.norm(np.maximum(0.0, np.maximum(b[0] - hi, lo - b[1])))), n)
                           for n, b in self.sbox.items())
        for gap, n in order:
            if n in ignore:
                continue
            if gap > best[0]:
                break
            res = fcl.DistanceResult()
            d = fcl.distance(o, self.statics[n], fcl.DistanceRequest(), res)
            if d < best[0]:
                best = (float(d), n)
        return best

    def frame(self, q, gap, pot_T=None, held=False, pot_ok=(), finger_ok=False, fast=False):
        """Problems at one state: [(kind, a, b)]. fast: stop at the first one (for the planner)."""
        P = self.robot.poses(q, gap)
        probs = []
        for k, o in self.bodies.items():
            self._set(o, P[k])
        if pot_T is not None:
            self._set(self.pot, pot_T)
        # robot vs scene (the arm's base sits on the pedestal)
        for k, o in self.bodies.items():
            ign = {"pedestal 0", "pedestal 1", "pedestal 2"} if k in ("base", "shoulder") else set()
            hit = self._broad(o) - ign
            if hit:
                probs.append(("hit", k, sorted(hit)[0]))
                if fast:
                    return probs
        # the pot, when it isn't held, is an obstacle too; when held, it moves with the gripper
        if pot_T is not None:
            fcl = self.fcl
            for k, o in self.bodies.items():
                if held and k.startswith(("g_left_finger_tip", "g_right_finger_tip")):
                    continue                       # the pads on the tube: the grip itself
                if finger_ok and k.startswith(("g_left_finger_tip", "g_right_finger_tip")):
                    continue
                res = fcl.CollisionResult()
                if fcl.collide(o, self.pot, fcl.CollisionRequest(), res):
                    probs.append(("hit", k, OPOT))
                    if fast:
                        return probs
            hit = (self._broad(self.pot) - set(pot_ok) - {LEAF}) if held else set()
            if hit:
                probs.append(("hit", OPOT, sorted(hit)[0]))
                if fast:
                    return probs
        # self
        fcl = self.fcl
        for a, b in self.SELF:
            A = [k for k in self.bodies if (k == a or (a == "g" and k.startswith("g_")))] if a != "pot" else ["pot"]
            if a == "pot" and not held:
                continue
            for ka in A:
                oa = self.pot if ka == "pot" else self.bodies[ka]
                res = fcl.CollisionResult()
                if fcl.collide(oa, self.bodies[b], fcl.CollisionRequest(), res):
                    probs.append(("self", ka, b))
                    if fast:
                        return probs
        return probs


# ------------------------------------------------------------------------------------------------ planning
def rrt_connect(free, qa, qb, lim, rng, iters=6000, step=math.radians(6), pad=math.radians(70)):
    """RRT-Connect (Kuffner & LaValle 2000) in joint space; free(q0, q1) checks an edge."""
    Ta, Tb = [(qa, None)], [(qb, None)]

    def nearest(T, q):
        d = [np.sum((n[0] - q) ** 2) for n in T]
        return int(np.argmin(d))

    def extend(T, q):
        i = nearest(T, q)
        qn = T[i][0]
        d = q - qn
        L = np.linalg.norm(d)
        qs = q if L <= step else qn + d * (step / L)
        if free(qn, qs):
            T.append((qs, i))
            return "reached" if L <= step else "advanced"
        return "trapped"

    def connect(T, q):
        r = "advanced"
        while r == "advanced":
            r = extend(T, q)
        return r

    def path(T, i):
        out = []
        while i is not None:
            out.append(T[i][0])
            i = T[i][1]
        return out[::-1]

    lo = np.maximum(np.minimum(qa, qb) - pad, -lim)        # sample round the two poses, not the whole +-360
    hi = np.minimum(np.maximum(qa, qb) + pad, lim)
    for it in range(iters):
        qr = rng.uniform(lo, hi)
        if extend(Ta, qr) != "trapped":
            if connect(Tb, Ta[-1][0]) == "reached":
                pa, pb = path(Ta, len(Ta) - 1), path(Tb, len(Tb) - 1)
                if np.allclose(pa[0], qa):
                    return pa + pb[::-1][1:], it
                return pb + pa[::-1][1:], it
        Ta, Tb = Tb, Ta
    return None, iters


def shortcut(path, free, rng, n=150):
    path = [np.asarray(p) for p in path]
    for _ in range(n):
        if len(path) < 3:
            break
        i, j = sorted(rng.choice(len(path), 2, replace=False))
        if j - i < 2:
            continue
        if free(path[i], path[j]):
            path = path[:i + 1] + path[j:]
    return path


def edge_states(q0, q1, step=math.radians(STEP_DEG)):
    n = max(2, int(math.ceil(np.max(np.abs(q1 - q0)) / step)) + 1)
    return [q0 + (q1 - q0) * t for t in np.linspace(0, 1, n)]


def toward(q, ref, lim):
    q = np.array(q, float)
    for i in range(6):
        c = [q[i] + 2 * math.pi * k for k in range(-2, 3) if abs(q[i] + 2 * math.pi * k) <= lim[i] + 1e-9]
        q[i] = min(c, key=lambda v: abs(v - ref[i]))
    return q


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tilt_deg(T):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(T[2, 2])))))


def plan():
    ua, S, SB, CU = mods()
    t0 = time.time()
    c = cell(S)
    base = np.array(c["base"], float)
    R = Robot(ua, base)
    P = SB.solved()
    ql, qp, qc = P["q_lever"], P["q_pot"], P["q_carry"]
    statics = static_scene(S, SB)
    pot = pot_meshes(S)
    chk = Checker(statics, R, pot)
    notes, problems = [], []

    # DAL's planned tool frames (machine frame, m), with its 200 mm tool length
    p_grip = SB.tool_point(qp[0])
    a0 = SB.approach(p_grip)
    pts_pot = [SB.tool_point(q) for q in qp]
    pts_carry = [SB.tool_point(q) for q in qc]
    tcp_pot, tcp_lev = tcp_real(ua, GAP_POT), tcp_real(ua, GAP_LEVER)
    notes.append(f"DAL's path puts the fingertips' center {CU.TOOL_L * 1000:.1f} mm from the flange (its changer and "
                 f"its 2F-85 envelope). The real 2F-85 on its UR coupling, behind the 30 mm changer, has its pads' "
                 f"center {tcp_pot:.1f} mm out on the 76.2 mm tube and {tcp_lev:.1f} mm out round the lever's tip. "
                 f"DAL's joint angles would leave the pads {CU.TOOL_L * 1000 - tcp_pot:.1f} mm short of the tube's "
                 f"axis; every pose here is solved again for the real tool.")
    problems.append(dict(kind="tool length", where="every frame of DAL's path",
                         what=f"tool point assumed {CU.TOOL_L * 1000:.0f} mm from the flange; the real stack's pads "
                              f"are at {tcp_pot:.1f} mm (pot) and {tcp_lev:.1f} mm (lever)",
                         fixed="re-solved here for the real tool; DAL's clamp_ur.py should use the real TCP"))

    # the start: the lever's last pose (free half swung clear), re-solved for the real tool
    Tl = SB.T_lever(P["states"][-1])
    q_start = R.ik(real_flange(Tl, CU, tcp_lev), ql[-1])
    # the pot's frames, from the reach-in to the end of the lift, then the carry, each re-solved for the real tool
    def T_pot_real(p):
        return real_flange(SB.T_pot(p), CU, tcp_pot)

    q_grip = R.ik(T_pot_real(p_grip), qp[0])
    q_pre = R.ik(T_pot_real(p_grip - a0 * 80.0), q_grip)

    pot0 = Tr(0, 0, -S.K.DROP)                     # the pot, dropped 3 mm onto the support's plate
    # ---- segments: (label, kind, data)
    segs = []
    # 1. the joint move: the straight joint line, or RRT-Connect round what is in the way
    def free(qa_, qb_):
        for q in edge_states(qa_, qb_):
            if np.any(np.abs(q) > R.lim):
                return False
            if chk.frame(q, 50.0, pot_T=pot0, held=False, fast=True):
                return False
        return True

    # first, back the fingers off the lever's tip along the tool axis (100 mm), opening them
    a_lev = real_flange(Tl, CU, tcp_lev)[:3, 2]
    p_lev = (real_flange(Tl, CU, tcp_lev) @ Tr(0, 0, tcp_lev))[:3, 3]
    back = []
    qb_ = q_start
    for k in range(int(1.4 * FPS)):
        u = ease(k / (1.4 * FPS - 1))
        Tf = real_flange(Tl, CU, tcp_lev).copy()
        Tf[:3, 3] = Tf[:3, 3] - a_lev * 100.0 * u
        qb_ = R.ik(Tf, qb_)
        back.append((qb_, GAP_LEVER + (50.0 - GAP_LEVER) * u))
    q_back = qb_
    # the goal's joint values by whole turns nearest the start's (a joint can't jump 360 deg: DAL's lever pose has the
    # shoulder at 198.8 deg, so the pot's -17.5 is reached as 342.5, through upright, not through pointing down)
    q_pre = toward(q_pre, q_back, R.lim)
    rng = np.random.default_rng(610)
    straight = free(q_back, q_pre)
    if straight:
        jpath, how = [q_back, q_pre], "the straight joint line is collision-free"
    else:
        raw, its = rrt_connect(free, q_back, q_pre, R.lim, rng)
        if raw is None:
            raise SystemExit("RRT-Connect found no collision-free joint move from the lever to the pot")
        jpath = shortcut(raw, free, rng)
        how = f"RRT-Connect, {its + 1} iterations, {len(raw)} nodes, {len(jpath)} after shortcutting"
    notes.append(f"Configuration change 1 (lever to pot, DAL's first cross-fade): {how}.")
    segs.append(("joint", jpath))

    # ---- frames
    fr = []                                         # per frame: dict(q, gap, pot (4x4 or None), held, label, step)

    def add(n, q, gap, potT, held, label, step, **kw):
        for _ in range(n):
            fr.append(dict(q=np.asarray(q, float), gap=float(gap), pot=None if potT is None else potT.copy(),
                           held=held, label=label, step=step, **kw))

    cap1 = ("Clamp open, its free half swung clear", "As in the original's steps 1-2 (not redone here)")
    add(int(2.0 * FPS), q_start, GAP_LEVER, pot0, False, cap1, 1)
    capb = ("Back off the lever", "100 mm straight out along the tool axis, the fingers opening")
    for qq, gg in back:
        add(1, qq, gg, pot0, False, capb, 2)
    # joint move, timed by its length in joint space, opening the fingers on the way
    qs = [np.asarray(q) for q in jpath]
    L = np.cumsum([0] + [np.linalg.norm(qs[i + 1] - qs[i]) for i in range(len(qs) - 1)])
    n = int(max(3.0, 1.1 * L[-1]) * FPS)
    cap2 = ("Joint move to the pot, planned and checked",
            "Replaces the original's cross-fade: " + ("a straight joint move" if straight else "RRT-Connect, shortcut"))
    for k in range(n):
        s = ease(k / (n - 1)) * L[-1]
        i = min(int(np.searchsorted(L, s, side="right")) - 1, len(qs) - 2)
        t = (s - L[i]) / max(L[i + 1] - L[i], 1e-9)
        g = 50.0 + (GAP_OPEN - 50.0) * ease(k / (n - 1) * 2.0)
        add(1, qs[i] + (qs[i + 1] - qs[i]) * t, g, pot0, False, cap2, 2, joint=True)

    def line(pts, sec, gap, label, step, held, q_seed, pot_at_grip=None, Tg=None, pot_ok=()):
        """IK every frame along a polyline of tool points (DAL's T_pot rule), timed by length."""
        P_ = [np.asarray(p, float) for p in pts]
        seglen = np.cumsum([0] + [np.linalg.norm(P_[i + 1] - P_[i]) for i in range(len(P_) - 1)])
        n_ = int(sec * FPS)
        q = q_seed
        for k in range(n_):
            s = ease(k / (n_ - 1)) * seglen[-1]
            i = min(int(np.searchsorted(seglen, s, side="right")) - 1, len(P_) - 2)
            t = (s - seglen[i]) / max(seglen[i + 1] - seglen[i], 1e-9)
            p = P_[i] + (P_[i + 1] - P_[i]) * t
            Tf = T_pot_real(p)
            q = R.ik(Tf, q)
            potT = pot_at_grip
            if held:
                potT = (Tf @ np.linalg.inv(Tg)) @ pot_at_grip
            add(1, q, gap, potT, held, label, step, tool=p.tolist(), pot_ok=list(pot_ok))
        return q

    cap3 = ("Reach in under the pot's flange", "A straight line of the pads' center, IK every frame")
    q = line([p_grip - a0 * 80.0, p_grip], 2.2, GAP_OPEN, cap3, 3, False, jpath[-1], pot_at_grip=pot0)
    Tg = T_pot_real(p_grip)
    for k in range(int(0.8 * FPS)):
        add(1, q, GAP_OPEN + (GAP_POT - GAP_OPEN) * ease(k / (0.8 * FPS - 1)), pot0, False,
            ("Close on the tube", "The pads stop at its 76.2 mm"), 3, finger_ok=True)
    cap4 = ("Slide it 160 mm out on the plate, then lift it 100 mm", "DAL's planned tool points, the real tool's IK")
    plate_ok = PLATE_OK
    q = line(pts_pot[0:7], 3.6, GAP_POT, cap4, 4, True, q, pot_at_grip=pot0, Tg=Tg, pot_ok=plate_ok)
    q = line(pts_pot[6:11], 2.2, GAP_POT, cap4, 4, True, q, pot_at_grip=pot0, Tg=Tg)
    cap5 = ("Carry it out, up, round the base and into the stand",
            "Same arm configuration as the lift: the original's second cross-fade isn't needed")
    nest_ok = NEST_OK
    q = line(pts_carry, 9.0, GAP_POT, cap5, 5, True, q, pot_at_grip=pot0, Tg=Tg)
    for f_ in fr[-int(1.2 * FPS):]:
        f_["pot_ok"] = list(nest_ok)                 # the pot lands in the nest at the end of the carry
    potN = fr[-1]["pot"]
    cap6 = ("Let go and back off", "The pot stays in the nest")
    for k in range(int(0.8 * FPS)):
        add(1, q, GAP_POT + (GAP_OPEN - GAP_POT) * ease(k / (0.8 * FPS - 1)), potN, False, cap6, 6,
            finger_ok=True, pot_ok=list(nest_ok))
    pN = np.asarray(pts_carry[-1], float)
    aN = SB.approach(pN)
    q = line([pN, pN - aN * 80.0], 1.6, GAP_OPEN, cap6, 6, False, q, pot_at_grip=potN, pot_ok=nest_ok)
    for f_ in fr[-int(1.6 * FPS):]:
        f_["pot"] = potN
    add(int(1.5 * FPS), q, GAP_OPEN, potN, False, cap6, 6, pot_ok=list(nest_ok))

    # ---- the checks, every frame
    print(f"{len(fr)} frames ({len(fr) / FPS:.1f} s); checking...", flush=True)
    worst = {}
    tilt = 0.0
    lim_hits, hits = [], []
    reach = []
    for i, f_ in enumerate(fr):
        q = f_["q"]
        if np.any(np.abs(q) > R.lim + 1e-9):
            lim_hits.append(i)
        pr = chk.frame(q, f_["gap"], pot_T=f_["pot"], held=f_["held"], pot_ok=f_.get("pot_ok", ()),
                       finger_ok=f_.get("finger_ok", False))
        for p in pr:
            hits.append((i, p))
        if f_["held"]:
            tilt = max(tilt, tilt_deg(f_["pot"]))
        w = R.ua.fk("ur10e", q)["wrist1"][:3, 3]
        reach.append(float(np.linalg.norm(w[:2])) / 1300.0)
        f_["tcp"] = R.tcp(q, f_["gap"])[:3, 3].tolist()
    # clearances on every 3rd frame (FCL distance is slower): the gripper and the held pot to the scene
    clear = {}
    for i in range(0, len(fr), 3):
        f_ = fr[i]
        P_ = R.poses(f_["q"], f_["gap"])
        for k, o in chk.bodies.items():
            chk._set(o, P_[k])
        groups = {"arm links": [k for k in R.LINKS if k not in ("base", "shoulder")],
                  "changer, gripper and camera": ["changer"] + [k for k in chk.bodies if k.startswith("g_")]}
        for gname, keys in groups.items():
            for k in keys:
                ign = set()
                if f_["held"] or f_.get("finger_ok"):
                    ign = set()
                d, n_ = chk.clearance(chk.bodies[k], ign)
                cur = clear.get((f_["step"], gname))
                if cur is None or d < cur[0]:
                    clear[(f_["step"], gname)] = (d, k, n_, i)
        if f_["held"]:
            chk._set(chk.pot, f_["pot"])
            d, n_ = chk.clearance(chk.pot, set(f_.get("pot_ok", ())))
            cur = clear.get((f_["step"], "held pot"))
            if cur is None or d < cur[0]:
                clear[(f_["step"], "held pot")] = (d, "pot", n_, i)
    # group hits into runs
    runs = []
    for i, p in hits:
        if runs and runs[-1]["what"] == p and runs[-1]["last"] >= i - 1:
            runs[-1]["last"] = i
        else:
            runs.append(dict(what=p, first=i, last=i))
    for r_ in runs:
        k, a, b = r_["what"]
        problems.append(dict(kind="collision" if k == "hit" else "self-collision",
                             where=f"{r_['first'] / FPS:.2f}-{(r_['last'] + 1) / FPS:.2f} s (frames {r_['first']}-"
                                   f"{r_['last']}), {fr[r_['first']]['label'][0]}",
                             what=f"{a} touches {b}", fixed="not fixed: shown in red in the clip"))
    if lim_hits:
        problems.append(dict(kind="joint limits", where=f"{len(lim_hits)} frames", what="a joint past its limit",
                             fixed="not fixed"))
    elbow_dal = [float(x) for x in np.degrees(np.concatenate([qp[:, 2], qc[:, 2]]))]
    out_of = [x for x in elbow_dal if abs(x) > 180.0]
    if out_of:
        problems.append(dict(kind="joint values", where="DAL's clamp_ur_path.json (pot and carry)",
                             what=f"{len(out_of)} of DAL's elbow angles are past +-180 deg (e.g. {out_of[0]:.1f}); "
                                  f"UR's ROS description limits the elbow to +-180 deg",
                             fixed="the same pose with the elbow wrapped into +-180 deg (ur_arm.ik does this)"))
    if tilt > TILT_MAX:
        problems.append(dict(kind="pot tilt", where="held", what=f"the open pot tilts {tilt:.1f} deg",
                             fixed="not fixed"))
    notes.append(f"The open pot's axis stays within {tilt:.2f} deg of vertical while held (limit {TILT_MAX} deg).")
    notes.append(f"Reach: the wrist's distance from the base axis is at most {100 * max(reach):.0f} % of the "
                 f"UR10e's 1300 mm.")
    notes.append("The capping (a person's step in the original) and the clean pot's return are not part of this clip.")
    res = dict(original=ORIGINAL, dal_sha=DAL_SHA, byu_sha=BYU_SHA, frames=len(fr), seconds=round(len(fr) / FPS, 2),
               fps=FPS, tcp_mm=dict(pot=round(tcp_pot, 2), lever=round(tcp_lev, 2), dal=CU.TOOL_L * 1000.0),
               joint_move=dict(straight=straight, waypoints=[np.degrees(q).round(2).tolist() for q in jpath]),
               max_tilt_deg=round(tilt, 3), max_reach_frac=round(max(reach), 3),
               clearance_mm={f"{s} {g}": dict(mm=round(v[0], 1), body=v[1], to=v[2], frame=v[3])
                             for (s, g), v in sorted(clear.items())},
               problems=problems, notes=notes, n_hit_frames=len({i for i, _ in hits}),
               seconds_to_plan=round(time.time() - t0, 1))
    OUT.mkdir(exist_ok=True)
    add_near_misses(res)
    (OUT / "checks.json").write_text(json.dumps(res, indent=1))
    np.savez_compressed(OUT / "plan.npz", q=np.array([f_["q"] for f_ in fr]), gap=np.array([f_["gap"] for f_ in fr]),
                        pot=np.array([f_["pot"] if f_["pot"] is not None else np.full((4, 4), np.nan) for f_ in fr]),
                        held=np.array([f_["held"] for f_ in fr]), step=np.array([f_["step"] for f_ in fr]),
                        tcp=np.array([f_["tcp"] for f_ in fr]),
                        hit=np.array([any(j == i for j, _ in hits) for i in range(len(fr))]),
                        label=np.array(["\t".join(f_["label"]) for f_ in fr]))
    hit_bodies = {}
    for i, (k, a, b) in hits:
        hit_bodies.setdefault(i, set()).update({a})
    (OUT / "hit_bodies.json").write_text(json.dumps({str(i): sorted(v) for i, v in hit_bodies.items()}))
    write_md(res)
    print(json.dumps({k: res[k] for k in ("frames", "seconds", "max_tilt_deg", "max_reach_frac", "n_hit_frames",
                                          "seconds_to_plan")}), flush=True)
    for p in problems:
        print("PROBLEM:", p)
    for nn in notes:
        print("NOTE:", nn)


NEAR_MM = 5.0
NAMES = {"g_right_inner_knuckle": "the 2F-85's right inner knuckle", "g_left_inner_knuckle": "the 2F-85's left inner "
         "knuckle", "g_camera": "the D405 wrist camera", "wrist1": "wrist 1", "wrist2": "wrist 2", "wrist3": "wrist 3",
         "g_left_finger_tip": "the 2F-85's left fingertip", "g_right_finger_tip": "the 2F-85's right fingertip",
         "the stand 0": "the pot stand", "touches clamp fixed half and bracket": "touches the clamp's fixed half and "
         "its bracket"}
STEPS = {1: "at the lever", 2: "backing off and the joint move", 3: "the reach-in", 4: "the slide and lift",
         5: "the carry", 6: "letting go"}


def nice(text):
    for k, v in NAMES.items():
        text = text.replace(k, v)
    return text


def add_near_misses(res):
    """Clearances under NEAR_MM that aren't meant to be small (the fingers round the lever they hold, the pot on the
    plate it slides on) or already listed as a collision."""
    seen = {p["what"].split(" touches ")[0] for p in res["problems"] if p["kind"].endswith("collision")}
    for key, v in res["clearance_mm"].items():
        step = int(key.split()[0])
        if v["mm"] >= NEAR_MM or v["mm"] <= 0.0 and v["body"] in seen:
            continue
        if v["body"].startswith("g_") and "finger" in v["body"] and v["to"] == "clamp lever" and step <= 2:
            continue                                            # the fingers straddle the lever's tip
        if v["body"] == "pot" and v["to"].startswith("support"):
            continue                                            # the pot on the plate it slides on
        res["problems"].append(dict(kind="near miss", where=f"frame {v['frame']} ({v['frame'] / FPS:.1f} s), "
                                    f"{STEPS.get(step, step)}", what=f"{v['body']} comes within {v['mm']} mm of the "
                                    f"{v['to']}", fixed="not changed; flagged because it is under 5 mm"))
    return res


def base_note():
    x, y = (-450.0, -1050.0) if MACHINE == "dal" else BASE_MARK_A[:2]
    side = "left" if x < 0 else "right"
    return (f"> **This path is planned from a base we can't use.** The arm stands {abs(x):.0f} mm {side} of the cone's "
            f"axis and **{-y:.0f} mm in front of Mark A**. Nothing fixed may stand more than {-WALKWAY_Y:.0f} mm in "
            "front of Mark A (the walkway; Audrey, F1, Dec 29), so this base is ruled out. The clip shows a real "
            "planned path, but from that base. How the same path fares against the measured atomizer is in "
            "[`recheck.md`](recheck.md).")


def base_ruled_out():
    """True while the base (or its pedestal's 450 mm foot) stands past the walkway line."""
    return MACHINE == "dal" or BASE_MARK_A[1] - 225.0 < WALKWAY_Y


def write_md(res):
    L = ["# Checks before rendering: the catalog cup's pot out, real arm and gripper", ""]
    if base_ruled_out():
        L += [base_note(), ""]
    L += [f"Written by `redo.py plan` from DAL at `{res['dal_sha'][:7]}` and byu-vcl's `ur_arm.py` at "
         f"`{res['byu_sha'][:7]}`. {res['frames']} frames ({res['seconds']} s at {res['fps']} fps), every one "
         "checked with FCL on the drawn meshes: the arm against itself, the arm, changer, gripper and camera against "
         "everything else, the held pot against everything but what it rests on, joint limits, reach and the pot's "
         "tilt. Clearances are on every third frame.", "", "## Problems found", "",
         "| Kind | Where | What | Done about it |", "|---|---|---|---|"]
    for p in res["problems"]:
        L.append(f"| {p['kind']} | {p['where']} | {nice(p['what'])} | {p['fixed']} |")
    if not res["problems"]:
        L.append("| none | | | |")
    L += ["", "## Notes", ""] + [f"- {n}" for n in res["notes"]]
    L += ["", "## Tightest clearance per step (mm)", "", "| Step and group | mm | Body | To | Frame |",
          "|---|---:|---|---|---:|"]
    for k, v in res["clearance_mm"].items():
        L.append(f"| {k} | {v['mm']} | {v['body']} | {v['to']} | {v['frame']} |")
    (OUT / "checks.md").write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------------------------------------ recheck
def frame_flags(z):
    """plan()'s per-frame pot_ok and finger_ok, which plan.npz doesn't keep, from its steps and captions: the slide's
    first 3.6 s rest the pot on the plate, the carry's last 1.2 s and all of step 6 on the stand, and the fingers
    close on the tube (step 3's last 0.8 s) and open round it (step 6's first 0.8 s)."""
    step = z["step"]
    n = len(step)
    cap = [str(s).split("\t")[0] for s in z["label"]]
    pot_ok, finger_ok = [()] * n, [False] * n
    idx = {s: [i for i in range(n) if step[i] == s] for s in range(1, 7)}
    for i in idx[4][:int(3.6 * FPS)]:
        pot_ok[i] = PLATE_OK
    for i in idx[5][-int(1.2 * FPS):] + idx[6]:
        pot_ok[i] = NEST_OK
    for i in idx[6][:int(0.8 * FPS)]:
        finger_ok[i] = True
    for i in range(n):
        if cap[i] == "Close on the tube":
            finger_ok[i] = True
    return pot_ok, finger_ok


def recheck():
    """The existing path (out/plan.npz) checked again, frame by frame and without planning, against the machine set
    (REDO_MACHINE) and the base set (BASE_MARK_A): the same FCL checks as plan(), the zones, and the fixed parts
    (support, clamp, pedestal, stand) against the zones and the machine. -> out/recheck_<machine>.json"""
    import fcl
    import pyvista as pv
    ua, S, SB, CU = mods()
    t0 = time.time()
    z = np.load(OUT / "plan.npz")
    n = len(z["q"])
    pot_ok, finger_ok = frame_flags(z)
    c = cell(S)
    R = Robot(ua, np.array(c["base"], float))
    statics = static_scene(S, SB)
    pot = pot_meshes(S)
    chk = Checker(statics, R, pot)
    Z = zones()
    # 1. the plan's own checks, every frame
    hits = []
    for i in range(n):
        Tpot = None if np.isnan(z["pot"][i]).any() else z["pot"][i]
        for p in chk.frame(z["q"][i], float(z["gap"][i]), pot_T=Tpot, held=bool(z["held"][i]), pot_ok=pot_ok[i],
                           finger_ok=finger_ok[i]):
            hits.append((i, p))
    runs = []
    for i, p in hits:
        if runs and runs[-1]["what"] == p and runs[-1]["last"] >= i - 1:
            runs[-1]["last"] = i
        else:
            runs.append(dict(what=p, first=i, last=i))
    labels = [str(s).split("\t") for s in z["label"]]
    problems = []
    for r_ in runs:
        k, a, b = r_["what"]
        problems.append(dict(kind="collision" if k == "hit" else "self-collision",
                             where=f"{r_['first'] / FPS:.2f}-{(r_['last'] + 1) / FPS:.2f} s (frames {r_['first']}-"
                                   f"{r_['last']}), {labels[r_['first']][0]}", what=f"{a} touches {b}",
                             fixed="not fixed"))
    # 2. clearances, every 3rd frame, as plan() has them
    clear = {}
    groups = {"arm links": [k for k in R.LINKS if k not in ("base", "shoulder")],
              "changer, gripper and camera": ["changer"] + [k for k in chk.bodies if k.startswith("g_")]}
    Vb = {k: np.unique(np.asarray(pv.merge([m for m, _, _ in items]).points, float).round(2), axis=0)
          for k, items in R.meshes().items()}
    Vpot = np.unique(np.asarray(pv.merge([m for _, m, _ in pot]).points, float).round(2), axis=0)

    def wbox(V, T):
        W = V @ T[:3, :3].T + T[:3, 3]
        return W.min(axis=0), W.max(axis=0)

    for i in range(0, n, 3):
        P_ = R.poses(z["q"][i], float(z["gap"][i]))
        for k, o in chk.bodies.items():
            chk._set(o, P_[k])
        st = int(z["step"][i])
        for gname, keys in groups.items():
            for k in keys:
                d, n_ = chk.clearance(chk.bodies[k], box=wbox(Vb[k], P_[k]))
                cur = clear.get((st, gname))
                if cur is None or d < cur[0]:
                    clear[(st, gname)] = (d, k, n_, i)
        if z["held"][i]:
            chk._set(chk.pot, z["pot"][i])
            d, n_ = chk.clearance(chk.pot, set(pot_ok[i]), box=wbox(Vpot, z["pot"][i]))
            cur = clear.get((st, "held pot"))
            if cur is None or d < cur[0]:
                clear[(st, "held pot")] = (d, "pot", n_, i)
    # the clip's 4.1 mm near miss: wrist 1 and the chamber, at frame 90 and over all of step 2
    chamber = [nm for nm in chk.statics if nm in ("chamber (estimated)", "chamber's round end", "atomizer: chamber")]
    wc = dict(frame90=1e9, step2=(1e9, None, None))
    for i in range(n):
        if int(z["step"][i]) != 2:
            continue
        P_ = R.poses(z["q"][i], float(z["gap"][i]))
        chk._set(chk.bodies["wrist1"], P_["wrist1"])
        for nm in chamber:
            d = float(fcl.distance(chk.bodies["wrist1"], chk.statics[nm], fcl.DistanceRequest(), fcl.DistanceResult()))
            if i == 90:
                wc["frame90"] = min(wc["frame90"], round(d, 1))
            if d < wc["step2"][0]:
                wc["step2"] = (round(d, 1), nm, i)
    res = dict(machine=MACHINE, repowder_sha=REPOWDER_SHA if MACHINE != "dal" else None, wrist1_chamber=wc,
               repowder_fixes={k: list(v) for k, v in _RP.get("fixed", {}).items()}, dal_sha=DAL_SHA, byu_sha=BYU_SHA,
               base_dal_frame=[round(v, 2) for v in c["base"]], stand_center_dal_frame=c["stand_center"],
               frames=n, problems=problems,
               clearance_mm={f"{s} {g}": dict(mm=round(v[0], 1), body=v[1], to=v[2], frame=v[3])
                             for (s, g), v in sorted(clear.items())},
               n_hit_frames=len({i for i, _ in hits}))
    if MACHINE != "dal":
        res["base_mark_a"] = list(BASE_MARK_A)
        res["kf_mid_mark_a"] = kf_mid_mark_a()
    add_near_misses(res)
    for p in res["problems"]:
        if p["kind"] == "near miss":
            p["fixed"] = "not changed; flagged because it is under 5 mm"
    # 3. the zones: the arm, the gripper and the pot, every frame (from their meshes' vertices)
    zres = {}
    for zn, (kind, g, rule) in Z.items():
        worst = (1e9, None, None)
        inside = []
        for i in range(n):
            P_ = R.poses(z["q"][i], float(z["gap"][i]))
            fr_min = (1e9, None)
            for k, V in Vb.items():
                s_ = zone_sdf(kind, g, V @ P_[k][:3, :3].T + P_[k][:3, 3])
                if s_ < fr_min[0]:
                    fr_min = (s_, k)
            if z["held"][i]:
                T = z["pot"][i]
                s_ = zone_sdf(kind, g, Vpot @ T[:3, :3].T + T[:3, 3])
                if s_ < fr_min[0]:
                    fr_min = (s_, "pot")
            if fr_min[0] < worst[0]:
                worst = (fr_min[0], fr_min[1], i)
            if fr_min[0] < 0:
                inside.append((i, fr_min[1], fr_min[0]))
        zr = dict(rule=rule, min_mm=round(worst[0], 1), body=worst[1], frame=worst[2], frames_inside=len(inside))
        if rule == "fixed" and inside:               # the walkway: the arm's farthest reach in front of Mark A
            far = (0.0, None, None)
            for i in range(0, n, 3):
                P_ = R.poses(z["q"][i], float(z["gap"][i]))
                for k, V in Vb.items():
                    y = float((V @ P_[k][:3, :3].T + P_[k][:3, 3])[:, 1].min())
                    if -y > far[0]:
                        far = (-y, k, i)
            zr.update(reach_front_mm=round(far[0], 1), reach_body=far[1], reach_frame=far[2])
        if inside:
            zr["first"], zr["last"] = inside[0][0], inside[-1][0]
            zr["bodies_inside"] = sorted({b for _, b, _ in inside})
            zr["deepest_mm"] = round(-min(s for _, _, s in inside), 1)
        zres[zn] = zr
        if inside and rule == "never":
            res["problems"].append(dict(kind="stay-out zone", where=f"{inside[0][0] / FPS:.2f}-"
                                        f"{(inside[-1][0] + 1) / FPS:.2f} s (frames {inside[0][0]}-{inside[-1][0]}), "
                                        f"{labels[inside[0][0]][0]}",
                                        what=f"{', '.join(zr['bodies_inside'])} enter the {zn}, up to "
                                             f"{zr['deepest_mm']} mm in", fixed="not fixed"))
    res["zones_moving"] = zres
    # 4. the fixed parts: against the zones and the machine
    fixed_names = [nm for nm, *_ in statics if not nm.startswith(("atomizer: ", "room: ")) and nm not in DRAW_ONLY]
    fixed = {nm: m for nm, m, *_ in statics if nm in fixed_names}
    fixed["pot, seated"] = pv.merge([m.transform(z["pot"][0], inplace=False) for _, m, _ in pot])
    fres = []
    for zn, (kind, g, rule) in Z.items():
        for nm, m in fixed.items():
            V = np.asarray(m.points, float)
            s_ = zone_sdf(kind, g, V)
            if s_ < 0:
                fr_ = dict(part=nm, zone=zn, rule=rule, in_mm=round(-s_, 1))
                what = f"{nm} stands {-s_:.1f} mm inside the {zn}"
                if rule == "fixed":                  # the walkway: how far in front of Mark A, not how deep in the slab
                    fr_.update(front_mm=[round(-float(V[:, 1].max()), 1), round(-float(V[:, 1].min()), 1)])
                    what = (f"{nm} stands {fr_['front_mm'][0]:.0f}-{fr_['front_mm'][1]:.0f} mm in front of Mark A "
                            f"(the line is at {-WALKWAY_Y:.0f})")
                fres.append(fr_)
                if rule != "if it swings":           # the swing-out circle is a question (does it swing?), listed
                    res["problems"].append(dict(kind="fixed part in a zone", where=nm, what=what, fixed="not fixed"))
    meant = ("joint", "P109688", "upper gasket", "pot, seated")       # the cup on the cone: meant to touch
    machine = {nm: o for nm, o in chk.statics.items() if nm.startswith(("atomizer: ", "room: "))}
    for nm, m in fixed.items():
        o = fcl.CollisionObject(chk._bvh(m), fcl.Transform())
        for mn, mo in machine.items():
            if nm.startswith(meant) and mn == "atomizer: chute":
                continue
            r_ = fcl.CollisionResult()
            if fcl.collide(o, mo, fcl.CollisionRequest(), r_):
                fres.append(dict(part=nm, touches=mn))
                res["problems"].append(dict(kind="fixed part collision", where=nm, what=f"{nm} touches {mn}",
                                            fixed="not fixed"))
    res["fixed_parts"] = fres
    res["seconds"] = round(time.time() - t0, 1)
    OUT.mkdir(exist_ok=True)
    (OUT / f"recheck_{MACHINE}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("machine", "n_hit_frames", "seconds")}))
    for p in res["problems"]:
        print("PROBLEM:", p)
    for zn, zr in zres.items():
        print("ZONE:", zn, zr)
    for f_ in fres:
        print("FIXED:", f_)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if cmd == "fetch":
        fetch()
    elif cmd == "plan":
        plan()
    elif cmd == "recheck":
        recheck()
    else:
        import render
        getattr(render, cmd)(*sys.argv[2:])
