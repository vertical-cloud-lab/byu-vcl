"""The vertical lab at any time t of the v2 Dec 18 video (issue 577): the lab and close-up shots L1-L6, Y1-Y3 and C1-C2
of shots_v2.json, posed for ``ProgramV2(anim).at(t)``. The other shots (W1-W3, H1, H2, the real SEM image in L6) are 2D
and come from graphics_v2.py and network_v2.py.

Run it in v1's scene server (../video-dec18/animatic.py serve; the scene builds once, in about 5 minutes):

    cd ../video-dec18
    python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"../video-dec18-v2\"); import importlib, program_v2 as P2; importlib.reload(P2); A.program = P2.ProgramV2(A)"}'
    python3 animatic.py send '{"cmd":"render","t0":75.5,"t1":115.3,"fps":30,"out":"/tmp/v2/lab"}'

The ORC session's recorder (unreal/record_dec18.py) can take it the same way: at(t) sets every Scene actor (mesh,
group matrix, visibility, opacity, colour) and the camera. Two things the Scene does not hold are on the program, as in
v1: ``light_k`` and ``light_tint`` (the day and night factor put on VTK's light kit) and ``glow_light``.

What it reuses
* v1's Program (shots_program.py): trays, units, the UR10e arms (arm_tracks.json, MuJoCo Menagerie's UR10e along the
  repo planner's paths) and the sample carrier, run on v1's own clock through a time map per shot (V1_CLOCK);
  v1's time-lapse (trays cycling, units hopping between docks, fading trails) for Y2 and Y3.
* the repo's own models: the vacuum press's state (alloy_press.VacPress: the shuttle, the ram's stroke, the ejector)
  and the sieve rig's joints (instruments_char.sieve: the stack's throw, each size class falling to its sieve).

What it adds (actors named v2_*)
* L1: the powder falling into the carrier's cups and the cups filling. A stand-in: the lab's doser doses into a vial on
  its own shuttle, inside the enclosure, where no camera sees it.
* L2: the charge, ejected from the die after the stroke.
* four close-up sets, built 60 m east of the room where no lab shot sees them, each inside a dark dome:
  the ultrasonic atomizer in cutaway (L3), one build plate with every print type growing under a laser spot (L5),
  the wire EDM cutting the parts free (L6) and a sub-size E8 bar pulled until it necks and breaks (L6).
* Y1: the room built out group by group (the Shuttles, then the floor stations, then the robots), by day.
* a camera path for every shot, each one continuous move.

Units mm, degrees and seconds of the video, in the scene's world frame.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V1 = HERE.parent / "video-dec18"
VL = HERE.parent
for p in (str(V1), str(VL)):
    if p not in sys.path:
        sys.path.insert(0, p)

import shots_program as P1  # noqa: E402
from scene import R, T  # noqa: E402

SHOTS = json.loads((HERE / "shots_v2.json").read_text())
FPS = 30
W_PX, H_PX = 1920, 1080
VIEW_ANGLE = 30.0
ASPECT = 16.0 / 9.0

LAB_SHOTS = ("L1", "L2", "L3", "L4", "L5", "L6", "Y1", "Y2", "Y3", "C1", "C2")
SPAN = {s["id"]: (s["start"], s["end"]) for s in SHOTS["shots"]}

# v1's clock in each lab shot: (v2 start, v1 time at that start, v1 end clamp). The arms, the carrier and the trays
# play v1's frames from arm_tracks.json at v1 time t1 = v1_start + (t - v2_start), held at the clamp.
V1_CLOCK = {
    "L1": (75.5, 9.6, 16.0, "S2a"),      # unit 0 carries the carrier to tray B and sets it down by the doser (12.4 s)
    "L2": (81.9, 16.0, 21.45, "S2b"),    # the press, on the same tray
    "L3": (86.5, 21.5, 27.45, "S2c"),    # (the lab keeps running while the close-up set is on screen)
    "L4": (93.5, 27.5, 32.45, "S2d"),    # the sieve
    "L5": (98.5, 32.5, 38.45, "S2e"),
    "L6": (108.5, 38.5, 44.95, "S2f"),
}

# the close-up sets, far east of the room (it spans x -13 m .. 13 m) and hidden outside their own shots
SET_AT = {"atom": np.array([60000.0, 0.0, 0.0]), "plate": np.array([60000.0, 8000.0, 0.0]),
          "edm": np.array([60000.0, 16000.0, 0.0]), "pull": np.array([60000.0, 24000.0, 0.0])}
SET_SHOT = {"atom": ("L3",), "plate": ("L5",), "edm": ("L6a",), "pull": ("L6b",)}
# L6: the EDM beat, the tensile beat, then the real SEM image (2D). The narration says "break" at about 114.0 s and
# "a microscope" at 114.7-115.4 s, so the bar breaks at 114.1 s and the SEM image comes in at 115.3 s.
L6_EDM_END, L6_PULL_END = 111.8, 115.3
PLATE_TOP = SET_AT["plate"] + np.array([0.0, 0.0, 900.0])          # L5: the build plate's top centre
# L5: where each part type's label points (plate coordinates, mm; the plate's top at z=0)
PLATE_ANCHORS = {"single_tracks": (-12.0, 71.0, 1.0), "thin_walls": (-6.5, 37.0, 22.0), "cubes": (-46.0, 32.0, 5.0),
                 "artifact": (40.0, 47.0, 11.0), "e8_bars": (0.0, -56.0, 6.0)}

# colours (linear 0-1), the scene's own where it has one
STEEL = (0.70, 0.71, 0.73)
DARK_STEEL = (0.30, 0.32, 0.35)
STAINLESS = (0.62, 0.64, 0.67)
ALUMINA = (0.86, 0.84, 0.79)
COPPER = (0.78, 0.45, 0.25)
TITANIUM = (0.55, 0.57, 0.60)
POWDER = (0.72, 0.73, 0.76)
PART = (0.80, 0.81, 0.83)            # as-printed aluminum, a little brighter than the plate
HOT = (1.00, 0.58, 0.16)
WARM = (0.85, 0.30, 0.10)
COOL = (0.70, 0.72, 0.75)
DOME = (0.11, 0.13, 0.17)
BRASS = (0.80, 0.66, 0.32)
SPARK = (0.75, 0.88, 1.00)
BEAM = (1.00, 0.93, 0.70)


# ------------------------------------------------------------------------------------------------------- helpers
def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def ramp(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return min(1.0, max(0.0, (t - t0) / (t1 - t0)))


def shot_v2(t):
    for s in SHOTS["shots"]:
        if s["start"] <= t < s["end"]:
            return s["id"]
    return SHOTS["shots"][-1]["id"]


def beat(shot, t):
    """L6 has three beats: the EDM (a close-up set), the tensile test (a set) and the real SEM image (2D)."""
    if shot == "L6":
        return "L6a" if t < L6_EDM_END else ("L6b" if t < L6_PULL_END else "L6c")
    return shot


def orbit(focus, az, el, dist):
    a, e = math.radians(az), math.radians(el)
    f = np.asarray(focus, float)
    return f + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]), f


def aim_frac(pos, target, frac):
    """The focal point that puts `target` at `frac` of the frame's width (0.5 the centre)."""
    return P1.aim_left(pos, target, frac=frac)


def cam(pos, focal):
    return [tuple(float(v) for v in pos), tuple(float(v) for v in focal), (0.0, 0.0, 1.0)]


def lerp(a, b, u):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u


def project(camera, pts, va=VIEW_ANGLE, w=W_PX, h=H_PX):
    """Pixel coordinates (x right, y down) of world points under camera [pos, focal, up]; NaN behind the camera."""
    pos, foc, up = (np.asarray(c, float) for c in camera)
    f = foc - pos
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    p = np.atleast_2d(np.asarray(pts, float)) - pos
    z = p @ f
    k = (h / 2) / math.tan(math.radians(va) / 2)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = w / 2 + k * (p @ r) / z
        y = h / 2 - k * (p @ u) / z
    x[z <= 1e-6] = np.nan
    y[z <= 1e-6] = np.nan
    return np.stack([x, y], axis=1)


def _pv():
    import pyvista as pv
    return pv


def box(x0, x1, y0, y1, z0, z1):
    return _pv().Box((x0, x1, y0, y1, z0, z1)).triangulate()


def cylz(cx, cy, z0, z1, r, res=48, cap=True):
    pv = _pv()
    return pv.Cylinder(center=(cx, cy, (z0 + z1) / 2), direction=(0, 0, 1), radius=r, height=z1 - z0,
                       resolution=res, capping=cap).triangulate()


def merge(ms):
    ms = [m for m in ms if m is not None and m.n_points]
    if not ms:
        return _pv().PolyData()
    out = ms[0].copy()
    for m in ms[1:]:
        out = out.merge(m)
    return out


def extrude_outline(xy, z0, z1):
    """A prism from a simple (possibly concave) outline in the xy plane."""
    pv = _pv()
    xy = np.asarray(xy, float)
    n = len(xy)
    pts = np.c_[xy, np.full(n, z0)]
    face = pv.PolyData(pts, faces=np.r_[n, np.arange(n)]).triangulate()
    return face.extrude((0, 0, z1 - z0), capping=True).triangulate().clean()


def dogbone_outline(L=100.0, grip_w=10.0, grip_l=30.0, gauge_w=6.0, fillet=6.0, n=10):
    """ASTM E8 sub-size flat specimen, half-outline swept around: length along x, centred on 0 (mm)."""
    half = []
    xg = L / 2 - grip_l                      # where the grip section ends (the fillet starts)
    half.append((-L / 2, -grip_w / 2))
    half.append((-xg, -grip_w / 2))
    for i in range(1, n + 1):                # the fillet from grip width down to gauge width
        a = i / n * math.pi / 2
        half.append((-xg + fillet * math.sin(a), -gauge_w / 2 - (grip_w - gauge_w) / 2 * math.cos(a)))
    bottom = half + [(xg - fillet * math.sin(i / n * math.pi / 2),
                      -gauge_w / 2 - (grip_w - gauge_w) / 2 * math.cos(i / n * math.pi / 2)) for i in range(n, 0, -1)]
    bottom += [(xg, -grip_w / 2), (L / 2, -grip_w / 2)]
    top = [(x, -y) for x, y in reversed(bottom)]
    return bottom + top


def spheres(pts, r, res=8):
    """One mesh of small spheres at pts (an (n, 3) array)."""
    pv = _pv()
    pts = np.asarray(pts, float).reshape(-1, 3)
    if not len(pts):
        return pv.PolyData(np.zeros((1, 3)))          # a lone point, hidden by alpha
    s = pv.Sphere(radius=r, theta_resolution=res, phi_resolution=max(4, res - 2))
    return pv.PolyData(pts).glyph(geom=s, scale=False, orient=False)


# ---------------------------------------------------------------------------------------------------- the program
class ProgramV2:
    def __init__(self, anim, alpha0=None):
        """alpha0: the visibility of every actor as built, when the scene has already been posed (a program
        reloaded into a running server passes the one before it: ``ProgramV2(A, A.program.alpha0)``)."""
        self.anim = anim
        self.sc = sc = anim.sc
        self.p1 = P1.Program(anim)             # v1: trays, units, arms, carrier, the time-lapse, the lights
        # the Meltio cell's panels and frame share their top at z 3000 mm; from the high wide (27.5 m) they z-fought, and
        # a black rim flickered on the box nearest the camera in Y1-Y3 (127-155 s). 8 mm up settles it (sub-pixel there)
        if "wh_meltio_cell:body/r8s_panel1" in sc.actors:
            sc.actors["wh_meltio_cell:body/r8s_panel1"].SetPosition(0.0, 0.0, 8.0)
        self.vp = getattr(anim, "vp", None)
        self.vp_st0 = dict(self.vp.st) if self.vp is not None else None
        self.sieve = anim.F.rigs.get("sieve_cell") if hasattr(anim, "F") else None
        self.sieve_v0 = dict(self.sieve.v) if self.sieve is not None else None
        self.light_k, self.light_tint = 1.0, 0.0
        self.glow_light = self.p1.glow_light
        self.names: dict[str, list] = {}       # set -> actor names (shown only in its beat)
        self._build_doser()
        self._build_press()
        self._build_atomizer()
        self._build_plate()
        self._build_edm()
        self._build_pull()
        self._classify_buildout()
        sc.apply()
        # every actor's visibility as built, restored at the start of at(t); the scene keeps the first one it saw
        store = sc.__dict__.setdefault("_v2_alpha0", dict(alpha0) if alpha0 else {})
        for n, a in sc.alpha.items():
            store.setdefault(n, a)
        for key in self.names:                  # the v2 actors start hidden whatever the last pose left
            for n in self.names[key]:
                store[n] = 0.0 if not n.startswith(("v2_press", "v2_doser")) else store.get(n, 0.0)
        self.alpha0 = dict(store)
        self.color0 = {k: v for k, v in sc.color.items()}

    # ------------------------------------------------------------------------------------------------ building
    def _add(self, setname, name, mesh, color, group, **kw):
        sc = self.sc
        if name in sc.actors:
            sc.set_mesh(name, mesh)
        else:
            sc.add(name, mesh, color, group, **kw)
        sc.color[name] = color
        self.names.setdefault(setname, []).append(name)
        return name

    def _dome(self, key):
        pv = _pv()
        c = SET_AT[key]
        dome = pv.Sphere(radius=6000.0, center=tuple(c), theta_resolution=48, phi_resolution=32).triangulate()
        floor = pv.Disc(center=tuple(c + (0, 0, -0.5)), inner=0.0, outer=5900.0, c_res=96).triangulate()
        self._add(key, f"v2_{key}/dome", dome, DOME, f"v2_{key}_static", specular=0.0, ambient=0.35, diffuse=0.25)
        self._add(key, f"v2_{key}/floor", floor, (0.16, 0.17, 0.20), f"v2_{key}_static", specular=0.05,
                  ambient=0.3, diffuse=0.6)

    def _build_doser(self):
        """L1: the powder stream and the cups filling. The carrier's cups (v1's dec18_carrier) are 26 mm across, at
        +-62 mm along the grip's length and +-28 mm across it; the stream falls 90 mm from a spout on a bracket
        off the doser's front (a stand-in, see the docstring)."""
        sc = self.sc
        self.cups = [n for n in sc.actors if n.startswith(f"{P1.CARRIER}/powder")]
        pv = _pv()
        self._add("doser", "v2_doser/stream", cylz(0, 0, 0, 1, 1.6, res=12), POWDER, "v2_doser_stream",
                  specular=0.1)
        self._add("doser", "v2_doser/spout", merge([cylz(0, 0, 0, 40, 7.0, res=24),
                                                    pv.Cone(center=(0, 0, -6), direction=(0, 0, 1), height=12,
                                                            radius=7.0, resolution=24).triangulate()]),
                  STAINLESS, "v2_doser_spout", specular=0.5)
        self._add("doser", "v2_doser/bracket", box(-4, 4, -4, 4, 0, 1), STAINLESS, "v2_doser_bracket", specular=0.4)
        for n in self.names["doser"]:
            sc.alpha[n] = 0.0

    def _build_press(self):
        """L2: the charge (an Al cup, 19 mm across, pressed powder in it) the ejector lifts out of the die."""
        self._add("press", "v2_press/charge", merge([cylz(0, 0, 0, 24, 9.5, res=32)]), (0.60, 0.62, 0.66),
                  "v2_press_charge", specular=0.6)
        self.sc.alpha["v2_press/charge"] = 0.0

    def _build_atomizer(self):
        """L3: the ultrasonic atomizer in cutaway, at 1:1. The chamber's back half (520 mm across, 760 mm tall); the
        crucible in an induction coil at the top, the melt dripping from its nozzle onto the sonotrode's plate (84 mm
        across, vibrating at about 40 kHz), droplets thrown off the plate's rim, cooling as they fall; the powder
        collecting on the floor. Slowed down about tenfold (the drips fall 200 mm in 0.65 s)."""
        pv = _pv()
        O = SET_AT["atom"]
        self._dome("atom")
        self.atom_axis = O + np.array([0.0, 90.0, 0.0])
        ax, ay = self.atom_axis[0], self.atom_axis[1]
        shell = pv.Cylinder(center=tuple(O + (0, 0, 380)), direction=(0, 0, 1), radius=260.0, height=760.0,
                            resolution=120, capping=False).triangulate()
        shell = shell.clip(normal=(0, -1, 0), origin=tuple(O), invert=True)
        base = pv.Disc(center=tuple(O + (0, 0, 0.5)), inner=0.0, outer=260.0, c_res=120).triangulate().clip(
            normal=(0, -1, 0), origin=tuple(O), invert=True)
        lid = pv.Disc(center=tuple(O + (0, 0, 760)), inner=0.0, outer=260.0, c_res=120).triangulate().clip(
            normal=(0, -1, 0), origin=tuple(O), invert=True)
        rim = merge([box(O[0] - 262, O[0] - 252, O[1] - 2, O[1] + 4, O[2], O[2] + 760),
                     box(O[0] + 252, O[0] + 262, O[1] - 2, O[1] + 4, O[2], O[2] + 760)])
        self._add("atom", "v2_atom/shell", shell, STAINLESS, "v2_atom_static", specular=0.45)
        self._add("atom", "v2_atom/base", base, (0.45, 0.47, 0.50), "v2_atom_static", specular=0.3)
        self._add("atom", "v2_atom/lid", lid, (0.50, 0.52, 0.55), "v2_atom_static", specular=0.3)
        self._add("atom", "v2_atom/rim", rim, (0.40, 0.42, 0.45), "v2_atom_static", specular=0.3)
        # sonotrode: transducer, horn, plate
        z_plate = 420.0
        self.z_plate = z_plate
        son = merge([cylz(ax, ay, 40, 200, 46, res=48), cylz(ax, ay, 200, 260, 30, res=48),
                     cylz(ax, ay, 260, z_plate - 8, 18, res=48)])
        plate = cylz(ax, ay, z_plate - 8, z_plate, 42, res=64)
        self._add("atom", "v2_atom/sonotrode", son, TITANIUM, "v2_atom_static", specular=0.5)
        self._add("atom", "v2_atom/plate", plate, (0.66, 0.68, 0.71), "v2_atom_plate", specular=0.7)
        self._add("atom", "v2_atom/film", cylz(ax, ay, z_plate, z_plate + 1.2, 30, res=48), HOT, "v2_atom_film",
                  specular=0.0, ambient=1.0, diffuse=0.2)
        # crucible (back half, so the melt shows), coil, nozzle
        z_c0, z_c1 = 640.0, 720.0
        cru = pv.Cylinder(center=(ax, ay, (z_c0 + z_c1) / 2), direction=(0, 0, 1), radius=34.0, height=z_c1 - z_c0,
                          resolution=64, capping=False).triangulate().clip(normal=(0, -1, 0), origin=(ax, ay, 0),
                                                                            invert=True)
        cru_floor = cylz(ax, ay, z_c0 - 6, z_c0, 34, res=48)
        melt = pv.Cylinder(center=(ax, ay, (z_c0 + 690.0) / 2), direction=(0, 0, 1), radius=31.0,
                           height=690.0 - z_c0, resolution=64).triangulate().clip(normal=(0, -1, 0),
                                                                                  origin=(ax, ay - 2, 0), invert=True)
        coil = merge([pv.ParametricTorus(ringradius=50.0, crosssectionradius=5.0).translate((ax, ay, z), inplace=False)
                      for z in (652.0, 668.0, 684.0, 700.0)]).triangulate()
        nozzle = pv.Cone(center=(ax, ay, z_c0 - 14), direction=(0, 0, -1), height=16.0, radius=10.0,
                         resolution=32).triangulate()
        self._add("atom", "v2_atom/crucible", merge([cru, cru_floor]), ALUMINA, "v2_atom_static", specular=0.2)
        self._add("atom", "v2_atom/melt", melt, HOT, "v2_atom_static", specular=0.0, ambient=1.0, diffuse=0.2)
        self._add("atom", "v2_atom/coil", coil, COPPER, "v2_atom_static", specular=0.7)
        self._add("atom", "v2_atom/nozzle", nozzle, ALUMINA, "v2_atom_static", specular=0.2)
        self.z_nozzle = z_c0 - 22.0
        # drips, spray (three ages), powder heap
        for n, col, amb in (("drips", HOT, 1.0), ("spray_hot", HOT, 1.0), ("spray_warm", WARM, 0.8),
                            ("spray_cool", COOL, 0.25)):
            self._add("atom", f"v2_atom/{n}", spheres(np.zeros((1, 3)), 1.0), col, f"v2_atom_{n}",
                      specular=0.1 if amb > 0.5 else 0.5, ambient=amb, diffuse=0.4 if amb > 0.5 else 0.8)
        heap = pv.Cone(center=(ax, ay, 0.5), direction=(0, 0, 1), height=1.0, radius=150.0, resolution=64)
        heap = heap.translate((0, 0, 0.5), inplace=False).triangulate()
        self._add("atom", "v2_atom/heap", heap, POWDER, "v2_atom_heap", specular=0.05)
        # the spray's particles: launch times and velocities, fixed (seeded)
        rng = np.random.default_rng(577)
        n = 1400
        self.spray_t0 = np.sort(rng.uniform(-1.6, 7.2, n))
        th = rng.uniform(0, 2 * np.pi, n)
        r0 = rng.uniform(26.0, 42.0, n)
        vr = rng.uniform(120.0, 420.0, n)
        vz = rng.uniform(40.0, 260.0, n)
        self.spray_p0 = np.c_[ax + r0 * np.cos(th), ay + r0 * np.sin(th), np.full(n, z_plate + 2.0)]
        self.spray_v0 = np.c_[vr * np.cos(th), vr * np.sin(th), vz]
        self.g_slow = 981.0                    # mm/s^2: a tenth of g (slowed about tenfold)
        for nm in self.names["atom"]:
            self.sc.alpha[nm] = 0.0

    # the build plate's parts, in plate coordinates (plate top at z=0, x right, y back), with the test each feeds
    def _plate_parts(self):
        pv = _pv()
        parts = {}
        parts["single_tracks"] = [box(-32, 8, y - 0.6, y + 0.6, 0, 0.8) for y in (56.0, 61.0, 66.0, 71.0)]
        parts["thin_walls"] = [box(x - 0.6, x + 0.6, 12, 37, 0, 22) for x in (-17.0, -10.0, -3.0, 4.0)]
        parts["cubes"] = [box(x - 2.5, x + 2.5, y - 2.5, y + 2.5, 0, 5) for x in (-56.0, -46.0, -36.0)
                          for y in (20.0, 32.0)]
        a = [box(18, 62, 3, 47, 0, 3)]                                        # the ISO 52902 artifact, simplified
        a += [cylz(x, 40.0, 3, 11, d / 2, res=24) for x, d in zip((24.0, 31.0, 39.0, 48.0, 57.0), (1, 2, 3, 4, 5))]
        a += [box(24, 36, 10, 22, 3, 5), box(26, 34, 12, 20, 5, 7), box(28, 32, 14, 18, 7, 9)]
        ring = pv.Cylinder(center=(52, 16, 5), direction=(0, 0, 1), radius=7.0, height=4.0, resolution=40,
                           capping=True).triangulate()
        a += [ring]
        parts["artifact"] = [merge(a)]
        ol = dogbone_outline()
        parts["e8_bars"] = [extrude_outline([(x, y + yc) for x, y in ol], 0, 6) for yc in (-30.0, -43.0, -56.0)]
        heights = {"single_tracks": 0.8, "thin_walls": 22.0, "cubes": 5.0, "artifact": 11.0, "e8_bars": 6.0}
        return parts, heights, dict(PLATE_ANCHORS)

    def _build_plate(self):
        """L5: one build plate (170 mm across) with every print type: single tracks, thin walls, 5 mm cubes, the
        ISO 52902 artifact (simplified) and E8 sub-size bars, growing layer by layer under the laser spot. The
        heights are true; the build is sped up from hours to 5 s."""
        pv = _pv()
        O = SET_AT["plate"]
        self._dome("plate")
        z0 = PLATE_TOP[2]                   # the plate's top, at a working height
        self.plate_top = PLATE_TOP.copy()
        self._add("plate", "v2_plate/platform", box(O[0] - 200, O[0] + 200, O[1] - 200, O[1] + 200, z0 - 900, z0 - 20),
                  (0.22, 0.23, 0.26), "v2_plate_static", specular=0.2)
        bed = pv.Disc(center=(O[0], O[1], z0 - 18), inner=88.0, outer=200.0, c_res=96).triangulate()
        self._add("plate", "v2_plate/bed", bed, (0.50, 0.51, 0.53), "v2_plate_static", specular=0.05)
        self._add("plate", "v2_plate/plate", cylz(O[0], O[1], z0 - 18, z0, 85.0, res=96), STEEL, "v2_plate_static",
                  specular=0.6)
        parts, self.part_h, anchors = self._plate_parts()
        self.part_groups = []
        for k, ms in parts.items():
            g = f"v2_plate_{k}"
            self._add("plate", f"v2_plate/{k}", merge(ms).translate(tuple(self.plate_top), inplace=False), PART, g,
                      specular=0.55)
            self.part_groups.append((k, g))
        self.plate_anchor = {k: self.plate_top + np.array(v) for k, v in anchors.items()}
        # the parts' footprints for the laser's raster: (x0, x1, y0, y1) per part type, plate coordinates
        self.plate_fp = {k: (min(m.bounds[0] for m in ms), max(m.bounds[1] for m in ms),
                             min(m.bounds[2] for m in ms), max(m.bounds[3] for m in ms)) for k, ms in parts.items()}
        self._add("plate", "v2_plate/spot", spheres(np.zeros((1, 3)), 1.6, res=12), (1.0, 0.98, 0.9),
                  "v2_plate_spot", specular=0.0, ambient=1.0, diffuse=0.2)
        self._add("plate", "v2_plate/pool", pv.Disc(center=(0, 0, 0), inner=0, outer=3.2, c_res=24).triangulate(),
                  HOT, "v2_plate_spot", specular=0.0, ambient=1.0, diffuse=0.2)
        self._add("plate", "v2_plate/beam", cylz(0, 0, 0, 600, 0.45, res=12), BEAM, "v2_plate_spot", specular=0.0,
                  ambient=1.0, diffuse=0.1, opacity=0.55)
        self._add("plate", "v2_plate/spatter", spheres(np.zeros((1, 3)), 0.5), HOT, "v2_plate_spatter",
                  specular=0.0, ambient=1.0, diffuse=0.2)
        for nm in self.names["plate"]:
            self.sc.alpha[nm] = 0.0

    def _build_edm(self):
        """L6, 108.5-111.8 s: the same plate on its edge in the wire EDM's work tank, the parts pointing at the camera,
        the brass wire between its guides running along the plate's face just under them; sparks where it cuts;
        each part drops a little once the wire is past it."""
        pv = _pv()
        O = SET_AT["edm"]
        self._dome("edm")
        c = O + np.array([0.0, 0.0, 900.0])       # the plate's centre
        self.edm_c = c
        # plate coordinates (x, y, z) -> world: x -> x, y (plate's back) -> world z, z (out of the plate) -> world -y
        Mp = T(tuple(c)) @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
        self.edm_M = Mp
        self._add("edm", "v2_edm/plate", cylz(0, 0, -18, 0, 85.0, res=96).transform(Mp, inplace=False), STEEL,
                  "v2_edm_static", specular=0.6)
        self._add("edm", "v2_edm/clamp", merge([box(-110, -80, -18 - 40, 0, -100, 100),
                                                box(80, 110, -18 - 40, 0, -100, 100)]).transform(Mp, inplace=False),
                  DARK_STEEL, "v2_edm_static", specular=0.3)
        self._add("edm", "v2_edm/table", box(c[0] - 260, c[0] + 260, c[1] - 160, c[1] + 160, O[2], c[2] - 130),
                  (0.62, 0.63, 0.66), "v2_edm_static", specular=0.3)
        parts, _, _ = self._plate_parts()
        self.edm_parts = []
        for k, ms in parts.items():
            for j, m in enumerate(ms):
                b = m.bounds
                g = f"v2_edm_{k}_{j}"
                self._add("edm", f"v2_edm/{k}_{j}", m.transform(Mp, inplace=False), PART, g, specular=0.55)
                self.edm_parts.append((g, b[0], b[1], b[2], b[3]))      # plate-x range and plate-y range
        # the wire and its guides (they move along x together)
        self._add("edm", "v2_edm/wire", cylz(0, 0, -150, 150, 0.9, res=12), BRASS, "v2_edm_wire", specular=0.8)
        guides = merge([box(-30, 30, -30, 30, 150, 230), box(-30, 30, -30, 30, -230, -150),
                        box(-12, 12, -12, 12, 230, 400), box(-12, 12, -12, 12, -400, -230)])
        self._add("edm", "v2_edm/guides", guides, (0.88, 0.88, 0.86), "v2_edm_wire", specular=0.3)
        self._add("edm", "v2_edm/sparks", spheres(np.zeros((1, 3)), 0.8), SPARK, "v2_edm_sparks", specular=0.0,
                  ambient=1.0, diffuse=0.2)
        self.wire_y = -1.6                      # the wire runs 1.6 mm in front of the plate's face (world -y)
        for nm in self.names["edm"]:
            self.sc.alpha[nm] = 0.0

    def _build_pull(self):
        """L6, 111.8-115.3 s: a sub-size E8 bar in the tensile tester's wedge grips. Uniform stretch to about 15 %, then
        a neck at the middle, then the break; the upper half goes up with the crosshead. The bar is 104 slices of
        the gauge and fillets (0.5 mm each, so the fillets and the neck read as curves, not steps), scaled per frame,
        and two grip ends (so the moves are transforms, not new meshes)."""
        O = SET_AT["pull"]
        self._dome("pull")
        c = O + np.array([0.0, 0.0, 1000.0])          # the bar's centre, unloaded
        self.pull_c = c
        self._add("pull", "v2_pull/base", box(c[0] - 200, c[0] + 200, c[1] - 120, c[1] + 120, O[2], c[2] - 330),
                  (0.20, 0.30, 0.45), "v2_pull_static", specular=0.3)
        cols = merge([cylz(c[0] + sx, c[1] + 90, c[2] - 330, c[2] + 420, 14, res=32) for sx in (-230.0, 230.0)])
        self._add("pull", "v2_pull/columns", cols, (0.75, 0.77, 0.80), "v2_pull_static", specular=0.8)
        # grips: lower fixed, upper on the crosshead (they hold 30 mm of each grip end)
        lower = merge([box(c[0] - 30, c[0] + 30, c[1] - 26, c[1] + 26, c[2] - 50 - 60, c[2] - 50 + 14),
                       box(c[0] - 45, c[0] + 45, c[1] - 40, c[1] + 40, c[2] - 330, c[2] - 110)])
        self._add("pull", "v2_pull/grip_lower", lower, DARK_STEEL, "v2_pull_static", specular=0.4)
        upper = merge([box(c[0] - 30, c[0] + 30, c[1] - 26, c[1] + 26, c[2] + 50 - 14, c[2] + 50 + 60),
                       box(c[0] - 45, c[0] + 45, c[1] - 40, c[1] + 40, c[2] + 110, c[2] + 150),
                       box(c[0] - 255, c[0] + 255, c[1] + 40, c[1] + 130, c[2] + 150, c[2] + 200)])
        self._add("pull", "v2_pull/grip_upper", upper, DARK_STEEL, "v2_pull_head", specular=0.4)
        # the bar: grip ends (10 wide, 30 long, 6 thick) and fillets as fixed pieces, the gauge as slices
        ol = dogbone_outline()
        # outline is along x; the bar stands along z: x -> z, y -> x; thickness along y
        xs = np.array([p[0] for p in ol])
        lo_end = [(x, y) for x, y in ol if x <= -26.0 + 1e-6]
        hi_end = [(x, y) for x, y in ol if x >= 26.0 - 1e-6]

        def stand(xy, th=6.0):
            m = extrude_outline(xy, -th / 2, th / 2)
            # (x, y, z) -> (y, z, x): the outline's x becomes height
            Mr = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])
            return m.transform(Mr, inplace=False)
        _ = xs
        _ = (lo_end, hi_end, stand)
        self._add("pull", "v2_pull/bar_lo", box(c[0] - 5, c[0] + 5, c[1] - 3, c[1] + 3, c[2] - 50, c[2] - 26),
                  PART, "v2_pull_bar_lo", specular=0.55)
        self._add("pull", "v2_pull/bar_hi", box(c[0] - 5, c[0] + 5, c[1] - 3, c[1] + 3, c[2] + 26, c[2] + 50),
                  PART, "v2_pull_bar_hi", specular=0.55)
        # gauge slices: 26 mm either side of the middle, 104 slices of 0.5 mm, each a unit box scaled per frame
        self.pull_n = 104
        for i in range(self.pull_n):
            self._add("pull", f"v2_pull/slice{i:03d}", box(-0.5, 0.5, -0.5, 0.5, -0.5, 0.5), PART,
                      f"v2_pull_slice{i:03d}", specular=0.55)
        for nm in self.names["pull"]:
            self.sc.alpha[nm] = 0.0

    @staticmethod
    def _closed(pts):
        """A grip end's outline: the half of the dogbone outline past |x| = 26 mm, closed straight across."""
        pts = list(pts)
        xs = [p[0] for p in pts]
        if max(xs) < 0:          # the low end: x in [-50, -26]
            lo = [p for p in pts if p[1] < 0]
            hi = [p for p in pts if p[1] > 0]
            lo = sorted(lo, key=lambda p: p[0])
            hi = sorted(hi, key=lambda p: -p[0])
            return lo + hi
        lo = sorted([p for p in pts if p[1] < 0], key=lambda p: p[0])
        hi = sorted([p for p in pts if p[1] > 0], key=lambda p: -p[0])
        return lo + hi

    # ------------------------------------------------------------------------------------------------ Y1 build-out
    def _classify_buildout(self):
        """Every group of the room in one of: room (floor, walls, racking: always there), shuttles (the two
        Shuttles and what stands on their trays), stations (the floor stations), robots (the units and chargers).
        The order inside a class is by x, west to east, so the room fills like a build."""
        sc = self.sc
        bb = {}
        for n, a in sc.actors.items():
            g = sc.group_of[n]
            if g.startswith(("v2_", "dec18_")):
                continue
            b = a.GetBounds()
            if b[0] > b[1]:
                continue
            o = bb.get(g)
            bb[g] = list(b) if o is None else [min(o[0], b[0]), max(o[1], b[1]), min(o[2], b[2]), max(o[3], b[3]),
                                               min(o[4], b[4]), max(o[5], b[5])]
        cls = {}
        for g, b in bb.items():
            if g.startswith(("wfloor", "util", "racking", "tape", "docks")):
                cls[g] = "room"
            elif g.startswith(("unit", "charger")):
                cls[g] = "robots"
            elif (b[2] >= -1650 and b[3] <= 1650) and ((b[0] >= -1450 and b[1] <= 1450) or
                                                       (b[0] >= 2180 and b[1] <= 5080)):
                cls[g] = "shuttles"
            else:
                cls[g] = "stations"
        # reveal days: the Shuttles 10-38, the stations 38-80, the robots 80-92; the replay seed's room is ready on
        # day 84 (twin round 6c, seed 11)
        span = {"shuttles": (10.0, 38.0), "stations": (38.0, 80.0), "robots": (80.0, 92.0)}
        self.reveal = {}
        for k, (d0, d1) in span.items():
            gs = sorted((g for g, c in cls.items() if c == k), key=lambda g: (bb[g][0] + bb[g][1]) / 2)
            # the Shuttles come up as two whole machines, not part by part
            if k == "shuttles":
                for g in gs:
                    second = (bb[g][0] + bb[g][1]) / 2 > 1800
                    self.reveal[g] = d0 + (d1 - d0) * (0.55 if second else 0.0)
                continue
            for i, g in enumerate(gs):
                self.reveal[g] = d0 + (d1 - d0) * i / max(1, len(gs) - 1)
        # util is one group of 152 actors: the building's own (high-bay lights and their hooks) stay; the fit-out
        # (cable trays, gas lines, the chiller, the safety stations ...) goes in first, days 2-10, west to east
        fit = sorted((n for n in sc.actors if sc.group_of[n] == "util" and not any(
            k in n for k in ("high-bay lights", "light hooks"))), key=lambda n: sum(sc.actors[n].GetBounds()[:2]))
        self.reveal_actor = {n: 2.0 + 8.0 * i / max(1, len(fit) - 1) for i, n in enumerate(fit)}
        self.group_class = cls
        self.carrier_reveal = 92.0

    # ------------------------------------------------------------------------------------------------ days
    @staticmethod
    def day(t):
        """Simulated day at video time t. Y1 runs 0-100 (the build-out). Y2 then runs a day a second for three days
        (128.5-131.5 s), so day and night read as days rather than flicker, and from there an exponential clock to day
        1095 at 155.5 s, starting at the same rate (about a day a second) and ending at months a second."""
        if t < 120.5:
            return 0.0
        if t < 128.5:
            return 100.0 * (t - 120.5) / 8.0
        if t < 131.5:
            return 100.0 + (t - 128.5)
        v = min(1.0, (t - 131.5) / 24.0)
        k = 5.45
        return 103.0 + 992.0 * (math.exp(k * v) - 1) / (math.exp(k) - 1)

    @classmethod
    def day_rate(cls, t):
        return (cls.day(t + 0.5 / FPS) - cls.day(t - 0.5 / FPS)) * FPS

    @staticmethod
    def v1_s4_time(day):
        """v1's time-lapse clock (shots_program.s4_day) inverted: the v1 time whose day is `day`."""
        u = math.log(1 + day * (math.exp(3) - 1) / 1095.0) / 3.0
        return 70.0 + 43.0 * min(1.0, max(0.0, u))

    # ------------------------------------------------------------------------------------------------ at(t)
    def at(self, t: float):
        sc = self.sc
        shot = shot_v2(t)
        b = beat(shot, t)
        if b != getattr(self, "_last_beat", None):
            # the scene keeps its clipping bounds for 8 frames (scene.py _set_camera); a cut to or from a close-up
            # set 60 m away needs them now
            sc.__dict__["_clip_b"] = None
            sc.__dict__["_clip_n"] = 0
            self._last_beat = b
        # visibility and colours back to as built; each part of the program sets what it moves
        sc.alpha.update(self.alpha0)
        for k, v in self.color0.items():
            sc.color[k] = v
        p1 = self.p1
        if shot in V1_CLOCK:
            s0, v0, vclamp, s1 = V1_CLOCK[shot]
            t1 = min(vclamp, v0 + (t - s0))
            shot1 = P1.shot_at(t1)
            p1.set_trays(p1.trays_out.get(shot1, {}))
            p1.set_units(shot1, t1)
            sc.apply()
            mode, arg = p1.carrier_state(shot1, t1)
            p1.set_carrier(mode, arg)
            p1.extras_at(s1 if shot != "L3" else "S2b", t1)       # (no glow light: L3 is the close-up set)
            self._lights_reset()
        elif shot in ("Y1",):
            p1.s45_state("S5", 115.0)
            for i, u in enumerate(p1.units[:2]):
                u.set(p1.chargers[i])
            p1.set_carrier("off", None)
            p1.extras_at("S5", 115.0)
            self._lights_reset()
        elif shot in ("Y2", "Y3"):
            d = self.day(t)
            t1 = self.v1_s4_time(d)
            p1.s45_state("S4", t1)
            p1.set_carrier("off", None)
            p1.extras_at("S4", t1)
            self._lights_timelapse(t, d)
        else:                                   # C1, C2
            p1.s45_state("S5", 120.0)
            p1.set_carrier("off", None)
            p1.extras_at("S5", 120.0)
            self._lights_reset()
        # the v2 effects
        self._press_at(shot, t)
        self._doser_at(shot, t)
        self._sieve_at(shot, t)
        self._atom_at(b, t)
        self._plate_at(b, t)
        self._edm_at(b, t)
        self._pull_at(b, t)
        if shot == "Y1":
            self._buildout_at(self.day(t))
        sc.cam = self.camera(t)
        sc.view_angle = VIEW_ANGLE
        sc.apply()
        return shot

    def _lights_timelapse(self, t, d):
        """Day and night in full while a simulated day lasts a second or more, fading out by half a second a day
        (2 Hz), then a steady dusk wash. v1's rule kept day and night down to 3 frames a day, which flickers at up
        to 10 Hz; under 2 Hz it reads as days."""
        rate = max(1e-6, self.day_rate(max(t, 128.5 + 1.0 / FPS)))     # not across the cut from Y1's faster clock
        fpd = FPS / rate
        amp = 0.28 * min(1.0, max(0.0, (fpd - 15.0) / 15.0))
        night = 0.5 * (1 - math.cos(2 * math.pi * d))
        k = 1.0 - amp * night - 0.14 * (1.0 - amp / 0.28)
        tint = 1.0 - amp / 0.28
        for lt, i0, c0 in self.p1.lights:
            lt.SetIntensity(i0 * k)
            lt.SetColor(c0[0], c0[1] - 0.06 * tint, c0[2] - 0.14 * tint)
        self.light_k, self.light_tint = k, tint

    def _lights_reset(self):
        """The light kit as built (v1's values): outside Y2 and Y3, so a run that renders Y3 then C1 in one session
        does not carry Y3's dusk wash into C1."""
        for lt, i0, c0 in self.p1.lights:
            lt.SetIntensity(i0)
            lt.SetColor(*c0)
        self.light_k, self.light_tint = 1.0, 0.0

    def _buildout_at(self, d):
        sc = self.sc
        for n in sc.actors:
            g = sc.group_of[n]
            if g == P1.CARRIER or g.startswith("dec18_"):
                continue
            r = self.reveal_actor.get(n, self.reveal.get(g))
            if r is None:
                continue
            f = ramp(d, r, r + 5.0)
            if f < 1.0:
                sc.alpha[n] = sc.alpha.get(n, 1.0) * f

    # ------------------------------------------------------------------------------------------------ L1 doser
    def _doser_at(self, shot, t):
        sc = self.sc
        names = self.names["doser"]
        if shot != "L1":
            for n in names:
                sc.alpha[n] = 0.0
            return
        # the carrier is down on tray B from v1 12.4 s (L1 78.3 s); the spout swings in, two cups fill in turn
        if sc.alpha.get(f"{P1.CARRIER}/plate", 0.0) <= 0.0:
            for n in names:
                sc.alpha[n] = 0.0
            return
        Wc = sc.world(P1.CARRIER)
        cup_local = [np.array([-28.0, +62.0, 18.0]), np.array([-28.0, -62.0, 18.0])]   # the front pair of cups
        cups_w = [(Wc @ np.r_[p, 1.0])[:3] for p in cup_local]
        t_in, t_fill = 78.7, (79.2, 80.4, 80.6, 81.7)
        u_in = smooth((t - t_in) / 0.5)
        k = 0 if t < t_fill[2] else 1
        # the spout over cup k (slides between the two between fills), 92 mm above the cup's rim
        if t < t_fill[1]:
            tgt = cups_w[0]
        elif t < t_fill[2]:
            tgt = lerp(cups_w[0], cups_w[1], smooth((t - t_fill[1]) / (t_fill[2] - t_fill[1])))
        else:
            tgt = cups_w[1]
        home = (sc.world("eq_B1") @ np.r_[0, 0, 0, 1.0])[:3] if "eq_B1" in sc.gmat else tgt
        _ = home
        spout_z = tgt[2] + 92.0
        park = tgt + np.array([0.0, 140.0, 92.0])        # back toward the doser, before it swings in
        sp = lerp(park, (tgt[0], tgt[1], spout_z), u_in)
        sc.gmat["v2_doser_spout"] = T(tuple(sp))
        # the bracket: from the doser's front face (y -752 .. -1171 at x 580) to the spout
        face = np.array([575.0, sp[1] + 60.0, sp[2] + 46.0])
        L = np.linalg.norm(sp + np.array([0, 0, 46.0]) - face)
        mid = (sp + np.array([0, 0, 46.0]) + face) / 2
        d = (sp + np.array([0, 0, 46.0]) - face) / max(L, 1e-6)
        yaw = math.degrees(math.atan2(d[1], d[0]))
        sc.gmat["v2_doser_bracket"] = T(tuple(mid)) @ R((0, 0, 1), yaw) @ np.diag([L / 8.0, 1.0, 1.0, 1.0])
        for n in ("v2_doser/spout", "v2_doser/bracket"):
            sc.alpha[n] = 1.0 if u_in > 0 else 0.0
        on = (t_fill[0] <= t < t_fill[1]) or (t_fill[2] <= t < t_fill[3])
        if on:
            top, bot = sp[2] - 12.0, tgt[2] - 14.0 + 10.0 * self._cup_fill(t, k)
            sc.gmat["v2_doser_stream"] = T((sp[0], sp[1], bot)) @ np.diag([1.0, 1.0, max(1.0, top - bot), 1.0])
            sc.alpha["v2_doser/stream"] = 1.0
        else:
            sc.alpha["v2_doser/stream"] = 0.0
        # the cups' powder: v1's carrier draws each cup's powder as a 4 mm disk; scale it from near empty to full
        for i, n in enumerate(self._front_cups()):
            f = self._cup_fill(t, i)
            sc.alpha[n] = 1.0 if f > 0.02 else 0.0
        self._cup_scale(t)

    def _front_cups(self):
        return [f"{P1.CARRIER}/powder-1+1", f"{P1.CARRIER}/powder-1-1"]

    @staticmethod
    def _cup_fill(t, k):
        spans = ((79.2, 80.4), (80.6, 81.7))
        a, b = spans[k]
        return smooth((t - a) / (b - a))

    def _cup_scale(self, t):
        """The front cups' powder disks, hidden until poured; the back two stay as v1 drew them (dosed earlier)."""
        sc = self.sc
        for i, n in enumerate(self._front_cups()):
            if n in sc.actors:
                f = self._cup_fill(t, i)
                sc.alpha[n] = 1.0 if f > 0.05 else 0.0

    # ------------------------------------------------------------------------------------------------ L2 press
    def _press_at(self, shot, t):
        vp, sc = self.vp, self.sc
        if vp is None:
            return
        import alloy_press as AP
        VPm = AP.VPm
        st = vp.st
        st.update(self.vp_st0)
        sc.alpha["v2_press/charge"] = 0.0
        if shot != "L2":
            vp.apply()
            return
        # 81.9-86.5, in the press's own order (alloy_charge.py): the shuttle carries the die in with the guard up
        # (82.0-83.0), the guard comes down (83.0-83.35), the ram presses (83.4-84.9), the guard goes up (84.9-85.2),
        # the shuttle comes out (85.2-86.05), and the ejector lifts the charge
        y_out, y_in = VPm.Y_OUT, VPm.AXY
        flush = VPm.VP["ram_flush"]
        if t < 82.0:
            st["y"] = y_out
        elif t < 83.0:
            st["y"] = y_out + (y_in - y_out) * smooth((t - 82.0) / 1.0)
        elif t < 85.2:
            st["y"] = y_in
        elif t < 86.05:
            st["y"] = y_in + (y_out - y_in) * smooth((t - 85.2) / 0.85)
        else:
            st["y"] = y_out
        st["guard"] = 1.0 - smooth((t - 83.0) / 0.35) + smooth((t - 84.9) / 0.3)
        st["ram"] = flush * (smooth((t - 83.4) / 0.8) - smooth((t - 84.4) / 0.5)) if 83.4 <= t < 84.9 else 0.0
        e_max = VPm.VP["eject"]
        st["e"] = e_max * smooth((t - 86.05) / 0.4) if t >= 86.05 else 0.0
        vp.apply()
        if t >= 86.05:
            sc.apply()               # the pin's actor at this frame's pose, not the last one's
            # the charge rides the pin up out of the die's mouth
            pin_w = sc.world("vp_pin") if "vp_pin" in sc.gmat else None
            if pin_w is not None:
                b = sc.actors["vpress/pin"].GetBounds()
                top = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[5]])
                sc.gmat["v2_press_charge"] = T(tuple(top + np.array([0.0, 0.0, 2.0])))
                sc.alpha["v2_press/charge"] = 1.0 if smooth((t - 86.05) / 0.4) > 0.35 else 0.0

    # ------------------------------------------------------------------------------------------------ L4 sieve
    def _sieve_at(self, shot, t):
        rig = self.sieve
        if rig is None:
            return
        rig.v.update(self.sieve_v0)
        if shot != "L4":
            rig.apply()
            return
        # the stack's throw (its 25-point path, cycled at about 12 Hz), see-through so the fractions show, and each
        # size class falling to the sieve that keeps it over the shot
        u = (t - 93.5) / 5.0
        rig.v["stack"] = (t * 12.0) % 1.0 * 0.92 + 0.04
        rig.v["~stack"] = 0.8
        for key in ("s60", "s100", "s140", "s230", "s325", "pan"):
            if f"fall_{key}" in rig.v:
                rig.v[f"fall_{key}"] = smooth((u - 0.05) / 0.75)
            if f"frac_{key}" in rig.v:
                rig.v[f"frac_{key}"] = 1.0
        rig.apply()
        # the fractions are meshes, not CAD pieces, so the rig's fade does not reach them: shown here
        for n in self.sc.actors:
            if n.startswith(f"{rig.prefix}frac_"):
                self.sc.alpha[n] = 1.0

    # ------------------------------------------------------------------------------------------------ L3 atomizer
    def _show(self, key, on):
        for n in self.names[key]:
            if not on:
                self.sc.alpha[n] = 0.0

    def _atom_at(self, b, t):
        sc = self.sc
        on = b == "L3"
        if not on:
            self._show("atom", False)
            self.glow_light.SetIntensity(self.glow_light.GetIntensity() if b in ("L1", "L2", "L4", "L5", "L6a",
                                                                                 "L6b") else 0.0)
            return
        for n in self.names["atom"]:
            sc.alpha[n] = 1.0
        tau = t - 86.5
        ax, ay = self.atom_axis[0], self.atom_axis[1]
        g = self.g_slow
        # drips: one every 0.33 s from the nozzle, falling to the plate (free fall from rest, slowed)
        z_top, z_bot = self.z_nozzle, self.z_plate + 4.0
        fall = math.sqrt(2 * (z_top - z_bot) / g)
        drips = []
        k0 = math.floor((tau - fall) / 0.33)
        for k in range(k0, k0 + 6):
            a = tau - k * 0.33
            if 0 <= a <= fall:
                drips.append((ax, ay, z_top - 0.5 * g * a * a))
        sc.set_mesh("v2_atom/drips", spheres(drips if drips else [(ax, ay, z_top)], 4.5, res=12))
        sc.alpha["v2_atom/drips"] = 1.0 if drips else 0.0
        # the spray: each particle on its ballistic path from the rim; gone when it reaches the floor or the wall
        a = tau - self.spray_t0
        live = a >= 0
        p = self.spray_p0 + self.spray_v0 * a[:, None] + np.c_[np.zeros_like(a), np.zeros_like(a), -0.5 * g * a * a]
        rr = np.hypot(p[:, 0] - self.atom_axis[0], p[:, 1] - self.atom_axis[1] + 90.0)
        live &= (p[:, 2] > 8.0) & (rr < 250.0) & (p[:, 1] > SET_AT["atom"][1] - 40.0)
        for name, lo, hi in (("spray_hot", 0.0, 0.22), ("spray_warm", 0.22, 0.55), ("spray_cool", 0.55, 99.0)):
            sel = live & (a >= lo) & (a < hi)
            pts = p[sel]
            sc.set_mesh(f"v2_atom/{name}", spheres(pts if len(pts) else np.array([[ax, ay, 0.0]]), 2.4, res=8))
            sc.alpha[f"v2_atom/{name}"] = 1.0 if len(pts) else 0.0
        # the heap grows; the melt film on the plate shimmers (40 kHz: drawn as a fast pulse)
        h = 12.0 + 30.0 * ramp(tau, 0.0, 7.0)
        sc.gmat["v2_atom_heap"] = T((0, 0, 0)) @ np.diag([1.0, 1.0, 1.0, 1.0])
        sc.gmat["v2_atom_heap"] = T((ax, ay, 0.0)) @ np.diag([1.0, 1.0, h, 1.0]) @ T((-ax, -ay, 0.0))
        sc.color["v2_atom/film"] = tuple(min(1.0, c * (0.85 + 0.15 * math.sin(2 * math.pi * 7.0 * tau)))
                                         for c in HOT)
        self.glow_light.SetIntensity(0.0)

    # ------------------------------------------------------------------------------------------------ L5 plate
    def _plate_at(self, b, t):
        sc = self.sc
        if b != "L5":
            self._show("plate", False)
            return
        for n in self.names["plate"]:
            sc.alpha[n] = 1.0
        tau = t - 98.5
        zb = 22.0 * smooth(min(1.0, tau / 5.0)) if tau < 5.0 else 22.0      # build height, mm
        # layer by layer: 0.25 mm steps on screen (true layers are 0.03 mm)
        zb = math.floor(zb / 0.25) * 0.25
        top = self.plate_top
        for k, g in self.part_groups:
            h = self.part_h[k]
            s = min(1.0, max(0.0, zb / h)) if h > 0 else 1.0
            sc.gmat[g] = T(tuple(top)) @ np.diag([1.0, 1.0, max(s, 1e-3), 1.0]) @ T(tuple(-top))
            if s <= 0.0:
                for n in self.names["plate"]:
                    if n == f"v2_plate/{k}":
                        sc.alpha[n] = 0.0
        building = tau < 5.0
        for n in ("v2_plate/spot", "v2_plate/pool", "v2_plate/beam", "v2_plate/spatter"):
            sc.alpha[n] = 1.0 if building else 0.0
        if building:
            # the spot visits the parts still growing in turn, a zig-zag inside each footprint, 0.12 s a part
            todo = [k for k, _ in self.part_groups if self.part_h[k] > zb + 1e-6] or [k for k, _ in self.part_groups]
            per = 0.12
            i = int(tau / per) % len(todo)
            k = todo[i]
            x0, x1, y0, y1 = self.plate_fp[k]
            v = (tau % per) / per
            rows = 6
            r = min(rows - 1, int(v * rows))
            w = (v * rows) % 1.0
            xx = x0 + (x1 - x0) * (w if r % 2 == 0 else 1 - w)
            yy = y0 + (y1 - y0) * (r + 0.5) / rows
            zz = min(zb, self.part_h[k])
            p = top + np.array([xx, yy, zz + 0.2])
            sc.gmat["v2_plate_spot"] = T(tuple(p))
            rng = np.random.default_rng(int(t * FPS))
            sp = p + np.c_[rng.normal(0, 3.0, 10), rng.normal(0, 3.0, 10), rng.uniform(0.5, 9.0, 10)]
            sc.set_mesh("v2_plate/spatter", spheres(sp, 0.45, res=6))

    # ------------------------------------------------------------------------------------------------ L6 EDM
    def wire_x(self, t):
        return -95.0 + 190.0 * smooth((t - 108.6) / 3.3)

    def _edm_at(self, b, t):
        sc = self.sc
        if b != "L6a":
            self._show("edm", False)
            return
        for n in self.names["edm"]:
            sc.alpha[n] = 1.0
        wx = self.wire_x(t)
        c = self.edm_c
        sc.gmat["v2_edm_wire"] = T((c[0] + wx, c[1] + self.wire_y, c[2]))
        sparks = []
        rng = np.random.default_rng(int(t * FPS) + 7)
        for g, x0, x1, y0, y1 in self.edm_parts:
            # a part drops (6 mm) and tips back (4 deg) over 0.35 s once the wire is past its far edge
            if wx > x1:
                t_cut = 108.6 + 3.3 * self._inv_wire(x1)
                u = smooth((t - t_cut) / 0.35)
                piv = c + np.array([0.0, 0.0, y0])
                sc.gmat[g] = T((0, 0, -6.0 * u)) @ T(tuple(piv)) @ R((1, 0, 0), -4.0 * u) @ T(tuple(-piv))
            else:
                sc.gmat[g] = np.eye(4)
                if wx >= x0:
                    # sparks along the wire where it is inside this part's base (plate y -> world z)
                    zs = rng.uniform(y0, y1, 6)
                    sparks += [(c[0] + wx + rng.normal(0, 1.2), c[1] + self.wire_y + rng.normal(0, 1.0),
                                c[2] + z) for z in zs]
        sc.set_mesh("v2_edm/sparks", spheres(sparks if sparks else [(c[0], c[1], c[2])], 0.9, res=6))
        sc.alpha["v2_edm/sparks"] = 1.0 if sparks else 0.0

    @staticmethod
    def _inv_wire(x):
        """The fraction of the wire's eased run at which it reaches plate-x `x` (bisection on smooth)."""
        target = (x + 95.0) / 190.0
        lo, hi = 0.0, 1.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if smooth(mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    # ------------------------------------------------------------------------------------------------ L6 tensile
    def pull_state(self, t):
        """(elongation of the gauge in mm, neck depth 0..0.5, broken, separation mm) at time t."""
        tau = t - L6_EDM_END                                                # 0 at 111.8 s
        e = 7.8 * smooth(tau / 2.0) + 1.6 * smooth((tau - 1.85) / 0.45)    # about 15 % of 52 mm, then the neck
        neck = 0.48 * smooth((tau - 1.45) / 0.8) ** 1.6                     # 113.25-114.05 s
        broken = tau >= 2.3                                                 # 114.1 s, on "break"
        sep = 14.0 * smooth((tau - 2.3) / 0.35) if broken else 0.0          # then 0.85 s of the broken halves
        return e, neck, broken, sep

    def _pull_at(self, b, t):
        sc = self.sc
        if b != "L6b":
            self._show("pull", False)
            return
        for n in self.names["pull"]:
            sc.alpha[n] = 1.0
        c = self.pull_c
        e, neck, broken, sep = self.pull_state(t)
        n = self.pull_n
        L0 = 52.0                                  # the gauge and fillets between the grip ends (-26 .. 26)
        L = L0 + e
        # widths along the unstretched length: the fillet (radius 6) from 10 to 6 mm over |x| 20..26, the gauge 6 mm
        xs0 = np.linspace(-26.0, 26.0, n + 1)
        mids0 = (xs0[:-1] + xs0[1:]) / 2

        def width0(x):
            ax_ = abs(x)
            if ax_ <= 14.0:
                return 6.0
            if ax_ >= 20.0:
                return 10.0
            s = (ax_ - 14.0) / 6.0
            return 6.0 + 4.0 * (1 - math.cos(s * math.pi / 2))
        # stretch: the gauge (|x| <= 14) takes the elongation; the neck takes the late part at the middle
        stretch = np.where(np.abs(mids0) <= 14.0, 1.0, np.where(np.abs(mids0) <= 20.0, 0.4, 0.02))
        prof = np.exp(-(mids0 / 3.2) ** 2)
        local = stretch * (1.0 + 0.0 * prof)
        dl = (xs0[1:] - xs0[:-1]) * (1 + local * (e / 28.0)) * (1 + 1.8 * neck * prof)
        dl *= L / dl.sum() if dl.sum() > 0 else 1.0
        z_edges = np.r_[-L / 2, -L / 2 + np.cumsum(dl)]
        # the grip ends: the lower one fixed, the upper one moved up by the elongation (+ the break's separation)
        sc.gmat["v2_pull_bar_lo"] = T((0, 0, -(L - L0) / 2 * 0.0))
        up = (L - L0) + sep
        sc.gmat["v2_pull_bar_hi"] = T((0, 0, up))
        sc.gmat["v2_pull_head"] = T((0, 0, up))
        # slices: width and thickness shrink with the stretch (volume kept) and sharply at the neck
        base_lo = c[2] - 26.0
        for i in range(n):
            w0 = width0(mids0[i])
            shrink = 1.0 / math.sqrt(1 + (e / 28.0) * stretch[i]) * (1 - neck * prof[i])
            w, th = w0 * shrink, 6.0 * shrink
            z0, z1 = base_lo + (z_edges[i] + L / 2), base_lo + (z_edges[i + 1] + L / 2)
            mid = (z0 + z1) / 2
            if broken and mids0[i] > 0:
                mid += sep
            hgt = (z1 - z0) * (0.86 if broken and abs(mids0[i]) < 1.1 else 1.0)
            sc.gmat[f"v2_pull_slice{i:03d}"] = T((c[0], c[1], mid)) @ np.diag([w, th, hgt, 1.0])

    # ------------------------------------------------------------------------------------------------ cameras
    def camera(self, t):
        shot = shot_v2(t)
        b = beat(shot, t)
        s0, s1 = SPAN[shot]
        u = (t - s0) / (s1 - s0)
        if shot == "L1":
            # dolly in on the doser and the carrier at Shuttle 1's opening, over the unit's arm
            pos = lerp((1650.0, -3000.0, 1750.0), (1020.0, -2080.0, 1260.0), ease(u))
            foc = lerp((430.0, -1250.0, 1060.0), (660.0, -1400.0, 925.0), ease(u))
            return cam(pos, foc)
        if shot == "L2":
            # a slow 12-degree arc round the press, from the south-west
            pos, foc = orbit((-660.0, -1300.0, 1140.0), -124.0 + 12.0 * ease(u), 18.0 + 2.0 * u, 1350.0 - 120.0 * u)
            return cam(pos, foc)
        if shot == "L3":
            O = self.atom_axis
            foc = O + np.array([0.0, 0.0, 480.0 + 10.0 * u])
            pos, _ = orbit(foc, -112.0 + 25.0 * ease(u), 7.0 + 7.0 * ease(u), 1250.0 - 60.0 * u)
            return cam(pos, foc)
        if shot == "L4":
            pos = lerp((-650.0, -3300.0, 1950.0), (-1250.0, -2500.0, 1520.0), ease(u))
            foc = lerp((-1960.0, -1300.0, 1090.0), (-1965.0, -1300.0, 1040.0), ease(u))
            return cam(pos, foc)
        if shot == "L5":
            return l5_camera(t)
        if b == "L6a":
            c = self.edm_c
            wx = self.wire_x(t)
            foc = c + np.array([0.55 * wx, -8.0, -4.0])
            pos = foc + np.array([95.0, -265.0, 85.0])
            return cam(pos, foc)
        if b in ("L6b", "L6c"):
            c = self.pull_c
            v = ramp(t, L6_EDM_END, L6_PULL_END)
            foc = c + np.array([0.0, 0.0, 4.0 + 6.0 * v])
            pos = lerp(c + np.array([120.0, -330.0, 70.0]), c + np.array([62.0, -170.0, 36.0]), ease(v))
            return cam(pos, foc)
        target = np.array([1200.0, -3300.0, 600.0])
        if shot == "Y1":
            pos, _ = orbit(target, -84.0 + 12.0 * u, 37.0, 27500.0)
            return cam(pos, target)
        if shot in ("Y2", "Y3"):
            v = ramp(t, 128.5, 155.5)
            pos, _ = orbit(target, -72.0 + 14.0 * v, 37.0, 27500.0 * (1 - 0.05 * v))
            frac = 0.5 - 0.225 * smooth((t - 133.5) / 2.0)
            return cam(pos, aim_frac(pos, target, frac))
        # C1: from high over the Shuttles' front (55 degrees down, 13 m off) back and up to the high wide. Every
        # point of it is over 11.3 m, above the high-bay lights, the cable trays, their hangers and the hood duct
        # (the only things that tall), so nothing comes near it (check_cams_v2.py, every frame); C2 drifts in 2 %
        if shot == "C1":
            v = ease((t - 155.5) / 11.0)
            f = lerp((1800.0, -1500.0, 1200.0), target, v)
            az = -80.0 + 18.0 * v
            el = 55.0 - 15.0 * v
            dist = math.exp(math.log(13000.0) + (math.log(28000.0) - math.log(13000.0)) * v)
            pos, _ = orbit(f, az, el, dist)
            return cam(pos, aim_frac(pos, f, 0.275))
        v = ramp(t, 166.5, 170.5)
        pos, _ = orbit(target, -62.0, 40.0, 28000.0 * (1 - 0.02 * v))
        return cam(pos, aim_frac(pos, target, 0.275 + 0.225 * smooth((t - 166.5) / 1.5)))

    # ------------------------------------------------------------------------------------------------ overlays
    def label_anchors(self, t):
        """L5's part labels: {part type: (x, y) px} at t, for graphics_v2.py."""
        c = self.camera(t)
        out = {}
        for k, p in self.plate_anchor.items():
            xy = project(c, p)[0]
            out[k] = [float(xy[0]), float(xy[1])]
        return out


def l5_camera(t):
    """L5's camera: a 30-degree orbit round the build plate, coming down from 50 to 32 degrees."""
    s0, s1 = SPAN["L5"]
    u = (t - s0) / (s1 - s0)
    foc = PLATE_TOP + np.array([0.0, 4.0, 4.0])
    pos, _ = orbit(foc, -122.0 + 30.0 * ease(u), 50.0 - 18.0 * ease(u), 330.0 - 20.0 * u)
    return cam(pos, foc)


def l5_anchor_px(t):
    """{part type: (x, y) px} of L5's label anchors at t."""
    c = l5_camera(t)
    return {k: tuple(float(v) for v in project(c, PLATE_TOP + np.array(p))[0]) for k, p in PLATE_ANCHORS.items()}


def stations_for(t):
    """The groups a lab shot is about at t (for the visible-fraction check)."""
    shot = shot_v2(t)
    return {"L1": ["eq_B1", P1.CARRIER], "L2": ["vpress", "vp_shuttle", "vp_ram"], "L4": ["wh_sieve:stack"]}.get(
        shot, [])
