"""Video 4, second half: one iteration of the cycle at the desktop LPBF printer.

    cd lpbf-videos; export PATH=/tmp/venv/bin:$PATH
    xvfb-run -a -s "-screen 0 1920x1080x24" python video4b_print.py          # -> out/clean/video4b_print.mp4
    VIZ3D_SIZE=640x360 VIZ3D_FPS=10 ...                                         # a draft
    python video4b_print.py audit                                               # the drives' floor clearances only
    ARM_AUDIT=1 python video4b_print.py         # the arms' collision audit, nothing rendered (collide.py's report)
    V4B_STOP=7 (stop after beat 7)  V4B_TRACE=1 (each move with its time)  V4B_DIAG=1 V4B_DIAG_POSES="x,y,z[,yaw];
    c x,y,z[,ax,ay]" (every IK branch at plate-finger poses in the printer, or on arm 2's cabinet, and what it hits)

Text-free. In the shared set's enclosure layout (lpbfvid/stage.py, lpbfvid/places.py): the printer stands on its
bench inside the atomizer enclosure, against the wall that faces the atomizer, and the charge station is inside too
(the multi-doser on a table by the page-right wall, the vacuum press and the cup rack between the rePowder and the
argon rack: lpbfvid.chargestation). It starts where video4a_powder.py ends: the rePowder's container stands on the
printer's bench at its free right-hand end (lpbfvid.powdercan.HANDOFF_AT), arm 1 waits arm-folded on the open floor
right of the bench (powdercan.A1_END) and arm 2 is on its charger outside (powdercan.A2_WAIT); the furnace's lid
is shut and latched and its top camera arm parked for loading (lpbfvid.furnace.Furnace dresses it, with the tong and
the pin's rest on arm 1's cabinet), a clean container is on the outlet, clamped and its valve open, and video 4a's
lift (ours, invented: drawn here from the same few lines) is home under it (dress_enclosure, dress_arm1). The full
container's valve is shut (its lever pulled down, PR 318's atom_container), as video 4a left it.

   1  arm 1 drives out through the strip doorway in the enclosure's page-right face to its charger (stage.PARK[0],
      where video 4a starts it); arm 2 leaves its charger, comes in through the same doorway and drives into the
      aisle to the printer
   2  arm 2 slides the guard door open and takes the printer's reservoir out on its dovetail
   3  the reservoir goes into a fill dock on the bench's front edge, at its free end; the container is turned
      valve-down onto the dock's funnel, the valve is opened and the powder runs across; container back, reservoir
      back in
   4  guard door shut, argon purge
   5  the print: dose, spread, laser, piston down; two layers at their own pace, then the build runs fast
   6  cool; guard door open; arm 2 pulls the chamber door down
   7  the piston lifts the plate; plate fingers on; the plate comes off its bayonet (four 15 degree turns, the
      fingers letting go and taking it again between them), out through the door, onto the rack on the MiR
   8  the brush (a plate blank with a bristle pad, taken by the same plate fingers from its well at the far end of
      the cabinet) sweeps the loose powder along the floor, lane by lane, into the overflow trough, which runs the
      floor's whole width (ours)
   9  a fresh plate goes in and is locked (four 15 degree turns); plate fingers off
  10  cover-slide drawer out and back; arm 2 shuts the chamber door by its handle; the overflow jar out by its fin,
      holding the run's swept powder, and a clean one in
  11  guard door shut; arm 2 drives back out through the page-right doorway to its charger; the room

The printer and its motions are digital-alloy-lab PR 266's (cad/lpbf_low.py); the plate fingers are that PR's own
(analysis/robot/eoat.py). The brush and the widened overflow trough are ours (lpbfvid/brush.py says why). What is
assumed or simplified is in NOTES below and printed at the end of a run.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lpbfvid import base, stage, robots, printer, powdercan, places, chargestation, brush     # noqa: E402
from lpbfvid.base import R, S, T                                 # noqa: E402

import pyvista as pv            # noqa: E402
import animate as A             # noqa: E402  (PR 318)
import props as P               # noqa: E402
import robot as RB              # noqa: E402
import ur_arm                   # noqa: E402

NAME = "video4b_print"
STOP_AFTER = int(os.environ.get("V4B_STOP", "99"))       # draft: stop after this beat
FPS = base.FPS
EDGE = stage.BENCH_FRONT_Y              # the front edge of the printer's bench (world y)
TOP = stage.BENCH["h"]                  # the bench's top, 857 mm

NOTES = [
    "Powder hand-off. Nothing in the repos designs how powder gets from the atomizer's container into the printer's "
    "reservoir (DAL PR 266 fills reservoirs by hand in a glovebox). Drawn here: a fill dock clamped to the front edge "
    "of the printer's bench at its free right-hand end, in front of the container, a copy of the printer's dovetail "
    "dock under a funnel; arm 2 turns the container valve-down onto the funnel and opens its valve. The dock, the "
    "funnel and the valve-down pour are assumptions.",
    "The container is carried by its valve lever, as video4a and PR 318 do (PR 318 notes the lever is not a lifting point).",
    "Arm 2 works the whole cycle from one stop in the enclosure's aisle, in front of the atomizer: 400 mm right of the "
    "printer's centre, as it stood at the island, and 949 mm in front of it (103 mm nearer than at the island, so its "
    "MiR clears the heat exchanger by 66 mm; 117 mm off the bench).",
    "The charge station is inside the enclosure (lpbfvid.places): the multi-doser's table by the page-right wall and "
    "the press table beside the rePowder leave one way into the aisle, between the bench's end and the doser's table. "
    "A unit parked at the multi-doser closes it (its outline comes within 667 mm of the bench there; a MiR250 with its "
    "Class D unit is 790 mm across), so arm 1 does not wait at the doser in this half: it goes out to its charger, "
    "where video 4a starts it, and arm 2 comes in after it. Both use the page-right doorway, one after the other; it "
    "is drawn without the frame post PR 441 puts in the opening (see lpbfvid/cb154.py).",
    "Least clearances on the floor (v3_plan's outlines: the MiR250 with its camera posts and Class D unit): arm 1 out "
    "70 mm (to arm 2's unit on its charger, as the two chargers stand), arm 2 in 70 mm (the bench's end and the doser's "
    "table are 69-71 mm off on the way), 66 mm at its stop (the heat exchanger), arm 2 home the same as in.",
    "Plates, jars and the tools ride on a rack on arm 2's cabinet top (DAL PR 266: tools on a stand on the MiR; where "
    "fresh and finished plates are kept is not documented).",
    "Order of work after the build: the finished plate out first, so nothing stands on the floor when it is brushed; "
    "then the brush, over the bayonet too, so the fresh plate goes onto a swept bayonet; then the drawer; then the "
    "chamber door, shut by arm 2 by its handle, since open it hangs over the overflow jar; then the jar, which by then "
    "holds the run's swept powder.",
    "The plate's bayonet is turned in four 15 degree steps, the fingers letting go and taking the plate again between "
    "them: in 30 degree steps the wrist reaches the guard door and the fingers the sides of the door opening.",
    "The brush is ours (lpbfvid/brush.py): a blank of the printer's own M50 build plate with a 12 mm pad of conductive "
    "carbon-fibre bristles under it, so the plate fingers take it by the plate's rim groove with no tool change. One "
    "pad per alloy, not washed (as PR 318's disposable brush heads). DAL PR 266's vacuum wand is not used: a vacuum "
    "shared between runs carries powder from one alloy to the next in its hose and filter, where it can't be seen. The "
    "brush sends the loose powder where the printer already sends its excess, the overflow jar, which is changed every "
    "run: a run's powder all ends up in that run's jar, and the pad that touched it is that alloy's.",
    "The brush waits pad-down in a well at the far end of arm 2's cabinet from the plates and is taken from beyond the "
    "cabinet's end, along the MiR's length (taken from the arm's side, like the plates, the gripper folds onto the arm "
    "that near its base). In the two back lanes it is turned about its pad as it goes (up to 35 degrees), so the plate "
    "fingers keep to the middle of the door opening; the pad sweeps the same lane. The pad can't reach the last "
    "8-15 mm of floor beside the parked blade and the recoater's ball nut: that strip is drawn swept too.",
    "The overflow trough is ours, a change to DAL PR 266's printer: the overflow slot, 114 mm long under the end of the "
    "recoater's stroke, runs the floor's whole usable width (180 mm, at the same x), and the funnel block under the "
    "floor is widened to match, into the same KF-40 port and jar. The recoater still pushes its excess into it.",
    "The swept powder is drawn going into the trough; the stream inside the floor and the jar's fill are not drawn.",
    "The overflow jar's KF-40 toggle clamp is not animated: DAL PR 266 lists opening it as not yet possible for the arm.",
    "The cover-slide drawer is pulled out and pushed back (the robot job PR 266 defines); exchanging the slide itself is not drawn.",
    "The printed part is a stand-in (a hub with six fins, 28 mm tall). Layer steps are drawn 0.5 mm so they can be seen.",
    "Chamber, lid, door and guard are drawn see-through during the build; the real ones are opaque aluminium.",
    "Argon is drawn as a faint tint.",
    "Seated parts the arms' collision audit leaves out (sc.soft, as PR 318 leaves out an O-ring drawn uncompressed): "
    "the build plate's bayonet spigot, which DAL PR 266 draws overlapping the heater block's socket by 6 mm, and the "
    "overflow jar's KF-40 flange, drawn overlapping its toggle clamp by 6 mm. The plates are drawn 0.4 mm under their "
    "25.25 mm radius, so that, turned on the bayonet, the plate's polygon stays off the module's bore.",
    "The chamber door's grasp turns with the door over its last 20 degrees (75 to 95): held square, the handle's bar "
    "would turn in the closed fingers until the door's panel came down onto the upper finger. At the open door the "
    "fingers open only to 19 mm on the bar: opened fully, the upper fingertip swings into the door's panel.",
    "The build plate's rim wiper (a split PTFE ring in the piston, DAL PR 266's part 028) is also left out of the "
    "audit, as it wipes the plate's rim by design.",
    "The page-right doorway's strips swing away from a unit going through, the way it travels, and no further than 40 "
    "degrees (drawn rigid, 2 m strips swung further would reach the bench). The strips, the loose powder, argon and "
    "the beam are left out of the arms' collision audit.",
]

# ---------------------------------------------------------------------------------------------- places (world, mm)
# where arm 2 works: in the aisle between the bench and the atomizer, its arm side (+y of the MiR) to the printer.
# Relative to the printer this is the island's spot (400 mm to the right of its centre) brought 103 mm nearer, so the
# MiR's corner clears the heat exchanger (station hx, x 1133..1733, y -1402..-797) by 66 mm; 117 mm off the bench.
DOCK2 = (stage.PRINTER_XY[0] + 400.0, -1760.0, 180.0)
A1_START = powdercan.A1_END             # where video4a leaves arm 1 (read here, video4a owns it)
A1_SPOT = tuple(stage.PARK[0])          # arm 1's charger outside the page-right wall, where video4a starts it
A2_START = powdercan.A2_WAIT            # arm 2 on its charger outside
# fill dock: the reservoir's base centre when docked, at the bench's free right-hand end (x 2600..2950), its front edge
BR = np.array([2760.0, EDGE + 70.0, TOP + 12.0])
# the page-right strip doorway (y -2865..-1890; its post left out, lpbfvid.cb154): a MiR250 with its Class D unit
# (0.79 m across) centred in it has 92 mm each side. Heading 180 the Class D unit rides on the +y side, heading 0 on
# the -y side, so the two directions are centred on different lines.
DOOR_E_Y = -2481.0                      # heading 180 (arm 2 in), centred
A1_EXIT_Y = -2274.0                     # heading 0 (arm 1 out), centred
A1_BACK = (3600.0, A1_EXIT_Y)           # arm 1 backs off its stop to here, then drives out east
# arm 2 in: west through the doorway to A2_IN_X, then diagonally up between the bench's end (x 2950, y -2169) and the
# doser's table (x 3515, y -1380) to A2_BEND, then west along the aisle (lpbfvid.places; searched with v3_plan's
# outlines, 2026-12-03: 70 mm on the way)
A2_IN_X = 3750.0
A2_BEND = (3050.0, -1750.0)
DOOR_E = (4267.0, -2377.5)              # the page-right doorway's centre
STRIP_CAP = 40.0                        # the most its strips swing (deg): rigid, 2 m long, they would reach the bench


def a1_legs():
    """Arm 1 from A1_START out to its charger: [(points, end heading, reverse the first leg), ...]. It backs down
    off its stop toward the page-right doorway, drives out east through it (its Class D unit on the -y side), and up
    the floor outside to the charger beside arm 2's."""
    return [([A1_BACK], None, True), ([(A1_SPOT[0], A1_EXIT_Y)], None, False), ([A1_SPOT[:2]], A1_SPOT[2], False)]


def a2_legs():
    """Arm 2 from its charger to DOCK2: backing out of the charger, west through the page-right doorway, diagonally
    up past the bench's end, then west along the aisle in front of the atomizer."""
    return [([(A2_START[0], DOOR_E_Y)], None, True), ([(A2_IN_X, DOOR_E_Y)], None, False), ([A2_BEND], None, False),
            ([DOCK2[:2]], DOCK2[2], False)]


def a2_home_legs():
    """Arm 2 from DOCK2 back to its charger: backing out of the aisle the way it came (it can't turn round between
    the bench and the heat exchanger) and on down to arm 1's line through the doorway (heading 0 the Class D unit is
    on the -y side), then forward out through the doorway and up into the charger."""
    return [([A2_BEND], None, True), ([A1_BACK], None, True), ([(A2_START[0], A1_EXIT_Y)], None, False),
            ([A2_START[:2]], A2_START[2], False)]


def print_audit():
    import v3_plan
    obs = v3_plan.obstacles()
    d1 = v3_plan.audit(A1_START, a1_legs(), obs, v3_plan.unit_box(tuple(A2_START)))
    d2 = v3_plan.audit(A2_START, a2_legs(), obs, v3_plan.unit_box(tuple(A1_SPOT)))
    d3 = v3_plan.audit(DOCK2, a2_home_legs(), obs, v3_plan.unit_box(tuple(A1_SPOT)))
    for nm, (d, what, pose, end) in (("arm 1 out", d1), ("arm 2 in", d2), ("arm 2 home", d3)):
        print(f"{nm:10s} least clearance {d:5.0f} mm to {what} at ({pose[0]:.0f}, {pose[1]:.0f}, {pose[2] % 360:.0f} deg); "
              f"ends at ({end[0]:.0f}, {end[1]:.0f}, {end[2] % 360:.0f} deg)", flush=True)
    pts, rects = v3_plan.footprint()
    print("arm 2 at DOCK2:", v3_plan.clearance(DOCK2, obs, pts, rects))
    return min(d1[0], d2[0], d3[0])


PART_H = 28.0
LAYER = 0.5

# rack on arm 2's cabinet top, MiR-local (x, y); plates come in along local -y, jars along local +x
SEAT_Z = P.AMR_TOP + 8.0
PLATE_SEATS = [(255.0, -75.0), (255.0, -165.0)]      # 0: fresh plate waiting, 1: empty, takes the finished plate
JAR_SEATS = [(115.0, -75.0), (115.0, -165.0)]        # 0: clean jar waiting, 1: empty, takes the used jar
BRUSH_SEAT = tuple(float(v) for v in os.environ.get("V4B_BRUSH_SEAT", "-250,100").split(","))  # the brush's well (ours)
BRUSH_Z = SEAT_Z + 21.0                               # the brush's top face there: its pad on the well's floor
CAPS_AT = (-250.0, -20.0)                             # where the plate fingers stand


def load_eoat():
    spec = importlib.util.spec_from_file_location("dal_eoat", base.DAL / "analysis" / "robot" / "eoat.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def box(x0, x1, y0, y1, z0, z1):
    return pv.Box(bounds=(x0, x1, y0, y1, z0, z1)).triangulate()


def cyl(r, z0, z1, cx=0.0, cy=0.0, res=40):
    return pv.Cylinder(center=(cx, cy, (z0 + z1) / 2), direction=(0, 0, 1), radius=r, height=z1 - z0, resolution=res).triangulate()


def ring(r0, r1, z0, z1, cx=0.0, cy=0.0, res=48):
    d = pv.Disc(center=(cx, cy, z0), inner=r0, outer=r1, normal=(0, 0, 1), c_res=res)
    return d.extrude((0, 0, z1 - z0), capping=True).triangulate()


def cone(r0, r1, z0, z1, cx=0.0, cy=0.0, res=48, t=1.6):
    """A thin conical shell from radius r0 at z0 to r1 at z1."""
    a = np.linspace(0, 2 * np.pi, res, endpoint=False)
    pts, faces = [], []
    for rr, zz in ((r0, z0), (r1, z1), (r1 + t, z1), (r0 + t, z0)):
        pts += [(cx + rr * math.cos(q), cy + rr * math.sin(q), zz) for q in a]
    n = res
    for k in range(4):
        b0, b1 = k * n, ((k + 1) % 4) * n
        for i in range(n):
            j = (i + 1) % n
            faces += [[3, b0 + i, b0 + j, b1 + j], [3, b0 + i, b1 + j, b1 + i]]
    return pv.PolyData(np.array(pts, float), np.array(faces).ravel())


def merge(ms):
    out = ms[0]
    for m in ms[1:]:
        out = out.merge(m, merge_points=False)
    return out.triangulate()


def main():
    sc = base.new_scene(NAME)
    stills = os.environ.get("V4B_STILLS")              # "12.5,40": only those video times, as PNGs in /tmp, no MP4
    if stills:
        from PIL import Image
        want = {int(round(float(t) * FPS)): t for t in stills.split(",")}

        def snap(n_=1):
            for k in range(sc.n, sc.n + n_):
                if k in want:
                    Image.fromarray(sc.render_base()).save(f"/tmp/v4b_still_{want[k]}.png")
                    print("still", want[k], flush=True)
            sc.n += n_
            return None
        sc.snap = snap
    try:                                   # the same set as video4a: PR 318's rePowder and multi-doser in the enclosure
        from lpbfvid import atomizer
        st = stage.build(sc, skip_stations=("atomizer", "doser"))
        dressed = True
    except Exception as e:                 # PR 441's simple atomizer and doser if PR 318's will not load
        print(f"video4b: the detailed enclosure set is not available ({e!r}); PR 441's own models instead", flush=True)
        st = stage.build(sc)
        dressed = False
    room, pr = st.room, st.printer
    sc.frame_hooks.append(room.hook())
    PF = pr.frame()
    data = printer.load()
    part_by = {p["name"]: p for p in data["parts"]}

    def part_mesh(sub):
        p = next(v for k, v in part_by.items() if sub in k)
        return base.poly(p["v"], p["f"]), base.rgb(p["color"])

    dressing = None
    if dressed:
        try:
            dressing = dress_enclosure(sc, room, atomizer)
        except Exception as e:
            print(f"video4b: enclosure dressing failed ({e!r})", flush=True)

    def pw(p):
        return (PF @ np.r_[np.asarray(p, float), 1.0])[:3]

    def tl(p, a=(0, 1, 0), spin=0.0):
        """World tool pose at printer-frame point p, approaching along printer-frame direction a."""
        return PF @ P.tcp_frame(p, a, spin)

    hints = sc.__dict__.setdefault("hints", {})

    # for the audit (collide): the strip curtains are vinyl and bend round what passes (drawn rigid, swung about their
    # tops); loose powder, the pour and the laser's light are not obstacles
    sc.soft = set(getattr(sc, "soft", ())) | {n for n in sc.actors if "/strip/" in n}

    # ------------------------------------------------------------------------------------------ the arms
    a1 = robots.MobileArm(sc, "arm1", A1_START)
    a2 = robots.MobileArm(sc, "arm2", DOCK2)             # at its work spot while the cabinet's rack is laid out
    if dressing:
        dress_arm1(sc, a1, *dressing)
    rb = a2.rb
    cab = a2.cab

    # ------------------------------------------------------------------------------------------ the container
    can = powdercan.add_can(sc, "can")
    sc.gmat["can"] = powdercan.HANDOFF_AT.copy()
    sc.alpha["can/powder"] = 0.0                       # PR 318's heap lies at the base; the pour is drawn below
    sc.group_of["can/handle"] = "can:lever"            # the valve lever turns on its stem
    sc.parent["can:lever"] = "can"
    sc.gmat["can:lever"] = powdercan.lever(1.0)        # shut (pulled down), as video4a leaves it
    sc.add("can/pour", cyl(57.0, 0.0, 1.0), (0.62, 0.63, 0.66), "can:pour", specular=0.05, ambient=0.3, shown=False)
    sc.parent["can:pour"] = "can"

    def can_level(h):
        """Powder lying against the valve end of the turned container, h mm deep."""
        sc.gmat["can:pour"] = T((0, 0, 200.0 - h)) @ S((1.0, 1.0, max(h, 0.01)))

    can_level(105.0)

    # ------------------------------------------------------------------------------------------ the fill dock
    bx, by, bz = BR
    alu, dark = (0.72, 0.74, 0.77), (0.20, 0.21, 0.23)
    dock = merge([box(bx - 40, bx + 40, EDGE - 45, EDGE + 8, TOP, TOP + 6), box(bx - 40, bx + 40, EDGE, EDGE + 8, TOP - 60, TOP + 6),
                  box(bx - 26, bx + 26, EDGE, by + 62, bz - 16, bz),
                  box(bx - 21, bx - 16.5, by - 56, by + 56, bz, bz + 6), box(bx + 16.5, bx + 21, by - 56, by + 56, bz, bz + 6)])
    sc.add("v4b/fill dock", dock, alu, "v4b:dock", specular=0.4)
    port = np.array([bx, by - 18.0, bz + 78.0])        # the reservoir's fill port (its lid, behind the pull tab)
    zc0, zc1 = port[2] + 15.0, port[2] + 55.0          # funnel cone, spout below it
    post = merge([box(bx + 68, bx + 80, port[1] - 6, port[1] + 6, bz - 16, zc1 + 2), box(bx + 26, bx + 80, port[1] - 6, port[1] + 6, bz - 16, bz - 4),
                  box(bx + 57, bx + 72, port[1] - 5, port[1] + 5, zc1 - 6, zc1 + 2)])
    sc.add("v4b/funnel post", post, dark, "v4b:dock", specular=0.3)
    sc.add("v4b/funnel collar", ring(56.0, 62.0, zc1 - 2.0, zc1 + 8.0, port[0], port[1]), alu, "v4b:dock", specular=0.4)
    fun = merge([cone(9.0, 56.0, zc0, zc1, port[0], port[1]), ring(7.4, 9.0, port[2] + 3.0, zc0, port[0], port[1])])
    sc.add("v4b/funnel", fun, (0.80, 0.90, 0.96), "v4b:dock", opacity=0.38, specular=0.6)
    sc.add("v4b/stream", cyl(5.0, bz + 30.0, zc1 - 4.0, port[0], port[1], res=16), (0.62, 0.63, 0.66), "v4b:dock", ambient=0.35, shown=False)

    # the reservoir's powder, drawn by its level (the model's own powder mesh, scaled about its floor)
    CART = "lpbf:process:fix:cartridge"
    for n in pr.names("Reservoir M powder"):
        sc.alpha[n] = 0.0
    rmesh, rcol = part_mesh("Reservoir M powder")
    rz0 = float(rmesh.bounds[4])
    sc.add("v4b/reservoir powder", rmesh, (0.62, 0.63, 0.66), "v4b:respowder", specular=0.05, ambient=0.3)
    sc.parent["v4b:respowder"] = CART

    def res_level(k):
        sc.gmat["v4b:respowder"] = S((1.0, 1.0, max(k, 0.02)), (0.0, 0.0, rz0))

    res_level(0.12)
    HOPPER = pr.names("Reservoir M (")

    # ------------------------------------------------------------------------------------------ plates and the part
    PISTON = "lpbf:process:mod:piston"
    for n in pr.names("Build plate M50"):
        sc.alpha[n] = 0.0
    plate_mesh, plate_col = part_mesh("Build plate M50")
    # the bayonet spigot under the plate (z -14..-10) as an actor of its own, soft for the audit (collide: sc.soft, as
    # PR 318 leaves out an O-ring drawn uncompressed): DAL PR 266 draws it seated in the heater block's socket, the
    # two overlapping there by collide.depth's 6 mm, so every frame the arm holds a seated plate read as a collision
    plate_body = plate_mesh.clip(normal=(0, 0, 1), origin=(0, 0, -10.25), invert=False).extract_surface().triangulate()
    plate_body.points[:, :2] *= 0.984                   # 0.4 mm under its 25.25 radius: turned on the bayonet, the plate's
                                                         # 48-gon grazed the module's bore by 0.3 mm
    plate_spig = plate_mesh.clip(normal=(0, 0, 1), origin=(0, 0, -10.25), invert=True).extract_surface().triangulate()
    for key in ("A", "B"):
        sc.add(f"v4b/plate{key}", plate_body.copy(), plate_col, f"v4b:plate{key}", specular=0.5)
        sc.add(f"v4b/plate{key} spigot", plate_spig.copy(), plate_col, f"v4b:plate{key}", specular=0.5)
        for nm in (f"v4b/plate{key}", f"v4b/plate{key} spigot"):
            hints[nm] = dict(metal=0.9, rough=0.38, emit=0.0, mat="al6061")
    sc.soft = set(getattr(sc, "soft", ())) | {"v4b/plateA spigot", "v4b/plateB spigot"}
    # the plate's rim wiper (DAL PR 266's 028, a split PTFE ring in the piston that wipes the plate's rim) touches the
    # plate by design: as the plate is lifted off it or set into it, the held plate read 3 mm into it (2026-12-05 audit)
    sc.soft |= {n for n in sc.actors if "Plate rim wiper" in n}
    sc.parent["v4b:plateA"] = PISTON
    sc.gmat["v4b:plateA"] = np.eye(4)
    Mcab = lambda p: T((p[0], p[1], SEAT_Z + 10.0))     # a plate's frame (its top face) on a rack seat   # noqa: E731
    sc.parent["v4b:plateB"] = cab
    sc.gmat["v4b:plateB"] = Mcab(PLATE_SEATS[0])
    fins = [cyl(4.6, 0.0, PART_H, res=24)]
    for k in range(6):
        fins.append(box(3.0, 19.0, -1.2, 1.2, 0.0, PART_H).rotate_z(60.0 * k, inplace=False))
    part = merge(fins)
    sc.add("v4b/part", part, (0.80, 0.81, 0.83), "v4b:part", specular=0.7, shown=False)
    hints["v4b/part"] = dict(metal=1.0, rough=0.45, emit=0.0, mat="alsi10mg")
    sc.parent["v4b:part"] = "v4b:plateA"

    def part_height(h):
        sc.gmat["v4b:part"] = S((1.0, 1.0, max(h, 0.01) / PART_H))
        sc.alpha["v4b/part"] = 1.0 if h > 0.2 else 0.0

    part_height(0.0)
    # loose powder in the build cylinder round the part, on the plate
    sc.add("v4b/bed column", cyl(25.2, 0.0, 1.0), (0.56, 0.57, 0.60), "v4b:column", specular=0.05, ambient=0.3, opacity=0.5, shown=False)
    sc.parent["v4b:column"] = "v4b:plateA"

    def column(h):
        sc.gmat["v4b:column"] = S((1.0, 1.0, max(h, 0.01)))
        sc.alpha["v4b/bed column"] = 1.0 if h > 0.2 else 0.0

    column(0.0)

    # ------------------------------------------------------------------------------------------ the bed, seen from above
    PROC = "lpbf:process"
    POW = (0.56, 0.57, 0.60)
    N_F = 44
    film0 = merge([box(-93.0, 112.0, -50.0, 50.0, 0.0, 0.35)])
    xs_f = np.linspace(-93.0, 112.0, N_F + 1)
    films = [None] + [film0.clip(normal=(1, 0, 0), origin=(x, 0, 0), invert=True).triangulate() for x in xs_f[1:]]
    empty = pv.PolyData(np.array([[0.0, 0.0, -400.0], [0.1, 0.0, -400.0], [0.0, 0.1, -400.0]]), np.array([3, 0, 1, 2]))
    sc.add("v4b/film", empty, POW, "v4b:film", specular=0.03, ambient=0.32, shown=False)
    sc.parent["v4b:film"] = PROC
    cover0 = cyl(25.2, 0.45, 0.6)
    xs_c = np.linspace(-25.3, 25.3, 13)
    covers = [None] + [cover0.clip(normal=(1, 0, 0), origin=(x, 0, 0), invert=True).triangulate() for x in xs_c[1:]]
    sc.add("v4b/cover", empty, POW, "v4b:film", specular=0.03, ambient=0.32, shown=False)
    ridge = box(-3.0, 3.0, -48.0, 48.0, 0.0, 3.2)
    sc.add("v4b/ridge", ridge, POW, "v4b:ridge", specular=0.03, ambient=0.32, shown=False)
    sc.parent["v4b:ridge"] = PROC
    # the melted cross-section of the current layer, revealed row by row
    flat = [cyl(4.6, 0.36, 0.44, res=24)] + [box(3.0, 19.0, -1.2, 1.2, 0.36, 0.44).rotate_z(60.0 * k, inplace=False) for k in range(6)]
    flat = merge(flat)
    N_S = 26
    ys = np.linspace(-19.5, 19.5, N_S + 1)
    melts = [None] + [flat.clip(normal=(0, 1, 0), origin=(0, y, 0), invert=True).triangulate() for y in ys[1:]]
    HOT, METAL = (1.0, 0.62, 0.18), (0.80, 0.81, 0.83)
    sc.add("v4b/melt", empty, HOT, "v4b:film", specular=0.5, ambient=0.9, shown=False)
    hints["v4b/melt"] = dict(metal=0.6, rough=0.4, emit=2.0, mat="melt")
    # the laser: beam from the window down to the spot, the spot, a short glowing trail
    sc.add("v4b/beam", cyl(0.55, 0.0, 1.0, res=10), (1.0, 0.35, 0.25), "v4b:beam", ambient=1.0, diffuse=0.0, specular=0.0, opacity=0.75, shown=False)
    hints["v4b/beam"] = dict(metal=0.0, rough=0.5, emit=12.0, mat="laser")
    sc.parent["v4b:beam"] = PROC
    sc.add("v4b/spot", pv.Sphere(radius=1.7, theta_resolution=12, phi_resolution=10).triangulate(), (1.0, 0.97, 0.80), "v4b:spot", ambient=1.0, diffuse=0.0,
           specular=0.0, shown=False)
    hints["v4b/spot"] = dict(metal=0.0, rough=0.5, emit=40.0, mat="laser spot")
    sc.parent["v4b:spot"] = PROC
    Z_WIN = 146.0

    def laser(x, y, on=True):
        a = 1.0 if on else 0.0
        sc.alpha["v4b/beam"] = a
        sc.alpha["v4b/spot"] = a
        if on:
            top, bot = np.array([0.0, 0.0, Z_WIN]), np.array([x, y, 0.5])
            d = bot - top
            L = float(np.linalg.norm(d))
            zax = d / L
            xax = np.cross([0.0, 1.0, 0.0], zax)
            xax /= np.linalg.norm(xax)
            yax = np.cross(zax, xax)
            M4 = np.eye(4)
            M4[:3, 0], M4[:3, 1], M4[:3, 2], M4[:3, 3] = xax, yax, zax * L, top
            sc.gmat["v4b:beam"] = M4
            sc.gmat["v4b:spot"] = T((x, y, 0.6))

    def scan_xy(f):
        """The spot's place at fraction f of a layer's hatch: rows along x, stepping in y."""
        row = min(int(f * N_S), N_S - 1)
        g = f * N_S - row
        y = ys[row] + (ys[row + 1] - ys[row]) * 0.5
        half = math.sqrt(max(19.5 ** 2 - y * y, 1.0))
        x = (-half + 2 * half * g) * (1 if row % 2 == 0 else -1)
        return x, y, row

    # the argon tint and the mound of loose powder the lifted plate sheds
    sc.add("v4b/argon", box(-139.0, 139.0, -94.0, 94.0, 1.0, 119.0), (0.55, 0.70, 1.0), "v4b:argon", opacity=0.16, specular=0.0, ambient=0.6, shown=False)
    sc.parent["v4b:argon"] = PROC

    def mound_mesh():
        n_r, n_a = 14, 72
        rr = np.linspace(25.4, 78.0, n_r)
        hh = 15.0 * np.clip(1.0 - (rr - 25.4) / 52.6, 0.0, 1.0) ** 1.2 + 0.35
        aa = np.linspace(0, 2 * np.pi, n_a, endpoint=False)
        pts = np.array([(r * math.cos(a), r * math.sin(a), h) for r, h in zip(rr, hh) for a in aa])
        faces = []
        for i in range(n_r - 1):
            for j in range(n_a):
                k = (j + 1) % n_a
                faces += [[3, i * n_a + j, (i + 1) * n_a + j, (i + 1) * n_a + k], [3, i * n_a + j, (i + 1) * n_a + k, i * n_a + k]]
        return pv.PolyData(pts, np.array(faces).ravel())

    loose = merge([mound_mesh(), film0.translate((0, 0, 0.05), inplace=False)])
    # the brush's four lanes across the floor (printer frame): (the pad's centre y, the band of powder it takes, the
    # pad's start x). Each lane is swept along +x into the trough (x 88..113). The two middle lanes start where the
    # plate fingers' left lip clears the parked recoater blade's holder (x -97); the back one where it clears the
    # recoater's ball nut (x -74, y 57..87); the pad covers y yc -23.5..yc +23.5, the mound reaches y 78.
    LANES = [(-70.0, (-94.0, -46.5), -62.0), (-23.0, (-46.5, 0.0), -62.0), (23.0, (0.0, 45.0), -55.0),
             (58.0, (45.0, 91.0), -45.0)]
    X_END = 92.0                                          # the pad's centre at the end of a stroke: over the trough

    def lane_yaw(x, yc):
        """The back lanes: the tool turned about the pad's axis so the fingers pass through the middle of the door
        opening (x -93..93, y -111), whose sides they would meet otherwise (V4B_DIAG). The pad is round, so its
        stroke is the same."""
        return 0.0 if yc < 0.0 else -math.degrees(math.atan2(x, yc + 111.0))
    N_B = 44
    xs_b = np.linspace(-95.0, 125.0, N_B + 1)
    swept = {}
    for k, (yc, (y0, y1), xs0) in enumerate(LANES):
        m = loose.clip_box((-200.0, 200.0, y0, y1, -1.0, 40.0), invert=False).extract_surface().triangulate()
        lst = [m]
        for x in xs_b[1:]:
            c = m.clip(normal=(1, 0, 0), origin=(x, 0, 0), invert=False)
            lst.append(c.triangulate() if c.n_cells else empty)
        swept[k] = lst
        sc.add(f"v4b/loose {k}", m, POW, "v4b:loose", specular=0.03, ambient=0.32, shown=False)
    sc.parent["v4b:loose"] = PROC
    # the powder the pad pushes ahead of it: a low ridge across the lane, growing as it goes, tipped into the trough
    sc.add("v4b/wave", box(0.0, 1.0, 0.0, 1.0, 0.0, 1.0), POW, "v4b:wave", specular=0.03, ambient=0.32, shown=False)
    sc.parent["v4b:wave"] = PROC

    def loose_show(a):
        for k in range(len(LANES)):
            sc.alpha[f"v4b/loose {k}"] = a

    def loose_scale(f):
        sc.gmat["v4b:loose"] = S((1.0, 1.0, max(f, 0.02)))

    def brushed(k, x_lead):
        i = int(np.clip(np.searchsorted(xs_b, x_lead) - 1, 0, N_B))
        sc.set_mesh(f"v4b/loose {k}", swept[k][i])

    def wave(x_lead, y0, y1, x_from):
        """The ridge ahead of the pad's leading edge x_lead, for a stroke that began with it at x_from."""
        tx0, tx1 = brush.TROUGH_X
        grow = min(1.0, max(0.0, (x_lead - x_from) / max(tx0 - x_from, 1.0)))
        fall = min(1.0, max(0.0, (x_lead - tx0) / (tx1 - tx0)))
        h = (0.6 + 3.4 * grow) * (1.0 - fall)
        sc.alpha["v4b/wave"] = 1.0 if h > 0.15 else 0.0
        sc.gmat["v4b:wave"] = T((x_lead, y0 + 2.0, 0.0)) @ S((5.0, (y1 - y0) - 4.0, max(h, 0.05)))

    sc.fluids = set(getattr(sc, "fluids", ())) | {f"v4b/loose {k}" for k in range(len(LANES))} | {
        "v4b/wave", "v4b/film", "v4b/cover", "v4b/ridge", "v4b/bed column", "v4b/reservoir powder", "v4b/stream",
        "can/pour", "v4b/beam", "v4b/spot", "v4b/argon"}

    # ------------------------------------------------------------------------------------------ overflow jars
    for n in pr.names("Overflow jar (KF-40", "Overflow jar grip fin"):
        sc.alpha[n] = 0.0
    jar_mesh, jar_col = part_mesh("Overflow jar (KF-40")
    fin_mesh, fin_col = part_mesh("Overflow jar grip fin")
    JAR0 = np.array([94.0, -46.0, -129.0])              # the cup's base centre, printer frame
    # the jar's KF-40 flange (its top 11 mm) as an actor of its own, soft for the audit like the plates' spigots: DAL PR
    # 266 draws it seated in the toggle clamp, the two overlapping by collide.depth's 6 mm where it hangs
    jar_body = jar_mesh.clip(normal=(0, 0, 1), origin=(0, 0, -93.0), invert=True).extract_surface().triangulate()
    jar_flange = jar_mesh.clip(normal=(0, 0, 1), origin=(0, 0, -93.0), invert=False).extract_surface().triangulate()
    for key in ("A", "B"):
        sc.add(f"v4b/jar{key}", jar_body.copy(), jar_col, f"v4b:jar{key}", specular=0.5)
        sc.add(f"v4b/jar{key} flange", jar_flange.copy(), jar_col, f"v4b:jar{key}", specular=0.5)
        sc.add(f"v4b/jar{key} fin", fin_mesh.copy(), fin_col, f"v4b:jar{key}", specular=0.3)
    sc.soft = set(getattr(sc, "soft", ())) | {"v4b/jarA flange", "v4b/jarB flange"}
    sc.parent["v4b:jarA"] = PROC
    sc.gmat["v4b:jarA"] = np.eye(4)
    # a jar on a rack seat: turned so its fin points to MiR-local -x (the arm comes in along +x)
    jar_seat = lambda s: T((s[0], s[1], SEAT_Z)) @ R((0, 0, 1), -90.0) @ T(-JAR0)    # noqa: E731
    sc.parent["v4b:jarB"] = cab
    sc.gmat["v4b:jarB"] = jar_seat(JAR_SEATS[0])

    # ------------------------------------------------------------------------------------------ the rack on arm 2
    bxs, bys = BRUSH_SEAT
    rack = [box(205, 305, -215, 50, P.AMR_TOP - 20, SEAT_Z - 4),
            box(bxs - 40, bxs + 40, bys - 40, bys + 40, P.AMR_TOP - 20, SEAT_Z - 4)]   # and under the brush's well
    pp = np.asarray(plate_mesh.points)
    r_spigot = float(np.hypot(pp[pp[:, 2] < -10.5, 0], pp[pp[:, 2] < -10.5, 1]).max())     # under the plate's underside
    for s in PLATE_SEATS:
        rack.append(ring(26.5, 31.0, SEAT_Z - 4, SEAT_Z + 3, s[0], s[1]))
        rack.append(ring(r_spigot + 1.0, 26.5, SEAT_Z - 4, SEAT_Z, s[0], s[1]))    # the plate's underside rests on it
    rack.append(box(70, 160, -215, -25, P.AMR_TOP, SEAT_Z - 4))
    for s in JAR_SEATS:
        rack.append(ring(33.5, 38.0, SEAT_Z - 4, SEAT_Z + 3.5, s[0], s[1]))       # under the fin's tab (+4)
    sc.add("v4b/rack", merge(rack), dark, "v4b:rack", specular=0.3)
    sc.parent["v4b:rack"] = cab

    # ------------------------------------------------------------------------------------------ DAL PR 266's tools
    eoat = load_eoat()
    spec = eoat.plate_finger_spec()
    capc = base.rgb(spec["color"])
    for tip, (v, f) in spec["meshes"].items():
        sc.add(f"v4b/cap {tip}", base.poly(v, f), capc, f"{rb.prefix}_gr_{tip}", specular=0.4, shown=False)      # on the fingertips
        sc.add(f"v4b/cap parked {tip}", base.poly(v, f), capc, f"v4b:capstand:{tip}", specular=0.4)
        sc.parent[f"v4b:capstand:{tip}"] = cab
    OFF = T((0.0, -float(spec["grasp_y"]), -(float(spec["grasp_z"]) - eoat.PAD_Z)))      # the lips' centre -> the pads' centre, tool frame
    def cab_pt(p):
        """A MiR-local point -> world, for where arm 2 stands when it is called."""
        return (sc.world(a2.name) @ np.r_[np.asarray(p, float), 1.0])[:3]

    def cab_dir(d):
        return sc.world(a2.name)[:3, :3] @ np.asarray(d, float)

    # ------------------------------------------------------------------------------------------ the brush (ours)
    # A blank of the printer's own M50 build plate with a bristle pad under it (lpbfvid/brush.py): the plate fingers
    # take it by the plate's rim groove. It waits pad-down in a well on the rack, beside the plates.
    sc.add("v4b/brush plate", plate_mesh.copy(), plate_col, "v4b:brush", specular=0.5)
    hints["v4b/brush plate"] = dict(metal=0.9, rough=0.38, emit=0.0, mat="al6061")
    for k, (m, col) in brush.puck_meshes().items():
        sc.add(f"v4b/brush {k}", m, col, "v4b:brush", specular=0.1 if k == "bristles" else 0.3)
        hints[f"v4b/brush {k}"] = dict(metal=0.0, rough=0.9 if k == "bristles" else 0.5, emit=0.0,
                                       mat="carbon bristles" if k == "bristles" else "ferrule")
    sc.soft = set(getattr(sc, "soft", ())) | {"v4b/brush bristles"}       # bristles bend: the audit leaves them out
    sc.parent["v4b:brush"] = cab
    sc.gmat["v4b:brush"] = T((BRUSH_SEAT[0], BRUSH_SEAT[1], BRUSH_Z))
    tips = BRUSH_Z + brush.PLATE_UNDER - brush.PAD_H                      # the pad's tips on the well's floor
    well = brush.seat_mesh(tips, BRUSH_Z + brush.PLATE_UNDER - 2.0).translate((BRUSH_SEAT[0], BRUSH_SEAT[1], 0.0),
                                                                              inplace=False)
    sc.add("v4b/brush well", well, dark, "v4b:rack", specular=0.3)
    # the overflow trough (ours): the slot across the floor's whole width, and the funnel block under it widened
    for n in pr.names("Overflow funnel block"):
        sc.alpha[n] = 0.0
        sc.base_alpha[n] = 0.0
    for k, (m, col) in brush.trough_meshes().items():
        sc.add(f"v4b/trough {k}", m, col, PROC, specular=0.05 if k == "opening" else 0.5)
        hints[f"v4b/trough {k}"] = dict(metal=0.0 if k == "opening" else 0.9, rough=0.9 if k == "opening" else 0.35,
                                        emit=0.0, mat="trough opening" if k == "opening" else "316L")

    def camtest(var):
        """V4B_CAMTEST0 / V4B_CAMTEST="name:ex,ey,ez:tx,ty,tz:fov;...": stills from extra cameras (drafting only)."""
        spec = os.environ.get(var)
        if not spec:
            return
        from PIL import Image
        keep = ([tuple(v) for v in sc.cam], sc.view_angle)
        for item in spec.split(";"):
            nm, e, t, fv = item.split(":")
            sc.cam = [tuple(float(v) for v in e.split(",")), tuple(float(v) for v in t.split(",")), (0, 0, 1)]
            sc.view_angle = float(fv)
            room.cutaway()
            Image.fromarray(sc.render_base()).save(f"/tmp/v4b_cam_{nm}.png")
        sc.cam, sc.view_angle = keep

    # ------------------------------------------------------------------------------------------ helpers
    beat = {"n": 0}
    marks = []
    warned = {}
    PLAN = os.environ.get("V4B_PLAN", "1") != "0"
    clock = {"t": 0.0, "tasks": []}

    def tick(sc_):
        clock["t"] += 1.0 / FPS
        for t0, dur, fn in clock["tasks"]:
            u = (clock["t"] - t0) / dur
            if 0.0 <= u <= 1.0 + 1.5 / (FPS * dur):
                fn(min(u, 1.0))

    sc.frame_hooks.append(tick)

    def background(fn, dur, delay=0.0):
        clock["tasks"].append((clock["t"] + delay, dur, fn))

    def mark(label):
        beat["n"] += 1
        marks.append((beat["n"], label, sc.n / FPS))
        print(f"beat {beat['n']}: {label} at {sc.n / FPS:.1f} s", flush=True)
        return beat["n"] > STOP_AFTER

    def step(secs, up=None, hold=0.0, cam=None, fov=None):
        base.step(sc, secs, up, hold=0.0, cam=cam, fov=fov)
        if hold > 0:
            base.step(sc, hold, None)

    def check(Tw, what):
        err = float(np.linalg.norm(rb.tcp_world()[:3, 3] - Tw[:3, 3]))
        if err > 3.0:
            print(f"  !! {what}: the tool is {err:.0f} mm from its target (out of reach?)", flush=True)

    TRACE = bool(os.environ.get("V4B_TRACE"))

    def tr(what):
        if TRACE:
            print(f"  @{sc.n / FPS:7.2f} {what}", flush=True)

    def J(Tw, secs, what="", also=None, cam=None, fov=None, plan=True, hold=0.0):
        tr(f"J {what}")
        try:
            up = rb.joint_to(Tw=Tw, check=plan and PLAN)
        except Exception as e:
            print(f"  !! {what}: {str(e)[:110]}; skipped", flush=True)
            up = None
        step(secs, base.both(up, also), cam=cam, fov=fov, hold=hold)
        check(Tw, what or "joint move")

    # IK branches found with V4B_DIAG: into the chamber, the shoulder turned to the printer and the elbow under the
    # forearm, which keeps the upper arm and forearm off the bench's top (the arm's base is 57 mm below it); at the rack
    # on the cabinet, the same shoulder with the elbow folded
    Q_IN = np.radians([-290.0, -104.0, -112.0, -145.0, 250.0, 180.0])
    Q_RACK = np.radians([-298.0, -112.0, -153.0, -95.0, 62.0, 180.0])
    Q_BRUSH = np.radians([-162.0, -124.0, -117.0, -119.0, -252.0, 180.0])     # at the brush's well, from the cabinet's end

    def branch_free(Tws):
        """The IK branch (collide.ik_all at Tws[0]) whose solutions there and at Tws[1:] (each solved from the one
        before, as L goes) leave the arm's links clear of everything and of each other, nearest the arm's joints now;
        None if there is none. The gripper and what it holds are left out: where they are is the tool pose's, not the
        branch's."""
        import collide
        chk = rb.checker()
        world = chk.snapshot()
        Tb0 = np.linalg.inv(sc.world(rb.root)) @ Tws[0]

        def bad(q):
            return [h for h in chk.collisions(q, rb.close, world) if h[0] in ("arm", "self")]
        best = None
        for q0 in collide.ik_all(rb.model, Tb0, rb.q):
            q = np.array(q0, float)
            for j in (0, 3, 4, 5):
                q[j] += 2.0 * np.pi * round((rb.q[j] - q[j]) / (2.0 * np.pi))
            if bad(q):
                continue
            n_bad, qs = 0, q
            for Tw in Tws[1:]:
                try:
                    qs = rb.solve(Tw, qs)
                except Exception:
                    n_bad += 10
                    break
                n_bad += len(bad(qs))
            key = (n_bad, float(np.abs(q - rb.q).sum()))
            if best is None or key < best[0]:
                best = (key, q)
        if best is not None and best[0][0]:
            print(f"  .. branch with {best[0][0]} contact(s) at the moves after, the fewest", flush=True)
        return None if best is None else best[1]

    def JA(Tws, secs, what="", also=None, cam=None, fov=None, hold=0.0):
        """A joint move to Tws[0] in the branch branch_free picks (J's nearest branch if none is free), planned round
        anything in the way."""
        tr(f"JA {what}")
        q = None
        try:
            q = branch_free(list(Tws))
        except Exception as e:
            print(f"  !! {what}: branch search failed ({str(e)[:90]})", flush=True)
        if q is None:
            print(f"  !! {what}: no branch free of contact; J's nearest", flush=True)
            return J(Tws[0], secs, what, also=also, cam=cam, fov=fov, hold=hold)
        try:
            up = rb.joint_to(q1=q, check=PLAN)
        except Exception as e:
            print(f"  !! {what}: {str(e)[:110]}; skipped", flush=True)
            up = None
        step(secs, base.both(up, also), cam=cam, fov=fov, hold=hold)
        check(Tws[0], what)

    def JS(Tw, seed, secs, what="", also=None, cam=None, fov=None, hold=0.0):
        """A joint move to the IK solution of Tw in seed's branch, planned round anything in the way; the base and
        wrist joints wound by whole turns toward where they are."""
        tr(f"JS {what}")
        try:
            q = rb.solve(Tw, seed)
            for j in (0, 3, 4, 5):
                q[j] += 2.0 * np.pi * round((rb.q[j] - q[j]) / (2.0 * np.pi))
            up = rb.joint_to(q1=q, check=PLAN)
        except Exception as e:
            print(f"  !! {what}: {str(e)[:110]}; skipped", flush=True)
            up = None
        step(secs, base.both(up, also), cam=cam, fov=fov, hold=hold)
        check(Tw, what or "joint move")

    def Jq(q, secs, also=None, cam=None, fov=None, plan=True, hold=0.0):
        tr("Jq")
        step(secs, base.both(rb.joint_to(q1=np.asarray(q, float), check=plan), also), cam=cam, fov=fov, hold=hold)

    def L(Tw, secs, what="", also=None, cam=None, fov=None, hold=0.0):
        tr(f"L {what}")
        try:
            up = rb.line_to(Tw)
        except Exception as e:
            print(f"  !! {what}: {str(e)[:110]}; a joint move instead", flush=True)
            try:
                up = rb.joint_to(Tw=Tw, check=False)
            except Exception as e2:
                print(f"  !! {what}: {str(e2)[:110]}; skipped", flush=True)
                up = None
        step(secs, base.both(up, also), cam=cam, fov=fov, hold=hold)
        check(Tw, what or "line move")

    def G(c, secs=0.3):
        step(secs, rb.grip_to(c))

    def follow(pose_of, secs, also=None, cam=None, fov=None):
        """Move the tool along pose_of(u) (a world tool pose for u 0..1), IK solved each frame from the last."""
        tr("follow")
        def up(u):
            try:
                rb.set(rb.solve(pose_of(u), rb.q))
            except Exception as e:
                if not warned.get(id(pose_of)):
                    warned[id(pose_of)] = True
                    print(f"  !! follow: {str(e)[:110]}", flush=True)
        step(secs, base.both(up, also), cam=cam, fov=fov)

    def fade(names, a1_, a0=None):
        start = {}

        def up(u):
            if not start:
                start.update({n: (sc.alpha[n] if a0 is None else a0) for n in names})
            for n in names:
                sc.alpha[n] = start[n] + (a1_ - start[n]) * u
        return up

    def cam_at(eye, at):
        return [tuple(map(float, eye)), tuple(map(float, at)), (0, 0, 1)]

    def cut(cam, fov):
        """A camera cut: the view jumps, nothing moves between the two."""
        sc.cam, sc.view_angle = [tuple(v) for v in cam], float(fov)

    def cam_p(eye, at):
        """A camera given in the printer's frame."""
        return cam_at(pw(eye), pw(at))

    GRIP_BAR = ur_arm.close_for(12.3)
    GRIP_FIN = ur_arm.close_for(8.3)
    OPEN = 0.25
    PLATE_OPEN, PLATE_GRIP = ur_arm.close_for(66.0), ur_arm.close_for(55.6)
    PARK = robots.PARK

    # where the plate fingers stand: on the fingertips' own frames in a tool-down pose over CAPS_AT
    def cap_pose():
        return A.down(cab_pt((CAPS_AT[0], CAPS_AT[1], P.AMR_TOP + 150.0)), 0.0)

    def place_cap_stand():
        q = rb.solve(cap_pose(), PARK)
        fk = ur_arm.fk(rb.model, q)
        gfk = ur_arm.gripper_fk(PLATE_OPEN)
        Wr, Wc = sc.world(rb.root), sc.world(cab)
        for tip in spec["meshes"]:
            sc.gmat[f"v4b:capstand:{tip}"] = np.linalg.inv(Wc) @ Wr @ fk["tool0"] @ gfk[tip]

    place_cap_stand()
    stand = merge([box(CAPS_AT[0] - 45, CAPS_AT[0] + 45, CAPS_AT[1] - 30, CAPS_AT[1] + 62, P.AMR_TOP - 20, P.AMR_TOP + 11)])
    sc.add("v4b/cap stand", stand, dark, "v4b:rack", specular=0.3)

    def caps(on):
        for tip in spec["meshes"]:
            sc.alpha[f"v4b/cap {tip}"] = 1.0 if on else 0.0
            sc.alpha[f"v4b/cap parked {tip}"] = 0.0 if on else 1.0

    # see-through printer parts for the build
    SHELL = pr.names("Process chamber body", "Chamber lid", "Chamber door", "Door O-ring", "Lid O-ring", "Laser guard panels", "Sliding guard door",
                     "OD 7+ viewing window", "Guard frame", "Guard door rail", "Guard-door handle", "Draw latch", "Draw-latch", "Door handle",
                     "Door hinge", "Hinge pins", "Door drive", "AprilTag", "Guard-locking", "Guard-position", "E-stop", "Optics bridge posts",
                     "Lift-out wall liner", "Liner pull tab", "Vacuum isolation valve", "Vacuum line", "Pirani", "O2 sample line",
                     "Cover-slide drawer", "Cover slide", "Drawer", "Camera viewport", "Camera adapter", "Camera window", "Layer camera",
                     "Pressure transducer", "Overpressure relief", "Gas knife", "Layer-light")
    BELOW = pr.names("Chamber floor plate", "Floor O-ring", "Build module M50", "Spigot O-ring", "Module M50", "Rod O-rings", "Zero-point", "Chamber legs",
                     "Cross-flow outlet", "Outlet plenum", "Overflow", "Base plate, process", "Module-present", "Z ", "Pot magnet", "Gas-loop",
                     "Leveling mounts, process", "Bore seal", "Plate rim wiper")
    base_a = {n: sc.alpha[n] for n in SHELL + BELOW}

    # ------------------------------------------------------------------------------------------ cameras
    # (world mm; the printer stands on its bench against the enclosure's page-bottom wall, centre x 1600, its front
    # to +y; arm 2 works from DOCK2 in the aisle; the fill dock and the container are on the bench's right-hand end)
    C_WIDE = cam_at((7500, -6900, 5400), (3300, -2800, 600))          # high, from the room's south-east: both doorways
    C_WIDE2 = cam_at((7000, -6200, 4900), (3600, -2300, 600))         # the same, nearer: the doorway and both chargers
    C_IN2 = cam_at((3000, -1200, 2300), (3900, -2350, 700))           # inside, over the press table: the doorway, the bend
    C_FRONT = cam_at((950, -1200, 2250), (1900, -2350, 1050))         # arm 2 at the printer, from the left (its mast out of view)
    C_GUARD = cam_at((1150, -1300, 1800), (1700, -2400, 1200))        # the guard door, from the left, over the hx
    C_FILL = cam_at((3450, -1550, 1300), (2740, -2180, 1020))         # the fill dock, low, from the open floor
    C_FILL2 = cam_at((3300, -1750, 1400), (2760, -2150, 1000))
    C_CAN = cam_at((3650, -1850, 1800), (2700, -2650, 1100))          # the container at the back of the bench's end
    C_IN = cam_p((265, -470, 300), (-5, 0, 22))
    C_TOP = cam_p((150, -235, 250), (-5, 5, 8))
    C_XRAY = cam_p((330, -560, 62), (0, 0, -8))
    C_DOOR = cam_p((430, -640, 330), (20, -150, 30))
    C_SWAP = cam_p((300, -520, 300), (0, -60, 25))
    # the bayonet turns: higher and further left than C_SWAP, over the arm's wrist (from C_SWAP the wrist filled the
    # frame for three seconds), looking down through the shell, which turns see-through as it does for the build
    C_BAYO = cam_p((160, -380, 300), (0, -30, 8))
    C_BRUSH = cam_p((160, -380, 300), (10, 0, 5))                    # the brush's strokes, the whole floor in view
    C_RACK = cam_at((877, -1046, 1900), (1827, -2046, 1050))          # arm 2's cabinet rack, from the left
    C_TOOLS = cam_at((2850, -1450, 1100), (2260, -1850, 860))          # the brush's well, at the cabinet's far end
    C_AISLE = cam_at((1250, -1100, 2250), (2600, -1850, 750))          # the aisle from over the heat exchanger
    C_JAR = cam_p((430, -620, 60), (80, -120, -50))
    C_END = cam_at((7900, -6300, 5600), (3200, -2200, 500))           # the room: the enclosure, both arms on their chargers

    if os.environ.get("V4B_DIAG"):                      # drafting: every IK branch at the floor-level poses
        _diag(sc, rb, a2, pr, PF, OFF, caps, PLATE_OPEN, PLATE_GRIP)
        return None

    # ============================================================================================ 1
    sc.cam = C_WIDE
    sc.view_angle = 40.0
    a2.set(A2_START)                                     # on its charger outside, arm folded
    camtest("V4B_CAMTEST0")
    if mark("arm 1 out to its charger; arm 2 in to the printer"):
        return finish(sc, marks)

    def legs_track(arm, legs, on_move=None):
        """[(update, secs), ...] to drive `legs` one after another; the unit is left where it starts."""
        start, out = arm.pose, []
        for pts, eh, rev in legs:
            up, secs = arm.route(pts, end_heading=eh, reverse_first=rev, on_move=on_move)
            up(1.0)
            out.append((up, secs))
        arm.set(start)
        return out

    def queue(track, delay, speedup):
        t = delay
        for up, secs in track:
            background(lambda u, up=up: up(base.ease(u)), secs / speedup, delay=t)
            t += secs / speedup
        return t

    outbound = {a1.name: True, a2.name: False}           # which way each unit goes through the doorway

    def strips(sc_):
        """Both units use the page-right strip doorway: the curtain parts round whichever is nearer it, swung the way
        that unit is going (cb154 swings the strips away from the side of the doorway a unit is on, so a unit going
        out is given as if it were still inside), and by no more than STRIP_CAP, so that the strips, which are drawn
        rigid, don't reach the printer's bench 1.3 m in (they are soft for the audit: vinyl, they bend)."""
        arm = min((a1, a2), key=lambda m: math.hypot(m.pose[0] - DOOR_E[0], m.pose[1] - DOOR_E[1]))
        x, y = arm.pose[:2]
        d = abs(x - DOOR_E[0])
        room.push_strips(1, (DOOR_E[0] - d if outbound[arm.name] else DOOR_E[0] + d, y))
        for st_ in room.strips.get(1, []):
            M4 = sc.gmat[st_["group"]]
            if st_["along_x"]:
                axis, th = (1, 0, 0), math.degrees(math.atan2(M4[2, 1], M4[1, 1]))
            else:
                axis, th = (0, 1, 0), math.degrees(math.atan2(M4[0, 2], M4[0, 0]))
            if abs(th) > STRIP_CAP:
                sc.gmat[st_["group"]] = R(axis, math.copysign(STRIP_CAP, th), tuple(st_["top"]))

    tr1 = legs_track(a1, a1_legs())
    tr2 = legs_track(a2, a2_legs())
    room.rest_strips()
    sc.frame_hooks.append(strips)
    # arm 1 backs out first, through the doorway and up the floor outside; arm 2 leaves its charger once arm 1 has
    # turned north beside it (the two pass 70 mm apart, as the chargers stand), and reaches the doorway after arm 1
    # is clear of it: both drives shown 2.4x
    sp = 2.4
    t1_end = queue(tr1, 0.3, sp)
    t2_0 = 0.3 + (tr1[0][1] + tr1[1][1] + 0.45 * tr1[2][1]) / sp
    t2_end = queue(tr2, t2_0, sp)
    near = {"d": 1e9}
    fp_pts, fp_rects = _footprint()

    def nearest(sc_):
        near["d"] = min(near["d"], _unit_gap(a1.pose, a2.pose, fp_pts, fp_rects))
    sc.frame_hooks.append(nearest)
    t_end = max(t1_end, t2_end)
    # outside: a slow push in while arm 1 drives out and arm 2 backs down to the doorway; cut inside as arm 2 comes
    # through it; cut to the printer for its last metres (cuts, so the camera never flies through a panel)
    t_door = t2_0 + (tr2[0][1] + 0.6 * tr2[1][1]) / sp
    t_dock = max(t_door + 2.0, t2_end - 2.4)
    step(0.8, None)
    step(t_door - 0.8, None, cam=C_WIDE2, fov=40.0)
    cut(C_IN2, 44.0)
    step(t_dock - t_door, None)
    cut(C_FRONT, 38.0)
    step(max(t_end - t_dock, 0.6), None, hold=0.3)
    sc.frame_hooks.remove(nearest)
    sc.frame_hooks.remove(strips)
    a1.set(A1_SPOT)
    a2.set(DOCK2)
    room.rest_strips()
    print(f"  the two units never nearer than {near['d']:.0f} mm", flush=True)

    # ============================================================================================ 2
    if mark("guard door open; reservoir out"):
        return finish(sc, marks)
    hg0, hg1 = tl((-312, -318.5, 105)), tl((-312 + 515, -318.5, 105))
    HG0_BACK = 60.0      # the shut guard door's handle is nearly in front of the arm's base here: 110 mm back is out of reach
    J(hg0 @ T((0, 0, -HG0_BACK)), 1.5, "at the guard door's handle", also=rb.grip_to(OPEN), cam=C_GUARD, fov=36.0)
    L(hg0, 0.6, "onto the handle")
    G(GRIP_BAR)
    L(hg1, 1.7, "guard door open", also=pr.to(gdoor=515.0))
    G(OPEN)
    L(hg1 @ T((0, 0, -110)), 0.5, "off the handle")
    rt0 = tl((-90, -85, 253))
    J(rt0 @ T((0, 0, -120)), 1.4, "at the reservoir's pull tab")
    L(rt0, 0.6, "onto the tab")
    G(GRIP_FIN)
    L(T(PF[:3, :3] @ np.array([0, -125.0, 0])) @ rt0, 0.9, "reservoir out on its dovetail", also=pr.to(cartridge=-125.0))
    rb.grasp(CART)
    L(T(PF[:3, :3] @ np.array([0, -350.0, 0])) @ rt0, 0.9, "reservoir clear of the guard")
    q_clear = rb.q.copy()                               # the arm's joints here, to bring the reservoir back by (beat 3)

    # ============================================================================================ 3
    if mark("reservoir into the fill dock; container valve-down onto the funnel; powder across"):
        return finish(sc, marks)
    # the reservoir keeps its heading; its base centre is (-90, 0, 180) in the printer's frame
    rdock = T(BR - pw((-90.0, 0.0, 180.0))) @ rt0
    J(T((0, 150, 12)) @ rdock, 2.0, "reservoir to the dock", cam=C_FILL, fov=38.0)
    L(T((0, 130, 0)) @ rdock, 0.5, "down to the dock's rails")
    L(rdock, 0.8, "into the dock")
    rb.release(None)
    G(OPEN)
    L(T((0, 120, 0)) @ rdock, 0.5, "off the tab")
    q_tab = rb.q.copy()                                 # the arm's joints here, to come back to (see below)
    # the container, by its valve lever
    Tcan0 = sc.world("can")
    g0 = powdercan.grasp(Tcan0, shut=True)
    J(g0 @ T((0, 0, -110)), 2.2, "at the container's lever", also=rb.grip_to(can["open"]), cam=C_CAN, fov=40.0)
    L(g0, 0.6, "onto the lever")
    G(can["grip"])
    rb.grasp("can")
    L(T((0, 0, 190)) @ g0, 0.8, "container up")
    # valve-down on the funnel: the tool rolled half a turn about its own axis, the valve's face on the collar
    off = np.linalg.inv(g0) @ Tcan0                                   # the can's frame in the tool's
    gi = g0 @ R((0, 0, 1), 180.0)
    face = (gi @ off @ np.array([0.0, 0.0, 228.0, 1.0]))[:3]
    seat = np.array([port[0], port[1], zc1 + 2.5])     # the valve's face on the collar, not 3 mm into it
    g_dock = T(seat - face) @ gi
    lift0 = T((0, 0, 190)) @ g0
    # drawn back toward the aisle, upright, clear of the rack module's front (world y -2355 up to z 1437)
    via1 = T(np.array([2620.0, EDGE - 80.0, 1420.0]) - lift0[:3, 3]) @ lift0
    via2 = T(np.array([2560.0, EDGE + 120.0, 1450.0]) - g_dock[:3, 3]) @ g_dock @ R((0, 0, 1), -90.0)   # half turned
    J(via1, 1.3, "container back from the bench's end", plan=False)
    J(via2, 1.5, "container across, turning", cam=C_FILL, fov=38.0, plan=False)
    J(T((0, 0, 70)) @ g_dock, 1.5, "container over the funnel, valve down", plan=False)
    L(g_dock, 0.8, "valve onto the collar", cam=C_FILL2, fov=34.0)
    # open the valve: the lever turns a quarter back up on its stem (the can's y axis through the lever's root;
    # powdercan.lever: 90 deg is shut, pulled down, as PR 318's atom_container has it, 0 open)
    Wcan = sc.world("can")
    rb.release(None)
    sc.gmat["can"] = Wcan

    def lever(th):
        return powdercan.lever(th / 90.0)

    g_lev = rb.tcp_world()                              # on the lever, shut

    def turn(th0, th1):
        def pose(u):
            return Wcan @ lever(th0 + (th1 - th0) * u - 90.0) @ np.linalg.inv(Wcan) @ g_lev
        def also(u):
            sc.gmat["can:lever"] = lever(th0 + (th1 - th0) * u)
        return pose, also

    pose, also = turn(90.0, 0.0)
    follow(pose, 0.9, also=also)
    sc.alpha["v4b/stream"] = 1.0
    sc.alpha["can/pour"] = 1.0
    see = ["can/container"] + HOPPER

    def pour(u):
        can_level(105.0 * (1.0 - u) + 3.0)
        res_level(0.12 + 0.88 * u)
    step(0.5, fade(see, 0.30))
    step(3.2, pour)
    sc.alpha["v4b/stream"] = 0.0
    sc.alpha["can/pour"] = 0.0
    step(0.4, fade(see, 1.0))
    pose, also = turn(0.0, 90.0)
    follow(pose, 0.8, also=also)
    rb.grasp("can")
    L(T((0, 0, 80)) @ g_dock, 0.6, "container off the funnel")
    J(via2, 1.4, "container back, turning", plan=False)
    J(via1, 1.5, "container across, upright", cam=C_CAN, fov=40.0, plan=False)
    J(lift0, 1.2, "container over its place", plan=False)
    L(g0, 0.8, "container down")
    rb.release(None)
    G(can["open"])
    L(g0 @ T((0, 0, -110)), 0.5, "off the lever")
    # the reservoir back into the printer, by the joints the arm had at the same pose before the container: the shut
    # lever is taken with the fingers closing level, a quarter turn of the wrist from the open one's, and J's nearest
    # branch from there put the forearm into the bench's top on the way back in (2026-12-05 audit, 56-59 s)
    Jq(q_tab, 2.0, also=rb.grip_to(OPEN), cam=C_FILL, fov=38.0)
    check(T((0, 120, 0)) @ rdock, "back at the reservoir")
    L(rdock, 0.5, "onto the tab")
    G(GRIP_FIN)
    rb.grasp(CART)
    L(T((0, 150, 0)) @ rdock, 0.7, "reservoir out of the dock")
    rin = T(PF[:3, :3] @ np.array([0, -125.0, 0])) @ rt0
    # by the joints it took the reservoir out with (beat 2): J's nearest branch here put the forearm and upper arm
    # into the bench's top for the way in (2026-12-05 audit, 56-59 s)
    tr("Jq reservoir to the printer")
    Jq(q_clear, 2.0, cam=C_GUARD, fov=36.0)
    check(T(PF[:3, :3] @ np.array([0, -350.0, 0])) @ rt0, "reservoir to the printer")
    L(rin, 0.8, "onto the dovetail")
    rb.release(PROC)
    pr.set(cartridge=-125.0)
    L(rt0, 0.9, "reservoir home", also=pr.to(cartridge=0.0))
    G(OPEN)
    L(rt0 @ T((0, 0, -120)), 0.5, "off the tab")

    # ============================================================================================ 4
    if mark("guard door shut; argon purge"):
        return finish(sc, marks)
    JA([hg1 @ T((0, 0, -110)), hg1, hg0, hg0 @ T((0, 0, -HG0_BACK))], 1.3, "at the guard door's handle")
    L(hg1, 0.5, "onto the handle")
    G(GRIP_BAR)
    L(hg0, 1.6, "guard door shut", also=pr.to(gdoor=0.0))
    G(OPEN)
    L(hg0 @ T((0, 0, -HG0_BACK)), 0.5, "off the handle")
    Jq(PARK, 1.6, cam=C_FRONT, fov=38.0)
    # go in: the shell turns see-through, argon fills the chamber
    sc.alpha["v4b/argon"] = 0.0

    def xray(names, a):
        return fade(names, a)

    step(2.0, xray(SHELL, 0.10), cam=C_IN, fov=30.0)
    step(1.6, fade(["v4b/argon"], 1.0))
    step(0.8, fade(["v4b/argon"], 0.35))

    # ============================================================================================ 5
    if mark("the print: dose, spread, laser, piston down"):
        return finish(sc, marks)
    state = {"z": 0.0, "layers": 0}
    X_BLADE0 = -96.0

    def spread(first):
        """The blade from park to the end of its stroke: the dosed ridge is pushed across and leaves a layer."""
        def up(u):
            pr.set(recoater=206.0 * u)
            xb = X_BLADE0 + 206.0 * u
            sc.gmat["v4b:ridge"] = T((xb + 4.5, 0, 0)) @ S((1.0, 1.0, max(1.0 - 0.9 * u, 0.05)))
            sc.alpha["v4b/ridge"] = 1.0 if xb < 96.0 else 0.0
            if first:
                i = int(np.clip(np.searchsorted(xs_f, xb) - 1, 0, N_F))
                if films[i] is not None:
                    sc.alpha["v4b/film"] = 1.0
                    sc.set_mesh("v4b/film", films[i])
            i = int(np.clip(np.searchsorted(xs_c, xb) - 1, 0, 12))
            if covers[i] is not None:
                sc.alpha["v4b/cover"] = 1.0
                sc.set_mesh("v4b/cover", covers[i])
        return up

    def dose(u):
        sc.gmat["v4b:ridge"] = T((X_BLADE0 + 4.5, 0, 0)) @ S((1.0, 1.0, max(u, 0.05)))
        sc.alpha["v4b/ridge"] = 1.0

    def expose(u):
        x, y, row = scan_xy(min(u, 0.9999))
        laser(x, y, True)
        sc.alpha["v4b/melt"] = 1.0
        sc.color["v4b/melt"] = HOT
        if melts[row + 1] is not None:
            sc.set_mesh("v4b/melt", melts[row + 1])

    def layer_down(u, z0):
        pr.set(piston=z0 - LAYER * u)

    def one_layer(first, t_scale=1.0, cam=None, fov=None):
        step(0.5 * t_scale, dose, cam=cam, fov=fov)
        step(1.5 * t_scale, spread(first))
        # the fresh layer covers the last one: the cover becomes the bed, the melt starts empty
        sc.alpha["v4b/melt"] = 0.0
        sc.set_mesh("v4b/melt", empty)
        step(0.9 * t_scale, pr.to(recoater=0.0))
        step(2.6 * t_scale, lambda u: expose(P.unease(u)))
        laser(0, 0, False)
        z0 = state["z"]
        step(0.35 * t_scale, base.both(lambda u: layer_down(u, z0), lambda u: sc.color.__setitem__("v4b/melt", base.lerp(HOT, METAL, u))))
        state["z"] = z0 - LAYER
        state["layers"] += 1
        part_height(-state["z"])
        column(-state["z"])

    step(1.6, None, cam=C_TOP, fov=30.0)
    one_layer(True)
    one_layer(False)
    # the build runs fast: seen from the side, the piston going down, the part growing in the powder
    sc.alpha["v4b/cover"] = 1.0
    sc.set_mesh("v4b/cover", cover0)
    step(1.8, xray(BELOW, 0.10), cam=C_XRAY, fov=30.0)
    z_start = state["z"]
    n_cyc = 26.0

    def fast(u):
        t = P.unease(u)
        ph = n_cyc * (0.25 * t + 0.75 * t * t)                    # the layer loop speeds up
        f = ph - math.floor(ph)
        z = z_start + (-PART_H - z_start) * t
        pr.set(piston=z, recoater=206.0 * (math.sin(math.pi * min(f / 0.42, 1.0)) if f < 0.42 else 0.0))
        part_height(-z)
        column(-z)
        on = f >= 0.42
        if on:
            x, y, row = scan_xy(min((f - 0.42) / 0.58, 0.9999))
            laser(x, y, True)
            sc.alpha["v4b/melt"] = 1.0
            sc.color["v4b/melt"] = HOT
            sc.set_mesh("v4b/melt", melts[row + 1] or empty)
        else:
            laser(0, 0, False)
            sc.alpha["v4b/melt"] = 0.0
    step(9.0, fast)
    state["z"] = -PART_H
    pr.set(piston=-PART_H, recoater=0.0)
    laser(0, 0, False)
    sc.alpha["v4b/melt"] = 1.0
    sc.set_mesh("v4b/melt", flat)
    sc.color["v4b/melt"] = HOT

    # ============================================================================================ 6
    if mark("cool; guard door open; chamber door pulled down"):
        return finish(sc, marks)
    step(2.2, base.both(lambda u: sc.color.__setitem__("v4b/melt", base.lerp(HOT, METAL, u)), fade(["v4b/argon"], 0.0)), cam=C_IN, fov=32.0)
    sc.alpha["v4b/melt"] = 0.0
    restore = base.both(*[fade([n], base_a[n]) for n in SHELL + BELOW])
    step(1.8, restore, cam=C_DOOR, fov=36.0)
    J(hg0 @ T((0, 0, -HG0_BACK)), 1.3, "at the guard door's handle", also=rb.grip_to(OPEN))
    L(hg0, 0.5, "onto the handle")
    G(GRIP_BAR)
    L(hg1, 1.5, "guard door open", also=pr.to(gdoor=515.0))
    G(OPEN)
    L(hg1 @ T((0, 0, -110)), 0.5, "off the handle")
    hy, hz = pr.meta["door_hinge"]
    bar0 = np.array([0.0, -152.0, 95.0])
    Mbar = P.tcp_frame(bar0, (0, 1, 0), 90.0)
    J(PF @ Mbar @ T((0, 0, -100)), 1.4, "at the chamber door's handle")
    L(PF @ Mbar, 0.5, "onto the door's handle")
    G(GRIP_BAR)

    DOOR_HOLD = 75.0     # deg (55 put the wrist into the bench's top, 2026-12-05 audit)
    # the fingers open on the bar only this far: opened fully (OPEN), the 2F-85's fingertips swing out on their
    # linkage, and at 95 deg the upper one went 12 to 25 mm into the door's panel (2026-12-05 audit)
    BAR_FREE = ur_arm.close_for(19.0)

    def door_pose(u):
        th = 95.0 * u
        c = (R((1, 0, 0), th, (0.0, hy, hz)) @ np.r_[bar0, 1.0])[:3]
        M4 = Mbar.copy()
        M4[:3, :3] = R((1, 0, 0), max(th - DOOR_HOLD, 0.0))[:3, :3] @ Mbar[:3, :3]   # past DOOR_HOLD the grasp turns
        M4[:3, 3] = c                                                                # with the door: its panel comes
        return PF @ M4                                                               # over the bar, onto the finger
    follow(door_pose, 2.2, also=lambda u: pr.set(door=95.0 * u))
    G(BAR_FREE)
    L(T(PF[:3, :3] @ np.array([0, -110.0, 0])) @ rb.tcp_world(), 0.5, "off the door's handle")

    # ============================================================================================ 7
    if mark("plate up; plate fingers on; plate out onto the rack"):
        return finish(sc, marks)
    loose_show(1.0)
    loose_scale(0.02)
    sc.alpha["v4b/film"] = 0.0
    sc.alpha["v4b/cover"] = 0.0

    def lift(u):
        z = -PART_H + (8.0 + PART_H) * u
        pr.set(piston=z)
        column(PART_H * (1.0 - u))
        loose_scale(u)
    step(2.6, lift, cam=C_SWAP, fov=32.0, hold=0.5)
    column(0.0)
    cp = cap_pose()
    J(T((0, 0, 110)) @ cp, 1.6, "over the plate fingers", also=rb.grip_to(PLATE_OPEN), cam=C_RACK, fov=40.0)
    L(cp, 0.6, "into the plate fingers")
    caps(True)
    L(T((0, 0, 160)) @ cp, 0.6, "plate fingers on")

    def lips(p, yaw=0.0):
        """Tool pose with the plate fingers' lips centred on printer-frame point p, turned yaw about the vertical."""
        return PF @ R((0, 0, 1), yaw, (p[0], p[1], 0.0)) @ P.tcp_frame(p, (0, 1, 0), 0.0) @ OFF

    GZ = 3.0                                             # the rim groove's height over the floor with the plate at +8
    JS(lips((0, -420, GZ + 250)), Q_IN, 1.2, "plate fingers up, toward the door")   # by way of the open air: the
    JS(lips((0, -210, GZ + 30)), Q_IN, 1.2, "plate fingers at the door", cam=C_SWAP, fov=30.0)   # planner finds no
    # path straight from the stand (the clean jar stands in the way)
    L(lips((0, -150, GZ)), 0.5, "down to the floor's level")

    def unxray():
        return base.both(*[fade([n], base_a[n]) for n in SHELL])

    L(lips((0, 0, GZ)), 0.9, "lips at the plate's rim", also=xray(SHELL, 0.12), cam=C_BAYO, fov=30.0)
    # the bayonet: 60 degrees in four turns of 15 (at 30 a turn, every IK branch takes the wrist into the open guard
    # door or the fingers into the door opening's side: V4B_DIAG)
    TURN, N_TURN = 15.0, 4
    for k in range(N_TURN):
        G(PLATE_GRIP, 0.25)
        rb.grasp("v4b:plateA")
        follow(lambda u: lips((0, 0, GZ), TURN * u), 0.55)
        if k < N_TURN - 1:
            rb.release(PISTON)
            G(PLATE_OPEN, 0.25)
            follow(lambda u: lips((0, 0, GZ), TURN * (1.0 - u)), 0.4)
    L(lips((0, 0, GZ + 22), TURN), 0.6, "plate up off the bayonet")
    follow(lambda u: lips((0, -240 * u, GZ + 22), TURN * (1.0 - u)), 1.4, also=unxray(), cam=C_SWAP, fov=30.0)

    # onto the rack: the plate's top face 10 mm over the seat, the tool level along MiR-local -y
    def seat_pose(s, dz=0.0):
        c = cab_pt((s[0], s[1], SEAT_Z + 10.0 - 5.0 + dz))               # the groove's centre: 5 mm under the top face
        return P.tcp_frame(c, tuple(cab_dir((0, -1, 0))), 0.0) @ OFF

    def backed(Tw, back=70.0, up=40.0):
        """Tool pose Tw backed off along MiR-local +y and lifted (off a seat, out of its way)."""
        return T(cab_dir((0, back, 0)) + np.array([0, 0, up])) @ Tw

    def brush_pose(dz=0.0, back=0.0):
        """The plate fingers on the brush's groove in its well, coming in along MiR-local +x from beyond the cabinet's
        end (along -y, as at the plates, the gripper folds onto the arm this near the base)."""
        c = cab_pt((BRUSH_SEAT[0] - back, BRUSH_SEAT[1], BRUSH_Z - 5.0 + dz))
        return P.tcp_frame(c, tuple(cab_dir((1, 0, 0))), 0.0) @ OFF

    s1 = PLATE_SEATS[1]
    JS(backed(seat_pose(s1), up=25.0), Q_RACK, 2.0, "finished plate over the rack", cam=C_RACK, fov=38.0)
    L(seat_pose(s1, 9.0), 0.6, "finished plate in over its seat")
    L(seat_pose(s1), 0.3, "finished plate down")
    rb.release(cab)
    G(PLATE_OPEN, 0.25)
    L(backed(seat_pose(s1), up=25.0), 0.5, "off the finished plate")

    # ============================================================================================ 8
    if mark("the brush sweeps the floor into the overflow trough"):
        return finish(sc, marks)
    # The brush (ours, lpbfvid/brush.py) is a plate blank: the same lips take it by the same rim groove. With its top
    # face at z the pad's tips are at z - 22, so lips at 17 just touch the floor; at 16 the bristles bear on it.
    BZ = 16.0
    BZ_UP = BZ + 18.0                                    # between strokes: the tips 17 mm up, over the mound (15 mm)

    def up_z(yc):
        """Lifted at a lane: the back lane's plate blank keeps under the recoater's ball screw (y 66..78, z 34..46)."""
        return BZ + 10.0 if yc > 40.0 else BZ_UP
    bs = brush_pose()
    JS(brush_pose(40.0, 70.0), Q_BRUSH, 2.0, "to the brush", cam=C_TOOLS, fov=38.0)
    L(bs, 0.5, "onto the brush")
    G(PLATE_GRIP, 0.25)
    rb.grasp("v4b:brush")
    L(T((0, 0, 25.0)) @ bs, 0.5, "brush up out of its well")
    JS(lips((0, -210, BZ_UP + 10)), Q_IN, 2.0, "brush at the door", cam=C_SWAP, fov=30.0)
    x0, yc0 = LANES[0][2], LANES[0][0]
    L(lips((x0, yc0, BZ_UP)), 0.9, "brush in over the first lane", also=xray(SHELL, 0.12), cam=C_BRUSH, fov=34.0)

    def glide(p0, p1, z):
        """The tool from p0 to p1 (printer x, y) at lips' height z, turned as lane_yaw asks all the way."""
        def pose(u):
            x, y = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
            return lips((x, y, z), lane_yaw(x, y))
        return pose

    here = (x0, yc0)
    for k, (yc, (ya, yb), xs0) in enumerate(LANES):
        if k:                                            # by way of the middle: along x, across, along x
            zk = min(up_z(here[1]), up_z(yc))
            follow(glide(here, (0.0, here[1]), up_z(here[1])), 0.45)
            L(lips((0.0, here[1], zk)), 0.15, "down to the next lane's height")
            L(lips((0.0, yc, zk)), 0.3, "across to the next lane")
            xa = xs0 + 30.0 if xs0 < -50.0 else xs0       # the dose chute (x -96..-84, y -50..50) comes down to z 37:
            follow(glide((0.0, yc), (xa, yc), zk), 0.45)  # the last 30 mm go in low, the pad's tips 5 mm up
            if xa != xs0:
                L(lips((xs0, yc, BZ + 6.0), lane_yaw(xs0, yc)), 0.2, "in low under the dose chute")
        L(lips((xs0, yc, BZ), lane_yaw(xs0, yc)), 0.35, "pad down onto the floor")

        def stroke(u, k=k, ya=ya, yb=yb, xs0=xs0):
            xl = xs0 + (X_END - xs0) * u + brush.PAD_R           # the pad's leading edge
            brushed(k, xl)
            wave(xl, ya, yb, xs0 + brush.PAD_R)
            if k == 0:                                   # the bristles take on the powder's grey
                sc.color["v4b/brush bristles"] = base.lerp(brush.BRISTLE, brush.BRISTLE_USED, u)
        follow(glide((xs0, yc), (X_END, yc), BZ), 1.7, also=stroke)
        sc.alpha[f"v4b/loose {k}"] = 0.0
        sc.alpha["v4b/wave"] = 0.0
        L(lips((X_END, yc, up_z(yc)), lane_yaw(X_END, yc)), 0.35, "pad up over the trough")
        here = (X_END, yc)
    follow(glide(here, (0.0, here[1]), up_z(here[1])), 0.5)
    L(lips((0.0, 0.0, BZ_UP)), 0.5, "brush to the middle")
    L(lips((0.0, -210.0, BZ_UP + 10)), 1.0, "brush out", also=unxray(), cam=C_SWAP, fov=30.0)
    JS(T((0, 0, 25.0)) @ bs, Q_BRUSH, 2.0, "brush over its well", cam=C_TOOLS, fov=38.0)
    L(bs, 0.6, "brush down into its well")
    rb.release(cab)
    G(PLATE_OPEN, 0.25)
    L(brush_pose(40.0, 70.0), 0.5, "off the brush")

    # ============================================================================================ 9
    if mark("fresh plate in and locked; plate fingers off"):
        return finish(sc, marks)
    s0 = PLATE_SEATS[0]
    JS(backed(seat_pose(s0), back=20.0, up=25.0), Q_RACK, 1.8, "to the fresh plate")     # further back, the wrist meets the bench
    L(seat_pose(s0), 0.5, "onto the fresh plate")
    G(PLATE_GRIP, 0.25)
    rb.grasp("v4b:plateB")
    L(seat_pose(s0, 25.0), 0.5, "fresh plate up")
    JS(lips((0, -240, GZ + 22)), Q_IN, 2.0, "fresh plate at the door", cam=C_SWAP, fov=30.0)
    L(lips((0, 0, GZ + 22)), 1.0, "fresh plate over the bayonet", also=xray(SHELL, 0.12), cam=C_BAYO, fov=30.0)
    L(lips((0, 0, GZ)), 0.5, "fresh plate down")
    for k in range(N_TURN):
        follow(lambda u: lips((0, 0, GZ), -TURN * u), 0.55)
        rb.release(PISTON)
        G(PLATE_OPEN, 0.25)
        if k < N_TURN - 1:
            follow(lambda u: lips((0, 0, GZ), -TURN * (1.0 - u)), 0.4)
            G(PLATE_GRIP, 0.25)
            rb.grasp("v4b:plateB")
    follow(lambda u: lips((0, -210 * u, GZ + 30 * u), -TURN * (1.0 - u)), 1.2, also=unxray(), cam=C_SWAP, fov=30.0)
    step(0.8, pr.to(piston=0.0))
    JS(lips((0, -420, GZ + 250)), Q_IN, 1.0, "plate fingers up, from the door")
    J(T((0, 0, 160)) @ cp, 1.6, "back over the stand", cam=C_RACK, fov=38.0)
    L(cp, 0.6, "plate fingers into the stand")
    caps(False)
    L(T((0, 0, 110)) @ cp, 0.5, "plate fingers off")

    # ============================================================================================ 10
    if mark("cover-slide drawer out and back; chamber door shut; overflow jar swapped"):
        return finish(sc, marks)
    # the cover-slide drawer: pulled out by its tab, pushed back
    dt = tl((0, -134, 127), spin=90.0)                  # 7 mm out from the tab's root: the fingertips off the chamber
    J(dt @ T((0, 0, -100)), 1.5, "at the drawer's tab", also=rb.grip_to(ur_arm.close_for(34.0)), cam=C_DOOR, fov=34.0)
    L(dt, 0.5, "onto the drawer's tab")
    G(ur_arm.close_for(18.3))
    L(T(PF[:3, :3] @ np.array([0, -120.0, 0])) @ dt, 0.9, "drawer out", also=pr.to(drawer=-120.0), hold=0.7)
    L(dt, 0.9, "drawer in", also=pr.to(drawer=0.0))
    G(OPEN)
    L(dt @ T((0, 0, -100)), 0.5, "off the drawer")

    # the chamber door, shut by its handle (beat 6 backwards) before the jar: open, it hangs over the jar's fin
    open_bar = door_pose(1.0)
    JA([T(PF[:3, :3] @ np.array([0, -110.0, 0])) @ open_bar, open_bar], 1.4, "at the open door's handle",
       also=rb.grip_to(BAR_FREE))
    L(open_bar, 0.5, "onto the door's handle")
    G(GRIP_BAR)
    follow(lambda u: door_pose(1.0 - u), 2.0, also=lambda u: pr.set(door=95.0 * (1.0 - u)))
    G(OPEN)
    L(PF @ Mbar @ T((0, 0, -100)), 0.5, "off the door's handle")
    jf = tl((121, -148, -95))
    JA([jf @ T((0, 0, -110)), jf, T((0, 0, -8)) @ jf], 1.8, "at the jar's fin", also=rb.grip_to(ur_arm.close_for(22.0)),
       cam=C_JAR, fov=34.0)
    L(jf, 0.5, "onto the fin")
    G(GRIP_FIN)
    rb.grasp("v4b:jarA")
    L(T((0, 0, -8)) @ jf, 0.3, "jar down off its flange")
    L(T(PF[:3, :3] @ np.array([0, -170.0, 0]) + np.array([0, 0, -8.0])) @ jf, 0.8, "jar out to the front")

    def jar_pose(s, dz=0.0):
        """Tool pose holding a jar's fin with the jar standing on rack seat s."""
        Wj = sc.world(cab) @ jar_seat(s)
        return T((0, 0, dz)) @ Wj @ np.linalg.inv(PF) @ jf

    back = T(cab_dir((-90, 0, 0)))
    JA([jar_pose(JAR_SEATS[1], 70.0), jar_pose(JAR_SEATS[1]), back @ jar_pose(JAR_SEATS[1]),
        back @ jar_pose(JAR_SEATS[0]), jar_pose(JAR_SEATS[0]), jar_pose(JAR_SEATS[0], 70.0)], 2.0,
       "used jar over the rack", cam=C_RACK, fov=38.0)
    L(jar_pose(JAR_SEATS[1]), 0.5, "used jar down")
    rb.release(cab)
    G(OPEN)
    L(T(cab_dir((-90, 0, 0))) @ jar_pose(JAR_SEATS[1]), 0.4, "off the used jar")
    L(T(cab_dir((-90, 0, 0))) @ jar_pose(JAR_SEATS[0]), 0.5, "to the clean jar")
    L(jar_pose(JAR_SEATS[0]), 0.4, "onto the clean jar's fin")
    G(GRIP_FIN)
    rb.grasp("v4b:jarB")
    L(jar_pose(JAR_SEATS[0], 70.0), 0.5, "clean jar up")
    JA([T(PF[:3, :3] @ np.array([0, -170.0, 0]) + np.array([0, 0, -8.0])) @ jf, T((0, 0, -8)) @ jf, jf], 2.0,
       "clean jar at the printer", cam=C_JAR, fov=34.0)
    L(T((0, 0, -8)) @ jf, 0.8, "clean jar in under the port")
    L(jf, 0.3, "clean jar up onto its flange")
    rb.release(PROC)
    G(OPEN)
    L(jf @ T((0, 0, -110)), 0.5, "off the fin")

    # ============================================================================================ 11
    if mark("guard door shut; arm 2 back out to its charger; the room"):
        return finish(sc, marks)
    Jq(PARK, 1.6, cam=C_FRONT, fov=38.0)
    J(hg1 @ T((0, 0, -110)), 1.3, "at the guard door's handle")
    L(hg1, 0.5, "onto the handle")
    G(GRIP_BAR)
    L(hg0, 1.5, "guard door shut", also=pr.to(gdoor=0.0))
    G(OPEN)
    L(hg0 @ T((0, 0, -HG0_BACK)), 0.5, "off the handle")
    Jq(PARK, 1.8)
    # arm 2 home, the way it came in (a2_home_legs), shown 2.4x: inside while it backs out of the aisle, from the
    # room's corner as it goes out through the strip doorway and up into its charger beside arm 1's
    tr_home = legs_track(a2, a2_home_legs())
    outbound[a2.name] = True
    sc.frame_hooks.append(strips)
    t_home = queue(tr_home, 0.2, sp)
    t_door2 = 0.2 + (tr_home[0][1] + tr_home[1][1] + 0.35 * tr_home[2][1]) / sp
    t_bend2 = 0.2 + 0.8 * tr_home[0][1] / sp                 # backing out along the aisle, toward the bend
    cut(C_AISLE, 44.0)
    step(t_bend2, None)
    cut(C_IN2, 44.0)
    step(max(t_door2 - t_bend2, 0.3), None)
    cut(C_WIDE, 40.0)
    step(max(t_home - t_door2, 0.6), None, hold=0.3)
    sc.frame_hooks.remove(strips)
    a2.set(A2_START)
    room.rest_strips()
    cut(C_END, 42.0)
    step(3.0, None)
    camtest("V4B_CAMTEST")
    mark("end")
    return finish(sc, marks)


def dress_enclosure(sc, room, atomizer):
    """The enclosure as video4a leaves it: PR 318's rePowder at the atomizer's spot, dressed as video4a's furnace
    work dresses it (atom_latch's redrawn latch, the joints at atmosphere, DAL PR 189's three camera units and their
    displays), a clean container on its outlet, clamped, its valve open (video4a puts it on: it is the model's own
    container, as drawn; the full one stands on the printer's bench in this half); and the charge station
    (lpbfvid.chargestation: the multi-doser on its table by the page-right wall, the vacuum press and #222's rack on
    theirs), its cups gone (they went into the furnace in video4a). The loose items that stood in the MiRs' way are
    moved by the shared set (stage.AISLE_PROPS)."""
    atom = atomizer.Atomizer(sc, room, effects=False)     # the container on and clamped, its lever up: valve open
    # video4a's lift under the container's spot (ours; copied from video4a_powder.py, not imported): back home, its
    # platform's top 1 mm under where the container's base hung
    cb = atom.container_base()
    plate = pv.Box(bounds=(-95, 95, -95, 95, 3.0, 13.0)).triangulate()
    rails = pv.Box(bounds=(-68, -52, -V4A_LIFT_OUT - 110, 110, 0.0, 2.0)).triangulate().merge(
        pv.Box(bounds=(52, 68, -V4A_LIFT_OUT - 110, 110, 0.0, 2.0)).triangulate())
    column = pv.Cylinder(center=(0, 0, 0.5), direction=(0, 0, 1), radius=16.0, height=1.0, resolution=24).triangulate()
    platform = pv.Cylinder(center=(0, 0, -6.0), direction=(0, 0, 1), radius=V4A_LIFT_R, height=12.0,
                           resolution=48).triangulate()
    sc.add("v4a/lift rails", rails, (0.55, 0.57, 0.60), "v4a:rails", specular=0.4)
    sc.add("v4a/lift plate", plate, (0.30, 0.32, 0.36), "v4a:lift", specular=0.3)
    sc.add("v4a/lift column", column, (0.62, 0.64, 0.68), "v4a:lift col", specular=0.5)
    sc.add("v4a/lift platform", platform, (0.30, 0.32, 0.36), "v4a:lift top", specular=0.3)
    sc.parent["v4a:lift"] = sc.parent["v4a:rails"] = room.group
    sc.gmat["v4a:lift"] = sc.gmat["v4a:rails"] = T((float(cb[0]), float(cb[1]), 0.0))
    sc.parent["v4a:lift col"] = sc.parent["v4a:lift top"] = "v4a:lift"
    z_top = float(cb[2]) - 1.0
    sc.gmat["v4a:lift top"] = T((0, 0, z_top))
    sc.gmat["v4a:lift col"] = T((0, 0, 13.0)) @ S((1.0, 1.0, max(z_top - 25.0, 1.0)))
    cs = None
    try:
        cs = chargestation.Station(sc, room.group, cups=False)
    except Exception as e:
        print(f"video4b: the charge station did not load ({e!r}); its tables stand empty", flush=True)
    return atom, cs


V4A_LIFT_R, V4A_LIFT_OUT = 70.0, 235.0          # video4a_powder.LIFT_R and LIFT_OUT


def dress_arm1(sc, a1, atom, cs):
    """The rePowder's furnace and arm 1 as video4a leaves them: lpbfvid.furnace.Furnace's own dressing (the lever's
    safety pin, atom_latch's redrawn latch, the lid shut and latched, DAL PR 189's camera units with the top one parked
    for loading, the tong in its sleeve and the pin's rest on arm 1's cabinet), arm 1's cup carrier, empty, and
    video4a's two cradles on its cabinet, both empty now (the full container on the bench, the clean one on the
    rePowder)."""
    try:
        from lpbfvid import furnace
        furnace.Furnace(sc, atom, a1, lambda *a, **k: None)
    except Exception as e:
        print(f"video4b: lpbfvid.furnace did not load ({e!r}); the furnace dressed by hand", flush=True)
        try:
            import atom_base as AB
            import atom_cams as CAMS
            import atom_latch as AL
            AL.swap_latch(sc)
            AB.set_joints(sc, lid=0.0, latch=0.0, loop=0.0, bolt=1.0, door=0.0, clamp0=0.0, clamp1=0.0)
            CAMS.add_units(sc)
            CAMS.set_top_arm(sc, 1.0)
        except Exception as e2:
            print(f"video4b: the rePowder's latch and camera units did not load ({e2!r})", flush=True)
    try:
        if cs is not None:
            cs.carrier(a1)
        import alloy_atomize as AA
        cradle_local = np.array([AA.CRADLE_AT[0], AA.CRADLE_AT[1], P.AMR_TOP - 20.0])
        ring = pv.Disc(center=(0, 0, 0), inner=powdercan.RADIUS + 3.0, outer=powdercan.RADIUS + 12.0,
                       normal=(0, 0, 1), c_res=48).extrude((0, 0, AA.CRADLE_H), capping=True).triangulate()
        sc.add("v4a/cradle", ring, (0.30, 0.32, 0.35), "v4a:cradle", specular=0.3)
        sc.gmat["v4a:cradle"] = T(cradle_local)
        sc.parent["v4a:cradle"] = a1.cab
        sc.add("v4a/cradle 2", ring, (0.30, 0.32, 0.35), "v4a:cradle2", specular=0.3)   # the clean container's
        sc.gmat["v4a:cradle2"] = T((powdercan.CRADLE2[0], powdercan.CRADLE2[1], powdercan.CRADLE2_Z))
        sc.parent["v4a:cradle2"] = a1.cab
    except Exception as e:
        print(f"video4b: arm 1's carrier and cradle did not load ({e!r})", flush=True)


def _diag(sc, rb, a2, pr, PF, OFF, caps, PLATE_OPEN, PLATE_GRIP):
    """V4B_DIAG=1: arm 2 at DOCK2, the printer open, the plate fingers on; for each pose, every IK branch and what it
    hits (collide.Checker)."""
    import collide
    a2.set(DOCK2)
    pr.set(door=95.0, gdoor=515.0, piston=8.0)
    caps(True)
    rb.set(robots.PARK)
    rb.close = float(PLATE_GRIP)

    def lips(p, yaw=0.0):
        return PF @ R((0, 0, 1), yaw, (p[0], p[1], 0.0)) @ P.tcp_frame(p, (0, 1, 0), 0.0) @ OFF

    chk = rb.checker()
    world = chk.snapshot()
    spec = os.environ.get("V4B_DIAG_POSES", "0,-150,3;0,0,3;-62,-70,16;92,-70,16;-62,-23,16;92,-23,16;-62,23,16;"
                                            "92,23,16;-45,67,16;92,67,16;0,-210,52")
    for item in spec.split(";"):
        local = item.startswith("c")              # "c x,y,z[,ax,ay]": a pose on arm 2's cabinet, MiR-local, approaching
        vals = [float(v) for v in item.lstrip("c").split(",")]     # along (ax, ay, 0) (default -y)
        x, y, z = vals[:3]
        if local:
            Wm = sc.world(a2.name)
            c = (Wm @ np.r_[x, y, z, 1.0])[:3]
            ax, ay = (vals[3], vals[4]) if len(vals) > 3 else (0.0, -1.0)
            Tw = P.tcp_frame(c, tuple(Wm[:3, :3] @ np.array([ax, ay, 0.0])), 0.0) @ OFF
        else:
            Tw = lips((x, y, z), vals[3] if len(vals) > 3 else 0.0)
        Tb = np.linalg.inv(sc.world(rb.root)) @ Tw
        cands = collide.ik_all(rb.model, Tb, rb.q)
        print(f"{'cab' if local else 'lips'} {item}: {len(cands)} branches", flush=True)
        if item == spec.split(";")[0] and cands:            # the gripper's parts at the first pose, printer frame
            rb.set(cands[0])
            Pi = np.linalg.inv(PF)
            for nm in sorted(n for n in sc.actors if n.startswith(("v4b/cap ", f"{rb.prefix}_gr", "arm2ur/gripper"))
                             and "parked" not in n):
                try:
                    pts = pv.wrap(sc.actors[nm].GetMapper().GetInput()).points
                except Exception:
                    continue
                Wn = Pi @ sc.world(sc.group_of[nm])
                w = (Wn[:3, :3] @ np.asarray(pts).T).T + Wn[:3, 3]
                print(f"   part {nm[-30:]:30s} x {w[:, 0].min():6.0f} {w[:, 0].max():6.0f}  y {w[:, 1].min():6.0f} "
                      f"{w[:, 1].max():6.0f}  z {w[:, 2].min():6.0f} {w[:, 2].max():6.0f}", flush=True)
            for sub in os.environ.get("V4B_DIAG_PARTS", "Dose chute").split(";"):     # printer parts, printer frame
                for nm in pr.names(sub):
                    try:
                        pts = pv.wrap(sc.actors[nm].GetMapper().GetInput()).points
                    except Exception:
                        continue
                    Wn = Pi @ sc.world(sc.group_of[nm])
                    w = (Wn[:3, :3] @ np.asarray(pts).T).T + Wn[:3, 3]
                    print(f"   printer {nm[-30:]:30s} x {w[:, 0].min():6.0f} {w[:, 0].max():6.0f}  y {w[:, 1].min():6.0f} "
                          f"{w[:, 1].max():6.0f}  z {w[:, 2].min():6.0f} {w[:, 2].max():6.0f}", flush=True)
        for k, q in enumerate(cands):
            hits = chk.collisions(q, rb.close, world)
            tags = sorted({f"{h[0]}:{h[1]}/{h[2][-38:]}" for h in hits})
            print(f"   {k}: q {np.round(np.degrees(q)).astype(int).tolist()}  hits {len(hits)} {tags[:8]}", flush=True)


def _footprint():
    import v3_plan
    return v3_plan.footprint(step=40.0)


def _unit_gap(pa, pb, pts, rects):
    """Least distance between two units' plan outlines (v3_plan.footprint), in mm."""
    x, y, hd = pa
    c, s_ = math.cos(math.radians(hd)), math.sin(math.radians(hd))
    w = np.column_stack([x + pts[:, 0] * c - pts[:, 1] * s_, y + pts[:, 0] * s_ + pts[:, 1] * c])
    x2, y2, h2 = pb
    c2, s2 = math.cos(math.radians(h2)), math.sin(math.radians(h2))
    lx = (w[:, 0] - x2) * c2 + (w[:, 1] - y2) * s2
    ly = -(w[:, 0] - x2) * s2 + (w[:, 1] - y2) * c2
    best = 1e9
    for x0, x1, y0, y1 in rects:
        dx = np.maximum(np.maximum(x0 - lx, lx - x1), 0.0)
        dy = np.maximum(np.maximum(y0 - ly, ly - y1), 0.0)
        best = min(best, float(np.hypot(dx, dy).min()))
    return best


def finish(sc, marks):
    if os.environ.get("V4B_STILLS"):
        if sc.mp4 is not None:
            sc.mp4.kill()
        sc.pl.close()
    else:
        sc.save()
    print("\nbeats:")
    for n, label, t in marks:
        print(f"  {n:2d}  {t:6.1f} s  {label}")
    print("\nassumed or simplified:")
    for s in NOTES:
        print("  -", s)


if __name__ == "__main__":
    if sys.argv[1:2] == ["audit"]:
        print_audit()
    else:
        main()
