"""The vertical-lab scene at any time t of the Dec 18 video (issue 577): trays, units, arms, the sample carrier and the
camera, shot by shot as shots.json lays them out. animatic.py's server loads it (Program(anim).at(t)).

Two ways in:

* ``Program.plan()`` plans the arm moves of S1-S3 against the scene with the repo's own planner (robot.joint_to: every
  IK branch nearest first, the straight joint line checked with FCL, RRT-Connect round anything it hits, the way
  overview_speed.py moves its units) and writes the reference, 30 frames a second, to ``/tmp/vwork/arm_ref.json``.
  arm_tracks.py then runs the MuJoCo Menagerie UR10e along it and writes arm_tracks.json.
* ``Program.at(t)`` sets the scene at t. In S1-S3 the arms, bases, grip and carrier come from arm_tracks.json when it
  exists (else from the plan in memory).

Units mm and degrees in the scene's world frame, as everywhere in vertical-lab/.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from scene import R, T

HERE = Path(__file__).resolve().parent
SHOTS = json.loads((HERE / "shots.json").read_text())
TRACKS = HERE / "arm_tracks.json"
REF = Path("/tmp/vwork/arm_ref.json")
FPS = 30
CARRIER = "dec18_carrier"
# the sample carrier (a stand-in drawn for this video): a 110 x 170 x 20 mm anodized plate with a 50 mm wide grip block
# and four cups; its x is the fingers' closing direction (across the block), its z up, its origin under its centre
BASE_W, BASE_L, BASE_H = 110.0, 170.0, 20.0
GRIP_W, GRIP_L, GRIP_TOP = 50.0, 80.0, 66.0
PAD_AT = 46.0                  # the pads' centre this far above the carrier's underside (20 mm under the block's top)
AL_BLUE = (0.24, 0.61, 0.91)   # panels.py's aluminum blue (#3D9BE9)


def smooth(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def shot_at(t: float) -> str:
    for s in SHOTS["shots"]:
        if s["id"] == "S2" and s["start"] <= t < s["end"]:
            for ss in s["subshots"]:
                if ss["start"] <= t < ss["end"]:
                    return ss["id"]
        if s["start"] <= t < s["end"]:
            return s["id"]
    return "S5"


class Route:
    """overview_speed.Route with its speed as a parameter: pivot to face each leg, drive it straight, pivot to
    end_heading, each turn and leg eased from rest to rest; `speedup` times warehouse.SPEED and 60 deg/s."""

    def __init__(self, pose0, pts, speedup=1.5, end_heading=None, reverse_first=False, reverse_last=False):
        import warehouse as W
        v, w = W.SPEED * speedup, 60.0 * speedup
        segs, (x, y, hd) = [], pose0
        for i, (px, py) in enumerate(pts):
            dx, dy = px - x, py - y
            dist = math.hypot(dx, dy)
            if dist < 1:
                continue
            want = math.degrees(math.atan2(dy, dx))
            if (i == 0 and reverse_first) or (i == len(pts) - 1 and reverse_last):
                want += 180.0
            turn = (want - hd + 180.0) % 360.0 - 180.0
            if abs(turn) > 0.5:
                segs.append(((x, y, hd), (x, y, hd + turn), abs(turn) / w))
                hd += turn
            segs.append(((x, y, hd), (px, py, hd), dist / v * 1.25))
            x, y = px, py
        if end_heading is not None:
            turn = (end_heading - hd + 180.0) % 360.0 - 180.0
            if abs(turn) > 0.5:
                segs.append(((x, y, hd), (x, y, hd + turn), abs(turn) / w))
                hd += turn
        self.segs, self.pose0, self.end = segs, tuple(pose0), (x, y, hd)
        self.secs = sum(s[2] for s in segs)

    def at(self, t: float):
        if t <= 0 or not self.segs:
            return self.pose0
        for a, b, d in self.segs:
            if t <= d:
                f = smooth(t / d)
                return tuple(p + (q - p) * f for p, q in zip(a, b))
            t -= d
        return self.end


class Track:
    """One unit in one shot: a start pose and joints, drives, joint paths and grip changes, in video seconds."""

    def __init__(self, unit, pose0, q0, close0=0.0):
        self.unit, self.pose0, self.q0, self.close0 = unit, tuple(pose0), np.asarray(q0, float), close0
        self.drives: list = []         # (t0, Route)
        self.arms: list = []           # (t0, t1, [q...], label)
        self.grips: list = []          # (t0, t1, c0, c1)

    def pose(self, t):
        p = self.pose0
        for t0, r in self.drives:
            if t >= t0:
                p = r.at(t - t0)
        return p

    def q(self, t):
        import collide
        q = self.q0
        for t0, t1, path, _ in self.arms:
            if t >= t1:
                q = np.asarray(path[-1], float)
            elif t >= t0:
                q = collide.along([np.asarray(p, float) for p in path], smooth((t - t0) / (t1 - t0)))
        return q

    def close(self, t):
        c = self.close0
        for t0, t1, c0, c1 in self.grips:
            if t >= t1:
                c = c1
            elif t >= t0:
                c = c0 + (c1 - c0) * smooth((t - t0) / (t1 - t0))
        return c

    def end(self):
        ends = [t0 + r.secs for t0, r in self.drives] + [t1 for _, t1, _, _ in self.arms] + \
               [t1 for _, t1, _, _ in self.grips]
        return max(ends) if ends else 0.0


def c_hold() -> float:
    """The gripper closure at which the pads' faces are 25.6 mm off the centre line (the 50 mm grip block)."""
    import ur_arm
    pad_x, pad_z = ur_arm._PAD

    def gap(c):
        G = ur_arm.gripper_fk(c)
        return float((G["left_finger_tip"] @ np.array([-pad_x, 0, pad_z, 1.0]))[0])

    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if gap(mid) > GRIP_W / 2 + 0.6:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def carrier_off(c: float) -> np.ndarray:
    """The carrier's frame in the repo's TCP frame (tool0 + ur_arm.TCP_MM along its z) when held at closure c."""
    import ur_arm
    d = ur_arm.tcp_mm(c) + PAD_AT - ur_arm.TCP_MM
    return T((0, 0, d)) @ np.diag([1.0, -1.0, -1.0, 1.0])


def carrier_meshes():
    import pyvista as pv
    parts = [("plate", pv.Box((-BASE_W / 2, BASE_W / 2, -BASE_L / 2, BASE_L / 2, 0, BASE_H)), AL_BLUE, 0.5),
             ("grip", pv.Box((-GRIP_W / 2, GRIP_W / 2, -GRIP_L / 2, GRIP_L / 2, BASE_H, GRIP_TOP)),
              (0.20, 0.22, 0.25), 0.3)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append((f"cup{sx:+d}{sy:+d}", pv.Cylinder(center=(sx * 28.0, sy * 62.0, BASE_H + 9.0),
                                                           direction=(0, 0, 1), radius=13.0, height=18.0,
                                                           resolution=24).triangulate(), (0.78, 0.80, 0.83), 0.6))
            parts.append((f"powder{sx:+d}{sy:+d}", pv.Cylinder(center=(sx * 28.0, sy * 62.0, BASE_H + 16.5),
                                                              direction=(0, 0, 1), radius=11.0, height=3.2,
                                                              resolution=24).triangulate(), (0.42, 0.43, 0.45), 0.1))
    return parts


# ================================================================================================ cameras
VIEW_ANGLE = 30.0
ASPECT = 16.0 / 9.0


def orbit(focus, az, el, dist):
    """Camera at `dist` mm from `focus`, azimuth az and elevation el in degrees (az 0 = from +x, -90 = from the south)."""
    a, e = math.radians(az), math.radians(el)
    f = np.asarray(focus, float)
    pos = f + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    return pos, f


def aim_left(pos, target, frac=0.30, va=VIEW_ANGLE):
    """The focal point that puts `target` at `frac` of the frame's width from its left edge (0.30: the centre of the
    left 60 %, where S3 and S4 keep the lab, the panel over the right 40 %): the view turned right about world z."""
    pos, target = np.asarray(pos, float), np.asarray(target, float)
    dvec = target - pos
    h = math.atan(math.tan(math.radians(va) / 2) * ASPECT)
    ang = math.atan((1 - 2 * frac) * math.tan(h))
    c, s_ = math.cos(-ang), math.sin(-ang)
    rot = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.0]])
    return pos + rot @ dvec


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def cam_lerp(c0, c1, u):
    p = np.asarray(c0[0], float) + (np.asarray(c1[0], float) - np.asarray(c0[0], float)) * u
    f = np.asarray(c0[1], float) + (np.asarray(c1[1], float) - np.asarray(c0[1], float)) * u
    return [tuple(p), tuple(f), (0.0, 0.0, 1.0)]


def s1_orbit(u):
    """S1's camera (pos, focal) at u in [0, 1] along its path."""
    f0, f1 = np.array([1500.0, -3000.0, 1500.0]), np.array([2000.0, -1700.0, 1250.0])
    az0, el0, d0 = -62.0, 34.0, 30000.0
    az1, el1, d1 = -149.6, 3.75, 5345.0
    return orbit(f0 + (f1 - f0) * u, az0 + (az1 - az0) * u, el0 + (el1 - el0) * u,
                 math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * u))


_S1_U = None


def s1_u(t):
    """u at t (0-10 s). The first cut eased u in time (quintic), which took the camera through the hanging services at
    5 m down to 2.3 m at 5.3 down to 2.4 m/s: near things swept across the frame at about 100 px a frame, enough to
    fail the general-flash check (flash_check.py, 5.3-7.0 s). Now the camera's speed follows a limit that grows with
    its height, k (0.6 + 0.8 (z - 1.6) + 2 (z - 5.5 when above 5.5)) m/s, from rest at 3 m/s2, smoothed over 0.25 s,
    with k set so the glide still takes 10 s: 29-42 % slower from 5 m down, faster high up (10 m/s at most, the view
    turning 22 deg/s at most), and still gliding at 0.7 m/s into the cut to S2a. The path and both ends are the same
    as before."""
    global _S1_U
    if _S1_U is None:
        us = np.linspace(0.0, 1.0, 4001)
        P = np.array([s1_orbit(u)[0] for u in us]) / 1000.0
        sl = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        S, z, ds = sl[-1], P[:, 2], np.diff(sl)

        def speeds(k):
            v = k * (0.6 + 0.8 * np.maximum(0.0, z - 1.6) + 2.0 * np.maximum(0.0, z - 5.5))
            return np.minimum(v, np.sqrt(2 * 3.0 * sl))

        def duration(k):
            v = speeds(k)
            return float(np.sum(ds / np.maximum(0.5 * (v[1:] + v[:-1]), 1e-6)))

        lo, hi = 0.05, 50.0
        for _ in range(60):
            k = 0.5 * (lo + hi)
            lo, hi = (k, hi) if duration(k) > 10.0 else (lo, k)
        v = speeds(k)
        tl = np.concatenate([[0.0], np.cumsum(ds / np.maximum(0.5 * (v[1:] + v[:-1]), 1e-6))])
        tg = np.linspace(0.0, 10.0, 3001)
        vt = np.interp(tg, tl * 10.0 / tl[-1], v)
        ker = np.exp(-0.5 * (np.arange(-75, 76) * (tg[1] - tg[0]) / 0.25) ** 2)
        vt = np.convolve(np.pad(vt, 75, mode="edge"), ker / ker.sum(), mode="valid")
        vt[0] = 0.0
        st = np.concatenate([[0.0], np.cumsum(0.5 * (vt[1:] + vt[:-1]) * np.diff(tg))])
        _S1_U = (tg, np.interp(st * S / st[-1], sl, us))
    tg, ut = _S1_U
    return float(np.interp(min(10.0, max(0.0, t)), tg, ut))


def s4_day(t):
    u = min(1.0, max(0.0, (t - 70.0) / 43.0))
    return 1095.0 * (math.exp(3 * u) - 1) / (math.exp(3) - 1)


# S2's close shots: (pos, focal) at the subshot's start and end (mm, world). Chosen from stills (animatic.py still).
S2_CAMS = {
    "S2a": [((1650.0, -3150.0, 1700.0), (330.0, -1250.0, 1080.0)), ((1450.0, -2950.0, 1620.0), (330.0, -1250.0, 1080.0))],
    "S2b": [((-1900.0, -3300.0, 1750.0), (-650.0, -1150.0, 1150.0)), ((-1650.0, -2900.0, 1650.0), (-650.0, -1150.0, 1150.0))],
    "S2c": [((-1700.0, -4700.0, 1050.0), (-3700.0, -1900.0, 1000.0)), ((-1900.0, -4500.0, 1000.0), (-3700.0, -1900.0, 1000.0))],
    "S2d": [((-900.0, -3000.0, 1650.0), (-1970.0, -1300.0, 1050.0)), ((-1050.0, -2800.0, 1580.0), (-1970.0, -1300.0, 1050.0))],
    "S2e": [((4600.0, -4700.0, 1900.0), (6700.0, -1500.0, 1150.0)), ((4800.0, -4500.0, 1850.0), (6700.0, -1500.0, 1150.0))],
    "S2f_edm": [((9700.0, -2900.0, 2900.0), (6600.0, -7000.0, 900.0)), ((9500.0, -3100.0, 2800.0), (6600.0, -7000.0, 900.0))],
    "S2f_test": [((5200.0, -3700.0, 1750.0), (3700.0, -1250.0, 1150.0)), ((5000.0, -3500.0, 1700.0), (3700.0, -1250.0, 1150.0))],
}


def shot_camera(shot, t):
    """[pos, focal, up] of the camera at t."""
    if shot == "S1":
        # from high over the room's open corner (the whole lab) down to an operator's eye height in the aisle's west
        # end, both Shuttles' openings in a three-quarter view (orbit parameters along u, the distance on a log scale;
        # u's timing from s1_u, slow where the camera is low)
        pos, focal = s1_orbit(s1_u(t))
        return [tuple(pos), tuple(focal), (0.0, 0.0, 1.0)]
    if shot.startswith("S2"):
        if shot == "S2f":
            key, t0, t1 = ("S2f_edm", 38.5, 41.5) if t < 41.5 else ("S2f_test", 41.5, 45.0)
        else:
            ss = [x for x in SHOTS["shots"][1]["subshots"] if x["id"] == shot][0]
            key, t0, t1 = shot, ss["start"], ss["end"]
        c0, c1 = S2_CAMS[key]
        return cam_lerp(c0, c1, ease((t - t0) / (t1 - t0)))
    if shot == "S3":
        u = (t - 45.0) / 25.0
        target = np.array([2800.0, -1750.0, 1000.0])
        pos, _ = orbit(target, -100.0, 30.0, 13000.0 * (1 - 0.03 * u))
        return [tuple(pos), tuple(aim_left(pos, target)), (0.0, 0.0, 1.0)]
    if shot == "S4":
        u = min(1.0, (t - 70.0) / 45.0)
        target = np.array([1200.0, -3300.0, 600.0])
        pos, _ = orbit(target, -68.0 + 10.0 * u, 37.0, 27500.0)
        return [tuple(pos), tuple(aim_left(pos, target)), (0.0, 0.0, 1.0)]
    # S5: a pull-back and rise from the Shuttles to a high wide of the whole room over 14 s, then a hold (it starts in
    # the aisle, 4 m from the openings, and rises before it backs over the south row)
    u = ease((t - 115.0) / 14.0)
    f0, f1 = np.array([1815.0, -1700.0, 1300.0]), np.array([1300.0, -3200.0, 900.0])
    foc = f0 + (f1 - f0) * u
    a = -100.0 + 30.0 * u
    e = 20.0 + 18.0 * ease(min(1.0, (t - 115.0) / 5.0))
    dd = math.exp(math.log(4200.0) + (math.log(29000.0) - math.log(4200.0)) * u)
    pos, _ = orbit(foc, a, e, dd)
    frac = 0.5 - 0.18 * ease((t - 115.0) / 3.0) if t < 130.5 else 0.5
    return [tuple(pos), tuple(aim_left(pos, foc, frac)), (0.0, 0.0, 1.0)]


class Program:
    def __init__(self, anim):
        import animate as A
        import vlm as V
        import warehouse as W
        self.anim, self.A, self.V, self.W = anim, A, V, W
        self.sc, self.L, self.units = anim.sc, anim.L, anim.units
        self.home = {k: [*V.SLOTS[A.HOME[k]]] for k in self.L.tray}
        self.q_park = np.radians(A.PARK_DEG)
        self.c_hold = c_hold()
        self.OFF = carrier_off(self.c_hold)
        self.docks = {k: W.dock_pose(k) for k in ("vlm", "vlm2", "aconity", "wire_edm", "ded", "sieve_cell",
                                                  "repowder", "fumehood")}
        self.chargers = [W.charger_pose(i) for i in range(len(W.CHARGERS))]
        sc = self.sc
        if CARRIER not in sc.gmat:
            for name, mesh, col, spec in carrier_meshes():
                sc.add(f"{CARRIER}/{name}", mesh, col, CARRIER, specular=spec)
        self.L.skin(1.0)(1.0)          # the Shuttles see-through: the trays in their slots show (vertical storage)
        self.init_extras()
        self.tracks: dict = {}         # shot -> [Track per unit]
        self.carrier: dict = {}        # shot -> [(t0, mode, arg)] mode: "tray" (key, 4x4 in the tray), "held" (unit), "off"
        self.trays_out: dict = {}      # shot -> {shuttle: tray key}
        self.loaded = None
        if TRACKS.exists():
            self.loaded = json.loads(TRACKS.read_text())
            self.trays_out = {k: {int(a): b for a, b in v.items()} for k, v in self.loaded["trays_out"].items()}
            self.carrier = {k: [(t0, m, (a[0], np.asarray(a[1], float)) if m == "tray" else a) for t0, m, a in v]
                            for k, v in self.loaded["carrier_segments"].items()}

    # ------------------------------------------------------------------------------------------ S4, S5 and extras
    S4_HOPS = {0: ["vlm", "aconity", "vlm", "ded", "vlm", "fumehood", "vlm", "packaging"],
               1: ["vlm2", "wire_edm", "vlm2", "instron_small", "vlm2", "machining", "vlm2", "glovebox"]}
    S4_PERIOD = {0: 0.70, 1: 0.80}
    LANE = -3900.0                 # the aisle's middle (it runs y -5400 to -2400)
    TRAIL = (0.62, 0.86, 0.96)     # robot paths: a light cyan, not either alloy's colour

    def init_extras(self):
        import pyvista as pv
        sc, L, W = self.sc, self.L, self.W
        self.trays_s1 = sorted(k for k in L.tray if L.unit.get(k, 1) == 1)
        self.trays_s2 = sorted(k for k in L.tray if L.unit.get(k, 1) == 2)
        if not hasattr(sc, "_dec18_lights"):
            lights = sc.pl.renderer.GetLights()
            lights.InitTraversal()
            sc._dec18_lights = []
            for _ in range(lights.GetNumberOfItems()):
                lt = lights.GetNextItem()
                sc._dec18_lights.append((lt, lt.GetIntensity(), tuple(lt.GetDiffuseColor())))
        self.lights = sc._dec18_lights
        # the S4 hops: (t, dock) per unit, and a trail for each hop (dock to the aisle, along it, to the next dock)
        self.hops = {}
        self.trails = []
        sc.soft = set(getattr(sc, "soft", set()))
        for i, seq in self.S4_HOPS.items():
            per = self.S4_PERIOD[i]
            hops = []
            t, k = 70.0 + 0.35 * i, 0
            while t < 113.0:
                hops.append((t, seq[k % len(seq)]))
                t += per
                k += 1
            self.hops[i] = hops
            for j in range(1, len(hops)):
                a, b = W.dock_pose(hops[j - 1][1]), W.dock_pose(hops[j][1])
                pts = np.array([[a[0], a[1], 12.0], [a[0], self.LANE + 150.0 * i, 12.0],
                                [b[0], self.LANE + 150.0 * i, 12.0], [b[0], b[1], 12.0]])
                tube = pv.lines_from_points(pts).tube(radius=70.0, n_sides=8).triangulate()
                name = f"dec18_trail/{i}/{j}"
                if name in sc.actors:              # (a reloaded program finds them already in the scene)
                    sc.set_mesh(name, tube)
                else:
                    sc.add(name, tube, self.TRAIL, f"dec18_trail_{i}_{j}", specular=0.0, ambient=0.6)
                sc.alpha[name] = 0.0
                sc.soft.add(name)
                self.trails.append((name, hops[j][0], i))
        # the atomizer's viewport glow (a stand-in for the melt) and the sieve stack's shake
        disk = pv.Cylinder(center=(-3850.0, -2058.0, 1180.0), direction=(0, -1, 0), radius=55.0, height=4.0,
                           resolution=32).triangulate()
        if "dec18_glow" not in sc.actors:
            sc.add("dec18_glow", disk, (1.0, 0.45, 0.10), "dec18_glow", specular=0.0, ambient=1.0, diffuse=0.2)
        # close up (S2c) the melt's glow is a warm light on the chamber's front instead (the chamber is the merged
        # mesh at about x -3990..-3700, y -2050..-1670, z 1010..1840; its door and sight glass face west, away from
        # the camera), close, narrow and falling off fast so the cabinets beside it stay as they are; up close the
        # disk reads as a balloon
        if not hasattr(sc, "_dec18_glow_light"):
            import vtk
            lt = vtk.vtkLight()
            sc.pl.renderer.AddLight(lt)
            sc._dec18_glow_light = lt
        lt = sc._dec18_glow_light
        lt.SetPositional(True)
        lt.SetPosition(-3700.0, -2300.0, 1350.0)
        lt.SetFocalPoint(-3845.0, -1860.0, 1300.0)
        lt.SetConeAngle(40.0)
        lt.SetExponent(2.0)
        lt.SetColor(1.0, 0.52, 0.18)
        lt.SetAttenuationValues(1.0, 0.0, 4.0e-6)
        lt.SetIntensity(0.0)
        self.glow_light = sc._dec18_glow_light
        sc.alpha["dec18_glow"] = 0.0
        sc.soft.add("dec18_glow")
        self.sieve_g = "wh_sieve:stack" if "wh_sieve:stack" in sc.gmat else None
        # the tensile tester's crosshead and upper jaws (on tray L), drawn pulling in S2f's test beat and late in S3
        self.pull_g = [g for g in ("L0_tensile_h:crosshead", "L0_tensile_h:jaw_u_f", "L0_tensile_h:jaw_u_b")
                       if g in sc.gmat]
        if not hasattr(sc, "_dec18_pull_m"):
            sc._dec18_pull_m = {g: np.array(sc.gmat[g], float) for g in self.pull_g}
        self.pull_m = sc._dec18_pull_m
        if self.sieve_g and not hasattr(sc, "_dec18_sieve_m"):
            sc._dec18_sieve_m = np.array(sc.gmat[self.sieve_g], float)
        self.sieve_m = getattr(sc, "_dec18_sieve_m", None)

    def extras_at(self, shot, t):
        sc = self.sc
        # day and night in S4, the way a long time-lapse shows them: a slow drift of the light, six cycles over the
        # shot (7.5 s each, day at both ends), not one a simulated day. Days pass at 4 to 80 a second here, and a cycle
        # a day pulsed the whole picture four or more times a second: on the 15 fps frames the brightest quarter of
        # the picture swung by about 0.1 in relative luminance, the size of change that counts as a flash, where
        # more than three flashes a second is the limit (flash_check.py)
        k, cool = 1.0, 0.0
        if shot == "S4":
            night = 0.5 * (1 - math.cos(2 * math.pi * (t - 70.0) / 7.5))
            k, cool = 1.0 - 0.24 * night, night
        for lt, i0, c0 in self.lights:
            lt.SetIntensity(i0 * k)
            lt.SetColor(c0[0] - 0.10 * cool, c0[1] - 0.03 * cool, c0[2])
        for name, th, i in self.trails:
            a = 0.0
            if shot == "S4" and t >= th:
                a = max(0.0, 1.0 - (t - th) / 2.4) * 0.85
            sc.alpha[name] = a
        glow = shot in ("S3", "S4")
        sc.alpha["dec18_glow"] = (0.75 + 0.25 * math.sin(2 * math.pi * 1.3 * t)) if glow else 0.0
        self.glow_light.SetIntensity((1.7 + 0.4 * math.sin(2 * math.pi * 1.3 * t)) if shot == "S2c" else 0.0)
        dx = 0.0
        if shot == "S2f" and t >= 41.5:
            dx = 30.0 * ease((t - 42.0) / 2.8)
        elif shot == "S3":
            dx = 30.0 * ease((t - 60.0) / 9.0)
        for g in self.pull_g:
            sc.gmat[g] = T((dx, 0.0, 0.0)) @ self.pull_m[g]
        if self.sieve_g:
            amp = 2.5 if shot in ("S2d", "S3") else 0.0
            off = (amp * math.sin(2 * math.pi * 11.0 * t), amp * math.cos(2 * math.pi * 8.5 * t), 0.0)
            sc.gmat[self.sieve_g] = T(off) @ self.sieve_m

    def s45_state(self, shot, t):
        """S4: trays cycle at both openings and the units hop between their Shuttle and the stations (dock poses
        from the repo's floor check), arms parked; S5: unit 0 at Shuttle 1 and unit 1 at Shuttle 2, trays B and L out."""
        W = self.W
        if shot == "S4":
            k1 = int(max(0.0, t - 70.0) // 0.9)
            k2 = int(max(0.0, t - 70.45) // 0.9)
            out = {1: self.trays_s1[k1 % len(self.trays_s1)], 2: self.trays_s2[k2 % len(self.trays_s2)]}
            self.set_trays(out)
            for i in (0, 1):
                key = self.S4_HOPS[i][0]
                for th, dk in self.hops[i]:
                    if t >= th:
                        key = dk
                self.units[i].set(W.dock_pose(key))
                self.units[i].robot.set(self.q_park, close=0.0)
        else:
            self.set_trays({1: "B", 2: "L"})
            self.units[0].set(W.dock_pose("vlm"))
            self.units[1].set(W.dock_pose("vlm2"))
            for u in self.units[:2]:
                u.robot.set(self.q_park, close=0.0)

    # ------------------------------------------------------------------------------------------ geometry
    def arm_xy(self, pose):
        x, y, hd = pose
        M = T((x, y, 0)) @ R((0, 0, 1), hd)
        return (M @ np.array([*self.A.ARM_LOCAL, 0.0, 1.0]))[:2]

    def tray_spot(self, tray, sx, sy, shuttle):
        """World pose of the carrier on `tray` presented at `shuttle`'s opening, at (sx, sy) in the tray (mm from its
        centre; -y is its front edge), the grip block's width along world y."""
        V = self.V
        yo, zo = V.SLOTS["open"]
        x0 = V.SHUTTLE_X[shuttle]
        return T((x0 + sx, yo + sy, zo + V.T_FLOOR + 0.5)) @ R((0, 0, 1), 90.0)

    def tcp_for(self, C, lift=0.0):
        """The TCP pose that holds a carrier at world pose C, `lift` mm higher."""
        return T((0, 0, lift)) @ C @ np.linalg.inv(self.OFF)

    def tray_reach(self, pose, dx, dz=360.0, into=230.0):
        _x = self.arm_xy(pose)[0]
        V = self.V
        yo, zo = V.SLOTS["open"]
        return self.A.down((_x + dx, yo - V.TRAY_D / 2 + into, zo + V.T_FLOOR + dz))

    def machine_reach(self, key, pose, dx=0.0, z=1150.0, short=150.0):
        import setup_lab as SL
        x, y, hd = pose
        M = T((x, y, 0)) @ R((0, 0, 1), hd)
        ax, ay = self.arm_xy(pose)
        b = np.array(SL._bounds_of(self.sc, self.anim.F.groups[key]), float)
        side = (M[:2, :2] @ np.array([0.0, 1.0]))
        face = b[2] if side[1] > 0 else b[3]
        gap = abs(face - ay) - short
        return self.A.down((ax + dx * (1 if side[1] > 0 else -1), ay + side[1] * max(80.0, gap), z))

    def look(self, key):
        tx, ty = self.W.target_xy(key)
        return self.A.down(np.array([tx, ty, self.W.TARGET_Z + 330.0]), spin=0.0)

    # ------------------------------------------------------------------------------------------ state
    def set_trays(self, out: dict):
        """out: {shuttle: tray key at its opening}; every other tray in its home slot."""
        L, V, A = self.L, self.V, self.A
        for k in L.tray:
            L.tray[k] = list(self.home[k])
            L.where[k] = A.HOME[k]
        for sh, k in out.items():
            if k is not None:
                L.tray[k] = [*V.SLOTS["open"]]
                L.where[k] = "open"
        L.use(1)
        L.lift_z, L.shutter = A.LIFT_HOME, 1.0 if out.get(1) else 0.0
        L.other = dict(lift_z=A.LIFT_HOME, shutter=1.0 if out.get(2) else 0.0)
        L.apply_state()

    def carrier_state(self, shot, t):
        segs = self.carrier.get(shot, [])
        mode, arg = "off", None
        for t0, m, a in segs:
            if t >= t0:
                mode, arg = m, a
        return mode, arg

    def set_carrier(self, mode, arg, held_by=None):
        sc = self.sc
        for rb in [u.robot for u in self.units]:
            if rb.held is not None and rb.held[0] == CARRIER:
                rb.held = None
        names = [n for n, g in sc.group_of.items() if g == CARRIER]
        if mode == "off":
            sc.parent.pop(CARRIER, None)
            for n in names:
                sc.alpha[n] = 0.0
            return
        for n in names:
            sc.alpha[n] = 1.0
        if mode == "tray":
            key, rel = arg
            sc.parent[CARRIER] = f"tray_{key}"
            sc.gmat[CARRIER] = np.asarray(rel, float)
        elif mode == "held":
            rb = self.units[arg].robot
            sc.parent.pop(CARRIER, None)
            sc.gmat[CARRIER] = rb.tcp_world() @ self.OFF
            rb.held = (CARRIER, self.OFF.copy())
        elif mode == "world":
            sc.parent.pop(CARRIER, None)
            sc.gmat[CARRIER] = np.asarray(arg, float)

    def note_events(self, prev, cur, n):
        """The carrier's grasps and releases as robot events (frame, what, group, where from or to), which the
        repo's auditor reads to allow the gripper's and the carrier's touches when they are taken and let go."""
        if cur[0] == "held" and (prev is None or prev[0] != "held"):
            src = f"tray_{prev[1][0]}" if prev is not None and prev[0] == "tray" else None
            self.units[cur[1]].robot.events.append((n, "grasp", CARRIER, src))
        if prev is not None and prev[0] == "held" and cur[0] != "held":
            dst = f"tray_{cur[1][0]}" if cur[0] == "tray" else None
            self.units[prev[1]].robot.events.append((n, "release", CARRIER, dst))

    def tray_rel(self, key, C):
        """C (world) in tray `key`'s frame, with the scene's trays as they stand now."""
        return np.linalg.inv(self.sc.world(f"tray_{key}")) @ C

    def set_units(self, shot, t):
        tr = self.tracks.get(shot)
        loaded = self.loaded["units"] if self.loaded else None
        f = int(round(t * FPS))
        for i, u in enumerate(self.units[:2]):
            if loaded is not None and 0 <= f < len(loaded[i]["q_rad"]):
                u.set(tuple(loaded[i]["base"][f]))
                u.robot.set(np.asarray(loaded[i]["q_rad"][f], float), close=loaded[i]["grip"][f])
            elif tr is not None:
                u.set(tr[i].pose(t))
                u.robot.set(tr[i].q(t), close=tr[i].close(t))
            else:
                u.set(self.chargers[i])
                u.robot.set(self.q_park, close=0.0)

    def at(self, t: float):
        shot = shot_at(t)
        if shot in ("S4", "S5"):
            self.s45_state(shot, t)
            self.sc.apply()
            self.set_carrier("off", None)
        else:
            self.set_trays(self.trays_out.get(shot, {}))
            self.set_units(shot, t)
            self.sc.apply()
            mode, arg = self.carrier_state(shot, t)
            self.set_carrier(mode, arg)
        self.extras_at(shot, t)
        self.camera(shot, t)
        self.sc.apply()
        return shot

    def camera(self, shot, t):
        self.sc.cam = shot_camera(shot, t)
        self.sc.view_angle = VIEW_ANGLE

    # ------------------------------------------------------------------------------------------ the plan
    def arm_move(self, shot, i, t0, secs, target, label, held=False):
        """Plan unit i's arm from where it is at t0 to `target` (a TCP pose or joint angles) with the scene as it
        stands at t0, the carrier held if `held`; appended to the shot's track."""
        tr = self.tracks[shot][i]
        self.at(t0)
        rb = tr.unit.robot
        q0 = tr.q(t0)
        rb.set(q0, close=tr.close(t0))
        if held:
            self.set_carrier("held", i)
        self.sc.apply()
        try:
            up = rb.joint_to(q1=target) if np.ndim(target) == 1 else rb.joint_to(Tw=target)
        except Exception as e:                             # noqa: BLE001
            print(f"plan {shot} unit{i} {label} at {t0:.2f}: no move ({e!r})", flush=True)
            self.log.append(dict(shot=shot, unit=i, t0=t0, label=label, ok=False, why=repr(e)))
            return t0
        path = [np.asarray(q0, float)]
        for k in range(1, 25):
            up(k / 24)
            path.append(np.asarray(rb.q, float).copy())
        if not np.all(np.isfinite(path[-1])):
            self.log.append(dict(shot=shot, unit=i, t0=t0, label=label, ok=False, why="no IK"))
            return t0
        pl = rb.plans[-1] if rb.plans else {}
        tr.arms.append((t0, t0 + secs, path, label))
        self.log.append(dict(shot=shot, unit=i, t0=round(t0, 3), t1=round(t0 + secs, 3), label=label, ok=True,
                             planned=pl.get("planned", pl.get("rrt", None)), held=held))
        return t0 + secs

    def grip(self, shot, i, t0, secs, c1):
        tr = self.tracks[shot][i]
        tr.grips.append((t0, t0 + secs, tr.close(t0), c1))
        return t0 + secs

    def plan(self, which=("S1", "S2a", "S2b", "S2e", "S2f", "S3")):
        """The units' moves in S1-S3 (S2c and S2d have no arm in frame: the units hold where S2b and S2e put them)."""
        self.log = []
        self.loaded = None             # plan against the tracks being built, never an earlier arm_tracks.json
        d = self.docks
        u0, u1 = self.units[0], self.units[1]
        ch = self.c_hold
        P_store = self.tray_spot("B", 1060.0, -365.0, 1)
        P_dose = self.tray_spot("B", 690.0, -365.0, 1)
        P_tens = self.tray_spot("L", 780.0, -300.0, 2)
        self.spots = dict(store=P_store, dose=P_dose, tensile=P_tens)
        park = self.q_park
        # the carry pose: the carrier over the MiR's back half, 120 mm over the cabinet
        self.carry_q = None

        def carry_q(pose, i):
            M = T((pose[0], pose[1], 0)) @ R((0, 0, 1), pose[2])
            for lx, ly, z in ((-250.0, 130.0, 1050.0), (-200.0, 60.0, 1100.0), (0.0, -120.0, 1150.0),
                              (-300.0, 0.0, 1150.0)):
                p = M @ np.array([lx, ly, 0.0, 1.0])
                C = T((p[0], p[1], z - PAD_AT)) @ R((0, 0, 1), pose[2] + 90.0)
                Tw = self.tcp_for(C)
                rb = self.units[i].robot
                import collide
                Tb = np.linalg.inv(self.sc.world(rb.root)) @ Tw
                cands = collide.ik_all(rb.model, Tb, park)
                if cands:
                    return Tw
            return None

        # ---------------- S1: unit 0 at Shuttle 1, tray B out; the arm takes the carrier from its place on the tray
        if "S1" in which:
            s = "S1"
            self.trays_out[s] = {1: "B"}
            self.tracks[s] = [Track(u0, d["vlm"], park), Track(u1, self.chargers[1], park)]
            self.at(0.0)
            self.carrier[s] = [(0.0, "tray", ("B", self.tray_rel("B", P_store)))]
            t = self.arm_move(s, 0, 1.2, 2.6, self.tcp_for(P_store, 140.0), "over the carrier")
            t = self.arm_move(s, 0, t + 0.2, 1.1, self.tcp_for(P_store), "down to it")
            t = self.grip(s, 0, t + 0.1, 0.5, ch)
            self.carrier[s].append((t, "held", 0))
            t = self.arm_move(s, 0, t + 0.15, 1.0, self.tcp_for(P_store, 140.0), "lift", held=True)
            t = self.arm_move(s, 0, t + 0.1, 1.6, self.tcp_for(P_dose, 160.0), "carry toward the doser", held=True)
        # ---------------- S2a: dose. The carrier set down beside the doser, the arm clear above it
        if "S2a" in which:
            s = "S2a"
            self.trays_out[s] = {1: "B"}
            q_start = self.tracks["S1"][0].q(9.99) if "S1" in self.tracks else park
            self.tracks[s] = [Track(u0, d["vlm"], q_start, ch), Track(u1, self.chargers[1], park)]
            self.carrier[s] = [(10.0, "held", 0)]
            t = self.arm_move(s, 0, 10.4, 1.4, self.tcp_for(P_dose), "set it down", held=True)
            t = self.grip(s, 0, t + 0.1, 0.5, 0.0)
            self.at(t)
            self.carrier[s].append((t, "tray", ("B", self.tray_rel("B", P_dose))))
            # (it then waits over the carrier while the doser fills the cups: a reach up over the doser put the
            # forearm into the opening's header, the audit's first pass)
            self.arm_move(s, 0, t + 0.15, 1.2, self.tcp_for(P_dose, 220.0), "clear of it")
        # ---------------- S2b: press. The carrier stays by the doser; the arm tends the vacuum press's die
        if "S2b" in which:
            s = "S2b"
            self.trays_out[s] = {1: "B"}
            q_start = self.tracks["S2a"][0].q(15.99) if "S2a" in self.tracks else park
            self.tracks[s] = [Track(u0, d["vlm"], q_start), Track(u1, self.chargers[1], park)]
            self.at(16.0)
            self.carrier[s] = [(16.0, "tray", ("B", self.tray_rel("B", P_dose)))]
            die = self.sc.world("vp_shuttle") if "vp_shuttle" in self.sc.gmat else None
            import setup_lab as SL
            b = np.array(SL._bounds_of(self.sc, [n for n, g in self.sc.group_of.items() if g == "vp_shuttle"]))
            cx, cy, top = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[5]
            t = self.arm_move(s, 0, 16.15, 2.3, self.A.down((cx, cy, top + 190.0)), "over the press's die")
            t = self.arm_move(s, 0, t + 0.15, 0.8, self.A.down((cx, cy, top + 60.0)), "down to the die")
            t = self.grip(s, 0, t + 0.05, 0.4, 0.35)
            t = self.grip(s, 0, t + 0.2, 0.4, 0.0)
            self.arm_move(s, 0, t + 0.1, 0.85, self.A.down((cx, cy, top + 190.0)), "up from the die")
            self.press_die = dict(group="vp_shuttle", bounds=b.tolist(), had=die is not None)
        # ---------------- S2c, S2d: atomize, sieve. No arm in frame: unit 0 waits at Shuttle 1 as S2b left it, unit 1
        # on its charger (a jump onto the charger at the cut read as a new contact with the charger's plates)
        for s in [x for x in ("S2c", "S2d") if x in which or "S2b" in which]:
            q_end = self.tracks["S2b"][0].q(21.49) if "S2b" in self.tracks else park
            self.trays_out[s] = {1: "B"}
            self.tracks[s] = [Track(u0, d["vlm"], q_end), Track(u1, self.chargers[1], park)]
            self.carrier[s] = [(0.0, "tray", ("B", self.tray_rel("B", P_dose)))]
        # ---------------- S2e: print. Unit 0 at the Aconity's dock with the carrier: the camera check, then a reach
        if "S2e" in which:
            s = "S2e"
            self.trays_out[s] = {}
            self.tracks[s] = [Track(u0, d["aconity"], park, ch), Track(u1, self.chargers[1], park)]
            self.at(32.5)
            Tc = carry_q(d["aconity"], 0)
            self.carry_T = Tc
            self.carrier[s] = [(32.5, "held", 0)]
            if Tc is not None:
                self.tracks[s][0].q0 = self._solve(s, 0, Tc, held=True)
            # (durations keep every joint under the UR10e's rated speeds: 120 deg/s base and shoulder, 180 the rest)
            t = self.arm_move(s, 0, 32.7, 2.2, self.look("aconity"), "camera check on the target post", held=True)
            self.arm_move(s, 0, t + 0.2, 1.9, self.machine_reach("aconity", d["aconity"]),
                          "to the printer's door", held=True)
        # ---------------- S2f: cut, prepare, test. 38.5-41.5 the wire EDM (no arm: no gripper-down pose reaches
        # its face from the dock, as overview_speed found), 41.5-45 unit 1 at Shuttle 2 tending tray L (tensile)
        if "S2f" in which:
            s = "S2f"
            self.trays_out[s] = {2: "L"}
            self.tracks[s] = [Track(u0, d["aconity"], park), Track(u1, d["vlm2"], park)]
            self.carrier[s] = [(38.5, "off", None)]
            t = self.arm_move(s, 1, 41.5, 1.2, self.tray_reach(d["vlm2"], 250.0, dz=360.0), "over the tensile tester")
            t = self.arm_move(s, 1, t + 0.2, 1.2, self.tray_reach(d["vlm2"], 0.0, dz=360.0), "along it")
        # ---------------- S3: unit 0 takes the carrier from tray B at Shuttle 1 to tray L at Shuttle 2 (the tensile
        # station) and backs home; unit 1 works at the Aconity
        if "S3" in which:
            s = "S3"
            self.trays_out[s] = {1: "B", 2: "L"}
            self.tracks[s] = [Track(u0, d["vlm"], park), Track(u1, d["aconity"], park)]
            self.at(45.0)
            self.carrier[s] = [(45.0, "tray", ("B", self.tray_rel("B", P_dose)))]
            t = self.arm_move(s, 0, 45.4, 1.8, self.tcp_for(P_dose, 140.0), "over the carrier")
            t = self.arm_move(s, 0, t + 0.15, 0.9, self.tcp_for(P_dose), "down to it")
            t = self.grip(s, 0, t + 0.1, 0.45, ch)
            self.carrier[s].append((t, "held", 0))
            t = self.arm_move(s, 0, t + 0.1, 0.9, self.tcp_for(P_dose, 140.0), "lift", held=True)
            Tc = carry_q(d["vlm"], 0)
            t = self.arm_move(s, 0, t + 0.1, 1.8, Tc if Tc is not None else park, "carry pose", held=True)
            r = Route(d["vlm"], [(1800.0, -1932.0), d["vlm2"][:2]], speedup=1.6, end_heading=d["vlm2"][2])
            self.tracks[s][0].drives.append((t + 0.15, r))
            t = t + 0.15 + r.secs
            t = self.arm_move(s, 0, t + 0.15, 1.8, self.tcp_for(P_tens, 140.0), "over tray L", held=True)
            t = self.arm_move(s, 0, t + 0.1, 0.9, self.tcp_for(P_tens), "set it down", held=True)
            t = self.grip(s, 0, t + 0.1, 0.45, 0.0)
            self.at(t)
            self.carrier[s].append((t, "tray", ("L", self.tray_rel("L", P_tens))))
            t = self.arm_move(s, 0, t + 0.1, 0.9, self.tcp_for(P_tens, 200.0), "clear of it")
            t = self.arm_move(s, 0, t + 0.1, 1.5, park, "park")
            back = Route(d["vlm2"], [(1830.0, -1932.0), d["vlm"][:2]], speedup=1.6, end_heading=d["vlm"][2],
                         reverse_first=True, reverse_last=True)
            if t + 0.2 + back.secs < 69.5:
                self.tracks[s][0].drives.append((t + 0.2, back))
            self.s3_unit0_end = t + 0.2 + back.secs
            # unit 1 at the Aconity: camera check, reach, camera check, reach, park
            t = self.arm_move(s, 1, 45.6, 1.6, self.look("aconity"), "camera check")
            t = self.arm_move(s, 1, t + 0.3, 1.9, self.machine_reach("aconity", d["aconity"]), "to the door")
            t = self.arm_move(s, 1, t + 4.0, 1.6, self.machine_reach("aconity", d["aconity"], dx=-150.0),
                              "along the door")
            t = self.arm_move(s, 1, t + 4.0, 1.6, self.look("aconity"), "camera check")
            self.arm_move(s, 1, t + 3.0, 1.8, park, "park")
        return self.log

    def _solve(self, shot, i, Tw, held=False):
        """A collision-free IK branch for Tw with unit i where its track starts (the parked pose if none)."""
        import collide
        tr = self.tracks[shot][i]
        rb = tr.unit.robot
        tr.unit.set(tr.pose0)
        rb.set(tr.q0, close=tr.close0)
        if held:
            self.set_carrier("held", i)
        self.sc.apply()
        Tb = np.linalg.inv(self.sc.world(rb.root)) @ Tw
        cands = collide.ik_all(rb.model, Tb, self.q_park)
        chk = rb.checker()
        world = chk.snapshot()
        for q in cands:
            if not chk.collisions(q, rb.close, world, chk.touching(q, rb.close, world)):
                return q
        return cands[0] if cands else self.q_park

    def reference(self, shots=("S1", "S2a", "S2b", "S2c", "S2d", "S2e", "S2f", "S3"), f0=0, f1=2100):
        """The plan sampled at 30 fps: per unit base pose, joints and grip; the carrier's mode and world pose."""
        out = dict(fps=FPS, frames=[f0, f1], units=[dict(base=[], q=[], grip=[]) for _ in range(2)], carrier=[],
                   shots=[], log=self.log, c_hold=self.c_hold, off=self.OFF.tolist())
        for f in range(f0, f1):
            t = f / FPS
            s = shot_at(t)
            out["shots"].append(s)
            tr = self.tracks.get(s)
            for i in range(2):
                if tr is None:
                    pose, q, c = self.chargers[i], self.q_park, 0.0
                else:
                    pose, q, c = tr[i].pose(t), tr[i].q(t), tr[i].close(t)
                out["units"][i]["base"].append([round(float(v), 3) for v in pose])
                out["units"][i]["q"].append([round(float(v), 6) for v in q])
                out["units"][i]["grip"].append(round(float(c), 4))
            mode, arg = self.carrier_state(s, t)
            out["carrier"].append(dict(mode=mode, unit=arg if mode == "held" else None,
                                       tray=arg[0] if mode == "tray" else None))
        out["trays_out"] = {k: {str(a): b for a, b in v.items()} for k, v in self.trays_out.items()}
        out["carrier_segments"] = {k: [[round(t0, 4), m, [a[0], np.round(a[1], 4).tolist()] if m == "tray" else a]
                                       for t0, m, a in v] for k, v in self.carrier.items()}
        out["spots"] = {k: np.round(v, 3).tolist() for k, v in self.spots.items()}
        out["carry_T"] = None if getattr(self, "carry_T", None) is None else np.round(self.carry_T, 3).tolist()
        REF.parent.mkdir(parents=True, exist_ok=True)
        REF.write_text(json.dumps(out))
        return dict(frames=f1 - f0, path=str(REF))
