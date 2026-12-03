"""Video 4, first half: one cycle from the charge cups to the powder on the printer's bench.

    cd lpbf-videos; export PATH=/tmp/bin:$PATH
    xvfb-run -a -s "-screen 0 1920x1080x24" python video4a_powder.py        # -> out/clean/video4a_powder.mp4
    VIZ3D_SIZE=640x360 VIZ3D_FPS=10 ...                                        # a draft
    ARM_AUDIT=1 xvfb-run -a python video4a_powder.py                           # no render: every frame collision-checked
    V4A_STOP=n ...                                                             # stop after beat n
    ARM_AUDIT=1 V4A_FROM=4 V4A_NAME=v4a_from4 ...                              # audits: start at beat 4 or 7 (below)

Text-free. In CB154 (PR 441), in the shared set's enclosure layout, with the charge station inside the enclosure
(lpbfvid.places: the multi-doser on a table by the page-right wall, the vacuum press and the plug rack on a table
against the page-top wall between the rePowder and the argon rack). Rewritten after Sterling's review of the first
Unreal pass (PR 488, 2026-12-03): the charge is PR 318's own (5N Al cups dosed with Si and AlSi10Mg, plugged and pressed
under vacuum), the furnace is opened, loaded and shut by the arm (PR 318's chapter 2), and every arm move and drive is
collision-checked (ARM_AUDIT=1; v3_plan for the drives).

  1  the room, then the enclosure
  2  arm 1 backs off its charger and drives in through the page-right doorway, along the aisle and onto the line
     through the furnace's latch spot, to the charge station (places.CHARGE_STOP)
  3  the charge (PR 318's chapter 1, lpbfvid.chargeflow): each of four 5N Al cups goes from the rack onto the
     doser's shuttle, into the draft shield, is dosed with Si by weight and comes back; then each is topped up with
     AlSi10Mg the same way, plugged at the rack, pressed under vacuum, weighed again and set into the carrier on arm
     1's cabinet from above, and the die's bore is brushed and vacuumed; the first cup in full, the other three faster
  4  arm 1 backs straight along to the furnace (atom_latch.A_AT)
  5  the furnace (PR 318's chapter 2, lpbfvid.furnace): the draw latch off, the lid up and over by its ball knob, the
     sealing-rod lever's pin out, the lever up, the tong carries the four cups down round the rod into the crucible,
     then the tong back, the lever down, the pin in, the lid down and the latch on
  6  cut open: argon, the coil heats, the cups slump into a pool, the rod lifts, the melt pours onto the vibrating
     plate, the powder collects in the container
  7  the container: arm 1 backs down to the aisle; the lift under the container (ours) takes its weight, the arm
     pulls the flange clamp open by its lug, the lift lowers the container off the outlet, rolls it out to the front
     and raises it, and the arm stands it on the cradle on its cabinet; then out
     through the channel past the bench's end and round to the bench's free end (powdercan.A1_END), where it sets the
     container on the bench (powdercan.HANDOFF_AT) for video 4b

What is assumed or simplified is listed in NOTES below, and printed at the end of a run.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lpbfvid import base, stage, robots, atomizer, powdercan, chargestation, chargeflow, furnace   # noqa: E402
from lpbfvid import places as PL                                                                     # noqa: E402
from lpbfvid.base import R, S, T, window                                                             # noqa: E402

import pyvista as pv            # noqa: E402
import alloy_atomize as AA      # noqa: E402  (PR 318)
import atom_latch as AL         # noqa: E402
import charge as C              # noqa: E402
import robot as RB              # noqa: E402
import props as P               # noqa: E402

NAME = os.environ.get("V4A_NAME", "video4a_powder")
NOTES = [
    "The charge station stands inside the enclosure (lpbfvid.places; nothing documents where it would go): the "
    "multi-doser (PR 318's chain carousel v5, round 14's dose post, nest and draft shield) on a table along the "
    "page-right wall where PR 441 draws the Nilfisk ATEX vacuum, which moves to the aisle's dead end; the vacuum press "
    "(PR 318's Specac Atlas Autotouch 15T with the evacuable die, the brush-cup punch rest and the bore wand) and #222's "
    "rack of cups and plugs on a table against the page-top wall between the rePowder and the argon rack.",
    "The charge is PR 318's Al-10Si run, unchanged: four 5N Al cups, each dosed with Si by weight on the doser's pan, "
    "topped up with AlSi10Mg to the plug's line, plugged at the rack and pressed under vacuum to flush, weighed again, "
    "and set into the carrier on arm 1's cabinet. The first cup is shown in full, the other three faster.",
    "The cups go into the carrier from above, gripped by the upper wall off the doser's fork, where PR 318 sets them in "
    "level: the carrier is beside the arm's base between the left base camera and the tong's holder, and no level way "
    "into its middle pockets is clear.",
    "The doorway's strip curtains are left out of the arms' collision audit, as in video 4b: they are vinyl and bend "
    "round the arm on its MiR250, where they are drawn rigid and swung about their tops.",
    "The falling dose is a thin mesh column with a few grains (chargestation.stream), not points, so it survives the "
    "Unreal cook; the air leaving the die under vacuum is still points.",
    "Arm 1 works the whole charge from one stop (places.CHARGE_STOP), and the furnace from PR 318's latch spot "
    "(atom_latch.A_AT); the two are on one line, so it goes between them by driving straight. Nothing near the tables "
    "leaves room to turn on the spot, so it reaches that line on a diagonal from the aisle (23 mm from the camera "
    "units' bounding box at the tightest, v3_plan).",
    "The furnace is PR 318's chapter 2, with one arm: the latch's moves (atom_latch.Work) as audited there, the safety "
    "pin, the sealing-rod lever and the loading tong as alloy_atomize does them. PR 318 swings the lid with a second "
    "unit in front of the furnace's left side; in CB154 that spot is inside the heat exchanger and DAL's front camera "
    "unit stands 236 mm proud of the chamber, so arm 1 swings it from the right, holding the 28 mm ball knob from the "
    "front and above, at right angles to its stalk (lpbfvid.furnace.knob_grasp).",
    "DAL PR 189's camera units and displays are on the rePowder (atom_cams), the top one parked for loading.",
    "The cups melt in the furnace's own crucible: they slump into a pool as PR 318 draws it. Melting, pouring and "
    "atomizing are drawn cut open; the spray is a particle effect, not a simulation.",
    "The container: a lift under it (ours, assumed: a platform on a screw column, on a pair of floor rails) takes its "
    "weight before arm 1 pulls the flange clamp's front half off by the lug on its front (the two halves drawn "
    "linked), then lowers it 20 mm off the outlet, rolls it 235 mm out to the front, clear of the chamber, and raises "
    "it 700 mm, so one arm can take it off. PR 318 holds the weight with a second arm and a fork, which it never "
    "animated clear of collisions. Any lower, and every IK branch at the container puts arm 1's forearm in its own "
    "cabinet; the arm takes it by its valve's lever (PR 318's stand-in for a lifting point), 20 deg off square. The "
    "valve is not shown being shut, and no clean container goes back on.",
    "Arm 1 carries the container on a cradle on its cabinet (PR 318's CRADLE_AT) out through the channel between the "
    "printer's bench and the doser's table (the way video 4b's arm 2 comes in) to the bench's free end, and sets it "
    "on the bench (powdercan.HANDOFF_AT) for video 4b. Arm 2 stays on its charger outside.",
]
M = AA.M
g = AA.g
STOP_AFTER = int(os.environ.get("V4A_STOP", "99"))
# audits only: start at beat 4 (arm 1 at the charge stop, the four cups charged on its carrier) or 7 (the powder made,
# arm 1 parked at the latch spot, the cups melted), so the halves can be checked in parallel
FROM = int(os.environ.get("V4A_FROM", "1"))
TRACE = bool(os.environ.get("TRACE"))           # audits: print each step's first frame and source line
DRAFT = base.FPS < 20

# ---------------------------------------------------------------------------------------------- places (world, mm)
# A_AT, PR 318's latch spot, world (2652.3, -1288.4), heading 0: furnace.a_at_world(), read in main() once the
# rePowder is placed (before that, alloy_atomize.RP is still PR 318's own lab's)
CS_STOP = PL.CHARGE_STOP                     # the charge station's stop, on the same line
DOOR_E_Y = -2481.0                           # the page-right doorway, heading 180: the Class D unit on the +y side
IN_X = 3850.0                                # in through it to here (as video 4b's arm 2)
BEND_IN = (3000.0, -1700.0)                  # diagonally up between the bench's end and the doser's table
PIVOT = (2200.0, -1620.0)                    # the aisle below the furnace: the diagonal on to A_AT starts here
CONT_STOP = (PIVOT[0], PIVOT[1], 0.0)        # and the arm works the container from here, heading 0 (no stop nearer
                                             # the heat exchanger fits a MiR250 between it and the printer's bench)
TURN_OUT = (2700.0, -1620.0)                 # where it turns to back out through the channel (33 mm off the bench)
A2_BEND = (3050.0, -1750.0)                  # video 4b's arm 2 path through the channel, backwards
A1_BACK = (3600.0, -2274.0)
A1_END = powdercan.A1_END                    # video 4b starts arm 1 here
LIFT_R = 70.0                                # the lift's platform under the container (ours)
LIFT_DROP = 20.0                             # how far it lowers the container off the outlet
LIFT_OUT = 235.0                             # then rolls it out to the front on its rails, clear of the chamber
LIFT_UP = 700.0                              # and raises it, for the arm: lower, every IK branch at the lever puts
                                             # the forearm in the arm's own cabinet
TAKE_YAW = 20.0                              # the lever taken 20 deg off square (from the front right) for the same reason
CLAMP_PULL = 40.0                            # alloy_atomize.flange_clamp: each half moves 40 mm


def main():
    sc = base.new_scene(NAME)
    st = stage.build(sc, skip_stations=("atomizer", "doser"))
    room = st.room
    sc.frame_hooks.append(room.hook())
    # for the audit (collide): the doorway's strip curtains are vinyl and bend round what passes (drawn rigid, swung
    # about their tops), as video4b_print.py has them
    sc.soft = set(getattr(sc, "soft", ())) | {n for n in sc.actors if "/strip/" in n}
    atom = atomizer.Atomizer(sc, room)
    W = atom.W
    A_AT = furnace.a_at_world()
    assert abs(A_AT[0] - 2652.3) < 1 and abs(A_AT[1] + 1288.4) < 1, A_AT
    cs = chargestation.Station(sc, room.group)

    # ---- the arms
    a1 = robots.MobileArm(sc, "arm1", stage.PARK[0])
    robots.MobileArm(sc, "arm2", powdercan.A2_WAIT)                  # on its charger all through this half
    rb = a1.rb
    cs.carrier(a1)
    cradle_local = np.array([AA.CRADLE_AT[0], AA.CRADLE_AT[1], P.AMR_TOP - 20.0])
    ring = pv.Disc(center=(0, 0, 0), inner=powdercan.RADIUS + 3.0, outer=powdercan.RADIUS + 12.0, normal=(0, 0, 1),
                   c_res=48).extrude((0, 0, AA.CRADLE_H), capping=True).triangulate()
    sc.add("v4a/cradle", ring, (0.30, 0.32, 0.35), "v4a:cradle", specular=0.3)
    sc.gmat["v4a:cradle"] = T(cradle_local)
    sc.parent["v4a:cradle"] = a1.cab

    # ---- the furnace as the last cycle left it: lid shut and latched, vented (the bolt back), the crucible empty
    beat = {"n": 0}
    marks = []

    def step(secs, up=None, hold=0.0, cam=None, fov=None, live=False):
        if TRACE:
            import inspect
            fr = inspect.stack()[1]
            print(f"  step @{sc.n} {fr.function}:{fr.lineno} mir {np.round(a1.pose, 0).tolist()}", flush=True)
        base.step(sc, secs, up, hold=hold, cam=cam, fov=fov, live=live)

    fx = furnace.Furnace(sc, atom, a1, step)
    atom.pool.set(-40.0, C.AL_5N)
    CAN = atom.container_group
    can0 = sc.gmat[CAN].copy()

    # ---- the lift under the container (ours): a base plate, a screw column and a platform just under its bottom
    cb = atom.container_base()
    lift_top0 = float(cb[2]) - 1.0
    plate = pv.Box(bounds=(-95, 95, -95, 95, 3.0, 13.0)).triangulate()
    rails = pv.Box(bounds=(-68, -52, -LIFT_OUT - 110, 110, 0.0, 2.0)).triangulate().merge(
        pv.Box(bounds=(52, 68, -LIFT_OUT - 110, 110, 0.0, 2.0)).triangulate())
    column = pv.Cylinder(center=(0, 0, 0.5), direction=(0, 0, 1), radius=16.0, height=1.0, resolution=24).triangulate()
    platform = pv.Cylinder(center=(0, 0, -6.0), direction=(0, 0, 1), radius=LIFT_R, height=12.0,
                           resolution=48).triangulate()
    sc.add("v4a/lift rails", rails, (0.55, 0.57, 0.60), "v4a:rails", specular=0.4)
    sc.add("v4a/lift plate", plate, (0.30, 0.32, 0.36), "v4a:lift", specular=0.3)
    sc.add("v4a/lift column", column, (0.62, 0.64, 0.68), "v4a:lift col", specular=0.5)
    sc.add("v4a/lift platform", platform, (0.30, 0.32, 0.36), "v4a:lift top", specular=0.3)
    sc.parent["v4a:lift"] = sc.parent["v4a:rails"] = room.group
    sc.gmat["v4a:lift"] = sc.gmat["v4a:rails"] = T((float(cb[0]), float(cb[1]), 0.0))
    sc.parent["v4a:lift col"] = sc.parent["v4a:lift top"] = "v4a:lift"

    def lift(z_top, out=0.0):
        """The platform's top at world z_top (the column grows with it), the lift rolled `out` mm to the front."""
        sc.gmat["v4a:lift"] = T((float(cb[0]), float(cb[1]) - out, 0.0))
        sc.gmat["v4a:lift top"] = T((0, 0, z_top))
        sc.gmat["v4a:lift col"] = T((0, 0, 13.0)) @ S((1.0, 1.0, max(z_top - 25.0, 1.0)))
    lift(lift_top0)

    # ---------------------------------------------------------------------------------------- helpers
    def mark(label):
        beat["n"] += 1
        marks.append((beat["n"], label, sc.n / base.FPS))
        print(f"beat {beat['n']}: {label} at {sc.n / base.FPS:.1f} s", flush=True)
        return beat["n"] > STOP_AFTER

    def G(c, secs=0.35, hold=0.0):
        step(secs, rb.grip_to(c), hold=hold)

    def drive(pts, end_heading=None, reverse_first=False, speedup=2.4, cam=None, on_move=None, hold=0.0, fov=None):
        up, secs = a1.route(pts, end_heading=end_heading, reverse_first=reverse_first, on_move=on_move)
        step(max(secs / speedup, 0.4), up, hold=hold, cam=cam, fov=fov)

    def strips(pose):
        room.push_strips(1, pose[:2])

    def cam_at(eye, at):
        return [tuple(float(v) for v in eye), tuple(float(v) for v in at), (0, 0, 1)]

    def cut(cam, fov):
        """A camera cut (no move between the two views)."""
        sc.cam, sc.view_angle = [tuple(v) for v in cam], float(fov)

    def finish():
        sc.save()
        for n, label, t in marks:
            print(f"  {n}  {t:6.1f} s  {label}")
        print("assumed or simplified:")
        for note in NOTES:
            print("  * " + note)

    # ---------------------------------------------------------------------------------------- cameras
    C_WIDE = room.meta_overview()
    C_ROOM = cam_at((7300, -8800, 5300), (2900, -2000, 500))          # high over the entrance side: the enclosure
    C_PARK = cam_at((7000, -3500, 2700), (4500, -1900, 500))
    C_DOOR = cam_at((6100, -4300, 2500), (3900, -2200, 700))          # from outside, the page-right doorway
    C_AISLE = cam_at((3900, -2900, 2300), (2600, -1350, 850))         # inside, from the doorways' corner
    C_STATION = cam_at((2350, -2550, 2050), (3300, -800, 850))        # the charge station from the aisle
    C_FURN = cam_at((3050, -1650, 2150), (2040, -760, 1300))
    C_LOAD = cam_at(W((330, -620, 1950)), W((0, 0, M.Z_CR + 40.0)))   # over the furnace's front right, into the crucible
    C_LOAD_CUT = cam_at(W((60, -720, 1500)), W((0, 0, M.Z_CR + 30.0)))
    C_CUT = cam_at((2140, -2260, 1180), (2140, -728, 880))
    C_CUT_HI = cam_at((2060, -1750, 1330), (2010, -728, 1180))
    C_CUT_LO = cam_at((2200, -1800, 800), (2150, -728, 640))
    C_CONT = cam_at((3050, -1600, 1050), (2330, -880, 380))
    C_CONT_LO = cam_at((2750, -1500, 600), (2300, -800, 300))
    C_OUT = cam_at((2350, -2750, 2100), (3300, -1900, 700))           # the channel past the bench's end
    C_HAND = cam_at((3700, -3000, 2100), (2900, -2450, 950))          # the bench's free end, the container set down
    C_END = cam_at((3950, -3050, 2500), (2600, -2000, 950))

    # ======================================================================================== 1. the room
    sc.cam, sc.view_angle = [tuple(v) for v in C_WIDE], 30.0
    room.cutaway()
    if mark("the room, then the enclosure"):
        return finish()
    if FROM <= 1:
        step(1.2, None, hold=0.6)
        step(2.6, None, cam=C_ROOM, fov=34.0, hold=0.3)

    # ======================================================================================== 2. arm 1 in
    if mark("arm 1 in through the page-right doorway to the charge station"):
        return finish()
    if FROM <= 2:
        cut(C_PARK, 40.0)
        drive([(stage.PARK[0][0], DOOR_E_Y)], reverse_first=True, speedup=3.4, cam=C_DOOR, fov=42.0)
        drive([(IN_X, DOOR_E_Y)], speedup=2.6, on_move=strips)
        room.rest_strips()
        cut(C_AISLE, 48.0)
        drive([BEND_IN], speedup=2.4)
        drive([PIVOT], speedup=2.4)
        drive([A_AT[:2]], end_heading=0.0, speedup=2.0)
        drive([CS_STOP[:2]], end_heading=0.0, speedup=2.0, cam=C_STATION, fov=44.0, hold=0.3)
    else:
        a1.set(CS_STOP)

    # ======================================================================================== 3. the charge
    if mark("the charge: four Al cups dosed, topped up, plugged, pressed, weighed and onto the carrier"):
        return finish()
    if FROM <= 3:
        cf = chargeflow.ChargeFlow(sc, cs, a1, step)
        for i in range(chargestation.N_CUPS):
            cf.layer1(i, fast=i > 0)
            if i == 0:
                step(0.6, None, cam=C_STATION, fov=44.0, hold=0.2)
        for i in range(chargestation.N_CUPS):
            cf.layer2(i, fast=i > 0)
            if i == 0:
                step(0.6, None, cam=C_STATION, fov=44.0, hold=0.2)
        step(1.0, rb.joint_to(q1=robots.PARK), cam=C_STATION, fov=44.0, hold=0.4)
        cf.finish()
    else:
        _, c_base, seats = cs.carriers[a1.name]
        for k in range(chargestation.N_CUPS):
            sc.parent[f"cup{k}"] = a1.cab
            sc.gmat[f"cup{k}"] = T(tuple(c_base + np.asarray(seats[k], float)))
            sc.parent[f"plug{k}"] = f"cup{k}"
            sc.gmat[f"plug{k}"] = T((0, 0, C.PLUG_HOME_Z))
            cs.powder_h[k], cs.powder_h2[k] = 20.0, C.PLUG_HOME_Z - C.FLOOR_Z
        cs.apply()

    # ======================================================================================== 4. to the furnace
    if mark("arm 1 backs along to the furnace"):
        return finish()
    if FROM <= 4:
        drive([A_AT[:2]], end_heading=0.0, reverse_first=True, speedup=1.6, cam=C_FURN, fov=42.0, hold=0.3)
    else:
        a1.set(A_AT)

    # ======================================================================================== 5. the furnace
    if mark("the furnace: latch off, lid up, pin out, lever up, the cups in by the tong, all back, lid down, latch on"):
        return finish()
    if FROM <= 5:
        fx.unclamp()
        fx.open_lid(cam=C_FURN, fov=42.0)
        fx.pin_out(cam=C_LOAD, fov=40.0)
        fx.lever_up()
        fx.tong_take()
        for k in range(chargestation.N_CUPS):
            fx.load(k, detail=k == 0, cam=C_LOAD, fov=40.0, cam_cut=C_LOAD_CUT, fov_cut=34.0,
                    audit=bool(os.environ.get("ARM_AUDIT")))
        fx.tong_back(cam=C_LOAD, fov=40.0)
        fx.lever_down()
        fx.pin_in()
        fx.close_lid(cam=C_FURN, fov=42.0)
        fx.clamp()
        step(1.4, rb.joint_to(q1=robots.PARK), cam=C_FURN, fov=42.0, hold=0.3)

    # ======================================================================================== 6. melt and atomize
    if mark("cut open: argon, melt, pour onto the vibrating plate, powder into the container"):
        return finish()
    if FROM <= 6:
        cups = [f"cup{k}" for k in range(chargestation.N_CUPS)]
        rest = {cg: sc.gmat[cg].copy() for cg in cups}

        def cup_names(k):
            return [n for n in sc.actors if n.startswith(f"cup{k}/") or n.startswith(f"plug{k}/")]

        def front_cups(on):              # PR 318: the two cups at the front go with the half that is cut away
            for k in range(chargestation.N_CUPS):
                if math.sin(math.radians(AA.CUP_ANGLES[k])) < 0:
                    for n in cup_names(k):
                        sc.alpha[n] = 0.0 if on else (1.0 if n.endswith("/whole") or n.endswith("/chan") else 0.0)

        def glow(t):
            col = AA.temp_color(t, cold=C.AL_5N)
            for k in range(chargestation.N_CUPS):
                for n in cup_names(k):
                    if n.endswith("/whole") or n.endswith("/cut"):
                        sc.actors[n].GetProperty().SetColor(tuple(float(c) for c in col))

        spray = atom.spray
        lv = {"pool": -14.0, "powder": 0.0}

        def open_up(u):
            atom.cut(u)
            atom.gas(0.75 * u)
            if u > 0.02:
                front_cups(True)
        step(1.4, open_up, hold=0.5, cam=C_CUT_HI, fov=40.0)

        def heat(u):
            glow(25 + 675 * u)
            atom.coil_glow(min(1.0, u * 2.5))
        step(3.0, heat)

        def slump(u):
            for k, cg in enumerate(cups):
                f = 1 - 0.95 * window(u, 0.05 + 0.06 * k, 0.72 + 0.05 * k)
                sc.gmat[cg] = rest[cg] @ S((1 + 0.12 * (1 - f), 1 + 0.12 * (1 - f), f))
                if f <= 0.07:
                    for n in cup_names(k):
                        sc.alpha[n] = 0.0
            lv["pool"] = -14.0 + (AA.POOL_LEVEL + 14.0) * window(u, 0.05, 0.95)
            atom.pool.set(lv["pool"], AA.temp_color(700 + 50 * u, cold=C.AL_5N))
            atom.coil_glow(1.0)
            atom.rod_lift(-1.5 * u)
        step(4.0, slump, hold=0.6)
        for k in range(chargestation.N_CUPS):
            for n in cup_names(k):
                sc.alpha[n] = 0.0
        drain = (lv["pool"] + 12.0) / (6.5 * base.FPS)
        rise = (AA.POWDER_END - 3.0) / (7.5 * base.FPS)

        def pour(u):
            atom.rod_lift(13.5 * window(u, 0.1, 0.4))
            atom.stream(1.0 if u > 0.4 else 0.0, 1.0, window(u, 0.4, 0.8))
            atom.film(u > 0.8)
            spray.step()
        step(2.4, pour, live=True, cam=C_CUT, fov=52.0)

        def atomize(u):
            atom.stream(1.0, 1.0, 1.0)
            atom.film(True)
            atom.shake(True)
            spray.emit_spray(int(round(26 * 15 / base.FPS)))
            spray.step()
            lv["pool"] = max(-12.0, lv["pool"] - drain)
            atom.pool.set(lv["pool"], AA.MELT)
            lv["powder"] = min(AA.POWDER_END, max(lv["powder"], 3.0) + rise)
            atom.powder.set(lv["powder"])
        step(3.4, atomize, live=True)
        step(3.4, atomize, live=True, cam=C_CUT_LO, fov=46.0, hold=0.4)

        def tail(u):
            lv["pool"] = max(-18.0, lv["pool"] - 2 * drain)
            atom.pool.set(lv["pool"] if u < 0.85 else -40.0, AA.MELT)
            atom.stream(1.0 if u < 0.6 else 0.0, 1.0 - 0.6 * u, 1.0)
            atom.film(u < 0.7)
            atom.shake(u < 0.7)
            if u < 0.6:
                spray.emit_spray(int(round(18 * (1 - u) * 15 / base.FPS)))
            spray.step()
            lv["powder"] = min(AA.POWDER_END, lv["powder"] + rise * (1 - u))
            atom.powder.set(lv["powder"])
            atom.coil_glow(1.0 - u)
            atom.rod_lift(13.5 * (1.0 - window(u, 0.7, 1.0)))
        step(2.6, tail, live=True, cam=C_CUT, fov=52.0, hold=0.5)
        spray.clear()
        atom.shake(False)
        step(1.4, lambda u: (atom.cut(1.0 - u), atom.gas(0.75 * (1.0 - u))), cam=C_CONT, fov=42.0)
    else:                            # V4A_FROM=7: the cups melted, the powder made
        for n in [n for n in list(sc.actors) if n.split("/")[0].rstrip("0123456789") in ("cup", "plug")
                  or n.split("_")[0].rstrip("0123456789") == "cup"]:
            AL.drop_actor(sc, n)
        atom.pool.set(-40.0, AA.MELT)
        atom.powder.set(AA.POWDER_END)

    # ======================================================================================== 7. the container
    if mark("the container off by one arm and a lift, out past the bench's end, onto the printer's bench"):
        return finish()
    drive([PIVOT], end_heading=0.0, reverse_first=True, speedup=1.8, cam=C_CONT, fov=42.0, hold=0.2)
    # the lift takes the container's weight
    z0 = lift_top0 + 1.0
    step(0.8, lambda u: lift(lift_top0 + 1.0 * u), cam=C_CONT_LO, fov=40.0, hold=0.2)
    # the clamp's front half, by the lug on its front (16 mm square, 41 mm proud of the band): taken level from the
    # front, the fingers closing across it, and pulled 40 mm forward (the halves open together). Closing on its height
    # instead puts the fingertips into the chamber's outlet and the container's valve lever
    sc.apply()
    fc = [n for n in sc.actors if sc.group_of.get(n) == g("flange_clamp")]
    Wc = sc.world(g("flange_clamp"))
    pts = np.vstack([np.asarray(pv.wrap(sc.actors[n].GetMapper().GetInput()).points) for n in fc])
    pts = pts @ Wc[:3, :3].T + Wc[:3, 3]
    tip = pts[pts[:, 1] < pts[:, 1].min() + 20.0]
    lug = np.array([(tip[:, 0].min() + tip[:, 0].max()) / 2.0, pts[:, 1].min() + 10.0,
                    (tip[:, 2].min() + tip[:, 2].max()) / 2.0])
    lug_w = float(tip[:, 0].max() - tip[:, 0].min())
    G_lug = P.tcp_frame(tuple(lug), (0.0, 1.0, 0.0), 0.0)
    c_lug = AL.LT.close_for_gap(lug_w + 0.8)
    o_lug = AL.LT.close_for_gap(lug_w + 14.0)
    step(1.6, RB.both(rb.joint_to(Tw=T((0, -90.0, 0)) @ G_lug), rb.grip_to(o_lug)), hold=0.05)
    step(0.7, rb.line_to(G_lug))
    G(c_lug, 0.35)
    rb.events.append((sc.n, "grasp", g("flange_clamp"), "rp"))
    pull = rb.line_to(T((0, -CLAMP_PULL, 0)) @ G_lug)
    step(1.2, lambda u: (pull(u), atom.flange_clamp(1.0 - u)), hold=0.1)
    G(o_lug, 0.3)
    rb.events.append((sc.n, "release", g("flange_clamp"), "rp"))
    step(0.5, rb.line_to(T((0, -CLAMP_PULL - 35.0, 0)) @ G_lug))
    step(1.3, rb.joint_to(q1=robots.PARK))

    # the lift lowers it off the outlet, rolls it out to the front, clear of the chamber, and raises it to the arm
    def lower(u):
        dz = LIFT_DROP * u
        lift(z0 - dz)
        sc.gmat[CAN] = T((0, 0, -dz)) @ can0
    step(1.2, lower, hold=0.1)

    def out(u):
        y = LIFT_OUT * window(u, 0.0, 0.4)
        z = LIFT_UP * window(u, 0.4, 1.0)
        lift(z0 - LIFT_DROP + z, y)
        sc.gmat[CAN] = T((0, -y, -LIFT_DROP + z)) @ can0
    step(3.4, out, hold=0.2, cam=C_CONT, fov=42.0)
    # the arm takes it by its valve's lever (PR 318's stand-in for a lifting point) and stands it on its cradle
    grasp_h = T((0, -LIFT_OUT, -LIFT_DROP + LIFT_UP)) @ atom.handle_grasp()
    p_h = grasp_h[:3, 3].copy()
    grasp_h = T(tuple(p_h)) @ R((0, 0, 1), TAKE_YAW) @ T(tuple(-p_h)) @ grasp_h
    step(1.4, RB.both(rb.joint_to(Tw=grasp_h @ T((0, 0, -120))), rb.grip_to(powdercan.OPEN)), hold=0.05)
    step(0.7, rb.line_to(grasp_h))
    G(powdercan.GRIP, 0.3)
    rb.grasp(CAN)
    step(0.8, rb.line_to(T((0, 0, 150)) @ grasp_h), hold=0.1)
    _, off = rb.held
    seat_w = a1.local(cradle_local + (0, 0, 3.0))           # PR 318's seat, 3 mm up in the ring
    target = T(seat_w) @ R((0, 0, 1), a1.pose[2]) @ T(-powdercan.BASE_AT)
    t_place = target @ np.linalg.inv(off)
    step(1.6, rb.joint_to(Tw=T((0, 0, 150)) @ t_place), cam=C_CONT, fov=42.0)
    step(0.8, rb.line_to(t_place))
    G(powdercan.OPEN, 0.3)
    rb.release(a1.cab)
    step(0.6, rb.line_to(t_place @ T((0, 0, -110))))
    step(1.2, rb.joint_to(q1=robots.PARK))

    def home(u):                                    # the lift down and back in, empty
        y = LIFT_OUT * (1.0 - window(u, 0.5, 1.0))
        lift(z0 - LIFT_DROP + LIFT_UP * (1.0 - window(u, 0.0, 0.5)), y)
    step(1.6, home)
    step(0.4, lambda u: lift(z0 - LIFT_DROP + (LIFT_DROP - 1.0) * u))
    # out through the channel past the bench's end, round to the bench's free end
    drive([TURN_OUT], speedup=2.2, cam=C_OUT, fov=46.0)
    drive([A2_BEND], reverse_first=True, speedup=2.0)
    drive([A1_BACK], reverse_first=True, speedup=2.0)
    drive([A1_END[:2]], end_heading=A1_END[2], speedup=2.0, cam=C_HAND, fov=40.0)
    # the container from the cradle onto the bench (powdercan.HANDOFF_AT), where video 4b's arm 2 takes it
    Tcan = sc.world(CAN) @ T(powdercan.BASE_AT)
    g0 = powdercan.grasp(Tcan)
    step(1.5, RB.both(rb.joint_to(Tw=g0 @ T((0, 0, -110))), rb.grip_to(powdercan.OPEN)), hold=0.05)
    step(0.6, rb.line_to(g0))
    G(powdercan.GRIP, 0.3)
    rb.grasp(CAN)
    _, off = rb.held
    step(0.6, rb.line_to(T((0, 0, 60)) @ g0))
    t_set = powdercan.HANDOFF_AT @ T(-powdercan.BASE_AT) @ np.linalg.inv(off)
    step(1.6, rb.joint_to(Tw=T((0, 0, 140)) @ t_set))
    step(0.9, rb.line_to(t_set))
    G(powdercan.OPEN, 0.3)
    rb.release(room.group)
    # back off the lever toward the bench's free end: along the tool's own axis, the wrist camera meets the side of
    # the printer's rack within 20 mm
    step(0.6, rb.line_to(T((25.0, 120.0, 0.0)) @ t_set))
    step(1.2, rb.joint_to(q1=robots.PARK), cam=C_END, fov=44.0, hold=1.2)
    mark("end")
    finish()


if __name__ == "__main__":
    main()
