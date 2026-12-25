"""Scaling up (#303, PR #318, round 8): the alloy that passed the route goes to a large-format printer that builds real
aerospace parts, and to a robot DED cell that repairs real ship parts.

    VIZ3D_FPS=8 xvfb-run --server-num=17 -a python3 scaleup.py          # -> out/scaleup.{gif,json}, out/mp4/scaleup.mp4,
                                                                         #    out/scaleup_still.png
    PREVIEW=1 xvfb-run --server-num=17 -a python3 scaleup.py             # the last frame of each step -> /tmp

The machines are ``r8_scale.py``'s: an EOS M 400-4 (laser powder-bed fusion, 400 x 400 x 400 mm, four 400 W lasers) and
a Meltio Robot Cell with its Blue Laser Engine (wire-laser DED, 1 kW at 450 nm, an ABB robot and a two-axis positioner
rated for 500 kg), with the lab's own InssTek MX-Lab beside them for scale (``instruments_lab.ded``). Since round 21
V2 (#516) they stand where the lab's floor puts them (``r8_scale.FLOOR_PLACEMENT``: the south row's two ends, 18.9 m
apart, the MX-Lab in the row between), with the south half of the lab round them and its safety props (``lab_floor``);
``SCALEUP_FLOOR=0`` draws round 16's plain floor with the three side by side.

The two jobs are real ones with public figures (``r8_scale.SOURCES``): the build of EOS's RUAG Space case study, two
Sentinel-1 antenna brackets and 30 tensile specimens in AlSi10Mg (the brackets' shape is ours: RUAG's isn't public),
and a nickel aluminium bronze propeller after the WAAMpeller of Damen and RAMLAB (1350 mm, about 400 kg; the blade
geometry is a standard-series estimate, the damage and the beads illustrative). The build grows by cutting the parts'
meshes at the layer height every frame; the repair's beads appear segment by segment as the robot lays them, on the
cell's own timeline (``r8_scale.repair_program``).

No UR arm moves here, so there is nothing for ``ARM_AUDIT``; the cell's robot is checked against the blade by
``check_head()`` (the head's least clearance to the propeller over the whole program, printed when the chapter runs).
"""
from __future__ import annotations

import math
import os
import types

import numpy as np
import pyvista as pv
from PIL import ImageDraw

import r8_scale as S8
import scene
import tour
from scene import FPS, PREVIEW, Scene, T, R, font, window

scene.GIF_FPS = 5                    # a ~2 min GIF under 4.9 MB: 5 fps at 640 x 360 (the MP4 keeps every frame)
scene.GIF_SIZE = (640, 360)

TITLE = "Scaling up: large-format printing and ship-part repair"
XC = 5500.0                  # the Meltio cell's centre, right of the EOS
XD = -3400.0                 # the MX-Lab, left of it, for scale
# round 21 V2 (#516): straight out from the chamber door (dx was 1250, to the door's right). On the lab's floor the EOS's
# B570 and its kits stand 290 mm right of the cart's way out and the 680R beyond them (safety.PLACES); at dx 1250 the
# cart parked on the 680R and swept through the B570's post on the way
SAW = dict(dx=0.0, dy=-1800.0, dz=-90.0, table=(900.0, 700.0, 900.0))   # the plate's last offset: onto the saw table
BR_SHIFT = 325.0             # the cut brackets, turned 90 degrees, to the saw table's right-hand margin (see eos_apply)
# Round 8, continuation 2: the plate rides on a lift table cart (a scissor lift on casters, our stand-in for the
# operator's plate trolley) instead of floating 1.3 m from the door to the saw. Its top is the saw table's 900 x 700.
# It brings the plate to the door, follows it down while it is slid across onto the deck, rolls aside for the build,
# comes back, takes the plate as it slides out, and rolls it to the saw position, lowering to 900 mm. Assumed sizes.
# round 21 V2: it parks straight back from the door (park was (1700, -600), aside to the right; see SAW)
# round 21 merge (#318): it comes in from 700 mm out, not 1500, and parks 1200 mm back, not 1300. On the merged floor
# V3's lift bay (point_of_use_batch.py) has its taped back edge at y -7900, behind the cart's way out: from 1500 mm the
# cart started with its center at y -7614, inside the bay, the drop-zone kit's corner stanchion through it and its
# handle across the chain. Its handle (404 mm behind its center) now starts at y -8010 and parks at -7935, south of the
# tape; the saw position (-8614) is as it was
CART = dict(top=(900.0, 700.0, 40.0), base=(860.0, 660.0), base_z=(90.0, 150.0), wheel_r=45.0, bar=1000.0,
            bar_r=16.0, park=(0.0, -1200.0), arrive=700.0)

# powder: the lab's figures (alloy_atomize.K7M2Q9, MIDI_BUILDS) and the EOS bed, an estimate
RUN_FINES_G = 187.973        # DAL #219: one rePowder run, < 63 um (1079.886 g charged)
MIDI_BUILD_G = 440.0         # the lab's planning figure for an Aconity MIDI build
BULK = 1.4                   # g/cm3, AlSi10Mg powder bed (an estimate)
EOS_BED_G = 400.0 * 400.0 * S8.EOS["Hb"] / 1000.0 * BULK


def check_head(cell_inst, tl, n=400) -> float:
    """The least distance (mm) from the printhead's box and nozzle to the propeller's points over the program."""
    prop = cell_inst.meshes["prop"][0][0]
    pts = np.asarray(prop.points)
    bx, by, zs, Lt = S8._cell_k()
    worst = 1e9
    T_ = tl.t[-1]
    for v in np.linspace(0.0, 1.0, n):
        q = [float(np.interp(v * T_, tl.t, [s["q"][i] for s in tl.states])) for i in range(4)]
        tilt = float(np.interp(v * T_, tl.t, [s["tilt"] for s in tl.states]))
        M = S8.prop_mount(tilt) @ np.linalg.inv(S8.prop_mount(0.0))
        P = pts @ M[:3, :3].T + M[:3, 3]
        fk = S8.robot_fk(q)
        tip = fk["tip"]
        c = S8.CELL
        # the head box: 262 x 272, from 90 mm over the nozzle's tip to the flange (it stays vertical)
        z0 = tip[2] + c["stand"] + 90.0
        near = P[(np.abs(P[:, 0] - tip[0]) < 400) & (np.abs(P[:, 1] - tip[1]) < 400)]
        if len(near):
            dx = np.maximum(np.abs(near[:, 0] - tip[0]) - 131, 0)
            dy = np.maximum(np.abs(near[:, 1] - tip[1]) - 136, 0)
            dz = np.maximum(z0 - near[:, 2], 0)
            worst = min(worst, float(np.sqrt(dx ** 2 + dy ** 2 + dz ** 2).min()))
    return worst


def cart_parts(h: float) -> dict:
    """The lift table cart in its own frame (origin on the floor under the top's centre), its top surface at h:
    {name: mesh}. The scissor's bars keep their length (CART['bar']); their feet slide as the top rises."""
    c = CART
    tw_, td_, tt = c["top"]
    bw, bd = c["base"]
    z0, z1 = c["base_z"]
    rise = max(h - tt - z1, 50.0)
    sp = math.sqrt(max(c["bar"] ** 2 - rise ** 2, 0.0))          # the X's spread along y
    bars = []
    for x in (-bw / 2 + 40, bw / 2 - 40):
        for ya, yb_ in ((-sp / 2, sp / 2), (sp / 2, -sp / 2)):
            bars.append(pv.Line((x, ya, z1), (x, yb_, h - tt)).tube(radius=c["bar_r"], n_sides=10))
    scissor = bars[0].merge(bars[1:])
    top = pv.Box(bounds=(-tw_ / 2, tw_ / 2, -td_ / 2, td_ / 2, h - tt, h))
    return {"top": top, "scissor": scissor}


def cart_static() -> dict:
    """The parts that don't move: the base frame, four casters, the push handle behind the top."""
    c = CART
    bw, bd = c["base"]
    z0, z1 = c["base_z"]
    tw_, td_, _ = c["top"]
    base = pv.Box(bounds=(-bw / 2, bw / 2, -bd / 2, bd / 2, z0, z1))
    wheels = None
    for x in (-bw / 2 + 60, bw / 2 - 60):
        for y in (-bd / 2 + 60, bd / 2 - 60):
            w = pv.Cylinder(center=(x, y, c["wheel_r"]), direction=(1, 0, 0), radius=c["wheel_r"], height=30,
                            resolution=20).triangulate()
            fork = pv.Box(bounds=(x - 22, x + 22, y - 12, y + 12, c["wheel_r"], z0))
            w = w.merge(fork.triangulate())
            wheels = w if wheels is None else wheels.merge(w)
    yh = -td_ / 2 - 40.0                                   # behind the top, clear of it at any height
    handle = None
    for x in (-bw / 2 + 50, bw / 2 - 50):
        post = pv.Box(bounds=(x - 12, x + 12, yh - 12, yh + 12, z1, 1000.0)).triangulate()
        handle = post if handle is None else handle.merge(post)
    handle = handle.merge(pv.Cylinder(center=(0, yh, 1000.0), direction=(1, 0, 0), radius=14, height=bw - 76,
                                      resolution=16).triangulate())
    base = base.merge(pv.Box(bounds=(-bw / 2, bw / 2, yh - 14, -bd / 2, z0, z1)).triangulate())
    return {"base": base, "wheels": wheels, "handle": handle}


# ================================================================================ on the lab's floor (round 21 V2)
# Round 21, render run V2 (#516; the 2026-12-05 integration plan): the clip on the lab's floor, the machines where
# setup_lab.build puts them (r8_scale.FLOOR_PLACEMENT: the EOS at the south row's west end, the cell at its east end,
# 18.9 m apart; the MX-Lab is the lab's "ded" in the row between them), with the safety props round them. The clip
# keeps the EOS's own frame, so its cart, saw and cameras are as they were; the lab is drawn in it (Mi). Both machines
# stand turned 180 deg in the south row, so the cell is a translation from the EOS. SCALEUP_FLOOR=0 for round 16's
# plain floor, the machines side by side.
ON_FLOOR = os.environ.get("SCALEUP_FLOOR", "1") != "0"
SOUTH = ("instron_floor", "instron_small", "fumehood", "wire_edm")   # the south row's others; "ded" is the clip's own
LAB_BOX = (-12900.0, 12900.0, -12900.0, -5400.0)     # the props: the lab's south half, to the aisle's south edge


def floor_matrices(data) -> dict:
    """{key: the machine's own frame -> the lab's world}, as setup_lab.build places it (warehouse.place on FLOOR_PLAN)."""
    import setup_lab as SL
    import warehouse as W
    SL.merge_r8()
    SL.use_floor_plan()
    out = {}
    for k in ("eos_m400", "meltio_cell", "ded") + SOUTH:
        if k in data:
            cx, row, turn, _ = W.STATIONS[k]
            out[k] = W.place(data[k][0].bbox(), cx, W.Y_FACE_S - W.SETBACK.get(k, 0.0), row, turn)
    return out


def lab_floor(sc, Mi, data, M) -> None:
    """The lab's south half in the EOS's frame (Mi: the lab's world -> it): the floor out to the walls and the walls south
    of the aisle (the whole-lab scene draws none; here they are the shots' background), the racking, the aisle's tape,
    the south row's other machines with their dock tape and target posts, the chargers, the cup-and-plug machining cell,
    the BN coating station, and the lab's floor props there (lab_props.py), with the units hung on what this scene
    draws: the fume hood's (its splash board, e-stop, cases and ABC), rack E's ABC and H2 horn/strobe, the south wall's
    horn/strobe and the gallery glazing in the west wall, and the viewing bay's stanchions."""
    import atom_bn_station as BN
    import lab_props
    import machining as MA
    import machining_cell as MC
    import point_of_use as PU
    import point_of_use_batch as PB
    import props as P
    import safety as S
    import safety_other as SO
    import setup_lab as SL
    import warehouse as W

    def put(name, mesh, col, group="lab", **kw):
        sc.add(f"lab/{name}", mesh.transform(Mi, inplace=False), col, group, **kw)

    def by_mat(name, parts, M_):
        merged: dict = {}
        for _, (mesh, mat) in parts.items():
            merged.setdefault(mat, []).append(mesh.transform(M_, inplace=False))
        for mat, ms in merged.items():
            put(f"{name} {mat}", W._merge(ms), S.colour(mat), specular=S.MATS[mat][4])

    x0, x1, y0, y1 = PB.WALL_W, PB.WALL_E, PB.WALL_S, W.Y_FACE_N
    put("floor", W._box(x0, y0, -25, x1, y1, -1), W.FLOOR_C, ambient=0.9, diffuse=0.15, specular=0.0,
        smooth_shading=False)
    gy0, gy1 = -7790.0 - (PB.RACK_BAY - 76.0) / 2, -7790.0 + (PB.RACK_BAY - 76.0) / 2   # the gallery glazing's gap
    PB._mats()
    walls = [W._box(x0 - 60, y0 - 60, 0, x1 + 60, y0, 3600),               # warehouse._box: (x0, y0, z0, x1, y1, z1)
             W._box(x0 - 60, y0, 0, x0, gy0, 3600), W._box(x0 - 60, gy1, 0, x0, W.AISLE[0], 3600),
             W._box(x1, y0, 0, x1 + 60, W.AISLE[0], 3600)]
    put("walls", W._merge(walls), S.colour("sb_wall"), specular=0.05)
    for nm, (mesh, col) in W.racking().items():
        put(nm, mesh, col, specular=0.1)
    lines = [W._box(W.X_END[0], y - 37.5, 0, W.X_END[1], y + 37.5, 1.5) for y in W.AISLE]
    put("aisle tape", W._merge(lines), W.TAPE_Y, specular=0.0, ambient=0.5)
    yc = (W.AISLE[0] + W.AISLE[1]) / 2
    put("aisle dashes", W._merge([W._box(x, yc - 25, 0, x + 600, yc + 25, 1.5)
                                  for x in np.arange(W.X_END[0] + 300, W.X_END[1] - 600, 1200)]), W.TAPE_W,
        specular=0.0, ambient=0.5)
    # the south row's other machines, as warehouse.Floor._stations places them; the fume hood's waste station in it
    for k in SOUTH:
        if k not in data or k not in M:
            continue
        inst, ents = data[k]
        rig = tour.Rig(sc, inst, ents, f"lab_{k}:", at=Mi @ M[k])
        for piece in [pc for pc in rig.names if pc in inst.props]:
            for nm in rig.names.pop(piece):
                sc.alpha[nm] = 0.0
        bb = inst.bbox()
        c = (Mi @ M[k] @ np.array([(bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2, 0.0, 1.0]))[:2]
        w, d = bb[1] - bb[0], bb[3] - bb[2]
        tour.contact_shadow(sc, (c[0] - w / 2, c[0] + w / 2, c[1] - d / 2, c[1] + d / 2), name=f"shadow {k}")
    if "fumehood" in M:
        for nm, (mesh, col, op) in SL.waste_parts().items():
            sc.add(f"lab/waste/{nm}", mesh, col, "lab_waste", opacity=op, specular=0.2)
        sc.parent["lab_waste"] = "lab_fumehood:body"
        sc.gmat["lab_waste"] = np.eye(4)
    # the machining cell (setup_lab: machining_cell.lab_parts at machining.FLOOR) and the BN coating station
    for nm, (mesh, col, op) in MC.lab_parts().items():
        sc.add(f"lab/mcell/{nm}", mesh, col, "lab_mcell", opacity=op, specular=0.2)
    sc.gmat["lab_mcell"] = Mi @ T((MA.FLOOR["x"], MA.FLOOR["y"], 0.0)) @ R((0, 0, 1), MA.FLOOR["turn"])
    for nm, (mesh, col, op) in BN.lab_parts().items():
        sc.add(f"lab/bn/{nm}", mesh, col, "lab_bn", opacity=op, specular=0.3)
    sc.gmat["lab_bn"] = Mi @ BN.floor_matrix()
    BN.add_hood(sc, parent="lab_bn", prefix="lab_bnhood:")
    # the chargers (warehouse.Floor._chargers, and floor-cleaning unit 3's: setup_lab), their MiR250s out at work
    import floor_cleaning as FC
    for i, x in enumerate(list(W.CHARGERS) + [(FC.BAY["charger"][0] + FC.BAY["charger"][1]) / 2]):
        Mc = T((x, W.Y_FACE_S + (W.CHARGER["D_plate"] - W.CHARGER["D"]), 0))
        for nm, (mesh, col) in W.charger_mesh().items():
            put(f"charger{i} {nm}", mesh.transform(Mc, inplace=False), col, **(dict(ambient=0.8) if "led" in nm else {}))
        put(f"charger{i} bay tape", W.tape_rect(x, W.Y_FACE_S + 20.0 + P.MIR["L"] / 2, P.MIR["W"] + 140,
                                                P.MIR["L"] + 140, t=50.0), W.TAPE_W, specular=0.0, ambient=0.5)
    # the south row's docks and target posts (setup_lab.Floor._tape: each post's tag id is its dock's index), and MiR 1's
    # two stops at the BN coating station
    docks, posts, blacks, whites = [], [], [], []
    for ident, key in enumerate(k for k in W.STATIONS if k not in SL.NO_DOCK):
        if W.STATIONS[key][1] != "S":
            continue
        x, y, hd = W.dock_pose(key)
        docks.append(W.tape_rect(x, y, P.MIR["L"] + 140, P.MIR["W"] + 140, t=50.0, ang=hd))
        if key in SL.SHARED_POST:
            continue
        tx, ty = W.target_xy(key)
        posts.append(pv.Cylinder(center=(tx, ty, W.TARGET_Z / 2), direction=(0, 0, 1), radius=25, height=W.TARGET_Z,
                                 resolution=20).triangulate())
        posts.append(W._box(tx - 150, ty - 150, 0, tx + 150, ty + 150, 12))
        b, w = W.tag(ident=ident)
        blacks.append(b.translate((tx, ty, W.TARGET_Z), inplace=False))
        whites.append(w.translate((tx, ty, W.TARGET_Z), inplace=False))
    docks += [W.tape_rect(x, y, P.MIR["L"] + 140, P.MIR["W"] + 140, t=50.0, ang=hd) for x, y, hd in
              BN.floor_spots().values()]
    put("dock tape", W._merge(docks), W.TAPE_W, specular=0.0, ambient=0.5)
    put("target posts", W._merge(posts), (0.45, 0.46, 0.48))
    put("target black", W._merge(blacks), (0.05, 0.05, 0.06), specular=0.0)
    put("target white", W._merge(whites), (0.98, 0.98, 0.98), specular=0.0, ambient=0.6)
    # the floor props (as every own-floor clip draws them), then what hangs on what this scene draws
    lab_props.add(sc, lab_props.box(*LAB_BOX), group="labprops", M=Mi)
    keep = lab_props.box(*LAB_BOX)
    for key, e in PB.ENTRIES.items():
        hung = e["kind"] in ("hornstrobe", "glazing", "abcwall") or (e["kind"] == "wallcase" and not e.get("post"))
        if e["kind"] == "stanchions":
            by_mat(key, PB.BUILDERS["stanchions"](e), np.eye(4))
        elif hung and keep(e["x"], e["y"]):
            by_mat(key, PB.BUILDERS[e["kind"]](e), T((e["x"], e["y"], 0.0)) @ SO._rot(e["face"]))
    for key, v in PU.ITEMS.items():
        if v[0] in ("wallboard", "wallestop") and keep(v[1], v[2]):
            by_mat(key, PU.props(v[0], v[5]), T((v[1], v[2], 0.0)) @ SO._rot(v[3]))
    for st, kind, x, y, face, _, ex in SO.PLACES:
        if kind == "abc" and keep(x, y):
            by_mat(f"{st} abc", SO.rack_parts(), T((x, y, 0.0)) @ SO._rot(face))


def main():
    data = tour.load(["eos_m400", "meltio_cell"] + (list(SOUTH) if ON_FLOOR else []))
    mx = tour.CACHE / "scaleup_mxlab.pkl"        # the MX-Lab alone: instruments_lab's whole cache is 78 MB
    if mx.exists():
        import pickle
        data["ded"] = pickle.loads(mx.read_bytes())
    else:
        data.update(tour.load(["ded"]))
    eos_i, eos_e = data["eos_m400"]
    if ON_FLOOR:
        # round 21 V2 (#516): the plate rides in 60 mm over its place, not round 8's 160 (r8_scale's load path, which
        # its own clip keeps). The cart's top carries it at that height, and on the lab's floor it comes to the door
        # beside the EOS's kit board, whose 420 mm arm off the B570's post reaches to 9.5 mm inside the cart's
        # 900 mm width: at 160 the top met the board's lower edge (1,120 mm) for 10 frames (the movers audit, 12 mm
        # deep). At 60 it stays under 1,050 mm, 70 mm below the board, which is out of the way of anything lower (as
        # mcell_route_check counts only props that start under the mover's top). The plate still clears the chamber's
        # sill (930 mm) by 100 mm at the door
        import dataclasses
        eos_i.joints["load"] = dataclasses.replace(
            eos_i.joints["load"], path=((0, -1300, 60), (0, -900, 50), (0, -420, 40), (0, 0, 30), (0, 0, 0)))
    cell_i, cell_e = data["meltio_cell"]
    sc = Scene("scaleup", TITLE)
    sc.intro = 1.0
    # where the cell and the MX-Lab stand, in the EOS's frame: side by side on round 16's plain floor; on the lab's
    # floor where setup_lab puts them (both turned as the EOS is, so translations: the cell 18.9 m away, the MX-Lab
    # 13.4 m along and 4.1 m out)
    xc, yc, xd, yd = XC, 0.0, XD, 0.0
    if ON_FLOOR:
        Mf = floor_matrices(data)
        Mi = np.linalg.inv(Mf["eos_m400"])
        for k in ("meltio_cell", "ded"):
            Mk = Mi @ Mf[k]
            assert np.allclose(Mk[:3, :3], np.eye(3), atol=1e-6), f"{k} is turned against the EOS"
        xc, yc = (Mi @ Mf["meltio_cell"])[:2, 3]
        xd, yd = (Mi @ Mf["ded"])[:2, 3]
        lab_floor(sc, Mi, data, Mf)
    else:
        tour.studio(sc, size=40000.0, at=(1500.0, -2000.0))
    E = tour.Rig(sc, eos_i, eos_e, "eos:")
    C = tour.Rig(sc, cell_i, cell_e, "cell:", at=T((xc, yc, 0)))
    tour.contact_shadow(sc, eos_i.bbox(), name="shadow eos")
    bb = cell_i.bbox()
    tour.contact_shadow(sc, (bb[0] + xc, bb[1] + xc, bb[2] + yc, bb[3] + yc), name="shadow cell")
    if "ded" in data:
        di, de = data["ded"]
        Dm = tour.Rig(sc, di, de, "mx:", at=T((xd, yd, 0)))
        bb = di.bbox()
        tour.contact_shadow(sc, (bb[0] + xd, bb[1] + xd, bb[2] + yd, bb[3] + yd), name="shadow mx")
        for piece in [p for p in Dm.names if p in di.props]:       # the MX-Lab's substrate and beads: not here
            for nm in Dm.names[piece]:
                sc.alpha[nm] = 0.0
    g = S8.eos_geometry()
    cx, cy, P, Hb = g["cx"], g["cy"], g["P"], g["Hb"]

    # ---- the build, drawn by cutting the parts at the layer height (in the plate's frame), the powder cake, beams
    parts = S8.eos_build_parts(g)
    full = {k: m for k, (m, _) in parts.items()}
    sc.add("build/bars", full["bars"], S8.ALSI_C, "eos:load", specular=0.55)
    sc.add("build/brackets", full["brackets"], S8.ALSI_C, "eos:lift", specular=0.55)
    sc.parent["eos:lift"] = "eos:load"
    sc.add("build/cake", pv.Box(bounds=(cx - 196, cx + 196, cy - 196, cy + 196, P, P + 1)), (0.55, 0.56, 0.58),
           "eos:load", opacity=0.32, specular=0.05)
    verts = np.vstack([np.asarray(m.points) for m in full.values()])
    for k in range(4):
        sc.add(f"beam{k}", pv.Line((0, 0, 0), (0, 0, 1)).tube(radius=2.5), (0.95, 0.10, 0.08), "beams",
               opacity=0.85, ambient=0.9, diffuse=0.25)
        sc.add(f"pool{k}", pv.Sphere(radius=7, center=(0, 0, 0)), (1.0, 0.62, 0.15), "pools", ambient=0.95,
               diffuse=0.2)
    blade_w = pv.Box(bounds=(-12, 12, cy - 240, cy + 240, P + 1, P + 3))
    sc.add("saw/band", blade_w, (0.55, 0.57, 0.62), "saw", specular=0.8)
    sc.parent["saw"] = "eos:load"
    tw, td, th = SAW["table"]
    tx, ty = cx + SAW["dx"], cy + SAW["dy"]
    # the lift table cart (CART): the saw table is its top, at th once it has rolled the plate there
    for name, mesh in cart_static().items():
        col = {"base": (0.20, 0.36, 0.62), "wheels": (0.13, 0.13, 0.14), "handle": (0.20, 0.36, 0.62)}[name]
        sc.add(f"cart/{name}", mesh, col, "cart", specular=0.3)
    for name, mesh in cart_parts(th).items():
        col = {"top": (0.32, 0.33, 0.36), "scissor": (0.55, 0.57, 0.60)}[name]
        sc.add(f"cart/{name}", mesh, col, "cart", specular=0.3)
    cart_names = [f"cart/{k}" for k in ("base", "wheels", "handle", "top", "scissor")]
    pt = S8.EOS["plate_t"]
    y_face = -S8.EOS["D"] / 2                             # the EOS's front face
    Y_STOP = y_face - CART["top"][1] / 2 - 5.0              # the cart's centre with its top 5 mm off the face
    rng = np.random.default_rng(7)
    state = dict(f=0.0, beams=0.0, lift=0.0, saw=-1.0, out=0.0, plate=0.0, cart=0.0, carry=True, away=0.0,
                 arrive=0.0, cart_h=None)
    plate_names = E.names["load"] + ["build/bars", "build/brackets"]

    def eos_apply():
        f = state["f"]
        E.apply()
        o = state["out"]
        if o > 0:                     # past the load path's start: on to the saw table
            p0 = E.inst.joints["load"].path[0]          # the load path's start, which matrix(0.0) is at
            sc.gmat["eos:load"] = E.inst.joints["load"].matrix(0.0) @ T((SAW["dx"] * o, (SAW["dy"] - p0[1]) * o,
                                                                        (SAW["dz"] - p0[2]) * o))
        elif state["arrive"] > 0:     # on the cart, still rolling up to the load path's start
            sc.gmat["eos:load"] = E.inst.joints["load"].matrix(0.0) @ T((0, -CART["arrive"] * state["arrive"], 0))
        # the cart: under the plate while it carries it (stopped at the face while the plate slides across), its top
        # at the plate's underside while any of the plate is over it; else parked aside, its top where it was left
        pb = (sc.world("eos:load") @ np.array([cx, cy, P - pt, 1.0]))[:3]
        if state["carry"]:
            cxw, cyw = pb[0], min(pb[1], Y_STOP)
            if pb[1] - 200.0 < cyw + CART["top"][1] / 2 or state["cart_h"] is None:
                state["cart_h"] = float(pb[2])
        else:
            a = state["away"]
            cxw, cyw = cx + CART["park"][0] * a, Y_STOP + CART["park"][1] * a
        for name, mesh in cart_parts(state["cart_h"]).items():
            sc.set_mesh(f"cart/{name}", mesh)
        sc.gmat["cart"] = T((cxw, cyw, 0.0))
        sc.show(cart_names, state["cart"])
        h = P + f * Hb
        if f < 1.0:
            for k, m in full.items():
                name = "build/" + k
                cut = m.clip(normal=(0, 0, 1), origin=(0, 0, h), invert=True) if f > 0 else pv.PolyData()
                sc.set_mesh(name, cut if cut.n_points else pv.Sphere(radius=0.01, center=(cx, cy, P - 5)))
        else:
            for k, m in full.items():
                sc.set_mesh("build/" + k, m)
        top = P + max(f, 0.004) * Hb
        sc.set_mesh("build/cake", pv.Box(bounds=(cx - 196, cx + 196, cy - 196, cy + 196, P, top)))
        sc.show(["build/cake"], state.get("cake", 1.0))
        # round 8: cut free, the two brackets are lifted off by hand and laid on the table's free right-hand margin,
        # turned 90 degrees (they hovered 260 mm over the plate before: nothing held them). The table is 900 x 700 and
        # the plate 400 x 400 on its centre, so the margin is 250 mm; the pair, turned, is 245.6 mm across. They
        # come to rest 30 mm lower than they were printed: the plate's thickness, on the table's top.
        L = state["lift"]
        rise, over = window(L, 0.0, 0.3), window(L, 0.3, 0.75)
        sc.gmat["eos:lift"] = T((BR_SHIFT * over, 0, 80 * rise - 110 * window(L, 0.75, 1.0))) @ \
            R((0, 0, 1), 90 * over, (cx, cy, P))
        s = state["saw"]
        sc.show(["saw/band"], 1.0 if s >= 0 else 0.0)
        sc.gmat["saw"] = T((cx - 280 + 560 * max(s, 0.0), 0, 0))
        sc.show(plate_names, state["plate"])
        # the beams: each scanner to a point of the layer being melted
        on = state["beams"]
        Wl = sc.world("eos:load")
        hl = h
        near = verts[np.abs(verts[:, 2] - hl) < 3.0]
        for k, (sx, sy, sz) in enumerate(g["scanners"]):
            if on > 0.5 and len(near):
                p = near[rng.integers(len(near))]
                pw = (Wl @ np.append(p, 1.0))[:3]
                a = np.array([sx, sy, sz - 4])
                sc.set_mesh(f"beam{k}", pv.Line(a, pw).tube(radius=2.5, n_sides=8))
                sc.gmat["pools"] = np.eye(4)
                sc.set_mesh(f"pool{k}", pv.Sphere(radius=7, center=pw, theta_resolution=10, phi_resolution=10))
                sc.show([f"beam{k}", f"pool{k}"], 1.0)
            else:
                sc.show([f"beam{k}", f"pool{k}"], 0.0)

    # ---- the repair program
    tl, beads, tilt = S8.repair_program()
    Tt = tl.t[-1]
    mk = {k: tl.t[i] / Tt for k, i in tl.marks.items()}
    prog = [k for k in cell_i.joints if k in ("tilt", "j1", "j2", "j3", "j5", "glow", "patch") or k.startswith("bead")]
    clear = check_head(cell_i, tl)
    print(f"the printhead's least clearance to the propeller over the program: {clear:.0f} mm", flush=True)

    pool_t, pool_v = np.array(tl.t), np.array([s["pool"] for s in tl.states], float)

    def cell_prog(v):
        for k in prog:
            C.v[k] = v
        C.apply()
        # the blue light and the melt pool only while a bead is being laid, not while the head moves between passes
        sc.show(C.names.get("glow", []), float(np.interp(v * Tt, pool_t, pool_v)))

    # the repair zone, in the world: the beads' centre with the edge turned up
    allp = np.vstack([s for segs, _ in beads for s in segs])
    zone = (S8.prop_mount(tilt) @ np.append(allp.mean(0), 1.0))[:3] + (xc, yc, 0)
    zone0 = (S8.prop_mount(0.0) @ np.append(allp.mean(0), 1.0))[:3] + (xc, yc, 0)

    # ---- overlay: a panel of numbers, top right
    sc.panel = []
    base_overlay = sc.overlay

    def overlay(self, img, scale, anchors):
        img = base_overlay(img, scale, anchors)
        if not self.panel:
            return img
        s = max(scale, 0.80)
        d = ImageDraw.Draw(img, "RGBA")
        W_ = img.size[0]
        f1, f2 = font(14 * s, bold=True), font(13 * s, mono=True)       # mono: the figures line up in columns
        head, rows = self.panel[0], self.panel[1:]
        wmax = max([d.textlength(head, font=f1)] + [d.textlength(r, font=f2) for r in rows])
        x0, y0 = W_ - wmax - 34 * s, 46 * s
        h = 26 * s + 19 * s * len(rows)
        d.rounded_rectangle((x0, y0, W_ - 10 * s, y0 + h), 6 * s, fill=(255, 255, 255, 232), outline=(150, 156, 164))
        d.text((x0 + 12 * s, y0 + 6 * s), head, font=f1, fill=(20, 20, 24))
        for i, r in enumerate(rows):
            col = (150, 40, 30) if r.startswith("*") else (40, 42, 48)
            d.text((x0 + 12 * s, y0 + 26 * s + 19 * s * i), r.lstrip("*"), font=f2, fill=col)
        return img
    sc.overlay = types.MethodType(overlay, sc)

    # ---- cameras
    CAM_WIDE = [(2600, -15200, 5600), (1900, -300, 1000), (0, 0, 1)]
    if ON_FLOOR:   # the lab's south half from over the aisle (world (0, -2500, 25500) to (0, -9300, 0)): both ends of the row
        CAM_WIDE = [(-9450.0, -8200.0, 25500.0), (-9450.0, -1400.0, 0.0), (0, 0, 1)]
    CAM_EOS = [(1400, -5600, 2500), (-700, -500, 1200), (0, 0, 1)]
    if ON_FLOOR:   # round 21 merge (#318): from the front's east side and higher (world (-7200, -5600, 3300)), not its
        # west side (world (-10850, -5100, 2500)). V3's lift bay (point_of_use_batch.py) stands in front of the EOS's
        # west half, 2 m out: from there the scissor lift's guardrails crossed the shot, and the move on to CAM_CH went
        # through them (the check render, out/chk_r21m). This move passes 375 mm or more east of the lift
        CAM_EOS = [(-2250, -5100, 3300), (-700, -500, 1200), (0, 0, 1)]
    CAM_CH = [(cx + 60, -2750, 1900), (cx, cy, P + 40), (0, 0, 1)]       # square on: the touchscreen at the edge
    CAM_CH2 = [(-1750, -2150, 1850), (cx, cy, P + 30), (0, 0, 1)]
    CAM_OUT = [(600, -3900, 2300), (cx, cy - 1300, 1050), (0, 0, 1)]
    CAM_SAW = [(tx - 520, ty - 1264, 1700), (tx, ty, th + 60), (0, 0, 1)]     # round 21 V2: kept on the table (SAW)
    CAM_CELL = [(xc + 650, yc - 5600, 2350), (xc + 350, yc + 100, 1150), (0, 0, 1)]     # in through the open doors
    if ON_FLOOR:   # from over the forklift strip's east side (world (10400, -6300)), in through the door's east end: the BN
        # coating station stands in front of its west end, and the floor's east-end G1902 shower (point_of_use.WATER,
        # world (11015, -5750)) where a camera further east and north would stand in its head
        CAM_CELL = [(xc - 950, yc - 4300, 2400), (xc + 350, yc + 100, 1150), (0, 0, 1)]
    CAM_ZONE = [tuple(zone + (-80, -880, 330)), tuple(zone + (0, 0, 10)), (0, 0, 1)]
    CAM_ZONE2 = [tuple(zone + (-450, -900, 450)), tuple(zone + (0, 0, 0)), (0, 0, 1)]   # the robot's base off frame
    CAM_ROBOT = [(xc - 250, yc - 3700, 2350), (xc + 350, yc, 1050), (0, 0, 1)]
    sc.cam = CAM_WIDE
    n = 9
    E.v.update({"load": 0.0, "door": 0.0, "platform": 0.0, "recoater": 0.0})
    eos_apply()
    cell_prog(0.0)

    # 1. both machines
    if ON_FLOOR:
        import warehouse as W
        wide_labels = W.auto(sc, CAM_WIDE, [("EOS M 400-4", (0.0, 0.0, 2355.0)),
                                            ("Meltio Robot Cell", (xc, yc, 3000.0)),
                                            ("InssTek MX-Lab (the lab's DED)", (xd, yd, 1835.0))])
        sc.step(f"1/{n}", "Scaling up. The route proved an alloy gram by gram; parts that fly and sail need machines "
                "this size, and the lab keeps two, at the south row's two ends, 19 m apart. At the west end an EOS M "
                "400-4 prints by laser powder-bed fusion: 4.2 m long, 4.8 t, a 400 mm cube of build volume, four 400 W "
                "lasers. At the east end a Meltio Robot Cell repairs by wire-laser DED: 4.05 x 2.35 x 3.0 m. The lab's "
                "InssTek MX-Lab stands between them for scale.", 7.0, None, hold=1.8, cam_to=CAM_WIDE,
                labels=wide_labels)
    else:
        sc.step(f"1/{n}", "Scaling up. The route proved an alloy gram by gram; parts that fly and sail need machines "
                "this size. An EOS M 400-4 prints by laser powder-bed fusion: 4.2 m long, 4.8 t, a 400 mm cube of build "
                "volume, four 400 W lasers. A Meltio Robot Cell repairs by wire-laser DED: 4.05 x 2.35 x 3.0 m. The "
                "lab's InssTek MX-Lab stands on the left for scale.", 6.5, None, hold=1.6, cam_to=CAM_WIDE,
                labels=[("EOS M 400-4", (-900, -806, 2355), (0.36, 0.16)),
                        ("Meltio Robot Cell", (xc, -1175, 3000), (0.80, 0.16)),
                        ("InssTek MX-Lab (in the lab)", (xd, -380, 1835), (0.10, 0.30))])

    # 2. the powder
    # round 15: one charge, melted over two runs (97 % in the first), as chapter 3's photo of it says
    rows = [("one charge, < 63 um", f"{RUN_FINES_G:.0f} g", "DAL #219"),
            ("one Aconity MIDI build", f"{MIDI_BUILD_G:.0f} g", "the lab's figure"),
            (f"EOS bed, 400 x 400 x {S8.EOS['Hb']:.0f} mm", f"{EOS_BED_G / 1000:.1f} kg", "estimate")]
    sc.panel = ["Powder, AlSi10Mg"] + [f"{a:<29}{b:>9}   ({c})" for a, b, c in rows] + \
               [f"*= {EOS_BED_G / RUN_FINES_G:.0f} rePowder runs (bulk density {BULK} g/cm3 assumed)"]
    sc.step(f"2/{n}", "Powder first. The rePowder made 188 g under 63 um from one charge; the Aconity MIDI builds on "
            "about 440 g. A 100 mm build in the EOS's 400 x 400 mm bed takes about 22 kg. So at this scale the "
            "recipe is what the route hands on, and the powder is bought by the 100 kg: EOS sells AlSi10Mg.", 5.5,
            None, hold=2.4, cam_to=CAM_EOS)

    # 3. the plate in
    sc.panel = []
    state.update(plate=1.0, cart=1.0, carry=True, arrive=1.0)
    sc.step(f"3/{n}", "The chamber door opens. A 400 mm build plate comes up on a lift table cart and is slid "
            "across onto the platform, the table lowering with it.", 4.5,
            # round 13: the door swings out first and the cart rolls up after it (its swing went through the cart)
            lambda u: (E.v.update(door=window(u, 0, 0.3), load=window(u, 0.6, 1.0)),
                       state.update(arrive=1.0 - window(u, 0.3, 0.58)), eos_apply()), hold=0.4,
            cam_to=CAM_CH)
    state.update(carry=False, away=0.0, arrive=0.0)
    sc.step(f"3/{n}", "Door shut; argon in. Drawn see-through from here. The cart rolls back.", 2.0,
            lambda u: (E.v.update({"door": 1 - window(u, 0.45, 1.0), "~body": 0.85 * window(u, 0.45, 1.0),
                                   "~door": 0.85 * window(u, 0.45, 1.0)}),
                       state.update(away=window(u, 0.0, 0.42)), eos_apply()), hold=0.3)   # the cart clear, then the door

    # 4. the build
    nsweep = 9

    def build(u):
        state["f"] = u
        k = u * nsweep
        ph = k - math.floor(k)
        state["beams"] = 1.0 if ph > 0.3 else 0.0
        rec = min(ph / 0.3, 1.0) if ph <= 0.3 else 1.0
        E.v["recoater"] = rec if int(k) % 2 == 0 else 1.0 - rec
        E.v["platform"] = u
        sc.gauges = [("layer", f"{int(u * 1667):5d} of 1667 at 60 um"), ("height", f"{u * Hb:5.1f} of {Hb:.0f} mm"),
                     ("lasers", "4 x 400 W, one field")]
        eos_apply()
    sc.step(f"4/{n}", "The build of EOS's RUAG Space case study: two Sentinel-1 antenna brackets (40 cm, AlSi10Mg, "
            "flight-qualified; this shape is ours, RUAG's isn't public) and 30 tensile bars. On the one-laser M 400 it "
            "took about 80 h at 60 um layers; here each recoat stands for about 185 layers.", 11.0,
            lambda u: build(0.5 * u), hold=0.0, cam_to=CAM_CH2)
    sc.step(f"4/{n}", "All four lasers reach the whole 400 x 400 mm field, so they can work on the same part at "
            "once: the M 400-4's case for speed. The powder around the parts (drawn see-through) holds them up.", 11.0,
            lambda u: build(0.5 + 0.5 * u), hold=0.0, cam_to=CAM_CH)
    state["f"] = 1.0
    state["beams"] = 0.0
    sc.gauges = []

    # 5. out of the powder, out of the door
    def unpack(u):
        E.v["platform"] = 1.0 - window(u, 0.0, 0.45)
        state["cake"] = 1.0 - window(u, 0.25, 0.55)
        E.v.update({"~body": 0.85 * (1 - window(u, 0.45, 0.65)), "~door": 0.85 * (1 - window(u, 0.45, 0.65)),
                    "door": window(u, 0.5, 0.72)})
        state["away"] = 1.0 - window(u, 0.75, 1.0)            # the cart back to the door, once it is open
        eos_apply()
    sc.step(f"5/{n}", "Done. The platform lifts the plate out of the powder, which is unpacked and sieved for reuse "
            "under argon in the setup station; the door opens.", 5.0, unpack, hold=0.3, cam_to=CAM_CH)

    def carry(u):
        E.v["load"] = 1.0 - window(u, 0.0, 0.6)
        state["out"] = window(u, 0.6, 1.0)
        eos_apply()
    state["carry"] = True
    sc.step(f"5/{n}", "The plate is slid back out onto the lift table, which rolls it out to the saw and lowers it. "
            "(AlSi10Mg builds are usually stress-relieved on the plate first.)", 5.0, carry, hold=0.3, cam_to=CAM_SAW)

    # 6. off the plate
    def cut(u):
        state["saw"] = window(u, 0.0, 0.55)
        state["lift"] = window(u, 0.6, 1.0)
        eos_apply()
    sc.step(f"6/{n}", "On the cart, a band saw (drawn as its blade) parts the brackets from the plate, and they "
            "are lifted off by hand and laid beside it: antenna brackets after RUAG Space's, 380 x 110 x 100 mm as drawn. The tensile "
            "bars stay for testing.",
            6.0, cut, hold=1.2,
            still=True,
            labels=[("antenna bracket, after RUAG Space\n(shape schematic)", (tx + BR_SHIFT, ty + 120, th + 80),
                     (0.18, 0.28)),
                    ("30 tensile bars", (tx + 150, ty - 170, th + 60), (0.80, 0.62))])
    state["saw"] = -1.0
    eos_apply()

    # 7. the cell, the propeller, the damage
    def doors(u):
        C.v.update(door0=u, door1=u)
        C.apply()
    cell_labels = [("NAB propeller, 1350 mm, ~400 kg", (xc + 780, yc + 120, 1262), (0.80, 0.22)),
                   ("two-axis positioner", (xc + 1640, yc + 120, 900), (0.84, 0.55)),
                   ("ABB robot, blue-laser head", (xc - 595, yc + 215, 1694), (0.16, 0.24))]
    if ON_FLOOR:
        # up over the row and down to its other end: a straight move along it at the saw's height went through the
        # Instron 68FM-100 and the fume hood
        cell_labels = W.auto(sc, CAM_CELL, [(t, xyz) for t, xyz, _ in cell_labels])
        sc.step(f"7/{n}", "To the row's other end, 19 m east: the Meltio cell, its forklift strip running up to the "
                "aisle beside the BN coating station.", 3.5, None, hold=0.5, cam_to=CAM_WIDE,
                labels=[lab for lab in wide_labels if lab[0].startswith("Meltio")])
    sc.step(f"7/{n}", "Ship parts. On the cell's positioner, a nickel aluminium bronze propeller after the "
            "WAAMpeller of Damen and RAMLAB: three blades, 1350 mm, about 400 kg, inside the positioner's 500 kg. "
            "One blade's leading edge is eroded, 30 mm deep (illustrative).", 5.0, doors, hold=0.6, cam_to=CAM_CELL,
            labels=cell_labels)

    def tilt_up(u):
        cell_prog(window(u, 0.0, 1.0) * mk["tilted"])
        C.v.update(door0=1 - window(u, 0.0, 0.4), door1=1 - window(u, 0.0, 0.4))
        C.v.update({"~body": 0.85 * window(u, 0.2, 0.6), "~door0": 0.85 * window(u, 0.2, 0.6),
                    "~door1": 0.85 * window(u, 0.2, 0.6)})
        C.apply()
    sc.step(f"7/{n}", "Doors shut. The positioner tilts the propeller until the damaged edge faces up. Drawn "
            "see-through.", 4.0, tilt_up, hold=0.2, cam_to=CAM_ROBOT)
    sc.step(f"7/{n}", "Before: the notch, cut back to clean metal, about 120 mm along the edge.", 3.0, None,
            hold=1.0, cam_to=CAM_ZONE, labels=[("eroded leading edge", tuple(zone + (0, 0, 15)), (0.22, 0.30))])

    # 8. the repair
    def depo(u):
        cell_prog(mk["tilted"] + (mk["deposited"] - mk["tilted"]) * u)
    sc.step(f"8/{n}", "The robot brings the head down. 1 kW of blue light from nine 450 nm diodes melts the wire into "
            "the edge, pass on pass, each layer on the last (beads drawn about 2x). Copper alloys take blue light far "
            "better than infrared; Meltio lists copper alloys, and NAB filler wire is our assumption.", 20.0, depo,
            hold=0.4, cam_to=CAM_ZONE2)

    def home(u):
        cell_prog(mk["deposited"] + (mk["home"] - mk["deposited"]) * u)
    sc.step(f"8/{n}", "Head up, robot home. As deposited, the edge stands proud of the blade's profile.", 3.0, home,
            hold=0.6, cam_to=CAM_ZONE)

    # 9. machined back; what each machine takes
    sc.step(f"9/{n}", "After: machined back to the profile (on a mill or by hand, not in the cell), the edge whole "
            "again. US Navy suppliers already print NAB and copper-nickel parts by wire-arc DED (AML3D).", 3.0,
            lambda u: cell_prog(mk["home"] + (mk["machined"] - mk["home"]) * u), hold=1.6,
            labels=[("restored leading edge", tuple(zone + (0, 0, 15)), (0.22, 0.30))])
    sc.panel = ["What size of part each takes"] + [f"{k}: {v}" for k, v in S8.ENVELOPES.items()]
    sc.step(f"9/{n}", "From coupons to flight brackets and propellers: the lab's MX-Lab and Aconity MIDI qualify the "
            "alloy; the EOS builds parts up to a 400 mm cube; the cell repairs or builds metre-scale parts up to "
            "500 kg.", 6.0, lambda u: (cell_prog(mk["machined"] + (1.0 - mk["machined"]) * u),
                                       C.v.update({"~body": 0.85 * (1 - u), "~door0": 0.85 * (1 - u),
                                                   "~door1": 0.85 * (1 - u)}), C.apply()),
            hold=2.6, cam_to=CAM_WIDE, labels=wide_labels if ON_FLOOR else [])
    if PREVIEW:                                      # each preview still at full size too, for checking details
        for i, im in enumerate(sc.preview):
            im.convert("RGB").save(f"/tmp/preview_scaleup_{i:02d}.png")
    print(sc.save())


if __name__ == "__main__":
    main()
