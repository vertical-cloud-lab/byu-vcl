"""Chapter 2 of the alloy route, atomize. Round 14 (PR #318, 2026-11-20): the model's latch worked with the latch clip's
moves (atom_latch.Work: lever over centre, the loop lifted off the keeper's hook, no arm on the lid), the loading tong
redrawn as two bars pinned to the 2F-85's fingertips (tong_meshes, tong_figure), DAL PR 189's camera units, the MiRs'
ground shoes on the floor plates (atom_ground), and the plate steered during the pour by both arms through a landing
stage on the door (stage_meshes, steer_picture; ours). Round 15 (2026-11-23): #364's base cameras and the Class D unit on
both MiR250s (the tong's sleeve 30 mm forward, the cups taken across the carrier's row), the lever's safety pin pulled
and put back as in the turnaround, chapter 1's pressed 172.3 g run. Before round 14: the MiR250 brings the four
charged 5N Al cups from the VLM to the rePowder,
the UR10e undoes the lid's draw latch, opens the lid, and sets the cups on the crucible's floor round the sealing rod
with a loading tong; the machine melts and atomizes them; the arm takes the powder container off onto the MiR (#303,
rounds 4 to 6). Round 9: a second MiR250 + UR10e comes for the lid, and its arm holds the lid down on its seal while
the first opens and closes the latch; both MiR250s carry a 131 kg ballast plate (``BALLAST``, ``stability``). Clips and photos of the lab's own runs are cut in where the animation reaches the same moment: the
charge melting (at 2x), the stream on the plate, the powder as it comes out, not yet sieved (round 8: the sieved jars
are chapter 3's, after its sieving). Round 6 also sums the MiR's tipping
and sliding for the pull on the latch (``stability``), the tong's clearances down the bore (``tong_clearance``), and
stops on the crucible stack, the part that is hardest to automate (notes/crucible_automation.md).

    xvfb-run -a python3 alloy_atomize.py            # render, then splice -> out/alloy_atomize.gif, out/mp4/alloy_atomize.mp4,
                                                    #   .json, _still.png
    python3 alloy_atomize.py splice                 # only cut the real footage into the last render (seconds)
    python3 alloy_atomize.py powder                 # the powder sums -> out/alloy_atomize_powder.json
    PREVIEW=1 xvfb-run -a python3 alloy_atomize.py  # the last frame of each sub-step -> /tmp/preview_alloy_atomize.png

The render and the footage are kept apart. The render writes the 3-D chapter, with a marker wherever footage goes, to
``out/clean/`` (git-ignored): ``alloy_atomize_3d.mp4``, its GIF frames and its JSON. ``splice`` then reads the clips
and photos listed in ``FOOTAGE/manifest.json`` (default ``/tmp/footage``), fits each one to the frame, draws the same
title, step label and caption on it, and writes the final MP4, GIF and JSON with the footage in. So new or better
footage needs no re-render.

Hand-offs: it starts where chapter 1 (the VLM charge) ends, the MiR250 at the VLM's opening (``animate.AMR_XY``) with
the four Al cups in ``charge.carrier()``'s four pockets on its cabinet, and it ends with the MiR parked in front of
the rePowder holding the powder container in a cradle, the arm parked, where chapter 3 (sieve and print) picks up.

The scene is setup_lab.py's two-Shuttle floor (round 8, ``alloy_atomize_floor.py``: the second Shuttle at x = 3630, the
Aconity at 6950, the glovebox at -7300), except that the
rePowder is loaded part by part from ``repowder/model.py`` (the merged copy ``animate.Lab`` adds is hidden), so its lid,
sealing rod, crucible and container can move and its furnace and chamber can be cut open at the furnace axis.

The melt, the stream, the vibrating plate, the droplets and the powder are ported, credited, from the rePowder
training animations (#124, ``atomizer-training/viz3d/steps.py`` on ``claude/issue-124-20261003-0335``: ``Pool``,
``Powder``, ``Particles``, ``stream``, ``film``, ``shake``, ``heat``, ``gas_meshes``) and its ``load_machine`` /
``set_cut``. The process numbers are #222's (``atomizer-charge/README.md`` on ``claude/issue-222-20260925-0343``),
see notes/alloy_atomize.md.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
from scipy.spatial.transform import Rotation, Slerp

import scene
scene.GIF_FPS = 5                     # a ~90 s GIF under 4.9 MB: 5 fps at 640 x 360 (the MP4 keeps every frame)
scene.GIF_SIZE = (640, 360)
from scene import AUDIT, FPS, OUT, PREVIEW, Scene, T, R, S, ease, mix, window  # noqa: E402
_OVERLAY = Scene.overlay              # scene's own: instruments_char and instruments_lab patch Scene.overlay later

import alloy_atomize_floor as FL     # noqa: E402
import animate as A                   # noqa: E402
import charge as C                    # noqa: E402
import lab                            # noqa: E402
import line                           # noqa: E402
import props as P                     # noqa: E402
import robot as RB                    # noqa: E402
import tour                           # noqa: E402
sys.modules.setdefault("alloy_atomize", sys.modules[__name__])   # round 14: atom_latch (imported in build())
                                                                # imports this file by name: one copy, not two

HERE = Path(__file__).resolve().parent
NAME = "alloy_atomize"
DEBUG = bool(__import__("os").environ.get("ATOMIZE_DEBUG"))
TAIL = int(__import__("os").environ.get("ATOMIZE_TAIL", "0"))
# ATOMIZE_PART=a:b draws only sub-steps a..b-1 (every frame is still counted), into out/clean/*_part<a>*; run the parts
# side by side, then `python3 alloy_atomize.py merge` joins them and splices the footage in
PART = tuple(int(x) for x in __import__("os").environ["ATOMIZE_PART"].split(":")) \
    if __import__("os").environ.get("ATOMIZE_PART") else None
TITLE = "Vertical cloud lab, the alloy route 2/7: melt and atomize"

_spec = importlib.util.spec_from_file_location("repowder_model", HERE / "repowder" / "model.py")
M = importlib.util.module_from_spec(_spec)
sys.modules["repowder_model"] = M     # its dataclasses look themselves up there
_spec.loader.exec_module(M)

RP = np.array(A.REPOWDER_AT, float)   # the rePowder model's origin (the furnace axis on the floor) in the world
RUN = json.loads((OUT / "alloy_recipe.json").read_text())["runs"]["Al-10Si"] if (OUT / "alloy_recipe.json").exists() \
    else C.recipe()["runs"]["Al-10Si"]
# round 15 (QA, PR #318): chapter 1 now presses each cup's Si under a top-up of AlSi10Mg (alloy_press.py), so the run is
# out/alloy_recipe_pressed.json's (172.3 g), not the unpressed recipe's 156.7 g
if (OUT / "alloy_recipe_pressed.json").exists():
    _pr = json.loads((OUT / "alloy_recipe_pressed.json").read_text())["runs"]["Al-10Si"]
    RUN = dict(RUN, charge_g=_pr["run_g"], alloying_g=_pr["alloying_g"], top_up=_pr["top_up"], top_up_g=_pr["top_up_g"])
CUP_HOLDS = f"Si + {RUN['top_up']}" if RUN.get("top_up") else "Si"     # what's pressed under each plug

# ------------------------------------------------------------------------------------------------ the #124 port
FURNACE_CUT = ("crucible", "holder", "nozzle", "furnace", "side_ins", "top_ins", "bottom_ins", "coil", "hood", "tc")
CHAMBER_CUT = ("chamber", "door", "bowl", "splash", "container", "flange_clamp", "flange_clamp_b")
MELT = (1.0, 0.45, 0.10)
ARGON = (0.45, 0.72, 1.0)
PER_FRAME = 15 / FPS
# Four cups a run (byu-vcl PR #318: "we load multiple charges into the crucible (4)"), at #222's four places round the
# rod: the model's SLUG_ANGLES, 75 deg apart and clear of the sealing-rod lever, which lies over the crucible along +x.
# Loaded back pair first. The two at the back (y > 0) stay in the cutaway and are drawn cut through their own axes (a
# stepped section), so it shows their powder, plug and vent; the two at the front go with the half that is cut away.
CUP_ANGLES = (145.0, 70.0, 220.0, 295.0)
N_CUPS = len(CUP_ANGLES)
CUP_R = (M.SEALING_ROD_D / 2 + M.CRUCIBLE_ID / 2) / 2      # #222 SLUG_CIRCLE_R: halfway between the rod and the wall
CUP_GAP = 2 * CUP_R * math.sin(math.radians(75.0 / 2)) - C.STOCK_D      # between neighbours: 2.17 mm
RADIAL_ROOM = M.CRUCIBLE_ID / 2 - M.SEALING_ROD_D / 2 - C.STOCK_D        # rod to wall, less a cup: 3.20 mm
GRIP_CUP = 0.80                       # 2F-85 closure for the 19.05 mm cup (ur_arm.gripper_fk: 0.78 -> 21 mm)
GRIP_LET_GO = 0.70                    # let go of a cup by opening only this far (the pads 4.5 mm off it): wider, the
                                      # fingers swing out into the filling cone
GRIP_AT = 8.0                         # the pads' centre this far under the cup's top (round 5: 13), so the fingertips
                                      # stay 5 mm higher; they still overlap 27 mm of the cup
TIP_DEG = 4.1                         # #222's best tilt past the rod's adapter: foot by the rod, top leaning out
GRIP_KNOB = 0.70                      # the lid's knob, a 28 mm ball (model.py hood_knob): the pads on it
GRIP_HANDLE = 0.86                    # the container's 12 mm handle bar
GRIP_LEVER = 0.875                    # the sealing-rod lever's 12 mm bar
LEVER_AT = 40.0                       # where the arm takes the lever: mm along it from the rod
HOOD_OPEN = 110.0                     # degrees the lid swings up (#124's training animation)
MIR_SPEED = 1500.0                    # mm/s at most, at 0.3 m/s^2 (props.ramp_secs), as PR #321
PARK = np.radians(A.PARK_DEG)
CARRIER_AT = (A.BUFFER_LOCAL[0], A.BUFFER_LOCAL[1], P.AMR_TOP - 20.0)    # where chapter 1 puts the cup carrier
CRADLE_AT = (280.0, 10.0, P.AMR_TOP - 20.0)                           # the container's cradle, beside the arm
CRADLE_TURN = float(os.environ.get("CRADLE_TURN", "0"))   # the container's turn in the cradle (round 7: 180, handle
                                      # to the arm; round 8: 0, handle to the front, as chapter 3 takes it)
CRADLE_H = 12.0                       # a low ring on the cabinet top (was a ring on a 150 mm post: the upper arm
                                      # crossed it on two joint moves, PR #318 round 5)
END_POSE = (A.REPOWDER_AT[0] + 288.0, -2230.0)     # the hand-off to chapter 3 (sieve, print): MiR250 centre, yaw 0,
                                                   # square to the container's axis, 41 mm off the view port's flange
# Round 9 (Sterling, PR #318, 2026-11-05 22:56: "You're probably going to need both mobile robots (i.e., both arms) to
# be able to do the chamber opening and such on the atomizer"): the second MiR250 + UR10e waits in the aisle west of
# the rePowder and comes in for the lid. It stands left of the first (100 mm between their bodies), 200 mm nearer the
# machine: its arm holds the lid down while the first arm opens and closes the latch. The first arm swings the lid: it
# opens to the left, towards the second, whose forearm it meets from 95 deg up (notes/alloy_atomize.md, round 9).
B_HOME = (A.REPOWDER_AT[0] - 1500.0, -2450.0)       # in the aisle, west of the first's spot
B_AT = (A.REPOWDER_AT[0] - 760.0, -2190.0)       # its body 60 mm off the chamber's front, 100 mm off the first's
LITE = bool(os.environ.get("ATOMIZE_LITE"))       # development only: the rePowder and the MiRs, no lab floor

RAW = OUT / "clean"                                # git-ignored: the 3-D render before the footage goes in
RAW_MP4, RAW_JSON, RAW_GIF = RAW / f"{NAME}_3d.mp4", RAW / f"{NAME}_3d.json", RAW / f"{NAME}_3d_gif"


def part_paths(a: int):
    return RAW / f"{NAME}_3d_part{a:03d}.mp4", RAW / f"{NAME}_3d_part{a:03d}.json", RAW / f"{NAME}_3d_part{a:03d}_gif"
FOOTAGE = Path(os.environ.get("FOOTAGE", "/tmp/footage"))


# ------------------------------------------------------------------------------------------------ how much powder
AL_LIQUID = 2.37         # g/cm3: liquid Al near 700-750 C; taken for Al-10Si too (assumed)
AL_SOLID = 2.70          # g/cm3: 5N Al and 6063
NAB_SOLID = 7.58         # g/cm3: C63000, 0.274 lb/in3 (National Bronze's C63000 sheet, the one DAL #219 links)
POWDER_BULK = 1.40       # g/cm3: loose Al-Si powder in the container (assumed; #222's AlSi10Mg tapped by hand is 1.60)
BED_BULK = 1.50          # g/cm3: powder in the MIDI's bed, as notes/alloy_print.md
# The lab's best run so far, k7m2q9: 630 bronze on Oct 27 2026 (DAL #219, PR #230). Gage sieved both bronze runs
# together and put 97 % of the usable powder down to the first (#219, comments 6509252104 and 6509485831).
K7M2Q9 = dict(charge_g=1079.886, pieces=4, fines_g=187.973, mid_g=827.063, run1_share=0.97,
              source="DAL #219 (Gage, Oct 27-29 2026): 1,079.886 g in 4 rod pieces; both runs sieved: <63 um "
                     "187.973 g, 64-250 um 827.063 g, >251 um 181.903 g, left in the crucible 732.034 g; 97 % of "
                     "the usable powder from the first run")
MIDI_BUILDS = {"the lab's planning figure": (440.0, "powder-doser design/brainstorming.md, section 3: \"Aconity MIDI "
                                                    "~440 g/build\", from Sterling's PR-thread comment"),
               "a 30 mm build in the full 170 mm cylinder": (math.pi / 4 * 170.0 ** 2 * 30.0 / 1000.0 * BED_BULK,
                                                             "notes/alloy_print.md: pi/4 x 170^2 x 30 mm at 1.5 g/cm3")}
CRUCIBLES = {"225 cm3": 225.0, "400 cm3": 400.0}   # DAL #219 comment 6475748437 (the ONR YIP plan); the model: 225.2


def _pappus(pts) -> float:
    """cm3 of a closed (r, z) profile, mm, turned about z."""
    p = np.array(list(pts) + [pts[0]], float)
    r, z = p[:, 0], p[:, 1]
    a = r[:-1] * z[1:] - r[1:] * z[:-1]
    area = a.sum() / 2
    return float(abs(2 * math.pi * area * ((r[:-1] + r[1:]) * a).sum() / (6 * area)) / 1000.0)


def pool_volume(level: float) -> float:
    """cm3 of the drawn melt (model.pool_solid's profile) standing `level` mm above Z_CR."""
    rr = M.SEALING_ROD_D / 2 + 0.4
    level = max(level, M.floor_z(rr) + 0.5)
    if level >= 0:
        pts = [(rr, M.floor_z(rr)), (M.CRUCIBLE_ID / 2 - 0.3, -0.3), (M.CRUCIBLE_ID / 2 - 0.3, level), (rr, level)]
    else:
        pts = [(rr, M.floor_z(rr)), (M.CRUCIBLE_ID / 2 * (1 + level / M.FLOOR_CONE_H) - 0.3, level), (rr, level)]
    return _pappus(pts)


def powder_volume(level: float) -> float:
    """cm3 of the drawn heap (model.powder_solid's profile), `level` mm deep at the container's wall."""
    level, r = max(level, 2.0), M.CONT_R - 5
    pts = [(0, 4), (r - 14, 4), (r, 18), (r, level), (0, level + min(18.0, level * 0.3))]
    if level < 18:
        pts = [(0, 4), (r - 14, 4), (r - 14 + level * 0.7, level), (0, level + 3)]
    return _pappus(pts)


def level_for(volume_fn, cm3: float, lo: float, hi: float) -> float:
    for lv in np.linspace(lo, hi, int((hi - lo) * 10) + 1):
        if volume_fn(lv) >= cm3:
            return float(lv)
    return hi


def powder_sums() -> dict:
    """Powder per run for four cups, a full 225 cm3 crucible and the 400 cm3 one, at k7m2q9's yields, and runs per
    MIDI build. Written to out/alloy_atomize_powder.json."""
    k = K7M2Q9
    usable = (k["fines_g"] + k["mid_g"]) * k["run1_share"] / k["charge_g"]
    fines = k["fines_g"] * k["run1_share"] / k["charge_g"]
    metal_cm3 = k["charge_g"] / NAB_SOLID
    fill = metal_cm3 / CRUCIBLES["225 cm3"]
    cups_how = (f"out/alloy_recipe_pressed.json: 4 x 5N Al cup + plug + {RUN['alloying_g']} g Si + "
                f"{RUN['top_up_g']} g {RUN['top_up']}" if RUN.get("top_up")
                else "out/alloy_recipe.json: 4 x 5N Al cup + plug + 3.92 g Si")
    charges = {"4 cups (this chapter)": (RUN["charge_g"], cups_how),
               "225 cm3 crucible, filled as on Oct 27": (metal_cm3 * AL_SOLID,
                                                          f"{metal_cm3:.1f} cm3 of metal ({100 * fill:.0f} % of 225 "
                                                          f"cm3), the volume of k7m2q9's bronze, in Al at 2.70"),
               "400 cm3 crucible, the same fill": (fill * CRUCIBLES["400 cm3"] * AL_SOLID,
                                                   f"{100 * fill:.0f} % of 400 cm3 in Al at 2.70 (assumed: the "
                                                   f"same fill as Oct 27)")}
    rows = []
    for name, (g_in, how) in charges.items():
        row = dict(charge=name, al_g=round(g_in, 1), how=how, usable_g=round(g_in * usable, 1),
                   under_63um_g=round(g_in * fines, 1))
        row["runs_per_build"] = {b: math.ceil(m / (g_in * fines)) for b, (m, _) in MIDI_BUILDS.items()}
        rows.append(row)
    bed_440 = MIDI_BUILDS["the lab's planning figure"][0] / BED_BULK * 1000.0 / (math.pi / 4 * 170.0 ** 2)
    return dict(
        yields=dict(usable_under_250um=round(usable, 4), under_63um=round(fines, 4), source=k["source"]),
        charges=rows,
        midi_builds={b: dict(g=round(m), source=s) for b, (m, s) in MIDI_BUILDS.items()},
        reconcile=f"440 g of bed powder at {BED_BULK} g/cm3 is {440 / BED_BULK:.0f} cm3: a {bed_440:.1f} mm layer "
                  "of the 170 mm cylinder, i.e. a short build (or a smaller cylinder), where chapter 3's 30 mm build "
                  "in the full cylinder takes about 1 kg. Both are the bed alone; the supply's excess is on top.",
        caveats=["k7m2q9 is 630 bronze. Al atomizes coarser at the same 40 kHz (the capillary wavelength goes as "
                 "(surface tension / density)^(1/3), about 1.3x for Al against Cu alloys), so its share under 63 um "
                 "is an upper estimate for Al. The lab's Al 4047 powders looked coarse under the SEM (DAL #159).",
                 "The 63-250 um and >250 um powder can be remelted in a later run (more oxygen each time), so little "
                 "metal is lost; it doesn't cut the number of runs, since each run still makes the same share of "
                 "fines.",
                 "A cup charge is limited by the cups, not the crucible: four 2.5 in cups hold 59 cm3 of metal, a quarter of the 225. "
                 "The Oct 27 rod pieces were about 125 mm long (270 g each of 3/4 in rod), so cups that long would "
                 "about double the charge."],
        model=dict(pool_level_mm=round(POOL_LEVEL, 1), powder_level_mm=round(POWDER_END, 1),
                   melt_density=AL_LIQUID, powder_bulk=POWDER_BULK, cup_gap_mm=round(CUP_GAP, 2),
                   rod_to_wall_less_cup_mm=round(RADIAL_ROOM, 2)))


POOL_LEVEL = level_for(pool_volume, RUN["charge_g"] / AL_LIQUID, -14.0, 37.0)     # mm, for the run's charge
POWDER_END = level_for(powder_volume, RUN["charge_g"] * 0.912 / POWDER_BULK, 3.0, 70.0)   # mm: 91 % of it


def lighter(c, k=0.45):
    return tuple(x + (1 - x) * k for x in c)


# The cutaway's cut faces (<part>#cut, pool#cut, powder#cut) all lie in the plane y = 0, so smooth shading over their
# normals draws them exactly as flat shading would. Flat shading itself (VTK's normals from screen derivatives) lost
# its diffuse term on the runner of 2026-11-09 (Mesa 26.0.8 llvmpipe, VTK 9.6.2): a face toward the camera got its
# ambient share alone, 106 of 192 grey, and the cut faces came out grey where round 8's render had them cream.
CUT_SMOOTH = True


def temp_color(t: float, cold=C.AL_5N) -> tuple:
    """#124 scene.temp_color: grey below ~450 C, then dull red, orange, yellow-orange."""
    stops = [(20, cold), (450, cold), (560, (0.45, 0.16, 0.12)), (680, (0.78, 0.18, 0.06)),
             (800, (1.00, 0.42, 0.08)), (1000, (1.00, 0.68, 0.25))]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            return mix(c0, c1, (max(t, t0) - t0) / (t1 - t0))
    return stops[-1][1]


def g(name: str) -> str:
    """The scene group of a rePowder part group."""
    return f"rp:{name}"


def load_rp(sc: Scene, ghost: dict | None = None, own_latch: bool = False) -> dict:
    """#124's load_machine(defer=True), every group prefixed rp: and riding on "rp", the model placed at RP. Parts
    whose group is in FURNACE_CUT or CHAMBER_CUT are added whole and halved at y = 0; set_cut() blends them."""
    ms = M.meshes()
    ghost = ghost or {}
    cut = FURNACE_CUT + CHAMBER_CUT
    for name, m in ms.items():
        if name == "floor":
            continue
        if own_latch and name.startswith("latch_"):
            # round 12: the model has drawn its own latch since #327/#353 (lever, loop, keeper, bolt, foot on the
            # right face), in groups named as this chapter's own latch's (latch_lever, latch_loop), so it would be
            # drawn twice and ride this chapter's latch frame. This chapter keeps its own (LATCH_AZ), which its arm
            # poses were planned and audited against. Round 13: only this chapter (own_latch=True). Round 12 left it
            # out for every caller, so the atomizer clips (atom_base.build) lost the model's latch too: no base, foot
            # or bolt, and a lever and loop on no parent.
            continue
        grp = g("knob") if name == "hood_knob" else g(m["group"])    # its own group, so a grasp of it is just that
        wants = m["group"] in cut
        if wants and m.get("gone"):
            sc.add("w:" + name, m["whole"], m["color"], grp, opacity=m["opacity"])
            sc.cutrole["w:" + name] = "whole"
            sc.cut_f[grp] = 0.0
            continue
        op = ghost.get(name, m["opacity"])
        if wants and m["half"] is not None:
            sc.add(name, m["half"], m["color"], grp, opacity=op)
            if m["half_cut"] is not None:      # cut faces are planar: smooth shading draws them flat (CUT_SMOOTH)
                sc.add(name + "#cut", m["half_cut"], lighter(m["color"]), grp, opacity=op, smooth_shading=CUT_SMOOTH,
                       ambient=0.55, diffuse=0.5, specular=0.0)
            sc.add("w:" + name, m["whole"], m["color"], grp, opacity=m["opacity"])
            sc.cutrole.update({name: "half", name + "#cut": "half", "w:" + name: "whole"})
            sc.cut_f[grp] = 0.0
        elif name in ghost:
            sc.add(name, m["whole"], m["color"], grp, opacity=1.0)
            sc.ghost_of[name] = op
            sc.cut_f.setdefault(grp, 0.0)
        else:
            sc.add(name, m["whole"], m["color"], grp, opacity=op)
    for name, p in M.pipe_routes().items():
        sc.add("rp pipe " + name, pv.Spline(np.array(p["pts"], float), 120).tube(radius=p["r"], n_sides=14),
               p["color"], g("pipes"))
    for a in ("connector", "sonotrode", "booster", "transducer"):
        sc.parent[g(a)] = g("stack")
    sc.parent[g("stack")] = g("door")
    sc.parent[g("cover")] = g("door")
    sc.parent[g("plate")] = g("connector")
    sc.parent[g("upper")] = g("connector")
    sc.parent[g("arm")] = g("arm_base")
    sc.parent[g("rod")] = g("arm_base")
    sc.parent[g("nozzle")] = g("crucible")
    sc.parent[g("holder")] = g("crucible")
    sc.parent[g("splash")] = g("container")
    sc.parent[g("knob")] = g("hood")
    for grp in set(sc.group_of.values()):
        if grp.startswith("rp:") and grp not in sc.parent:
            sc.parent[grp] = "rp"
    sc.gmat["rp"] = T(RP)
    return ms


def set_cut(sc: Scene, f: float, groups=None):
    for k in list(sc.cut_f):
        if groups is None or k in groups:
            sc.cut_f[k] = f


FUR_G = [g(x) for x in FURNACE_CUT]
CH_G = [g(x) for x in CHAMBER_CUT]


class Pool:
    """The melt in the crucible (#124 steps.Pool), from model.variant_meshes() at a series of levels, cut open."""

    def __init__(self, sc, level=-30):
        self.sc = sc
        v = M.variant_meshes()
        self.levels = v["pool_levels"]
        self.meshes = v["pool_half"]
        body, cut = self.meshes[0]
        sc.add("pool", body, MELT, g("crucible"), ambient=0.75, diffuse=0.45, specular=0.5)
        sc.add("pool#cut", cut, lighter(MELT, 0.3), g("crucible"), ambient=0.85, diffuse=0.3, specular=0.0,
               smooth_shading=CUT_SMOOTH)
        self.set(level)

    def set(self, level, color=MELT):
        on = level > self.levels[0] - 0.5
        i = int(np.argmin(np.abs(self.levels - level)))
        body, cut = self.meshes[i]
        self.sc.set_mesh("pool", body)
        self.sc.set_mesh("pool#cut", cut)
        for n, c in (("pool", color), ("pool#cut", lighter(color, 0.3))):
            self.sc.alpha[n] = 1.0 if on else 0.0
            self.sc.color[n] = c


class Powder:
    """The powder heap in the container (#124 steps.Powder), cut open; it rides with the container."""

    def __init__(self, sc, level=0):
        self.sc = sc
        v = M.variant_meshes()
        self.levels = v["powder_levels"]
        self.meshes = v["powder_half"]
        col = C.POWDERS["Al"][0]
        sc.add("powder", self.meshes[0][0], col, g("container"), specular=0.05, ambient=0.3)
        sc.add("powder#cut", self.meshes[0][1], lighter(col, 0.25), g("container"), smooth_shading=CUT_SMOOTH,
               ambient=0.6, specular=0.0)
        self.set(level)

    def set(self, level):
        on = level >= self.levels[0]
        i = int(np.argmin(np.abs(self.levels - level)))
        body, cut = self.meshes[i]
        self.sc.set_mesh("powder", body)
        self.sc.set_mesh("powder#cut", cut)
        self.sc.alpha["powder"] = self.sc.alpha["powder#cut"] = 1.0 if on else 0.0


STREAM_TOP = M.NOZZLE_EXIT_Z


def add_stream(sc, radius=1.4):
    h = STREAM_TOP - M.IMPACT[2]
    cyl = pv.Cylinder(center=(0, 0, M.IMPACT[2] + h / 2), direction=(0, 0, 1), radius=radius, height=h, resolution=16)
    sc.add("stream", cyl, MELT, g("stream"), ambient=0.85, diffuse=0.4, shown=False)
    disc = pv.Cylinder(center=tuple(M.IMPACT + M.STACK_DIR * 0.4), direction=tuple(M.STACK_DIR), radius=7.0,
                       height=0.8, resolution=32)
    sc.add("film", disc, MELT, g("film"), ambient=0.85, diffuse=0.4, shown=False)
    sc.parent[g("film")] = g("plate")
    sc.parent[g("stream")] = "rp"


def stream(sc, on, thick=1.0, frac=1.0):
    sc.alpha["stream"] = 1.0 if on > 0.02 else 0.0
    sc.gmat[g("stream")] = S((thick, thick, max(frac, 0.01) * getattr(sc, "stream_k", 1.0)), (0, 0, STREAM_TOP))


def film(sc, on):
    sc.alpha["film"] = 1.0 if on else 0.0


def shake(sc, on):
    """The plate's vibration, exaggerated (1.2 mm along the axis, every other frame at 15 fps) so it shows."""
    sc.gmat[g("connector")] = T(M.STACK_DIR * (1.2 if (on and (sc.n * 15 // FPS) % 2) else 0.0))


FLYING, SLIDING, DROPPING = 0, 1, 2
DROP_R = 9.0
SLIDE_V, DROP_V = 900.0, 1200.0
CHUTE_C = np.array([M.CHUTE_X, 0.0])
OUTLET_R = 52.0 - DROP_R - 6.0
UPPER_BASE = M.TIP + M.STACK_DIR * M.PLATE_T


def floor_at(x):
    return np.maximum(M.CH_BOTTOM + DROP_R, M.SLOPE_C + DROP_R * math.sqrt(2) - np.asarray(x, float))


def chute_r(z):
    return np.interp(z, [M.CONT_Z[1] - 40, 340.0, 410.0, M.CH_BOTTOM + 20], [30.0, 30.0, 44.0, 44.0])


class Particles:
    """Droplets and powder as points drawn as spheres: #124's tiny ballistic model in slow motion, in the model's
    frame (the actor rides on "rp"). free=True: no chamber walls, just fall (the vent bubbles here)."""

    def __init__(self, sc, name, color, size=6.0, slowmo=0.22, seed=1, free=False, gravity=1.0):
        self.sc, self.name, self.slowmo, self.free, self.gravity = sc, name, slowmo, free, gravity
        self.rng = np.random.default_rng(seed)
        self.p = np.zeros((0, 3))
        self.v = np.zeros((0, 3))
        self.s = np.zeros(0, int)
        self.landed = 0
        sc.add(name, pv.PolyData(np.array([[0.0, 0.0, -500.0]])), color, g("fx"), render_points_as_spheres=True,
               point_size=size, ambient=0.4, smooth_shading=False)
        sc.parent[g("fx")] = "rp"
        sc.alpha[name] = 0.0

    def emit_spray(self, n, spread=1.0):
        if n <= 0:
            return
        r = self.rng
        sp = r.uniform(600, 1900, n) * spread
        d = (M.STACK_DIR[None, :] * r.uniform(0.35, 1.0, n)[:, None]
             + M.PLATE_UP[None, :] * r.uniform(-0.55, 0.9, n)[:, None]
             + np.array([0, 1.0, 0])[None, :] * r.uniform(0.05, 1.0, n)[:, None])
        d /= np.linalg.norm(d, axis=1)[:, None]
        p = M.IMPACT[None, :] + r.normal(0, 2.5, (n, 3))
        p[:, 1] = np.abs(p[:, 1]) + 1.0
        self.add(p, d * sp[:, None])

    def emit_drops(self, n, pos, vel):
        if n > 0:
            self.add(np.repeat(np.asarray(pos, float)[None, :], n, 0),
                     np.asarray(vel, float)[None, :] + self.rng.normal(0, 60, (n, 3)))

    def add(self, p, v, state=0):
        self.p = np.vstack([self.p, p])
        self.v = np.vstack([self.v, v])
        self.s = np.concatenate([self.s, np.full(len(p), state, int)])

    def clear(self):
        self.p, self.v, self.s = self.p[:0], self.v[:0], self.s[:0]
        self.step()

    def step(self, dt=None):
        if len(self.p):
            h = (dt or 1 / FPS) * self.slowmo
            self.v[:, 2] -= 9810 * h * self.gravity
            self.v *= (1 - 1.8 * h)
            self.p += self.v * h
            if self.free:
                keep = (self.p[:, 2] > 300) & (self.p[:, 2] < M.RIM + 38)
                self.p, self.v, self.s = self.p[keep], self.v[keep], self.s[keep]
            else:
                self._walls(h)
        pts = self.p if len(self.p) else np.array([[0.0, 0.0, -500.0]])
        self.sc.set_mesh(self.name, pv.PolyData(pts.copy()))
        self.sc.alpha[self.name] = 1.0 if len(self.p) else 0.0

    def _walls(self, h):
        p, v = self.p, self.v
        fly = self.s == FLYING
        x0, xc, rr = M.CH_X[0] + DROP_R, M.CH_X[1], M.CH_Y[1] - DROP_R
        for ax, lo, hi in ((0, x0, None), (1, 1.0, rr), (2, None, M.CH_TOP - DROP_R)):
            if lo is not None:
                hit = fly & (p[:, ax] < lo)
                p[hit, ax] = lo
                v[hit, ax] = np.abs(v[hit, ax]) * 0.15
            if hi is not None:
                hit = fly & (p[:, ax] > hi)
                p[hit, ax] = hi
                v[hit, ax] = -np.abs(v[hit, ax]) * 0.15
        dx = p[:, 0] - xc
        d = np.hypot(dx, p[:, 1]) + 1e-9
        hit = fly & (dx > 0) & (d > rr)
        if hit.any():
            n = np.column_stack([dx[hit] / d[hit], p[hit, 1] / d[hit]])
            p[hit, 0], p[hit, 1] = xc + n[:, 0] * rr, n[:, 1] * rr
            vn = (v[hit, :2] * n).sum(1)
            v[hit, :2] -= (1.15 * np.maximum(vn, 0.0))[:, None] * n
        q = p - UPPER_BASE
        t = q @ M.STACK_DIR
        rv = q - t[:, None] * M.STACK_DIR
        rad = np.linalg.norm(rv, axis=1) + 1e-9
        hit = fly & (t > -DROP_R) & (t < M.UPPER_L + DROP_R) & (rad < M.UPPER_R + DROP_R)
        if hit.any():
            n = rv[hit] / rad[hit, None]
            p[hit] = UPPER_BASE + t[hit, None] * M.STACK_DIR + n * (M.UPPER_R + DROP_R)
            vn = (v[hit] * n).sum(1)
            v[hit] -= (1.15 * np.minimum(vn, 0.0))[:, None] * n
        land = fly & (p[:, 2] <= floor_at(p[:, 0]))
        self.s[land] = SLIDING
        slide = self.s == SLIDING
        if slide.any():
            ps = p[slide]
            on_slope = ps[:, 0] < xc
            to = np.column_stack([CHUTE_C[0] - ps[:, 0], CHUTE_C[1] - ps[:, 1]])
            dist = np.linalg.norm(to, axis=1) + 1e-9
            vel = np.zeros_like(ps)
            vel[on_slope] = np.array([1.0, 0.0, 0.0]) * SLIDE_V
            vel[~on_slope, :2] = to[~on_slope] / dist[~on_slope, None] * SLIDE_V
            ps += vel * h
            ps[:, 2] = floor_at(ps[:, 0])
            v[slide] = 0.0
            p[slide] = ps
            at_outlet = np.hypot(ps[:, 0] - CHUTE_C[0], ps[:, 1] - CHUTE_C[1]) < OUTLET_R
            self.s[np.flatnonzero(slide)[at_outlet]] = DROPPING
        drop = self.s == DROPPING
        if drop.any():
            pd = p[drop]
            pd[:, 2] -= DROP_V * h
            off = pd[:, :2] - CHUTE_C[None, :]
            r = np.linalg.norm(off, axis=1) + 1e-9
            k = np.minimum(1.0, chute_r(pd[:, 2]) / r)
            pd[:, :2] = CHUTE_C[None, :] + off * k[:, None]
            p[drop] = pd
            v[drop] = 0.0
        gone = p[:, 2] < M.CONT_Z[1] - 20
        self.landed += int(gone.sum())
        self.p, self.v, self.s = p[~gone], v[~gone], self.s[~gone]


def add_gas(sc):
    """#124 gas_meshes(half=True): argon in the furnace and in the chamber, as a faint blue."""
    fur = pv.Cylinder(center=(0, 0, 1251), direction=(0, 0, 1), radius=128, height=186, resolution=72).merge(
        pv.Cylinder(center=(0, 0, 1412), direction=(0, 0, 1), radius=112, height=130, resolution=6))
    ch = M.tess(M.chamber_solid(M.CH_WALL + 1.0), 1.0).triangulate()
    ch = ch.merge(pv.Cylinder(center=(M.CHUTE_X, 0, (M.CONT_Z[0] + M.CH_BOTTOM) / 2), direction=(0, 0, 1),
                              radius=M.CONT_R - 6, height=M.CH_BOTTOM - M.CONT_Z[0] - 8, resolution=48).triangulate())
    fur = fur.clip(normal=(0, -1, 0), origin=(0, 0.5, 0))
    ch = ch.clip(normal=(0, -1, 0), origin=(0, 0.5, 0))
    sc.add("gas furnace", fur, ARGON, g("gas"), opacity=0.30, smooth_shading=False, specular=0.0, ambient=0.6)
    sc.add("gas chamber", ch, ARGON, g("gas"), opacity=0.22, smooth_shading=False, specular=0.0, ambient=0.6)
    sc.parent[g("gas")] = "rp"
    sc.alpha["gas furnace"] = sc.alpha["gas chamber"] = 0.0


def set_gas(sc, a):
    sc.alpha["gas furnace"] = sc.alpha["gas chamber"] = a


def hood(sc, deg):
    sc.gmat[g("hood")] = R((0, 1, 0), -deg, M.HINGE)


def rod_lift(sc, mm):
    sc.gmat[g("arm_base")] = T((0, 0, mm))


def flange_clamp(sc, f):
    """f = 1 closed round the joint, 0 open: the two halves 40 mm apart, front and back (#124)."""
    sc.gmat[g("flange_clamp")] = T((0, -40 * (1 - f), 0))
    sc.gmat[g("flange_clamp_b")] = T((0, 40 * (1 - f), 0))


def coil_glow(sc, on):
    for n in ("coil", "coil#cut", "w:coil"):
        if n in sc.actors:
            sc.color[n] = mix(M.COPPER, (1.0, 0.62, 0.30), on)
            sc.ambient[n] = 0.18 + 0.45 * on


# ------------------------------------------------------------------------------------------------ the MiR
class Mir:
    """A MiR250 with its cabinet and a UR10e (alloy_workflow.Mir), driving on (x, y, yaw). The first (group "amr",
    arm "ur") carries chapter 1's cup carrier and a cradle for the powder container; round 9's second unit (group
    "amrB", arm "urB", ``cargo=False``) comes for the lid. Both stand on a ballast plate (``BALLAST``)."""

    def __init__(self, sc, g: str = "amr", prefix: str = "ur", cargo: bool = True):
        self.sc, self.g, self.cargo = sc, g, cargo
        for name, (mesh, col) in P.mir250().items():
            kw = dict(ambient=0.8) if "light" in name else {}
            sc.add(f"{g}/{name}", mesh, col, g, **kw)
        if cargo:
            carrier, seats = C.carrier()
            sc.add(f"{g}/cup carrier", carrier.translate(CARRIER_AT, inplace=False), P.RACK_C, g)
            self.seats = [np.array(s, float) + CARRIER_AT for s in seats]
            cx, cy, cz = CRADLE_AT
            ring = C.lathe([(M.CONT_R + 1.0, 0), (M.CONT_R + 7.0, 0), (M.CONT_R + 7.0, CRADLE_H + 25.0),
                            (M.CONT_R + 1.0, CRADLE_H + 25.0)], res=64).translate((cx, cy, cz), inplace=False)
            floor = pv.Cylinder(center=(cx, cy, cz + 1.5), direction=(0, 0, 1), radius=M.CONT_R + 7.0,
                                height=3.0, resolution=64).triangulate()
            sc.add(f"{g}/cradle", ring.merge(floor), (0.30, 0.32, 0.36), g)
            self.cradle_seat = np.array([cx, cy, cz + 3.0])
        # round 9: the ballast plate, as low as a top module goes (on the MiR250's deck, under the cabinet), and
        # proud of the cabinet all round so it reads as a plate: dark steel with a yellow edge stripe (stability())
        for name, (mesh, col) in ballast_meshes().items():
            sc.add(f"{g}/{name}", mesh, col, g, specular=0.25)
        self.x, self.y, self.yaw = 0.0, 0.0, 0.0
        self.rb = RB.Robot(sc, A.ROBOT, g, T((*A.ARM_LOCAL, P.AMR_TOP)), q0=A.PARK_DEG, prefix=prefix)

    def set(self, x, y, yaw=0.0):
        self.x, self.y, self.yaw = x, y, yaw
        self.sc.gmat[self.g] = T((x, y, 0)) @ R((0, 0, 1), yaw)
        if self.rb.held is not None:
            self.rb.set()

    def drive(self, x1, y1):
        """Along a smoothstep S-curve to (x1, y1), its long axis on the tangent (it drives along its length), from rest
        to rest at the MiR250's 0.3 m/s^2 along the curve (props.s_curve, props.ramp_frac), over the step's time.
        Round 8: PR #321's ramped drive, brought over (it had the MiR at about twice its published acceleration)."""
        at, ps, s = P.s_curve(self.x, self.y, x1, y1)

        def up(u):
            f = P.ramp_frac(P.unease(u), s[-1], MIR_SPEED)
            self.set(*at(float(np.interp(f * s[-1], s, ps))))
        return up

    def secs(self, x1, y1=None):
        s = P.s_curve(self.x, self.y, x1, self.y if y1 is None else y1)[2]
        return max(1.2, P.ramp_secs(s[-1], MIR_SPEED))

    def world(self, p):
        return (self.sc.world(self.g) @ np.r_[p, 1.0])[:3]


def path_branch(rb, sc, poses, close, n_chk: int = 16) -> np.ndarray:
    """Round 14: of the IK solutions at poses[0], the one from which the arm can follow every pose (densely, as follow()
    does, no joint over 20 deg in a step) with the fewest hits of its own links (self and arm; what it holds and its
    fingertips on the tong may touch, as the audit allows); its joints at poses[0]. From the furnace's right, the
    nearest branch over the crucible put the forearm through the furnace's body as the tong went down the bore."""
    import collide
    dense = []
    for A0, A1 in zip(poses[:-1], poses[1:]):
        sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([A0[:3, :3], A1[:3, :3]])))
        k = max(4, int(np.linalg.norm(A1[:3, 3] - A0[:3, 3]) / 6.0))
        for t in np.linspace(0, 1, k, endpoint=False):
            Mx = np.eye(4)
            Mx[:3, :3] = sl([t]).as_matrix()[0]
            Mx[:3, 3] = A0[:3, 3] + (A1[:3, 3] - A0[:3, 3]) * t
            dense.append(Mx)
    dense.append(poses[-1])
    chk = rb.checker()
    world = chk.snapshot()
    cands = collide.ik_all(rb.model, inv(sc.world(rb.root)) @ poses[0], rb.q)
    if not cands:
        cands = [rb.solve(poses[0])]           # raises ValueError if out of reach: the move needs a new pose
    best, best_hits = cands[0], None
    for q0 in cands:
        q, path, ok = q0.copy(), [q0.copy()], True
        for Mx in dense[1:]:
            try:
                q2 = rb.solve(Mx, q)
            except ValueError:
                ok = False
                break
            if np.abs(q2 - q).max() > math.radians(20):
                ok = False
                break
            q = q2
            path.append(q)
        if not ok:
            continue
        hits = 0
        for i in np.linspace(0, len(path) - 1, n_chk).astype(int):
            hits += sum(1 for h in chk.collisions(path[i], close, world) if h[0] in ("self", "arm"))
        if best_hits is None or hits < best_hits:
            best, best_hits = q0, hits
        if hits == 0:
            break
    if best_hits:
        print(f"warning: {sc.label}: best branch down the path has {best_hits} hit(s)", flush=True)
    return best


def bonded(sc, m, drive_up, lower: bool = True):
    """update(u): a MiR250's drive with its ground shoes lifted for it (the first 10 %) and lowered onto the floor plate
    at the end (the last 10 %, lower=True), its bond lamp off while it drives and green once parked: the shoe-to-shoe
    and plate-to-bar readings pass (atom_ground; ours)."""
    G = sc.GND

    def up(u):
        if u <= 0.1:
            G.set_shoes(sc, m, 1.0 - u / 0.1)
            G.lamp(sc, m, "off")
        drive_up(window(u, 0.1, 0.9))
        if u >= 0.9 and lower:
            G.set_shoes(sc, m, (u - 0.9) / 0.1)
            G.lamp(sc, m, "green" if u >= 0.99 else "amber")
    return up


def straight(m, x1, y1):
    """update(u): a MiR250 driven straight to (x1, y1) along its heading (it is differential drive: the target must be
    ahead of or behind it), from rest to rest at its 0.3 m/s^2 (props.ramp_frac)."""
    x0, y0, yaw = m.x, m.y, m.yaw
    d = float(np.hypot(x1 - x0, y1 - y0))

    def up(u):
        f = P.ramp_frac(P.unease(u), d, MIR_SPEED) if d > 1e-6 else 1.0
        m.set(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, yaw)
    return up


def follow(rb, poses, max_jump=25.0):
    """A move of the grasp point through a list of 4x4 poses (piecewise, orientation slerped between them), IK solved
    now along the whole path so an impossible move fails before anything renders. Returns update(u)."""
    dense = []
    for A0, A1 in zip(poses[:-1], poses[1:]):
        sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([A0[:3, :3], A1[:3, :3]])))
        n = max(4, int(np.linalg.norm(A1[:3, 3] - A0[:3, 3]) / 6.0))
        for s in np.linspace(0, 1, n, endpoint=False):
            Mx = np.eye(4)
            Mx[:3, :3] = sl([s]).as_matrix()[0]
            Mx[:3, 3] = A0[:3, 3] + (A1[:3, 3] - A0[:3, 3]) * s
            dense.append(Mx)
    dense.append(poses[-1])
    q, path = rb.q.copy(), []
    for Mx in dense:
        q = rb.solve(Mx, q)
        path.append(q)
    path = np.array(path)
    jump = np.degrees(np.abs(np.diff(path, axis=0)).max()) if len(path) > 1 else 0.0
    if jump > max_jump:
        raise ValueError(f"path would flip the arm ({jump:.0f} deg in one step)")
    n = len(path) - 1

    def up(u):
        f = u * n
        i = min(int(f), n - 1)
        rb.set(path[i] + (path[i + 1] - path[i]) * (f - i))
    return up


def status(sc, **kv):
    rows = dict(getattr(sc, "_rows", {}))
    rows.update({k.replace("_", " "): v for k, v in kv.items()})
    sc._rows = rows
    sc.gauges = [(k, v) for k, v in rows.items() if v]


def W(p) -> np.ndarray:
    """A point in the rePowder model's frame -> the world."""
    return np.asarray(p, float) + RP


def cam(eye, at) -> list:
    """A camera given in the rePowder's frame."""
    return [tuple(W(eye)), tuple(W(at)), (0, 0, 1)]


# ------------------------------------------------------------------------------------------------ the cups
def add_cups(sc, mir):
    """The four charged Al cups (cup, Si powder and, round 15, chapter 1's AlSi10Mg top-up over it to the plug, plug
    pressed home), standing in the carrier's
    four pockets on the MiR. Each is a group cup0..cup3, its frame at the cup's base centre. The cups that end up at
    the back of the crucible (y > 0) get a copy halved through their own axis for the cutaway, and those at the front
    go with the half that is cut away."""
    top = C.FLOOR_Z + (C.FILL_TOP - C.FLOOR_Z) * C.fill_fraction("Al", "Si", 10.0)
    layers = [("powder", C.powder_profile(top), C.POWDERS["Si"][0])]
    if RUN.get("top_up"):       # round 15: chapter 1's pressed cups: the Si, then the top-up to the plug (alloy_press.py)
        pr = json.loads((OUT / "alloy_recipe_pressed.json").read_text())["runs"]["Al-10Si"]
        z_si = C.FLOOR_Z + (C.FILL_TOP - C.FLOOR_Z) * pr["column_mm_alloying"] / pr["column_mm_set"]
        rb = C.CUP_BORE_D / 2 - 0.05
        layers = [("powder", C.powder_profile(z_si), C.POWDERS["Si"][0]),
                  ("topup", [(0, z_si), (rb, z_si), (rb, C.FILL_TOP - 0.05), (0, C.FILL_TOP - 0.05)],
                   C.POWDERS["Al"][0])]
    parts = ["cup", "plug"] + [nm for nm, _, _ in layers]
    for k in range(N_CUPS):
        grp = f"cup{k}"
        sc.add(f"{grp}/cup", C.cup(), C.AL_5N, grp, specular=0.6)
        sc.add(f"{grp}/plug", C.plug().translate((0, 0, C.PLUG_HOME_Z), inplace=False), C.AL_5N, grp, specular=0.6)
        for nm, prof, col in layers:
            sc.add(f"{grp}/{nm}", C.lathe(prof), col, grp, specular=0.05)
        sc.parent[grp] = "amr"
        sc.gmat[grp] = T(mir.seats[k])
        if math.sin(math.radians(CUP_ANGLES[k])) > 0:       # at the back: halved through its axis (y >= 0 kept)
            for part, prof, col in [("cup", C.cup_profile(), C.AL_5N),
                                    ("plug", [(r, z + C.PLUG_HOME_Z) for r, z in C.plug_profile()], C.AL_5N)] + layers:
                sc.add(f"{grp}/{part}#h", half_lathe(prof), col, grp, specular=0.4 if part in ("cup", "plug") else 0.05)
                sc.cutrole[f"{grp}/{part}#h"] = "half"
                sc.cutrole[f"{grp}/{part}"] = "whole"
        else:                                               # at the front: in the half the cutaway removes
            for part in parts:
                sc.cutrole[f"{grp}/{part}"] = "whole"
        sc.cut_f[grp] = 0.0


def half_lathe(profile, res: int = 40) -> pv.PolyData:
    """The half of a lathe part with y >= 0 (the half the cutaway keeps), its cut faces capped."""
    pts = np.array([(r, 0.0, z) for r, z in profile], float)
    face = pv.PolyData(pts, faces=np.r_[len(pts), np.arange(len(pts))])
    return face.extrude_rotate(resolution=res, angle=180.0, capping=True, rotation_axis=(0, 0, 1)).triangulate().clean()


def heat_cups(sc, temp):
    c = temp_color(temp)
    amb = 0.18 + 0.55 * max(0.0, min(1.0, (temp - 450) / 400))
    for k in range(N_CUPS):
        for part in ("cup", "plug", "cup#h", "plug#h"):
            if f"cup{k}/{part}" in sc.actors:
                sc.color[f"cup{k}/{part}"] = c
                sc.ambient[f"cup{k}/{part}"] = amb


def cup_seat(k) -> np.ndarray:
    """The cup's base centre standing in the crucible, model frame: #222's slug_base_z, on the floor cone's rise."""
    a = math.radians(CUP_ANGLES[k])
    r_out = CUP_R + C.STOCK_D / 2 - C.EDGE_CHAMFER
    z = M.Z_CR + M.floor_z(r_out) + 0.05
    return np.array([CUP_R * math.cos(a), CUP_R * math.sin(a), z])


def cup_pose(k, r_b, z_b, tilt) -> np.ndarray:
    """The cup's frame (model): its base centre r_b from the axis on its radial line, z_b high, tipped `tilt` deg
    with its top leaning away from the axis (#222: "foot against the rod and its top leaning away from the adapter")."""
    a = math.radians(CUP_ANGLES[k])
    e = np.array([math.cos(a), math.sin(a), 0.0])
    t = np.array([-math.sin(a), math.cos(a), 0.0])
    Mx = R(t, tilt)
    Mx[:3, 3] = e * r_b + np.array([0, 0, z_b])
    return Mx


# The line the cup's axis follows down the bore, tipped TIP_DEG: its outer side 0.3 mm inside the bore at the rim (the
# meshes' facets stand up to 0.2 mm proud of the drawn circles). On it the cup's inner side meets the rod's adapter by
# about 0.3 mm in the model, #222's -0.09 mm (-2.1 to +0.5) "too close to call" squeeze, and its foot clears the rod.
LINE_R = M.CRUCIBLE_ID / 2 - 0.3 - C.STOCK_D / 2 / math.cos(math.radians(TIP_DEG))


def line_pose(k, depth):
    """The cup on LINE_R, its foot `depth` mm under the rim."""
    return cup_pose(k, LINE_R - depth * math.tan(math.radians(TIP_DEG)), M.RIM - depth, TIP_DEG)


def descent(k) -> list:
    """Cup poses (model frame) down into the crucible: beside the rod's adapter, over the bore; tipped, the foot over
    the bore's lip and clear of everything; the foot at the rim by the rod; and on down LINE_R to #222's tight spot,
    the cup's top just under the adapter."""
    d_tight = C.SLUG_L * math.cos(math.radians(TIP_DEG)) - M.ROD_ADAPTER_ABOVE_RIM + 0.3
    return [cup_pose(k, 22.0, M.RIM + 40.0, 0.0), cup_pose(k, LINE_R + 1.15, M.RIM + 8.0, TIP_DEG),
            line_pose(k, 0.0), line_pose(k, d_tight)]


def tip_in_path(k, release=0.78):
    """The held path and the slide (model frame). The arm carries the cup down `descent` to the fraction `release`
    of it and lets go there: as low as the 2F-85 can go (release_at). Lower, its fingertips would reach the filling
    cone and the bore, whose 57.1 mm the fingers' corners don't fit, or the wall thermocouple standing in the cone.
    The cup slides the rest of the way on its own, past the adapter, and down onto the floor cone. Returns (held,
    slide)."""
    d = descent(k)
    n = len(d) - 1
    at = pose_path(d, release)
    i = min(int(release * n), n - 1)
    held = [cup_pose(k, 30.0, M.RIM + 150.0, 0.0)] + d[:i + 1] + [at]
    seat = cup_seat(k)
    slide = [at] + d[i + 1:] + [cup_pose(k, CUP_R, seat[2] + 14.0, 0.0), cup_pose(k, CUP_R, seat[2], 0.0)]
    return held, slide


TONG_LINE_OUT = 0.0                   # mm the tong's line runs further out than LINE_R (see tong_clearance)


def tong_path(k) -> list:
    """Cup k's poses (model frame) as the tong carries it, all the way: over the crucible; #222's descent (beside the
    adapter, tipped 4.1 deg with the foot over the bore's lip, the foot at the rim by the rod, down the line to where
    the top passes under the adapter); then upright and in to its place, and down onto the floor cone."""
    seat = cup_seat(k)
    d = [cup_pose(k, 26.0, M.RIM + 70.0, 0.0)] + descent(k)
    if TONG_LINE_OUT:                                  # the two poses on the line, moved out along the radius
        a = math.radians(CUP_ANGLES[k])
        d = d[:3] + [T(np.array([math.cos(a), math.sin(a), 0.0]) * TONG_LINE_OUT) @ Mx for Mx in d[3:]]
    # under the adapter the top is free: stand the cup up as it goes on down, its outer side 0.3 mm inside the bore
    # at the rim all the way (line_pose for a tilt going from TIP_DEG to 0), then in to its place and down
    d_tight = C.SLUG_L * math.cos(math.radians(TIP_DEG)) - M.ROD_ADAPTER_ABOVE_RIM + 0.3
    up = []
    for s_ in (0.35, 0.7, 1.0):
        th = TIP_DEG * (1 - s_)
        dep = d_tight + (66.0 - d_tight) * s_
        lr = M.CRUCIBLE_ID / 2 - 0.3 - C.STOCK_D / 2 / math.cos(math.radians(th)) + TONG_LINE_OUT
        up.append(cup_pose(k, lr - dep * math.tan(math.radians(th)), M.RIM - dep, th))
    return d + up + [cup_pose(k, CUP_R, seat[2] + 5.0, 0.0), cup_pose(k, CUP_R, seat[2], 0.0)]


def _fcl_obj(mesh, Mx=None):
    import fcl
    m = mesh.triangulate()
    f = np.asarray(m.faces).reshape(-1, 4)[:, 1:].astype(np.int32)
    v = np.asarray(m.points, float)
    bvh = fcl.BVHModel()
    bvh.beginModel(len(v), len(f))
    bvh.addSubModel(v, f)
    bvh.endModel()
    o = fcl.CollisionObject(bvh, fcl.Transform())
    if Mx is not None:
        o.setTransform(fcl.Transform(Mx[:3, :3], Mx[:3, 3]))
    return o


def _dist(a, b) -> float:
    """Least distance between two FCL objects, mm; negative (the depth, roughly) when they overlap."""
    import fcl
    if fcl.collide(a, b, fcl.CollisionRequest(), fcl.CollisionResult()):
        res = fcl.CollisionResult()
        fcl.collide(a, b, fcl.CollisionRequest(num_max_contacts=50, enable_contact=True), res)
        return -max((c.penetration_depth for c in res.contacts), default=0.0)
    return float(fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult()))


def tong_clearance(n_per_seg: int = 14) -> dict:
    """Along each cup's tong path: the least clearance of the tong (jaws, bridge, stem), and of the cup it carries,
    to the sealing rod, its adapter, the crucible, the filling cone, the wall thermocouple and the cups already in;
    and the gripper's lowest point over the rim. Model frame, the rod seated and the lever up. Written to
    out/alloy_atomize_clearance.json."""
    ms = M.meshes()
    fixed = {"sealing rod": "sealing_rod", "rod adapter": "rod_adapter", "crucible": "crucible",
             "filling cone (top insulation)": "top_insulation", "thermocouple": "thermocouple"}
    obj = {k: _fcl_obj(ms[v]["whole"]) for k, v in fixed.items()}
    tm = tong_meshes()
    tong_parts = {"jaws": tm["tong_a jaw"][0].merge(tm["tong_b jaw"][0]),
                  "stem and bridge": tm["tong_a bar"][0].merge(tm["tong_b bar"][0])}
    cup_mesh = C.cup().merge(C.plug().translate((0, 0, C.PLUG_HOME_Z), inplace=False))
    rows = []
    for k in range(N_CUPS):
        path = tong_path(k)
        dense = [pose_path(path, f) for f in np.linspace(0, 1, n_per_seg * (len(path) - 1) + 1)]
        seated = {f"cup {j + 1}": _fcl_obj(cup_mesh, T(cup_seat(j))) for j in range(k)}
        best = {}
        for Mx in dense:
            F = tong_frame_for(k, Mx)
            movers = {"cup": _fcl_obj(cup_mesh, Mx)}
            movers.update({p: _fcl_obj(mesh, F) for p, mesh in tong_parts.items()})
            for who, o in movers.items():
                for what, w in list(obj.items()) + list(seated.items()):
                    if who == "cup" and what == "crucible" and Mx is dense[-1]:
                        continue                               # standing on its floor
                    d = _dist(o, w)
                    key = (who, what)
                    if key not in best or d < best[key][0]:
                        best[key] = (d, float(M.RIM - Mx[2, 3]))
        rows.append(dict(cup=k + 1, angle_deg=CUP_ANGLES[k],
                         least_clearance_mm={f"{a} to {b}": round(d, 2) for (a, b), (d, _) in sorted(best.items())},
                         where_foot_under_rim_mm={f"{a} to {b}": round(z, 1) for (a, b), (_, z) in
                                                  sorted(best.items())}))
    top_seated = cup_seat(0)[2] + C.SLUG_L
    return dict(cups=rows, seated_cup_tops_below_rim_mm=round(float(M.RIM - top_seated), 1),
                gripper_lowest_over_rim_mm=round(float(top_seated + TONG_GRASP - 30.0 - M.RIM), 1),
                note="The loading tong (tong_meshes, round 14): jaws 1.2 mm spring steel, 8 mm wide, 12 mm down the cup's "
                     "top on the two sides square to the crucible's radius; two 6 x 3.4 mm bars side by side, each "
                     "pinned at the top to one of the 2F-85's fingertips on its handle "
                     f"{TONG_GRASP:.0f} mm up. Distances by FCL on the meshes (the model's facets stand up to 0.2 mm "
                     "proud of the drawn circles), each the least along that cup's whole path (tong_path), with the "
                     "foot's depth under the rim where it happens; negative is an overlap. The cup's own squeeze past "
                     "the adapter is #222's -0.09 mm for a 3/4 in cup, which no tool changes.")


def release_at(rb, k, grip_of, steps: int = 90) -> tuple[float, np.ndarray]:
    """How far down `descent` (0..1) the arm can carry cup k, as it holds it now, with the gripper and the arm clear
    of everything (the filling cone, the crucible, the adapter, the thermocouple, the cups already in) and the cup
    touching nothing but the rod's adapter: #222's squeeze. Tried from each IK branch over the crucible; returns the
    deepest (the nearest branch of those that go as deep) and its joints at the pose over the crucible.
    `grip_of(Mx)`: the TCP pose for a cup pose Mx (model frame). Without the checker, 0.78 (the foot about 15 mm in
    the bore) and the nearest branch."""
    import collide
    above = grip_of(tip_in_path(k)[0][0])
    if RB.NO_PLAN or collide is None:
        return 0.78, rb.solve(above)
    chk = rb.checker()
    world = chk.snapshot()
    d = descent(k)

    def ok(q):                                       # holding it, and opening to let go
        return not any([h for h in chk.collisions(q, c, world) if h[0] != "held" or h[3] != g("rod")]
                       for c in (GRIP_CUP, (GRIP_CUP + GRIP_LET_GO) / 2, GRIP_LET_GO))
    cands = collide.ik_all(rb.model, inv(sc_world(rb)) @ above, rb.q) or [rb.solve(above)]
    fs = np.linspace(0.0, 0.85, steps + 1)               # no deeper than the foot ~25 mm in the bore
    depth = []
    for q0 in cands:
        got = -1
        if ok(q0):
            q = q0.copy()
            try:
                for i, f in enumerate(fs):
                    q2 = rb.solve(grip_of(pose_path(d, f)), q)
                    if np.abs(q2 - q).max() > math.radians(25) or not ok(q2):
                        break
                    q, got = q2, i
            except ValueError:
                pass
        depth.append(got)
    # the nearest branch that goes nearly as deep as the deepest (the nearer, the easier the move to it), and two
    # steps short of where it first touches anything
    top = max(depth)
    j = next(i for i, dd in enumerate(depth) if dd >= top - 3)
    return float(fs[max(0, depth[j] - 2)]) if depth[j] >= 0 else 0.0, cands[j]


def sc_world(rb) -> np.ndarray:
    return rb.sc.world(rb.root)


def pose_path(poses, f):
    """Piecewise-linear through 4x4 poses (positions lerped, rotations slerped), f in 0..1."""
    n = len(poses) - 1
    i = min(int(f * n), n - 1)
    s = f * n - i
    A0, A1 = poses[i], poses[i + 1]
    sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([A0[:3, :3], A1[:3, :3]])))
    Mx = np.eye(4)
    Mx[:3, :3] = sl([s]).as_matrix()[0]
    Mx[:3, 3] = A0[:3, 3] + (A1[:3, 3] - A0[:3, 3]) * s
    return Mx


def inv(Mx):
    Mi = np.eye(4)
    Mi[:3, :3] = Mx[:3, :3].T
    Mi[:3, 3] = -Mx[:3, :3].T @ Mx[:3, 3]
    return Mi


# ------------------------------------------------------------------------------------------------ the lid's knob
def knob_grasp() -> np.ndarray:
    """The grasp of the lid's knob, world frame. The knob is a 28 mm ball on a stalk on the hood's front-right
    face, its centre 12.7 mm off the face, so a level grasp from the front put the right finger through the hood.
    The pads go either side of the ball along the face, the fingers pointing down its slope and their width square
    to it: 3 mm out from the ball's centre, every part of the gripper is clear of the face."""
    c = np.array([M.HOOD_R0 * 0.62, -20.0, M.HOOD_Z0 + M.HOOD_H1 + 30.0]) + np.array([0.6, 0.0, 0.8]) * 38.0
    a0, a1 = M.HOOD_R0 * math.cos(math.pi / 6), M.HOOD_R1 * math.cos(math.pi / 6)
    n = np.array([math.cos(math.radians(-30.0)), math.sin(math.radians(-30.0)), (a0 - a1) / M.HOOD_H2])
    n /= np.linalg.norm(n)                                     # the face's outward normal (hexframe: a vertex on +x)
    t1 = np.cross(n, (0.0, 0.0, 1.0))
    t1 /= np.linalg.norm(t1)
    a = np.cross(n, t1)                                        # down the face's slope
    Mx = np.eye(4)
    Mx[:3, 0], Mx[:3, 1], Mx[:3, 2], Mx[:3, 3] = np.cross(n, a), n, a, W(c + n * 3.0)
    return Mx


HOOD_TOP = M.HOOD_Z0 + M.HOOD_H1 + M.HOOD_H2        # the lid's flat top, 1510 mm
PRESS_AT = (-25.0, -15.0)              # where arm 2 presses on the lid's top, model x, y (round 9): 139 mm from the
                                       # hinge, 0.47 of the latch's 293; 190 mm from arm 1's tool axis at the tab
PRESS_TILT = 25.0                      # degrees: the press leans away from arm 2's base, so the wrist stays in reach
PRESS_F = 100.0                        # N, arm 2's press (estimate): under the 111 N its 12.5 kg rated payload, less the
                                       # 1.2 kg gripper, would weigh
GRIP_PRESS = 1.0                       # the 2F-85 shut: its fingertips together make the pusher


def gripper_low(Tw: np.ndarray, close: float) -> float:
    """The lowest world z of the 2F-85 (fingers, coupling, wrist camera) with its grasp point at the pose Tw."""
    import ur_arm
    G = ur_arm.gripper_fk(close)
    F = Tw @ T((0.0, 0.0, -ur_arm.TCP_MM))
    low = 1e9
    for part, lst in ur_arm.gripper_meshes().items():
        for mesh, _, _ in lst:
            pts = np.c_[np.asarray(mesh.points, float), np.ones(mesh.n_points)] @ (F @ G[part]).T
            low = min(low, float(pts[:, 2].min()))
    return low


def press_pose(gap: float = 0.8) -> np.ndarray:
    """Arm 2's tool pose pressing down on the lid's top with its shut fingertips, the lowest of them `gap` mm over it
    (world). The tool leans PRESS_TILT away from arm 2's base (a straight-down press 1.5 m up is past its reach from
    the left of the first MiR250), with the wrist camera (tool0's -y) to the side."""
    base = np.array([B_AT[0] + A.ARM_LOCAL[0], B_AT[1] + A.ARM_LOCAL[1]])
    p = W((PRESS_AT[0], PRESS_AT[1], HOOD_TOP + 40.0))
    h = p[:2] - base
    h /= np.linalg.norm(h)
    a = math.radians(PRESS_TILT)
    Tw = P.tcp_frame(p, (h[0] * math.sin(a), h[1] * math.sin(a), -math.cos(a)), 90.0)
    Tw[2, 3] += HOOD_TOP + gap - gripper_low(Tw, GRIP_PRESS)
    return Tw


def arc_branch(rb, sc, grasp, pose_at, move, close, skip, n: int = 23, back: float = 110.0) -> np.ndarray:
    """The IK solution at `grasp` from which the arm can follow pose_at(u), u 0..1, while move(u) swings the part it
    holds (the lid, the lever), touching nothing but the actors named in `skip` (what it holds), and from which it
    can back off `back` mm clear too; the nearest such one. Falls back to the nearest solution."""
    import collide
    if RB.NO_PLAN or collide is None:
        return rb.solve(grasp)
    chk = rb.checker()
    Tb = inv(sc.world(rb.root)) @ grasp
    cands = collide.ik_all(rb.model, Tb, rb.q) or [rb.solve(grasp)]
    for q in cands:
        ok, qq = True, q.copy()
        for u in np.linspace(0.0, 1.0, n):
            move(u)
            try:
                q_new = rb.solve(pose_at(u), qq)
            except ValueError:
                ok = False
                break
            if np.abs(q_new - qq).max() > math.radians(20):     # a wrist or elbow flip on the way: follow() can't
                ok = False
                break
            qq = q_new
            if any(not any(k in h[2] for k in skip) for h in chk.collisions(qq, close, chk.snapshot())):
                ok = False
                break
        move(0.0)
        if not ok:
            continue
        try:
            q_back = rb.solve(grasp @ T((0, 0, -back)), q)
        except ValueError:
            continue
        if not chk.collisions(q_back, 0.0, chk.snapshot()):
            return q
    return cands[0]


def lever(sc, deg):
    """The sealing-rod lever swung up `deg` about its pivot on the post (model.py LEVER_AXIS, PIVOT)."""
    sc.gmat[g("arm")] = R(tuple(M.LEVER_AXIS), deg, tuple(M.PIVOT))


# ------------------------------------------------------------------------------------------------ the lid's latch
# Round 14 (Sterling, PR #318, 2026-11-20: at 17:28 "holding the lid down while working the latch seems unnecessary?
# It's also still missing the typical 'unlatching' step"): the chapter works the model's own latch (repowder/model.py,
# third pass: a lever pivoting at its top over a base on the housing, a wire loop on its own pivot hooked on a keeper
# on the lid, the pneumatic bolt through the base; the lid assembly turned onto the housing's right face by #353) with
# atom_latch.py's moves (atom_latch.Work): lever out over centre, back onto the slack loop, then the unlatching proper,
# the loop lifted off the keeper's hook and let fall over the folded lever; closing, the loop hooked on and the lever
# taken down over centre. No arm presses on the lid (Work's docstring says why). Rounds 6-13 drew a latch of their own
# here, on the front right (LATCH_AZ -30 deg): one lever pulled out and down by a tab, the loop never unhooked.


def _bx(x0, x1, y0, y1, z0, z1):
    return pv.Box(bounds=(x0, x1, y0, y1, z0, z1)).triangulate()


def _cy(c, d, r, h, res=24):
    return pv.Cylinder(center=c, direction=d, radius=r, height=h, resolution=res).triangulate()


# ------------------------------------------------------------------------------------------------ the loading tong
# Sterling (PR #318): "some interference between the gripper and the sealing rod when adding the charges ... I also
# don't like that it's just getting dropped inside from a high height. This also seems like something where a custom
# end effector might help." Round 14 (2026-11-20, at 18:06: "I'm confused how the loading tong is designed and how it
# works"): the tong is a pair of long fingers for the 2F-85, nothing more. Two flat spring-steel bars, 6 x 3.4 mm, lie
# side by side (one in front of the other along the crucible's radius) and slide past each other along x; each ends at
# the bottom in a short arm out to its jaw, and at the top in a handle half. The 2F-85's fingertips are pinned into the
# two handle halves (custom fingertip blocks, a 5 mm pin each), so each jaw moves exactly as the finger it is pinned
# to: closing the gripper the last 3 mm closes the jaws 3 mm onto the cup's top, opening it 3 mm opens them, opening
# it fully draws the pins out and leaves the tong standing in its holder on the MiR. A thin spring-steel flexure joins
# the halves at the top, so a tong left alone keeps its bars square and its jaws open; two collars along the stem keep
# the bars together. The jaws take the cup's top 12 mm on the two sides square to the crucible's radius, so below the
# handle nothing is wider than the cup and the 6 x 7.6 mm pair of bars; their faces are lined with ceramic paper so
# they don't weld to hot Al. The cup is let go standing on the floor cone: the arm sets it down, the gripper opens 3 mm,
# the jaws come off its sides, and the tong goes straight up. Ours, assumed, not built.
TONG_JAW_T, TONG_JAW_W, TONG_JAW_L = 1.2, 8.0, 12.0
TONG_STEM = (6.0, 7.6)                # the two bars together: x (the jaws' closing line) and y (along the radius)
TONG_BAR_Y = (0.4, 3.8)               # each bar's span in y from the middle: bar A at -y, bar B at +y
TONG_HALF_X = (1.6, 9.5)              # each handle half's span in x from the middle, shut: the pads clamp at +-9.5
TONG_GRASP = 185.0                    # the handle's centre, mm over the jaws' top (the cup's top)
TONG_OPEN = 1.6                       # mm each jaw (and its handle half) opens
GRIP_TONG, GRIP_TONG_OPEN = 0.80, 0.77
CUP_RAD = C.STOCK_D / 2
TONG_AT = (-381.0, 30.0)              # its holder, a sleeve hung on the cabinet's -x end, MiR-local (round 15: 30 mm
                                      # forward, as #364 proposed: at y = 0 the open fingers reached its left camera)
PIN_REST_Z = P.MIR["H"] + P.CAB_H + 110.0    # round 15: the lever's safety pin's axis on its rest on MiR250 1
TONG_A_C, TONG_B_C = (0.70, 0.72, 0.75), (0.40, 0.52, 0.70)   # the two halves: bright steel and blued steel
TONG_DK = (0.25, 0.26, 0.29)


def tong_meshes() -> dict:
    """{part: (mesh, colour, group)} in the tong's frame, shut on a cup: origin the cup's top centre, z up its axis, x
    the jaws' closing line. Groups: tong_a and tong_b (a half each: handle half, bar with its arm, jaw, liner; they
    slide on x, tong_jaws), tong (the flexure at the top and the two collars)."""
    bx0, bx1 = TONG_BAR_Y
    hx0, hx1 = TONG_HALF_X
    sx = TONG_STEM[0] / 2
    xj = CUP_RAD + TONG_JAW_T / 2
    z_top = TONG_GRASP + 18.0
    out = {}
    for s, grp, col, dark in ((-1, "tong_a", TONG_A_C, (0.22, 0.23, 0.26)), (1, "tong_b", TONG_B_C, (0.14, 0.21, 0.34))):
        y0, y1 = sorted((s * bx0, s * bx1))
        hx = sorted((s * hx0, s * hx1))
        out[f"{grp} handle"] = (_bx(hx[0], hx[1], -15.0, 15.0, TONG_GRASP - 18.0, z_top), dark, grp)
        bar = _bx(-sx, sx, y0, y1, 9.0, TONG_GRASP - 17.0)                       # 1 mm into its handle half
        arm = _bx(*sorted((s * (xj + TONG_JAW_T / 2), -s * sx)), y0, y1, 4.0, 9.0)
        out[f"{grp} bar"] = (bar.merge(arm), col, grp)
        out[f"{grp} jaw"] = (_bx(s * xj - TONG_JAW_T / 2, s * xj + TONG_JAW_T / 2, -TONG_JAW_W / 2, TONG_JAW_W / 2,
                                 -TONG_JAW_L, 9.0), col, grp)
        out[f"{grp} liner"] = (_bx(*sorted((s * (CUP_RAD + 0.05), s * (CUP_RAD + 0.4))), -TONG_JAW_W / 2 + 0.6,
                                   TONG_JAW_W / 2 - 0.6, -TONG_JAW_L + 0.6, 2.0), (0.96, 0.95, 0.90), grp)
        out[f"{grp} pin hole"] = (_cy((s * (hx1 + 0.25), 0.0, TONG_GRASP), (1, 0, 0), 2.6, 0.6, res=20),
                                  (0.04, 0.04, 0.05), grp)
    fl = _bx(-9.0, 9.0, -13.0, 13.0, z_top + 3.0, z_top + 6.5)               # the flexure's bridge
    for s in (-1, 1):
        fl = fl.merge(_bx(s * 5.5 - 0.4, s * 5.5 + 0.4, -11.0, 11.0, z_top, z_top + 3.0))     # its two leaves
    out["tong flexure"] = (fl, TONG_DK, "tong")
    out["tong collars"] = (_bx(-6.2, 6.2, -5.0, 5.0, 70.0, 74.0).merge(_bx(-6.2, 6.2, -5.0, 5.0, 130.0, 134.0)),
                           TONG_DK, "tong")
    return out


def add_tong(sc, mir):
    """The tong standing in its holder (a sleeve) on the MiR's cabinet top."""
    for name, (mesh, col, grp) in tong_meshes().items():
        sc.add(name, mesh, col, grp, specular=0.6)
    sc.parent["tong_a"] = sc.parent["tong_b"] = "tong"
    tong_jaws(sc, 1.0)                    # left alone, the flexure holds the jaws open
    top = P.MIR["H"] + P.CAB_H
    z0 = top - 140.0                      # the sleeve hangs on the cabinet's end, its rim level with the cabinet top
    x, y = TONG_AT
    # round 11: the tab that hangs the sleeve on the cabinet's end runs from the sleeve's outside wall (it ran from
    # the sleeve's axis, filling half the bore where the tong's stem stands: the stricter audit read it 6-25 mm deep)
    sleeve = C.lathe([(0.0, 0), (18.0, 0), (18.0, 140.0), (14.0, 140.0), (14.0, 6.0), (0.0, 6.0)], res=40).translate(
        (x, y, z0), inplace=False).merge(_bx(x + 17.0, -P.MIR["L"] / 2 + 40, y - 22, y + 22, z0 + 60, z0 + 76))
    sc.add("amr/tong holder", sleeve, (0.30, 0.32, 0.36), "amr")
    sc.parent["tong"] = "amr"
    sc.gmat["tong"] = T((x, y, z0 + 6.0 + TONG_JAW_L + 1.0)) @ R((0, 0, 1), 90.0)
    return sc.gmat["tong"].copy()


def tong_jaws(sc, f):
    """f = 1: the jaws (and the handle halves) open TONG_OPEN each; 0: shut on a cup."""
    sc.gmat["tong_a"] = T((-TONG_OPEN * f, 0, 0))
    sc.gmat["tong_b"] = T((TONG_OPEN * f, 0, 0))


def _project(pl, pts, size) -> np.ndarray:
    """World points -> pixel (x, y) in a pyvista plotter's picture of `size`."""
    m = pl.camera.GetCompositeProjectionTransformMatrix(size[0] / size[1], -1, 1)
    Mx = np.array([[m.GetElement(i, j) for j in range(4)] for i in range(4)])
    p = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ Mx.T
    p = p[:, :3] / p[:, 3:4]
    return np.c_[(p[:, 0] + 1) / 2 * size[0], (1 - (p[:, 1] + 1) / 2) * size[1]]


def _font(px: int, bold: bool = False):
    from PIL import ImageFont
    f = scene.FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    try:
        return ImageFont.truetype(str(f), px)
    except OSError:
        return ImageFont.load_default()


def tong_figure() -> Image.Image | None:
    """Round 14: the tong in one picture, for the chapter's close-up. Left: taken apart, every part labelled. Right,
    magnified 4 times: its jaws shut on a cup's top in the bore, and open on the floor cone with the cup let go. Drawn
    off screen once (pyvista), labelled with PIL. None if no renderer (the audit)."""
    if AUDIT:
        return None
    W_, H_ = 1500, 1000
    tm = tong_meshes()
    cup_top = C.SLUG_L                    # a plain cylinder for the cup here: the scene's lathed cup shades badly on white
    cup = pv.Cylinder(center=(0, 0, cup_top / 2), direction=(0, 0, 1), radius=CUP_RAD, height=cup_top,
                      resolution=64).triangulate()

    def shot(meshes, eye, at, up, size, parallel=None):
        pl = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
        pl.set_background("white")
        for mesh, col in meshes:
            m_ = mesh.extract_surface().triangulate().compute_normals(auto_orient_normals=True, split_vertices=True,
                                                                     feature_angle=35.0)
            pl.add_mesh(m_, color=col, smooth_shading=True, specular=0.3, ambient=0.25)
        pl.camera_position = [eye, at, up]
        if parallel:
            pl.enable_parallel_projection()
            pl.camera.parallel_scale = parallel
        img = Image.fromarray(pl.screenshot(return_img=True))
        return pl, img

    # left: exploded. The two halves pulled apart along x and back along y, the flexure and collars lifted off
    explode = {"tong_a": (-34.0, -10.0, 0.0), "tong_b": (34.0, 10.0, 0.0), "tong": (0.0, 0.0, 0.0)}
    parts, anchors = [], {}
    for name, (mesh, col, grp) in tm.items():
        dx = np.array(explode[grp])
        if name == "tong flexure":
            dx = dx + (0.0, 0.0, 22.0)
        if name == "tong collars":
            dx = dx + (0.0, 0.0, 0.0)
        parts.append((mesh.translate(tuple(dx), inplace=False), col))
        c = np.array(mesh.center) + dx
        anchors[name] = c
    AL_FIG = (0.74, 0.75, 0.78)                      # the cups lighter than in the scene, on white
    parts.append((cup.translate((0, 0, -cup_top - 30.0), inplace=False), AL_FIG))
    pl, left = shot(parts, (420.0, -640.0, 260.0), (0.0, 0.0, 74.0), (0, 0, 1), (760, H_), parallel=182.0)
    xy = {k: _project(pl, [v], (760, H_))[0] for k, v in anchors.items()}
    xy["cup"] = _project(pl, [(0.0, 0.0, -30.0 - cup_top / 2)], (760, H_))[0]
    xy["flexure"] = _project(pl, [anchors["tong flexure"]], (760, H_))[0]
    xy["collar"] = _project(pl, [(0.0, 5.0, 72.0)], (760, H_))[0]
    pl.close()
    # right: the jaws in the bore, magnified: shut on the cup's top (the arm carrying it), open on the floor cone
    jaws_only = lambda f: [(m.translate(((-1 if g_ == "tong_a" else 1) * TONG_OPEN * f, 0, 0), inplace=False), c)  # noqa
                           for n_, (m, c, g_) in tm.items() if g_ != "tong" and "handle" not in n_]
    cup_here = cup.translate((0, 0, -cup_top), inplace=False)
    pl2, shut = shot(jaws_only(0.0) + [(cup_here, AL_FIG)],
                     (0.0, -400.0, 0.0), (0.0, 0.0, -6.0), (0, 0, 1), (740, H_ // 2), parallel=40.0)
    pts_shut = _project(pl2, [(-CUP_RAD - 0.6, -4.0, -6.0), (CUP_RAD + 0.6, -4.0, -6.0), (0.0, -4.0, -40.0),
                              (-3.0, -4.0, 20.0)], (740, H_ // 2))
    pl2.close()
    floor = _bx(-30.0, 30.0, -12.0, 12.0, -cup_top - 6.0, -cup_top)
    pl3, opened = shot(jaws_only(1.0) + [(cup_here, AL_FIG), (floor, (0.25, 0.25, 0.28))],
                       (0.0, -400.0, 0.0), (0.0, 0.0, -6.0), (0, 0, 1), (740, H_ // 2), parallel=40.0)
    pts_open = _project(pl3, [(-CUP_RAD - 2.2, -4.0, -6.0), (CUP_RAD + 2.2, -4.0, -6.0), (0.0, -4.0, 6.0)],
                        (740, H_ // 2))
    pl3.close()
    fig = Image.new("RGB", (W_, H_), "white")
    fig.paste(left, (0, 0))
    fig.paste(shut, (760, 0))
    fig.paste(opened, (760, H_ // 2))
    d = ImageDraw.Draw(fig)
    f, fb, fs = _font(26), _font(30, True), _font(22)
    ink, red = (25, 28, 34), (178, 34, 34)

    def lab(text, at, xy, color=ink):
        """A leader from the part (at) to the text, whose top left is xy; the line meets the text's nearer side."""
        w = max(d.textlength(t, font=f) for t in text.split("\n"))
        tx = xy[0] if xy[0] > at[0] else xy[0] + w
        d.line([tuple(at), (tx, xy[1] + 15)], fill=color, width=2)
        d.ellipse([at[0] - 4, at[1] - 4, at[0] + 4, at[1] + 4], fill=color)
        d.multiline_text(tuple(xy), text, fill=color, font=f, spacing=4)

    def note(text, xy, font):
        box = d.multiline_textbbox(tuple(xy), text, font=font, spacing=4)
        d.rectangle([box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4], fill=(255, 255, 255))
        d.multiline_text(tuple(xy), text, fill=ink, font=font, spacing=4)
    d.text((20, 14), "The loading tong, taken apart", fill=ink, font=fb)
    lab("flexure: holds the\nhalves square", xy["flexure"], (470, 52))
    lab("handle half A:\npinned to the\nleft fingertip", xy["tong_a handle"], (20, 300))
    lab("handle half B:\npinned to the\nright fingertip", xy["tong_b handle"], (560, 150))
    lab("two bars, side\nby side, slide\npast each other", xy["tong_a bar"], (20, 520))
    lab("collars", xy["collar"], (560, 330))
    lab("jaws, lined with\nceramic paper", xy["tong_b jaw"], (560, 690))
    lab("5N Al cup: the\njaws take its\ntop 12 mm", xy["cup"], (470, 840))
    d.line([(760, 0), (760, H_)], fill=(200, 200, 205), width=3)
    d.line([(760, H_ // 2), (W_, H_ // 2)], fill=(200, 200, 205), width=3)
    for (x_, y_), s_ in ((pts_shut[0], 1), (pts_shut[1], -1)):
        x_ += 760
        d.line([(x_ - s_ * 80, y_), (x_ - s_ * 14, y_)], fill=red, width=6)
        d.polygon([(x_ - s_ * 14, y_ - 10), (x_ - s_ * 14, y_ + 10), (x_ - s_ * 1, y_)], fill=red)
    note("Gripper closed: jaws shut on the cup (x4)", (780, 14), fb)
    note("Closing the 2F-85 the last 3 mm closes the jaws 3 mm:\neach jaw moves with the fingertip it is pinned to.",
         (780, H_ // 2 - 70), fs)
    for (x_, y_), s_ in ((pts_open[0], -1), (pts_open[1], 1)):
        x_, y_ = x_ + 760, y_ + H_ // 2
        d.line([(x_ - s_ * 4, y_), (x_ + s_ * 56, y_)], fill=red, width=6)
        d.polygon([(x_ + s_ * 56, y_ - 10), (x_ + s_ * 56, y_ + 10), (x_ + s_ * 70, y_)], fill=red)
    x_, y_ = pts_open[2][0] + 760, pts_open[2][1] + H_ // 2
    d.line([(x_, y_ + 30), (x_, y_ - 30)], fill=red, width=6)
    d.polygon([(x_ - 10, y_ - 30), (x_ + 10, y_ - 30), (x_, y_ - 46)], fill=red)
    note("Set down: gripper opened 3 mm", (780, H_ // 2 + 14), fb)
    note("The cup stands on its own; the jaws come off its sides\nand the tong goes straight up the bore.",
         (780, H_ - 74), fs)
    d.rectangle([0, 0, W_ - 1, H_ - 1], outline=(150, 150, 155), width=3)
    return fig


def show_pic(sc, pic: Image.Image | None, frac: float = 0.46, corner: str = "right", title: str | None = None):
    """Round 14: a picture inset over the frame (the tong's figure, the melt-stream camera's view), `frac` of its width,
    top right (or left), under the title bar; None takes it away. Drawn by the overlay at every output size."""
    sc._pic = None if pic is None else (pic, frac, corner, title)


def wrap_overlay(sc):
    """Wrap the scene's overlay so it also draws show_pic's inset (and the steering inset's live picture)."""
    orig = sc.overlay

    def overlay(img, scale, anchors):
        img = orig(img, scale, anchors)
        pic = getattr(sc, "_pic", None)
        if pic is not None:
            im, frac, corner, title = pic
            if callable(im):
                im = im()
            w = int(img.width * frac)
            h = int(im.height * w / im.width)
            small = im.resize((w, h), Image.LANCZOS)
            m = int(16 * img.width / 1280)
            x0 = img.width - w - m if corner == "right" else m
            y0 = int(66 * img.width / 1280)
            img.paste(small, (x0, y0))
        return img
    sc.overlay = overlay


# ------------------------------------------------------------------------------------------------ steering the plate
# Round 14 (Sterling, PR #318, 2026-11-20: "we can probably have the two arms working together to adjust the position
# of the plate in real-time during the several minutes of atomization"). Where the stream lands on the plate drifts in
# a pour: the nozzle wears and its bore can part-block (a trip freezes it, DAL Nov 5), which bends the stream; the plate
# erodes where the stream lands. The lab sets the landing once, by hand, before the run: the stack slid in its housing
# until the stream lands 75 mm from the plate's hole, 7 mm clear of the upper sonotrode (model.py SETUPS["measured"],
# #261; it can land 68-108 mm from the hole), and the plate is only 20.8 mm wide. Ours, to check with AMAZEMET: a
# two-axis landing stage between the chamber's door and the stack's housing, sealed by an edge-welded bellows, so the
# stack can be moved under argon during the pour without opening anything:
#   u, along the stack's axis, +-10 mm (8 mm a turn): slides the stack in or out. Sliding it in by u moves the landing
#     u mm nearer the hole (the plate's face is square to the axis, the stream vertical): model.py landing().
#   v, across, along y, +-6 mm (8 mm a turn): moves the plate sideways under the stream, which stays where it is.
# Each axis is a lead screw ending in a three-lobed knob the 2F-85 holds and turns with its wrist (a turn of the knob
# is a turn of wrist 3). Arm 2, at the door's front left, holds the u knob; arm 1, in front, the v knob; both hold on for
# the whole pour. The sensing is DAL PR 189's front view-port wide camera, the one that sees the landing (round 15:
# atom_cameras, the door's camera sees only the nozzle and the stream's top): the stream is the brightest thing in its
# picture, and the plate's edges and hole are found in the first frames of the pour; it gives where the stream meets
# the plate, along and across it, in mm (the plate's own 119.6 x 20.8 mm for scale). The cell controller asks for a
# correction when the landing is more than 1 mm from its
# target, so the arms turn a knob an eighth or a quarter of a turn now and then, not all the time.
STAGE_S = (78.0, 134.0)               # the stage along the axis, mm out from the door's plane (PORT): its base on the
                                      # end of the door's port boss (76 mm out), its carriage short of the stack's
                                      # cover (147 mm out); the booster passes through the bellows
STAGE_LEAD = 8.0                      # mm a turn on either axis: coarse, so no correction turns the wrist past half a
                                      # turn (a wrap-spring brake holds each screw when its knob is let go)
STAGE_KNOB_R = 18.0                   # the three-lobed knobs: 36 mm across, 22 mm long
LAND_TARGET = (75.0, 0.0)             # mm along the plate from its hole, and across it: the lab's set-up (#261)
KNOB_SENSE = {"u": 1.0, "v": -1.0}    # which way each knob turns for + (the v screw's thread or gearbox reversed): so
                                      # arm 1's wrist 3 turns away from its +360 deg stop, not into it (round 14's audit)


def stage_frame() -> np.ndarray:
    """The stage's frame, model: origin on the stack's axis at the carriage (STAGE_S[1] out from the door's plane), z
    out along the axis (down and to the left, -STACK_DIR), y along the model's y, x = y cross z (up the slope)."""
    z = -np.asarray(M.STACK_DIR, float)
    y = np.array([0.0, 1.0, 0.0])
    x = np.cross(y, z)
    F = np.eye(4)
    F[:3, 0], F[:3, 1], F[:3, 2] = x, y, z
    F[:3, 3] = np.asarray(M.PORT, float) - np.asarray(M.STACK_DIR, float) * STAGE_S[1]
    return F


def stage_meshes() -> dict:
    """{name: (mesh, colour, group)} of the landing stage, model frame: stage_base (on the door: the bellows' fixed
    flange and the u screw's bearing block), stage_u (the carriage, which slides on the axis, with the v guide), stage_v
    (the clamp ring round the stack's housing, which slides on y), the bellows (drawn on stage_base), the two knobs."""
    F = stage_frame()
    s0, s1 = STAGE_S
    L = s1 - s0

    def tf(mesh):
        return mesh.transform(F, inplace=False)
    ours, dark, steel = (0.20, 0.42, 0.75), (0.14, 0.24, 0.42), (0.78, 0.79, 0.81)
    base = _bx(-78.0, 78.0, -78.0, 78.0, -L - 4.0, -L)                          # on the door's port boss
    base = base.merge(_bx(64.0, 84.0, -14.0, 14.0, -L, -6.0))                    # the u screw's bearing block (up-slope)
    bell = None
    for k in range(9):                                                          # the edge-welded bellows: 9 convolutions
        z0 = -L + 2.0 + k * (L - 8.0) / 9.0
        ring = C.lathe([(42.0, 0.0), (55.0, 0.0), (55.0, 2.2), (42.0, 2.2)], res=48).translate((0, 0, z0),
                                                                                               inplace=False)
        bell = ring if bell is None else bell.merge(ring)
    carriage = _bx(-70.0, 70.0, -70.0, 70.0, -6.0, 6.0)
    carriage = carriage.merge(_bx(58.0, 76.0, -10.0, 10.0, -L + 6.0, -6.0))     # the u nut's arm, back to its screw
    u_screw = _cy((74.0, 0.0, -L / 2 + 10.0), (0, 0, 1), 4.0, L + 30.0, res=16)
    # each screw ends in a right-angle gearbox with its knob on top, facing up, so the 2F-85 comes down onto it from above,
    # as an arm on a MiR250 reaches best (level, at the stage's height, its links folded into its own cabinet: round 14's
    # first audit). The knobs are hex, 32 mm across the flats: the pads close on two flats. Model frame from here.
    ku, kv = knob_axes()["u"], knob_axes()["v"]

    def gearbox(c):                                                             # a 30 mm cube under a knob
        return pv.Box(bounds=(c[0] - 15.0, c[0] + 15.0, c[1] - 15.0, c[1] + 15.0, c[2] - 15.0, c[2] + 15.0)).triangulate()
    u_gbox = gearbox(ku[0] - ku[1] * KNOB_UP).merge(_cy(tuple(ku[0] - ku[1] * 32.0), tuple(ku[1]), 6.0, 22.0))
    u_knob = hex_knob(ku[0] - ku[1] * 11.0, ku[1], ku[2])
    ring = C.lathe([(56.0, -8.0), (66.0, -8.0), (66.0, 8.0), (56.0, 8.0)], res=48).translate((0, 0, 14.0),
                                                                                           inplace=False)
    v_screw = _cy((0.0, -107.0, 14.0), (0, 1, 0), 4.0, 94.0, res=16)
    v_knob = hex_knob(kv[0] - kv[1] * 11.0, kv[1], kv[2])
    v_gbox = gearbox(kv[0] - kv[1] * KNOB_UP).merge(_cy(tuple(kv[0] - kv[1] * 32.0), tuple(kv[1]), 6.0, 22.0))
    v_block = _bx(-14.0, 14.0, -98.0, -58.0, 4.0, 24.0)
    return {"stage base": (tf(base), dark, "stage_base"), "stage bellows": (tf(bell), steel, "stage_base"),
            "stage carriage": (tf(carriage), ours, "stage_u"), "stage u screw": (tf(u_screw), steel, "stage_base"),
            "stage u gearbox": (u_gbox, dark, "stage_base"),
            "stage v gearbox": (v_gbox, dark, "stage_u"),
            "stage u knob": (u_knob, (0.10, 0.10, 0.11), "stage_uknob"),
            "stage ring": (tf(ring), ours, "stage_v"), "stage v block": (tf(v_block), dark, "stage_u"),
            "stage v screw": (tf(v_screw), steel, "stage_v"),
            "stage v knob": (v_knob, (0.10, 0.10, 0.11), "stage_vknob")}


def knob_axes() -> dict:
    """{"u": (outer face centre, axis out, flat normal), "v": ...}: each knob's top face, the direction it faces (up,
    leaning out: the 2F-85 comes down onto it) and the normal of the flats its pads close on; model frame, stage at
    rest. Each sits on a gearbox (a 30 mm cube) at its screw's end: the u screw's outer end up-slope of the stack, the v
    screw's front end."""
    F = stage_frame()
    au = np.array([-0.45, -0.30, 0.84])                           # up, leaning out towards each arm (MiR250 2 at the
    av = np.array([0.30, -0.45, 0.84])                            # front left, MiR250 1 in front): the hands stay
    au, av = au / np.linalg.norm(au), av / np.linalg.norm(av)     # clear of DAL's left camera unit on the door and the
    gu = (F @ np.r_[74.0, 0.0, 25.0, 1.0])[:3]                     # door's lower clamp (round 14's audit)
    gv = (F @ np.r_[0.0, -170.0, 14.0, 1.0])[:3]                   # the u screw's end; the v screw's front end
    return {"u": (gu + au * KNOB_UP, au, np.array([0.0, 1.0, 0.0]) - au * au[1]),
            "v": (gv + av * KNOB_UP, av, np.array([1.0, 0.0, 0.0]) - av * av[0])}


KNOB_UP = 57.0                         # a knob's top face over its gearbox's centre: 15 (the box) + a 20 mm neck + 22


def hex_knob(c, a, fn, af: float = 32.0, length: float = 22.0) -> pv.PolyData:
    """A hex knob: centre c, axis a, two flats with normal +-fn, `af` across the flats, `length` long (model frame)."""
    a = np.asarray(a, float) / np.linalg.norm(a)
    fn = np.asarray(fn, float) - a * float(np.dot(fn, a))
    fn = fn / np.linalg.norm(fn)
    t = np.cross(a, fn)
    r = af / 2 / math.cos(math.radians(30.0))
    ring = [math.cos(math.radians(30.0 + 60.0 * k)) * r * fn + math.sin(math.radians(30.0 + 60.0 * k)) * r * t
            for k in range(6)]
    c = np.asarray(c, float)
    pts = [c - a * length / 2 + q for q in ring] + [c + a * length / 2 + q for q in ring]
    faces = [6, 0, 1, 2, 3, 4, 5, 6, 11, 10, 9, 8, 7, 6]
    for k in range(6):
        k2 = (k + 1) % 6
        faces += [4, k, k2, 6 + k2, 6 + k]
    return pv.PolyData(np.array(pts), np.array(faces)).triangulate()


def stage_knob_grasp(which: str, turns: float = 0.0) -> np.ndarray:
    """The 2F-85 on a stage knob, world: the TCP on the knob's axis at its middle, coming in along -axis, the pads on two
    flats; the knob (and so the hand) turned `turns` about its axis."""
    c, a, fn = knob_axes()[which]
    G = np.eye(4)
    z = -a
    x = fn - a * float(np.dot(fn, a))
    x = x / np.linalg.norm(x)
    G[:3, 0], G[:3, 1], G[:3, 2], G[:3, 3] = x, np.cross(z, x), z, W(c - a * 11.0)
    return G @ R((0, 0, 1), 360.0 * KNOB_SENSE[which] * turns)


def stage_move(sc, u: float, v: float):
    """The stage at (u, v) mm: the carriage, the stack and its cover slid u along the axis (+: in), the clamp ring, the
    stack and its cover v along y."""
    sd = np.asarray(M.STACK_DIR, float)
    sc.gmat[g("stage_u")] = T(tuple(sd * u))
    sc.gmat[g("stage_v")] = T((0.0, v, 0.0))
    off = T(tuple(sd * u + np.array([0.0, v, 0.0])))
    sc.gmat[g("stack")] = off
    sc.gmat[g("cover")] = off
    # slid in, the plate meets the stream higher; 2 mm short, as the stream's flat end meets the 45 deg plate 1.4 mm
    # deep at its upper edge (the audit: 3 mm once the plate moved)
    sc.stream_k = 1.0 - (u * math.sqrt(2.0) + 2.0) / (STREAM_TOP - M.IMPACT[2])


def stage_knob(sc, which: str, turns: float):
    """A knob turned `turns` about its axis (the same sense as stage_knob_grasp's hand)."""
    c, a, _ = knob_axes()[which]
    sc.gmat[g(f"stage_{which}knob")] = R(tuple(-a), 360.0 * KNOB_SENSE[which] * turns, tuple(c - a * 11.0))


def landing_of(u: float, v: float, drift=(0.0, 0.0)) -> tuple[float, float]:
    """(mm along the plate from its hole, mm across it) where the stream lands with the stage at (u, v) and the
    stream drifted `drift` (along, across) since the set-up. Sliding in by u brings it u nearer the hole; moving the
    plate +v puts the stream v towards the plate's -y edge."""
    return LAND_TARGET[0] - u + drift[0], LAND_TARGET[1] - v + drift[1]


def steer_picture(state: dict, size=(900, 520)) -> Image.Image:
    """The front wide camera's view of the plate as the controller sees it (a schematic, not footage): the plate face
    on, its hole and the upper sonotrode at its back end, the target, the landing now and its trail, and the last
    correction each arm made."""
    W_, H_ = size
    im = Image.new("RGB", size, (18, 20, 24))
    d = ImageDraw.Draw(im)
    f, fb, fs = _font(24), _font(26, True), _font(21)
    d.text((18, 12), "Front wide camera: where the stream lands (schematic)", fill=(235, 235, 240), font=fb)
    px = 6.2                                                       # px a mm
    x0, yc = 70, 250
    Lp, Wp = M.PLATE_L, M.PLATE_W
    d.rectangle([x0, yc - Wp / 2 * px, x0 + Lp * px, yc + Wp / 2 * px], fill=(70, 72, 78), outline=(150, 150, 160))
    hx = x0 + M.HOLE_E * px
    d.ellipse([hx - 4 * px, yc - 4 * px, hx + 4 * px, yc + 4 * px], fill=(30, 30, 34))
    d.rectangle([x0, yc - M.UPPER_R * px, x0 + 2 * M.UPPER_R * px, yc + M.UPPER_R * px], outline=(200, 200, 210),
                width=2)
    d.text((x0, yc + M.UPPER_R * px + 6), "upper sonotrode", fill=(200, 200, 210), font=fs)
    tx, ty = LAND_TARGET
    cx, cy = hx + tx * px, yc + ty * px
    d.text((cx - 60, yc - Wp / 2 * px - 34), "target 75 mm, +-1", fill=(120, 220, 120), font=fs)
    trail = state.get("trail", [])
    for i, (a, b) in enumerate(trail[-40:]):
        r = 3
        c = int(110 + 140 * i / max(1, len(trail[-40:])))
        d.ellipse([hx + a * px - r, yc + b * px - r, hx + a * px + r, yc + b * px + r], fill=(c, int(c * 0.55), 30))
    a, b = state.get("now", LAND_TARGET)
    d.ellipse([hx + a * px - 7, yc + b * px - 7, hx + a * px + 7, yc + b * px + 7], fill=(255, 150, 40),
              outline=(255, 230, 150), width=2)
    d.rectangle([cx - 1.0 * px, cy - 1.0 * px, cx + 1.0 * px, cy + 1.0 * px], outline=(90, 220, 90), width=2)
    d.line([(cx - 2.2 * px, cy), (cx + 2.2 * px, cy)], fill=(90, 220, 90), width=1)
    d.line([(cx, cy - 2.2 * px), (cx, cy + 2.2 * px)], fill=(90, 220, 90), width=1)
    d.text((x0 + Lp * px - 300, yc + Wp / 2 * px + 6), "plate, face on: 119.6 x 20.8 mm", fill=(200, 200, 210), font=fs)
    d.text((hx - 16, yc - Wp / 2 * px - 30), "hole", fill=(200, 200, 210), font=fs)
    err = (a - tx, b - ty)
    d.text((18, 360), f"landing: {a:5.1f} mm along, {b:+4.1f} mm across", fill=(235, 235, 240), font=f)
    d.text((18, 394), f"off target: {err[0]:+4.1f} along, {err[1]:+4.1f} across (acts past 1 mm)",
           fill=(255, 200, 120) if max(abs(err[0]), abs(err[1])) > 1.0 else (150, 220, 150), font=f)
    d.text((18, 436), f"arm 2, u knob (along): {state.get('u_turns', 0.0):+5.2f} turns, stack {state.get('u', 0.0):+4.1f} mm",
           fill=(200, 210, 230), font=fs)
    d.text((18, 466), f"arm 1, v knob (across): {state.get('v_turns', 0.0):+5.2f} turns, plate {state.get('v', 0.0):+4.1f} mm",
           fill=(200, 210, 230), font=fs)
    d.rectangle([0, 0, W_ - 1, H_ - 1], outline=(150, 150, 155), width=3)
    return im


def tong_frame_for(k, Mx) -> np.ndarray:
    """The tong's frame (model) holding cup k whose frame is Mx: at the cup's top centre, along its axis, the jaws
    square to the crucible's radius at the cup's place."""
    a = math.radians(CUP_ANGLES[k])
    t = np.array([-math.sin(a), math.cos(a), 0.0])
    z = Mx[:3, 2] / np.linalg.norm(Mx[:3, 2])
    x = t - z * (t @ z)
    x /= np.linalg.norm(x)
    F = np.eye(4)
    F[:3, 0], F[:3, 1], F[:3, 2] = x, np.cross(z, x), z
    F[:3, 3] = (Mx @ np.r_[0.0, 0.0, C.SLUG_L, 1.0])[:3]
    return F


# ------------------------------------------------------------------------------------------------ will the MiR tip?
# Sterling (PR #318): "whether the base is heavy enough to compensate for a lot of load from being exerted via the
# arm". The sums for the arm pulling the latch open and pressing the lid shut, at the pose the chapter uses.
MASS = dict(mir250=97.0,                      # MiR250 spec sheet
            ur10e=33.3,                       # UR10e datasheet (its links below, UR's dynamics parameters)
            control_box=12.0,                 # UR e-Series control box (UR spec sheet: 12 kg)
            cabinet=25.0,                     # the top cabinet's frame and panels: estimate
            gripper=1.2,                      # 2F-85 0.925 kg + wrist camera and adapter: estimate
            on_top=3.0)                       # carrier, cups, tong, cradle: estimate
UR10E_LINKS = (7.369, 13.051, 3.989, 2.1, 1.98, 0.615)   # kg, shoulder .. wrist 3 (UR's DH/dynamics page); base: rest
# Round 9 (Sterling, PR #318, 2026-11-05 22:56: "the mobile bases will need to be heavy enough (and the center of
# gravity low enough)"): each MiR250 stands on a 40 mm steel plate, 760 x 550 mm, on its deck under the cabinet: the
# lowest place a top module can carry weight (the MiR250 itself is a closed chassis). Ours, not a product; it doubles
# as the top module's base plate. Round 6-8: 32 mm, 724 x 524, 95 kg, flush with the cabinet (a dark band at its foot)
BALLAST = dict(L=760.0, W=550.0, T=40.0)      # mm
BALLAST_T = BALLAST["T"]
BALLAST_KG = 7.85e-6 * BALLAST["L"] * BALLAST["W"] * BALLAST["T"]          # 131 kg of steel
MIR250_PAYLOAD = 250.0                        # kg (MiR250 spec sheet)


def ballast_meshes() -> dict:
    """The ballast plate, MiR-local: dark steel on the deck, a yellow band round its top edge."""
    L, Wd, H, t = BALLAST["L"], BALLAST["W"], P.MIR["H"], BALLAST["T"]
    plate = pv.Box(bounds=(-L / 2, L / 2, -Wd / 2, Wd / 2, H, H + t - 7)).triangulate()
    band = pv.Box(bounds=(-L / 2, L / 2, -Wd / 2, Wd / 2, H + t - 7, H + t)).triangulate()
    return {"ballast plate": (plate, (0.17, 0.18, 0.20)), "ballast edge": (band, (0.93, 0.74, 0.10))}
WHEELS = (325.0, 225.0)                       # the support rectangle, +-x, +-y, MiR-local: the corner casters (estimate)
DRIVE_SHARE = 0.5                             # share of the weight on the two drive wheels (estimate)
MU = 0.6                                      # drive wheel on the floor: the low end of the 0.6-0.8 MiR asks of a
                                              # floor (MiR250 user guide, section 16)
LATCH_F = dict(expected=100.0, design=200.0)  # N at the lever: Kipp's K0080 cover latches take 100 / 150 / 200 N of
                                              # hand force for 2 / 4 / 7 kN held (notes/alloy_atomize.md)
LID_KG = 10.0                                 # the lid (estimate): the model's hood is 810 cm3 of 5 mm steel, 6.4 kg,
                                              # with its CoG 166 mm from the hinge; a real one is lined: call it 10
LID_KNOB_N = round(LID_KG * 9.81 * 166.0 / 281.0)   # its weight on the knob, 281 mm from the hinge, as it starts up: 58 N


def stability(mir, q, P_tool, F_dir, ballast: bool) -> dict:
    """Tipping and sliding of the MiR250 with the UR10e at joints q, a force F_dir (unit, world, on the robot) at
    P_tool. Returns the force that would tip it about its weakest edge, the force that would slide it, and the CoG."""
    import ur_arm
    W0 = mir.sc.world(mir.g)
    inv0 = inv(W0)
    fk = ur_arm.fk(A.ROBOT, q)
    root = inv0 @ mir.sc.world(mir.rb.root)
    pos = {k: (root @ fk[k])[:3, 3] for k in ("base", "shoulder", "upper_arm", "forearm", "wrist1", "wrist2",
                                              "wrist3", "tool0")}
    H = P.MIR["H"]
    items = [(MASS["mir250"], (0.0, 0.0, 120.0)), (MASS["control_box"], (0.0, 0.0, H + 150.0)),
             (MASS["cabinet"], (0.0, 0.0, H + P.CAB_H / 2)),
             (MASS["on_top"] if mir.cargo else 0.0, (-100.0, 0.0, H + P.CAB_H + 40.0)),
             (MASS["ur10e"] - sum(UR10E_LINKS), pos["base"]), (UR10E_LINKS[0], pos["shoulder"]),
             (UR10E_LINKS[1], (pos["upper_arm"] + pos["forearm"]) / 2),
             (UR10E_LINKS[2], (pos["forearm"] + pos["wrist1"]) / 2), (UR10E_LINKS[3], pos["wrist1"]),
             (UR10E_LINKS[4], pos["wrist2"]), (UR10E_LINKS[5], pos["wrist3"]), (MASS["gripper"], pos["tool0"])]
    if ballast:
        items.append((BALLAST_KG, (0.0, 0.0, H + BALLAST_T / 2)))
    m = sum(k for k, _ in items)
    G = sum(k * np.asarray(p, float) for k, p in items) / m
    Wt = m * 9.81
    Pl = (inv0 @ np.r_[P_tool, 1.0])[:3]
    Fl = inv0[:3, :3] @ np.asarray(F_dir, float)
    ax, ay = WHEELS
    edges = {"+x": ((ax, -ay), (1, 0)), "-x": ((-ax, ay), (-1, 0)), "+y": ((ax, ay), (0, 1)), "-y": ((-ax, -ay), (0, -1))}
    tip = {}
    for name, (a, u) in edges.items():
        A_ = np.array([a[0], a[1], 0.0])
        u = np.array([u[0], u[1], 0.0])
        e = np.cross((0, 0, 1.0), u)
        arm_F = float(np.cross(Pl - A_, Fl) @ e)               # N mm per N of force: > 0 overturns
        keep = Wt * float(-(G - A_) @ u)                       # N mm the weight holds it down with
        tip[name] = dict(restoring_Nm=round(keep / 1000, 1), lever_mm=round(arm_F, 1),
                         tips_at_N=round(keep / arm_F, 0) if arm_F > 1e-6 else None)
    worst = min((v["tips_at_N"], k) for k, v in tip.items() if v["tips_at_N"] is not None)
    h = float(np.hypot(Fl[0], Fl[1]))
    slide = MU * DRIVE_SHARE * Wt / h if h > 1e-6 else None
    return dict(mass_kg=round(m, 1), cog_mm=[round(float(x)) for x in G], force_point_mm=[round(float(x)) for x in Pl],
                force_dir=[round(float(x), 3) for x in Fl], edges=tip, tips_at_N=worst[0], tips_about=worst[1],
                slides_at_N=round(slide, 0) if slide else None)


def ur_arm_tcp() -> float:
    import ur_arm
    return float(ur_arm.TCP_MM)


def tong_tcp(F) -> np.ndarray:
    """The 2F-85's grasp of the tong whose frame is F: on the handle, pointing down the tong, fingers on its x."""
    G = np.eye(4)
    G[:3, 0], G[:3, 1], G[:3, 2] = F[:3, 0], -F[:3, 1], -F[:3, 2]
    G[:3, 3] = F[:3, 3] + F[:3, 2] * TONG_GRASP
    return G


# ------------------------------------------------------------------------------------------------ the movie
def build():
    data = None if LITE else lab.meshes()
    idata = None if LITE else tour.load(["glovebox"])
    sc = Scene(NAME, TITLE, mp4=False)
    if not (PREVIEW or AUDIT):              # the 3-D render goes to out/clean/ first; splice() writes the final MP4
        RAW.mkdir(parents=True, exist_ok=True)
        # fragmented, so a render that is cut off still leaves a playable file; fast, since splice() re-encodes it
        mp4 = part_paths(PART[0])[0] if PART else RAW_MP4
        sc.mp4 = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{sc.size[0]}x{sc.size[1]}",
             "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
             "-pix_fmt", "yuv420p", "-movflags", "+frag_keyframe+empty_moov", str(mp4)], stdin=subprocess.PIPE)
        sc.mp4_path = mp4
    if os.environ.get("ARM_AUDIT_RENDER") and not (PREVIEW or AUDIT):
        import collide                      # the audit of ARM_AUDIT=1, run alongside the render: one pass for both
        sc.auditor = collide.Auditor(sc)
        sc.frame_hooks.append(sc.auditor)
    sc.slots = []                           # where the real footage goes: (beat, MP4 frame, GIF frame, step label)
    sc.intro = 0.8
    L = None
    if not LITE:
        with FL.two_shuttle():              # round 8: setup_lab's floor, the second Shuttle at x = 3630
            L = A.Lab(sc, data, robot=False)
        L.show_gauges = False
        L.skin(0.0)(1.0)
        L.apply_state()
    sc.add("line floor", pv.Plane(center=(1200, -900, -1.5), direction=(0, 0, 1), i_size=34000, j_size=18000),
           A.FLOOR_C, "floor", ambient=1.0, diffuse=0.0, specular=0.0, smooth_shading=False)
    if not LITE:
        inst, ents = idata["glovebox"]
        tour.Rig(sc, inst, ents, "glovebox:", at=FL.floor_at("glovebox", inst.bbox()))
        ents = line.aconity_entries()
        pts = np.vstack([e["mesh"].points for e in ents.values() if e["mesh"].n_points])
        lo, hi = pts.min(0), pts.max(0)
        for n, e in ents.items():
            sc.add(n, e["mesh"], e["color"], "aconity", opacity=e["opacity"])
        sc.gmat["aconity"] = FL.floor_at("aconity", (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))     # x = 6950
        # round 18 (#303, PR #318): the lab's own floor props on the north row (lab_props.py), which this chapter
        # never drew: the rePowder's B570 post with the batch's kit board, its 680R and pail, the powder point behind
        # them, the gas panel, the Class D posts between the Shuttles and at the Aconity, ESD stands, bond plates.
        # The same floor as chapter 3's (alloy_print.LAB_PROPS_BOX); nothing hung on the racking or the roof
        import lab_props
        lab_props.add(sc, lab_props.box(-8000.0, 8300.0, -2400.0, 2700.0), powder_point=True)
    for n in list(sc.actors):                   # the merged rePowder: replaced by its parts
        if n.startswith("repowder:"):
            sc.alpha[n] = 0.0
    # round 14: the model's latch with atom_latch's redrawn parts and moves (atom_latch.Work). atom_base sets
    # ATOMIZE_LITE for its own clips as it is imported; this chapter read LITE already, so it is put back after
    lite_env = os.environ.get("ATOMIZE_LITE")
    import atom_base as AB
    import atom_latch as AL
    if lite_env is None:
        os.environ.pop("ATOMIZE_LITE", None)
    sc.AB, sc.AL = AB, AL
    load_rp(sc, ghost={"stack_cover": 0.35})
    # round 15 (round 14 (C)'s report: the turnaround's clips pull it before lifting the lever, this chapter didn't):
    # the sealing-rod lever's safety pin through its eye, as the crucible clips draw it (atom_crucible_tools.pin_meshes;
    # without the eye's cross hole, so soft for the audit)
    import atom_crucible_tools as CT
    sc.CT = CT
    for name, (mesh, col) in CT.pin_meshes(M.Z_ARM).items():
        sc.add(name, mesh, col, "safety_pin", specular=0.4)
    sc.parent["safety_pin"] = g("arm")
    sc.gmat["safety_pin"] = np.eye(4)
    sc.soft = set(getattr(sc, "soft", ())) | set(sc.members("safety_pin"))
    AL.swap_latch(sc)
    AB.set_joints(sc, lid=0.0, latch=0.0, loop=0.0, bolt=1.0, door=0.0, clamp0=0.0, clamp1=0.0)   # at atmosphere
    # DAL PR 189's three viewport cameras and their displays (atom_cams, as the turnaround's camera clip has them);
    # the top one's arm parked for loading (its "parked" dimple, over the blue frame)
    import atom_cams as CAMS
    CAMS.add_units(sc)
    CAMS.set_top_arm(sc, 1.0)
    # the plate's landing stage on the door (ours, round 14)
    for name, (mesh, col, grp) in stage_meshes().items():
        sc.add(name, mesh, col, g(grp), specular=0.4)
    sc.parent[g("stage_base")] = g("door")
    sc.parent[g("stage_uknob")] = g("stage_base")
    sc.parent[g("stage_u")] = g("stage_base")
    sc.parent[g("stage_v")] = g("stage_u")
    sc.parent[g("stage_vknob")] = g("stage_u")
    for grp in ("stage_base", "stage_u", "stage_v", "stage_uknob", "stage_vknob"):
        sc.gmat[g(grp)] = np.eye(4)
    stage_move(sc, 0.0, 0.0)
    for k in range(4):
        sc.show(sc.members(g(f"slug{k}")), 0.0)
    pool = Pool(sc, level=-30)
    powder = Powder(sc, level=0)
    add_stream(sc)
    add_gas(sc)
    spray = Particles(sc, "spray", (0.40, 0.41, 0.46), size=5.5)
    drops = Particles(sc, "drops", MELT, size=7.0, slowmo=0.35, seed=2)
    vent = Particles(sc, "vent", (0.80, 0.86, 0.92), size=4.5, slowmo=0.6, seed=3, free=True, gravity=-0.02)
    mir = Mir(sc)
    mir.set(*A.AMR_XY, 0.0)
    mir_b = Mir(sc, g="amrB", prefix="urB", cargo=False)      # round 9: the second unit, for the lid
    mir_b.set(*B_HOME, 0.0)
    add_cups(sc, mir)
    sc.tong_home = add_tong(sc, mir)
    # round 15: the pin's rest on MiR250 1, where the crucible clips have it (atom_crucible_tools.LAY1["pin"]): a thin
    # fin the shaft lies on, its T-handle out over the end
    px, py = CT.LAY1["pin"]
    top = P.MIR["H"] + P.CAB_H
    sc.add("amr/pin rest", _bx(px - 3.0, px + 3.0, py - 15.0, py + 15.0, top, PIN_REST_Z - 1.6).merge(
        _bx(px - 20.0, px + 20.0, py - 20.0, py + 20.0, top, top + 6.0)), CT.FIX, "amr")
    flange_clamp(sc, 1.0)
    # round 14: ground within reach (atom_ground, the vacuum clip's design): the lab's bonded floor plates at the
    # atomizer's MiR spots, as lab._repowder() draws them for the other scenes (hidden here with the merged copy), and
    # each MiR250's two sprung shoes and bond lamp
    import atom_ground as GND
    sc.GND = GND
    for name, (mesh, col) in GND.fixture_meshes().items():
        sc.add(f"rp {name}", mesh, col, "rp", specular=0.2)
    for m_ in (mir, mir_b):
        GND.add_shoes(sc, m_, down=0.0)
        GND.add_lamp(sc, m_, "off")
    wrap_overlay(sc)
    return sc, L, mir, pool, powder, spray, drops, vent, mir_b


def fast_forward(sc, first: int, last: int | None = None):
    """Draw only sub-steps first..last-1: the others' frames are counted but not drawn (ATOMIZE_TAIL, ATOMIZE_PART),
    so a changed ending can be spliced onto an earlier render (see the notes), or the parts rendered side by side."""
    snap = sc.snap

    def maybe(n=1):
        if len(sc.substeps) < first or (last is not None and len(sc.substeps) >= last):
            sc.want_still = False
            sc.n += n
            return None
        return snap(n)
    sc.snap = maybe


def slot(sc, beat: str):
    """Mark where the real footage for `beat` goes: the frame the next sub-step would start on. The view at that
    moment is kept without its text, for footage shown beside the model."""
    if PREVIEW or AUDIT or len(sc.substeps) < TAIL or (PART and not PART[0] <= len(sc.substeps) < PART[1]):
        return
    png = RAW / f"{NAME}_slot_{beat}.png"
    Image.fromarray(sc.render_base()).save(png)
    sc.slots.append(dict(beat=beat, frame=sc.n, gif=len(sc.gif_frames), label=sc.label, model_png=str(png)))


def finish(sc):
    """Save the 3-D render to out/clean/ (its MP4, its GIF frames as PNGs, its JSON with the footage slots), then
    splice the footage in. ARM_AUDIT=1 renders nothing: it only writes out/collisions/alloy_atomize.json."""
    if PREVIEW or AUDIT:
        if AUDIT:                          # where each sub-step's frames are, to read the audit's frame numbers by
            Path("/tmp/alloy_atomize_substeps.json").write_text(json.dumps(sc.substeps, indent=0))
        return sc.save()
    raw_json, raw_gif = (part_paths(PART[0])[1:] if PART else (RAW_JSON, RAW_GIF))
    if raw_gif.exists():
        shutil.rmtree(raw_gif)
    raw_gif.mkdir(parents=True)
    for i, im in enumerate(sc.gif_frames):
        im.save(raw_gif / f"{i:05d}.png", compress_level=1)
    n_gif = len(sc.gif_frames)
    sc.gif_frames, sc.gif = [], False
    info = sc.save()                                   # the MP4 in RAW, the still and out/alloy_atomize.json
    if sc.auditor is not None:                         # ARM_AUDIT_RENDER=1
        sc.auditor.save()
    # round 15: under VIZ3D_HD (or VIZ3D_CLEAN) scene.save writes the JSON beside its MP4 in out/clean/, so read it
    # there; reading out/'s was round 14's 1080p meta, and the splice cut a 720p render with 1080p frame sizes
    src = (scene.OUT / "clean" if (scene.HD or scene.CLEAN) else OUT) / f"{NAME}.json"
    meta = json.loads(src.read_text())
    meta.update(slots=sc.slots, gif_frames=n_gif, gif_fps=scene.GIF_FPS, gif_size=list(scene.GIF_SIZE))
    if PART:
        meta.update(part=list(PART))
    raw_json.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    print(info, flush=True)
    return None if PART else splice()


def merge() -> str:
    """Join the parts of a render made with ATOMIZE_PART (in sub-step order) into out/clean/'s single render, then
    splice the footage in."""
    metas = sorted((json.loads(p.read_text()) for p in RAW.glob(f"{NAME}_3d_part*.json")), key=lambda m: m["part"][0])
    lst = RAW / "parts.txt"
    lst.write_text("".join(f"file '{part_paths(m['part'][0])[0].name}'\n" for m in metas))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(RAW_MP4)], check=True)
    if RAW_GIF.exists():
        shutil.rmtree(RAW_GIF)
    RAW_GIF.mkdir(parents=True)
    k, slots = 0, []
    for m in metas:
        for sl in m["slots"]:
            slots.append(dict(sl, gif=sl["gif"] + k))
        for pth in sorted(part_paths(m["part"][0])[2].glob("*.png")):
            shutil.copy(pth, RAW_GIF / f"{k:05d}.png")
            k += 1
    meta = dict(metas[-1])
    meta.pop("part", None)
    meta.update(slots=slots, gif_frames=k)
    RAW_JSON.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    print(f"merged {len(metas)} parts: {k} GIF frames, {len(slots)} slots", flush=True)
    return splice()


def movie():
    sc, L, mir, pool, powder, spray, drops, vent, mir_b = build()
    if TAIL or PART:
        fast_forward(sc, *(PART or (TAIL,)))
    rb = mir.rb
    n = 5
    m_cup = RUN["charge_g"]
    ps = powder_sums()
    four, full225, full400 = ps["charges"]
    st = dict(pf=0.0, pc=0.0, o2=None, t=24.0, us="off")

    def show_g(**kw):
        st.update(kw)
        rows = {"Arm 1": st.get("arm"), "MiR250 1": st.get("mir"), "Arm 2": st.get("armB"),
                "MiR250 2": st.get("mirB"), "Charge": st.get("charge"),
                "Pressure": f"{st['p_abs']:.1f} mbar" if st.get("p_abs") is not None else None,
                "Furnace": f"{st['pf']:+.0f} mbar" if st.get("p_on") else None,
                "Chamber": f"{st['pc']:+.0f} mbar" if st.get("p_on") else None,
                "O₂": f"{st['o2']:.0f} ppm" if st.get("o2") is not None else None,
                "T (wall)": f"{st['t']:.0f} °C" if st.get("t_on") else None,
                "US": st.get("us") if st.get("us_on") else None,
                "Container": st.get("cont")}
        sc._rows = {}
        status(sc, **{k: v for k, v in rows.items() if v})

    # ---------------------------------------------------------------- places
    AL = sc.AL
    # Round 14: MiR250 1 works from the right of the furnace, where atom_latch.py's audited latch moves have it
    # (atom_latch.A_AT: the latch is on the housing's right face since #353 turned the lid assembly), and loads the
    # cups from there too; MiR250 2 from the front left (atom_latch.B_AT), for the lid's knob. For the pour both go to
    # the chamber's door side, each to one axis of the plate's landing stage (STEER_A, STEER_B, model frame).
    x_load, y_load = RP[0] + AL.A_AT[0], RP[1] + AL.A_AT[1]
    x_lid, y_lid = RP[0] + AL.B_AT[0], RP[1] + AL.B_AT[1]
    STEER_A = (-50.0, -950.0, 0.0)                    # MiR250 1 in the pour: in front, its arm on the v knob
    STEER_B = (-900.0, -470.0, 0.0)                   # MiR250 2: front left, its arm on the u knob; both clear of
                                                      # the vacuum pump left of the door (x -880..-420, y 120..340)
    y_park = -2450.0                                  # the MiR broadside, 260 mm clear of the view port
    x_wait = RP[0] + 1150.0                           # out of the cutaway's line of sight, in front of the HX
    x_cont = RP[0] + M.CHUTE_X - 320.0                # arm base 320 mm left of the container: room to reach in
    y_cont = -2650.0                                  # and 200 mm further out than for the lid: closer, the forearm
                                                      # comes down through the MiR's own cabinet to the low handle
    CAM_WIDE = [(-1500, -9200, 4300), (-1900, -1500, 900), (0, 0, 1)]
    CAM_LOAD = cam((1800, -2100, 2350), (40, -40, 1250))      # round 14: from the front right, over arm 1's shoulder
    CAM_TOP = cam((-480, -560, 1700), (0, 10, 1290))
    CAM_SEC = cam((-330, -820, 1430), (5, 0, 1262))
    CAM_CUT = cam((-250, -620, 1420), (-15, 20, 1255))      # round 14: into the cut-open bore, cup 1 on the tong
    CAM_POUR = cam((-620, -1720, 1140), (10, 0, 970))
    CAM_STEER = cam((-1700, -1900, 1750), (-330, -180, 860))  # round 14: both arms at the landing stage, the door side
    CAM_KNOBS = cam((-900, -900, 1150), (-280, -60, 800))     # round 14: the stage and its two knobs, close
    CAM_CHAMBER = cam((-900, -2200, 1000), (110, 0, 760))
    CAM_POUR2 = cam((600, -500, 900), (-20, 0, 930))         # round 14: the pour from the front right, under DAL's
    CAM_CHAMBER2 = cam((1300, -1900, 1050), (150, 0, 700))   # front camera unit and clear of arm 1 at its knob (from
                                                             # higher, the unit or arm 1's elbow hid the plate)
    CAM_CONT = cam((1450, -1650, 1250), (250, -300, 520))
    CAM_CRADLE = cam((1900, -2500, 1750), (150, -560, 760))
    CAM_PAIR = cam((-800, -4300, 1500), (-280, -600, 520))   # round 9: both units from the front, their ballast plates
    CAM_PIN = cam((800, -2250, 1950), (480, -190, 1120))     # round 15: the lever's pin and its rest on MiR250 1
    rbB = mir_b.rb
    LMAP = {"Arm_1": "arm", "Arm_2": "armB", "Furnace": "fur", "Lever": "lever", "Loop": "loop", "Seal": "seal",
            "Pull": "pull", "Bolt": "bolt"}

    def latch_rows(**kw):
        """atom_latch.Work's gauge rows, into this chapter's."""
        show_g(**{LMAP[k]: v for k, v in kw.items() if k in LMAP})

    show_g(arm="parked", mir="at Shuttle 1's opening", armB="parked", mirB="waiting in the aisle",
           charge=f"{N_CUPS} × 5N Al cup, {CUP_HOLDS}, {m_cup:.1f} g")
    sc.cam = list(CAM_WIDE)
    # ------------------------------------------------------------------ 1. drive over
    cap = (f"From Shuttle 1 to the atomizer: MiR250 1 carries the four charged 5N Al cups, {m_cup:.1f} g of Al-10Si "
           f"({CUP_HOLDS.replace(' + ', ' powder and a top-up of ')} pressed under each plug), to the AMAZEMET "
           f"rePowder. Four charges is how the lab loads the crucible; "
           f"its own Al runs were 169-180 g (DAL #159). MiR250 2 comes over from the aisle for the lid.")
    lbl = [("AMAZEMET rePowder atomizer", tuple(W((250, 0, 1700))), (0.16, 0.24)),
           ("4 charged Al cups", tuple(mir.world((-300, -150, 1110))), (0.62, 0.30)),
           ("Shuttle 1", (0, -1700, 2700), (0.80, 0.16))]
    sc.step(f"1/{n}", cap, 1.0, None, hold=1.0, labels=lbl)
    show_g(mir="driving", mirB="driving")
    t_drive = max(mir.secs(x_load, y_load), mir_b.secs(x_lid, y_lid))
    sc.step(f"1/{n}", cap, t_drive + 1.0, RB.both(bonded(sc, mir, mir.drive(x_load, y_load)),
                                                 bonded(sc, mir_b, mir_b.drive(x_lid, y_lid))), hold=0.2,
            cam_to=CAM_PAIR, labels=[("AMAZEMET rePowder atomizer", tuple(W((250, 0, 1700))), (0.16, 0.24))])
    show_g(mir="at the rePowder, right", mirB="at the rePowder, front left")
    H_bal = P.MIR["H"] + BALLAST_T / 2
    cap = ("Parked, each MiR250 lowers two sprung copper-graphite shoes onto a bonded steel plate set in the floor; its "
           "lamp turns green once shoe to shoe and plate to the ground bar both read 1 ohm or less, before any arm moves "
           "near the powder (ours, as in the vacuum clip; to be checked by EHS).")
    pts = [sc.GND.shoe_points((mir.x - RP[0], mir.y - RP[1], mir.yaw))[0], sc.GND.shoe_points((mir_b.x - RP[0],
                                                                                              mir_b.y - RP[1],
                                                                                              mir_b.yaw))[0]]
    sc.step(f"1/{n}", cap, 0.8, None, hold=3.2, cam_to=CAM_PAIR,
            labels=[("ground shoes on the floor plate", tuple(W(pts[1]) + (0.0, 0.0, 10.0)), (0.06, 0.74)),
                    ("bond lamp: green", tuple(mir.world((sc.GND.LAMP_AT[0] + 26.0, sc.GND.LAMP_AT[1],
                                                           sc.GND.LAMP_AT[2]))), (0.72, 0.30)),
                    ("the same under MiR250 1", tuple(W(pts[0]) + (0.0, 0.0, 10.0)), (0.72, 0.74))])
    cap = (f"Two MiR250 + UR10e units: arm 1 works the furnace's latch and loads the cups, from its right; arm 2 swings "
           f"the lid, from the front left; in the pour both steer the plate. Each MiR250 carries a {BALLAST_KG:.0f} kg "
           f"steel plate, {BALLAST['T']:.0f} mm thick, on its deck under the cabinet: the weight as low as a top module "
           f"can carry it, so an arm can pull on the machine without tipping its base (sums in notes/alloy_atomize.md).")
    sc.step(f"1/{n}", cap, 0.8, None, hold=2.6,
            labels=[("MiR250 2: the lid", tuple(mir_b.world((0, 0, 1000))), (0.06, 0.22)),
                    ("MiR250 1: the latch, the cups", tuple(mir.world((-250, -100, 1000))), (0.72, 0.22)),
                    (f"ballast plate, {BALLAST_KG:.0f} kg steel", tuple(mir_b.world((-150, -BALLAST['W'] / 2, H_bal))),
                     (0.04, 0.74)),
                    ("the same under MiR250 1", tuple(mir.world((200, -BALLAST['W'] / 2, H_bal))), (0.72, 0.74))])

    # ------------------------------------------------------------------ 2. unlatched, lid open, cups in, shut, latched
    # Round 14 (Sterling, PR #318, 2026-11-20, 17:28): no arm holds the lid down while the latch is worked, and the
    # unlatching is its own step: the latch clip's moves (atom_latch.Work), on the model's latch.
    W2 = AL.Work(sc, rb, rbB, latch_rows, label=lambda k: f"2/{n}")
    lp = W2.lab_pts
    show_g(arm="parked", fur="shut, latched", lever="shut", loop="on the keeper", seal="squeezed",
           bolt="back (at atmosphere)")
    cap = ("The furnace stands rebuilt and at atmosphere, so the machine's pneumatic bolt is back: it locks the "
           "latch's lever only while the furnace is pumped or pressurised (AMAZEMET). The lid is held by one over-centre "
           "draw latch on the housing's right face: a lever that pivots at its top and hangs over its base, and a wire "
           "loop hooked on a keeper on the lid.")
    sc.step(f"2/{n}", cap, 2.2, None, hold=1.8, cam_to=W2.CAM_LATCH,
            labels=[("lever: pivots at its top", tuple(lp["lever"]), (0.80, 0.62)),
                    ("loop, hooked on the keeper", tuple(lp["loop"]), (0.10, 0.42)),
                    ("keeper (on the lid)", tuple(lp["keeper"]), (0.12, 0.22)),
                    ("pneumatic bolt: back", tuple(lp["bolt"]), (0.82, 0.38))])
    W2.unclamp()
    show_g(fur="unlatched")
    W2.open_lid(park_cap="The lid stands up over the left, and arm 2 parks clear of the opening. The top camera's arm "
                "(DAL PR 189) is in its parked dimple over the blue frame, as it is for loading.")
    show_g(lever=None, loop=None, seal=None, pull=None, fur="open")
    # round 15: the lever's safety pin out first, by its T-handle, the rod still seated, and onto its rest on the MiR, as
    # the crucible clip does it (atom_crucible.py step 2), up 80 mm before the swing to the rest
    CT = sc.CT
    pin_g = np.array([0.0, CT.PIN_GRIP_Y, M.Z_ARM])
    Gp = P.tcp_frame(tuple(W(pin_g)), (0, 0, -1), 180.0)
    grip_pin = CT.gripper_gap_close(14.0) + 0.004
    pin_rest = T((*CT.LAY1["pin"], PIN_REST_Z - M.Z_ARM)) @ T((0.0, 1.0, 0.0))    # the pin's frame there, MiR-local
    cap = ("First arm 1 pulls the lever's safety pin out by its T-handle, the rod still seated on the nozzle, and lays it "
           "on its rest on the MiR, as in the turnaround (ours).")
    show_g(arm="the lever's safety pin")
    sc.step(f"2/{n}", cap, 1.4, RB.both(rb.joint_to(Tw=Gp @ T((0, 0, -110))), rb.grip_to(0.0)), hold=0.05,
            cam_to=CAM_TOP, labels=[("safety pin", tuple(W(pin_g + (0, -10, 12))), (0.30, 0.30))])
    sc.step(f"2/{n}", cap, 0.6, rb.line_to(Gp), hold=0.05)
    sc.step(f"2/{n}", cap, 0.3, rb.grip_to(grip_pin), hold=0.05)
    rb.grasp("safety_pin")
    sc.step(f"2/{n}", cap, 0.8, rb.line_to(T((0.0, -48.0, 0.0)) @ Gp), hold=0.05)
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(T((0.0, -48.0, 80.0)) @ Gp), hold=0.05)
    Gp_rest = sc.world("amr") @ pin_rest @ inv(T(RP)) @ Gp
    sc.step(f"2/{n}", cap, 2.4, rb.joint_to(Tw=T((0, 0, 90)) @ Gp_rest), hold=0.05, cam_to=CAM_PIN)
    sc.step(f"2/{n}", cap, 0.6, rb.line_to(Gp_rest), hold=0.05)
    rb.release("amr")
    sc.gmat["safety_pin"] = pin_rest
    sc.step(f"2/{n}", cap, 0.3, rb.grip_to(0.0), hold=0.05)
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(T((0, 0, 90)) @ Gp_rest), hold=0.05)
    # the lever up off the adapter, out of the opening, as the machine is loaded by hand (training T4): down, its bar
    # lies over the places of the two cups nearest it, and the 2F-85's fingers would straddle it
    cap = ("Arm 1 lifts the sealing-rod lever off the rod's adapter and swings it up on its pivot, out of the "
           "opening, as the machine is loaded by hand. Down, it lies over the places of two of the cups. The rod "
           "stays seated.")
    lev_g = P.tcp_frame(W((LEVER_AT, 0.0, M.Z_ARM)), (0, 0, -1), 90.0)   # from above, fingers across the bar
    piv_w = tuple(W(M.PIVOT))

    def lev_pose(u):
        return R(tuple(M.LEVER_AXIS), M.ARM_RAISED * u, piv_w) @ lev_g
    q_lev = arc_branch(rb, sc, lev_g, lev_pose, lambda u: lever(sc, M.ARM_RAISED * u), GRIP_LEVER,
                       ("holder_arm",), back=100.0)
    show_g(arm="sealing-rod lever")
    sc.step(f"2/{n}", cap, 2.0, RB.both(rb.joint_to(q1=rb.solve(lev_g @ T((0, 0, -100)), q_lev)), rb.grip_to(0.0)),
            hold=0.05, cam_to=CAM_TOP, labels=[("sealing-rod lever", tuple(W((60, 0, M.Z_ARM + 20))), (0.74, 0.40))])
    sc.step(f"2/{n}", cap, 0.6, rb.line_to(lev_g), hold=0.05)
    sc.step(f"2/{n}", cap, 0.4, rb.grip_to(GRIP_LEVER), hold=0.05)
    rb.events.append((sc.n, "grasp", g("arm"), None))
    lev_arc = [lev_pose(u) for u in np.linspace(0.0, 1.0, 12)]
    lev_up = follow(rb, lev_arc)

    def lever_up(u):
        lev_up(u)
        lever(sc, M.ARM_RAISED * u)
    sc.step(f"2/{n}", cap, 1.6, lever_up, hold=0.05)
    sc.step(f"2/{n}", cap, 0.3, rb.grip_to(0.0), hold=0.05)
    rb.events.append((sc.n, "release", g("arm"), None))
    lev_off = lev_arc[-1] @ T((0, 0, -100))
    q_lev_off = rb.solve(lev_off, rb.q)
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(lev_off), hold=0.05)

    # the loading tong out of its holder on the MiR's cabinet, explained first (round 14)
    fig = tong_figure()
    cap = ("The cups go in with a loading tong: in effect a pair of long fingers for the 2F-85. Two flat spring-steel "
           "bars slide past each other; each ends in a jaw at the bottom and a handle half at the top, and each handle "
           "half is pinned to one of the gripper's fingertips, so each jaw moves with its finger. A thin flexure at the "
           "top holds the halves square and the jaws open when the tong is left alone. Ours, not built.")
    show_g(arm="loading tong")
    home_w = sc.world("tong")
    g_home = tong_tcp(home_w)
    hw = home_w[:3, 3]
    CAM_TONG = [tuple(hw + (-420.0, -640.0, 520.0)), tuple(hw + (0.0, 0.0, 230.0)), (0, 0, 1)]
    show_pic(sc, fig, frac=0.52)
    sc.step(f"2/{n}", cap, 1.6, RB.both(rb.joint_to(Tw=T((0, 0, 130)) @ g_home), rb.grip_to(0.0)), hold=3.6,
            cam_to=CAM_TONG, labels=[("loading tong, in its holder", tuple(hw + (0.0, 0.0, 120.0)), (0.08, 0.80))])
    cap = ("The fingertips' pins go into the handle halves and the gripper closes just onto them: the jaws stay open, "
           "1.6 mm clear of a cup's sides each. Its wrist camera looks down past the tong.")
    sc.step(f"2/{n}", cap, 0.8, rb.line_to(g_home), hold=0.05)
    cam_at = (g_home @ T((0.0, -67.0, 24.0 - ur_arm_tcp())) @ np.r_[0.0, 0.0, 0.0, 1.0])[:3]
    sc.step(f"2/{n}", cap, 0.4, rb.grip_to(GRIP_TONG_OPEN), hold=1.2,
            labels=[("handle halves, pinned to the fingertips", tuple(hw + (0.0, 0.0, TONG_GRASP + 20.0)), (0.08, 0.80)),
                    ("wrist camera (RealSense D405)", tuple(cam_at), (0.08, 0.26))])
    rb.grasp("tong")
    show_pic(sc, None)
    sc.step(f"2/{n}", cap, 0.9, rb.line_to(T((0, 0, 210)) @ rb.tcp_world()), hold=0.05)

    def hold_cup(cg):
        """The tong has shut on the cup: the arm holds the cup now, the tong riding on it (the audit's bookkeeping:
        a held part may touch where it came from and where it goes)."""
        tw, cw = sc.world("tong"), sc.world(cg)
        rb.events.append((sc.n, "release", "tong", None))
        sc.parent.pop(cg, None)
        sc.gmat[cg] = cw
        rb.held = (cg, inv(rb.tcp_world()) @ cw)
        rb.events.append((sc.n, "grasp", cg, "amr"))
        sc.parent["tong"] = cg
        sc.gmat["tong"] = inv(cw) @ tw

    def hold_tong(cg):
        """The arm holds the tong again, the cup still in its jaws (or, after cup_down, standing on its own)."""
        tw, cw = sc.world("tong"), sc.world(cg)
        sc.parent.pop("tong", None)
        sc.gmat["tong"] = tw
        if sc.parent.get(cg) is None:
            sc.parent[cg] = "tong"
            sc.gmat[cg] = inv(tw) @ cw
        rb.events.append((sc.n, "release", cg, None))
        rb.held = ("tong", inv(rb.tcp_world()) @ tw)
        rb.events.append((sc.n, "grasp", "tong", None))

    def cup_down(k, cg):
        """The jaws open: the cup stays, standing on the floor cone at its place."""
        sc.parent[cg] = g("crucible")
        sc.gmat[cg] = inv(sc.world(g("crucible"))) @ T(RP) @ cup_pose(k, CUP_R, cup_seat(k)[2], 0.0)
        rb.events.append((sc.n, "release", cg, g("crucible")))
        for chk in [rb._checker] + list(getattr(sc.auditor, "checkers", {}).values()):
            if chk is not None:                      # what the arm holds changed under the same name: re-read it
                chk.held_group = None

    def jaws(f0, f1):
        def up(u):
            tong_jaws(sc, f0 + (f1 - f0) * u)
        return up
    # round 15 (#364's base cameras on every MiR250): the tong's jaws, and so the fingers, across the carrier's row
    # (along the MiR's -y), the wrist camera towards the MiR's +x; along the row, the outer finger over the first
    # pocket was in the mast at the base's back-left corner (6-25 mm, 13 frames at 6 fps)
    xm = -sc.world("amr")[:3, 1]
    for k in range(N_CUPS):
        cg = f"cup{k}"
        top = (sc.world(cg) @ np.r_[0.0, 0.0, C.SLUG_L, 1.0])[:3]
        F_pick = np.eye(4)
        F_pick[:3, 0], F_pick[:3, 1], F_pick[:3, 2], F_pick[:3, 3] = xm, np.cross((0, 0, 1.0), xm), (0, 0, 1), top
        g_pick = tong_tcp(F_pick)
        f = 1.0 if k == 0 else 0.7                               # the first one at full speed, the rest quicker
        if k == 0:
            g_low = cup_seat(0)[2] + C.SLUG_L + TONG_GRASP - 30.0 - M.RIM
            cap = ("Cup 1 of 4. Closing the gripper the last 3 mm shuts the jaws on the cup's top 12 mm, on the two "
                   "sides square to the crucible's radius, so below the gripper nothing is wider than the cup and the "
                   "6 x 7.6 mm pair of bars. The tong carries it down #222's path: tipped 4.1° past the rod's adapter, "
                   f"then upright, and sets it on the floor cone. The gripper stays {g_low:.0f} mm over the rim.")
        else:
            cap = (f"Cup {k + 1} of {N_CUPS}, the same way, at #222's next place round the rod. Nothing is dropped: "
                   f"the jaws open only with the cup standing. Neighbours stand {CUP_GAP:.1f} mm apart; the jaws pass "
                   f"them with 1.3 mm to spare.")
        show_g(arm=f"cup {k + 1}: carrier to crucible")
        sc.step(f"2/{n}", cap, 1.4 * f, rb.joint_to(Tw=T((0, 0, 90)) @ g_pick), hold=0.05,
                cam_to=CAM_LOAD if k == 1 else None)          # cups 2-4: the arm going to and fro, from the front right
        sc.step(f"2/{n}", cap, 0.7 * f, rb.line_to(g_pick), hold=0.05)
        if k == 0:
            show_pic(sc, fig, frac=0.40)
        sc.step(f"2/{n}", cap, 0.4, RB.both(rb.grip_to(GRIP_TONG), jaws(1.0, 0.0)), hold=0.05 if k else 1.6)
        hold_cup(cg)
        if k == 0:
            show_pic(sc, None)
        sc.step(f"2/{n}", cap, 0.6 * f, rb.line_to(T((0, 0, 150)) @ rb.tcp_world()), hold=0.05)
        path = tong_path(k)
        grips = [tong_tcp(T(RP) @ tong_frame_for(k, Mx)) for Mx in path]
        # round 14: by way of a pose 45 mm straight over the descent's first pose (the cup's foot then over the rod's
        # adapter's top), so the cup comes down onto it, not sideways past the adapter (a straight line from round 6's
        # pose in front of the furnace passed 14 mm from the rod's axis: the cup 6 mm into the adapter, which 6 fps had
        # stepped over); higher is out of the arm's reach from the furnace's right. The IK branch is the one that
        # follows the whole descent clear (path_branch)
        stage = T((0, 0, 45)) @ grips[0]
        q_st = path_branch(rb, sc, [stage] + grips, GRIP_TONG)
        # cup 1 is followed down a cut-open bore (the cut is drawn only: ARM_AUDIT=1 checks the whole furnace)
        cut_in = (lambda u: set_cut(sc, u, FUR_G)) if (k == 0 and not AUDIT) else None
        mv = rb.joint_to(q1=q_st)
        sc.step(f"2/{n}", cap, 1.3 * f, (lambda u: (mv(u), cut_in(u))) if cut_in else mv, hold=0.0,
                cam_to=CAM_CUT if k == 0 else None)
        sc.step(f"2/{n}", cap, 0.6 * f, rb.line_to(grips[0]), hold=0.05)
        # down the bore in three legs: to the foot at the rim, to the tight spot under the adapter, to the floor. At
        # each joint the arm's "held" part swaps between the cup and the tong (one riding on the other), so for the
        # audit each leg is its own episode, and the cup may touch what it touches where the leg starts and ends:
        # the bore's rim, the adapter and the rod at #222's squeeze, the floor cone. Nothing else changes.
        sc.step(f"2/{n}", cap, 1.2 * f, follow(rb, grips[:4]), hold=0.0,
                labels=[("rod adapter", tuple(W((0, 0, M.RIM + 40))), (0.10, 0.30)),
                        ("crucible, 57 mm bore", tuple(W((-26, 0, M.RIM - 6))), (0.10, 0.62))] if k == 0 else ())
        hold_tong(cg)
        sc.step(f"2/{n}", cap, 0.8 * f, follow(rb, grips[3:5]), hold=0.0)
        hold_cup(cg)
        sc.step(f"2/{n}", cap, 1.4 * f, follow(rb, grips[4:]), hold=0.05)
        hold_tong(cg)
        if k == 0:
            cap = ("On the floor cone the gripper opens 3 mm: the jaws come off the cup's sides, and the cup stands on "
                   "its own. Nothing is dropped. The tong goes straight up the bore.")
            show_pic(sc, fig, frac=0.40)
        sc.step(f"2/{n}", cap, 0.4, RB.both(rb.grip_to(GRIP_TONG_OPEN), jaws(0.0, 1.0)), hold=0.05 if k else 1.4,
                labels=[("cup 1 on the floor cone", tuple(W(cup_seat(0) + (0, 0, 20))), (0.08, 0.72)),
                        ("jaws open, 1.6 mm each", tuple(W(cup_seat(0) + (0, 0, C.SLUG_L))), (0.08, 0.30))]
                if k == 0 else ())
        cup_down(k, cg)
        lift = rb.line_to(T((0, 0, 170)) @ rb.tcp_world())
        cut_out = (lambda u: set_cut(sc, 1.0 - window(u, 0.5, 1.0), FUR_G)) if (k == 0 and not AUDIT) else None
        sc.step(f"2/{n}", cap, 0.8 * f, (lambda u: (lift(u), cut_out(u))) if cut_out else lift, hold=0.05)
        if k == 0:
            show_pic(sc, None)
        if DEBUG:
            print("cup", k, "world", np.round(sc.world(cg)[:3, 3] - RP, 1), "seat", np.round(cup_seat(k), 1),
                  flush=True)
    if not PREVIEW:
        cl = tong_clearance()
        (OUT / f"{NAME}_clearance.json").write_text(json.dumps(cl, indent=1) + "\n")
    cap = "The tong goes back in its holder on the MiR."
    show_g(arm="loading tong")
    home_w = sc.world("amr") @ sc.tong_home
    g_home = tong_tcp(home_w)
    sc.step(f"2/{n}", cap, 1.6, rb.joint_to(Tw=T((0, 0, 220)) @ g_home), hold=0.05)
    sc.step(f"2/{n}", cap, 0.9, rb.line_to(g_home), hold=0.05)
    sc.step(f"2/{n}", cap, 0.4, rb.grip_to(0.0), hold=0.05)
    rb.release("amr")
    sc.step(f"2/{n}", cap, 0.6, rb.line_to(T((0, 0, 120)) @ rb.tcp_world()), hold=0.05)
    cap = (f"All four cups stand round the rod, plug and vent up, {CUP_GAP:.1f} mm apart: {m_cup:.1f} g, about the "
           "size of the lab's own Al runs. The crucible could take far more metal than the cups bring.")
    show_g(arm="clear of the opening", charge=f"in the crucible, {m_cup:.1f} g")
    # round 9: arm 1 waits off the raised lever, right of the opening (round 8: over the open lid, where arm 2 works)
    sc.step(f"2/{n}", cap, 1.4, RB.both(rb.joint_to(q1=q_lev_off), rb.grip_to(0.0)), hold=0.05, cam_to=CAM_LOAD)
    CAM_DOWN = cam((-22, -80, 1610), (0, 2, 1262))            # down into the open crucible
    sc.step(f"2/{n}", cap, 1.3, None, hold=1.8, cam_to=CAM_DOWN,
            labels=[("4 cups round the sealing rod", tuple(W(cup_seat(2) + (0, 0, C.SLUG_L))), (0.70, 0.30)),
                    (f"cup tops {M.RIM - cup_seat(1)[2] - C.SLUG_L:.0f} mm under the rim",
                     tuple(W(cup_seat(1) + (0, 0, C.SLUG_L))), (0.70, 0.62))])
    slot(sc, "charge")
    cap = "Arm 1 lays the sealing-rod lever back down over the rod's adapter."
    show_g(arm="sealing-rod lever")
    sc.step(f"2/{n}", cap, 1.2, None, hold=0.05, cam_to=CAM_TOP)
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(lev_arc[-1]), hold=0.05)
    sc.step(f"2/{n}", cap, 0.3, rb.grip_to(GRIP_LEVER), hold=0.05)
    rb.events.append((sc.n, "grasp", g("arm"), None))
    lev_dn = follow(rb, lev_arc[::-1])

    def lever_down(u):
        lev_dn(u)
        lever(sc, M.ARM_RAISED * (1 - u))
    sc.step(f"2/{n}", cap, 1.4, lever_down, hold=0.05)
    sc.step(f"2/{n}", cap, 0.3, rb.grip_to(0.0), hold=0.05)
    rb.events.append((sc.n, "release", g("arm"), None))
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(lev_g @ T((0, 0, -100))), hold=0.05)
    # round 15: the safety pin back in from its rest, as the crucible clip does it (atom_crucible.py step 9)
    cap = "Arm 1 takes the safety pin off its rest and pushes it back through the lever's eye."
    show_g(arm="the lever's safety pin")
    Gp_src = sc.world("safety_pin") @ inv(T(RP)) @ Gp
    sc.step(f"2/{n}", cap, 2.4, RB.both(rb.joint_to(Tw=T((0, 0, 90)) @ Gp_src), rb.grip_to(0.0)), hold=0.05,
            cam_to=CAM_PIN)
    sc.step(f"2/{n}", cap, 0.6, rb.line_to(Gp_src), hold=0.05)
    sc.step(f"2/{n}", cap, 0.3, rb.grip_to(grip_pin), hold=0.05)
    rb.grasp("safety_pin")
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(T((0, 0, 90)) @ Gp_src), hold=0.05)
    sc.step(f"2/{n}", cap, 2.4, rb.joint_to(Tw=T((0.0, -48.0, 80.0)) @ Gp), hold=0.05, cam_to=CAM_TOP,
            labels=[("safety pin", tuple(W(pin_g + (0, -10, 12))), (0.30, 0.30))])
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(T((0.0, -48.0, 0.0)) @ Gp), hold=0.05)
    sc.step(f"2/{n}", cap, 0.8, rb.line_to(Gp), hold=0.05)
    rb.release(g("arm"))
    sc.gmat["safety_pin"] = np.eye(4)
    sc.step(f"2/{n}", cap, 0.3, rb.grip_to(0.0), hold=0.05)
    sc.step(f"2/{n}", cap, 0.5, rb.line_to(Gp @ T((0, 0, -100))), hold=0.05)
    # round 14: arm 2 shuts the lid by its knob and arm 1 hooks the loop on and closes the lever over centre, the latch
    # clip's moves (atom_latch.Work); nobody presses on the lid
    show_g(arm="parked")
    sc.step(f"2/{n}", "Arm 1 stands back from the furnace.", 1.2, rb.joint_to(PARK), hold=0.05, cam_to=W2.CAM_LID)
    W2.close_lid(cap="Arm 2 brings the lid back down by its knob onto its O-ring, after IPA on the seal and the face it "
                 "meets (DAL SOP, Loading the Furnace 8).", rows_open="open, charged")
    W2.clamp()
    stab = W2.stability(mir, mir_b)
    stab.update(masses_kg=dict(MASS, ballast=round(BALLAST_KG, 1), ballast_plate_mm=BALLAST),
                payload_kg={k: round(sum(MASS[m] for m in ("cabinet", "control_box", "ur10e", "gripper"))
                                     + (MASS["on_top"] if c else 0.0) + BALLAST_KG, 1)
                            for k, c in (("mir250_1", True), ("mir250_2", False))},
                payload_limit_kg=MIR250_PAYLOAD, wheels_mm=WHEELS, drive_share=DRIVE_SHARE, mu=MU)
    if not (PREVIEW or AUDIT):
        (OUT / f"{NAME}_stability.json").write_text(json.dumps(stab, indent=1) + "\n")
    sb, sp = stab["with_ballast"]["arm1_lever_open"], stab["without_ballast"]["arm1_lever_open"]
    show_g(fur="shut, latched", lever=None, loop=None, seal=None, pull=None, arm="parked", armB="parked")
    cap = (f"Latched. The lever's pull is not measured: about {LATCH_F['expected']:.0f} N, {LATCH_F['design']:.0f} N "
           f"for a stiff one (cover latches of this kind). MiR250 1, with its {BALLAST_KG:.0f} kg plate, would tip at "
           f"{sb['tips_at_N']:.0f} N and slide at {sb['slides_at_N']:.0f} N ({sp['tips_at_N']:.0f} and "
           f"{sp['slides_at_N']:.0f} N without the plate). The bolt locks the lever at the first pump-down.")
    sc.step(f"2/{n}", cap, 0.4, None, hold=4.0)
    # both units go round to the chamber's door for the pour: MiR250 2 first, out of MiR250 1's way, each by a leg away
    # from the machine's front (a parked arm leans towards it), a turn on the spot where needed, and a straight leg in
    cap = ("MiR250 2 goes round to the left of the chamber's door, where the plate's landing stage is (ours): in the "
           "pour, both arms steer the plate. MiR250 1 waits at the right.")
    show_g(mir="waiting, right", mirB="to the door")
    for leg in (dict(m=mir_b, to=(STEER_B[0], STEER_B[1])),):
        m_ = leg["m"]
        if "to" in leg:
            x1, y1 = RP[0] + leg["to"][0], RP[1] + leg["to"][1]
            sc.step(f"2/{n}", cap, m_.secs(x1, y1) + 1.0, bonded(sc, m_, m_.drive(x1, y1)), hold=0.05,
                    cam_to=CAM_STEER)
        elif "turn" in leg:
            sc.step(f"2/{n}", cap, 1.6, sc.AB.mir_turn(m_, leg["turn"]), hold=0.05)
        else:
            x1, y1 = RP[0] + leg["straight"][0], RP[1] + leg["straight"][1]
            sc.step(f"2/{n}", cap, max(1.2, P.ramp_secs(float(np.hypot(x1 - m_.x, y1 - m_.y)), MIR_SPEED)),
                    straight(m_, x1, y1), hold=0.05)
    show_g(mirB="at the door, front left")
    show_g(armB=None, mirB=None)

    # ------------------------------------------------------------------ 3. gas wash, heat, melt
    back = [k for k in range(N_CUPS) if math.sin(math.radians(CUP_ANGLES[k])) > 0]
    cap = ("Cut open at the furnace axis; the two back cups are cut through their own axes. Three cycles of pumping "
           "down to 4×10⁻¹ mbar and back-filling with 5N argon take the oxygen under 50 ppm. On each "
           "pump-down the air under the plugs leaves through their 1/16 in vents (#104).")
    vents = [cup_seat(k) + (0, 0, C.SLUG_L - C.PLUG_SEAT + 1.0) for k in range(N_CUPS)]
    show_g(p_abs=1013.0, o2=2.1e5)

    def bolt_in(u):
        sc.AB.set_joints(sc, bolt=1.0 - u)
        show_g(bolt="in (locked)" if u > 0.6 else "coming in")
    sc.step(f"3/{n}", "The first pump-down starts. As the furnace leaves atmosphere, the machine's bolt comes in through "
            "the latch's base and the lever: the lid can't be opened under vacuum or pressure (AMAZEMET, install call).",
            1.0, bolt_in, hold=0.9, cam_to=W2.CAM_LATCH2,
            labels=[("pneumatic bolt, in", tuple(lp["bolt"]), (0.82, 0.38))])
    show_g(bolt=None, fur=None)

    def cut_open(u):
        set_cut(sc, window(u, 0.0, 0.6))
    k0 = back[0]
    sc.step(f"3/{n}", cap, 1.5, cut_open, hold=0.2, cam_to=CAM_SEC,
            labels=[("vented plug, 5N Al", tuple(W(vents[k0]) + (0, 4, 1)), (0.08, 0.26)),
                    ("Si powder, " + (f"{RUN['top_up']} over it" if RUN.get("top_up") else "under it"),
                     tuple(W(cup_seat(k0) + (0, 3, 22))), (0.08, 0.56))])
    # round 14 (Sterling, PR #318, 2026-11-20, at 19:21: "we're working on automating the other aspects of the
    # atomizer. This should be replaced with the latest we have there"): the stack under the charge is built by the
    # two arms in the turnaround (#353, the next chapter), not by hand: the aside says so, with the rebuild clip's picture
    CAM_STACK = cam((-250, -470, 1240), (0, 0, 1150))
    cap = ("The stack under the charge was built by the two arms between runs (the turnaround, next): arm 1 holds the "
           "graphite crucible still from above with its three-jaw crucible gripper while arm 2, through the chamber's "
           "door, threads the thin graphite nut on from below with a socket key, \"snug but never forced\" (the lab's "
           "SOP), at a torque set from bench trials. notes/atom_crucible.md")
    still = OUT / "atom_crucible_in_still.png"
    pic = Image.open(still).convert("RGB") if (still.exists() and not AUDIT) else None
    show_pic(sc, pic, frac=0.42)
    sc.step(f"3/{n}", cap, 2.5, None, hold=4.5, cam_to=CAM_STACK,
            labels=[("crucible, graphite", tuple(W((-31, 0, M.Z_CR + 30))), (0.08, 0.24)),
                    ("threaded shank", tuple(W((-M.SHANK_R, 0, M.Z_PLATFORM[0] - 2))), (0.08, 0.52)),
                    ("graphite nut, from below", tuple(W((-M.NUT_R + 2, 0, sum(M.NUT_Z) / 2))), (0.08, 0.76)),
                    ("graphite seal", tuple(W((M.NUT_R - 6, 0, M.NUT_Z[1] + 3))), (0.40, 0.86))])
    show_pic(sc, None)
    sc.step(f"3/{n}", cap, 1.2, None, hold=0.0, cam_to=CAM_SEC)
    o2s = [2.1e5, 3000.0, 300.0, 45.0]

    def wash(u):
        c = min(2, int(u * 3))
        v = u * 3 - c
        down_, up_ = window(v, 0.0, 0.45), window(v, 0.55, 1.0)
        p = 1013.0 * (1 - down_) + 0.4 * down_ if v < 0.5 else 0.4 + 1012.6 * up_
        o2 = o2s[c] + (o2s[c + 1] - o2s[c]) * up_
        set_gas(sc, 0.0 if v < 0.5 else 0.8 * up_)
        if 0.05 < v < 0.45 and sc.n % 2 == 0:
            for kk in back:
                vent.add(np.array([vents[kk]]) + vent.rng.normal(0, 0.8, (1, 3)),
                         np.array([[vent.rng.normal(0, 40), vent.rng.normal(0, 40), 260.0]]))
        vent.step()
        show_g(p_abs=p, o2=o2)
    sc.step(f"3/{n}", cap, 6.0, wash, hold=0.4, cam_to=CAM_TOP, live=False)
    vent.clear()
    cap = ("The 10 kW, 7 kHz coil heats the graphite and the graphite the charge. The Type N thermocouple sits in the "
           "crucible wall, so the metal lags its reading. The cups glow, then slump into a pool round the rod "
           "(Al-10Si is liquid above about 595 °C; a 750 °C hold is assumed).")
    show_g(t_on=True, t=24.0, p_abs=None, p_on=True, pf=150.0, pc=150.0)

    def heat_up(u):
        tt = 24 + (700 - 24) * u
        heat_cups(sc, tt)
        coil_glow(sc, min(1.0, u * 4))
        show_g(t=tt)
    sc.step(f"3/{n}", cap, 3.0, heat_up, hold=0.1, cam_to=CAM_SEC,
            labels=[("coil on (10 kW, 7 kHz)", tuple(W((-47, 0, M.Z_CR - 28 + 31))), (0.08, 0.62)),
                    ("Type N thermocouple, wall", tuple(W((40, 50, M.Z_CR + 60))), (0.74, 0.28))])

    seats = [cup_seat(k) for k in range(N_CUPS)]

    def slump(u):
        tt = 700 + 50 * u
        for k in range(N_CUPS):
            f = 1 - 0.95 * window(u, 0.05 + 0.06 * k, 0.72 + 0.05 * k)
            s = seats[k]
            sc.gmat[f"cup{k}"] = T(s) @ S((1 + 0.12 * (1 - f), 1 + 0.12 * (1 - f), f))
            for part in ("cup", "plug", "powder", "topup", "cup#h", "plug#h", "powder#h", "topup#h"):
                if f"cup{k}/{part}" in sc.actors:
                    sc.alpha[f"cup{k}/{part}"] = 1.0 if f > 0.07 else 0.0
        pool.set(-14 + (POOL_LEVEL + 14) * window(u, 0.05, 0.95))
        heat_cups(sc, max(tt, 680))
        rod_lift(sc, -1.5 * u)
        show_g(t=tt)
    sc.step(f"3/{n}", cap, 4.0, slump, hold=0.6,
            labels=[(f"melt pool, Al-10Si, {m_cup:.0f} g", tuple(W((-14, 0, M.Z_CR + POOL_LEVEL - 4))),
                     (0.08, 0.40))])
    slot(sc, "melt")
    # ------------------------------------------------------------------ 4. pour and atomize, the plate steered
    # round 14 (Sterling, PR #318, 2026-11-20: "the two arms working together to adjust the position of the plate in
    # real-time during the several minutes of atomization"): MiR250 1 comes round to the door too; each arm takes one
    # knob of the landing stage (ours, stage_meshes) and holds it through the pour; the front wide camera's landing
    # error drives small turns (a schematic of what they measure is in the corner)
    cap = ("Before the pour, MiR250 1 comes round to the front left of the chamber's door, where MiR250 2 already "
           "waits: the plate is steered during the pour.")
    show_g(mir="to the door")
    for leg in (dict(to=(STEER_A[0], STEER_A[1])),):
        if "to" in leg:
            x1, y1 = RP[0] + leg["to"][0], RP[1] + leg["to"][1]
            sc.step(f"4/{n}", cap, mir.secs(x1, y1) + 1.0, bonded(sc, mir, mir.drive(x1, y1)), hold=0.05,
                    cam_to=CAM_STEER)
        else:
            sc.step(f"4/{n}", cap, 1.2, sc.AB.mir_turn(mir, leg["turn"]), hold=0.05)
    show_g(mir="in front of the door")
    steer = dict(u=0.0, v=0.0, u_turns=0.0, v_turns=0.0, now=LAND_TARGET, trail=[], drift=(0.0, 0.0))
    c_knob3 = sc.AL.LT.close_for_gap(32.8)
    G_u0, G_v0 = stage_knob_grasp("u"), stage_knob_grasp("v")
    ku, kv = knob_axes()["u"], knob_axes()["v"]
    cap = ("Steering the plate (ours). A landing stage between the door and the stack's housing, sealed by a bellows, "
           "moves the stack under argon: its u knob slides the stack along its axis, so the stream lands nearer to or "
           "further from the plate's hole; its v knob moves it across, under the stream. Each knob is a lead screw, 8 mm "
           "a turn, with a brake that holds it when let go. Arm 2 takes the u knob, arm 1 the v knob, and both hold on through the pour.")
    show_g(arm="to the v knob", armB="to the u knob")
    lbl_st = [("landing stage, with its bellows (ours)", tuple(W(np.asarray(M.PORT) - np.asarray(M.STACK_DIR) * 105.0)),
               (0.08, 0.30)),
              ("u knob: along the axis", tuple(W(ku[0])), (0.06, 0.62)),
              ("v knob: across", tuple(W(kv[0])), (0.66, 0.74))]
    # each arm on the IK branch that turns its knob through the whole pour's corrections clear (path_branch): the
    # nearest put arm 1's forearm into DAL's front camera unit, or turned the gripper into its own forearm
    q_u = path_branch(rbB, sc, [G_u0 @ T((0, 0, -90)), G_u0] + [stage_knob_grasp("u", t) for t in (0.15, 0.3, 0.42)],
                      c_knob3)
    q_v = path_branch(rb, sc, [G_v0 @ T((0, 0, -90)), G_v0] + [stage_knob_grasp("v", t) for t in (0.12, 0.24, 0.36)],
                      c_knob3)
    sc.step(f"4/{n}", cap, 2.2, RB.both(rbB.joint_to(q1=q_u), rb.joint_to(q1=q_v), rbB.grip_to(0.35), rb.grip_to(0.35)),
            hold=0.6, cam_to=CAM_KNOBS, labels=lbl_st)
    sc.step(f"4/{n}", cap, 0.9, RB.both(rbB.line_to(G_u0), rb.line_to(G_v0)), hold=0.05, labels=lbl_st)
    sc.step(f"4/{n}", cap, 0.4, RB.both(rbB.grip_to(c_knob3), rb.grip_to(c_knob3)), hold=0.8, labels=lbl_st)
    rbB.events.append((sc.n, "grasp", g("stage_uknob"), None))
    rb.events.append((sc.n, "grasp", g("stage_vknob"), None))
    show_g(arm="on the v knob", armB="on the u knob")
    sd = np.asarray(M.STACK_DIR, float)

    def correct(du_turns, dv_turns, also=None, n_=10):
        """update(w): arm 2 turns the u knob du_turns, arm 1 the v knob dv_turns (each hand turning with its knob; arm
        1's also riding the carriage as u changes), the stage and the stack following, `also(w)` alongside."""
        u0, v0, tu0, tv0 = steer["u"], steer["v"], steer["u_turns"], steer["v_turns"]
        pu = [stage_knob_grasp("u", tu0 + du_turns * k / n_) for k in range(n_ + 1)]
        pv_ = [T(tuple(sd * (u0 + du_turns * STAGE_LEAD * k / n_))) @ stage_knob_grasp("v", tv0 + dv_turns * k / n_)
               for k in range(n_ + 1)]
        fu, fv = follow(rbB, pu), follow(rb, pv_)

        def up(w):
            fu(w)
            fv(w)
            u, v = u0 + du_turns * STAGE_LEAD * w, v0 + dv_turns * STAGE_LEAD * w
            stage_move(sc, u, v)
            stage_knob(sc, "u", tu0 + du_turns * w)
            stage_knob(sc, "v", tv0 + dv_turns * w)
            steer.update(u=u, v=v, u_turns=tu0 + du_turns * w, v_turns=tv0 + dv_turns * w)
            steer["now"] = landing_of(u, v, steer["drift"])
            if also is not None:
                also(w)
        return up

    def drifting(d0, d1, base):
        """update(u): the pour going on (base), the stream's landing drifting from d0 to d1 (mm along, across)."""
        def up(u):
            base(u)
            steer["drift"] = (d0[0] + (d1[0] - d0[0]) * u, d0[1] + (d1[1] - d0[1]) * u)
            steer["now"] = landing_of(steer["u"], steer["v"], steer["drift"])
            if sc.n % 2 == 0:
                steer["trail"].append(steer["now"])
        return up
    show_pic(sc, lambda: steer_picture(steer), frac=0.36)
    cap = ("Vibration on, then 200 mbar of argon over-pressure on the furnace: the pour runs on the pressure, not the "
           "melt's weight (#222). Sealing rod up: the stream falls through the nozzle onto the vibrating plate, 75 mm "
           "from its hole, where the lab sets it (#261).")
    st_lv = dict(level=POOL_LEVEL)
    drain = (POOL_LEVEL + 4.0) / (14.0 * FPS)          # mm a frame: near the floor cone by the end of the pour
    show_g(us_on=True, us="40 kHz")

    def rod_up(u):
        rod_lift(sc, -1.5 + 13.5 * window(u, 0.2, 0.45))
        show_g(pf=150.0 + 200.0 * window(u, 0.0, 0.2), pc=150.0)
        stream(sc, 1.0 if u > 0.45 else 0.0, 1.0, window(u, 0.45, 0.7))
        film(sc, u > 0.7)
        if u > 0.7 and sc.n % max(1, 3 * FPS // 15) == 0:
            drops.emit_drops(2, M.IMPACT + np.array([0, 0, 3]), M.PLATE_UP * 250 + M.STACK_DIR * 500)
        drops.step()
        shake(sc, True)
    sc.step(f"4/{n}", cap, 3.0, rod_up, hold=0.4, live=True, cam_to=CAM_POUR2,
            labels=[("sealing rod up", tuple(W((0, -6, M.Z_CR + 60))), (0.70, 0.22)),
                    ("melt stream", tuple(W((0, 0, 1060))), (0.70, 0.44)),
                    ("vibrating plate", tuple(W(M.PLATE_C + M.PLATE_ALONG * 20)), (0.08, 0.70))])

    def atomize(u, rate=26):
        stream(sc, 1.0, 1.0)
        spray.emit_spray(int(round(rate * PER_FRAME)))
        spray.step()
        drops.step()
        st_lv["level"] = max(-12.0, st_lv["level"] - drain)
        pool.set(st_lv["level"])
        powder.set(3 + (POWDER_END - 3) * min(1.0, spray.landed / 3800))
        shake(sc, True)
        show_g(pf=350.0, pc=150.0)
    cap = ("Droplets fly off the plate, freeze in the argon and run down the cone into the container. In the corner, "
           "a schematic of what the front view port's wide camera measures (DAL PR 189; the door's camera sees only the "
           "nozzle and the stream's top): where the stream meets the plate, in mm, the plate's own size for scale. "
           "The landing drifts as "
           "the nozzle wears and the plate erodes; the cell acts past 1 mm.")
    sc.step(f"4/{n}", cap, 3.6, drifting((0.0, 0.0), (1.4, 1.2), atomize), hold=0.3, live=True, still=True,
            labels=[("droplets freeze into powder", tuple(W(M.IMPACT + np.array([90, 0, -40]))), (0.70, 0.62))])
    slot(sc, "pour")
    cap = ("1.4 mm too far down the plate and 1.2 mm off its middle: arm 2 turns the u knob an eighth of a turn (the "
           "stack slides 1 mm in, the landing 1 mm nearer the hole) and arm 1 the v knob an eighth (the plate 1 mm across). "
           "The stream keeps falling where it was; the plate moves under it.")
    show_g(arm="v knob, +1/8 turn", armB="u knob, +1/8 turn")
    sc.step(f"4/{n}", cap, 1.4, correct(0.125, 0.125, also=drifting((1.4, 1.2), (1.6, 1.3), atomize)), hold=0.2, live=True,
            cam_to=CAM_KNOBS)
    show_g(arm="on the v knob", armB="on the u knob")
    cap = ("The pour goes on, and so does the drift. Each correction is an eighth or a quarter of a turn of a knob, now and "
           "then: the arms hold on, but don't move most of the time.")
    sc.step(f"4/{n}", cap, 3.2, drifting((1.6, 1.3), (3.0, 2.4), atomize), hold=0.2, live=True, cam_to=CAM_STEER)
    cap = ("2 mm and 1.4 mm off: the u knob a quarter of a turn (2 mm), the v knob three sixteenths (1.5 mm). Nothing is opened "
           "and the argon stays in: the bellows takes the movement. Ours, to check with AMAZEMET (the stack's seal at the "
           "door, the transducer's cable and cooling air, whether the plate may move while it vibrates).")
    show_g(arm="v knob, +3/16 turn", armB="u knob, +1/4 turn")
    sc.step(f"4/{n}", cap, 1.6, correct(0.25, 0.1875, also=drifting((3.0, 2.4), (3.1, 2.5), atomize)), hold=0.3, live=True,
            cam_to=CAM_KNOBS)
    show_g(arm="on the v knob", armB="on the u knob")
    cap = (f"The powder collects in the container under the chamber's valve, still under argon. At the Oct 27 bronze "
           f"run's yield, 91 % usable (DAL #219), the four cups make about {four['usable_g']:.0f} g of powder.")
    sc.step(f"4/{n}", cap, 4.0, drifting((3.1, 2.5), (3.4, 2.6), atomize), hold=0.6, live=True, cam_to=CAM_CHAMBER2,
            labels=[("powder container", tuple(W((M.CHUTE_X + M.CONT_R - 2, 0, 200))), (0.70, 0.74))])

    def tail(u):
        st_lv["level"] = max(-12.0, st_lv["level"] - 3 * drain)
        pool.set(st_lv["level"] if u < 0.8 else -30)
        stream(sc, 1.0 if u < 0.6 else 0.0, 1.0 - 0.6 * u)
        film(sc, u < 0.7)
        if u < 0.6:
            spray.emit_spray(int(round(20 * (1 - u) * PER_FRAME)))
        spray.step()
        drops.step()
        powder.set(3 + (POWDER_END - 3) * min(1.0, spray.landed / 3800))
        coil_glow(sc, 1.0 - u)
        shake(sc, u < 0.7)
        show_g(us="off" if u > 0.7 else "40 kHz", t=750 - 200 * u)
    cap = "The crucible runs empty; vibration and the coil off, the sealing rod down."
    sc.step(f"4/{n}", cap, 3.0, tail, hold=0.3, live=True)
    spray.clear()
    drops.clear()
    rod_lift(sc, 0.0)
    show_pic(sc, None)
    slot(sc, "powder")
    cap = ("Both arms let go of their knobs and stand back; the stage stays where they left it until the next set-up "
           "(the turnaround's plate swap sets it back with the gauge plate). MiR250 2 goes back to the aisle.")
    sc.step(f"4/{n}", cap, 0.4, RB.both(rbB.grip_to(0.35), rb.grip_to(0.35)), hold=0.05, cam_to=CAM_STEER)
    rbB.events.append((sc.n, "release", g("stage_uknob"), None))
    rb.events.append((sc.n, "release", g("stage_vknob"), None))
    gu1 = stage_knob_grasp("u", steer["u_turns"])
    gv1 = T(tuple(sd * steer["u"])) @ stage_knob_grasp("v", steer["v_turns"])
    sc.step(f"4/{n}", cap, 0.8, RB.both(rbB.line_to(gu1 @ T((0, 0, -90))), rb.line_to(gv1 @ T((0, 0, -90)))),
            hold=0.05)
    show_g(armB="parked")
    sc.step(f"4/{n}", cap, 1.6, rbB.joint_to(PARK), hold=0.05)
    show_g(mirB="back to the aisle")
    sc.step(f"4/{n}", cap, mir_b.secs(*B_HOME) + 0.5, bonded(sc, mir_b, mir_b.drive(*B_HOME), lower=False), hold=0.1)
    show_g(arm="parked")
    sc.step(f"4/{n}", cap, 1.6, rb.joint_to(PARK), hold=0.05)
    show_g(armB=None, mirB=None)

    # ------------------------------------------------------------------ 5. the container onto the MiR
    cap = ("Closed again. The chamber's valve and the container's own valve are shut, so the powder comes off under "
           "argon; the flange clamp opens and the MiR comes back to the container.")
    show_g(us_on=False, t_on=False, p_on=False, o2=None, charge=None, cont="full, valves shut",
           arm="parked", mir="driving")

    def close_up(u):
        set_cut(sc, 1.0 - window(u, 0.0, 0.5))
        sc.AB.set_joints(sc, bolt=window(u, 0.5, 1.0))        # vented: the bolt goes back
        set_gas(sc, 0.8 * (1.0 - window(u, 0.0, 0.5)))
        flange_clamp(sc, 1.0 - window(u, 0.5, 1.0))
    sc.step(f"5/{n}", cap, 1.6, close_up, hold=0.1, cam_to=CAM_CONT)
    sc.step(f"5/{n}", cap, mir.secs(x_cont, y_cont) + 1.0, bonded(sc, mir, mir.drive(x_cont, y_cont)), hold=0.1)
    show_g(mir="at the rePowder")
    # model.py container_handle, model frame: taken at its outer end, clear of the open flange clamp's front half
    # (over the handle's inner 40 mm), level from the front and a little from the right; fingers close vertically
    handle = np.array([356.0, -94.0, 275.0])
    a_h = np.array([math.sin(math.radians(-15.0)), math.cos(math.radians(-15.0)), 0.0])
    grasp_h = P.tcp_frame(W(handle), a_h, 90.0)
    pre_h = grasp_h @ T((0, 0, -120))
    cap = ("The arm takes the container off by its valve's red lever and carries it to the cradle on the MiR. A stand-in: "
           "the lever is the valve's handle, not a lifting point, and the turnaround's design (next) holds the "
           "container's weight from below on a fork while the other arm opens the clamp. That is not yet animated "
           "without collisions. Next, the sieve shaker.")
    show_g(arm="container")
    # the fingers only open to 19 mm for the 12 mm bar: open wide, the upper one reaches the chamber valve's handle,
    # 27 mm over this one
    sc.step(f"5/{n}", cap, 1.6, RB.both(rb.joint_to(Tw=pre_h), rb.grip_to(GRIP_CUP)), hold=0.05)
    sc.step(f"5/{n}", cap, 0.8, rb.line_to(grasp_h), hold=0.05)
    sc.step(f"5/{n}", cap, 0.4, rb.grip_to(GRIP_HANDLE), hold=0.05)
    rb.grasp(g("container"))
    sc.step(f"5/{n}", cap, 0.6, rb.line_to(T((0, 0, -20)) @ grasp_h), hold=0.05)
    sc.step(f"5/{n}", cap, 1.0, rb.line_to(T((0, -230, -20)) @ grasp_h), hold=0.05)
    _, off = rb.held
    seat_w = mir.world(mir.cradle_seat)
    # the container stands in the cradle, its base on the seat, its handle to the front, as it came out of the
    # rePowder: chapter 3 (alloy_print.py) takes it from there by the handle, level, from the front
    target = T(seat_w) @ R((0, 0, 1), CRADLE_TURN) @ T(-np.array([M.CHUTE_X, 0.0, M.CONT_Z[0]]))
    t_place = target @ inv(off)
    up_w = T((0, 0, 380)) @ rb.tcp_world()
    sc.step(f"5/{n}", cap, 1.0, rb.line_to(up_w), hold=0.05)
    sc.step(f"5/{n}", cap, 1.8, rb.joint_to(Tw=T((0, 0, 150)) @ t_place), hold=0.05, cam_to=CAM_CRADLE)
    sc.step(f"5/{n}", cap, 0.8, rb.line_to(t_place), hold=0.05,
            labels=[("powder container, under argon", tuple(seat_w + (0, 0, 260)), (0.70, 0.30))])
    sc.step(f"5/{n}", cap, 0.4, rb.grip_to(0.0), hold=0.05)
    rb.release("amr")
    sc.step(f"5/{n}", cap, 0.7, rb.line_to(t_place @ T((0, 0, -110))), hold=0.05)
    show_g(arm="parked", cont="on the MiR250, under argon")
    cap = "The arm parks, and the MiR250 lines up in front of the rePowder for the next leg: the AS 200 sieve shaker."
    sc.step(f"5/{n}", cap, 1.3, rb.joint_to(PARK), hold=0.2)
    show_g(mir="lining up")
    x_back = END_POSE[0] - 613.0                      # back off along the front, then an S-curve onto the hand-off spot
    sc.step(f"5/{n}", cap, mir.secs(x_back, y_park) + 0.5, bonded(sc, mir, mir.drive(x_back, y_park), lower=False),
            hold=0.0)
    sc.step(f"5/{n}", cap, mir.secs(*END_POSE) + 1.1, bonded(sc, mir, mir.drive(*END_POSE)), hold=0.2)
    show_g(mir="at the rePowder")
    b440 = next(iter(MIDI_BUILDS))
    cap = (f"How much powder: the four cups make about {four['under_63um_g']:.0f} g of the MIDI's 20-63 um cut, at "
           f"the Oct 27 run's 17 % under 63 um (DAL #219). The crucible takes much more: filled as on Oct 27, about "
           f"{full225['al_g']:.0f} g of Al ({full225['under_63um_g']:.0f} g of the cut), and the 400 cm³ one about "
           f"{full400['al_g']:.0f} g ({full400['under_63um_g']:.0f} g). A 440 g MIDI build then takes "
           f"{four['runs_per_build'][b440]}, {full225['runs_per_build'][b440]} or "
           f"{full400['runs_per_build'][b440]} runs.")
    sc.step(f"5/{n}", cap, 0.4, None, hold=6.5)
    sc.step(f"5/{n}", "Done: the powder, not yet sieved, is on the MiR250 in front of the rePowder. Next: the "
            "sieving cell and the printer.", 0.4, None, hold=2.0)
    if DEBUG:
        print("end pose", round(mir.x, 1), round(mir.y, 1), round(mir.yaw, 2), flush=True)
    print(f"highest forearm/wrist point {rb.max_z_world:.0f} mm", flush=True)
    return finish(sc)


# ------------------------------------------------------------------------------------------------ the real footage
# What goes in at each slot: the lab's own runs (DAL #159, #219; the BYU VCL channel). File names are those of the
# parent session's fetch (FOOTAGE/manifest.json); `window` is seconds inside that file, `seconds` a photo's time on
# screen. None of it is Al-10Si: the captions say what it is.
MELT_SPEED = 2.0                  # the melt excerpts run at twice real time (Sterling, PR #318: "sped up a bit")
PLAN = [
    dict(beat="charge", file="nab_k7m2q9_four_rod_pieces_1079.886g.jpg", seconds=3.6,
         caption="The lab's own four charges, Oct 27 2026: four 630 bronze rod pieces, 1,079.886 g on the balance, "
                 "melted in one run (Gage Erickson, DAL #219). Bronze, not this chapter's Al-10Si."),
    dict(beat="melt", file="nab_melt1.mp4", window=(10.0, 15.0), speed=MELT_SPEED,
         caption="Real footage, Oct 27 2026, through the furnace port: the four bronze pieces stand round the sealing "
                 "rod and glow (youtu.be/2brsz-90seg, DAL #219). 630 bronze at 1300 °C, not Al-10Si."),
    dict(beat="melt", file="nab_melt2.mp4", window=(70.0, 77.0), speed=MELT_SPEED,
         caption="A few minutes on, the pieces sink into their own melt round the rod (2brsz-90seg, about 4:36; at "
                 "3:55 Gage says \"It's melting in right now\")."),
    dict(beat="melt", file="nab_melt3.mp4", window=(14.0, 18.5), speed=MELT_SPEED,
         caption="The charge fully molten, a bright pool round the sealing rod (2brsz-90seg, DAL #219)."),
    # Round 14 (run D): the MS&T 2026 talk's melt stream is out. It was AMAZEMET's footage shown in Sterling's talk, not
    # the lab's (Sterling, PR #318, 2026-11-20: "that's not my video. That's from AMAZEMET"), and the lab's own pour
    # below shows the same thing. notes/footage.md.
    dict(beat="pour", file="nab_pour1.mp4", window=(15.0, 22.5),
         caption="Real footage, Oct 27 2026, through the view port: the bronze jet lands on the tip of the W-coated "
                 "carbon-fibre plate and atomizes (2brsz-90seg). 91 % of the 1,080 g became usable powder (DAL #219)."),
    dict(beat="powder", file="nab_k7m2q9_jar_of_powder.jpg", seconds=3.0,
         caption="Real photo: the Oct 27 bronze powder as it came out of the atomizer, not yet sieved: lot k7m2q9 "
                 "(DAL #219). It is sieved in chapter 3."),
    # Round 14 (run D): c3k0n5's photo was a phone shot of a screen, a bag of splats beside a jar of lumps (Sterling:
    # "that's aluminum slag/scrap"); this is a jar of the lab's own atomized Al powder, cropped from DAL #159.
    dict(beat="powder", file="al_4yghtr_oct06_jar.jpg", seconds=3.0,
         caption="Real photo: the lab's own atomized aluminium, lot 4yghtr, from the Oct 6 2026 run (180 g of Al rod): "
                 "fine powder and a few coarse drops in its jar; the run's splats went in a bag of their own "
                 "(Ronnie Guymon, DAL #159)."),
]
BEATS = ("charge", "melt", "pour", "powder")       # round 8: the sieved jars moved to chapter 3, after the sieving
BADGE = (178, 34, 34)
KEEP = OUT / "footage"            # the excerpts and photos used, small, committed: splice() reads these when present


def manifest(root: Path) -> dict:
    """{file name: entry} from root/manifest.json ("clips" and "photos", or a plain list)."""
    path = root / "manifest.json"
    if not path.exists():
        return {}
    raw = json.loads(path.read_text())
    items = raw if isinstance(raw, list) else [e for k in ("clips", "photos", "items", "files")
                                                for e in raw.get(k, []) if isinstance(e, dict)]
    out = {}
    for e in items:
        f = e.get("file") or e.get("path")
        if not f:
            continue
        p = Path(f) if Path(f).is_absolute() else root / f
        if p.exists():
            out[p.name] = dict(e, path=p)
    return out


def _date(e: dict) -> str:
    d = str(e.get("date", ""))
    try:
        y, m, dd = d.split("-")
        return f"{['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(m) - 1]} " \
               f"{int(dd)} {y}"
    except (ValueError, IndexError):
        return d


def _alloy(e: dict) -> str:
    a = str(e.get("alloy", "")).lower()
    name = e["path"].name.lower()
    if "bronze" in a or name.startswith("nab"):
        return "630 bronze (NAB)"
    if "4047" in a or "4047" in name:
        return "Al 4047"
    if "6063" in a or "6063" in name or name.startswith("al"):
        return "Al 6063"
    return e.get("alloy", "")


def _fit(img: Image.Image, size) -> Image.Image:
    """`img` inside `size`, on a blurred, darkened copy of itself that fills the frame."""
    bg = ImageOps.fit(img, size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(18))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    fg = ImageOps.contain(img, size, Image.LANCZOS)
    bg.paste(fg, ((size[0] - fg.width) // 2, (size[1] - fg.height) // 2))
    return bg


def _side(real: Image.Image, model: Image.Image, size) -> Image.Image:
    """A portrait picture beside the model at the same moment: the model on the left, the real one on the right."""
    W_, H_ = size
    canvas = Image.new("RGB", size, (22, 24, 28))
    r = ImageOps.contain(real, (W_, H_), Image.LANCZOS)
    m = ImageOps.contain(model, (W_ - r.width - 30, H_), Image.LANCZOS)
    canvas.paste(m, (10, (H_ - m.height) // 2 - 20))
    canvas.paste(r, (W_ - r.width, (H_ - r.height) // 2))
    d = ImageDraw.Draw(canvas, "RGBA")
    f = scene.font(15 * H_ / 720, bold=True)
    for text, x, y in (("the model", 18, (H_ - m.height) // 2 - 20 + m.height - 34 * H_ / 720),
                       ("the lab", W_ - r.width + 10, 84 * H_ / 720)):
        w = d.textlength(text, font=f)
        d.rounded_rectangle((x, y, x + w + 16, y + 26 * H_ / 720), 5, fill=(255, 255, 255, 220))
        d.text((x + 8, y + 4 * H_ / 720), text, font=f, fill=(20, 20, 24))
    return canvas


def _clip(path: Path, t0: float, span: float, fps: int) -> list[Image.Image]:
    """Frames of a clip from t0 for span seconds at fps, as decoded (rotation applied, size kept)."""
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", str(path)],
                           capture_output=True, text=True).stdout
    info = json.loads(probe or "{}")
    st = (info.get("streams") or [{}])[0]
    w, h = int(st.get("width", 1280)), int(st.get("height", 720))
    rot = next((abs(int(float(sd.get("rotation", 0)))) for sd in st.get("side_data_list", []) if "rotation" in sd), 0)
    if rot in (90, 270):
        w, h = h, w
    dur = float(info.get("format", {}).get("duration", t0 + span))
    t0 = min(t0, max(0.0, dur - span))
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.2f}", "-t", f"{span:.2f}", "-i", str(path), "-an", "-vf",
           f"fps={fps},format=rgb24", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    buf = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(buf) // (w * h * 3)
    frames = [Image.frombuffer("RGB", (w, h), buf[i * w * h * 3:(i + 1) * w * h * 3], "raw", "RGB", 0, 1)
              for i in range(n)]
    return frames[:n - n % 3] if n > 3 else frames


def _photo(path: Path) -> Image.Image:
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def _push_in(img: Image.Image, n: int, k: float = 0.05) -> list[Image.Image]:
    """n frames of a slow push-in on img (k: how far)."""
    out = []
    for i in range(n):
        z = 1.0 - k * i / max(1, n - 1)
        w, h = img.width * z, img.height * z
        box = ((img.width - w) / 2, (img.height - h) / 2, (img.width + w) / 2, (img.height + h) / 2)
        out.append(img.resize(img.size, Image.BILINEAR, box=box))
    return out


def _dress(img: Image.Image, label: str, badge: str, caption: str, scale: float, size) -> Image.Image:
    """The chapter's title, step label and caption on a footage frame, plus a badge saying it is real."""
    img = img.convert("RGB")
    if img.size != tuple(size):
        img = img.resize(size, Image.LANCZOS)
    ns = SimpleNamespace(name=NAME, title=TITLE, label=label, gauges=[], labels=[], caption=" ".join(caption.split()))
    img = _OVERLAY(ns, img, scale, [])
    if scene.CLEAN:
        return img
    d = ImageDraw.Draw(img, "RGBA")
    s = max(scale, 0.80)
    fb = scene.font(15 * s, bold=True)
    w = d.textlength(badge, font=fb)
    d.rounded_rectangle((10 * s, 44 * s, 10 * s + w + 20 * s, 44 * s + 28 * s), 6 * s, fill=(*BADGE, 235))
    d.text((20 * s, 49 * s), badge, font=fb, fill=(255, 255, 255))
    return img


def _model_frame(frame: int, size) -> Image.Image:
    """Frame `frame` of the 3-D render."""
    buf = subprocess.run(["ffmpeg", "-v", "error", "-i", str(RAW_MP4), "-vf", f"select=eq(n\\,{max(0, frame)})",
                          "-vframes", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return Image.frombuffer("RGB", size, buf[:size[0] * size[1] * 3], "raw", "RGB", 0, 1)


def clearance(rels=None) -> dict:
    """At each cup's release, where the 2F-85's fingers are: over the rim, in the filling cone, against the crucible's
    bore and the cups already seated. The movie's poses (`rels`: release_at's fractions of `descent`, as the movie
    found them), from the gripper's meshes (ur_arm). Written to out/alloy_atomize_clearance.json."""
    import ur_arm
    gfk = ur_arm.gripper_fk(GRIP_CUP)
    parts = ("left_finger_tip", "right_finger_tip", "left_finger", "right_finger", "left_inner_knuckle",
             "right_inner_knuckle", "left_knuckle", "right_knuckle")
    pts = {p: np.vstack([m.points for m, _, _ in lst]) for p, lst in ur_arm.gripper_meshes().items() if p in parts}
    top_seated = cup_seat(0)[2] + C.SLUG_L
    cone_top = M.BODY_TOP - 4.0

    def cone_r(z):                                  # the top insulation's bore: the lip, then the filling cone
        return np.where(z < M.RIM + 12.0, M.CRUCIBLE_ID / 2 + (z - M.RIM) / 6.0,
                        M.CRUCIBLE_ID / 2 + 2.0 + (z - M.RIM - 12.0) * (50.0 - M.CRUCIBLE_ID / 2 - 2.0)
                        / (cone_top - M.RIM - 12.0))
    rows = []
    for k in range(N_CUPS):
        rel = 0.78 if rels is None else rels[k]
        at = pose_path(descent(k), rel)
        spin = (90.0 - CUP_ANGLES[k] + 90.0) % 180.0 - 90.0
        pick = A.down(np.array([0.0, 0.0, C.SLUG_L - GRIP_AT]), spin=spin)      # the grasp, in the cup's frame
        tool0 = at @ pick @ T((0, 0, -ur_arm.TCP_MM))
        Wp = np.vstack([(tool0 @ gfk[p] @ np.c_[P_, np.ones(len(P_))].T).T[:, :3] for p, P_ in pts.items()])
        r = np.hypot(Wp[:, 0], Wp[:, 1])
        below = Wp[:, 2] < M.RIM
        in_cone = (Wp[:, 2] >= M.RIM) & (Wp[:, 2] < cone_top)
        over = []
        for j in range(k):
            s_ = cup_seat(j)
            on = np.hypot(Wp[:, 0] - s_[0], Wp[:, 1] - s_[1]) < C.STOCK_D / 2
            if on.any():
                over.append(dict(cup=j + 1, gap_mm=round(float(Wp[on, 2].min() - top_seated), 1)))
        rows.append(dict(cup=k + 1, angle_deg=CUP_ANGLES[k], descent_fraction=round(float(rel), 3),
                         foot_under_rim_mm=round(float(M.RIM - at[2, 3]), 1),
                         fingers_lowest_above_rim_mm=round(float(Wp[:, 2].min() - M.RIM), 1),
                         into_crucible_wall_mm=round(float(max(0.0, (r[below] - M.CRUCIBLE_ID / 2).max())), 1)
                         if below.any() else 0.0,
                         closest_to_filling_cone_mm=round(float((cone_r(Wp[in_cone, 2]) - r[in_cone]).min()), 1)
                         if in_cone.any() else None,
                         over_seated_cups=over))
    return dict(cups=rows, seated_cup_tops_below_rim_mm=round(float(M.RIM - top_seated), 1),
                note="2F-85 at closure GRIP_CUP, holding the cup GRIP_AT = 8 mm under its top, at the pose where the "
                     "movie lets go: as far down `descent` as the collision checker finds the gripper clear "
                     "(release_at). Below the rim the fingers' outer corners don't fit the 57.1 mm bore, so the arm "
                     "lets go with them over it and the cup slides the rest of the way. "
                     "closest_to_filling_cone_mm: the fingers' least clearance to the top insulation's bore (negative: "
                     "into it); into_crucible_wall_mm: how far any finger point under the rim reaches past the bore.")


def keep_footage(src: Path = FOOTAGE) -> int:
    """Copy what PLAN uses from `src` into out/footage/, small: each clip cut to its window (720 px tall, CRF 28, no
    sound), each photo at 1600 px, plus a manifest with the credits. Returns the number of files."""
    have = manifest(src)
    if not have:
        return 0
    KEEP.mkdir(parents=True, exist_ok=True)
    kept = []
    for item in PLAN:
        e = have.get(item["file"])
        if e is None:
            print("footage missing:", item["file"], flush=True)
            continue
        dst = KEEP / item["file"]
        entry = {k: v for k, v in e.items() if k != "path"}
        entry["file"] = dst.name
        if "window" in item:
            t0, t1 = item["window"]
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.2f}", "-t", f"{t1 - t0:.2f}", "-i",
                            str(e["path"]), "-an", "-vf", "scale=-2:'min(720,ih)'", "-c:v", "libx264", "-crf", "28",
                            "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)], check=True)
            entry.update(excerpt_of=e["path"].name, excerpt_window_s=[t0, t1])
        else:
            im = _photo(e["path"])
            im.thumbnail((1600, 1600), Image.LANCZOS)
            im.save(dst, quality=84, optimize=True)
        kept.append(entry)
    (KEEP / "manifest.json").write_text(json.dumps(dict(
        note="The excerpts and photos alloy_atomize.py cuts into chapter 2, kept small: clips cut to the window "
             "used (excerpt_window_s, seconds in the parent's fetch), 720 px tall, no sound; photos at 1600 px. "
             "All the lab's own (BYU VCL channel, DAL #159 and #219); credits per file.",
        files=kept), indent=1, ensure_ascii=False) + "\n")
    return len(kept)


def splice() -> str:
    """Cut the footage in PLAN into the last 3-D render at its slots, and write the final MP4, GIF and JSON. Reads
    out/footage/ (the kept excerpts) if it has them, else FOOTAGE; with neither, writes the render out as it is."""
    meta = json.loads(RAW_JSON.read_text())
    size, fps = tuple(meta["size"]), meta["fps"]
    gsize = tuple(meta.get("gif_size", scene.GIF_SIZE))
    gstep = max(1, round(fps / meta.get("gif_fps", scene.GIF_FPS)))
    kept = KEEP / "manifest.json"
    if kept.exists():
        have = {}
        for e in json.loads(kept.read_text())["files"]:
            if (KEEP / e["file"]).exists():
                have[e["file"]] = dict(e, path=KEEP / e["file"], window_offset=e.get("excerpt_window_s", [0, 0])[0])
    else:
        have = manifest(FOOTAGE)
    inserts = []                                    # (slot, MP4 frames, GIF frames, sub-steps)
    for sl in meta.get("slots", []):
        frames, gifs, subs = [], [], []
        model = None
        for item in (it for it in PLAN if it["beat"] == sl["beat"]):
            e = have.get(item["file"])
            if e is None:
                continue
            video = "window" in item
            if video:
                t0, t1 = item["window"]
                off = e.get("window_offset", 0.0)
                raw = _clip(e["path"], t0 - off, t1 - t0, max(1, int(round(fps / item.get("speed", 1.0)))))
                if item.get("crop"):                # (x0, y0, x1, y1), fractions: a talk's black bar and webcam inset
                    cx0, cy0, cx1, cy1 = item["crop"]
                    raw = [f.crop((round(cx0 * f.width), round(cy0 * f.height), round(cx1 * f.width),
                                   round(cy1 * f.height))) for f in raw]
            else:
                pic = _photo(e["path"])
                raw = None
            portrait = (raw[0].height > raw[0].width) if video and raw else (not video and pic.height > pic.width)
            if portrait and model is None:
                png = Path(sl.get("model_png", ""))
                model = (Image.open(png).convert("RGB") if sl.get("model_png") and png.exists()
                         else _model_frame(sl["frame"] - 1, size))
            if video:
                pics = [(_side(f, model, size) if portrait else _fit(f, size)) for f in raw]
            else:
                still = _side(pic, model, size) if portrait else _fit(pic, size)
                pics = _push_in(still, int(round(item["seconds"] * fps / 3)) * 3, 0.04)
            if not pics:
                continue
            sp_ = item.get("speed", 1.0)
            badge = " · ".join(x for x in ("REAL FOOTAGE" if video else "REAL PHOTO",
                                            *((item["tag"],) if item.get("tag") else (_alloy(e), _date(e))),
                                            f"{sp_:g}× SPEED" if sp_ != 1.0 else "") if x)
            k0 = len(frames)
            frames += [np.asarray(_dress(p, sl["label"], badge, item["caption"], 1.0, size)) for p in pics]
            gifs += [_dress(p, sl["label"], badge, item["caption"], gsize[0] / size[0], gsize).convert("RGB")
                     for p in pics[::gstep]]
            subs.append(dict(label=sl["label"], caption=" ".join(item["caption"].split()), start_frame=k0,
                             end_frame=len(frames) - 1,
                             footage=dict(file=item["file"], source=e.get("source"), date=e.get("date"),
                                          alloy=_alloy(e), window_s=item.get("window"), speed=item.get("speed", 1.0))))
        if frames:
            inserts.append((sl, frames, gifs, subs))
    # the MP4: the render's frames, with the footage at each slot
    enc = scene.encoder(OUT / "mp4" / f"{NAME}.mp4", size, crf=21)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(RAW_MP4), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    nbytes = size[0] * size[1] * 3
    pending = {sl["frame"]: (frames, subs) for sl, frames, _, subs in inserts}
    placed, k, written = [], 0, 0

    def put(frames, subs):
        nonlocal written
        for f in frames:
            enc.stdin.write(np.ascontiguousarray(f).tobytes())
        placed.extend(dict(s_, start_frame=s_["start_frame"] + written, end_frame=s_["end_frame"] + written)
                      for s_ in subs)
        written += len(frames)
    while True:
        if k in pending:
            put(*pending.pop(k))
        buf = dec.stdout.read(nbytes)
        if len(buf) < nbytes:
            break
        enc.stdin.write(buf)
        written += 1
        k += 1
    for f_at in sorted(pending):                    # slots past the render's last frame
        put(*pending[f_at])
    enc.stdin.close()
    enc.wait()
    dec.wait()
    # the JSON: each 3-D sub-step moved on by the footage before it; the footage's own sub-steps in between
    ins = sorted((sl["frame"], len(fr)) for sl, fr, _, _ in inserts)
    out_subs = []
    for sub in meta["substeps"]:
        sh = sum(nf for f0, nf in ins if f0 <= sub["start_frame"])
        out_subs.append(dict(sub, start_frame=sub["start_frame"] + sh, end_frame=sub["end_frame"] + sh))
    out_subs = sorted(out_subs + placed, key=lambda s_: s_["start_frame"])
    meta_out = {k_: v for k_, v in meta.items() if k_ not in ("slots", "gif_frames", "gif_fps", "gif_size")}
    meta_out.update(n_frames=written, substeps=out_subs,
                    footage=[dict(beat=sl["beat"], seconds=round(len(fr) / fps, 1),
                                  files=[s_["footage"]["file"] for s_ in subs]) for sl, fr, _, subs in inserts])
    (OUT / f"{NAME}.json").write_text(json.dumps(meta_out, indent=1, ensure_ascii=False, default=str) + "\n")
    # the GIF: the render's frames, with the footage's at each slot
    gat = {}
    for sl, _, gifs, _ in inserts:
        gat.setdefault(sl["gif"], []).extend(gifs)
    gframes = []
    for i, pth in enumerate(sorted(RAW_GIF.glob("*.png"))):
        gframes += gat.pop(i, [])
        gframes.append(Image.open(pth).convert("RGB"))
    for i in sorted(gat):
        gframes += gat[i]
    gif = OUT / f"{NAME}.gif"
    if gframes:
        scene.write_gif(gframes, gif)
        # the footage is noisy, real video: if the GIF is still over 5 MB, drop to 4 fps (every fifth frame out),
        # then to 560 x 315
        fps0 = scene.GIF_FPS
        for shrink in (False, True):
            if gif.stat().st_size <= 5.0e6:
                break
            scene.GIF_FPS = 4
            frames2 = [f for i, f in enumerate(gframes) if i % 5 != 4]
            if shrink:
                frames2 = [f.resize((560, 315), Image.LANCZOS) for f in frames2]
            scene.write_gif(frames2, gif)
        scene.GIF_FPS = fps0
    n_ft = sum(len(fr) for _, fr, _, _ in inserts)
    info = (f"{NAME}: {written} frames, {written / fps:.1f} s, {n_ft / fps:.1f} s of it the lab's footage "
            f"({sum(len(s_) for *_, s_ in inserts)} pieces); gif {len(gframes)} frames "
            f"{gif.stat().st_size / 1e6 if gif.exists() else 0:.2f} MB")
    print(info, flush=True)
    return info


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    sums = powder_sums()
    (OUT / f"{NAME}_powder.json").write_text(json.dumps(sums, indent=1, ensure_ascii=False) + "\n")
    if arg == "splice":
        splice()
    elif arg == "merge":
        merge()
    elif arg == "keep":
        print("kept", keep_footage(), "files in", KEEP)
    elif arg == "tongclear":
        cl = tong_clearance(int(os.environ.get("TONG_N", "14")))
        (OUT / f"{NAME}_clearance.json").write_text(json.dumps(cl, indent=1) + "\n")
        print(json.dumps(cl, indent=1))
    elif arg == "clearance":
        cl = clearance()
        (OUT / f"{NAME}_clearance.json").write_text(json.dumps(cl, indent=1) + "\n")
        print(json.dumps(cl, indent=1))
    elif arg == "powder":
        print(json.dumps(sums, indent=1, ensure_ascii=False))
    else:
        movie()
