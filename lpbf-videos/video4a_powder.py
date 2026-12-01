"""Video 4, first half: one iteration of the cycle from the multi-doser to the powder leaving the enclosure.

    cd lpbf-videos; export PATH=/tmp/bin:$PATH
    xvfb-run -a -s "-screen 0 1920x1080x24" python video4a_powder.py        # -> out/clean/video4a_powder.mp4
    VIZ3D_SIZE=640x360 VIZ3D_FPS=10 ...                                        # a draft

Text-free. In CB154 (PR 441), with PR 318's mobile arm, multi-doser (chain carousel v5) and rePowder, in the shared
set's enclosure layout (lpbfvid.stage): the printer on its bench inside the atomizer enclosure, across the aisle from
the atomizer, and the prep table turned round and standing outside the enclosure's page-bottom wall.

  1  the room, then the enclosure and the prep table outside it
  2  arm 1 leaves its parking spot and drives round the enclosure to the prep table (powdercan.DOSER_STOP)
  3  it takes a ready crucible from the rack on the prep table and stands it on the doser's shuttle
  4  the multi-doser indexes three hoppers round in turn; each doses into the crucible on the balance's pan
  5  the arm carries the charged crucible in through the strip curtain and lowers it into the furnace's coil
  6  filling cone on, thermocouple and sealing rod in, lid shut and latched; the arm backs away
  7  the furnace cut open: argon, the coil heats, the charge melts, the rod lifts, the melt pours onto the
     vibrating plate and the powder collects in the container
  8  the arm comes back, takes the container off, stands it on its cabinet, turns across the aisle and sets it on
     the printer's bench beside the printer (lpbfvid.powdercan.HANDOFF_AT), then backs off to powdercan.A1_END

What is assumed or simplified is listed in NOTES below, and printed at the end of a run.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lpbfvid import base, stage, robots, cb154, atomizer, powdercan     # noqa: E402
from lpbfvid.base import R, S, T, window                                 # noqa: E402

import pyvista as pv            # noqa: E402
import alloy_atomize as AA      # noqa: E402  (PR 318)
import carousel as CA           # noqa: E402
import robot as RB              # noqa: E402
import props as P               # noqa: E402

NAME = "video4a_powder"
NOTES = [
    "The multi-doser is PR 318's chain carousel v5, standing where PR 441 puts the powder doser (an estimated, "
    "marked position) on the prep table. In the enclosure layout the prep table and what stands on it are turned "
    "round and moved out of the enclosure (lpbfvid.stage.PREP_AT), so the rig's shuttle port faces the room. Its "
    "vessel station is the balance-pan variant, with the pedestal 59 mm shorter and the side port 16 mm wider so a "
    "76 mm crucible fits.",
    "Pre-machined graphite crucibles (the atomizer model's own) wait in a plain rack on the prep table, four at a time.",
    "Hoppers 5, 8 and 11 dose in turn. The three charge heights are drawn, not computed from a recipe.",
    "Arm 1 works the doser from one stop in front of the prep table (powdercan.DOSER_STOP), carries the charged "
    "crucible in its gripper round to the enclosure's page-bottom strip doorway and in, and works the furnace from one "
    "stop in the aisle between the printer's bench and the atomizer, 31 mm off the bench.",
    "The furnace starts as a finished cycle leaves it: hood open, crucible out, the filling cone on the platform, the "
    "thermocouple lifted out, the sealing rod in a sleeve on the platform (the sleeve is drawn here).",
    "Simplified: the thermocouple goes back into its well, and the lever, hood and latch close, with no arm moving "
    "them.",
    "Melting, pouring and atomizing are drawn in a cut-away furnace; the spray is a particle effect, not a simulation.",
    "Arm 1 carries the powder container by its valve lever (as PR 318 does) on its cabinet top across the aisle, and "
    "stands it on the printer's bench at its free end beside the rack module, where video 4's second half picks it up.",
    "Arm 2 stays on its charger outside the enclosure all through this half.",
]
M = AA.M
g = AA.g
RB.NO_PLAN = True               # straight joint moves between hand-picked poses; a line move that would flip raises
STOP_AFTER = int(os.environ.get("V4A_STOP", "99"))       # draft: stop after this beat
DRAFT = base.FPS < 20

# ---------------------------------------------------------------------------------------------- the multi-doser
# PR 318's chain carousel v5, the station with the vessel on a pedestal on the balance's pan (not round 14's dose
# post over the balance: a 115 mm crucible would stand taller than the auger's outlet there). Two of PR 318's own
# additions are resized for a crucible in place of a vial: the pedestal is 59 mm shorter, so the crucible's rim is
# 16 mm under the balance's top door, and the port in the -y panel is 16 mm wider (the crucible is 76 mm across).
CA.STATION = "pan"
CA.SEAT_Z = 160.0
CA.PORT = (-8.0, 75.0, 100.0, 300.0)
DOSER_YAW = 180.0               # the rig's -y side (the shuttle's port) toward the aisle
MODULES = (4, 7, 10)            # the three hoppers dosed from, 0-based

# ---------------------------------------------------------------------------------------------- places (world, mm)
SPOT = (2180.0, -1640.0)        # the MiR's stop in the aisle for the furnace, heading 0 (31 mm off the printer's bench)
DOSER_STOP = powdercan.DOSER_STOP                          # its stop in front of the prep table, heading 0
LANE_X = 3402.0                 # through the doorway in the enclosure's page-bottom face, centred: 92 mm each side
OUT_Y = DOSER_STOP[1]           # the cross lane outside the enclosure, in front of the prep table
HAND_STOP = (2850.0, -1700.0, 180.0)                       # where it stands to set the container on the printer's bench
TURN_Y = -1700.0                # where it turns in the open floor right of the bench (69 mm off the vacuum at worst)
A1_END = powdercan.A1_END
# The rack and the rig were laid out on the prep table where PR 441 draws it, inside the enclosure; the shared set
# turns that table round and stands it outside (stage.PREP_AT), and everything on it here goes with it.
PREP = stage.PREP_AT
RACK_Y = -2450.0
RACK_X = (1520.0, 1625.0, 1730.0, 1835.0)
RACK_T = 15.0
CR_H = 115.0                    # crucible height
CR_BORE0 = 34.2                 # the bore's floor above the base (bottom 13.7 + cone 20.5)
CR_GRASP = 103.0                # the pads' centre above the base: 12 mm inside the bore's mouth
GRIP_IN, FREE_IN = 0.47, 0.64   # 2F-85 inside the 57 mm bore: pads pressed out on it, and drawn in to pass
CONE_GRASP = 22.0               # inside the filling cone's opening
GRIP_CONE, FREE_CONE = 0.29, 0.52
CONE_PARK = (255.0, -8.0, float(M.Z_PLATFORM[1]))      # the filling cone waiting on the platform, right of the furnace
ROD_REST = (325.0, 100.0)       # a sleeve on the platform's back right corner where the sealing rod waits
ROD_REST_DZ = -45.0             # the rod's foot 5 mm over the platform there (it seats 50 mm higher, in the crucible)
ROD_GRASP_Z = 1385.0            # on its brass adapter, model z when seated
GRIP_ROD, FREE_ROD = 0.745, 0.55
CHARGE_H = (16.0, 33.0, 50.0)   # the charge's depth in the bore after each dose
POWDER_C = (0.62, 0.63, 0.66)


def main():
    sc = base.new_scene(NAME)
    st = stage.build(sc, skip_stations=("atomizer", "doser"))
    room = st.room
    sc.frame_hooks.append(room.hook())
    atom = atomizer.Atomizer(sc, room)
    W = atom.W

    # ---- the multi-doser where PR 441 puts the (estimated) powder doser: on the prep table, back to the table's back
    # edge, as it stood with the table inside the enclosure; the shared set turns the table round and stands it outside
    # (stage.PREP_AT), so the rig goes with it and its shuttle port faces the room. (The chair and the bin that stood in
    # the enclosure's aisle are moved aside by the shared set itself: stage.AISLE_PROPS.)
    dx, dy = room.station("doser")["xy"]                               # PR 441's spot, before the table was moved
    table = room.station("doser")["elev"]
    rig_at = PREP @ T((dx, -2822.0, table)) @ R((0, 0, 1), DOSER_YAW)  # 35 mm inside the table's front and back edges
    sc.gmat["md"] = rig_at
    sc.parent["md"] = room.group
    car = CA.Carousel(sc, "md", shuttle=1.0)

    def rig_w(p):
        return (rig_at @ np.r_[np.asarray(p, float), 1.0])[:3]

    # ---- the ready crucibles on the prep table, and the one this cycle uses
    rack = pv.Box(bounds=(RACK_X[0] - 60, RACK_X[-1] + 60, RACK_Y - 60, RACK_Y + 60, table, table + RACK_T)).triangulate()
    sc.add("v4a/rack", rack, (0.72, 0.74, 0.77), "v4a:rack", specular=0.4)
    sc.parent["v4a:rack"] = room.group
    sc.gmat["v4a:rack"] = PREP
    cr_mesh = atom.crucible_mesh()
    for k, x in enumerate(RACK_X):
        grp = f"v4a:cr{k}"
        sc.add(f"v4a/crucible{k}", cr_mesh.copy(), M.GRAPHITE, grp, specular=0.25)
        sc.gmat[grp] = PREP @ T((x, RACK_Y, table + RACK_T))
        sc.parent[grp] = room.group
    CR = "v4a:cr3"
    charge = pv.Cylinder(center=(0, 0, 0.5), direction=(0, 0, 1), radius=M.CRUCIBLE_ID / 2 - 0.4, height=1.0,
                         resolution=40).triangulate()
    sc.add("v4a/charge", charge, POWDER_C, "v4a:charge", specular=0.05, ambient=0.3, shown=False)
    sc.parent["v4a:charge"] = CR

    def set_charge(h):
        sc.gmat["v4a:charge"] = T((0, 0, CR_BORE0)) @ S((1.0, 1.0, max(h, 0.01)))
        sc.alpha["v4a/charge"] = 1.0 if h > 0.5 else 0.0
    set_charge(0.0)
    sc.add("v4a/dose", pv.PolyData(np.array([[0.0, 0.0, -500.0]])), POWDER_C, "v4a:dose", render_points_as_spheres=True,
           point_size=5.0, ambient=0.4, smooth_shading=False, shown=False)
    sc.parent["v4a:dose"] = "md"

    # ---- the furnace as the last cycle left it: open, empty, the filling cone on the platform, the thermocouple aside
    atom.set_crucible(False)
    atom.set_top_insulation(False)
    sc.add("v4a/cone", atom.top_insulation_mesh(), M.INSUL, "v4a:cone", specular=0.1)
    sc.gmat["v4a:cone"] = T(W(CONE_PARK))
    sc.parent["v4a:cone"] = room.group
    pa = math.radians(M.TC_PLUG_ANGLE)
    tc_pivot = (M.TC_PLUG_R * math.cos(pa), M.TC_PLUG_R * math.sin(pa), 0.0)

    def tc(f):
        """The thermocouple: 0 in its well in the crucible's wall, 1 lifted out and swung aside on its lead."""
        sc.gmat[g("tc")] = R((0, 0, 1), -150.0 * window(f, 0.4, 1.0), tc_pivot) @ T((0, 0, 70.0 * window(f, 0.0, 0.5)))

    def latch(f):
        """The lid's latch: 0 shut and hooked, 1 the lever out and the loop off the keeper (model.py's joints)."""
        sc.gmat[g("latch_lever")] = M.joint_matrix("latch", f)
        sc.parent[g("latch_loop")] = g("latch_lever")
        sc.gmat[g("latch_loop")] = M.joint_matrix("loop", f)
    atom.hood(atomizer.HOOD_OPEN)
    atom.lever(atomizer.LEVER_UP)
    tc(1.0)
    latch(1.0)
    # the sealing rod stands in a sleeve on the platform; the lever's eye is empty
    ROD = g("rod")
    sc.parent[ROD] = "rp"
    sc.gmat[ROD] = T((ROD_REST[0], ROD_REST[1], ROD_REST_DZ))
    sleeve = pv.Disc(center=(0, 0, 0), inner=8.0, outer=14.0, normal=(0, 0, 1), c_res=32).extrude((0, 0, 48.0), capping=True)
    sc.add("v4a/rod sleeve", sleeve.triangulate(), (0.30, 0.32, 0.35), "v4a:sleeve", specular=0.3)
    sc.gmat["v4a:sleeve"] = T((ROD_REST[0], ROD_REST[1], float(M.Z_PLATFORM[1])))
    sc.parent["v4a:sleeve"] = "rp"

    # ---- the arms
    a1 = robots.MobileArm(sc, "arm1", stage.PARK[0])
    a2 = robots.MobileArm(sc, "arm2", powdercan.A2_WAIT)             # on its charger all through this half
    rb = a1.rb
    # a low ring on arm 1's cabinet top for the container, where PR 318's atomizing clip carries it (CRADLE_AT)
    cradle_local = np.array([AA.CRADLE_AT[0], AA.CRADLE_AT[1], P.AMR_TOP - 20.0])
    ring = pv.Disc(center=(0, 0, 0), inner=powdercan.RADIUS + 3.0, outer=powdercan.RADIUS + 12.0, normal=(0, 0, 1), c_res=48)
    ring = ring.extrude((0, 0, AA.CRADLE_H), capping=True).triangulate()
    sc.add("v4a/cradle", ring, (0.30, 0.32, 0.35), "v4a:cradle", specular=0.3)
    sc.gmat["v4a:cradle"] = T(cradle_local)
    sc.parent["v4a:cradle"] = a1.cab

    # ---------------------------------------------------------------------------------------- helpers
    beat = {"n": 0}
    marks = []

    def mark(label):
        beat["n"] += 1
        marks.append((beat["n"], label, sc.n / base.FPS))
        print(f"beat {beat['n']}: {label} at {sc.n / base.FPS:.1f} s", flush=True)
        return beat["n"] > STOP_AFTER

    def step(secs, up=None, hold=0.0, cam=None, fov=None, live=False):
        base.step(sc, secs, up, hold=hold, cam=cam, fov=fov, live=live)

    def check(Tw, what):
        err = float(np.linalg.norm(rb.tcp_world()[:3, 3] - Tw[:3, 3]))
        if err > 3.0:
            print(f"  !! {what}: the tool is {err:.0f} mm from its target (out of reach?)", flush=True)

    def J(Tw, secs, what="", hold=0.0, cam=None, also=None, fov=None):
        step(secs, base.both(rb.joint_to(Tw=Tw, check=False), also), hold=hold, cam=cam, fov=fov)
        check(Tw, what or "joint move")

    def Jq(q, secs, hold=0.0, cam=None, also=None, fov=None):
        step(secs, base.both(rb.joint_to(q1=np.asarray(q, float), check=False), also), hold=hold, cam=cam, fov=fov)

    def L(Tw, secs, what="", hold=0.0, cam=None, also=None, fov=None):
        try:
            up = rb.line_to(Tw)
        except ValueError as e:
            print(f"  !! {what}: {e}; a joint move instead", flush=True)
            up = rb.joint_to(Tw=Tw, check=False)
        step(secs, base.both(up, also), hold=hold, cam=cam, fov=fov)
        check(Tw, what or "line move")

    def G(c, secs=0.35, hold=0.0):
        step(secs, rb.grip_to(c), hold=hold)

    def drive(pts, end_heading=None, reverse_first=False, speedup=3.0, cam=None, on_move=None, hold=0.0, also=None, fov=None):
        up, secs = a1.route(pts, end_heading=end_heading, reverse_first=reverse_first, on_move=on_move)
        step(max(secs / speedup, 0.4), base.both(up, also), hold=hold, cam=cam, fov=fov)

    def strips(pose):
        room.push_strips(0, pose[:2])

    def down(p, spin=90.0):
        return robots.tool_down(np.asarray(p, float), spin)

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
    def prep_cam(eye, at):
        """A view of the prep table as it stood inside the enclosure, turned round with it (stage.PREP_AT)."""
        return cam_at((PREP @ np.r_[eye, 1.0])[:3], (PREP @ np.r_[at, 1.0])[:3])

    C_WIDE = room.meta_overview()
    C_ROOM = cam_at((7300, -8800, 5300), (2900, -3500, 500))           # high over the entrance side: enclosure, prep table
    C_PARK = cam_at((7000, -3500, 2700), (4500, -1900, 500))
    C_ROUND = cam_at((7000, -2600, 3800), (3400, -4700, 600))          # round the enclosure's corner to the prep table
    C_RACK = prep_cam((1180, -1650, 1680), (1950, -2520, 960))
    C_DOSE = prep_cam((2950, -1750, 1500), (2283, -2780, 1010))
    C_DOSE_IN = prep_cam((2700, -2050, 1330), (2283, -2800, 1000))
    C_TO_DOOR = cam_at((5300, -6300, 2300), (3000, -4100, 900))        # the crucible carried round to the doorway
    C_IN = cam_at((4400, -4600, 2350), (3250, -2450, 900))             # from outside, south-east: in through the strips
    C_CARRY = cam_at((3650, -2250, 2150), (2150, -1250, 1050))
    C_FURN = cam_at((2950, -1500, 2050), (2040, -760, 1290))
    C_FURN_TOP = cam_at((2480, -1250, 1950), (2010, -740, 1300))
    C_CUT = cam_at((2140, -2260, 1180), (2140, -728, 880))
    C_CUT_HI = cam_at((2060, -1750, 1330), (2010, -728, 1180))
    C_CUT_LO = cam_at((2200, -1800, 800), (2150, -728, 640))
    C_CONT = cam_at((3050, -1500, 1050), (2330, -900, 420))
    C_HAND = cam_at((3550, -2650, 2000), (2700, -2400, 1000))          # the bench's free end, the container set down
    C_END = cam_at((3950, -3050, 2500), (2600, -2000, 950))            # inside, from the doorways' corner

    # ======================================================================================== 1. the room
    sc.cam, sc.view_angle = [tuple(v) for v in C_WIDE], 30.0
    room.cutaway()
    if mark("the room, then the enclosure"):
        return finish()
    step(1.2, None, hold=0.6)
    step(2.6, None, cam=C_ROOM, fov=34.0, hold=0.3)

    # ======================================================================================== 2. arm 1 to the prep table
    if mark("arm 1 leaves its parking spot and drives round the enclosure to the prep table"):
        return finish()
    cut(C_PARK, 40.0)
    # back out from the charger along the enclosure's page-right face (arm side toward it), then back along the cross
    # lane in front of the prep table, so it arrives parallel to the table with its arm side toward it
    drive([(stage.PARK[0][0], OUT_Y)], reverse_first=True, speedup=4.2, cam=C_ROUND, fov=40.0)
    drive([DOSER_STOP[:2]], end_heading=DOSER_STOP[2], reverse_first=True, speedup=3.0, hold=0.2)
    cut(C_RACK, 46.0)

    # ======================================================================================== 3. a ready crucible to the doser
    if mark("a ready crucible from the rack to the doser's shuttle"):
        return finish()
    # the table, the rig, the rack and the arm's stop are all turned 180 deg from where they were first laid out, so
    # every tool spin is too (TURN): the arm then takes the same joint paths it was tuned for
    TURN = 180.0
    p_rack = (PREP @ np.array([RACK_X[3], RACK_Y, table + RACK_T + CR_GRASP, 1.0]))[:3]
    J(down(p_rack + (0, 0, 130), 90.0 + TURN), 1.4, "over the rack", also=rb.grip_to(FREE_IN))
    L(down(p_rack, 90.0 + TURN), 0.7, "into the crucible's mouth")
    G(GRIP_IN)
    rb.grasp(CR)
    L(down(p_rack + (0, 0, 160), 90.0 + TURN), 0.7, "crucible up")
    hand = car.vessel_world(shuttle=1.0, fork=0.0)                     # the crucible's base on the fork, outside the port
    p_hand = hand + (0, 0, CR_GRASP)
    cut(C_DOSE, 40.0)
    J(down(p_hand + (0, 0, 150), 180.0 + TURN), 1.5, "over the shuttle")
    L(down(p_hand, 180.0 + TURN), 0.8, "onto the fork")
    G(FREE_IN)
    rb.release(car.fork_group)
    L(down(p_hand + (0, 0, 170), 180.0 + TURN), 0.6, "clear of the crucible")
    Jq(robots.PARK, 1.2)

    # ======================================================================================== 4. three doses
    if mark("the multi-doser doses three hoppers into the crucible"):
        return finish()
    exit_p = car.exit_point()

    def dose_stream(t, on, depth):
        top = exit_p
        bottom = CA.SEAT_Z + CR_BORE0 + depth + 2.0
        n = 46
        s = (np.arange(n) / n + t * 1.7) % 1.0
        s = s[s < on]
        if not len(s):
            sc.alpha["v4a/dose"] = 0.0
            return
        k = np.arange(len(s))
        pts = np.c_[top[0] + np.cos(k * 2.3) * 1.6, top[1] + np.sin(k * 2.3) * 1.6, top[2] - (top[2] - bottom) * s ** 2]
        sc.set_mesh("v4a/dose", pv.PolyData(pts))
        sc.alpha["v4a/dose"] = 1.0

    # in: the side door back, the shuttle carries the crucible to the pan and sets it on the pedestal, door shut
    step(0.7, car.to(side_door=CA.SIDE_OPEN), cam=C_DOSE_IN, fov=36.0)
    step(1.5, car.to(shuttle=0.0))
    step(0.3, car.to(fork=0.6))
    car.reparent(CR, "md")
    step(0.25, car.to(fork=1.0))
    step(1.1, car.to(shuttle=1.0))
    step(0.6, car.to(side_door=0.0, fork=0.0, top_door=CA.TOP_OPEN))
    depth0 = 0.0
    for i, module in enumerate(MODULES):
        k = 1.0 if i == 0 else 0.5                                     # the first hopper at an easy pace, then quicker
        step(1.8 * k, car.to(shift=car.index_to(module)), cam=C_DOSE if i == 0 else None, fov=40.0 if i == 0 else None)
        step(1.0 * k, car.to(ext=CA.DOCK_EXT, magnet_on=True))
        step(1.1 * k, car.to(tilt=CA.TILT), cam=C_DOSE_IN if i == 0 else None, fov=36.0 if i == 0 else None)
        spin0, d0, d1 = car.state["spin"], depth0, CHARGE_H[i]
        turn = car.to(spin=spin0 + 2 * math.pi * 1.5)

        def dose(u, turn=turn, d0=d0, d1=d1):
            turn(u)
            d = d0 + (d1 - d0) * min(1.0, u * 1.15)
            dose_stream(u * 3.0, 1.0 if 0.04 < u < 0.93 else 0.0, d)
            set_charge(d)
        step(3.2 if i == 0 else 1.5, dose, hold=0.0)
        sc.alpha["v4a/dose"] = 0.0
        depth0 = d1
        step(0.5 * k, car.to(spin=car.state["spin"] - 2 * math.pi * 0.5))
        step(0.9 * k, car.to(tilt=0.0))
        step(0.8 * k, car.to(ext=0.0, magnet_on=False))
    # out again
    step(0.6, car.to(top_door=0.0, side_door=CA.SIDE_OPEN, fork=1.0), cam=C_DOSE, fov=40.0)
    step(1.1, car.to(shuttle=0.0))
    step(0.25, car.to(fork=0.6))
    car.reparent(CR, car.fork_group)
    step(0.3, car.to(fork=0.0))
    step(1.4, car.to(shuttle=1.0))
    step(0.5, car.to(side_door=0.0))

    # ======================================================================================== 5. to the furnace
    if mark("the charged crucible in through the strip curtain and into the coil"):
        return finish()
    J(down(p_hand + (0, 0, 170), 180.0 + TURN), 1.2, "over the shuttle again", also=rb.grip_to(FREE_IN))
    L(down(p_hand, 180.0 + TURN), 0.7, "into the crucible's mouth")
    G(GRIP_IN)
    rb.grasp(CR)
    L(down(p_hand + (0, 0, 190), 180.0 + TURN), 0.8, "charged crucible up")
    carry = down(a1.local((330.0, 150.0, 1420.0)), 180.0 + TURN)       # held over the cabinet, inside the unit's outline
    J(carry, 1.4, "carry pose")
    # round to the page-bottom doorway along the cross lane, in through the strips, and back along the aisle to the
    # furnace stop, so it arrives with its arm side to the atomizer
    drive([(LANE_X, OUT_Y)], speedup=3.0, cam=C_TO_DOOR, fov=40.0)
    drive([(LANE_X, -3500.0)], speedup=2.4, on_move=strips)
    cut(C_IN, 50.0)
    drive([(LANE_X, SPOT[1])], speedup=2.4, on_move=strips)
    room.rest_strips()
    drive([SPOT], end_heading=0.0, reverse_first=True, speedup=2.2)
    cut(C_FURN, 42.0)
    seat = atom.seat[:3, 3]
    p_seat = seat + (0, 0, CR_GRASP)
    J(down(p_seat + (0, 0, 330), 0.0), 1.6, "over the furnace")
    L(down(p_seat + (0, 0, 60), 0.0), 1.2, "down into the housing", cam=C_FURN_TOP, fov=38.0)
    L(down(p_seat, 0.0), 0.9, "onto its seat in the coil")
    G(FREE_IN)
    rb.release("rp")
    cold = POWDER_C
    L(down(p_seat + (0, 0, 300), 0.0), 0.9, "clear of the furnace")

    # ======================================================================================== 6. closing the furnace
    if mark("filling cone on, thermocouple and rod in, lid shut and latched"):
        return finish()
    p_cone = W(CONE_PARK) + (0, 0, CONE_GRASP)
    J(down(p_cone + (0, 0, 150), 0.0), 1.0, "over the filling cone", also=rb.grip_to(FREE_CONE))
    L(down(p_cone, 0.0), 0.6, "into the cone")
    G(GRIP_CONE, 0.3)
    rb.grasp("v4a:cone")
    L(down(p_cone + (0, 0, 260), 0.0), 0.7, "cone up")
    p_on = W((0.0, 0.0, M.RIM + CONE_GRASP))
    J(down(p_on + (0, 0, 150), 0.0), 0.9, "over the furnace with the cone")
    L(down(p_on, 0.0), 0.8, "cone onto the rim")
    G(FREE_CONE, 0.3)
    rb.release("rp")
    L(down(p_on + (0, 0, 240), 0.0), 0.6, "clear")
    # the sealing rod: out of its sleeve, down through the cone and the charge into the pour hole
    p_rod0 = W((ROD_REST[0], ROD_REST[1], ROD_GRASP_Z + ROD_REST_DZ))
    J(down(p_rod0 + (0, 0, 120), 0.0), 1.0, "over the sealing rod", also=rb.grip_to(FREE_ROD))
    L(down(p_rod0, 0.0), 0.5, "onto the rod's adapter")
    G(GRIP_ROD, 0.3)
    rb.grasp(ROD)
    L(down(p_rod0 + (0, 0, 250), 0.0), 0.7, "rod up out of the sleeve")
    p_rod1 = W((0.0, 0.0, ROD_GRASP_Z))
    J(down(p_rod1 + (0, 0, 205), 0.0), 0.9, "rod over the furnace")
    L(down(p_rod1, 0.0), 1.0, "rod down into the pour hole", cam=C_FURN_TOP, fov=38.0)
    G(FREE_ROD, 0.3)
    rb.release(g("arm_base"))
    L(down(p_rod1 + (0, 0, 220), 0.0), 0.6, "clear of the rod")
    # the thermocouple back into its well (no arm: see NOTES), the lever down onto the rod, the lid shut and latched
    step(1.3, base.both(rb.joint_to(q1=robots.PARK, check=False), lambda u: tc(1.0 - u)), cam=C_FURN, fov=40.0)
    step(1.2, atom.to(lever=0.0))
    step(1.4, atom.to(hood=0.0))
    step(0.7, lambda u: latch(1.0 - u), hold=0.3)
    # shut: from here the furnace's own crucible, cone and melt (they can be cut open) stand in for what was loaded
    atom.set_crucible(True)
    atom.set_top_insulation(True)
    for n in ("v4a/crucible3", "v4a/charge", "v4a/cone"):
        sc.alpha[n] = 0.0
    atom.pool.set(30.0, cold)
    # the arm moves away up the aisle before the melt
    cut(C_CARRY, 46.0)
    drive([(LANE_X, SPOT[1])], speedup=2.4)
    cut(C_CUT, 52.0)

    # ======================================================================================== 7. melt and atomize
    if mark("cut open: argon, melt, pour onto the vibrating plate, powder into the container"):
        return finish()
    spray = atom.spray
    lv = {"pool": 30.0, "powder": 0.0}
    step(1.4, lambda u: (atom.cut(u), atom.gas(0.75 * u)), hold=0.5)

    def heat(u):
        t = 25 + 615 * u
        atom.coil_glow(min(1.0, u * 2.5))
        atom.pool.set(lv["pool"], AA.temp_color(t, cold=cold))
    step(3.2, heat, cam=C_CUT_HI, fov=40.0)

    def melt(u):
        lv["pool"] = 30.0 - 18.0 * window(u, 0.05, 0.9)                 # loose powder slumps into a denser pool
        atom.pool.set(lv["pool"], AA.temp_color(640 + 160 * u, cold=cold))
        atom.coil_glow(1.0)
    step(3.0, melt, hold=0.6)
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
    step(3.4, atomize, live=True, hold=0.0)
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
    step(1.4, lambda u: (atom.cut(1.0 - u), atom.gas(0.75 * (1.0 - u)), atom.flange_clamp(1.0 - window(u, 0.5, 1.0))),
         cam=C_CONT, fov=42.0)

    # ======================================================================================== 8. the powder leaves
    if mark("the container off the machine, across the aisle, onto the printer's bench"):
        return finish()
    cut(C_CARRY, 46.0)
    drive([SPOT], end_heading=0.0, reverse_first=True, speedup=2.4)
    cut(C_CONT, 42.0)
    grasp_h = atom.handle_grasp()
    J(grasp_h @ T((0, 0, -120)), 1.5, "at the container's lever", also=rb.grip_to(powdercan.OPEN))
    L(grasp_h, 0.7, "onto the lever")
    G(powdercan.GRIP, 0.3)
    CAN = atom.container_group
    rb.grasp(CAN)
    L(T((0, 0, -20)) @ grasp_h, 0.5, "container down off the valve")
    L(T((0, -235, -20)) @ grasp_h, 0.9, "container out to the front")
    _, off = rb.held
    seat_w = a1.local(cradle_local + (0, 0, AA.CRADLE_H * 0.0))
    yaw = a1.pose[2]
    target = T(seat_w) @ R((0, 0, 1), yaw) @ T(-powdercan.BASE_AT)       # the container's group frame on the cradle
    t_place = target @ np.linalg.inv(off)
    cut(C_CARRY, 46.0)
    L(T((0, 0, 400)) @ rb.tcp_world(), 0.9, "container up")
    J(T((0, 0, 150)) @ t_place, 1.6, "over the cradle")
    L(t_place, 0.8, "into the cradle")
    G(powdercan.OPEN, 0.3)
    rb.release(a1.cab)
    L(t_place @ T((0, 0, -110)), 0.6, "off the lever")
    Jq(robots.PARK, 1.2)
    # up the aisle to the open floor, turn there, and back across to the printer's bench, arm side to it
    drive([(LANE_X, SPOT[1])], end_heading=180.0, speedup=2.4)
    drive([HAND_STOP[:2]], end_heading=HAND_STOP[2], speedup=2.0, cam=C_HAND, fov=40.0)
    Tcan = sc.world(CAN) @ T(powdercan.BASE_AT)                           # the can's own frame (base centre), on the cradle
    g0 = powdercan.grasp(Tcan)
    J(g0 @ T((0, 0, -110)), 1.5, "at the lever, on the cradle", also=rb.grip_to(powdercan.OPEN))
    L(g0, 0.6, "onto the lever")
    G(powdercan.GRIP, 0.3)
    rb.grasp(CAN)
    _, off = rb.held
    L(T((0, 0, 260)) @ g0, 0.8, "can up off the cradle")
    t_set = powdercan.HANDOFF_AT @ T(-powdercan.BASE_AT) @ np.linalg.inv(off)
    J(T((0, 0, 140)) @ t_set, 1.6, "over the bench")
    L(t_set, 0.9, "onto the bench")
    G(powdercan.OPEN, 0.3)
    rb.release(room.group)
    L(t_set @ T((0, 0, -120)), 0.6, "off the lever")
    Jq(robots.PARK, 1.2)
    # back off into the open floor right of the bench, nose to the page-top wall, in line with the doorway
    drive([(A1_END[0], TURN_Y)], reverse_first=True, speedup=1.8)
    drive([A1_END[:2]], end_heading=A1_END[2], reverse_first=True, speedup=1.8, cam=C_END, fov=44.0, hold=1.2)
    mark("end")
    finish()


if __name__ == "__main__":
    main()
