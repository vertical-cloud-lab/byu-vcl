"""Video 4, second half: one iteration of the cycle at the desktop LPBF printer.

    cd lpbf-videos; export PATH=/tmp/bin:$PATH
    xvfb-run -a -s "-screen 0 1920x1080x24" python video4b_print.py          # -> out/clean/video4b_print.mp4
    VIZ3D_SIZE=640x360 VIZ3D_FPS=10 ...                                         # a draft

Text-free. It starts where video4a_powder.py ends: the rePowder's container stands on the island beside the
printer (lpbfvid.powdercan.HANDOFF_AT), arm 1 has backed away, arm 2 waits at the printer.

   1  arm 1 drives back to the multi-doser; arm 2 moves up to the printer
   2  arm 2 slides the guard door open and takes the printer's reservoir out on its dovetail
   3  the reservoir goes into a fill dock on the island's edge; the container is turned valve-down onto the
      dock's funnel, the valve is opened and the powder runs across; container back, reservoir back in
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
EDGE = stage.ISLAND_EDGE_Y

NOTES = [
    "Powder hand-off. Nothing in the repos designs how powder gets from the atomizer's container into the printer's "
    "reservoir (DAL PR 266 fills reservoirs by hand in a glovebox). Drawn here: a fill dock clamped to the island's "
    "front edge, a copy of the printer's dovetail dock under a funnel; arm 2 turns the container valve-down onto the "
    "funnel and opens its valve. The dock, the funnel and the valve-down pour are assumptions.",
    "The container is carried by its valve lever, as video4a and PR 318 do (PR 318 notes the lever is not a lifting point).",
    "Arm 2 stands 720 mm off the island's edge, 400 mm right of stage.PRINTER_DOCK: from PRINTER_DOCK the guard-door "
    "handle is too close to the arm's base for a level grasp, and the container is out of reach.",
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
DOCK2 = (stage.PRINTER_DOCK[0] + 400.0, EDGE + 720.0, 180.0)        # where arm 2 works
A1_START = (float(powdercan.HANDOFF[0]), EDGE + 634.0 + 900.0, 270.0)   # where video4a leaves arm 1
A1_SPOT = (2180.0, -1640.0, 180.0)                                   # video4a's stop at the multi-doser
BR = np.array([3640.0, EDGE + 70.0, 922.0])                           # fill dock: the reservoir's base centre when docked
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
    a2 = robots.MobileArm(sc, "arm2", stage.PRINTER_DOCK)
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
    dock = merge([box(bx - 40, bx + 40, EDGE - 45, EDGE + 8, 910, 916), box(bx - 40, bx + 40, EDGE, EDGE + 8, 850, 916),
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
    Mw = sc.world(a2.name)                                               # the MiR's frame now (at PRINTER_DOCK)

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
    C_WIDE = cam_at((2700, -3350, 2700), (4350, -5750, 950))
    C_FRONT = cam_at((2950, -4250, 2050), (4050, -5900, 1150))
    C_GUARD = cam_at((3350, -4700, 1750), (4150, -5950, 1230))
    C_FILL = cam_at((2850, -5050, 1560), (3780, -5850, 1090))
    C_FILL2 = cam_at((3000, -5250, 1350), (3660, -5850, 1050))
    C_CAN = cam_at((4500, -4300, 1900), (4950, -5950, 1100))
    C_IN = cam_p((265, -470, 300), (-5, 0, 22))
    C_TOP = cam_p((150, -235, 250), (-5, 5, 8))
    C_XRAY = cam_p((330, -560, 62), (0, 0, -8))
    C_DOOR = cam_p((430, -640, 330), (20, -150, 30))
    C_SWAP = cam_p((300, -520, 300), (0, -60, 25))
    # the bayonet turns: higher and further left than C_SWAP, over the arm's wrist (from C_SWAP the wrist filled the
    # frame for three seconds), looking down through the shell, which turns see-through as it does for the build
    C_BAYO = cam_p((160, -380, 300), (0, -30, 8))
    C_RACK = cam_at((3300, -4500, 1900), (4250, -5500, 1050))
    C_JAR = cam_p((430, -620, 60), (80, -120, -50))
    C_END = cam_at((6900, -7300, 4300), (3500, -3900, 500))

    # ============================================================================================ 1
    sc.cam = C_WIDE
    sc.view_angle = 40.0
    if mark("arm 1 drives back to the multi-doser; arm 2 moves up"):
        return finish(sc, marks)

    def a1_strips(pose):
        room.push_strips(0, pose[:2])

    up1, secs1 = a1.route([(3340.0, -3700.0), (3340.0, A1_SPOT[1]), A1_SPOT[:2]], end_heading=A1_SPOT[2], on_move=a1_strips)
    background(lambda u: up1(base.ease(u)), secs1 / 1.6)                 # shown at 1.6x
    step(1.6, None)
    up, secs = a2.route([DOCK2[:2]], end_heading=DOCK2[2], reverse_first=True)
    step(secs / 1.3, up, cam=C_FRONT, fov=38.0)

    # ============================================================================================ 2
    if mark("guard door open; reservoir out"):
        return finish(sc, marks)
    hg0, hg1 = tl((-312, -318.5, 105)), tl((-312 + 515, -318.5, 105))
    J(hg0 @ T((0, 0, -110)), 1.5, "at the guard door's handle", also=rb.grip_to(OPEN), cam=C_GUARD, fov=36.0)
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
    via1 = T(np.array([4750.0, EDGE + 330.0, 1400.0]) - lift0[:3, 3]) @ lift0                      # drawn back toward the arm, upright
    via2 = T(np.array([4050.0, EDGE + 330.0, 1400.0]) - g_dock[:3, 3]) @ g_dock @ R((0, 0, 1), -90.0)   # half turned
    J(via1, 1.3, "container back from the island", plan=False)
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
    L(hg0 @ T((0, 0, -110)), 0.5, "off the handle")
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
    J(hg0 @ T((0, 0, -110)), 1.3, "at the guard door's handle", also=rb.grip_to(OPEN))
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
        """Tool pose with the wand level, pointing into the chamber, its nozzle tip at printer-frame (x, y, z)."""
        M4 = P.tcp_frame((0, 0, 0), (0, 1, 0), 0.0)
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
    L(hg0 @ T((0, 0, -110)), 0.5, "off the handle")
    a1.set(A1_SPOT)
    room.rest_strips()
    Jq(PARK, 1.8, cam=C_END, fov=34.0)
    step(2.5, None)
    mark("end")
    return finish(sc, marks)


def dress_enclosure(sc, room, atomizer):
    """The enclosure as video4a leaves it: PR 318's rePowder at the atomizer's spot and its multi-doser on the prep
    table, the two loose items video4a moves out of the MiR's lane moved the same way."""
    import alloy_atomize as AA
    atom = atomizer.Atomizer(sc, room, effects=False)
    for n in list(sc.actors):                                  # the container is on the island in this half
        if sc.group_of.get(n) == atom.container_group:
            sc.alpha[n] = 0.0

    def move_prop(tag, M4):
        grp = f"v4a:{tag}"
        for n in room.names.get(tag, []):
            sc.group_of[n] = grp
        sc.parent[grp] = room.group
        sc.gmat[grp] = M4
    cx, cy = room.ft(12.0, 8.0)
    move_prop("prop:5:chair", T((830.0, -1130.0, 0.0)) @ R((0, 0, 1), -20.0) @ T((-cx, -cy, 0.0)))
    bx, by = room.ft(13.0, 6.9)
    move_prop("prop:6:trash", T((1130.0 - bx, -2790.0 - by, 0.0)))
    try:
        import carousel as CA
        CA.STATION = "pan"
        CA.SEAT_Z = 160.0
        CA.PORT = (-8.0, 75.0, 100.0, 300.0)
        dx, dy = room.station("doser")["xy"]
        table = room.station("doser")["elev"]
        sc.gmat["md"] = T((dx, -2822.0, table)) @ R((0, 0, 1), 180.0)
        sc.parent["md"] = room.group
        CA.Carousel(sc, "md", shuttle=1.0)
    except Exception as e:
        print(f"video4b: the multi-doser did not load ({e!r}); the prep table stands empty", flush=True)


def finish(sc, marks):
    sc.save()
    print("\nbeats:")
    for n, label, t in marks:
        print(f"  {n:2d}  {t:6.1f} s  {label}")
    print("\nassumed or simplified:")
    for s in NOTES:
        print("  -", s)


if __name__ == "__main__":
    main()
