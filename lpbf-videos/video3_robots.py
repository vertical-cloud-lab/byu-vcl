#!/usr/bin/env python3
"""Video 3 (issue #444): two UR12e arms, each on a MiR250, arrive in CB154. No text.

    cd lpbf-videos
    export PATH=/tmp/bin:$PATH        # an ffmpeg, if none is installed
    xvfb-run -a -s "-screen 0 1920x1080x24" python video3_robots.py        # -> out/clean/video3_robots.mp4
    VIZ3D_SIZE=640x360 VIZ3D_FPS=10 xvfb-run -a python video3_robots.py     # a quick draft
    python video3_robots.py audit                                           # floor clearances only, no render
    V3_PART=1/2 ... ; V3_PART=2/2 ... ; python video3_robots.py join 2      # render in parts, then join them

The set is lpbfvid.stage (CB154 from PR 441, the printer from DAL PR 266 on its bench inside the atomizer enclosure,
opposite the atomizer). Each unit is PR 318's own (lpbfvid.robots.MobileArm): MiR250, cabinet, the three base
cameras, the UR arm with its gripper and wrist camera, and the Class D extinguisher on the cabinet's back.

What happens (story order; the drives are sped up, the looks are not):
  1. The room from above, as PR 441's overview frames it; down to a fixed view of the entrance from inside.
  2. The entrance opens. Unit 1 drives in from corridor 101, then unit 2; arms folded.
  3. Unit 1 stops in the open floor between the island and the enclosure. A slow half-orbit: the extinguisher in
     its bracket on the back, the mast camera, the two end cameras, the wrist camera. The arm unfolds, turns its
     wrist camera over the room, closes and opens its gripper.
  4. Unit 1 goes to the enclosure's page-bottom doorway and looks in through the strip curtain at the atomizer,
     then parks. Unit 2 drives in through the page-right doorway's strip curtain, round the end of the printer's
     bench to the printer's front, reads the two tag plates on its guard with the wrist camera, then drives back
     out the same way and parks.
  5. Both on their chargers against the page-top wall, arms folded. Back out to the overview.

Not documented anywhere, so assumed here (see also lpbfvid/stage.py and v3_chargers.py):
  * the routes; 0.8 m/s at most, PR 318's MiR250 ramps;
  * a MiR charger at each parking spot (PR 318's model) and a 2.4 m wide strip of corridor outside the entrance;
  * the two frame posts PR 441 draws inside the strip doorways are left out (lpbfvid.cb154), and the chair, the
    tall bin and the stool just inside them are moved aside (lpbfvid.stage.AISLE_PROPS): with them no doorway has
    the 0.79 m a unit needs (v3_plan.py measures it). Through the page-right doorway a unit then has about 90 mm on
    each side;
  * unit 1 looks in by reaching through the page-bottom curtain rather than driving in (a choice of story, not of
    room); unit 2 enters through the page-right doorway, the one nearest the chargers, heading west, and leaves
    heading east, each time centred on the opening (the Class D unit hangs off one side, so the line through the
    doorway differs by direction: YD in, YE out);
  * unit 2 sets off for the printer 4 s after unit 1 folds its arm, so that unit 1 is on its charger before unit 2
    crosses its lane; the two units are never nearer than 69 mm, the gap between them on their chargers.
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np                     # noqa: E402

from lpbfvid import base, machines, stage, robots   # noqa: E402
from lpbfvid.base import R, T          # noqa: E402

import props as P                      # noqa: E402  (PR 318)
import scene                           # noqa: E402

import v3_chargers                     # noqa: E402
import v3_plan                         # noqa: E402

NAME = "video3_robots"
FPS = base.FPS
DEG = math.pi / 180.0

# ----------------------------------------------------------------------------------------------- places (world mm)
DOOR_X = 3620.0                              # the line through the entrance: 176 mm off the open leaf, 149 mm off the jamb
C1 = (DOOR_X, -10900.0, 90.0)                # unit 1 waits in the corridor, facing the door
C2 = (5300.0, -10965.0, 180.0)               # unit 2 waits further along the corridor
P1 = (DOOR_X, -8110.0)                       # inside, clear of the open leaf
P2 = (5850.0, -7820.0)                       # past the island's end, clear of the two chairs
LOOK = (4700.0, -4550.0)                     # open floor between the island and the enclosure
DOOR_S = (3600.0, -3780.0)                   # facing the enclosure's page-bottom doorway, nose 216 mm off the curtain
PARK1, PARK2 = v3_chargers.PARK
DOCK = stage.PRINTER_DOCK                    # (x, y, 180): the arm's side to the printer's front, inside the enclosure
ATOMIZER = (2150.0, -530.0, 1000.0)          # what the wrist camera looks at through the curtain (PR 441's station)
CURTAIN_Y = -10.3 * stage.FT                 # the page-bottom face's plane
# unit 2's way in and out through the page-right doorway (y -2865 .. -1890 at x 4267): the unit is 584 mm wide plus
# its Class D unit's 206.5 mm on the -y side of the MiR, so it is centred on the opening at a different y for each
# direction (heading 180 in, 0 out)
DOOR_E_MID = -(6.2 + 9.4) / 2 * stage.FT     # the opening's centre line
YD = DOOR_E_MID - 103.25                     # heading 180: the Class D unit to the north
YE = DOOR_E_MID + 103.25                     # heading 0: the Class D unit to the south
OUT_X = 4900.0                               # just outside that doorway
# inside, as video 4b's arm 2 goes (video4b_print.a2_legs): west through the doorway to IN_X, then diagonally up
# between the bench's end (x 2950, y -2169) and the multi-doser's table (x 3515, y -1380; lpbfvid.places, inside the
# enclosure since PR 488's review) to BEND, then west along the aisle to the dock. Out the same way backwards, down to
# the line through the doorway that leaves the Class D unit room on the -y side (heading 0), then forward out
IN_X = 3750.0
BEND = (3050.0, -1750.0)
BACK = (3600.0, YE)

# every drive: unit, start pose, [(points, end heading, reverse the first leg), ...]
DRIVES = {
    "a1_in": ("arm1", C1, [([P1, P2, (P2[0], LOOK[1]), LOOK], None, False)]),
    "a2_in": ("arm2", C2, [([(DOOR_X, C2[1]), P1, P2], 90.0, False)]),
    "a1_door": ("arm1", (*LOOK, 180.0), [([(DOOR_S[0], LOOK[1]), DOOR_S], None, False)]),
    "a1_park": ("arm1", (*DOOR_S, 90.0), [([(DOOR_S[0], -4100.0)], None, True),
                                          ([(PARK1[0], -4100.0), PARK1[:2]], 90.0, False)]),
    # north past the island's end and the enclosure, west to the page-right doorway; then in through its curtain,
    # past the bench's end and along the printer's front to the dock
    "a2_dock": ("arm2", (*P2, 90.0), [([(P2[0], YD), (OUT_X, YD)], None, False),
                                      ([(IN_X, YD)], None, False), ([BEND], None, False),
                                      ([DOCK[:2]], 180.0, False)]),
    # back out of the dock the way it came, past the bench's end, and out through the curtain; then to the charger
    "a2_park": ("arm2", DOCK, [([BEND], None, True), ([BACK], None, True),
                               ([(OUT_X, YE)], None, False),
                               ([(PARK2[0], YE), PARK2[:2]], 90.0, False)]),
}
STRIPS = {"a2_dock": (1, -1.0), "a2_park": (1, 1.0)}   # drives that pass a strip curtain: which one, and the way the
                                                      # unit goes through it along x (cb154.Room.push_strips)
STRIP_CAP = 40.0                                      # the most the strips swing (deg), as in video 4b

# ----------------------------------------------------------------------------------------------- cameras
A2_DELAY = 4.0                               # s after unit 1 folds that unit 2 sets off: unit 1 is on its charger before unit 2 crosses its lane

CAM_ENTRANCE = [(6900.0, -6000.0, 1750.0), (4000.0, -8700.0, 800.0), (0, 0, 1)]
CAM_FLOOR = [(1900.0, -3900.0, 2400.0), (5200.0, -5900.0, 700.0), (0, 0, 1)]
ORBIT = dict(focal=(LOOK[0], LOOK[1], 880.0), dist=2500.0, el=17.0, az0=155.0, az1=42.0)
CAM_TOUR = [(6900.0, -4000.0, 2100.0), (3900.0, -4100.0, 800.0), (0, 0, 1)]
CAM_REACH = [(5600.0, -4500.0, 1900.0), (3550.0, -3250.0, 1150.0), (0, 0, 1)]     # outside, across the doorway
CAM_NE = [(9600.0, 2300.0, 6600.0), (4500.0, -3400.0, 300.0), (0, 0, 1)]         # high, outside the north-east corner
CAM_IN = [(2050.0, -850.0, 2450.0), (3700.0, -2650.0, 700.0), (0, 0, 1)]          # in the enclosure, high over the atomizer, toward the page-right doorway
CAM_PRINTER = [(1350.0, -1150.0, 2350.0), (2150.0, -2250.0, 1150.0), (0, 0, 1)]   # in the enclosure, over the heat exchanger: the printer's front, the dock


def overview(room, dist=22500.0):
    """PR 441's three-quarter overview (az 36, el 47 about the room's middle), at `dist`."""
    t = np.array([room.W / 2, -(room.L / 2 + 300.0), 300.0])
    az, el = math.radians(36.0), math.radians(47.0)
    eye = t + dist * np.array([math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)])
    return [tuple(eye), tuple(t), (0, 0, 1)]


def spline(keys, u):
    """Catmull-Rom through `keys` (arrays), u 0..1 over the whole run."""
    k = [np.asarray(a, float) for a in keys]
    n = len(k) - 1
    f = min(max(u, 0.0), 1.0) * n
    i = min(int(f), n - 1)
    t = f - i
    p0, p1, p2, p3 = k[max(i - 1, 0)], k[i], k[i + 1], k[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def fly(cams):
    """A camera path through [eye, focal, up] keys -> f(u) -> [eye, focal, up]."""
    eyes = [c[0] for c in cams]
    focs = [c[1] for c in cams]
    return lambda u: [tuple(spline(eyes, u)), tuple(spline(focs, u)), (0, 0, 1)]


# ----------------------------------------------------------------------------------------------- the story clock
class Track:
    """Moves played one after another on the story clock. PR 318's moves read the robot's state when they are
    made, so every move is made during planning, in order, and run to its end before the next is made; play() then
    replays them."""

    def __init__(self):
        self.segs = []          # [t0, dur, update, done]
        self.t = 0.0

    def wait_until(self, t):
        self.t = max(self.t, t)
        return self.t

    def add(self, dur, update):
        t0 = self.t
        self.segs.append([t0, float(dur), update, False])
        update(1.0)             # leave the robot where this move ends, for the next move to start from
        self.t = t0 + dur
        return t0

    def rewind(self):
        for s in self.segs:
            s[3] = False

    def play(self, t):
        for s in self.segs:
            t0, dur, up, done = s
            if done:
                continue
            if t >= t0 + dur:
                up(1.0)
                s[3] = True
            elif t > t0:
                up(base.ease((t - t0) / dur))
                break
            else:
                break


class Cutaway:
    """PR 441's cutaway rule, with a short fade instead of a pop: a wall with the camera on its outer side drops to
    its curb. With the camera inside the lab nothing is cut, so the closet's walls stay whole."""

    def __init__(self, sc, room, seconds=0.45):
        self.sc, self.room = sc, room
        self.walls = room.meta["room"]["walls"]
        self.members = {i: {role: list(sc.members(g)) for role, g in gs.items()} for i, gs in room.wall_groups.items()}
        self.f = {i: None for i in room.wall_groups}
        self.rate = 1.0 / max(1.0, seconds * FPS)
        self.outline = np.array([room.xy(*p) for p in room.meta["room"]["outline"]])

    def inside(self, eye):
        """Is the camera in the lab itself (the L-shaped room, below the wall tops)?"""
        if eye[2] > self.room.H:
            return False
        x, y, poly, hit = eye[0], eye[1], self.outline, False
        for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, axis=0)):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                hit = not hit
        return hit

    def __call__(self, sc):
        eye = np.asarray(sc.cam[0], float)
        inside = self.inside(eye)
        for i, roles in self.members.items():
            target = 0.0
            if not inside and i < len(self.walls):
                w = self.walls[i]
                a = np.array(self.room.xy(*w["a"]))
                n = np.array([w["n"][0], -w["n"][1]], float)
                if float((eye[:2] - a) @ n) > 10.0 and w.get("cut", True) is not False:
                    target = 1.0
            f = target if self.f[i] is None else self.f[i] + float(np.clip(target - self.f[i], -self.rate, self.rate))
            self.f[i] = f
            for role, names in roles.items():
                a_ = f if role == "curb" else 1.0 - f
                for nm in names:
                    sc.alpha[nm] = a_
        return inside


# ----------------------------------------------------------------------------------------------- the clip
def part_strips(room, tcp, x_arm, z_arm=1300.0, half=85.0):
    """The page-bottom doorway's strips part sideways round an arm reaching through at x_arm: each strip in its way
    swings about its top, in the curtain's plane, by just enough to clear it."""
    sc = room.sc
    depth = float(np.clip((tcp[1] - (CURTAIN_Y - 40.0)) / 180.0, 0.0, 1.0))
    for s in room.strips.get(0, []):
        top = s["top"]
        c = top[0]
        ang = 0.0
        if depth > 0 and abs(c - x_arm) < 100.0 + half:
            if c <= x_arm:
                need = (c + 100.0) - (x_arm - half)          # its right edge has to move left this far, at the arm
                ang = math.degrees(math.atan2(max(need, 0.0), top[2] - z_arm))
            else:
                need = (x_arm + half) - (c - 100.0)
                ang = -math.degrees(math.atan2(max(need, 0.0), top[2] - z_arm))
        # about the curtain's normal (+y) through the strip's top: a positive angle carries the bottom to -x
        sc.gmat[s["group"]] = R((0, 1, 0), ang * depth, tuple(top)) if ang else np.eye(4)


def tool(p, toward):
    d = np.asarray(toward, float)
    return robots.tool_level(p, tuple(d / np.linalg.norm(d)))


def plan(sc, room, a1, a2):
    """Lay every move on the story clock. -> (tracks, marks): marks are story times the shots are cut on."""
    rb1, rb2 = a1.rb, a2.rb
    park = robots.PARK
    marks = {}
    door, t1, t2 = Track(), Track(), Track()

    def drive(track, arm, key, k=None):
        unit, start, legs = DRIVES[key]
        side, going = STRIPS.get(key, (None, None))
        on_move = (lambda pose, s=side, g=going: room.push_strips(s, pose[:2], going=g, cap=STRIP_CAP)) \
            if side is not None else None
        t0 = track.t
        for pts, end_heading, reverse_first in (legs if k is None else
                                                 [legs[i] for i in (k if isinstance(k, tuple) else (k,))]):
            up, secs = arm.route(pts, end_heading=end_heading, reverse_first=reverse_first, on_move=on_move)
            track.add(secs, up)
        return t0

    # ---- 2. the entrance opens; unit 1 in, then unit 2
    door.add(1.6, lambda u: room.door("entrance", u))
    t1.wait_until(1.0)
    drive(t1, a1, "a1_in")
    marks["a1_at_look"] = t1.t
    t2.wait_until(0.8)
    drive(t2, a2, "a2_in")
    marks["a2_at_p2"] = t2.t
    # where unit 1 is when it leaves P2 northwards: the cut from the entrance view to the floor view
    _, _, legs = DRIVES["a1_in"]
    marks["a1_leaves_p2"] = 1.0 + sum(P.ramp_secs(d, robots.MIR_SPEED) for d in (
        math.dist(C1[:2], P1), math.dist(P1, P2))) + 2 * P.ramp_secs(78.0, robots.TURN_RATE, 60.0)
    door.wait_until(marks["a2_at_p2"] - 3.0)
    door.add(1.8, lambda u: room.door("entrance", 1.0 - u))

    # ---- 3. the close look, then unit 1's arm wakes
    marks["orbit0"] = marks["a1_at_look"] + 0.3
    marks["orbit1"] = marks["orbit0"] + 9.5
    t1.wait_until(marks["orbit1"] + 0.2)
    bx, by = a1.local((0.0, 130.0, 0.0))[:2]                      # the arm's base, world
    looks = [((bx, by - 800.0, 1400.0), (0, -1, 0)), ((bx + 720.0, by - 420.0, 1450.0), (0.8, -0.6, 0)),
             ((bx - 720.0, by - 420.0, 1450.0), (-0.8, -0.6, 0))]
    t1.add(2.2, rb1.joint_to(Tw=tool(*looks[0]), check=False))
    t1.wait_until(t1.t + 0.4)
    t1.add(2.0, rb1.joint_to(Tw=tool(*looks[1]), check=False))
    t1.wait_until(t1.t + 0.3)
    t1.add(2.8, rb1.joint_to(Tw=tool(*looks[2]), check=False))
    t1.wait_until(t1.t + 0.3)
    t1.add(0.6, rb1.grip_to(0.9))
    t1.add(0.6, rb1.grip_to(0.0))
    marks["wake1"] = t1.t + 0.2

    # ---- 4a. unit 1 folds, goes to the enclosure's doorway and looks in through the strips
    t1.wait_until(marks["wake1"])
    t1.add(2.4, rb1.joint_to(park))                 # planned (collide): the nearest way swings the upper arm through
    drive(t1, a1, "a1_door")                          # the unit's camera mast
    marks["a1_at_door"] = t1.t
    bx, by = a1.local((0.0, 130.0, 0.0))[:2]
    x_arm = bx + 50.0
    pre = tool((x_arm, CURTAIN_Y - 190.0, 1350.0), (0, 1, 0))
    inn = tool((x_arm, CURTAIN_Y + 360.0, 1350.0), (0, 1, 0))
    see = tool((x_arm - 40.0, CURTAIN_Y + 340.0, 1340.0), np.array(ATOMIZER) - np.array([x_arm - 40.0, CURTAIN_Y + 340.0, 1340.0]))

    def with_strips(up):
        def f(u):
            up(u)
            part_strips(room, rb1.tcp_world()[:3, 3], x_arm)
        return f

    t1.add(2.6, rb1.joint_to(Tw=pre, check=False))
    t1.add(2.4, with_strips(rb1.line_to(inn)))
    t1.add(1.6, with_strips(rb1.joint_to(Tw=see, check=False)))
    marks["a1_looking"] = t1.t
    t1.wait_until(t1.t + 1.2)
    marks["a1_withdraw"] = t1.t
    t1.add(1.2, with_strips(rb1.joint_to(Tw=inn, check=False)))
    t1.add(2.2, with_strips(rb1.line_to(pre)))
    t1.add(2.4, rb1.joint_to(park, check=False))
    marks["a1_folded"] = t1.t

    # ---- 4b. unit 1 to its charger while unit 2 goes round to the page-right doorway, in, and to the printer's dock
    drive(t1, a1, "a1_park")
    marks["a1_parked"] = t1.t
    t2.wait_until(marks["a1_folded"] + A2_DELAY)
    drive(t2, a2, "a2_dock", 0)
    marks["a2_at_door"] = t2.t
    drive(t2, a2, "a2_dock", (1, 2, 3))
    marks["a2_at_dock"] = t2.t
    t2.wait_until(marks["a1_parked"])
    # the two tag plates on the guard's front-left post (printer frame x -400, y -267, z -32 and +228)
    Mp = stage.PRINTER_AT
    tags = [(Mp @ np.array([-400.0, -267.0, z, 1.0]))[:3] for z in (228.0, -32.0)]
    views = [tool((tg[0], tg[1] + 230.0, tg[2]), (0, -1, 0)) for tg in tags]
    t2.add(2.6, rb2.joint_to(Tw=views[0]))          # planned, as unit 1's fold above
    t2.wait_until(t2.t + 0.5)
    t2.add(1.6, rb2.line_to(views[1]))
    t2.wait_until(t2.t + 0.6)
    marks["a2_read"] = t2.t
    t2.add(2.4, rb2.joint_to(park))
    marks["a2_folded"] = t2.t
    drive(t2, a2, "a2_park", (0, 1))
    drive(t2, a2, "a2_park", 2)
    marks["a2_out"] = t2.t
    drive(t2, a2, "a2_park", 3)
    marks["a2_parked"] = t2.t

    # back to the start
    for tr in (door, t1, t2):
        tr.rewind()
    a1.set(C1)
    a2.set(C2)
    rb1.set(park, close=0.0)
    rb2.set(park, close=0.0)
    room.door("entrance", 0.0)
    room.rest_strips()
    return (door, t1, t2), marks


def print_audit(extra_report=True):
    obs = v3_plan.obstacles() + v3_chargers.boxes()
    worst = 1e9
    for key, (unit, start, legs) in DRIVES.items():
        extra = []
        if key == "a2_park":
            extra = v3_plan.unit_box(PARK1)
        d, name, pose, end = v3_plan.audit(start, legs, obs, extra)
        worst = min(worst, d)
        print(f"{key:8s} least clearance {d:6.0f} mm to {name} at ({pose[0]:.0f}, {pose[1]:.0f}, {pose[2]:.0f} deg); "
              f"ends at ({end[0]:.0f}, {end[1]:.0f}, {end[2] % 360:.0f} deg)", flush=True)
    return worst


def movie():
    part = os.environ.get("V3_PART")              # "k/n": render only the k-th of n equal parts (joined afterwards)
    name = NAME if not part else f"{NAME}_p{part.split('/')[0]}"
    if os.environ.get("V3_STILLS"):
        name = NAME + "_stills"
    sc = base.new_scene(name)
    # PR 318's rePowder and the charge station inside the enclosure, as videos 4a and 4b draw them (lpbfvid.machines)
    S = stage.build(sc, skip_stations=("atomizer", "doser"))
    room = S.room
    atom, _ = machines.add(sc, room)
    v3_chargers.add(sc)
    # for the audit (collide), as in videos 4a and 4b: the doorways' strip curtains are vinyl and bend round what
    # passes (drawn rigid, swung about their tops); and a unit on its charger stands over the charger's floor plate and
    # its sprung contacts, which PR 318 draws as boxes under the unit's skirt, itself drawn down to the floor
    sc.soft = set(getattr(sc, "soft", ())) | {n for n in sc.actors if "/strip/" in n
                                              or n.endswith(("/charger plate", "/charger contacts"))}
    corridor = v3_chargers.corridor(sc, room)
    a1 = robots.MobileArm(sc, "arm1", C1)
    a2 = robots.MobileArm(sc, "arm2", C2)
    ko = None
    if os.environ.get("ARM_AUDIT"):          # Audrey's keep-out right of the rePowder's couplings, as in videos 4a and 4b
        from lpbfvid import keepout
        ko = keepout.KeepOut(sc, atom, units=("arm1", "arm2"))
        sc.frame_hooks.append(ko)
    tracks, marks = plan(sc, room, a1, a2)
    print("marks:", {k: round(v, 1) for k, v in marks.items()}, flush=True)

    cut = Cutaway(sc, room)
    least = {"d": 1e9}
    pts, rects = v3_plan.footprint(step=40.0)

    def hook(sc_):
        inside = cut(sc_)
        for n in corridor:                         # the corridor shows only from inside (through the open door)
            sc_.alpha[n] = 1.0 if inside else 0.0
        for arm in (a1, a2):                       # a unit still out in the corridor shows only from inside too
            arm.show(1.0 if (inside or arm.pose[1] > -room.L) else 0.0)
        # how near the two units come to each other (plan outlines)
        x, y, hd = a1.pose
        c, s = math.cos(hd * DEG), math.sin(hd * DEG)
        w = np.column_stack([x + pts[:, 0] * c - pts[:, 1] * s, y + pts[:, 0] * s + pts[:, 1] * c])
        x2, y2, h2 = a2.pose
        c2, s2 = math.cos(h2 * DEG), math.sin(h2 * DEG)
        lx = (w[:, 0] - x2) * c2 + (w[:, 1] - y2) * s2
        ly = -(w[:, 0] - x2) * s2 + (w[:, 1] - y2) * c2
        for x0, x1, y0, y1 in rects:
            dx = np.maximum(np.maximum(x0 - lx, lx - x1), 0.0)
            dy = np.maximum(np.maximum(y0 - ly, ly - y1), 0.0)
            least["d"] = min(least["d"], float(np.hypot(dx, dy).min()))
    sc.frame_hooks.append(hook)

    # ---- V3_STILLS="12.5,40": only those video times, as PNGs in /tmp (a quick look at full size, no MP4)
    stills = os.environ.get("V3_STILLS")
    if stills:
        want = {int(round(float(t) * FPS)): t for t in stills.split(",")}
        from PIL import Image

        def snap(n_=1):
            for k in range(sc.n, sc.n + n_):
                if k in want:
                    Image.fromarray(sc.render_base()).save(f"/tmp/v3_still_{want[k]}.png")
                    print("still", want[k], flush=True)
            sc.n += n_
            return None
        sc.snap = snap
    elif os.environ.get("V3_PROGRESS"):               # a small picture every 150 frames, to watch a long render
        from PIL import Image
        snap1 = sc.snap
        Path("/tmp/v3_prog").mkdir(exist_ok=True)

        def snap(n_=1):
            before = sc.n
            out = snap1(n_)
            if out is not None and (sc.n // 150) > (before // 150):
                Image.fromarray(np.asarray(out)).convert("RGB").resize((640, 360)).save(f"/tmp/v3_prog/{name}_{sc.n:05d}.png")
            return out
        sc.snap = snap
    # ---- frames to render (V3_PART)
    total = {"n": None}
    if part:
        k, n = (int(v) for v in part.split("/"))
        dry = os.environ.get("V3_TOTAL")
        if not dry:
            raise SystemExit("V3_PART needs V3_TOTAL (the frame count a full run prints)")
        nt = int(dry)
        lo, hi = (k - 1) * nt // n, k * nt // n
        snap0 = sc.snap

        def snap_part(n_=1):
            if lo <= sc.n < hi:
                return snap0(n_)
            sc.n += n_
            return None
        sc.snap = snap_part

    def section(t0, t1, secs, cam=None, fov=None):
        """Story time t0 -> t1 over `secs` of video at a steady rate; cam is a fixed [eye, focal, up] or f(u)."""
        if cam is not None and not callable(cam):
            sc.cam = [tuple(v) for v in cam]
        if fov is not None:
            sc.view_angle = fov
        if os.environ.get("V3_VERBOSE"):                # where each section starts, in video seconds
            print(f"section: story {t0:6.1f} -> {t1:6.1f} s at video {sc.n / FPS:6.1f} s, {secs:5.1f} s long", flush=True)

        def up(e):
            u = P.unease(e)                        # Scene.step eases u; the story runs at a steady rate
            t = t0 + (t1 - t0) * u
            for tr in tracks:
                tr.play(t)
            if callable(cam):
                sc.cam = cam(base.ease(u))
        base.step(sc, secs, up)

    m = marks
    ov = overview(room)
    # ---- 1. the room; down to the entrance
    sc.cam = ov
    sc.view_angle = 30.0
    section(0.0, 0.0, 2.0, cam=ov, fov=30.0)
    mid = [(14500.0, -3200.0, 8600.0), (3900.0, -6300.0, 500.0), (0, 0, 1)]     # round the east side, clear of the shelves
    path = fly([ov, mid, CAM_ENTRANCE])
    fov_from = 30.0

    def cam_in(u):
        sc.view_angle = fov_from + (45.0 - fov_from) * u
        return path(u)
    section(0.0, 0.0, 4.4, cam=cam_in)
    # ---- 2. the door opens; unit 1 in (a little faster than life), then both (faster)
    t_in = 7.0
    section(0.0, t_in, t_in / 1.25, cam=CAM_ENTRANCE, fov=45.0)
    section(t_in, m["a1_leaves_p2"], (m["a1_leaves_p2"] - t_in) / 2.6, cam=CAM_ENTRANCE)
    section(m["a1_leaves_p2"], m["orbit0"], (m["orbit0"] - m["a1_leaves_p2"]) / 2.6, cam=CAM_FLOOR, fov=45.0)
    # ---- 3. the close look: a slow half-orbit round unit 1, then its arm wakes
    o = ORBIT

    def cam_orbit(u):
        return base.orbit(o["focal"], o["dist"], o["az0"] + (o["az1"] - o["az0"]) * u, o["el"])
    section(m["orbit0"], m["orbit1"], m["orbit1"] - m["orbit0"], cam=cam_orbit, fov=38.0)

    def cam_wake(u):
        return base.orbit(o["focal"], o["dist"] - 150.0 * u, o["az1"] + 8.0 * u, o["el"] + 2.0 * u)
    section(m["orbit1"], m["wake1"], m["wake1"] - m["orbit1"], cam=cam_wake)
    # ---- 4a. unit 1 to the enclosure's doorway; its wrist camera goes in through the strips
    section(m["wake1"], m["a1_at_door"], (m["a1_at_door"] - m["wake1"]) / 2.2, cam=CAM_TOUR, fov=45.0)
    section(m["a1_at_door"], m["a1_withdraw"], (m["a1_withdraw"] - m["a1_at_door"]) / 1.2, cam=CAM_REACH, fov=40.0)
    section(m["a1_withdraw"], m["a1_folded"], (m["a1_folded"] - m["a1_withdraw"]) / 1.6, cam=CAM_REACH)
    # ---- 4b. unit 1 to its charger, unit 2 round to the page-right doorway (seen from high outside); unit 2 in
    # through the curtain to the printer (from inside the enclosure); it reads the tags; back out and to its charger
    section(m["a1_folded"], m["a2_at_door"], (m["a2_at_door"] - m["a1_folded"]) / 2.8, cam=CAM_NE, fov=36.0)
    section(m["a2_at_door"], m["a2_at_dock"], (m["a2_at_dock"] - m["a2_at_door"]) / 1.6, cam=CAM_IN, fov=44.0)
    section(m["a2_at_dock"], m["a2_folded"], (m["a2_folded"] - m["a2_at_dock"]) / 1.2, cam=CAM_PRINTER, fov=38.0)
    section(m["a2_folded"], m["a2_out"], (m["a2_out"] - m["a2_folded"]) / 1.8, cam=CAM_IN, fov=44.0)
    section(m["a2_out"], m["a2_parked"], (m["a2_parked"] - m["a2_out"]) / 2.8, cam=CAM_NE, fov=36.0)
    # ---- 5. both parked: back out to the overview
    end = overview(room, 17500.0)
    path2 = fly([CAM_NE, end])

    def cam_out(u):
        sc.view_angle = 36.0 + (30.0 - 36.0) * u
        return path2(u)
    section(m["a2_parked"], m["a2_parked"], 0.6, cam=CAM_NE)
    section(m["a2_parked"], m["a2_parked"], 4.2, cam=cam_out)
    section(m["a2_parked"], m["a2_parked"], 2.6, cam=end, fov=30.0)
    print(f"{name}: {sc.n} frames, {sc.n / FPS:.1f} s; the two units never nearer than {least['d']:.0f} mm", flush=True)
    if stills:
        if sc.mp4 is not None:
            sc.mp4.kill()
        sc.pl.close()
        return
    sc.save()
    if ko is not None:
        ko.save(name)


def join(n):
    """ffmpeg-concatenate out/clean/video3_robots_p1..n.mp4 (same encoder settings, so the streams are copied)."""
    out = base.OUT / "clean"
    lst = out / f"{NAME}_parts.txt"
    lst.write_text("".join(f"file '{NAME}_p{k}.mp4'\n" for k in range(1, n + 1)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(out / f"{NAME}.mp4")], check=True)
    print(out / f"{NAME}.mp4")


if __name__ == "__main__":
    if sys.argv[1:2] == ["audit"]:
        print_audit()
    elif sys.argv[1:2] == ["join"]:
        join(int(sys.argv[2]))
    else:
        movie()
