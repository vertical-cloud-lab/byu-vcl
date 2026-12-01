"""Video 4, second half: one iteration of the cycle at the desktop LPBF printer.

    cd lpbf-videos; export PATH=/tmp/bin:$PATH
    xvfb-run -a -s "-screen 0 1920x1080x24" python video4b_print.py          # -> out/clean/video4b_print.mp4
    VIZ3D_SIZE=640x360 VIZ3D_FPS=10 ...                                         # a draft
    python video4b_print.py audit                                               # the two drives' floor clearances only

Text-free. In the shared set's enclosure layout (lpbfvid/stage.py): the printer stands on its bench inside the
atomizer enclosure, against the wall that faces the atomizer. It starts where video4a_powder.py ends: the
rePowder's container stands on that bench at its free right-hand end (lpbfvid.powdercan.HANDOFF_AT), arm 1 waits
arm-folded on the open floor right of the bench (powdercan.A1_END) and arm 2 is on its charger outside
(powdercan.A2_WAIT).

   1  arm 1 backs out through the strip doorway in the enclosure's page-bottom face and goes round to the
      multi-doser on the prep table outside (powdercan.DOSER_STOP); arm 2 leaves its charger, comes in through the
      page-right doorway and drives up to the printer
   2  arm 2 slides the guard door open and takes the printer's reservoir out on its dovetail
   3  the reservoir goes into a fill dock on the bench's front edge, at its free end; the container is turned
      valve-down onto the dock's funnel, the valve is opened and the powder runs across; container back, reservoir
      back in
   4  guard door shut, argon purge
   5  the print: dose, spread, laser, piston down; two layers at their own pace, then the build runs fast
   6  cool; guard door open; arm 2 pulls the chamber door down
   7  the piston lifts the plate; arm 2 vacuums the loose powder away in three lanes
   8  plate fingers on; the plate comes off its bayonet (two 30 degree turns), out through the door, onto the
      rack on the MiR; a fresh plate goes in and is locked; plate fingers off
   9  overflow jar out by its fin and a clean one in; cover-slide drawer out and back
  10  chamber door shut, guard door shut; the room, with arm 1 at the multi-doser again

The printer and its motions are digital-alloy-lab PR 266's (cad/lpbf_low.py); the plate fingers and the vacuum
wand are that PR's own (analysis/robot/eoat.py). What is assumed or simplified is in NOTES below and printed at
the end of a run.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lpbfvid import base, stage, robots, printer, powdercan     # noqa: E402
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
    "Arm 1 backs out through the page-bottom strip doorway and arm 2 comes in through the page-right one, one after "
    "the other; neither doorway has room for two. Both doorways are drawn without the frame post PR 441 puts in each "
    "opening (see lpbfvid/cb154.py).",
    "Plates, jars and the tools ride on a rack on arm 2's cabinet top (DAL PR 266: tools on a stand on the MiR; where "
    "fresh and finished plates are kept is not documented).",
    "Order of work after the build: vacuum first, then the plate swap, then jar and drawer, so the fresh plate goes "
    "onto a clean bayonet.",
    "The vacuum wand is DAL PR 266's (eoat.WAND); its hose and the vacuum it runs to are not drawn.",
    "The overflow jar's KF-40 toggle clamp is not animated: DAL PR 266 lists opening it as not yet possible for the arm.",
    "The cover-slide drawer is pulled out and pushed back (the robot job PR 266 defines); exchanging the slide itself is not drawn.",
    "The printed part is a stand-in (a hub with six fins, 28 mm tall). Layer steps are drawn 0.5 mm so they can be seen.",
    "Chamber, lid, door and guard are drawn see-through during the build; the real ones are opaque aluminium.",
    "Argon is drawn as a faint tint.",
]

# ---------------------------------------------------------------------------------------------- places (world, mm)
# where arm 2 works: in the aisle between the bench and the atomizer, its arm side (+y of the MiR) to the printer.
# Relative to the printer this is the island's spot (400 mm to the right of its centre) brought 103 mm nearer, so the
# MiR's corner clears the heat exchanger (station hx, x 1133..1733, y -1402..-797) by 66 mm; 117 mm off the bench.
DOCK2 = (stage.PRINTER_XY[0] + 400.0, -1760.0, 180.0)
A1_START = powdercan.A1_END             # where video4a leaves arm 1 (read here, video4a owns it)
A1_SPOT = powdercan.DOSER_STOP          # arm 1's stop at the multi-doser, in front of the prep table outside
A2_START = powdercan.A2_WAIT            # arm 2 on its charger outside
# fill dock: the reservoir's base centre when docked, at the bench's free right-hand end (x 2600..2950), its front edge
BR = np.array([2760.0, EDGE + 70.0, TOP + 12.0])
# the strip doorways (posts left out, lpbfvid.cb154): the page-bottom one (x 3018..3993) and the page-right one
# (y -2865..-1890): a MiR250 with its Class D unit (0.79 m across) centred in either has 92 mm each side
DOOR_S_X = 3410.0                       # heading +-90 through the page-bottom doorway, centred
DOOR_E_Y = -2481.0                      # heading 180 through the page-right doorway, centred
A1_TURN = (DOOR_S_X, -2550.0)           # in front of the page-bottom doorway, inside
A1_OUT_Y = -3900.0                      # outside, past the doorway
A2_TURN_X = 3600.0                      # inside the page-right doorway, where arm 2 turns north


def a1_legs(a1_spot=None):
    """Arm 1 from A1_START out to the multi-doser: [(points, end heading, reverse the first leg), ...]. It backs
    through the page-bottom doorway (its Class D unit then rides on the side away from the bench and the prep table),
    goes on backing down the lane right of the prep table and turns in front of it."""
    sx, sy, sh = A1_SPOT if a1_spot is None else a1_spot
    return [([A1_TURN], 90.0, True), ([(DOOR_S_X, A1_OUT_Y)], None, True), ([(DOOR_S_X, sy)], None, True),
            ([(sx, sy)], sh, True)]


def a2_legs():
    """Arm 2 from its charger to DOCK2: backing out of the charger, west through the page-right doorway, north on
    the open floor right of the bench, then west along the aisle in front of the atomizer."""
    return [([(A2_START[0], DOOR_E_Y)], None, True), ([(A2_TURN_X, DOOR_E_Y)], None, False),
            ([(A2_TURN_X, DOCK2[1]), DOCK2[:2]], DOCK2[2], False)]


def print_audit():
    import v3_plan
    obs = v3_plan.obstacles()
    d1 = v3_plan.audit(A1_START, a1_legs(), obs)
    d2 = v3_plan.audit(A2_START, a2_legs(), obs, v3_plan.unit_box(tuple(A1_SPOT)) if A1_SPOT[2] % 90 == 0 else ())
    for nm, (d, what, pose, end) in (("arm 1 out", d1), ("arm 2 in", d2)):
        print(f"{nm:10s} least clearance {d:5.0f} mm to {what} at ({pose[0]:.0f}, {pose[1]:.0f}, {pose[2] % 360:.0f} deg); "
              f"ends at ({end[0]:.0f}, {end[1]:.0f}, {end[2] % 360:.0f} deg)", flush=True)
    pts, rects = v3_plan.footprint()
    print("arm 2 at DOCK2:", v3_plan.clearance(DOCK2, obs, pts, rects))
    return min(d1[0], d2[0])


PART_H = 28.0
LAYER = 0.5

# rack on arm 2's cabinet top, MiR-local (x, y); plates come in along local -y, jars along local +x
SEAT_Z = P.AMR_TOP + 8.0
PLATE_SEATS = [(255.0, -75.0), (255.0, -165.0)]      # 0: fresh plate waiting, 1: empty, takes the finished plate
JAR_SEATS = [(115.0, -75.0), (115.0, -165.0)]        # 0: clean jar waiting, 1: empty, takes the used jar
WAND_AT = (300.0, 60.0)                               # holster for the vacuum wand, nozzle down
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

    if dressed:
        try:
            dress_enclosure(sc, room, atomizer)
        except Exception as e:
            print(f"video4b: enclosure dressing failed ({e!r})", flush=True)

    def pw(p):
        return (PF @ np.r_[np.asarray(p, float), 1.0])[:3]

    def tl(p, a=(0, 1, 0), spin=0.0):
        """World tool pose at printer-frame point p, approaching along printer-frame direction a."""
        return PF @ P.tcp_frame(p, a, spin)

    hints = sc.__dict__.setdefault("hints", {})

    # ------------------------------------------------------------------------------------------ the arms
    a1 = robots.MobileArm(sc, "arm1", A1_START)
    a2 = robots.MobileArm(sc, "arm2", DOCK2)             # at its work spot while the cabinet's rack is laid out
    rb = a2.rb
    cab = a2.cab

    # ------------------------------------------------------------------------------------------ the container
    can = powdercan.add_can(sc, "can")
    sc.gmat["can"] = powdercan.HANDOFF_AT.copy()
    sc.alpha["can/powder"] = 0.0                       # PR 318's heap lies at the base; the pour is drawn below
    sc.group_of["can/handle"] = "can:lever"            # the valve lever turns on its stem
    sc.parent["can:lever"] = "can"
    sc.gmat["can:lever"] = np.eye(4)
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
    for key in ("A", "B"):
        sc.add(f"v4b/plate{key}", plate_mesh.copy(), plate_col, f"v4b:plate{key}", specular=0.5)
        hints[f"v4b/plate{key}"] = dict(metal=0.9, rough=0.38, emit=0.0, mat="al6061")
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
    regions = {"mid": loose.clip_box((-30.0, 30.0, -96.0, -27.0, -1.0, 40.0), invert=False).extract_surface().triangulate(),
               "left": loose.clip(normal=(1, 0, 0), origin=(0, 0, 0), invert=True).triangulate(),
               "right": loose.clip(normal=(1, 0, 0), origin=(0, 0, 0), invert=False).triangulate()}
    for k in ("left", "right"):          # the front-middle patch belongs to the middle lane
        m = regions[k]
        cc = m.cell_centers().points
        keep = ~((np.abs(cc[:, 0]) < 30.0) & (cc[:, 1] < -27.0))
        regions[k] = m.extract_cells(np.where(keep)[0]).extract_surface().triangulate()
    N_V = 22
    ys_v = np.linspace(-96.0, 96.0, N_V + 1)
    vac = {}
    for k, m in regions.items():
        lst = [m]
        for y in ys_v[1:]:
            c = m.clip(normal=(0, 1, 0), origin=(0, y, 0), invert=False)
            lst.append(c.triangulate() if c.n_cells else empty)
        vac[k] = lst
        sc.add(f"v4b/loose {k}", m, POW, "v4b:loose", specular=0.03, ambient=0.32, shown=False)
    sc.parent["v4b:loose"] = PROC

    def loose_show(a):
        for k in regions:
            sc.alpha[f"v4b/loose {k}"] = a

    def loose_scale(f):
        sc.gmat["v4b:loose"] = S((1.0, 1.0, max(f, 0.02)))

    def vacuumed(k, tip_y):
        i = int(np.clip(np.searchsorted(ys_v, tip_y + 6.0) - 1, 0, N_V))
        sc.set_mesh(f"v4b/loose {k}", vac[k][i])

    # ------------------------------------------------------------------------------------------ overflow jars
    for n in pr.names("Overflow jar (KF-40", "Overflow jar grip fin"):
        sc.alpha[n] = 0.0
    jar_mesh, jar_col = part_mesh("Overflow jar (KF-40")
    fin_mesh, fin_col = part_mesh("Overflow jar grip fin")
    JAR0 = np.array([94.0, -46.0, -129.0])              # the cup's base centre, printer frame
    for key in ("A", "B"):
        sc.add(f"v4b/jar{key}", jar_mesh.copy(), jar_col, f"v4b:jar{key}", specular=0.5)
        sc.add(f"v4b/jar{key} fin", fin_mesh.copy(), fin_col, f"v4b:jar{key}", specular=0.3)
    sc.parent["v4b:jarA"] = PROC
    sc.gmat["v4b:jarA"] = np.eye(4)
    # a jar on a rack seat: turned so its fin points to MiR-local -x (the arm comes in along +x)
    jar_seat = lambda s: T((s[0], s[1], SEAT_Z)) @ R((0, 0, 1), -90.0) @ T(-JAR0)    # noqa: E731
    sc.parent["v4b:jarB"] = cab
    sc.gmat["v4b:jarB"] = jar_seat(JAR_SEATS[0])

    # ------------------------------------------------------------------------------------------ the rack on arm 2
    rack = [box(205, 305, -215, -25, P.AMR_TOP - 20, SEAT_Z - 4)]
    for s in PLATE_SEATS:
        rack.append(ring(26.5, 31.0, SEAT_Z - 4, SEAT_Z + 3, s[0], s[1]))
        rack.append(cyl(26.5, SEAT_Z - 4, SEAT_Z, s[0], s[1]))
    rack.append(box(70, 160, -215, -25, P.AMR_TOP, SEAT_Z - 4))
    for s in JAR_SEATS:
        rack.append(ring(33.5, 38.0, SEAT_Z - 4, SEAT_Z + 6, s[0], s[1]))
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
    (wv, wf), wtip = eoat.wand_mesh()
    sc.add("v4b/wand", base.poly(wv, wf), (0.16, 0.17, 0.19), "v4b:wand", specular=0.35)
    sc.parent["v4b:wand"] = cab

    def cab_pt(p):
        """A MiR-local point -> world, for where arm 2 stands when it is called."""
        return (sc.world(a2.name) @ np.r_[np.asarray(p, float), 1.0])[:3]

    def cab_dir(d):
        return sc.world(a2.name)[:3, :3] @ np.asarray(d, float)

    # the wand stands nozzle down in a holster: its TCP frame has z down, the tube on the arm's far side
    wand_local = T((WAND_AT[0], WAND_AT[1], P.AMR_TOP + 250.0)) @ np.array([[1.0, 0, 0, 0], [0, -1.0, 0, 0], [0, 0, -1.0, 0], [0, 0, 0, 1.0]])
    sc.gmat["v4b:wand"] = wand_local
    wy = WAND_AT[1] - float(eoat.WAND["axis_y"])                        # the tube's axis, MiR-local y
    hol = merge([box(WAND_AT[0] - 32, WAND_AT[0] + 32, wy - 62, wy + 28, P.AMR_TOP - 20, P.AMR_TOP + 7),
                 box(WAND_AT[0] + 24, WAND_AT[0] + 32, wy - 8, wy + 8, P.AMR_TOP + 7, P.AMR_TOP + 135),
                 ring(20.0, 24.5, P.AMR_TOP + 120, P.AMR_TOP + 135, WAND_AT[0], wy)])
    sc.add("v4b/wand holster", hol, dark, "v4b:rack", specular=0.3)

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

    def J(Tw, secs, what="", also=None, cam=None, fov=None, plan=True, hold=0.0):
        try:
            up = rb.joint_to(Tw=Tw, check=plan and PLAN)
        except Exception as e:
            print(f"  !! {what}: {str(e)[:110]}; skipped", flush=True)
            up = None
        step(secs, base.both(up, also), cam=cam, fov=fov, hold=hold)
        check(Tw, what or "joint move")

    def Jq(q, secs, also=None, cam=None, fov=None, plan=True, hold=0.0):
        step(secs, base.both(rb.joint_to(q1=np.asarray(q, float), check=plan), also), cam=cam, fov=fov, hold=hold)

    def L(Tw, secs, what="", also=None, cam=None, fov=None, hold=0.0):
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
    GRIP_WAND = ur_arm.close_for(30.3)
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
    C_WIDE2 = cam_at((6700, -5700, 4500), (3300, -2600, 700))         # the same, nearer (still outside the enclosure)
    C_IN2 = cam_at((4050, -1350, 2150), (2500, -2150, 850))           # inside the enclosure, by its page-right wall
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
    C_RACK = cam_at((877, -1046, 1900), (1827, -2046, 1050))          # arm 2's cabinet rack, from the left
    C_JAR = cam_p((430, -620, 60), (80, -120, -50))
    C_END = cam_at((7600, -4600, 5600), (2200, -2900, 400))           # the room: the enclosure and the prep table

    # ============================================================================================ 1
    sc.cam = C_WIDE
    sc.view_angle = 40.0
    a2.set(A2_START)                                     # on its charger outside, arm folded
    camtest("V4B_CAMTEST0")
    if mark("arm 1 out to the multi-doser; arm 2 in to the printer"):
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

    tr1 = legs_track(a1, a1_legs(), on_move=lambda pose: room.push_strips(0, pose[:2]))
    tr2 = legs_track(a2, a2_legs(), on_move=lambda pose: room.push_strips(1, pose[:2]))
    room.rest_strips()
    # arm 1 backs out first; arm 2 leaves its charger when arm 1 is through the doorway (it reaches the page-right
    # doorway well after that): both drives shown 2.4x
    sp = 2.4
    t1_end = queue(tr1, 0.3, sp)
    t2_0 = 0.3 + sum(secs for _, secs in tr1[:2]) / sp
    t2_end = queue(tr2, t2_0, sp)
    near = {"d": 1e9}
    fp_pts, fp_rects = _footprint()

    def nearest(sc_):
        near["d"] = min(near["d"], _unit_gap(a1.pose, a2.pose, fp_pts, fp_rects))
    sc.frame_hooks.append(nearest)
    t_end = max(t1_end, t2_end)
    # outside: a slow push in while arm 1 backs out and arm 2 drives round to the page-right doorway; cut inside as
    # arm 2 comes through it; cut to the printer for its last metres (cuts, so the camera never flies through a panel)
    t_door = t2_0 + (tr2[0][1] + 0.55 * tr2[1][1]) / sp
    t_dock = max(t_door + 2.0, t2_end - 2.4)
    step(0.8, None)
    step(t_door - 0.8, None, cam=C_WIDE2, fov=40.0)
    cut(C_IN2, 44.0)
    step(t_dock - t_door, None)
    cut(C_FRONT, 38.0)
    step(max(t_end - t_dock, 0.6), None, hold=0.3)
    sc.frame_hooks.remove(nearest)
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
    # the container, by its valve lever
    Tcan0 = sc.world("can")
    g0 = powdercan.grasp(Tcan0)
    J(g0 @ T((0, 0, -110)), 2.2, "at the container's lever", also=rb.grip_to(can["open"]), cam=C_CAN, fov=40.0)
    L(g0, 0.6, "onto the lever")
    G(can["grip"])
    rb.grasp("can")
    L(T((0, 0, 190)) @ g0, 0.8, "container up")
    # valve-down on the funnel: the tool rolled half a turn about its own axis, the valve's face on the collar
    off = np.linalg.inv(g0) @ Tcan0                                   # the can's frame in the tool's
    gi = g0 @ R((0, 0, 1), 180.0)
    face = (gi @ off @ np.array([0.0, 0.0, 228.0, 1.0]))[:3]
    seat = np.array([port[0], port[1], zc1])
    g_dock = T(seat - face) @ gi
    lift0 = T((0, 0, 190)) @ g0
    # drawn back toward the aisle, upright, clear of the rack module's front (world y -2355 up to z 1437)
    via1 = T(np.array([2620.0, EDGE - 80.0, 1420.0]) - lift0[:3, 3]) @ lift0
    via2 = T(np.array([2560.0, EDGE + 120.0, 1450.0]) - g_dock[:3, 3]) @ g_dock @ R((0, 0, 1), -90.0)   # half turned
    J(via1, 1.3, "container back from the bench's end", plan=False)
    J(via2, 1.5, "container across, turning", cam=C_FILL, fov=38.0, plan=False)
    J(T((0, 0, 70)) @ g_dock, 1.5, "container over the funnel, valve down", plan=False)
    L(g_dock, 0.8, "valve onto the collar", cam=C_FILL2, fov=34.0)
    # open the valve: the lever turns a quarter on its stem (the can's -y axis through the lever's root)
    Wcan = sc.world("can")
    stem = (0.0, -94.0, 215.0)
    rb.release(None)
    sc.gmat["can"] = Wcan

    def lever(th):
        return R((0, 1, 0), th, stem)

    g_lev = rb.tcp_world()

    def turn(th0, th1):
        def pose(u):
            return Wcan @ lever(th0 + (th1 - th0) * u) @ np.linalg.inv(Wcan) @ g_lev
        def also(u):
            sc.gmat["can:lever"] = lever(th0 + (th1 - th0) * u)
        return pose, also

    pose, also = turn(0.0, 90.0)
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
    pose, also = turn(90.0, 0.0)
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
    # the reservoir back into the printer
    J(T((0, 120, 0)) @ rdock, 2.0, "back at the reservoir", also=rb.grip_to(OPEN), cam=C_FILL, fov=38.0)
    L(rdock, 0.5, "onto the tab")
    G(GRIP_FIN)
    rb.grasp(CART)
    L(T((0, 150, 0)) @ rdock, 0.7, "reservoir out of the dock")
    rin = T(PF[:3, :3] @ np.array([0, -125.0, 0])) @ rt0
    J(T(PF[:3, :3] @ np.array([0, -350.0, 0])) @ rt0, 2.0, "reservoir to the printer", cam=C_GUARD, fov=36.0)
    L(rin, 0.8, "onto the dovetail")
    rb.release(PROC)
    pr.set(cartridge=-125.0)
    L(rt0, 0.9, "reservoir home", also=pr.to(cartridge=0.0))
    G(OPEN)
    L(rt0 @ T((0, 0, -120)), 0.5, "off the tab")

    # ============================================================================================ 4
    if mark("guard door shut; argon purge"):
        return finish(sc, marks)
    J(hg1 @ T((0, 0, -110)), 1.3, "at the guard door's handle")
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

    def door_pose(u):
        th = 95.0 * u
        c = (R((1, 0, 0), th, (0.0, hy, hz)) @ np.r_[bar0, 1.0])[:3]
        M4 = Mbar.copy()
        M4[:3, 3] = c
        return PF @ M4
    follow(door_pose, 2.2, also=lambda u: pr.set(door=95.0 * u))
    G(OPEN)
    L(T(PF[:3, :3] @ np.array([0, -110.0, 0])) @ rb.tcp_world(), 0.5, "off the door's handle")

    # ============================================================================================ 7
    if mark("plate up; loose powder vacuumed away"):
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
    # the wand out of its holster
    Tw_w = sc.world("v4b:wand")
    J(T((0, 0, 60)) @ Tw_w, 1.6, "over the wand", also=rb.grip_to(OPEN), cam=C_RACK, fov=40.0)
    L(Tw_w, 0.5, "onto the wand's fin")
    G(GRIP_WAND)
    rb.grasp("v4b:wand")
    L(T((0, 0, 150)) @ Tw_w, 0.6, "wand up")
    tipv = np.asarray(wtip, float)                                        # the nozzle's tip in the tool frame

    def wand_at(x, y, z=6.0):
        """Tool pose with the wand level, pointing into the chamber, its nozzle tip at printer-frame (x, y, z). The
        wand is rolled 6 degrees about its own tube: with no roll, one of its axes stands exactly upright, and the
        Unreal export's Euler angles lose 0.1-0.2 mm near that (unreal/check.py, importer 'x forward')."""
        M4 = P.tcp_frame((0, 0, 0), (0, 1, 0), 6.0)
        M4[:3, 3] = np.array([x, y, z]) - M4[:3, :3] @ tipv
        return PF @ M4

    lanes = [("mid", 0.0, -30.0), ("left", -48.0, 88.0), ("right", 48.0, 88.0)]
    J(wand_at(0.0, -150.0), 1.8, "wand to the door", cam=C_SWAP, fov=32.0)
    for k, x, y_end in lanes:
        L(wand_at(x, -100.0), 0.5, f"wand to the {k} lane")
        p0, p1 = wand_at(x, -100.0), wand_at(x, y_end)
        up = rb.line_to(p1)

        def lane(u, k=k, y_end=y_end, up=up):
            up(u)
            vacuumed(k, -100.0 + (y_end + 100.0) * u)
        step(1.3 if k != "mid" else 0.7, lane)
        sc.alpha[f"v4b/loose {k}"] = 0.0
        L(p0, 0.6, "wand back")
    L(wand_at(0.0, -180.0), 0.5, "wand out")
    J(T((0, 0, 150)) @ Tw_w, 1.6, "wand to its holster", cam=C_RACK, fov=40.0)
    L(Tw_w, 0.6, "wand down")
    rb.release(cab)
    G(OPEN)
    L(T((0, 0, 80)) @ Tw_w, 0.4, "off the wand")

    # ============================================================================================ 8
    if mark("plate fingers on; plate out; fresh plate in"):
        return finish(sc, marks)
    cp = cap_pose()
    J(T((0, 0, 110)) @ cp, 1.5, "over the plate fingers", also=rb.grip_to(PLATE_OPEN))
    L(cp, 0.6, "into the plate fingers")
    caps(True)
    L(T((0, 0, 160)) @ cp, 0.6, "plate fingers on")

    def lips(p, yaw=0.0):
        """Tool pose with the plate fingers' lips centred on printer-frame point p, turned yaw about the vertical."""
        return PF @ R((0, 0, 1), yaw, (p[0], p[1], 0.0)) @ P.tcp_frame(p, (0, 1, 0), 0.0) @ OFF

    GZ = 3.0                                             # the rim groove's height over the floor with the plate at +8
    J(lips((0, -210, GZ + 30)), 1.8, "plate fingers at the door", cam=C_SWAP, fov=30.0)
    L(lips((0, -150, GZ)), 0.5, "down to the floor's level")
    def unxray():
        return base.both(*[fade([n], base_a[n]) for n in SHELL])

    L(lips((0, 0, GZ)), 0.9, "lips at the plate's rim", also=xray(SHELL, 0.12), cam=C_BAYO, fov=30.0)
    for k in range(2):                                   # the bayonet: two turns of 30 degrees
        G(PLATE_GRIP, 0.25)
        rb.grasp("v4b:plateA")
        follow(lambda u: lips((0, 0, GZ), 30.0 * u), 0.8)
        if k == 0:
            rb.release(PISTON)
            G(PLATE_OPEN, 0.25)
            follow(lambda u: lips((0, 0, GZ), 30.0 * (1.0 - u)), 0.6)
    L(lips((0, 0, GZ + 22), 30.0), 0.6, "plate up off the bayonet")
    follow(lambda u: lips((0, -240 * u, GZ + 22), 30.0 * (1.0 - u)), 1.4, also=unxray(), cam=C_SWAP, fov=30.0)
    # onto the rack: the plate's top face 10 mm over the seat, the tool level along MiR-local -y
    def seat_pose(s, dz=0.0):
        c = cab_pt((s[0], s[1], SEAT_Z + 10.0 - 5.0 + dz))               # the groove's centre: 5 mm under the top face
        return P.tcp_frame(c, tuple(cab_dir((0, -1, 0))), 0.0) @ OFF

    s1 = PLATE_SEATS[1]
    J(seat_pose(s1, 60.0), 2.0, "finished plate over the rack", cam=C_RACK, fov=38.0)
    L(seat_pose(s1), 0.6, "finished plate down")
    rb.release(cab)
    G(PLATE_OPEN, 0.25)
    L(T(cab_dir((0, 70, 0)) + np.array([0, 0, 40.0])) @ seat_pose(s1), 0.5, "off the finished plate")
    s0 = PLATE_SEATS[0]
    L(T(cab_dir((0, 70, 0)) + np.array([0, 0, 40.0])) @ seat_pose(s0), 0.6, "to the fresh plate")
    L(seat_pose(s0), 0.5, "onto the fresh plate")
    G(PLATE_GRIP, 0.25)
    rb.grasp("v4b:plateB")
    L(seat_pose(s0, 60.0), 0.5, "fresh plate up")
    J(lips((0, -240, GZ + 22)), 2.0, "fresh plate at the door", cam=C_SWAP, fov=30.0)
    L(lips((0, 0, GZ + 22)), 1.0, "fresh plate over the bayonet", also=xray(SHELL, 0.12), cam=C_BAYO, fov=30.0)
    L(lips((0, 0, GZ)), 0.5, "fresh plate down")
    for k in range(2):
        follow(lambda u: lips((0, 0, GZ), -30.0 * u), 0.8)
        rb.release(PISTON)
        G(PLATE_OPEN, 0.25)
        if k == 0:
            follow(lambda u: lips((0, 0, GZ), -30.0 * (1.0 - u)), 0.6)
            G(PLATE_GRIP, 0.25)
            rb.grasp("v4b:plateB")
    follow(lambda u: lips((0, -210 * u, GZ + 30 * u), -30.0 * (1.0 - u)), 1.2, also=unxray(), cam=C_SWAP, fov=30.0)
    step(0.8, pr.to(piston=0.0))
    J(T((0, 0, 160)) @ cp, 1.8, "back over the stand", cam=C_RACK, fov=38.0)
    L(cp, 0.6, "plate fingers into the stand")
    caps(False)
    L(T((0, 0, 110)) @ cp, 0.5, "plate fingers off")

    # ============================================================================================ 9
    if mark("overflow jar swapped; cover-slide drawer out and back"):
        return finish(sc, marks)
    jf = tl((121, -148, -95))
    J(jf @ T((0, 0, -110)), 1.8, "at the jar's fin", also=rb.grip_to(OPEN), cam=C_JAR, fov=34.0)
    L(jf, 0.5, "onto the fin")
    G(GRIP_FIN)
    rb.grasp("v4b:jarA")
    L(T((0, 0, -8)) @ jf, 0.3, "jar down off its flange")
    L(T(PF[:3, :3] @ np.array([0, -170.0, 0]) + np.array([0, 0, -8.0])) @ jf, 0.8, "jar out to the front")

    def jar_pose(s, dz=0.0):
        """Tool pose holding a jar's fin with the jar standing on rack seat s."""
        Wj = sc.world(cab) @ jar_seat(s)
        return T((0, 0, dz)) @ Wj @ np.linalg.inv(PF) @ jf

    J(jar_pose(JAR_SEATS[1], 70.0), 2.0, "used jar over the rack", cam=C_RACK, fov=38.0)
    L(jar_pose(JAR_SEATS[1]), 0.5, "used jar down")
    rb.release(cab)
    G(OPEN)
    L(T(cab_dir((-90, 0, 0))) @ jar_pose(JAR_SEATS[1]), 0.4, "off the used jar")
    L(T(cab_dir((-90, 0, 0))) @ jar_pose(JAR_SEATS[0]), 0.5, "to the clean jar")
    L(jar_pose(JAR_SEATS[0]), 0.4, "onto the clean jar's fin")
    G(GRIP_FIN)
    rb.grasp("v4b:jarB")
    L(jar_pose(JAR_SEATS[0], 70.0), 0.5, "clean jar up")
    J(T(PF[:3, :3] @ np.array([0, -170.0, 0]) + np.array([0, 0, -8.0])) @ jf, 2.0, "clean jar at the printer", cam=C_JAR, fov=34.0)
    L(T((0, 0, -8)) @ jf, 0.8, "clean jar in under the port")
    L(jf, 0.3, "clean jar up onto its flange")
    rb.release(PROC)
    G(OPEN)
    L(jf @ T((0, 0, -110)), 0.5, "off the fin")
    # the cover-slide drawer: pulled out by its tab, pushed back
    dt = tl((0, -127, 127), spin=90.0)
    J(dt @ T((0, 0, -100)), 1.5, "at the drawer's tab", cam=C_DOOR, fov=34.0)
    L(dt, 0.5, "onto the drawer's tab")
    G(ur_arm.close_for(18.3))
    L(T(PF[:3, :3] @ np.array([0, -120.0, 0])) @ dt, 0.9, "drawer out", also=pr.to(drawer=-120.0), hold=0.7)
    L(dt, 0.9, "drawer in", also=pr.to(drawer=0.0))
    G(OPEN)
    L(dt @ T((0, 0, -100)), 0.5, "off the drawer")

    # ============================================================================================ 10
    if mark("doors shut; the room"):
        return finish(sc, marks)
    Jq(PARK, 1.6, also=pr.to(door=0.0), cam=C_FRONT, fov=38.0)
    J(hg1 @ T((0, 0, -110)), 1.3, "at the guard door's handle")
    L(hg1, 0.5, "onto the handle")
    G(GRIP_BAR)
    L(hg0, 1.5, "guard door shut", also=pr.to(gdoor=0.0))
    G(OPEN)
    L(hg0 @ T((0, 0, -HG0_BACK)), 0.5, "off the handle")
    a1.set(A1_SPOT)
    room.rest_strips()
    Jq(PARK, 1.8)
    cut(C_END, 42.0)
    step(3.0, None)
    camtest("V4B_CAMTEST")
    mark("end")
    return finish(sc, marks)


def dress_enclosure(sc, room, atomizer):
    """The enclosure as video4a leaves it: PR 318's rePowder at the atomizer's spot, its container gone (it stands on
    the printer's bench in this half), and the multi-doser on the prep table, which the shared set has turned round
    and stood outside the enclosure (stage.PREP_AT); video4a places the rig the same way. The loose items that stood
    in the MiRs' way are moved by the shared set (stage.AISLE_PROPS)."""
    atom = atomizer.Atomizer(sc, room, effects=False)
    for n in list(sc.actors):
        if sc.group_of.get(n) == atom.container_group:
            sc.alpha[n] = 0.0
    # the rack of ready crucibles on the prep table, as video4a draws it (its RACK_X, RACK_Y, RACK_T), less the one
    # this cycle took (video4a's crucible 3, now in the furnace)
    table = room.station("doser")["elev"]
    rack_x, rack_y, rack_t = (1520.0, 1625.0, 1730.0, 1835.0), -2450.0, 15.0
    rack = pv.Box(bounds=(rack_x[0] - 60, rack_x[-1] + 60, rack_y - 60, rack_y + 60, table, table + rack_t)).triangulate()
    sc.add("v4b/crucible rack", rack, (0.72, 0.74, 0.77), "v4b:crucibles", specular=0.4)
    sc.parent["v4b:crucibles"] = room.group
    sc.gmat["v4b:crucibles"] = stage.PREP_AT
    cr_mesh = atom.crucible_mesh()
    for k, x in enumerate(rack_x[:3]):
        grp = f"v4b:cr{k}"
        sc.add(f"v4b/crucible{k}", cr_mesh.copy(), atomizer.M.GRAPHITE, grp,
               specular=0.25)
        sc.gmat[grp] = stage.PREP_AT @ T((x, rack_y, table + rack_t))
        sc.parent[grp] = room.group
    try:
        import carousel as CA
        CA.STATION = "pan"
        CA.SEAT_Z = 160.0
        CA.PORT = (-8.0, 75.0, 100.0, 300.0)
        dx, dy = room.station("doser")["xy"]                          # PR 441's spot, before the table was moved
        table = room.station("doser")["elev"]
        sc.gmat["md"] = stage.PREP_AT @ T((dx, -2822.0, table)) @ R((0, 0, 1), 180.0)
        sc.parent["md"] = room.group
        CA.Carousel(sc, "md", shuttle=1.0)
    except Exception as e:
        print(f"video4b: the multi-doser did not load ({e!r}); the prep table stands empty", flush=True)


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
