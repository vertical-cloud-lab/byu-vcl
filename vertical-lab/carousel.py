"""The lab's multi-doser, powder-doser's **chain carousel v12** (powder-doser PR #185, issue #128), as animated meshes.

Round 21 (#518, V4 of the 2026-12-05 integration plan on PR #318): "the multi-doser on powder-doser's current version
instead of v5". v12 is the newest version on PR #185 (``cad/chain-carousel-v12/`` at ``831f0cb``, its head on
2026-12-05); v7 is the version powder-doser calls its main one, and v12 is v7 carried on through v9-v11 with the
spring-loaded pinion, its hall switch and seek, and a second seat for the electronics carriage (EC). Rounds 9-20 drew
v5 (``carousel_v5.py``, kept for doser_shield.py and r10_doser_raise.py, which measure it).

Thirteen powder modules (Sam's mounting plate with the lab's threaded auger) ride two vertical #35 chains. At the
station the EC rises on two Actuonix P16s, docks under the module, tilts it 30° and turns its auger through a
spring-loaded NEMA 11 pinion; the dose leaves the auger at the dose point (342 mm over the bench) and falls through a
24 mm hole in v12's dosing lid, in the top frame of a 0.1 mg balance's tall draft cage (``bal11``), into a 25 mL beaker
on a pillar on the pan, its rim 3 mm under the lid. The balance stands on the bench under the dose point and touches
nothing of the doser.

Nothing of the rig is re-modelled: ``multidoser/chain-carousel-v12/`` holds byte-for-byte copies of the files of
powder-doser's ``cad/chain-carousel-v12/`` at ``831f0cb`` that drawing it needs (``layout``, ``params``,
``kinematics`` and the ``parts*`` they import), and ``multidoser/vendor/`` the vendor helpers they import
(``cad/vendor/`` at that commit is byte-identical to the copy round 9 took at ``353dae7``), so
``layout.placements(State(...))`` gives every one of the rig's part instances for a chain shift, an EC rise and tilt, an
auger turn and a solenoid tap, and the carousel indexes, docks, tilts and doses with its own kinematics. The vendors'
own STEPs are not redistributable and are not fetched (the copies fall back to their parametric stand-ins, as powder-doser
does without ``cad/vendor/files/``); Sam's plate and carriage, the auger and its cap are fetched from v4's
``reference/`` (unchanged between ``353dae7`` and ``831f0cb``) and hash-checked. v12 stands 762 mm tall, so on tray B
its top panel stays on its standoffs (v5's had to be lowered onto its rails to pass the Shuttle's opening).

Ours, not powder-doser's (drawn in the lab's neutral, PR #377's "black or bare steel", and in notes/multidoser.md). A
robot serves the station, where v12 leaves the beaker to a hand:
* v12's beaker and its pillar come out; on the pan stands our **dose post**, round 14's (a printed foot, a 16 mm
  carbon-fibre tube and a **nest**: a disc with a 4 mm ring round the vessel's foot and two grooves for the fork's
  tines), its seat at SEATS[kind];
* a **vessel shuttle**: a column on a rail on the bench outside the -y panel, a Z stage on it, and a cantilever arm
  that carries the vessel on two tines through a port in the -y panel, between the frame's -y rungs, and into the
  balance's chamber through a notch in its -y side door, then lowers it into the nest and goes on 4 mm down the
  nest's grooves, so only the vessel's foot touches the post;
* a **shutter** over that notch, on its own slide on the bench, shut while the balance reads;
* for the charge cups, an **upper tine** on the shuttle that carries the powder's own **funnel** (``funnel_meshes``)
  over the cup's mouth (round 10's funnel option, re-fitted to v12): the cup's 12.7 mm bore takes the stream from the
  funnel's 32 mm cone. The arm swaps funnels from a stand on tray B (``funnel_stand``) when the powder changes.

Frame of the rig (its own): x along the augers (the balance's display at -x), y along the loop, z up from the bench.
Millimetres.
"""
from __future__ import annotations

import hashlib
import math
import os
import pickle
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pyvista as pv

import colour_coding as CC

HERE = Path(__file__).resolve().parent
MD = HERE / "multidoser"
V12 = MD / "chain-carousel-v12"
VENDOR = MD / "vendor"
REF = MD / "chain-carousel-v4" / "reference"     # v12's layout.py reads v4's reference/ (as v5's did)

SHA = "831f0cbd99d515db3270a8ee52a465a89bf4f51d"       # powder-doser PR #185 head (claude/issue-128-20261013-2050)
REF_URL = "https://raw.githubusercontent.com/vertical-cloud-lab/powder-doser/{sha}/cad/chain-carousel-v4/reference/{name}"
REFERENCE = {
    "sam-oct13-mounting-plate-and-carriage.step": "dae4b71975c2fb5f2442df2ee457c811909d9ae343cb31b6850e905f8256b81a",
    "auger-threaded-storage.step": "3008ccbea47bae590934fcef5106a5a904a1ab069ed188480a760ff2e13ce6ff",
    "auger-cap-threaded.step": "2a2e8eda516330268003ad40faeb1b4339300c8f2d00e928ec4c8550259e6b82",
}
SKIP = {"beaker", "pillar11"}    # the animation's own vessel and our dose post stand in for v12's beaker and pillar
HIGHLIGHT = (0.10, 0.65, 0.35)   # powder-doser's render.py marks a module this green
HL_KEYS = {"carriage", "sam_mounting_plate", "auger_cap", "armature_tab"}
FINE = ("sprocket", "pinion")
COARSE = ("chain", "clevis", "stub", "loc_pin", "magnet", "insert", "eclip", "hall", "m2", "m3", "m5", "nut", "tnut",
          "bolt", "standoff", "kc_", "vee", "door_spring", "set_screw", "spring12", "pivot_dowel", "latch_spring",
          "latch_bolt", "grommet")
BUDGET = {"auger": 4000, "auger_cap": 1500, "chain_outer": 240, "chain_inner": 200, "chain_a1": 400,
          "actuator_body": 3000, "nema34": 3000}   # triangles per part
GLASSY = {"bal11_glass", "bal11_door_left", "bal11_door_right", "bal11_lid", "panel_side_hatch", "panel_side",
          "panel_front_door11", "panel_back", "panel_top", "hatch_front", "hatch_side"}
GLASS_ALPHA = {"bal11": 0.30, "panel": 0.10, "hatch": 0.10}
# one instance each, its key swapped by the state: the outlet door's spring (free or compressed by the door) and, in
# v12, each carriage's plate-latch spring (free, drawn back by the station's cam, or by hand)
SAME_PART = ({"door_spring", "door_spring_open"}, {"latch_spring", "latch_spring_cam", "latch_spring_hand"})
# Round 21 (#518): our parts on the rig in the lab's one neutral for "ours" (PR #377; notes/colour_coding.md, "Done in
# round 21 (V4, #518)"), as charge.PRINT and the powder point's fittings: colour_coding.OURS_RGB, dark grey, for the
# parts, and OURS_DK_RGB, black, for our rails and slides, so the alloy families' blue and orange are the only colours
# on them; was the lab's PETG teal
OURS = CC.OURS_RGB
OURS_DARK = CC.OURS_DK_RGB
OURS_GLASS = (0.82, 0.86, 0.90)


def _T(t) -> np.ndarray:
    M = np.eye(4)
    M[:3, 3] = t
    return M


def fetch_reference() -> None:
    REF.mkdir(parents=True, exist_ok=True)
    for name, digest in REFERENCE.items():
        path = REF / name
        if not path.exists():
            req = urllib.request.Request(REF_URL.format(sha=SHA, name=name), headers={"User-Agent": "Mozilla/5.0"})
            tmp = path.with_name(f"{path.name}.{os.getpid()}.part")    # round 21 (V5): per process, as ur_arm._fetch
            try:
                tmp.write_bytes(urllib.request.urlopen(req, timeout=300).read())
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        d = hashlib.sha256(path.read_bytes()).hexdigest()
        if d != digest:
            raise RuntimeError(f"{name}: sha256 {d}, expected {digest} (powder-doser {SHA[:7]})")


def _import_v12():
    """Import the verbatim copies. Their vendor helpers do ``from common import step_or_none``, and the lab's own
    ``lab_models/common.py`` is imported as ``common`` too (vlm.py, instruments.py): swap it out for the import, put it
    back after, and take the vendor folder off sys.path again so neither shadows the other. v5's copies use the same
    module names (``layout``, ``params``, ``parts*``): a process that imported carousel_v5 first gets those, so they
    are dropped from sys.modules for this import (no clip imports both)."""
    saved = sys.modules.pop("common", None)
    clash = {k: sys.modules.pop(k) for k in list(sys.modules)
             if k in ("layout", "params", "kinematics") or (k.startswith("parts") and k[5:].isdigit()) or k == "parts"}
    sys.path.insert(0, str(VENDOR))
    sys.path.insert(0, str(V12))
    try:
        import actuonix  # noqa: F401
        import mcmaster  # noqa: F401
        import vendor_other  # noqa: F401
        import layout
        import params
    finally:
        sys.modules.pop("common", None)
        if saved is not None:
            sys.modules["common"] = saved
        while str(VENDOR) in sys.path:
            sys.path.remove(str(VENDOR))
        del clash
    return layout, params


fetch_reference()
CL, CP = _import_v12()          # the carousel's own layout and dimension table, verbatim

N_MODULES = CP.N_MODULES
MODULE_LINKS = CP.MODULE_LINKS
DIRN = CP.RUN_DIRECTION
DOCK_EXT = CP.PARK_DROP7                           # v12's State.ext at tilt 0: 0 parked on its seats, 10 docked
TILT = CL.frame_dose_tilt()                        # 30°
TILT_MAX = 40.0                                    # what the chapters stay under (v12's hinge allows more)
PAN_XY = np.array(CL.scale_pan_target()[:2], float)   # the pan's centre, under the dose point
PAN_TOP = float(CP.HR2_PAN_TOP)                    # 50 mm over the bench
EXIT_Z = float(CL.exit_point(TILT)[2])             # 342 mm: the auger's exit, on the hinge axis at every tilt
LID_Z = float(CP.BAL11_TOP - CP.LID11_T)           # 312: the dosing lid's underside (its 24 mm hole under the exit)

# ---------------------------------------------------------------------------------------- ours: the station (r21)
# Measured on v12's own meshes (pyvista clip_box of every placed instance, tilt 0 parked and 30° docked): nothing of
# v12 enters the shuttle's corridors but the -y acrylic panel (ported) and the balance's -y door (notched). The
# corridor's limits: the frame's -y rungs (lower z 76-96, upper 204-224, at y -190..-170) and the -y door's opening
# (to 301 mm: the pane's top; the cage's top ring is at 307-315).
STATION = "r21"
NEST = "vial"                    # the vessel the nest is fitted for ("cup" or "vial"; one nest each, swapped with it)
TINE = False                    # draw the shuttle's upper tine for a funnel in every Carousel (alloy_charge.py sets it)
VIAL_H, VIAL_R = 61.0, 14.0                        # the 20 mL vial (28 x 61 mm), as props.vial_glass
CUP_D, CUP_L = 19.05, 63.5                         # a charge cup (charge.py: 3/4 in bar, 2.5 in long)
VESSEL_H = {"vial": VIAL_H, "cup": CUP_L}
SEATS = {"cup": 195.0, "vial": 237.0}              # the nest's seat (the vessel's foot), rig frame: the cup's arm
#                                                    crosses the rungs' plane under the upper rung (201), the vial's
#                                                    over it, the tines dropped too (227); the vial's top 4 mm under
#                                                    the cage's top ring (308) as it is carried in
SEAT_LIFT = 6.0                                    # the tines carry the vessel this far over the seat (the 4 mm ring)
FORK_DROP = 10.0                                   # the Z stage's drop at the nest: 6 to set the vessel down, 4 clear
TINE_T, ARM_T, ARM_W = 4.0, 6.0, 16.0              # the tines' and the arm's depth, the arm's width
TINE_X = (3.0, 7.0)                                # the tines, |x| from the vessel's axis
TINE_TIP = 8.0                                     # the tines end 8 mm past the vessel's axis (+y)
GROOVE_X, GROOVE_D = (2.5, 7.5), 9.0               # the nest's grooves round the tines
POST_D, POST_HUB, FOOT_D = 16.0, (36.0, 13.0), 60.0   # the carbon-fibre tube; the foot's hub and plate (v12's pillar's)
NEST_RING_H, NEST_RING_T, NEST_CLEAR, NEST_LEAD = 4.0, 2.5, 0.25, 1.0
NEST_DISC_T = 10.5                                 # the nest's disc under the seat: the grooves are 9 mm deep in it
Y_HAND = -240.0              # the vessel's axis at the hand-over, 41 mm outside the -y panel (y -199)
Y_LIFT = -140.0              # where the cup's Z stage lifts it, between the rungs (y -170) and the door (y -97)
F_LOW = 105.25               # the cup's tines in transit: arm 99.25 over the lower rung's 96, funnel 200.75 under 204
COL_BACK = 216.0             # the column's axis behind the vessel's: 6 mm outside the -y panel, the vessel in the nest
COL = 12.0                   # the column's section
COL_TOP = 262.0
RAIL = (-478.0, -203.0)      # the shuttle's rail on the bench (y), outside the panel. On tray B (animate.LOADS, y 58
#                              since the round 21 merge; 50 before) the tray's edge is at y -490 here and its 12 mm
#                              front lip runs to -478, so the rail ends on the lip's inner face (at y 50, 8 mm into it)
FUNNEL_GAP = 4.0             # the funnel's tip over the cup's rim while it doses
FUNNEL_CARRY_GAP = FUNNEL_GAP + FORK_DROP - SEAT_LIFT   # 8: carried, the cup rides 6 mm up and the tine 10
POST_OFF = (24.0, 24.0)      # the funnel tine's post, from the vessel's axis: in front of a gripper coming from -x -y
PORT = (50.0, 106.0, 95.0, 310.0)                  # the port cut in the -y acrylic panel (x0, x1, z0, z1)
NOTCH = (50.0, 108.0, 180.0)                       # the notch in the balance's -y door (x0, x1, z0; open at its top)
SHUTTER = dict(x=(46.0, 112.0), y=(-99.5, -96.5), z=(176.0, 304.0), slide=68.0)   # over the notch; slides +x

# the funnel, re-fitted to v12 (round 8's, charge.FUNNEL, is 36 mm tall with a 40 mm cone: it would not pass between
# the rungs over a cup). Stem tip to rim 24 mm; the band at its rim carries the alloy family's colour.
FUNNEL = dict(stem_od=8.0, stem_id=5.5, stem_l=8.0, flange_d=22.0, flange_t=1.5, cone_r=16.0, wall=1.2, band_d=34.0,
              band_h=5.0)
FUNNEL["h"] = FUNNEL["stem_l"] + FUNNEL["flange_t"] + 14.5        # 24 mm, stem tip to rim
FUNNEL["grasp"] = FUNNEL["h"] - FUNNEL["band_h"] / 2             # the band's middle, over the stem tip
RING = dict(od=20.0, id=9.5, t=3.0)                               # the funnel's seat on the tine and on the stand


def _path_pts(kind: str) -> list[tuple[float, float]]:
    """(y of the vessel's axis, z of the tines' top) at the path's corners, from the nest (carrying) to the hand-over.
    The cup goes in low between the frame's -y rungs, is lifted at Y_LIFT and goes in level to the nest; the vial (no
    funnel over it) goes straight in over the upper rung."""
    s = SEATS["cup" if kind == "cup" else "vial"] + SEAT_LIFT
    y0 = float(PAN_XY[1])
    if kind == "cup":
        return [(y0, s), (Y_LIFT, s), (Y_LIFT, F_LOW), (Y_HAND, F_LOW)]
    return [(y0, s), (Y_HAND, s)]


def _along(kind: str, shuttle: float) -> tuple[float, float]:
    pts = np.array(_path_pts(kind))
    seg = np.abs(np.diff(pts, axis=0)).sum(1)
    d = float(np.clip(shuttle, 0.0, 1.0)) * seg.sum()
    for i, L in enumerate(seg):
        if d <= L + 1e-9 or i == len(seg) - 1:
            u = 0.0 if L < 1e-9 else min(1.0, d / L)
            p = pts[i] + (pts[i + 1] - pts[i]) * u
            return float(p[0]), float(p[1])
        d -= L
    return float(pts[-1][0]), float(pts[-1][1])


def weigh_at(kind: str = "vial") -> float:
    """The shuttle's state with the vessel's axis at Y_LIFT and the tines still level with the nest: where the shuttle
    waits, empty, while the balance reads with the shutter shut (the funnel and tines clear of the shutter and of the
    rungs)."""
    pts = np.array(_path_pts(kind))
    seg = np.abs(np.diff(pts, axis=0)).sum(1)
    return float((pts[0][0] - Y_LIFT) / seg.sum())


TRAVEL = float(PAN_XY[1] - Y_HAND)                 # the shuttle's travel along y (services.doser_boxes)


def seat_z_of(kind: str = "vial", station: str | None = None) -> float:
    """The vessel's foot in the nest on our dose post, rig frame."""
    return SEATS["cup" if kind == "cup" else "vial"]


def seat_base_z(kind: str = "vial") -> float:
    return seat_z_of(kind)


def fork_offset(kind: str, shuttle: float, fork: float) -> np.ndarray:
    """The fork's move from where it is drawn (over the nest, carrying), rig frame."""
    y, z = _along(kind, shuttle)
    return np.array([0.0, y - float(PAN_XY[1]), z - (seat_z_of(kind) + SEAT_LIFT) - FORK_DROP * fork])


def vessel_at(kind: str = "vial", shuttle: float = 0.0, fork: float = 0.0, seat_z: float | None = None) -> np.ndarray:
    """Base centre of a vessel riding the fork, rig frame: shuttle 0 over the nest, 1 at the hand-over outside the -y
    panel; fork 0 carrying, 1 dropped (the vessel in the nest, if over it)."""
    sz = seat_z_of(kind) if seat_z is None else seat_z
    y, z = _along(kind, shuttle)
    z -= FORK_DROP * fork
    if shuttle < 1e-6:
        z = max(z, sz)
    return np.array([PAN_XY[0], y, z])


def funnel_tip_at(shuttle: float = 0.0, fork: float = 0.0) -> np.ndarray:
    """The funnel's stem tip on the shuttle's upper tine, rig frame (cup path)."""
    return vessel_at("cup", shuttle, 0.0) + (0.0, 0.0, CUP_L + FUNNEL_CARRY_GAP - FORK_DROP * fork)


def _box(*b) -> pv.PolyData:
    return pv.Box(bounds=b).triangulate()


def funnel_meshes() -> dict[str, pv.PolyData]:
    """Ours: a powder funnel (printed PP, white), its stem tip at the origin: "body", and "band", the ring at its rim
    in the alloy family's colour."""
    f = FUNNEL
    s0, s1 = f["stem_l"], f["stem_l"] + f["flange_t"]
    ro, ri, w, top = f["stem_od"] / 2, f["stem_id"] / 2, f["wall"], f["h"]
    prof = np.array([(ri, 0.0), (ro, 0.0), (ro, s0), (f["flange_d"] / 2, s0), (f["flange_d"] / 2, s1), (ro + w, s1),
                     (f["cone_r"] + w, top - f["band_h"]), (f["band_d"] / 2, top - f["band_h"]),
                     (f["band_d"] / 2, top), (f["cone_r"], top), (ri, s1), (ri, 0.0)])
    line = pv.PolyData(np.c_[prof[:, 0], np.zeros(len(prof)), prof[:, 1]],
                       lines=np.r_[len(prof), np.arange(len(prof))])
    body = line.extrude_rotate(resolution=48, capping=False).triangulate().clean()
    band = pv.Cylinder(center=(0, 0, top - f["band_h"] / 2), direction=(0, 0, 1), radius=f["band_d"] / 2 + 0.3,
                       height=f["band_h"] - 1.0, resolution=48, capping=False).triangulate()
    for m in (body, band):
        m.clear_data()
    return {"body": body, "band": band}


def _ring(x, y, z1) -> pv.PolyData:
    """A funnel seat: a ring RING["od"]/RING["id"] with its top at z1, centred on (x, y)."""
    r = pv.Disc(center=(0, 0, 0), inner=RING["id"] / 2, outer=RING["od"] / 2, c_res=40).extrude(
        (0, 0, -RING["t"]), capping=True).triangulate()
    return r.translate((x, y, z1), inplace=False)


def funnel_stand(n: int = 4, pitch: float = 64.0) -> tuple[pv.PolyData, list[np.ndarray]]:
    """Ours: a printed stand on tray B for the n funnels, in a row along x: each stands in a tube by its flange, its
    stem in the tube's bore (the tine's ring's: 0.75 mm round the stem). A level gripper coming from -y and closing
    along x takes one by its band: the next funnels' bands are 46.7 mm from its axis, clear of the open pads (46 mm
    apart). -> (mesh, the funnels' stem-tip points), stand frame (z from the tray)."""
    base = _box(-n * pitch / 2 - 6, n * pitch / 2 + 6, -18.0, 18.0, 0.0, 6.0)
    z1 = 6.0 + 42.0                                       # the tubes' top, where the flanges rest: the bands 61.5 mm
    #                                                       up, so a level gripper's body clears the tray
    parts = [base]
    seats = []
    for i in range(n):
        x = -n * pitch / 2 + pitch * (i + 0.5)
        tube = pv.Disc(center=(0, 0, 0), inner=RING["id"] / 2, outer=RING["od"] / 2, c_res=40).extrude(
            (0, 0, z1 - 6.0), capping=True).triangulate().translate((x, 0.0, 6.0), inplace=False)
        parts.append(tube)
        seats.append(np.array([x, 0.0, z1 - FUNNEL["stem_l"]]))
    m = pv.merge(parts)
    m.clear_data()
    return m, seats


# ----------------------------------------------------------------------------------- ours: the dose post (round 14's)
_R: dict = {}


def nest_ring_r(kind: str) -> tuple[float, float]:
    """The nest ring's inner and outer radius for a vessel kind."""
    r = (CUP_D / 2) if kind == "cup" else VIAL_R
    return r + NEST_CLEAR, r + NEST_CLEAR + NEST_RING_T


def post_meshes(kind: str = "vial") -> dict[str, pv.PolyData]:
    """Ours: the dose post on the pan, rig frame. "foot": a printed foot and hub; "tube": the 16 mm carbon-fibre tube;
    "nest": the disc on top, its ring round the vessel's foot (a 1 mm 45° lead-in at its mouth) and the two grooves the
    tines drop into, open to -y (where the shuttle comes from) and running 2 mm past the tines' tips. CadQuery for the
    nest, tessellated once per kind."""
    key = ("post", kind)
    if key in _R:
        return {k: v.copy() for k, v in _R[key].items()}
    import cadquery as cq
    from props import _cq_mesh
    s = seat_z_of(kind)
    ri, ro = nest_ring_r(kind)
    disc_r = ro + 0.5
    z0 = s - NEST_DISC_T
    nest = cq.Workplane("XY").circle(disc_r).extrude(NEST_DISC_T).translate((0, 0, z0))
    ring = cq.Workplane("XY").circle(ro).circle(ri).extrude(NEST_RING_H).translate((0, 0, s))
    nest = nest.union(ring)
    lead = cq.Solid.makeCone(ri, ri + NEST_LEAD + 0.3, NEST_LEAD + 0.3, pnt=cq.Vector(0, 0, s + NEST_RING_H - NEST_LEAD),
                             dir=cq.Vector(0, 0, 1))
    nest = nest.cut(cq.Workplane("XY").add(lead))
    for sx in (-1, 1):
        a, b = sorted((sx * GROOVE_X[0], sx * GROOVE_X[1]))
        g = cq.Workplane("XY").box(b - a, disc_r + TINE_TIP + 2.0 + 2.0, GROOVE_D + NEST_RING_H + 1.0, centered=False)
        nest = nest.cut(g.translate((a, -disc_r - 2.0, s - GROOVE_D)))
    out = {"nest": _cq_mesh(nest.val(), 0.15)}
    foot_top = PAN_TOP + 2.0
    prof = np.array([[0.0, PAN_TOP], [FOOT_D / 2, PAN_TOP], [FOOT_D / 2, foot_top],
                     [POST_HUB[0] / 2, foot_top], [POST_HUB[0] / 2, foot_top + POST_HUB[1] - 3.0],
                     [POST_HUB[0] / 2 - 3.0, foot_top + POST_HUB[1]], [0.0, foot_top + POST_HUB[1]]])
    line = pv.PolyData(np.c_[prof[:, 0], np.zeros(len(prof)), prof[:, 1]], lines=np.r_[len(prof), np.arange(len(prof))])
    out["foot"] = line.extrude_rotate(resolution=56, capping=False).triangulate().clean()
    out["tube"] = pv.Cylinder(center=(0, 0, (foot_top + POST_HUB[1] + z0) / 2), direction=(0, 0, 1), radius=POST_D / 2,
                              height=z0 - foot_top - POST_HUB[1] + 0.5, resolution=40).triangulate()
    for k in out:
        out[k] = out[k].translate((*PAN_XY, 0.0), inplace=False)
        out[k].clear_data()
    _R[key] = out
    return {k: v.copy() for k, v in out.items()}


def shuttle_meshes(kind: str = "vial", tine: bool = False) -> dict[str, pv.PolyData]:
    """Ours: the vessel shuttle, drawn with the vessel over the nest, carrying. "fixed": its rail on the bench outside
    the -y panel; "carriage": the carriage and the column (they move along y); "fork": the Z stage's block, the arm and the
    two tines (along y and z). `tine`: the funnel's upper tine, "tine": a bracket round the cup's +x side to a post
    (POST_OFF), and a bar to a ring that the funnel's flange rests on, its tip FUNNEL_CARRY_GAP over the cup's rim."""
    x = float(PAN_XY[0])
    yv = float(PAN_XY[1])
    zf = seat_z_of(kind) + SEAT_LIFT                      # the tines' top, carrying
    yc = yv - COL_BACK                                    # the column's axis
    rail = _box(x - 12, x + 12, RAIL[0], RAIL[1], 0.0, 12.0)
    carriage = _box(x - 16, x + 16, yc - 20, yc + COL / 2, 12.0, 30.0).merge(
        _box(x - COL / 2, x + COL / 2, yc - COL / 2, yc + COL / 2, 30.0, COL_TOP))
    root_end = yv - nest_ring_r(kind)[1] - 3.0            # the arm's solid root stops short of the nest's disc
    cl = COL / 2 + 0.5                                    # the Z stage's bore round the column: 0.5 mm a side
    y0b, y1b, z0b, z1b = yc - cl - 3.0, yc + cl + 2.0, zf - 24.0, zf + 2.0
    block = _box(x - 10, x - cl, y0b, y1b, z0b, z1b).merge(_box(x + cl, x + 10, y0b, y1b, z0b, z1b)).merge(
        _box(x - cl, x + cl, y0b, yc - cl, z0b, z1b)).merge(_box(x - cl, x + cl, yc + cl, y1b, z0b, z1b))
    arm = _box(x - ARM_W / 2, x + ARM_W / 2, y1b, root_end, zf - ARM_T, zf)
    fork = block.merge(arm)
    for sx in (-1, 1):
        a, b = sorted((sx * TINE_X[0], sx * TINE_X[1]))
        fork = fork.merge(_box(x + a, x + b, root_end - 1.0, yv + TINE_TIP, zf - TINE_T, zf))
    out = {"fixed": rail, "carriage": carriage, "fork": fork}
    if tine:
        px, py = x + POST_OFF[0], yv + POST_OFF[1]
        zt = zf + CUP_L + FUNNEL_CARRY_GAP + FUNNEL["stem_l"]       # the ring's top: the funnel's flange rests on it
        yb = yv - 20.0
        brk = _box(x + ARM_W / 2, px + 3, yb - 3, yb + 3, zf - ARM_T, zf).merge(
            _box(px - 3, px + 3, yb - 3, py + 3, zf - ARM_T, zf))
        post = _box(px - 3, px + 3, py - 3, py + 3, zf, zt)
        bar = _box(x - 3, px + 3, py - 3, py + 3, zt - RING["t"], zt).merge(
            _box(x - 3, x + 3, yv + RING["od"] / 2 - 1.0, py + 3, zt - RING["t"], zt))
        out["tine"] = brk.merge(post).merge(bar).merge(_ring(x, yv, zt))
    for m in out.values():
        m.clear_data()
    return out


def shutter_meshes() -> dict[str, pv.PolyData]:
    """Ours: the shutter over the notch in the balance's -y door ("pane", clear), its carrier from a slide on the bench
    beside the balance ("carrier"), drawn shut, and the slide ("rail")."""
    S = SHUTTER
    x0, x1 = S["x"]
    y0, y1 = S["y"]
    z0, z1 = S["z"]
    pane = _box(x0, x1, y0, y1, z0, z1)
    carrier = _box(x1 - 8.0, x1, y0 - 6.0, y0, 12.0, z0 + 10.0).merge(
        _box(x1 - 16.0, x1 + 8.0, -112.0, -100.0, 6.0, 14.0))
    rail = _box(x0 - 4.0, x1 + S["slide"] + 16.0, -110.0, -102.0, 0.0, 6.0)
    out = {"pane": pane, "carrier": carrier, "rail": rail}
    for m in out.values():
        m.clear_data()
    return out


# --------------------------------------------------------------------------------- the rig's meshes, tessellated once
def _sources_hash() -> str:
    """The tessellation cache's key: v12's and the vendor helpers' sources and what in this file shapes the meshes (not
    the whole file, so the lab's own parts, drawn fresh every run, can change without re-tessellating the rig)."""
    import inspect
    h = hashlib.sha256()
    for f in sorted(V12.glob("*.py")) + sorted(VENDOR.glob("*.py")):
        h.update(f.read_bytes())
    h.update(repr((sorted(SKIP), FINE, COARSE, sorted(BUDGET.items()))).encode())
    for fn in (_tess, _keys, part_meshes):
        h.update(inspect.getsource(fn).encode())
    return h.hexdigest()[:12]


def _tess(shape, tol: float) -> pv.PolyData:
    verts, tris = shape.tessellate(tol, 0.35)
    if not tris:
        return pv.PolyData()
    pts = np.array([(v.x, v.y, v.z) for v in verts], float)
    faces = np.hstack([[3, *t] for t in tris])
    return pv.PolyData(pts, faces).clean()


def _keys(pl) -> list[str]:
    return sorted({p.key for p in pl} - SKIP)


def part_meshes() -> dict[str, pv.PolyData]:
    """Every unique part, tessellated once in its own frame and cached; ours cut fresh: the port in the -y panel and
    the notch in the balance's -y door."""
    cache = HERE / ".cache" / f"carousel12_{_sources_hash()}.pkl"
    if cache.exists():
        out = pickle.loads(cache.read_bytes())
    else:
        cache.parent.mkdir(exist_ok=True)
        out = {}
        keys = set(_keys(CL.placements(CL.State(ext=0.0, beaker=False)))) | set(
            _keys(CL.placements(CL.State(ext=DOCK_EXT, tilt=TILT, beaker=False))))
        for key in sorted(keys):
            tol = 0.15 if key.startswith(FINE) else 0.8 if key.startswith(COARSE) else 0.4
            m = _tess(CL.shape(key), tol)
            n = BUDGET.get(key)
            if n and m.n_cells > n:              # threads and chain links: far more triangles than show at this scale
                m = m.triangulate().decimate_pro(1 - n / m.n_cells, preserve_topology=False).clean()
            out[key] = m
        tmp = cache.with_suffix(f".{os.getpid()}.part")
        tmp.write_bytes(pickle.dumps(out))
        tmp.replace(cache)
    out["panel_side"] = _cut(out["panel_side"], "panel_side", PORT[:2], (-400.0, 0.0), PORT[2:])
    out["bal11_door_left"] = _cut(out["bal11_door_left"], "bal11_door_left", NOTCH[:2], (-140.0, -60.0),
                                  (NOTCH[2], 400.0))
    return out


def _cut(m: pv.PolyData, key: str, xs, ys, zs) -> pv.PolyData:
    """Part `key`'s mesh with the world box xs x ys x zs cut out of it, in the part's own frame."""
    M = next(p.M for p in CL.placements(CL.State(ext=0.0, beaker=False)) if p.key == key)
    corners = np.array([[x, y, z, 1.0] for x in xs for y in ys for z in zs])
    loc = (np.linalg.inv(M) @ corners.T).T[:, :3]
    lo, hi = loc.min(0), loc.max(0)
    return m.clip_box((lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), invert=True).extract_surface(
        algorithm="dataset_surface").triangulate().clean()


BOARD_AT = (-530.0, -360.0)     # the electronics board's corner (min x, min y), rig frame: on tray B, left of the
#                                 rig, behind the cup rack


def board_move(pl, parts) -> np.ndarray:
    """The rig's electronics board stands on the bench beside the frame in powder-doser; on tray B it lies left of
    the rig, turned 90° (its long side along the tray's depth), its corner at BOARD_AT."""
    Rz = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], float)
    pts = np.vstack([parts[p.key].points @ p.M[:3, :3].T + p.M[:3, 3] for p in pl if p.group == "elec"]) @ Rz.T
    M = np.eye(4)
    M[:3, :3] = Rz
    M[:3, 3] = np.array([BOARD_AT[0] - pts[:, 0].min(), BOARD_AT[1] - pts[:, 1].min(), 0.0])
    return M


def _alpha(key: str) -> float:
    if key in GLASSY:
        return next(a for k, a in GLASS_ALPHA.items() if key.startswith(k))
    return 1.0


TOP_Z = float(CP.Z_TOP_RAIL + CP.EXT)               # 752.5: the top rails' top face


def lowered(pl, top=False):
    """v5 needed its top panel laid on its rails to pass the Shuttle's opening; v12 is 762 mm tall and doesn't."""
    return pl


_ALIAS = {"shield_door": "door"}   # round 14's name for the door the shuttle passes (upkeep_clip.py still uses it)


class Carousel:
    """The rig as a handful of actors (one per colour) in Scene group `group`; ``set(**state)`` re-poses every
    instance from ``layout.placements`` and rewrites the actors' points. State: v12's own shift (links), ext (mm, 0
    parked .. DOCK_EXT docked), tilt (deg), spin (rad), tap, magnet_on; ours: door (0 shut .. 1 open: the shutter over
    the notch in the balance's -y door; ``shield_door`` is accepted for it), shuttle (0 in over the nest .. 1 at the
    hand-over), fork (0 carrying .. 1 dropped)."""

    def __init__(self, sc, group: str, prefix: str = "md", highlight: int | None = None, funnel=None, tine=None,
                 **state):
        """`highlight`: a module (0-based) whose plate and cap are drawn green, as powder-doser's own movie marks one.
        `tine`: draw the shuttle's upper tine for a funnel (default: when `funnel` is given). `funnel`: None, or the
        colour of a funnel drawn on that tine (the chapters that swap funnels draw their own)."""
        self.sc, self.group = sc, group
        self.station = STATION
        self.nest = NEST
        self.tine = (funnel is not None or TINE) if tine is None else bool(tine)
        self.seat_z = seat_z_of(self.nest)
        self.skip = set(SKIP)
        self.parts = part_meshes()
        self.state = dict(shift=0.0, ext=0.0, tilt=0.0, spin=0.0, tap=0.0, magnet_on=False, door=0.0, shuttle=1.0,
                          fork=0.0)
        self.state.update(self._names(state))
        pl = self._pl()
        self.keys = [p.key for p in pl]
        self.board = board_move(pl, self.parts)
        groups: dict[tuple, list[int]] = {}
        for i, p in enumerate(pl):
            if p.key in self.skip:
                continue
            hl = highlight is not None and p.module == highlight
            col = HIGHLIGHT if (hl and p.key in HL_KEYS) else p.color
            groups.setdefault((tuple(round(c, 3) for c in col), _alpha(p.key), hl, p.module >= 0), []).append(i)
        self.actors = []
        self.others = []                 # actors of the modules and carriages other than the highlighted one
        self.glass = []
        for j, ((col, a, hl, rides), idx) in enumerate(sorted(groups.items())):
            name = f"{prefix}/c{j}"
            if rides and not hl and highlight is not None:
                self.others.append(name)
            polys, n0, slices = [], 0, []
            for i in idx:
                m = self.parts[pl[i].key]
                slices.append((i, n0, n0 + m.n_points))
                polys.append(m)
                n0 += m.n_points
            mesh = pv.merge(polys, merge_points=False) if len(polys) > 1 else polys[0].copy()
            spec = 0.6 if col in ((0.62, 0.64, 0.67), (0.8, 0.82, 0.85)) or a < 1 else 0.3
            sc.add(name, mesh, col, group, specular=spec, opacity=a)
            if a < 1:
                self.glass.append(name)
            self.actors.append((name, mesh, slices))
        self.prefix = prefix
        self.fork_group = f"{group}_fork"
        self.carriage_group = f"{group}_shcarr"
        self.door_group = f"{group}_shutter"
        # ours: the dose post and nest, the shuttle (carriage and column; the fork and its tines), the shutter
        pm = post_meshes(self.nest)
        sc.add(f"{prefix}/ours_post_foot", pm["foot"], OURS, group, specular=0.3)
        sc.add(f"{prefix}/ours_post_tube", pm["tube"], (0.10, 0.10, 0.11), group, specular=0.5)
        sc.add(f"{prefix}/ours_post_nest", pm["nest"], OURS, group, specular=0.3)
        sm = shuttle_meshes(self.nest, tine=self.tine)
        sc.add(f"{prefix}/ours_shuttle_rail", sm["fixed"], OURS_DARK, group, specular=0.4)
        sc.add(f"{prefix}/ours_shuttle_carriage", sm["carriage"], OURS_DARK, self.carriage_group, specular=0.4)
        sc.parent[self.carriage_group] = group
        sc.add(f"{prefix}/ours_shuttle_fork", sm["fork"], OURS, self.fork_group, specular=0.3)
        if self.tine:
            sc.add(f"{prefix}/ours_shuttle_tine", sm["tine"], OURS, self.fork_group, specular=0.3)
        sc.parent[self.fork_group] = group
        sh = shutter_meshes()
        sc.add(f"{prefix}/ours_shutter_rail", sh["rail"], OURS_DARK, group, specular=0.4)
        sc.add(f"{prefix}/ours_shutter", sh["pane"], OURS_GLASS, self.door_group, specular=0.6, opacity=0.30)
        self.glass.append(f"{prefix}/ours_shutter")
        sc.add(f"{prefix}/ours_shutter_carrier", sh["carrier"], OURS, self.door_group, specular=0.3)
        sc.parent[self.door_group] = group
        if funnel is not None:                # a funnel on the upper tine, drawn with the fork
            fm = funnel_meshes()
            tip = funnel_tip_at(0.0, 0.0)
            sc.add(f"{prefix}/funnel", fm["body"].translate(tip, inplace=False), (0.93, 0.93, 0.91), self.fork_group,
                   specular=0.3)
            sc.add(f"{prefix}/funnel_band", fm["band"].translate(tip, inplace=False), tuple(funnel), self.fork_group,
                   specular=0.2)
        self._last: list | None = None
        self.set()

    @staticmethod
    def _names(kw: dict) -> dict:
        out = {}
        for k, v in kw.items():
            if k in ("top_door", "side_door"):          # v5's balance doors: v12's stay shut (ours: the shutter)
                continue
            out[_ALIAS.get(k, k)] = v
        return out

    def reparent(self, group: str, parent: str) -> None:
        """Move Scene group `group` under `parent`, keeping where it is in the world (a vessel set down by the fork,
        or taken up by it)."""
        sc = self.sc
        M = sc.world(group)
        sc.parent[group] = parent
        sc.gmat[group] = np.linalg.inv(sc.world(parent)) @ M

    def vessel_world(self, shuttle: float | None = None, fork: float | None = None) -> np.ndarray:
        """World position of a vessel's base on the fork (now, or at the given shuttle and fork states)."""
        s = self.state["shuttle"] if shuttle is None else shuttle
        f = self.state["fork"] if fork is None else fork
        return (self.sc.world(self.group) @ np.r_[vessel_at(self.nest, s, f, self.seat_z), 1.0])[:3]

    def _pl(self):
        s = self.state
        st = CL.State(shift=s["shift"], ext=s["ext"], tilt=s["tilt"], spin=s["spin"], tap=s["tap"],
                      magnet_on=s["magnet_on"], beaker=False)
        return CL.placements(st)

    def set(self, **kw):
        self.state.update(self._names(kw))
        pl = self._pl()
        keys = [p.key for p in pl]
        if keys != self.keys:            # a spring swaps for its compressed self (SAME_PART)
            bad = [(x, y) for x, y in zip(keys, self.keys) if x != y and not any({x, y} <= fam for fam in SAME_PART)]
            assert len(keys) == len(self.keys) and not bad, f"the rig's instance list changed with its state: {bad[:3]}"
        Ms = [p.M if p.group != "elec" else self.board @ p.M for p in pl]
        last, self._last = self._last, Ms
        st = self.state
        self.sc.gmat[self.door_group] = _T((SHUTTER["slide"] * st["door"], 0.0, 0.0))
        off = fork_offset(self.nest, st["shuttle"], st["fork"])
        self.sc.gmat[self.carriage_group] = _T((0.0, off[1], 0.0))
        self.sc.gmat[self.fork_group] = _T(off)
        for name, mesh, slices in self.actors:
            if last is not None and all(np.array_equal(Ms[i], last[i]) for i, _, _ in slices):
                continue                     # nothing of this actor moved: keep its mesh (and its BVH in collide.py)
            pts = np.empty((mesh.n_points, 3))
            for i, a, b in slices:
                M = Ms[i]
                local = self.parts[self.keys[i]].points         # (a spring keeps its first mesh: 6 mm, unseen)
                pts[a:b] = local @ M[:3, :3].T + M[:3, 3]
            mesh.points = pts
            self.sc.set_mesh(name, mesh)

    # --------------------------------------------------------------------------------------- moves
    def ghost(self, a1: float):
        """An update(u) that fades the other modules and their carriages to opacity a1 (1: solid)."""
        a0 = {n: self.sc.base_alpha[n] for n in self.others}

        def up(u):
            for n in self.others:
                self.sc.base_alpha[n] = a0[n] + (a1 - a0[n]) * u
        return up

    def to(self, **target):
        """An update(u) that eases the state from now to `target` (numbers only; flags switch at the start)."""
        target = self._names(target)
        start = {k: self.state[k] for k in target}

        def up(u):
            kw = {}
            for k, v in target.items():
                kw[k] = v if isinstance(v, bool) else start[k] + (v - start[k]) * u
            self.set(**kw)
        return up

    def index_to(self, module: int):
        """Chain shift that brings `module` (0-based) to the station, the way the rig runs, from the current shift."""
        cur, n_links = self.state["shift"], CP.N_LINKS
        # carriage k sits at the station when MODULE_LINKS * k + shift = 0 (mod N_LINKS): shift 0 has carriage 1 there
        if DIRN < 0:
            return cur - (MODULE_LINKS * module + cur) % n_links
        return cur + (-MODULE_LINKS * module - cur) % n_links

    def exit_point(self) -> np.ndarray:
        """Auger outlet at the station, rig frame, at the current tilt (on the hinge axis: it doesn't move)."""
        return np.asarray(CL.exit_point(self.state["tilt"]), float)


def vial_seat(kind: str = "vial") -> np.ndarray:
    """Base centre of the vessel (the vial, or a charge cup) in the nest on our dose post, rig frame."""
    return np.array([PAN_XY[0], PAN_XY[1], seat_base_z(kind)])


if __name__ == "__main__":
    import time
    t0 = time.time()
    m = part_meshes()
    print(len(m), "parts,", sum(x.n_cells for x in m.values()), "triangles, %.1f s" % (time.time() - t0))
    pl = CL.placements(CL.State(ext=0.0, beaker=False))
    print(len(pl), "instances,", sum(m[p.key].n_cells for p in pl if p.key not in SKIP), "triangles placed")
    t0 = time.time()
    for _ in range(5):
        CL.placements(CL.State(ext=5.0, tilt=12.0, beaker=False))
    print("placements: %.3f s each" % ((time.time() - t0) / 5))
    pts = np.vstack([m[p.key].points @ p.M[:3, :3].T + p.M[:3, 3] for p in pl if p.key not in SKIP and m[p.key].n_points
                     and p.group != "elec"])
    print("pan", PAN_XY, "exit", np.round(CL.exit_point(TILT), 1), "rig bounds", np.round(pts.min(0)), np.round(pts.max(0)))
    for k in ("cup", "vial"):
        print(k, "path", _path_pts(k), "weigh_at %.3f" % weigh_at(k), "hand", np.round(vessel_at(k, 1.0), 1),
              "seat", seat_z_of(k), "rim dosing %.1f" % (seat_z_of(k) + VESSEL_H[k]))
    print("funnel: tip over the cup's rim %.1f, rim %.1f, fall from the exit %.1f mm" % (
        FUNNEL_GAP, SEATS["cup"] + CUP_L + FUNNEL_GAP + FUNNEL["h"], EXIT_Z - (SEATS["cup"] + CUP_L + FUNNEL_GAP + FUNNEL["h"])))
