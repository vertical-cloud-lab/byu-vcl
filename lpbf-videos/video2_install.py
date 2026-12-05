#!/usr/bin/env python3
"""Video 2 of issue #444: placing and installing the desktop LPBF printer in CB154, across from the atomizer.

No text anywhere: no title, captions, labels or numbers. The room is PR 441's CB154, the printer is
digital-alloy-lab PR 266's own model (lpbfvid.printer), both on the shared set (lpbfvid.stage). The printer goes
where Sterling put it (2026-11-30): inside the atomizer enclosure, on a bench against the wall that faces the
atomizer, its front to the atomizer across the aisle (stage.LAYOUT "enclosure").

    cd lpbf-videos
    export PATH=/tmp/bin:$PATH
    xvfb-run -a -s "-screen 0 1920x1080x24" python video2_install.py          # -> out/clean/video2_install.mp4
    VIZ3D_SIZE=640x360 VIZ3D_FPS=10 xvfb-run -a python video2_install.py      # a quick draft
    V2_CHECK=1 python video2_install.py                                       # route clearances only, no render
    V2_BEATS=9,10 V2_NAME=video2_b ...                                        # render only some beats (the rest are
                                                                              # applied instantly, so the set is right)

The beats:
   1  CB154 from above, then down to the entrance side: the atomizer in its enclosure, the empty bench across from it
   2  the entrance door opens; the gas module comes in on a lift table
   3  it crosses the room round the island's east end, goes in through the strip curtain of the enclosure's doorway,
      turns on the spot and runs along the aisle to the bench
   4  the table rises to the bench top, the module slides across and along the bench to the wall end, its levelling
      mounts settle, the table lowers
   5  the process module comes the same way and goes straight across beside it (seen close), then the rack (fast);
      the table leaves and the door shuts
   6  connections, one at a time: KF bellows, argon line, O2 sample line, the process fibre from the rack
   7  the sliding guard door and its rail go on across the process and gas modules; the door is tried
   8  services come down the room's west wall, inside the enclosure, beside the gas module: pump exhaust, argon, power
   9  commissioning: a target plate goes in, the doors close, the chamber is pumped and back-filled with argon,
      and the laser draws the 11 x 11 scan-field grid on the target
  10  pull back: the installed printer, and across the aisle the atomizer, in the same enclosure

What is assumed here because no repo documents it is listed in ASSUMPTIONS below.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np                                    # noqa: E402
import pyvista as pv                                  # noqa: E402

from lpbfvid import base, machines, printer, stage    # noqa: E402
from lpbfvid.base import R, S, T                      # noqa: E402
import props as P                                     # noqa: E402  (PR 318: unease, for drives that span a cut)

ASSUMPTIONS = """
* No people are drawn: the lift table rolls and the parts go into place by themselves.
* One scissor lift table (drawn here, 900 x 520 mm top, 430 to 857 mm, the bench's height) carries each module in
  turn. DAL PR 266 only says the 84 kg process module needs a lift table.
* Route: in by the main entrance, east and north round the island's east end (its west end is 0.12 m from the closet
  wall), across to the enclosure's page-bottom doorway and in through its strip curtain, a quarter turn on the spot
  on the open floor inside, then west along the aisle, 60 mm off the bench. This needs the shared set's changes for
  the enclosure layout: no frame post in the doorway, and the chair, tall bin and stool that stood just inside moved
  aside (lpbfvid.stage, lpbfvid.cb154).
* The aisle in front of the bench's left end is blocked for the table by the cabinet and the moved chair, so the gas
  module is set down where the process module goes and slides along the bench to the wall end. It therefore comes
  first; the process module, then the rack, follow.
* The modules come in as built, except the sliding guard door and its rail: the rail reaches 410 mm past the process
  module, across the gas module's front, so they go on after both modules stand.
* Services (pump exhaust, argon, mains) come down the room's west wall inside the enclosure, from under the
  enclosure's roof, in the 250 mm between the wall and the bench's left end, beside the gas module, then along the
  back of the bench. Nothing documents the room's services for this machine. No argon cylinder is added (two-cylinder
  limit). PB1, the power box, is on the model's tray, which the shared set leaves out, so the mains cable ends at the
  rack.
* Commissioning uses a 116 mm square dark target plate on the chamber floor for the 11 x 11 grid (10 mm pitch).
  DAL's optics.md names the grid, not the target.
* A strip of corridor floor is drawn outside the entrance so the table does not arrive over nothing.
* The chamber shell, its door and the guard turn see-through for the close-up, and the laser guard while the process
  fibre goes in; the machine has no viewport.
* Pumping and back-filling are shown as a grey haze leaving and a violet tint filling the chamber, three times.
"""

NAME = os.environ.get("V2_NAME", "video2_install")
_beats = os.environ.get("V2_BEATS", "")
ACTIVE = {int(b) for b in _beats.split(",") if b.strip()} or set(range(1, 11))
CHECK = bool(os.environ.get("V2_CHECK"))
FPS = base.FPS

# ------------------------------------------------------------------------------------------------- geometry
FT = stage.FT
PR_AT = stage.PRINTER_AT
PR_INV = np.linalg.inv(PR_AT)
if stage.LAYOUT != "enclosure":
    raise SystemExit("video2_install.py is written for LPBF_LAYOUT=enclosure (the printer on the bench in the enclosure)")
BENCH = stage.BENCH
EDGE_Y = stage.BENCH_FRONT_Y                          # the bench's front edge, on the aisle (world y)
TOP = BENCH["h"]                                      # 857 mm: the bench top the modules stand on
DOCK_Y = EDGE_Y + 60.0 + 260.0                        # the table's centre line when it stands along that edge
ENT_X = 3750.0                                        # the lane through the entrance (opening x 3109..4267, leaf at 3109)
DOOR_X = 3505.0                                       # the lane through the page-bottom strip doorway (x 3018..3993)
MODS = {m: dict(cx=(e[0] + e[1]) / 2, cy=(e[2] + e[3]) / 2) for m, e in printer.EXTENT.items()}
for _m in MODS.values():
    _m["dock_x"] = stage.PRINTER_XY[0] - _m["cx"]     # the printer is turned 180 deg: its +x is world -x
# where the table stops along the bench for each module: in front of the module's place, except that its left end
# must stay 45 mm clear of the chair the shared set moved to the aisle's far end (850, -1820, r 300): the gas
# module is set down where the process module goes and slides along the bench to its place
TABLE_X_MIN = 1655.0
for _m in MODS.values():
    _m["table_x"] = max(_m["dock_x"], TABLE_X_MIN)
INSTALL_ORDER = ("gas", "process", "rack")


def Rz(deg):
    return R((0, 0, 1), deg)


def to_world(p):
    """Printer frame -> world."""
    return (PR_AT @ np.array([p[0], p[1], p[2], 1.0]))[:3]


def box(x0, x1, y0, y1, z0, z1):
    return pv.Box(bounds=(x0, x1, y0, y1, z0, z1)).triangulate()


def cyl(p0, p1, r, res=20):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    return pv.Cylinder(center=(p0 + p1) / 2, direction=d, radius=r, height=float(np.linalg.norm(d)), resolution=res).triangulate()


def tube(points, r, n=10, res=160):
    pts = np.asarray(points, float)
    return pv.Spline(pts, res).tube(radius=r, n_sides=n, capping=True).triangulate()


# ------------------------------------------------------------------------------------------------- the route
def chaikin(pts, n=4):
    p = np.asarray(pts, float)
    for _ in range(n):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1])
        p = np.array(q)
    return p


class Path2:
    """A smooth floor path through waypoints; pose(f) at fraction f of its length -> (x, y, heading deg)."""

    def __init__(self, pts):
        p = chaikin(pts)
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
        keep = np.r_[True, seg > 1e-6]
        self.p = p[keep]
        self.s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.length = float(self.s[-1])
        d = np.gradient(self.p, self.s, axis=0)
        hd = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        k = np.ones(9) / 9.0                                   # a little smoothing of the heading
        pad = np.r_[np.full(4, hd[0]), hd, np.full(4, hd[-1])]
        self.hd = np.convolve(pad, k, mode="valid")

    def pose(self, f):
        s = min(max(f, 0.0), 1.0) * self.length
        return (float(np.interp(s, self.s, self.p[:, 0])), float(np.interp(s, self.s, self.p[:, 1])),
                math.degrees(float(np.interp(s, self.s, self.hd))))

    def frac_at_y(self, y):
        """The first fraction at which the path reaches world y going north."""
        i = int(np.argmax(self.p[:, 1] >= y))
        return float(self.s[i] / self.length)


TURN_X = 5850.0                       # the lane past the island's east end
# Since the charge station came inside (PR 488, 2026-12-03; lpbfvid.places), the multi-doser's table stands 469 mm
# north of the old turn on the spot at (DOOR_X, DOCK_Y), and a table 0.94 m long turning there sweeps into it (V2_CHECK:
# 0 mm). So the table now turns the corner on the move, a smooth left turn just inside the doorway that ends square to
# the bench at TURN_END_X, before the bench's end (x 2950), and runs on along the aisle from there.
TURN_END_X = DOOR_X - 600.0
TRUNK = [(ENT_X, -10750.0), (ENT_X, -8750.0), (4050.0, -8250.0), (5150.0, -8250.0), (TURN_X, -7700.0), (TURN_X, -5700.0),
         (5450.0, -4650.0), (DOOR_X + 350.0, -4050.0), (DOOR_X, -3650.0), (DOOR_X, -3000.0), (DOOR_X, -2450.0),
         (DOOR_X - 110.0, -2060.0), (DOOR_X - 400.0, DOCK_Y), (TURN_END_X, DOCK_Y)]
PIVOT_MM = 0.0                        # no turn on the spot any more (it was a quarter turn, counted as 1500 mm)


class Route:
    """In by the entrance, round the island's east end and in through the enclosure's page-bottom doorway, turning
    the corner just inside it (one smooth curve), then straight along the aisle to the module's place at the bench.
    The table stands 58 mm off the bench, so it is square to it before it runs alongside, by the bench's end."""

    def __init__(self, mod):
        self.curve = Path2(TRUNK)
        self.xd = MODS[mod]["table_x"]
        self.line = TURN_END_X - self.xd
        self.length = self.curve.length + PIVOT_MM + self.line

    def pose(self, f):
        s = min(max(f, 0.0), 1.0) * self.length
        if s <= self.curve.length:
            return self.curve.pose(s / self.curve.length)
        s -= self.curve.length
        return (TURN_END_X - (s - PIVOT_MM), DOCK_Y, 180.0)

    def frac_at_y(self, y):
        return self.curve.frac_at_y(y) * self.curve.length / self.length

    def frac_at_s(self, s):
        return float(min(max(s / self.length, 0.0), 1.0))


def route(mod):
    return Route(mod)


ROUTES = {m: route(m) for m in MODS}
CART_FRONT, CART_REAR, CART_HALF_W = 450.0, 485.0, 262.0


def check_routes():
    """The least distance from the table's outline (with its push handle) to anything on the floor, along every
    module's route: PR 441's room with the shared set's layout applied (v3_plan.obstacles: walls, the enclosure's
    panels and posts, stations, props, the printer's bench). The modules already on the bench are above the table's
    reach and are not obstacles; the strip curtains part."""
    import v3_plan
    obs = v3_plan.obstacles()
    edge = [(u, v) for u in np.linspace(-CART_REAR, CART_FRONT, 24) for v in (-CART_HALF_W, CART_HALF_W)]
    edge += [(u, v) for u in (-CART_REAR, CART_FRONT) for v in np.linspace(-CART_HALF_W, CART_HALF_W, 10)]
    edge = np.array(edge)
    ok = True
    for mod, path in ROUTES.items():
        worst = (1e9, "", None)
        for f in np.linspace(0, 1, 900):
            x, y, hd = path.pose(f)
            c, s_ = math.cos(math.radians(hd)), math.sin(math.radians(hd))
            pts = np.column_stack([x + edge[:, 0] * c - edge[:, 1] * s_, y + edge[:, 0] * s_ + edge[:, 1] * c])
            for nm, kind, d in obs:
                if kind == "box":
                    dx = np.maximum(np.maximum(d[0] - pts[:, 0], 0), pts[:, 0] - d[1])
                    dy = np.maximum(np.maximum(d[2] - pts[:, 1], 0), pts[:, 1] - d[3])
                    dist = float(np.min(np.hypot(dx, dy)))
                    # an obstacle's corner inside the outline is an overlap
                    lx = (np.array([d[0], d[0], d[1], d[1]]) - x) * c + (np.array([d[2], d[3], d[2], d[3]]) - y) * s_
                    ly = -(np.array([d[0], d[0], d[1], d[1]]) - x) * s_ + (np.array([d[2], d[3], d[2], d[3]]) - y) * c
                    if np.any((lx > -CART_REAR) & (lx < CART_FRONT) & (np.abs(ly) < CART_HALF_W)):
                        dist = 0.0
                else:
                    dist = float(np.min(np.hypot(pts[:, 0] - d[0], pts[:, 1] - d[1])) - d[2])
                    lx = (d[0] - x) * c + (d[1] - y) * s_
                    ly = -(d[0] - x) * s_ + (d[1] - y) * c
                    if -CART_REAR < lx < CART_FRONT and abs(ly) < CART_HALF_W:
                        dist = 0.0
                if dist < worst[0]:
                    worst = (dist, nm, (round(x), round(y), round(hd)))
        flag = "" if worst[0] >= 45.0 else "   <-- too close"
        ok &= worst[0] >= 45.0
        print(f"  {mod:8s} least {worst[0]:6.0f} mm to {worst[1]} at {worst[2]}{flag}")
        print(f"  {mod}: {path.length / 1000:.2f} m, ends {tuple(round(v, 1) for v in path.pose(1.0))}")
    return ok


if CHECK:
    sys.exit(0 if check_routes() else 1)

# ------------------------------------------------------------------------------------------------- the set
sc = base.new_scene(NAME)
# PR 318's rePowder and the charge station inside the enclosure, as videos 4a and 4b draw them (lpbfvid.machines)
SET = stage.build(sc, skip_stations=("atomizer", "doser"))
room, pr = SET.room, SET.printer
ATOM, CS = machines.add(sc, room)
# the cutaway follows the camera on every frame, not only at the cuts: a long move (beat 3's, high in the north-east)
# otherwise ends up behind a wall that was whole when the shot began
sc.frame_hooks.append(room.hook())
CUR = [0]


def beat(n):
    CUR[0] = n
    return n in ACTIVE


def step(seconds, update=None, hold=0.0, cam=None, fov=None):
    """One move. A beat that is not being rendered is applied at once, so later beats start from the right set."""
    if CUR[0] in ACTIVE:
        base.step(sc, seconds, update, hold=hold, cam=cam, fov=fov)
    else:
        if update is not None:
            update(1.0)
        if cam is not None:
            sc.cam = [tuple(c) for c in cam]
        if fov is not None:
            sc.view_angle = fov


def hold(seconds):
    if CUR[0] in ACTIVE and seconds > 0:
        base.step(sc, 1.0 / FPS, None, hold=seconds)


def cut(cam, fov=None):
    """A hard cut: the camera jumps, and the walls between it and the room drop to their curbs (PR 441's rule)."""
    sc.cam = [tuple(c) for c in cam]
    if fov is not None:
        sc.view_angle = fov
    room.cutaway()


def fade(names, a0, a1):
    def up(u):
        for n in names:
            sc.alpha[n] = a0 + (a1 - a0) * u
    return up


def regroup(names, group, parent):
    """Give some actors a group of their own (under `parent`), so they can move on their own."""
    for n in names:
        sc.group_of[n] = group
    sc.parent[group] = parent
    sc.gmat[group] = np.eye(4)
    return group


def prof(f, a=0.14):
    """Rest to rest with a steady middle: the share of a drive covered at fraction f of its time."""
    f = min(max(f, 0.0), 1.0)
    v = 1.0 / (1.0 - a)
    if f < a:
        return 0.5 * v * f * f / a
    if f > 1.0 - a:
        return 1.0 - 0.5 * v * (1.0 - f) ** 2 / a
    return v * (f - a / 2.0)


def span(fn, t0, t1, total):
    """update(u) for the part t0..t1 (s) of a move that lasts `total` s and may run across a cut: Scene.step's
    easing is undone (props.unease), so the move keeps one speed profile from its start to its end."""
    def up(u):
        fn(prof((t0 + (t1 - t0) * P.unease(u)) / total))
    return up


# ---- a strip of corridor floor outside the entrance (the table would otherwise arrive over nothing)
sc.add("v2/corridor floor", box(2350.0, 5050.0, -11900.0, -31.38 * FT - 200.0, -24.0, -2.0), (0.80, 0.79, 0.76), "v2:static",
       ambient=0.36, diffuse=0.56, specular=0.05)


# ------------------------------------------------------------------------------------------------- the lift table
class LiftTable:
    """A scissor lift table: origin on the floor under the top's centre, long side along x, the push handle at -x."""
    L, W = 900.0, 520.0
    H_LOW, H_HIGH = 430.0, TOP
    Z_PIVOT, ARM = 205.0, 800.0
    BLUE, STEEL, DARK = (0.16, 0.30, 0.50), (0.74, 0.76, 0.78), (0.10, 0.10, 0.11)

    def __init__(self, name="cart"):
        self.name, self.h = name, self.H_LOW
        self.pose = (ENT_X, -10750.0, 90.0)
        g = name
        sc.gmat[g] = np.eye(4)
        L, W = self.L, self.W
        frame = box(-L / 2 + 10, L / 2 - 10, -W / 2 + 10, W / 2 - 10, 150, 205)
        sc.add(f"{g}/base", frame, self.BLUE, g, specular=0.3)
        wheels, forks = [], []
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (L / 2 - 90), sy * (W / 2 - 60)
                wheels.append(cyl((x, y - 20, 62), (x, y + 20, 62), 62, 24))
                forks.append(box(x - 20, x + 20, y - 30, y + 30, 100, 150))
        sc.add(f"{g}/wheels", pv.merge(wheels), self.DARK, g, specular=0.2)
        sc.add(f"{g}/forks", pv.merge(forks), self.STEEL, g, specular=0.5)
        hx = -L / 2 - 18
        handle = [cyl((hx + 30, sy * (W / 2 - 45), 180), (hx - 20, sy * (W / 2 - 45), 960), 14) for sy in (-1, 1)]
        handle.append(cyl((hx - 20, -(W / 2 - 45) - 14, 960), (hx - 20, (W / 2 - 45) + 14, 960), 14))
        sc.add(f"{g}/handle", pv.merge(handle), self.BLUE, g, specular=0.3)
        sc.add(f"{g}/pump", pv.merge([cyl((-L / 2 + 150, 0, 205), (-L / 2 + 150, 0, 300), 32), box(-L / 2 + 40, -L / 2 + 120, -40, 40, 205, 245)]),
               self.DARK, g, specular=0.3)
        top = f"{g}:top"
        sc.parent[top] = g
        # the top plate, and under it a stiffening frame inboard of the scissor arms (y +-183..211), as on a real table,
        # so that the arms' upper ends run under the plate beside it rather than up into it
        plat = pv.merge([box(-L / 2, L / 2, -W / 2, W / 2, -45, 0), box(-L / 2 + 30, L / 2 - 30, -178, 178, -70, -45)])
        sc.add(f"{g}/platform", plat, self.STEEL, top, specular=0.45)
        self.arms = []
        for k, sgn in enumerate((1, -1)):
            ag = f"{g}:arm{k}"
            sc.parent[ag] = g
            ys = W / 2 - 55 - 16 * k
            bars = [box(-self.ARM / 2, self.ARM / 2, sy * ys - 6, sy * ys + 6, -24, 24) for sy in (-1, 1)]
            sc.add(f"{g}/arm{k}", pv.merge(bars), self.BLUE, ag, specular=0.3)
            self.arms.append((ag, sgn))
        self.names = [n for n, gg in sc.group_of.items() if gg == g or gg.startswith(g + ":")]
        self.set()

    def set(self, pose=None, h=None):
        if pose is not None:
            self.pose = tuple(pose)
        if h is not None:
            self.h = float(h)
        x, y, hd = self.pose
        sc.gmat[self.name] = T((x, y, 0.0)) @ Rz(hd)
        sc.gmat[f"{self.name}:top"] = T((0, 0, self.h))
        z_up = self.h - 70.0
        rise = max(0.0, z_up - self.Z_PIVOT)
        phi = math.degrees(math.asin(min(0.97, rise / self.ARM)))
        for ag, sgn in self.arms:
            sc.gmat[ag] = T((0, 0, (self.Z_PIVOT + z_up) / 2)) @ R((0, 1, 0), sgn * phi)

    def deck(self):
        """4x4 of the top's centre (world)."""
        x, y, hd = self.pose
        return T((x, y, self.h)) @ Rz(hd)

    def show(self, a=1.0):
        for n in self.names:
            sc.alpha[n] = a


cart = LiftTable()


def ride(mod, dy=0.0, tilt=0.0):
    """Put a module on the table's top: its footprint centre on the top's centre, its own axes along the table's
    (as it stands on the bench when the table is alongside). dy slides it off sideways, toward the table's +y."""
    m = MODS[mod]
    W = cart.deck() @ T((-m["cx"], -m["cy"] + dy, printer.FOOT)) @ R((1, 0, 0), tilt, (0, m["cy"], -printer.FOOT))
    pr.place_module(mod, PR_INV @ W)


def slide_len(mod):
    """How far a module slides from the docked table onto the bench (world mm, toward -y)."""
    return (DOCK_Y + MODS[mod]["cy"]) - stage.PRINTER_XY[1]


def along_len(mod):
    """How far a module then slides along the bench to its place (world mm, toward -x; 0 unless the table stopped
    short of the module's place)."""
    return MODS[mod]["table_x"] - MODS[mod]["dock_x"]


# ------------------------------------------------------------------------------------------------- what comes later
MOD_NAMES = {m: pr.names(module=m) for m in MODS}
LATE = dict(
    hoses=pr.names("Gas-loop + vacuum hoses"),
    argon=pr.names("Argon line"),
    o2=pr.names("O2 sample line"),
    fibre=pr.names("Process fiber"),
    rail=pr.names("Guard door rail"),
    gdoor=pr.names("Sliding guard door", "OD 7+ viewing window", "Guard-door handle"),
)
for k, v in LATE.items():
    assert v, f"no parts for {k}"
late_all = {n for v in LATE.values() for n in v}
for m, names in MOD_NAMES.items():
    MOD_NAMES[m] = [n for n in names if n not in late_all]
    pr.show(names, 0.0)                                   # every module starts out of sight, outside the room
cart.show(0.0)
GRP = {k: regroup(v, f"v2:late:{k}", sc.group_of[v[0]].split(":fix:")[0].split(":mod:")[0]) for k, v in LATE.items() if k != "gdoor"}
GDOOR_GROUP = sc.group_of[LATE["gdoor"][0]]              # the model's own motion group for the guard door

# ---- services down the room's west wall, inside the enclosure, beside the gas module (world mm)
WALL_X = 0.0                                             # the west wall's face in the room (PR 441: plan x 0)
Z_IN = 2650.0                                            # where they come in: just under the enclosure's roof (2680)
port_exh = to_world((904.0, 1.0, -15.0))                 # the scroll pump's exhaust (lpbf_low: "Pump exhaust to the dock")
port_ar = to_world((522.0, 120.0, -110.0))               # the argon regulator's inlet
port_pw = to_world((-710.0, 303.0, -150.0))              # the back of the rack, at the UPS
Y_EXH, Y_AR, Y_PW = port_exh[1] - 130.0, -3054.0, -3080.0   # the drops; the last two run along the bench's back edge
RUNS = {
    "exhaust": dict(r=15.0, color=(0.35, 0.37, 0.40), pts=[
        (WALL_X + 32, Y_EXH, Z_IN), (WALL_X + 32, Y_EXH, 2000.0), (WALL_X + 32, Y_EXH, 1500.0), (WALL_X + 60, Y_EXH + 30, 1290.0),
        (WALL_X + 170, Y_EXH + 110, 1150.0), (port_exh[0] - 150, port_exh[1] + 62, port_exh[2] + 26),
        (port_exh[0] - 40, port_exh[1] + 60, port_exh[2] + 2), (port_exh[0], port_exh[1] + 30, port_exh[2]), tuple(port_exh)]),
    "argon": dict(r=5.0, color=(0.78, 0.80, 0.83), pts=[
        (WALL_X + 24, Y_AR, Z_IN), (WALL_X + 24, Y_AR, 2000.0), (WALL_X + 24, Y_AR, 1180.0), (WALL_X + 60, Y_AR, 990.0),
        (WALL_X + 160, Y_AR - 2, TOP + 16), (600.0, Y_AR - 2, TOP + 12), (port_ar[0] - 55, Y_AR + 10, TOP + 14),
        (port_ar[0] - 30, port_ar[1] - 173.5, TOP + 30), (port_ar[0] - 30, port_ar[1] - 60, port_ar[2] - 14),
        (port_ar[0] - 26, port_ar[1], port_ar[2]), tuple(port_ar)]),
    "power": dict(r=9.0, color=(0.09, 0.09, 0.10), pts=[
        (WALL_X + 26, Y_PW, Z_IN), (WALL_X + 26, Y_PW, 2000.0), (WALL_X + 26, Y_PW, 1180.0), (WALL_X + 64, Y_PW, 980.0),
        (WALL_X + 170, Y_PW - 2, TOP + 14), (900.0, Y_PW - 2, TOP + 10), (1700.0, Y_PW - 2, TOP + 10), (port_pw[0] - 90, Y_PW + 2, TOP + 11),
        (port_pw[0] - 20, Y_PW + 20, TOP + 16), (port_pw[0], port_pw[1] - 30, port_pw[2] - 20), tuple(port_pw)]),
}
NSEG = 14
for nm, run in RUNS.items():
    sp = pv.Spline(np.asarray(run["pts"], float), 14 * 12 + 1)
    pts = sp.points
    run["segs"] = []
    for k in range(NSEG):
        seg = pv.Spline(pts[k * 12:(k + 1) * 12 + 1], 13).tube(radius=run["r"], n_sides=12, capping=True).triangulate()
        n = f"v2/services/{nm}/{k:02d}"
        sc.add(n, seg, run["color"], "v2:static", specular=0.5 if nm == "argon" else 0.25, shown=False)
        run["segs"].append(n)
struts = pv.merge([box(WALL_X, WALL_X + 22, Y_PW - 40.0, Y_EXH + 40.0, z - 20, z + 20) for z in (2450.0, 1950.0, 1450.0)])
sc.add("v2/services/struts", struts, (0.62, 0.64, 0.66), "v2:static", specular=0.5, shown=False)

# ---- commissioning props, in the printer's frame (under the process module's group)
PROC = pr.module_group("process")
CH = pr.meta["P"]
IX, IY, CHZ = CH["ix"], CH["iy"], CH["ch_z"]             # the chamber's inner half-width, half-depth and height
TGT = 116.0
tgt_g = "v2:target"
sc.parent[tgt_g] = PROC
sc.gmat[tgt_g] = np.eye(4)
sc.add("v2/target plate", box(-TGT / 2, TGT / 2, -TGT / 2, TGT / 2, 0.0, 3.0), (0.13, 0.14, 0.16), tgt_g, specular=0.25, shown=False)
PITCH = 10.0
MARKS = []
order = []
for j in range(11):
    row = [(i, j) for i in range(11)]
    order += row if j % 2 == 0 else row[::-1]
for k, (i, j) in enumerate(order):
    x, y = (i - 5) * PITCH, (5 - j) * PITCH             # the first row is the far one (the back of the chamber)
    m = pv.merge([box(x - 3.1, x + 3.1, y - 0.6, y + 0.6, 3.0, 3.25), box(x - 0.6, x + 0.6, y - 3.1, y + 3.1, 3.0, 3.25)])
    n = f"v2/mark/{k:03d}"
    sc.add(n, m, (0.90, 0.91, 0.93), tgt_g, ambient=0.75, diffuse=0.4, specular=0.0, shown=False)
    MARKS.append((n, (x, y)))
gas_g = "v2:gas"                                           # what fills the chamber: air (a grey haze), then argon (violet)
for nm, col, op in (("air", (0.82, 0.84, 0.87), 0.30), ("argon", (0.61, 0.50, 0.82), 0.26)):
    g = f"{gas_g}:{nm}"
    sc.parent[g] = PROC
    sc.gmat[g] = np.eye(4)
    sc.add(f"v2/{nm} in the chamber", box(-IX + 2, IX - 2, -IY + 2, IY - 2, 1.0, CHZ - 2), col, g, opacity=op, specular=0.0,
           ambient=0.55, diffuse=0.5, shown=False)
beam_g, spot_g = "v2:beam", "v2:spot"
for g in (beam_g, spot_g):
    sc.parent[g] = PROC
    sc.gmat[g] = np.eye(4)
sc.add("v2/beam", cyl((0, 0, 0), (0, 0, 1), 1.6, 12), (1.0, 0.42, 0.12), beam_g, ambient=1.0, diffuse=0.0, specular=0.0, shown=False)
sc.add("v2/beam glow", cyl((0, 0, 0), (0, 0, 1), 3.6, 12), (1.0, 0.55, 0.20), beam_g, opacity=0.28, ambient=1.0, diffuse=0.0, specular=0.0,
       shown=False)
sc.add("v2/spot", pv.Sphere(radius=3.4, theta_resolution=14, phi_resolution=10).triangulate(), (1.0, 0.86, 0.45), spot_g, ambient=1.0,
       diffuse=0.0, specular=0.0, shown=False)
# for the audit (collide): the air and argon in the chamber and the laser's light are not bodies; the doorway's strip
# curtains are vinyl and bend round what passes (drawn rigid, swung about their tops), as in videos 4a and 4b
sc.fluids = set(getattr(sc, "fluids", ())) | {"v2/air in the chamber", "v2/argon in the chamber", "v2/beam", "v2/beam glow",
                                              "v2/spot"}
sc.soft = set(getattr(sc, "soft", ())) | {n for n in sc.actors if "/strip/" in n}
PIVOT = np.array([0.0, 0.0, 233.0])                       # the scan pivot above the powder plane (optics.md)
Z_LENS = CH["z_lens0"]                                    # the f-theta lens's lower face


def aim(x, y, z=3.2):
    """Put the beam from the lens's face to (x, y) on the target."""
    tgt = np.array([x, y, z])
    d = tgt - PIVOT
    top = PIVOT + d * ((Z_LENS - PIVOT[2]) / d[2])
    v = tgt - top
    ln = float(np.linalg.norm(v))
    zax = v / ln
    xax = np.cross((0, 1, 0), zax)
    xax /= np.linalg.norm(xax)
    yax = np.cross(zax, xax)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = xax, yax, zax * ln, top
    sc.gmat[beam_g] = M
    sc.gmat[spot_g] = T(tuple(tgt))


GHOST = dict(panels=pr.names("Laser guard panels"), gdoor=LATE["gdoor"], frame=pr.names("Guard frame", "Guard door rail"),
             door=pr.names("Chamber door"), shell=pr.names("Process chamber body"), lid=pr.names("Chamber lid"),
             front=pr.names(step=8) + pr.names("AprilTag plates", "Guard-locking", "Guard-position"),
             drawer=pr.names("Cover-slide drawer", "Drawer"))


def ghost(u):
    """u 0: solid machine; 1: the guard, the chamber door and the chamber shell see-through, for the close-up."""
    for key, a in (("front", 0.05), ("panels", 0.25), ("gdoor", 0.12), ("frame", 0.30), ("door", 0.06), ("shell", 0.24), ("lid", 0.40),
                   ("drawer", 0.45)):
        for n in GHOST[key]:
            sc.alpha[n] = 1.0 + (a - 1.0) * u


# ------------------------------------------------------------------------------------------------- cameras (world mm)
# The enclosure: x 0..4267, y -3139..0, roof 2.68 m (see-through). In it: the bench (x 250..2950, y -3109..-2169,
# top 857), the atomizer (x 1692..2609, y -943..-123, 1.6 m), the heat exchanger (x 1133..1733, y -1401..-797,
# 0.73 m), the cabinet (x 4..514, y -1735..-825, 1.9 m), the vacuum (x 3657..4207, y -1165..-412, 1.1 m).
px, py = stage.PRINTER_XY
CAM_OVER = room.meta_overview()
CAM_ENTR = [(5600.0, -13000.0, 5000.0), (2600.0, -3100.0, 650.0), (0, 0, 1)]         # low, from over the entrance
CAM_DOOR = [(4700.0, -5150.0, 2550.0), (3760.0, -9350.0, 450.0), (0, 0, 1)]          # inside, down the lane to the entrance
# high in the room's south-east, over the CubXL (1.6 m), looking across the island to the enclosure's doorway
CAM_CROSS0 = [(7300.0, -8700.0, 4300.0), (5300.0, -6100.0, 300.0), (0, 0, 1)]
CAM_CROSS1 = [(7000.0, -7300.0, 4300.0), (4000.0, -3900.0, 400.0), (0, 0, 1)]
# inside the enclosure, high in its north-west corner over the desk: the doorway far off, the table coming through it
# toward the camera, turning, and running along the aisle to the bench on the right
CAM_IN_NW = [(900.0, -600.0, 2450.0), (3000.0, -2500.0, 700.0), (0, 0, 1)]
CAM_DOCK = [(2950.0, -1150.0, 1950.0), (1350.0, -2600.0, 930.0), (0, 0, 1)]          # the table at the bench
CAM_PROC = [(2380.0, -1250.0, 1720.0), (1650.0, -2600.0, 1000.0), (0, 0, 1)]         # the process module, close
CAM_HIGH = [(6800.0, -7600.0, 5200.0), (3300.0, -3800.0, 600.0), (0, 0, 1)]          # over the room, for the fast trips
CAM_CONN = [(1800.0, -1480.0, 1680.0), (1150.0, -2700.0, 1060.0), (0, 0, 1)]         # gas module and chamber, from the front
CAM_FIBRE = [tuple(to_world((-230.0, -430.0, 720.0))), tuple(to_world((-470.0, 200.0, 110.0))), (0, 0, 1)]    # rack and optics, from above in front
CAM_GUARD = [(2450.0, -1330.0, 1600.0), (1450.0, -2450.0, 1150.0), (0, 0, 1)]        # the guard's front
CAM_UTIL = [(1500.0, -1700.0, 2050.0), (420.0, -2850.0, 1250.0), (0, 0, 1)]          # the west wall beside the gas module
CAM_FRONT = [tuple(to_world((-260.0, -1250.0, 420.0))), tuple(to_world((0.0, -60.0, 40.0))), (0, 0, 1)]
CAM_CLOSE = [tuple(to_world((-105.0, -400.0, 300.0))), tuple(to_world((0.0, 4.0, 8.0))), (0, 0, 1)]
ax, ay = room.station("atomizer")["xy"]                                                # the atomizer's place (PR 441), not its shape
CAM_BACK0 = [(3900.0, -1500.0, 2300.0), (1750.0, -1550.0, 1000.0), (0, 0, 1)]         # the printer on the left, the atomizer on the right
CAM_BACK1 = [(3700.0, -1350.0, 2450.0), (1700.0, -1600.0, 950.0), (0, 0, 1)]
CAM_END0 = [(6900.0, -6600.0, 4300.0), (2000.0, -1700.0, 700.0), (0, 0, 1)]           # high, from the room's south-east
CAM_END1 = [(6200.0, -6900.0, 5000.0), (2050.0, -1650.0, 700.0), (0, 0, 1)]

# ------------------------------------------------------------------------------------------------- the movie
ok = check_routes()
if not ok:
    print("video2: a route comes too close to something (see above)", flush=True)


def t_at(path, y_or_s, total, by="s"):
    """The time (s) into a `total`-second trip along `path` (prof's speed profile) at which the table reaches
    path length s (mm) or, by="y", first reaches world y going north."""
    f_goal = path.frac_at_s(y_or_s) if by == "s" else path.frac_at_y(y_or_s)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if prof(mid) < f_goal:
            lo = mid
        else:
            hi = mid
    return lo * total


STRIP_CAP = 40.0      # deg: swung further, the rigid 2 m strips reach the multi-doser's table (cb154.Room.push_strips)


def trip(mod, path, back=False, strips=True):
    def at(f):
        cart.set(path.pose(1.0 - f if back else f))
        if mod is not None:
            ride(mod)
        if strips:
            x, y, _ = cart.pose
            room.push_strips(0, (x, y), half_width=480.0, reach=1100.0, height=1700.0, going=-1.0 if back else 1.0,
                             cap=STRIP_CAP)
    return at


# ---- 1. the room, then the entrance side
beat(1)
cut(CAM_OVER, 30.0)
hold(1.5)
step(4.8, None, cam=CAM_ENTR, fov=40.0)
hold(1.3)

# ---- 2. the door opens, the gas module comes in
beat(2)
first = INSTALL_ORDER[0]
path = ROUTES[first]
cart.set(path.pose(0.0), cart.H_LOW)
ride(first)
cart.show(1.0)
pr.show(MOD_NAMES[first], 1.0)
cut(CAM_DOOR, 40.0)
hold(0.5)
step(1.6, room.door_to("entrance", 1.0), hold=0.15)
T1 = 15.0                                                  # s, the whole of the first trip
f_in = 3.3                                                 # s of it seen from the door shot
t_cut = t_at(path, path.curve.length - 2600.0, T1)         # into the enclosure's view 2.6 m before the turn's end
step(f_in, span(trip(first, path), 0.0, f_in, T1))

# ---- 3. across the room, round the island, in through the strip curtain, along the aisle to the bench
beat(3)
cut(CAM_CROSS0, 40.0)
step(t_cut - f_in, span(trip(first, path), f_in, t_cut, T1), cam=CAM_CROSS1)
cut(CAM_IN_NW, 44.0)
step(T1 - t_cut, span(trip(first, path), t_cut, T1, T1), hold=0.3)
room.rest_strips()


def unload(mod, t_rise, t_slide, t_settle, t_lower, cam=None, t_along=0.0):
    D = slide_len(mod)
    A = along_len(mod)

    def rise(u):
        cart.set(h=cart.H_LOW + (cart.H_HIGH - cart.H_LOW) * u)
        ride(mod)
    step(t_rise, rise, hold=0.15 if t_rise > 1.5 else 0.0, cam=cam)

    def slide(u):
        ride(mod, dy=D * u, tilt=0.0)
    step(t_slide, slide)
    if A > 1.0:
        # along the bench to its place (the printer's +x is world -x)
        step(t_along, lambda u: pr.place_module(mod, T((-A * (1.0 - u), 0.0, 0.0))), hold=0.1)

    def settle(u):                                         # the levelling mounts take up: a small rock, then level
        w = math.sin(u * math.pi * 2.0) * (1.0 - u) * 0.55
        # about the edge of the feet that stays down, so that the other side lifts and nothing sinks into the bench
        e = printer.EXTENT[mod]
        M = R((1, 0, 0), w, (0.0, e[2] if w >= 0.0 else e[3], -printer.FOOT))
        pr.place_module(mod, M)
    step(t_settle, settle)
    pr.place_module(mod, np.eye(4))
    step(t_lower, lambda u: cart.set(h=cart.H_HIGH + (cart.H_LOW - cart.H_HIGH) * u))


# ---- 4. up to the bench top, across, along to the wall end, down
beat(4)
cut(CAM_DOCK, 40.0)
hold(0.4)
unload(first, 2.0, 2.2, 1.0, 1.3, t_along=2.4)
hold(0.3)

# ---- 5. the process module (close), then the rack (fast); the table leaves and the door shuts
beat(5)
prev = first
for mod in INSTALL_ORDER[1:]:
    cut(CAM_HIGH, 38.0)
    step(2.1, span(trip(None, ROUTES[prev], back=True), 0.0, 2.1, 2.1))
    cart.set(ROUTES[mod].pose(0.0))                        # outside, out of sight: the next module goes on the table
    ride(mod)
    pr.show(MOD_NAMES[mod], 1.0)
    room.rest_strips()
    TT = 3.4 if mod == "process" else 3.1                  # the whole trip, fast; its last second from inside
    step(TT - 1.0, span(trip(mod, ROUTES[mod]), 0.0, TT - 1.0, TT))
    cut(CAM_IN_NW, 44.0)
    step(1.0, span(trip(mod, ROUTES[mod]), TT - 1.0, TT, TT), hold=0.2 if mod == "process" else 0.0)
    room.rest_strips()
    if mod == "process":                                   # the heavy core: across slowly, seen close
        cut(CAM_PROC, 40.0)
        unload(mod, 1.6, 2.0, 0.9, 1.0)
    else:
        unload(mod, 0.8, 1.2, 0.5, 0.6)
    prev = mod
cut(CAM_IN_NW, 44.0)
step(1.0, span(trip(None, ROUTES[prev], back=True), 0.0, 1.0, 2.6))
cut(CAM_DOOR, 40.0)
step(1.6, span(trip(None, ROUTES[prev], back=True), 1.0, 2.6, 2.6))
cart.show(0.0)
room.rest_strips()
step(1.1, room.door_to("entrance", 0.0, 1.0), hold=0.3)

# ---- 6. connections
beat(6)


def drop_in(key, dz=55.0, world_dir=(0.0, 0.0, 1.0)):
    """A late part comes in from dz mm away along world_dir (straight down, from above, by default) as it fades in."""
    names, g = LATE[key], GRP[key]
    Rp = sc.world(sc.parent[g])[:3, :3]                    # the printer's frame is turned 180 deg in the room
    d = Rp.T @ (np.asarray(world_dir, float) / np.linalg.norm(world_dir))

    def up(u):
        sc.gmat[g] = T(tuple(dz * (1.0 - u) * d))
        for n in names:
            sc.alpha[n] = min(1.0, u * 1.6)
    return up


def feed_in(key, source):
    """A cable fed out along its own length from its end at `source` (an actor), rather than moved into place. The
    process fibre runs from the laser source in the rack through a port in the guard to the head: every straight move
    that would bring it in passes it through the rack's side panel or the guard, so it is drawn growing from the
    source (cut back by its distance from that end along its own surface, scipy's Dijkstra on the mesh's edges)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    names, g = LATE[key], GRP[key]
    Wg = sc.world(g)
    src = pv.wrap(sc.actors[source].GetMapper().GetInput())
    Ws = sc.world(sc.group_of[source])
    c_src = np.linalg.inv(Wg) @ np.append(Ws[:3, :3] @ np.asarray(src.center) + Ws[:3, 3], 1.0)
    full, dist = {}, {}
    for n in names:
        m = pv.wrap(sc.actors[n].GetMapper().GetInput()).copy()
        cm = m.clean(tolerance=1e-3, absolute=True)        # welded, so the edges join the tube's pieces
        f = np.asarray(cm.faces).reshape(-1, 4)[:, 1:]
        e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
        w = np.linalg.norm(cm.points[e[:, 0]] - cm.points[e[:, 1]], axis=1)
        G = coo_matrix((w, (e[:, 0], e[:, 1])), shape=(cm.n_points, cm.n_points)).tocsr()
        start = int(np.argmin(np.linalg.norm(cm.points - c_src[:3], axis=1)))
        dd = dijkstra(G, directed=False, indices=start)
        dd[~np.isfinite(dd)] = dd[np.isfinite(dd)].max()
        dist[n] = dd[cKDTree(cm.points).query(m.points)[1]]
        full[n] = m
    top = max(float(d.max()) for d in dist.values())

    def up(u):
        for n in names:
            if u >= 1.0:
                sc.set_mesh(n, full[n])
            else:
                m = full[n].copy()
                m["feed"] = dist[n]
                sc.set_mesh(n, m.clip_scalar(scalars="feed", value=max(u, 1e-3) * top, invert=True)
                            .triangulate())
            sc.alpha[n] = 1.0 if u > 0.0 else 0.0
    return up


cut(CAM_DOCK, 40.0)                                        # back inside the enclosure, then in to the gas module
step(1.8, None, cam=CAM_CONN, fov=36.0)
step(1.5, drop_in("hoses"), hold=0.25)
step(1.0, drop_in("argon"), hold=0.2)
step(1.0, drop_in("o2", 70.0, (-1.0, 1.0, 0.0)), hold=0.35)     # from the back left: straight down passes it
                                                            # through the hoses
cut(CAM_FIBRE, 38.0)
hold(0.3)
GUARD_SEE = GHOST["panels"] + GHOST["lid"]                 # the laser guard turns see-through while the fibre goes in
step(0.5, fade(GUARD_SEE, 1.0, 0.3))
step(1.5, feed_in("fibre", pr.names("Fiber laser source")[0]), hold=0.6)
step(0.5, fade(GUARD_SEE, 0.3, 1.0))

# ---- 7. the guard door and its rail
beat(7)
cut(CAM_GUARD, 36.0)
hold(0.3)
rail_g = GRP["rail"]


def rail_on(u):
    sc.gmat[rail_g] = T((0.0, -260.0 * (1.0 - u), 0.0))
    for n in LATE["rail"]:
        sc.alpha[n] = min(1.0, u * 2.0)


def gdoor_on(u):
    sc.gmat[GDOOR_GROUP] = T((0.0, -260.0 * (1.0 - u), 0.0))
    for n in LATE["gdoor"]:
        sc.alpha[n] = min(1.0, u * 2.0)


step(1.3, rail_on, hold=0.1)
step(1.3, gdoor_on, hold=0.2)
pr.set(gdoor=0.0)
step(1.6, pr.to(gdoor=515.0), hold=0.3)

# ---- 8. services down the room's west wall, beside the gas module
beat(8)
cut(CAM_UTIL, 38.0)
hold(0.3)


def grow(run):
    segs = RUNS[run]["segs"]

    def up(u):
        k = u * len(segs)
        for i, n in enumerate(segs):
            sc.alpha[n] = min(1.0, max(0.0, k - i))
    return up


step(0.6, fade(["v2/services/struts"], 0.0, 1.0))
step(1.7, grow("exhaust"), hold=0.15)
step(1.5, grow("argon"), hold=0.15)
step(1.9, grow("power"), hold=0.6)

# ---- 9. commissioning
beat(9)
cut(CAM_FRONT, 34.0)
hold(0.3)
step(1.1, pr.to(door=95.0), hold=0.15)
sc.alpha["v2/target plate"] = 1.0
WAY = [(0.0, -560.0, 150.0), (0.0, -330.0, 62.0), (0.0, -150.0, 42.0), (0.0, 0.0, 42.0), (0.0, 0.0, 0.0)]
way = np.array(WAY)
wlen = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]


def target_in(u):
    s = u * wlen[-1]
    sc.gmat[tgt_g] = T(tuple(np.interp(s, wlen, way[:, k]) for k in range(3)))


target_in(0.0)
step(2.6, target_in, hold=0.3)
step(1.0, pr.to(door=0.0), hold=0.1)
step(1.4, pr.to(gdoor=0.0), hold=0.2)
step(2.6, ghost, cam=CAM_CLOSE, fov=30.0, hold=0.3)
AIR, ARGON = "v2/air in the chamber", "v2/argon in the chamber"
sc.alpha[AIR] = 1.0
ar_g = f"{gas_g}:argon"


def pump(u):                                               # the haze thins out toward the vacuum port on the right wall
    sc.alpha[AIR] = 1.0 - u
    sc.alpha[ARGON] = sc.alpha[ARGON] * (1.0 - u) if sc.alpha[ARGON] > 0 else 0.0


def fill_from(a0):
    def up(u):                                             # argon comes in from the inlet plenum on the left wall
        sc.gmat[ar_g] = S((max(u, 1e-3), 1.0, 1.0), (-IX + 2, 0.0, 0.0))
        sc.alpha[ARGON] = a0 + (1.0 - a0) * min(1.0, u * 1.5)
    return up


def drain(u):
    sc.gmat[ar_g] = S((max(1.0 - u, 1e-3), 1.0, 1.0), (IX - 2, 0.0, 0.0))
    sc.alpha[ARGON] = 1.0 - 0.6 * u


if CUR[0] in ACTIVE:
    base.step(sc, 1.5, pump, hold=0.2)                     # first cycle, slow
    base.step(sc, 1.5, fill_from(0.0), hold=0.25)
    for _ in range(2):                                     # two more, fast
        base.step(sc, 0.6, drain)
        sc.alpha[ARGON] = 0.0
        base.step(sc, 0.6, fill_from(0.0), hold=0.1)
sc.gmat[ar_g] = np.eye(4)
sc.alpha[AIR] = 0.0
step(0.7, fade([ARGON], 1.0, 0.45), hold=0.2)             # the argon stays; the tint eases off so the laser reads

# first light: the 11 x 11 scan-field grid
sc.alpha["v2/beam"] = sc.alpha["v2/beam glow"] = sc.alpha["v2/spot"] = 1.0


def burn(k0, k1):
    def up(u):
        f = k0 + (k1 - k0) * u
        k = min(int(f), len(MARKS) - 1)
        for i in range(k0, min(k + 1, len(MARKS))):
            sc.alpha[MARKS[i][0]] = 1.0
        a = np.array(MARKS[k][1])
        b = np.array(MARKS[min(k + 1, len(MARKS) - 1)][1])
        t = min(1.0, max(0.0, (f - k) * 1.6 - 0.6))        # dwell on the mark, then jump to the next
        aim(*(a + (b - a) * t))
    return up


aim(*MARKS[0][1])
step(2.8, burn(0, 11))                                     # the first row, slowly
step(4.2, burn(11, len(MARKS)))                            # the rest, fast
for n, _ in MARKS:
    sc.alpha[n] = 1.0
sc.alpha["v2/beam"] = sc.alpha["v2/beam glow"] = sc.alpha["v2/spot"] = 0.0
hold(1.1)

# ---- 10. pull back: the printer installed, the atomizer across the aisle in the same enclosure
beat(10)


def unghost(u):
    ghost(1.0 - min(1.0, u * 1.5))
    sc.alpha[ARGON] = 0.45 * (1.0 - min(1.0, u * 2.0))


step(2.0, unghost, cam=CAM_FRONT, fov=34.0)
cut(CAM_BACK0, 42.0)                                       # the printer, and across the aisle the atomizer
hold(0.4)
step(3.6, None, cam=CAM_BACK1, fov=40.0, hold=0.4)
cut(CAM_END0, 34.0)                                        # the room from high in the south-east: the enclosure, both machines
hold(0.3)
step(4.5, None, cam=CAM_END1, fov=32.0, hold=1.6)

print(sc.save(), flush=True)
