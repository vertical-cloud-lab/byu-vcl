#!/usr/bin/env python3
"""The machining cell's MiR250 route, driven (round 21, V4: byu-vcl #518, from the integration plan on PR #318: "the
machining cell's route driven by the MiR, not only swept in plan").

Round 16 put the charge-cup cell south of the south row with a way in of its own (``machining.FLOOR``; notes/lab_r16.md):
from the aisle down the row's west end (the lane, x -7977), a turn on the spot at the corner, east along the corridor
behind the row (y -8081, 500 mm off the 68FM-100's back plus half a MiR250), a turn about at the pivot spot (x -5460,
out/tray_plan.json) and backed 2525 mm onto the dock (-2935, -8081, heading 180), the target post beyond the unit's back
end. Round 19 swept that route in plan (``mcell_route_check.py``); nothing drove it. This clip does, in the whole lab as
the set-up movie leaves it (``setup_lab.build``, the cell drawn in place by ``machining_cell.lab_parts``):

1. **In.** Unit 0 (MiR250 + UR10e) comes west along the aisle's south lane, turns down the lane, along the corridor,
   turns about at the pivot spot and backs onto the cell's dock.
2. **The cassette.** The cell's own arm is parked and its light curtain muted for the hand-off. The unit's arm reaches
   through the cell's front window (the fence is open over the north bench between the curtain's posts), takes the
   lidded cassette (chapter 1's charge rack: the run's four cups and four plugs under a printed lid; the lid latches
   onto the rack, an assumption) by its knob, lifts it off its riser and sets it in a carrier on its cabinet top (ours:
   a printed tray with 15 mm walls, on the cabinet top's free end, beside the arm's plate).
3. **Out.** Forwards out along the corridor, up the lane and east along the aisle towards tray J (shown at twice speed).

The cell's version of what the unit drives is the end of ``machining_cell.py``'s clip ("The MiR250's arm takes the
cassette through the front window, over the light curtain, to tray J"); that clip stands on a patch of floor of its
own without the row, the corridor or the lane, so the route is drawn here on the lab's floor instead.

    python3 runner_guard.py bg --log /tmp/v4c/route.log --mem 6500 --label route -- \\
        env VIZ3D_HD=1 VIZ3D_HD_DIR=r21v4 VIZ3D_SIZE=1280x720 VIZ3D_HD_CLEAN=0 VIZ3D_AUDIT=1 VIZ3D_FPS=15 \\
        xvfb-run -a python3 mcell_route.py                   # -> out/r21v4/machining_route.mp4 and .json
    PREVIEW=1 xvfb-run -a python3 mcell_route.py           # the last frame of each sub-step -> /tmp/preview_*.png
    ARM_AUDIT=1 xvfb-run -a python3 audit_mir.py mcell_route.py
        # nothing drawn: the arm and movers (out/collisions/machining_route.json), the MiR250 bodies (..._mir.json)

VLAB_ONLY_TRAYS="" is the default here: the Shuttles stay clad and no tray is loaded. Every arm move goes through
robot.py (joint moves planned round what is in the way, line moves solved every frame); the poses at the cassette and
at the carrier are searched here against the scene as it stands. Ours: the carrier, the lid's latch (assumed), the
light curtain's muting for the hand-off. Notes: notes/machining.md, "Round 21 (V4, #518)".
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("VLAB_ONLY_TRAYS", "")

import scene                          # noqa: E402
from scene import AUDIT, PREVIEW, R, T  # noqa: E402

import animate as A                   # noqa: E402
import charge as C                    # noqa: E402
import lab                            # noqa: E402
import machining as MA                # noqa: E402
import machining_cell as MC           # noqa: E402
import props as P                     # noqa: E402

NAME = "machining_route"
TITLE = "Vertical cloud lab: the machining cell's MiR250, in and out with the cassette"
UNIT = 0                              # units[0], on charger 0 (x -1500), the nearest to the cell
MIR_SPEED = 1200.0                    # mm/s at most, at the MiR250's 0.3 m/s^2 (props.ramp_secs), as waste_clip.py
TURN_RATE = 60.0                      # deg/s, at 60 deg/s^2 (assumed, as alloy_workflow.Unit8.route)
AISLE_Y = -4900.0                     # the aisle's south lane, where a unit drives along (waste_clip.AISLE_Y)
START_X = -4600.0                     # where the clip finds the unit, coming west along the aisle's south lane
OUT_X = -3600.0                       # where the clip leaves it, going east along the lane, towards tray J
FAST_OUT = 2.0                        # the way out, sped up
# the carrier on the cabinet top (ours): the cabinet top's free end beside the arm's plate (props.mir250: the plate is
# x -170..170 across the full width; the buffer holder stands at animate.BUFFER_LOCAL, the other end). The cassette
# (lid 344 x 88 mm outside) lies in it along the unit's y; a 3 mm floor and 15 mm walls, 4 mm clear all round. Where on
# that end, and which way round, is searched against the arm at the dock (find_place): CARRIER_TRY, nearest the end first
CARRIER_TRY = [(cx, cy, rot) for cx in (304.0, 285.0, 265.0) for cy in (0.0, -60.0, 60.0) for rot in (90.0, -90.0)]
CAR_IN = (88.0 + 8.0, 344.0 + 8.0)    # the pocket, x by y (unit frame)
CAR_T, CAR_FLOOR, CAR_WALL = 8.0, 3.0, 15.0
DECK_Z = P.MIR["H"] + P.CAB_H         # 780: the cabinet's top (the arm's plate is 20 mm on top of it)
LIFT = 80.0                           # the cassette lifted off its riser before it comes out
GRIP_OPEN, GRIP_KNOB = 0.55, 0.79     # machining_cell.py's closures for the lid's 20 mm knob
TRAVEL_TURN = 25.0                    # deg on the base joint from animate.PARK_DEG, for the drive (movie())


def _box(x0, x1, y0, y1, z0, z1):
    import pyvista as pv
    return pv.Box(bounds=(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))).triangulate()


def carrier_mesh():
    """The carrier, in its own frame (on the cabinet top, its pocket's centre at the origin; the pocket's long side
    along y): a 3 mm floor and 15 mm walls round the pocket."""
    ix, iy = CAR_IN[0] / 2, CAR_IN[1] / 2
    t, z0 = CAR_T, DECK_Z
    zf, zw = z0 + CAR_FLOOR, z0 + CAR_FLOOR + CAR_WALL
    parts = [_box(-ix - t, ix + t, -iy - t, iy + t, z0, zf),
             _box(-ix - t, -ix, -iy - t, iy + t, zf, zw),
             _box(ix, ix + t, -iy - t, iy + t, zf, zw),
             _box(-ix, ix, -iy - t, -iy, zf, zw),
             _box(-ix, ix, iy, iy + t, zf, zw)]
    m = parts[0]
    for q in parts[1:]:
        m = m.merge(q)
    return m


def carrier_seat(cx: float, cy: float, rot: float) -> np.ndarray:
    """The cassette's frame (charge.rack's: its base centre) seated in the carrier at (cx, cy) on the cabinet top, in
    the unit's frame: its long side (the rack's x) along the unit's y, turned `rot` (90 or -90)."""
    return T((cx, cy, DECK_Z + CAR_FLOOR)) @ R((0, 0, 1), rot)


def find_place(sc, u, rb, cab, held_off, travel):
    """Where the carrier goes on the cabinet's free end and the arm's IK branch for setting the cassette in it,
    searched as waste_clip.find does, against the scene as it stands, with the unit at the cell's dock: the first of
    CARRIER_TRY where (1) the arm at `travel` clears the cassette standing in the carrier (the drive out), and (2) some
    IK branch holds the cassette at its seat and on the 110 mm line up from it, clear of everything but the carrier,
    without a joint jumping more than 25 deg between samples. -> dict(cx, cy, rot, q_seat, q_pre, g_seat, g_pre,
    tried) or None. The unit, the cassette and the arm are put back as they were."""
    import collide
    keep_pose, keep_cass, keep_q = list(u.pose), sc.gmat["mr_cassette"].copy(), rb.q.copy()
    dx, dy, dhd = MA.FLOOR["dock"]
    u.set((dx, dy, dhd))
    chk = rb.checker()
    Wi = np.linalg.inv(sc.world(rb.root))
    tried, found = [], None
    try:
        for cx, cy, rot in CARRIER_TRY:
            sc.gmat["mr_carrier"] = T((cx, cy, 0.0))
            seat_w = sc.world(cab) @ carrier_seat(cx, cy, rot)
            g_seat = seat_w @ np.linalg.inv(held_off)
            rb.held = None
            sc.gmat["mr_cassette"] = seat_w
            world = chk.snapshot()
            hit = chk.collisions(travel, GRIP_OPEN, world, first=True)
            if hit:
                tried.append(dict(cx=cx, cy=cy, rot=rot, why=f"at the travel pose: {hit[0][:3]}"))
                continue
            sc.gmat["mr_cassette"] = keep_cass
            rb.held = ("mr_cassette", held_off)
            world = chk.snapshot()
            why = "no IK branch"
            for q in collide.ik_all(rb.model, Wi @ g_seat, rb.q) or []:
                hit = chk.collisions(q, GRIP_KNOB, world, allow={"mr_carrier"}, first=True)
                if hit:
                    why = f"at the seat: {hit[0][:3]}"
                    continue
                ok, qo = True, q
                for k in range(1, 12):
                    try:
                        qn = rb.solve(T((0, 0, 110.0 * k / 11)) @ g_seat, qo)
                    except ValueError:
                        ok, why = False, "the line up: no IK"
                        break
                    hit = chk.collisions(qn, GRIP_KNOB, world, allow={"mr_carrier"}, first=True)
                    if np.abs(qn - qo).max() > np.radians(25) or hit:
                        ok, why = False, f"the line up: {hit[0][:3] if hit else 'a flip'}"
                        break
                    qo = qn
                if ok:
                    found = dict(cx=cx, cy=cy, rot=rot, q_seat=q, q_pre=qo, g_seat=g_seat,
                                 g_pre=T((0, 0, 110.0)) @ g_seat)
                    break
            if found:
                break
            tried.append(dict(cx=cx, cy=cy, rot=rot, why=why))
    finally:
        rb.held = None
        sc.gmat["mr_cassette"] = keep_cass
        u.set(keep_pose)
        rb.set(keep_q)
    if found:
        found["tried"] = tried
        sc.gmat["mr_carrier"] = T((found["cx"], found["cy"], 0.0))
    print(f"{NAME}: the carrier's place: " + (f"({found['cx']:.0f}, {found['cy']:.0f}), turned {found['rot']:.0f}"
                                               f" (after {len(tried)} refused)" if found else "none found")
          + "".join(f"\n   refused ({t['cx']:.0f}, {t['cy']:.0f}, {t['rot']:.0f}): {t['why']}" for t in tried),
          flush=True)
    return found


def build():
    scene.GIF_FPS = 3
    scene.GIF_SIZE = (512, 288)
    import setup_lab as SL
    import warehouse as W
    MC.LAB_CASSETTE = False          # the cell drawn without its cassette: it is drawn here, as a part the arm takes
    data = lab.meshes()
    idata = SL.load_all()
    sc, L, F, items, rigs, units, util, ulabel, vp = SL.build(data, idata, name=NAME, title=TITLE)
    sc.gif = not (PREVIEW or AUDIT)
    sc.intro = 0.8
    L.skin(0.0)(1.0)                   # the cladding as built: the trays stay inside
    L.show_gauges = False
    L.extra_gauges = []
    if not sc.members("wh_machining:body"):
        raise SystemExit("mcell_route: the lab has no machining cell (VLAB_MCELL=0?)")
    u = units[UNIT]
    u.set((START_X, AISLE_Y, 180.0))
    L.apply_state()
    return sc, L, F, u, W


def restrict_collisions(sc, keep_xy, reach=2000.0):
    """As waste_clip.restrict_collisions (upkeep_clip.fast_collisions): the collision world is what stands within
    `reach` of the points keep_xy (the route, sampled every half metre, and the cell), everything else left out of the
    checks (it can't be touched)."""
    import collide as CL
    pts = np.asarray(keep_xy, float)
    only, known = {}, set(sc.actors)

    def near(name, actor):
        g = sc.group_of.get(name)
        inp = actor.GetMapper().GetInput()
        if inp is None or inp.GetNumberOfPoints() == 0:
            return False
        b = np.array(inp.GetBounds()).reshape(3, 2)
        c = np.array([[b[0, i], b[1, j], b[2, k]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        w = (sc.world(g) @ np.c_[c, np.ones(8)].T).T[:, :3]
        lo, hi = w.min(axis=0), w.max(axis=0)
        d = np.linalg.norm(np.maximum(np.maximum(lo[:2] - pts, pts - hi[:2]), 0.0), axis=1).min()
        return d < reach and lo[2] < 3200.0

    for name, actor in sc.actors.items():
        if near(name, actor):
            only[name] = actor

    class FastWorld(CL.World):
        def refresh(self):
            full = self.sc.actors
            if len(full) != len(known):
                for name in set(full) - known:
                    known.add(name)
                    if near(name, full[name]):
                        only[name] = full[name]
            self.sc.actors = only
            try:
                CL.World.refresh(self)
            finally:
                self.sc.actors = full

    sc._collide_world = FastWorld(sc)
    print(f"collision world: {len(only)} of {len(sc.actors)} actors", flush=True)


def sample(pts, every=500.0):
    out = [tuple(pts[0])]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0) / every)))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
    return out


def movie():
    import collide
    sc, L, F, u, W = build()
    rb = u.robot
    cab = f"{u.name}_cab"
    sc.robots = [rb]                    # only this unit's arm moves (the others stay parked on their chargers)
    # the arm's pose for the drive: animate.PARK_DEG with the base joint turned 25 deg (TRAVEL_TURN). Parked as the
    # chapters park it, the wrist and gripper overhang the MiR's arm side by 23-28 mm (unit frame y 313-318 against the
    # body's 290) at 1.16-1.49 m, which is the side that faces the cell's fence while the unit backs onto the dock: they
    # would pass the AirGradient on the fence (its face at y -8390, 1200-1331 mm up) at 0-9 mm. Turned, the arm's arm
    # side stays 59 mm inside the body (y 231 at most), and its elbow side 206 mm out on the other (it was 170)
    TRAVEL = np.radians([A.PARK_DEG[0] + TRAVEL_TURN, *A.PARK_DEG[1:]])
    rb.set(TRAVEL)
    X, Y = MA.FLOOR["x"], MA.FLOOR["y"]
    lx = MA.FLOOR["lane_x"]
    cx, cy = MA.FLOOR["corner"]
    dx, dy, dhd = MA.FLOOR["dock"]
    import json
    fl = json.loads((HERE / "out" / "tray_plan.json").read_text())["floor"]
    piv = tuple(fl["docks"]["machining"]["pivot"])
    # ---- the carrier on the unit's cabinet top; the cassette (rack and lid, one group) on its riser in the cell
    sc.add("mr_carrier/carrier", carrier_mesh(), (0.13, 0.13, 0.14), "mr_carrier", specular=0.2)
    sc.parent["mr_carrier"] = cab
    sc.gmat["mr_carrier"] = T(CARRIER_TRY[0][:2] + (0.0,))
    rk_body, rk_rims, _ = C.rack()
    lid_m, lid_grasp = MC.rack_lid_mesh()
    sc.add("mr_cassette/rack", rk_body, MC.PRINTED, "mr_cassette", specular=0.2)
    sc.add("mr_cassette/rims", rk_rims, MC.PRINTED, "mr_cassette", specular=0.2)
    sc.add("mr_cassette/lid", lid_m, (0.93, 0.93, 0.95), "mr_cassette", specular=0.2)
    rack_w = T((X, Y, 0.0)) @ R((0, 0, 1), MA.FLOOR["turn"]) @ T(MC.RACK_AT)
    sc.gmat["mr_cassette"] = rack_w
    sc.apply()
    knob0 = (rack_w @ np.r_[0.0, 0.0, lid_grasp, 1.0])[:3]
    held_off = np.linalg.inv(MC.dwn(knob0, 0.0)) @ rack_w      # the cassette in the gripper, as rb.grasp will find it

    # ---- collision checks: only this unit's arm; the world near its route and the cell
    route_in = [(START_X, AISLE_Y), (lx, AISLE_Y), (lx, cy), piv, (dx, dy)]
    route_out = [(dx, dy), (cx, cy), (lx, AISLE_Y), (OUT_X, AISLE_Y)]
    restrict_collisions(sc, sample(route_in + route_out[1:]) + [(X, Y + MC.FRONT_Y)], reach=2000.0)
    place = find_place(sc, u, rb, cab, held_off, TRAVEL)
    if place is None:
        raise SystemExit(f"{NAME}: no place for the carrier where the arm can set the cassette in it")
    sc.apply()

    st = {"lbl": "", "cap": ""}

    def say(label, cap):
        st["lbl"], st["cap"] = label, cap

    def step(secs, update=None, hold=0.1, cam=None, labels=(), still=False, va=None):
        sc.step(st["lbl"], st["cap"], secs, update, hold=hold, cam_to=cam, labels=labels, still=still,
                view_angle_to=va)

    def gauges(**kv):
        sc.gauges = [(k.replace("_", " "), v) for k, v in kv.items() if v]

    def route(pts, end_heading=None, reverse=(), speed=MIR_SPEED, fast=1.0):
        """-> (update(v), seconds): pivot to face each leg (or its opposite, for a leg in `reverse`: backed along),
        drive it; then pivot to end_heading. Speeds and the 0.3 m/s^2 ramps as props.ramp_secs; `fast` divides the
        time (a time-lapse)."""
        segs = []
        x, y, hd = u.pose
        for i, (px, py) in enumerate(pts):
            dist = math.hypot(px - x, py - y)
            if dist < 1:
                continue
            want = math.degrees(math.atan2(py - y, px - x)) + (180.0 if i in reverse else 0.0)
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
        total = sum(s_[3] for s_ in segs) or 1.0
        bounds = np.cumsum([0.0] + [s_[3] for s_ in segs])

        def up(v):
            t = P.unease(v) * total
            for k, (kind, a, b, secs, d) in enumerate(segs):
                if t <= bounds[k + 1] + 1e-9 or k == len(segs) - 1:
                    f = min(1.0, max(0.0, (t - bounds[k]) / max(secs, 1e-9)))
                    g = P.ramp_frac(f, d, speed if kind == "drive" else TURN_RATE,
                                    P.MIR_ACCEL if kind == "drive" else 60.0)
                    a_, b_ = np.array(a), np.array(b)
                    u.set(tuple(a_ + (b_ - a_) * g))
                    if rb.held is not None:
                        rb.set()
                    return
        return up, total / fast

    def world_of(group, local):
        return (sc.world(group) @ np.r_[np.asarray(local, float), 1.0])[:3]

    def arm_step(desc, secs, update, hold=0.05, **kw):
        if AUDIT:
            print(f"{NAME} step at frame {sc.n}: {desc}", flush=True)
        step(secs, update, hold=hold, **kw)

    # ---- cameras (world; the scene's 30 deg view): a high one over the lab's south-west quarter with the whole route
    # in it (the aisle's west end, the lane, the corridor, the cell); then following the unit down the lane, along the
    # corridor and back onto the dock; over the dock and the window for the hand-off; the high one again on the way out
    CAM_WIDE = [(-14200.0, 1800.0, 11800.0), (-5600.0, -6900.0, 0.0), (0, 0, 1)]
    CAM_LANE = [(-11600.0, -3100.0, 5400.0), (-7300.0, -7500.0, 300.0), (0, 0, 1)]
    CAM_CORR = [(-10400.0, -5700.0, 4500.0), (-5200.0, -8100.0, 400.0), (0, 0, 1)]
    # round 21 (V9): the dock's cameras are under the south row's cable tray (setup_lab.utilities: z 3200-3300 at
    # y -6988..-6688 from x -8150 east, the DED's argon line 150 mm under it at y -7038, out to x -9600). Each eye is
    # below 2.85 m and looks down by more than half the view angle (the top edge of the frame 12.9 deg below level at
    # the least), so nothing higher than the eye is in frame. CAM_DOCK0 looks along the corridor from its west end, the
    # pivot spot in view; CAM_DOCK is closer in, just behind the 68FM-100's back, on the dock. Q1's CAM_DOCK, at
    # (-6900, -5500, 4300), was over the tray, which crossed the top right of its frame (frames 470-520, 740-790)
    CAM_DOCK0 = [(-7600.0, -7650.0, 2800.0), (-3600.0, -8350.0, 650.0), (0, 0, 1)]
    CAM_DOCK = [(-6300.0, -7350.0, 2750.0), (-3100.0, -8450.0, 700.0), (0, 0, 1)]
    # the way out, from CAM_DOCK up to CAM_WIDE: the eye on a cubic curve through these two points (out_cam)
    CAM_RISE = [(-7000.0, -11000.0, 9000.0), (-10000.0, -8000.0, 11800.0)]
    CAM_WIN = [(-4900.0, -6800.0, 3100.0), (-3050.0, -8420.0, 950.0), (0, 0, 1)]
    sc.cam = list(CAM_WIDE)

    def out_cam(update):
        """Round 21 (V9): the way out's camera, from CAM_DOCK under the tray to CAM_WIDE. A straight move between them
        would take the eye through the tray, 0.36 m north of CAM_DOCK's eye and 0.45 m above it. Here the eye goes
        south and up over the corridor and the fence first, then north-west, on a cubic curve through CAM_RISE, and the
        target (CAM_DOCK's at the dock to CAM_WIDE's) moves as v^3, so it stays near the dock while the eye is low. The
        tray stays out of frame until the eye is 5 m up and about 3 m from it (46 frames in), then comes in from the
        frame's left edge as the camera climbs to the wide view, which has both rows' trays in it."""
        p = [np.array(v, float) for v in (CAM_DOCK[0], *CAM_RISE, CAM_WIDE[0])]
        f0, f1 = np.array(CAM_DOCK[1], float), np.array(CAM_WIDE[1], float)

        def f(v):
            update(v)
            w = 1.0 - v
            eye = w ** 3 * p[0] + 3.0 * w * w * v * p[1] + 3.0 * w * v * v * p[2] + v ** 3 * p[3]
            sc.cam = [tuple(eye), tuple(f0 + (f1 - f0) * v ** 3), (0, 0, 1)]
        return f

    # ================================================================ 1. in
    gauges(Unit_0="MiR250 + UR10e: to the machining cell", Cassette="on the cell's north bench, lidded")
    say("1/3", "The cup cell's MiR250 way in (round 16): unit 0 comes west along the aisle's south lane to the row's "
               "west end ...")
    up, secs = route([(lx, AISLE_Y)])
    step(secs, up, hold=0.1, cam=CAM_WIDE,
         labels=[("the lane down the row's west end", (lx, (cy + AISLE_Y) / 2, 0.0), (0.16, 0.60)),
                 ("the machining cell", (X, Y + 300.0, 1500.0), (0.70, 0.30))])
    say("1/3", "... turns on the spot and runs down the lane between the Instron 68FM-100 and the EOS M 400-4's strip, "
               "500 mm clear of the 68FM-100 ...")
    up, secs = route([(lx, cy)])
    step(secs, up, hold=0.1, cam=CAM_LANE,
         labels=[("Instron 68FM-100", (-6400.0, -6760.0, 2000.0), (0.40, 0.18)),
                 ("the corridor behind the south row", ((cx + piv[0]) / 2, cy, 0.0), (0.30, 0.78))])
    say("1/3", "... and east along the corridor behind the row to the dock's pivot spot, where it turns about ...")
    up, secs = route([piv], end_heading=dhd)
    # (no label on the dock's target post: from here it is behind the row's machines and the cable tray, and its leader
    # line ran to the frame's top edge in the first render)
    step(secs, up, hold=0.1, cam=CAM_CORR,
         labels=[("the dock's pivot spot", (piv[0], piv[1], 0.0), (0.22, 0.75))])
    say("1/3", "... and backs onto the cell's dock, 80 mm off its fence, the target post beyond its back end.")
    up, secs = route([(dx, dy)], reverse=(0,))
    # round 21 (V9): a cut down under the cable tray, then in towards the dock (a move down to it from CAM_CORR, 4.5 m
    # up, would pass the tray's west end and the argon line under it at 0.2-0.3 m)
    sc.cam = list(CAM_DOCK0)
    step(secs, up, hold=0.4, cam=CAM_DOCK,
         labels=[("the cell's dock: backed in", (dx, dy, DECK_Z), (0.25, 0.25))])
    gauges(Unit_0="docked at the machining cell", Cassette="on the cell's north bench, lidded",
           Cell="arm parked; light curtain muted for the hand-off")

    # ================================================================ 2. the cassette
    knob = world_of("mr_cassette", (0.0, 0.0, lid_grasp))
    g_k = MC.dwn(knob, 0.0)                  # the knob's 20 mm side along the rack's x (world x here): fingers along x
    g_k_hi = T((0, 0, 120.0)) @ g_k
    say("2/3", "The cell's arm is parked and its light curtain muted. Through the front window, over the north bench, "
               "the unit's arm takes the lidded cassette by its knob: the run's four cups and four plugs.")
    # a cut, not a camera move: CAM_WIN's eye is just under the south row's cable tray (setup_lab.utilities: z 3200-3300,
    # y -6988..-6688), and a move down to it from CAM_DOCK, then over the tray, went through it (the first render,
    # frames 545-565)
    sc.cam = list(CAM_WIN)
    arm_step("over the knob", 2.6, RB_both(rb.joint_to(Tw=g_k_hi), rb.grip_to(GRIP_OPEN)), hold=0.0)
    arm_step("down to the knob", 1.0, rb.line_to(g_k), hold=0.0)
    arm_step("grip", 0.5, rb.grip_to(GRIP_KNOB), hold=0.1)
    rb.grasp("mr_cassette")
    gauges(Unit_0="docked: the arm has the cassette", Cell="arm parked; light curtain muted for the hand-off")
    g_up = T((0, 0, LIFT)) @ g_k
    arm_step("lift off the riser", 1.0, rb.line_to(g_up), hold=0.0)
    # where the cassette goes: the searched seat (find_place, before the clip's first frame); the arm goes there by a
    # planned joint move (the cassette held, checked against everything; the lid keeps the cups and plugs in), then
    # straight down in the branch the search found clear
    say("2/3", "Lifted off its riser and out through the window, round the arm's own base, into the carrier on the "
               "unit's cabinet top.")
    move, tilt = rb.joint_to(q1=place["q_pre"]), [0.0]

    def move_tilt(v):                        # the joint move, and how far it tilts the cassette from level (printed)
        move(v)
        tilt[0] = max(tilt[0], float(np.degrees(np.arccos(np.clip(-rb.tcp_world()[2, 2], -1.0, 1.0)))))
    arm_step("out through the window, over the carrier", 3.2, move_tilt, hold=0.0)
    print(f"{NAME}: the joint move to the carrier tilts the cassette up to {tilt[0]:.0f} deg from level", flush=True)
    arm_step("down into the carrier", 1.2, rb.line_to(place["g_seat"]), hold=0.0)
    arm_step("let go", 0.5, rb.grip_to(GRIP_OPEN), hold=0.1)
    rb.release("mr_carrier")
    arm_step("up", 0.8, rb.line_to(T((0, 0, 100.0)) @ place["g_seat"]), hold=0.0)
    gauges(Unit_0="the cassette in its carrier", Cell="light curtain on again")
    arm_step("park for the drive", 2.4, rb.joint_to(q1=TRAVEL), hold=0.4, still=True)

    # ================================================================ 3. out
    gauges(Unit_0="to tray J, the cassette in its carrier", Cell="light curtain on")
    say("3/3", "Forwards out along the corridor and up the lane to the aisle, then east along it towards tray J "
               "(twice speed).")
    up, secs = route([(cx, cy), (lx, AISLE_Y), (OUT_X, AISLE_Y)], fast=FAST_OUT)
    sc.cam = list(CAM_DOCK)                  # a cut back to the dock, under the cable tray, then up and out to the wide
    step(secs, out_cam(up), hold=1.2)        # view (out_cam sets the camera every frame)
    if os.environ.get("MCELL_STEPS"):
        for s_ in sc.substeps:
            print(f"{s_['start_frame']:5d}-{s_['end_frame']:5d} {s_['label']} {s_['caption'][:70]}")
    return sc.save()


def RB_both(*fs):
    import robot as RB
    return RB.both(*fs)


if __name__ == "__main__":
    movie()
