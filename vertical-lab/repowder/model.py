"""CadQuery model of BYU's AMAZEMET rePowder induction atomizer, for the 3-D step animations.

Every part is a named CadQuery solid with a colour, placed where it sits in the assembled
machine (millimetres, z up from the floor, the operator stands at -y). ``parts()`` returns them;
``meshes()`` tessellates them into PyVista meshes (whole, and halved at y = 0 for cutaways),
cached in ``.cache/`` because the CadQuery build takes about a minute.

The crucible, sealing rod, adapter, holder arm and coil are copied from #222's
``atomizer-charge/cad/charge_cad.py`` (crucible scaled from Indutherm's GU500 section to
AMAZEMET's quoted 225 cm3). Everything else is proportioned from the training-video frames in
``../keyframes`` and the vendor numbers in #222's ``repowder-reference/README.md``: see the
"measured vs. assumed" table in README.md.

    python model.py      # builds and caches the meshes, prints the part list
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pickle
from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cache"

# ------------------------------------------------------------- dimensions: dims.json (PR 318, 2026-12-31)
# The dimensions Audrey's readings (Dec 29) and the Dec 4 calipers touch, and the main ones from the videos, are in
# dims.json, each with its source and status (measured, video, vendor or assumed); open readings are marked open.
# Positions there are in Mark A's frame (the floor under the cone's axis, same axes as here): MARK_A is that origin in
# this model's frame, so x_model = x_A + MARK_A[0]. The next readings are an edit there (then check_dims.py).
DIMS_PATH = HERE / "dims.json"
_DIMS_FILE = json.loads(DIMS_PATH.read_text())
DIMS = _DIMS_FILE["dims"]
MARK_A = np.array(_DIMS_FILE["frame"]["mark_a_in_model"]["value"], float)


def dim(key: str):
    """A value from dims.json: a float, or a tuple of floats."""
    v = DIMS[key]["value"]
    return tuple(float(x) for x in v) if isinstance(v, list) else float(v)


def ax(x_a: float) -> float:
    """x in Mark A's frame -> x in this model's frame."""
    return float(x_a) + float(MARK_A[0])

# ------------------------------------------------------------------------------------------ colours
STEEL = (0.78, 0.79, 0.81)
STEEL_DK = (0.58, 0.60, 0.63)
BLUE = (0.08, 0.24, 0.62)
GRAPHITE = (0.18, 0.18, 0.20)
COPPER = (0.78, 0.45, 0.25)
TITANIUM = (0.66, 0.64, 0.60)
INSUL = (0.95, 0.94, 0.90)
BLACK = (0.07, 0.07, 0.08)
SCREEN = (0.04, 0.06, 0.09)
FLANGE = (0.33, 0.34, 0.37)
GLASS = (0.62, 0.83, 0.94)
LCD = (0.25, 0.55, 0.95)
PANEL = (0.95, 0.95, 0.96)
YELLOW = (0.98, 0.80, 0.10)
RED = (0.80, 0.10, 0.08)
ORING = (0.15, 0.40, 0.85)
BRASS = (0.80, 0.65, 0.32)
ALU = (0.70, 0.72, 0.75)          # cold aluminium charge
CERAMIC = (0.93, 0.92, 0.88)
ARGON_BOTTLE = (0.30, 0.42, 0.36)
PUMP = (0.30, 0.36, 0.44)
HX = (0.90, 0.91, 0.92)
FLOOR = (0.955, 0.955, 0.96)
FRAME = (0.25, 0.26, 0.28)
GREEN = (0.10, 0.55, 0.25)
CARBON = (0.13, 0.13, 0.15)       # carbon-fibre plate
W_ALLOY = (0.47, 0.48, 0.51)      # tungsten-alloy (W-Ni-Fe) upper sonotrode
WATER_IN, WATER_OUT = (0.15, 0.35, 0.85), (0.85, 0.20, 0.15)
ARGON_LINE = (0.10, 0.62, 0.35)
AIR_LINE = (0.35, 0.72, 0.95)
VAC_LINE = (0.45, 0.46, 0.50)

# ----------------------------------------------------------------- crucible (from #222, documented)
CRUCIBLE_ID = 57.1
BORE_STRAIGHT = 81.1
FLOOR_CONE_H = 20.5
CRUCIBLE_WALL = 9.1
CRUCIBLE_BOTTOM = 13.7
POUR_HOLE_D = 6.9
SEALING_ROD_D = 12.6
ROD_ADAPTER_D = 21.7
ROD_ADAPTER_ABOVE_RIM = 18.3
ARM_ABOVE_RIM = 88.7                # #222 had 46.8; the frames (T4 2:14, 4:28) show the lever well clear of the deck
ARM_D = 16.0
COIL_RADIUS, COIL_TUBE_D, COIL_PITCH = 64.0, 8.0, 12.5   # inner r 60: the thick side insulation (T1 37:21) fits inside
COIL_Z0, COIL_Z1 = -28.0, 72.0

# --------------------------------------------------------------- machine layout (see README: measured vs. assumed)
# Envelope 1000 W x 800 D x 1600 H (O&MM), feet 714 x 600 (Facility Guide); proportions measured off the training
# videos (720p frames) and AMAZEMET's 2025-26 renders, scaled to those numbers.
Z_PLATFORM = dim("furnace.platform_z")   # the chamber's top plate; the furnace stands on it (1130, 1150)
BODY_R, BODY_TOP = dim("furnace.body_r"), dim("furnace.body_top")   # "BLUE POWER" furnace body (135, 1345)
Z_CR = dim("furnace.crucible_datum_z")   # crucible datum: where the straight bore meets the floor cone (1219.2)
RIM = Z_CR + BORE_STRAIGHT
CRUCIBLE_BASE = Z_CR - FLOOR_CONE_H - CRUCIBLE_BOTTOM
HOOD_Z0, HOOD_H1, HOOD_H2 = BODY_TOP, 55.0, 126.0
# the lid: a cast shell, round at the front left, square over the housing's flat on the right, hinged at the BACK
# (T4 1:53, 2:28, 5:08: open, it stands up behind the furnace). Fitted with register.py.
LID = dict(r=140.0, r1=45.0, ext=160.0, h1=55.0, h2=126.0, wall=5.0, hinge_off=14.0, latch_x=72.0, latch_len=156.0, cabinet_x=192.0)
# ext 160 (was 190, #327's fit): turned onto the machine (LID_TURN_DEG), the lid's square side faces the blue cabinet,
# whose face the videos put at y = 165; 190 put the lid and the housing 25 mm into it. Audrey measured that face at
# 148 (Dec 29), so the lid's back (160) and the housing now overlap it by 12 and 6 mm: listed in
# notes/repowder_readings.md, not hidden by moving either
HOOD_R0, HOOD_R1 = LID["r"], LID["r1"]
LID_OPEN_DEG, LATCH_OPEN_DEG, BOLT_TRAVEL = 105.0, 150.0, 60.0
# the latch, third pass (notes/repowder_refine.md, T4 5:29.5-5:41): the lever pivots at its TOP, on a base plate
# just under the seam, and hangs down flat over the base; the wire loop has its own pivot on the lever's flanges and
# its own joint ('loop', a child of 'latch'). Over-centre geometry (ours, assumed): the loop's pivot sits 4 mm
# inboard of and 16 mm under the lever's pivot, so the loop's pull holds the lever shut against the base, and the
# lever passes dead centre about 19 deg out (latch_toggle()). LATCH_OPEN_DEG: the lever stood up and out, ~150 deg
# (T4 5:32-5:34, not measured). LOOP_OPEN_DEG: the loop lifted off the keeper's lip and let fall, dangling.
LOOP_OPEN_DEG = 180.0
LATCH_PIVOT_DROP = 14.0      # the lever's pivot under its top end
LOOP_DROP, LOOP_INBOARD = 16.0, 4.0   # the loop's pivot under, and inboard of, the lever's pivot
KEEPER_LIP_OUT = 7.0         # the keeper's bent lip, out from the lid's face, where the loop's cross bar hooks
LID_PARTS = ("hood", "hood_window", "hood_window_plate", "hood_hot_label", "hood_knob", "hood_hinge_leaf",
             "latch_keeper")
# The lid assembly (lid, hinge, the housing's square flat, the latch, the keeper, the bolt) is built in its own frame,
# where the hinge is at the back (+y), the knob and latch at the front (-y) and the window on the left facet, as #327
# read the training video, and then turned LID_TURN_DEG about the furnace axis. #353 (2026-11-19) turned it 90 deg:
# opened about a back hinge the lid runs into the blue cabinet (its face 11 mm behind the hinge: the hinge leaf at
# ~5 deg, the shell at ~30 deg), and DAL PR 189's measurements put the hinge on the LEFT ("the lid's swing, up and
# over to the left, ~105 deg"), the window (60 x 64 mm glass-ceramic in a plate with 8 screws) on the FRONT facet and
# the knob to its right (frames DWH1CEygsTI 25:40, 2wMgeI-E7zw 10:00; notes/atom_cameras.md). Turned, the housing's
# square flat faces the cabinet and the pneumatic bolt runs back into the cabinet, as it must. The functions below
# (facet_plane, knob_centre, hinge_point, latch_geom, joints) answer in the turned frame; turned=False gives the
# lid's own frame.
LID_TURN_DEG = 90.0
LID_WINDOW = dict(w=60.0, h=64.0, s=0.47, plate_w=112.0, plate_h=105.0, plate_t=4.0)   # DAL PR 189 (+-12 mm)
_TC, _TS = math.cos(math.radians(LID_TURN_DEG)), math.sin(math.radians(LID_TURN_DEG))
LID_TURN_T = np.array([[_TC, -_TS, 0, 0], [_TS, _TC, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)


def lid_turn(pt) -> np.ndarray:
    """A point in the lid assembly's own frame -> the model frame."""
    v = np.asarray(pt, float)
    return np.array([_TC * v[0] - _TS * v[1], _TS * v[0] + _TC * v[1], v[2]])


def lid_turn_vec(v) -> np.ndarray:
    """A direction in the lid assembly's own frame -> the model frame."""
    return lid_turn(v)


HINGE = lid_turn([0.0, HOOD_R0 + 14.0, BODY_TOP + 6.0])   # a point on the lid's hinge axis (along y), left of the lid
ARM_ANGLE = 0.0                      # sealing-rod lever post: on the right of the deck (T4 1:50, 4:28)
ARM_DIR = np.array([math.cos(math.radians(ARM_ANGLE)), math.sin(math.radians(ARM_ANGLE)), 0.0])
POST_R = 112.0                       # the lever pivots on top of the post, about a horizontal axis, and swings up
ARM_RAISED = 95.0                    # degrees: past vertical, clear of everything that goes into the furnace
ARM_W = 12.0                         # the lever is a flat bar ARM_W wide and ARM_D tall
SLUG_D, SLUG_L, SLUG_R = 17.0, 100.0, 20.0
SLUG_ANGLES = (70.0, 145.0, 220.0, 295.0)         # clear of the lever, which lies along +x over them
TC_ANGLE = 40.0                      # thermocouple: back right (Video 8, 4:10-4:35)
TC_PLUG_ANGLE, TC_PLUG_R = 52.0, 106.0              # its plug on the deck, behind the lever post

# chamber ("aus500" housing): D-shaped in plan (flat front and back, half-round right end), its left wall vertical for
# the top half, then the underside slopes down to the right at 45 deg to a narrow round bottom under the rounded end
# The left face is 115 mm from the furnace axis and the chamber 240 deep: with the plate 186 mm in from a face 170 mm
# out (draft 3), the door could not swing open with the stack in it, as it does in T5 25:00 and T7 45:00 (see README).
# Audrey (Dec 29): the front face 120 ahead of the cone's axis and the underside 425 up (179 above the KF face), both
# measured; the left face, the rounded end, the top and the 45 deg slope are the videos'.
# The rounded end is set by its tip (dims.json chamber.round_tip_x, open: 62 from the videos, DAL PR 647's fit to
# Audrey's photo E about 184): its center is the tip minus the radius (depth / 2).
CH_X = (ax(dim("chamber.left_x")), ax(dim("chamber.round_tip_x") - dim("chamber.depth") / 2))   # flat part (-115, 230)
CH_Y = (dim("chamber.front_y"), dim("chamber.front_y") + dim("chamber.depth"))   # (radius CH_Y[1]) centered on CH_X[1]
CH_TOP, CH_BOTTOM = dim("chamber.top_z"), dim("chamber.underside_z")   # 1130 (videos), 425 (measured; was 420)
CH_Z = (CH_BOTTOM, CH_TOP)
SLOPE_C = CH_BOTTOM + CH_X[1]        # underside plane: z = SLOPE_C - x (45 deg), meeting the round bottom at CH_X[1]
CH_RIGHT = CH_X[1] + CH_Y[1]         # rightmost point of the rounded end
CH_WALL = 4.0
CHUTE_X = float(MARK_A[0])           # the cone's axis (x, y = 0): under the rounded end; Mark A is the floor under it
# The outlet as measured (Dec 4 calipers, Dec 29 readings): a water-cooled cone hangs under the chamber, its KF-50
# flange's sealing face 246 above the floor, the cup (off since Dec 2026) on its KF clamp. Before PR 318's refinement
# the outlet was the training videos' airlock stack (a short cone 330-420, a valve, the clamp at 294, a container),
# 50 mm higher; the cup keeps that stack's parts, moved down so its clamp sits on the measured joint (CUP_PARTS).
KF_FACE = dim("cone.kf_face_z")      # 246: the cone flange's sealing face (the KF face)
KF_JOINT = KF_FACE - 2.0             # the joint's mid-plane (half the centering ring)
CHUTE_Z = (KF_FACE, CH_BOTTOM)       # the cone, from its KF face to the chamber's underside
CUP_DZ = KF_JOINT - 294.0            # -50: the videos' cup stack moved down onto the measured joint
VALVE_Z = (300.0 + CUP_DZ, 330.0 + CUP_DZ)   # the videos' valve above their clamp: not on the measured machine
CLAMP_Z = (288.0 + CUP_DZ, 300.0 + CUP_DZ)   # (238, 250): the KF clamp round the joint
CVALVE_Z = (262.0 + CUP_DZ, 288.0 + CUP_DZ)
CONT_Z = (60.0 + CUP_DZ, 262.0 + CUP_DZ)     # (10, 212)
CONT_R = 65.0
CUP_PARTS = ("valve", "valve_handle", "flange_clamp", "flange_clamp_b", "container", "container_handle",
             "splash_plate")
VIDEO_ONLY = ("valve", "valve_handle")       # the videos' valve between cone and clamp: the measured cone has none
VIEWPORT = np.array([-15.0, CH_Y[0] - 8.0, 1035.0])   # front face, top left; x, z from DAL #189 (centre 100 mm in from the left edge, z 1035 +-40)
VIEWPORT_N = np.array([-0.15, -1.0, 0.40]) / np.linalg.norm([-0.15, -1.0, 0.40])   # looks in and down at the plate

# ------------------------------------------------------------------- ultrasonic stack: sizes and set-up, in one place
# From the transducer out: transducer -> booster -> Ti sonotrode (M10 at its base; M8 and 17 mm wrench flats at its tip)
# -> double-threaded M8 connector, whose ring in the middle hides in the sonotrode's tip, so half of it is in each
# sonotrode -> the plate, slid onto the connector through an 8 mm hole about 10 mm from one end -> the upper sonotrode,
# tungsten alloy (W-Ni-Fe), screwed onto the connector and torqued against the plate (50 N m). So the plate is a cantilever
# off the stack's axis, and the upper sonotrode stands out past it on the side the melt lands on. Sources: T5 10:28-11:41
# and 25:56, T7 17:23 and 45:41-47:27, the Oct 2 run at 7:41, #261. Measured on the machine (#261, 8 Oct): the upper
# sonotrode (0.785 x 2.23 in), the CF and Mo plates (4.71 x 0.82 in), the hole (the plate's back end is flush with the
# sonotrodes' edge: "no overhang"), and the set-up: the plate "comes off perpendicular to the stack ... at a 45 degree
# angle", read as the stack rising at 45 deg with the plate straight down its slope (the Oct 6 viewport photo agrees).
# Still frame estimates: the plate's thickness (the Mo plate's is unknown), the Ti sonotrode below its tip, the booster,
# transducer and cover, and where the axis crosses the stream (IMPACT_Z below), which sets how far the stream falls.
STACK_ANGLE = 45.0                    # the stack comes in through the door (left wall), rising at 45 deg (#261)
PLATE_L, PLATE_W, PLATE_T = 4.71 * 25.4, 0.82 * 25.4, 2.5   # 119.6 x 20.8 (#261), CF and Mo; 2.5 thick for CF
SONO_R, SONO_FLATS = 0.785 * 25.4 / 2, 17.0   # Ti sonotrode: as wide as the upper one (the plate lines up with both)
HOLE_D, HOLE_E = 8.0, SONO_R          # the plate's hole, and its centre's distance from the plate's back end: flush
UPPER_R, UPPER_L = 0.785 * 25.4 / 2, 2.23 * 25.4   # W-Ni-Fe upper sonotrode: 19.9 across, 56.6 long (#261)
CONN_R, CONN_HALF, CONN_RING = 4.0, 12.0, 3.0   # M8 connector: each threaded half, and the 8 mm ring between them
AXIS_BEHIND = 40.0      # the axis passes this far behind (+y) the stream: inferred from the training clocking, not measured
IMPACT_Z = 981.5        # height of the plate's face where the stream lands in the training set-up (126 mm under the nozzle)


@dataclass(frozen=True)
class StackSetup:
    """How the stack is set: two things set by hand when it goes in, and where its axis is.

    clock: the plate's angle about the axis, in degrees: 0 = level, its free end towards the front of the chamber;
    90 = its free end straight down the slope. slide: mm further into the housing than in the training set-up (negative:
    pulled back). behind: how far the axis passes behind the stream (+y); the machine's, not set by hand."""
    clock: float = 0.0
    slide: float = 0.0
    behind: float = AXIS_BEHIND


SETUPS = {
    # as the lab runs it (#261, 8 Oct): the plate square to the stack and straight down its slope, the axis in the
    # stream's vertical plane, and the stack slid back until the stream clears the upper sonotrode. The stream can land
    # 68 to 108 mm from the hole (nearer, the upper sonotrode is in its way); slide = -75 lands it 75 mm from the hole,
    # 7 mm clear, with 33 mm of plate below. The stack's position is adjustable, so the slide is a choice
    "measured": StackSetup(clock=90.0, slide=-75.0, behind=0.0),
    # the training set-up, as inferred on 7 Oct before the measurements: the plate level and pointing to the front of
    # the chamber, and the axis AXIS_BEHIND behind the stream (the estimated 100 mm plate's hole-to-mid-plate distance),
    # so the stream lands 40 mm from the hole, beside the upper sonotrode (10 mm short of mid-plate on the measured plate)
    "training": StackSetup(),
    # Oct 6 (#261): the plate clocked straight down the slope, with the stack slid in far enough that the upper sonotrode
    # is under the stream. With the axis 40 mm behind the stream no clocking or slide can do that (the upper sonotrode
    # stays 30 mm to the side), so this set-up has the axis in line with the stream, which is what the photo implies
    "oct6": StackSetup(clock=90.0, slide=-31.0, behind=0.0),
}


def _setup_from_env() -> StackSetup:
    """VIZ3D_STACK: a name in SETUPS, or e.g. "clock=90,slide=-31,behind=0". Default: the measured set-up."""
    v = os.environ.get("VIZ3D_STACK", "").strip() or "measured"     # set but empty is the default too, not StackSetup()
    if v in SETUPS:
        return SETUPS[v]
    return StackSetup(**{k.strip(): float(x) for k, x in (kv.split("=") for kv in v.split(",") if kv.strip())})


SETUP = _setup_from_env()
STACK_DIR = np.array([math.cos(math.radians(STACK_ANGLE)), 0.0, math.sin(math.radians(STACK_ANGLE))])
PLATE_UP = np.array([-STACK_DIR[2], 0.0, STACK_DIR[0]])   # in the plate's plane: up its slope, towards the door
PLATE_FRONT = np.array([0.0, -1.0, 0.0])                    # in the plate's plane: level, towards the chamber's front


def plate_dirs(clock: float) -> tuple[np.ndarray, np.ndarray]:
    """(along, across): unit vectors in the plate's plane, from its hole towards its free end, and across it."""
    c = math.radians(clock)
    al = math.cos(c) * PLATE_FRONT - math.sin(c) * PLATE_UP
    return al, np.cross(STACK_DIR, al)


def tip_of(setup: StackSetup = SETUP) -> np.ndarray:
    """The Ti sonotrode's tip face on the axis, which is the plate's back face at its hole. With no slide the hole sits
    straight behind (+y) the training set-up's landing point, `behind` mm from it."""
    return np.array([0.0, setup.behind, IMPACT_Z]) - STACK_DIR * PLATE_T + STACK_DIR * setup.slide


TIP = tip_of(SETUP)                                   # the Ti sonotrode's tip face, on the axis
PLATE_ALONG, PLATE_ACROSS = plate_dirs(SETUP.clock)
PLATE_C = TIP + STACK_DIR * PLATE_T + PLATE_ALONG * (PLATE_L / 2 - HOLE_E)    # the plate's face, mid-plate
UPPER_END = TIP + STACK_DIR * (PLATE_T + UPPER_L)    # the upper sonotrode's free end, on the axis
# the housing is on the door, so it stays where the axis crosses the door plane with no slide; the stack slides in it
_TIP_HOME = tip_of(StackSetup(SETUP.clock, 0.0, SETUP.behind))
DOOR_S = (_TIP_HOME[0] - CH_X[0]) / STACK_DIR[0]    # Ti sonotrode tip to the door plane, along the axis, with no slide
PORT = _TIP_HOME - STACK_DIR * DOOR_S                 # where the axis crosses the door plane: the housing


def on_axis(s: float, tip=None) -> np.ndarray:
    """The point on the stack's axis s mm back from the Ti sonotrode's tip face."""
    return (TIP if tip is None else np.asarray(tip, float)) - STACK_DIR * s


def landing(setup: StackSetup = SETUP, slide: float = 0.0, stream_r: float = 1.4):
    """Where the stream (falling from the nozzle at x = y = 0, radius stream_r) first meets the stack, with it slid a
    further `slide` mm: (point, "plate" | "upper" | None). The upper sonotrode stands above the plate's face, so it
    is hit first wherever it is under the stream."""
    tip = tip_of(setup) + STACK_DIR * slide
    al, ac = plate_dirs(setup.clock)
    face = tip + STACK_DIR * PLATE_T
    hits = []
    # the plate's face: the stream crosses its plane once
    zf = face[2] + (STACK_DIR[0] * face[0] + STACK_DIR[1] * face[1]) / STACK_DIR[2]
    w = np.array([0.0, 0.0, zf]) - face
    if -HOLE_E <= w @ al <= PLATE_L - HOLE_E and abs(w @ ac) <= PLATE_W / 2 + stream_r:
        hits.append((zf, "plate"))
    # the upper sonotrode: the highest point of the stream inside it (widened by the stream's radius)
    z = np.linspace(NOZZLE_EXIT_Z, CH_BOTTOM, 6001)
    w = np.column_stack([np.full_like(z, -face[0]), np.full_like(z, -face[1]), z - face[2]])
    t = w @ STACK_DIR
    radial = np.sqrt(np.maximum((w * w).sum(1) - t * t, 0.0))
    inside = np.flatnonzero((t >= 0.0) & (t <= UPPER_L) & (radial <= UPPER_R + stream_r))
    if len(inside):
        hits.append((float(z[inside[0]]), "upper"))
    if not hits:
        return None, None
    zh, what = max(hits)
    return np.array([0.0, 0.0, zh]), what


# graphite nozzle holder: its threaded shank passes the furnace floor and the top plate; the thin graphite nut goes on
# from below, inside the chamber, against a graphite seal
SHANK_R, SHANK_Z0 = 12.0, 1108.0
NUT_R, NUT_Z = 30.0, (1110.0, 1122.0)          # thin: 60 x 12 mm, a few threads; the seal is above it, to the wall
NUT_PITCH = 2.0
NOZZLE_EXIT_Z = SHANK_Z0
IMPACT, IMPACT_ON = landing()   # where the stream lands with SETUP: on the plate, or on the upper sonotrode
if IMPACT is None:              # it misses the stack: say where it would have crossed the plate's level
    IMPACT = np.array([0.0, 0.0, IMPACT_Z])

DOOR_Z = (775.0, 1115.0)                        # U-shaped door: flat top, round bottom, on the vertical part of the face
DOOR_W = 236.0
DOOR_T = 16.0
DOOR_OPEN_W = DOOR_W - 24.0                     # the opening it closes
# Door hinge: BACK edge (+y). T5 24:46 (1486 s) and 27:16 (1636 s): the open leaf stands out from the opening's back edge,
# its two hinge straps (welded L brackets) on that side; DAL #189 measurements.md lists the same frames. The first
# model had it at the front edge (a guess from #261). Positive door value swings the free (front) edge out to -x.
DOOR_HINGE = np.array([CH_X[0] - DOOR_T - 4.0, DOOR_W / 2 + 10.0])
DOOR_OPEN_DEG = 100.0                           # assumed: "stands out" in T5 24:46, not a stop
DOOR_PARTS = ("door", "door_glass", "door_kf_clamp")
# Door clamps: swing bolts with black star (T) knobs, on brackets on the FRONT face near its left edge (T5 24:46 and
# 27:16 seen from the front: the top knob lies on the face to the left of the viewport hood, the lower one swung out
# to its right; DAL #189 measurements.md: "~50 mm left of the hood's left edge, on a swing bolt from a bracket on the
# front face's left edge", the second ~110 mm under the hood). Pin axis along y (the face normal; its round head
# faces the camera); closed = the rod points left (-x), through an ear on the door's front edge, its knob outside the
# ear; open = 180 deg, over the top, pointing right along the face. An earlier version of this file had the pin on the
# left face and the rod along y: the T5 27:16 fit put that knob 167 px off, this one 8. A third knob is at the door's
# bottom (T5 24:46) and is not placed: its bracket is not visible.
# The top bolt is open (dims.json door.top_bolt): the frames show its rod passing behind the port cover's left rim,
# not where its pin is or which way it opens. As drawn, its pin and bracket sit inside viewport_flange (solid to the
# face here), and check_motion.py lists that contact; DAL PR 189 found the pin's head touching its LED cover. Not moved.
DCLAMP_Z = (dim("door.top_bolt")[2], 840.0)     # DAL: top one about mid-hood (z 1035), lower one ~110 mm under the hood
DCLAMP_X = ax(dim("door.top_bolt")[0])          # pin: 10 mm inside the hood's left edge (x = -99), frame-fitted
CLAMP_REACH = 62.0                              # pin to the knob's centre: the knob sits at x = -152, outside the door's ear
CLAMP_OPEN_DEG = 180.0
CLAMP_NAMES = ("clamp0", "clamp1")
CLAMP_PTS = [np.array([DCLAMP_X, CH_Y[0] - 8.0, z]) for z in DCLAMP_Z]
CLAMP_AXES = [np.array([0.0, 1.0, 0.0])] * 2
KF_S = 36.0                                     # the door housing's KF clamp: this far back from the tube's outer end

# blue frame: the machine's own cabinet, behind the chamber, with the induction generator, PLC and pneumatics inside.
# Audrey (Dec 29): its front 148 behind the cone's axis and its underside 134 up (was 165 and 175); its sides and back
# are the videos'. The base rails: inside faces 460 left and 205 right of the axis, 92-134 up, their front ends 4 mm
# behind it (were centered at -388 and +326 from the axis, 110-175 up, ending 150 in front); the front feet under their
# front ends (photo C). Which face the 460 and 205 were measured to is open; inside faces fit the 670 mm tape.
FR_X = tuple(ax(x) for x in dim("cabinet.x"))
FR_Y = (dim("cabinet.front_y"), dim("cabinet.back_y"))
FR_Z = (dim("cabinet.underside_z"), dim("cabinet.top_z"))
RAIL_W = dim("rails.w")
RAIL_Z = dim("rails.z")
RAIL_Y0 = dim("rails.front_y")
_RAIL_IN = tuple(ax(x) for x in dim("rails.inside_x"))
FEET_X = (_RAIL_IN[0] - RAIL_W / 2, _RAIL_IN[1] + RAIL_W / 2)    # the rails' center lines, with a foot under each end
FEET_Y = dim("feet.y")
FOOT_R = dim("feet.d") / 2

# the cone's two toggle latches (green grips) on its frame's front edge, and the water couplings on its jacket
HANDLE_X = tuple(CHUTE_X + s * dim("handles.x") for s in (-1.0, 1.0))
HANDLE_Y = dim("handles.y")
HANDLE_BOTTOM = CH_BOTTOM - dim("handles.drop")            # 335 (measured: 90 under the underside)
HANDLE_PIVOT_Z = CH_BOTTOM - 26.0                          # on the latch's base, under the frame (assumed)
HANDLE_OPEN_DEG = dim("handles.open_deg")
HANDLE_NAMES = ("cone_latch_l", "cone_latch_r")
COUPLING_X = CHUTE_X + dim("couplings.edge_r") + dim("couplings.body_d") / 2   # body's axis, on the 0 deg line
COUPLING_Z = (KF_FACE - dim("couplings.bottom_below_face"), KF_FACE - dim("couplings.bottom_below_face") + 62.0)
STUB_Z = dim("couplings.stub_z")


def chamber_floor(x: float) -> float:
    """Height of the chamber's inside floor at x (the 45 deg underside, then the round bottom)."""
    return max(CH_BOTTOM + CH_WALL, SLOPE_C + CH_WALL * math.sqrt(2) - x)


def floor_z(r: float) -> float:
    """Height of the crucible's conical floor at radius r, relative to Z_CR."""
    return -(CRUCIBLE_ID / 2 - r) * FLOOR_CONE_H / (CRUCIBLE_ID / 2)


def rod_ball_z() -> float:
    r = SEALING_ROD_D / 2
    half_angle = math.atan((CRUCIBLE_ID / 2) / FLOOR_CONE_H)
    return -FLOOR_CONE_H + r / math.sin(half_angle) + 0.05


Z_ARM = RIM + ARM_ABOVE_RIM + ARM_D / 2               # the lever's centre line
PIVOT = np.array([POST_R * ARM_DIR[0], POST_R * ARM_DIR[1], Z_ARM])
LEVER_AXIS = np.array([-ARM_DIR[1], ARM_DIR[0], 0.0])  # horizontal, across the lever: raising turns it up about this


# ------------------------------------------------------------------------------------- primitives
V = cq.Vector


def box(x0, x1, y0, y1, z0, z1) -> cq.Shape:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, pnt=V(x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r) -> cq.Shape:
    """Box with its vertical edges rounded."""
    r = min(r, 0.45 * min(x1 - x0, y1 - y0))
    wp = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).edges("|Z").fillet(r)
    return wp.val().translate(V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl(r, h, base=(0, 0, 0), d=(0, 0, 1)) -> cq.Shape:
    return cq.Solid.makeCylinder(r, h, V(*base), V(*d))


def tube(ro, ri, h, base=(0, 0, 0), d=(0, 0, 1)) -> cq.Shape:
    return cyl(ro, h, base, d).cut(cyl(ri, h + 2, np.array(base) - np.array(d) * 1.0, d))


def sphere(r, c=(0, 0, 0)) -> cq.Shape:
    return cq.Workplane("XY").sphere(r).val().translate(V(*c))


def lathe(pts, z0=0.0, x=0.0, y=0.0) -> cq.Shape:
    """Revolve a closed half-profile of (r, z) points about the z axis, then move it."""
    wp = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return wp.val().translate(V(x, y, z0))


def along(shape: cq.Shape, origin, direction) -> cq.Shape:
    """Move a part built along +z (base at the origin) so its axis runs along `direction` from `origin`."""
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    z = np.array([0, 0, 1.0])
    ax = np.cross(z, d)
    s = np.linalg.norm(ax)
    if s > 1e-9:
        ang = math.degrees(math.atan2(s, float(np.dot(z, d))))
        shape = shape.rotate(V(0, 0, 0), V(*(ax / s)), ang)
    elif d[2] < 0:
        shape = shape.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    return shape.translate(V(*origin))


def fuse(*shapes) -> cq.Shape:
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def compound(*shapes) -> cq.Shape:
    return cq.Compound.makeCompound(list(shapes))


def hexframe(r0, r1, z0, h1, h2) -> cq.Shape:
    """Faceted hood: a hexagonal prism of height h1 topped by a hexagonal frustum of height h2."""
    return (cq.Workplane("XY").workplane(offset=z0).polygon(6, 2 * r0)
            .workplane(offset=h1).polygon(6, 2 * r0)
            .workplane(offset=h2).polygon(6, 2 * r1).loft(ruled=True)).val()


# ------------------------------------------------------------------------------------------- parts
@dataclass
class Part:
    name: str
    shape: cq.Shape
    color: tuple
    group: str = "machine"
    opacity: float = 1.0
    cut: bool = True               # halve it in cutaway views
    tol: float = 0.4
    tags: tuple = field(default_factory=tuple)


def furnace_parts() -> list[Part]:
    P = []
    ri, ro = CRUCIBLE_ID / 2, CRUCIBLE_ID / 2 + CRUCIBLE_WALL
    rh = POUR_HOLE_D / 2
    zb, zt = -FLOOR_CONE_H - CRUCIBLE_BOTTOM, BORE_STRAIGHT
    crucible = lathe([(rh, zb), (ro - 2, zb), (ro, zb + 2), (ro, zt - 2), (ro - 2, zt), (ri + 1, zt),
                      (ri, zt - 1), (ri, 0), (rh, floor_z(rh))], Z_CR)
    tc_xy = 33.1 * np.array([math.cos(math.radians(TC_ANGLE)), math.sin(math.radians(TC_ANGLE))])
    crucible = crucible.cut(cyl(2.4, 45, (tc_xy[0], tc_xy[1], RIM - 44)))     # wall thermocouple hole
    P.append(Part("crucible", crucible, GRAPHITE, "crucible", tol=0.15))
    # nozzle holder under the crucible (graphite), nozzle plate in its top recess, white side up; its threaded shank
    # runs down through the bottom insulation, the furnace floor and the chamber's top plate
    zs = SHANK_Z0 - CRUCIBLE_BASE
    holder = lathe([(1.0, zs), (SHANK_R, zs), (SHANK_R, -25), (15, -25), (15, 0), (8.2, 0), (8.2, -5), (1.0, -5)],
                   CRUCIBLE_BASE)
    for z in (SHANK_Z0 + 3, SHANK_Z0 + 3 + NUT_PITCH * 2, SHANK_Z0 + 3 + NUT_PITCH * 4, SHANK_Z0 + 3 + NUT_PITCH * 6):
        holder = holder.cut(tube(SHANK_R + 1, SHANK_R - 0.8, 0.9, (0, 0, z)))     # a few threads
    holder = holder.cut(box(11.5, 16, -2.5, 2.5, CRUCIBLE_BASE - 22, CRUCIBLE_BASE - 3))   # a flat, so turning shows
    P.append(Part("nozzle_holder", holder, GRAPHITE, "holder", tol=0.1))
    P.append(Part("nozzle", lathe([(0.6, -5), (8, -5), (8, -1), (0.6, -1)], CRUCIBLE_BASE), GRAPHITE,
                  "nozzle", tol=0.05))
    P.append(Part("nozzle_white", lathe([(0.6, -1), (8, -1), (8, 0), (0.6, 0)], CRUCIBLE_BASE), INSUL,
                  "nozzle", tol=0.05))
    # graphite seal and the thin graphite nut, under the top plate inside the chamber (snug, never forced)
    P.append(Part("graphite_seal", tube(NUT_R, SHANK_R + 0.5, Z_PLATFORM[0] - CH_WALL - NUT_Z[1], (0, 0, NUT_Z[1])),
                  GRAPHITE, "seal", tol=0.1))
    nut = tube(NUT_R, SHANK_R + 0.3, NUT_Z[1] - NUT_Z[0], (0, 0, NUT_Z[0]))
    for k in range(6):                                        # grip notches round the rim
        a = math.radians(30 + 60 * k)
        nut = nut.cut(cyl(3.2, NUT_Z[1] - NUT_Z[0] + 2, (NUT_R * math.cos(a), NUT_R * math.sin(a), NUT_Z[0] - 1)))
    P.append(Part("nut", nut.clean(), (0.24, 0.24, 0.27), "nut", tol=0.1))
    # insulation: bottom (C022), side tube (C011), top / filling cone (C020)
    # bottom and side insulation fit inside the coil (inner radius COIL_RADIUS - 4), so both go in from the top
    ins_r = COIL_RADIUS - COIL_TUBE_D / 2 - 1.0
    P.append(Part("bottom_insulation", lathe([(16, 1157), (ins_r, 1157), (ins_r, CRUCIBLE_BASE), (16, CRUCIBLE_BASE)]),
                  INSUL, "bottom_ins", tol=0.2))
    side = lathe([(ro + 0.6, CRUCIBLE_BASE), (ins_r, CRUCIBLE_BASE), (ins_r, RIM), (ro + 0.6, RIM)])
    P.append(Part("side_insulation", side, INSUL, "side_ins", tol=0.15))
    top = lathe([(ri, RIM), (98, RIM), (98, BODY_TOP - 4), (50, BODY_TOP - 4), (ri + 2, RIM + 12)])
    tc_hole = cyl(3.2, 60, (tc_xy[0], tc_xy[1], RIM - 5))
    P.append(Part("top_insulation", top.cut(tc_hole), INSUL, "top_ins", tol=0.2))
    # induction coil (water-cooled copper tube)
    helix = cq.Wire.makeHelix(COIL_PITCH, COIL_Z1 - COIL_Z0, COIL_RADIUS)
    coil = (cq.Workplane("XZ").center(COIL_RADIUS, 0).circle(COIL_TUBE_D / 2)
            .sweep(cq.Workplane().add(helix), isFrenet=True)).val().translate(V(0, 0, Z_CR + COIL_Z0))
    P.append(Part("coil", coil, COPPER, "coil", tol=0.15))
    # body, top deck with the blue O-ring, floor
    body = tube(BODY_R, BODY_R - 3, BODY_TOP - Z_PLATFORM[1], (0, 0, Z_PLATFORM[1]))
    body = body.fuse(tube(BODY_R, 100, 5, (0, 0, BODY_TOP - 5)))
    body = body.fuse(tube(BODY_R, 25, 7, (0, 0, Z_PLATFORM[1])))
    P.append(Part("furnace_body", body.clean(), STEEL, "furnace", tol=0.4))
    P.append(Part("oring", cq.Solid.makeTorus(BODY_R - 9, 3.0, V(0, 0, BODY_TOP - 2.0), V(0, 0, 1)), ORING,
                  "furnace", tol=0.2))
    # sealing rod (ball tip) and its adapter, whose top stub the lever's eye drops over; the safety pin through the eye
    # is implied. The lever pivots on a clevis at the top of the pneumatic post, at the right of the deck: it swings up
    # about LEVER_AXIS to clear the opening (T4 1:18-2:17), and the post's piston lifts it, rod and all, to pour.
    r, zc = SEALING_ROD_D / 2, rod_ball_z()
    rod_top = BORE_STRAIGHT + ROD_ADAPTER_ABOVE_RIM
    rod = fuse(sphere(r, (0, 0, Z_CR + zc)), cyl(r, rod_top - zc, (0, 0, Z_CR + zc)))
    P.append(Part("sealing_rod", rod, GRAPHITE, "rod", tol=0.1))
    z_ad = Z_CR + rod_top
    z_eye0 = Z_ARM - ARM_D / 2
    adapter = fuse(cyl(ROD_ADAPTER_D / 2, z_eye0 - 1 - z_ad, (0, 0, z_ad)),
                   cyl(5.5, ARM_D + 4, (0, 0, z_eye0 - 1)))
    P.append(Part("rod_adapter", adapter, BRASS, "rod", tol=0.1))
    ax = ARM_DIR
    side = LEVER_AXIS
    eye = tube(11.0, 7.0, ARM_D, (0, 0, z_eye0))
    bar_len = POST_R - 11.0 - 4.0
    bar = cq.Workplane("XY").box(bar_len, ARM_W, ARM_D).edges("|X").fillet(2.5).val()
    bar = bar.rotate(V(0, 0, 0), V(0, 0, 1), ARM_ANGLE).translate(V(*(ax * (11.0 + bar_len / 2) + [0, 0, Z_ARM])))
    boss = along(cyl(8.0, ARM_W), PIVOT - side * ARM_W / 2, side).cut(along(cyl(3.3, ARM_W + 2), PIVOT - side * (ARM_W / 2 + 1), side))
    P.append(Part("holder_arm", fuse(eye, bar, boss), STEEL_DK, "arm", tol=0.15))
    # the piston and clevis ride up with the lever when the rod lifts; the cylinder body stays on the deck
    cheek_w = 5.0

    def lbox(lx, ly, lz, c):          # a box in the lever's frame (x along the lever), centred at c
        return cq.Workplane("XY").box(lx, ly, lz).val().rotate(V(0, 0, 0), V(0, 0, 1), ARM_ANGLE).translate(V(*c))
    cheeks = [lbox(16, cheek_w, 20, PIVOT + side * s_ * (ARM_W / 2 + 1 + cheek_w / 2) + [0, 0, -3]) for s_ in (-1, 1)]
    base = lbox(16, ARM_W + 2 + 2 * cheek_w, 4, PIVOT + [0, 0, -15])
    pin = along(cyl(3.0, ARM_W + 2 + 2 * cheek_w), PIVOT - side * (ARM_W / 2 + 1 + cheek_w), side)
    piston = cyl(6.0, (PIVOT[2] - 17) - (BODY_TOP + 4), (PIVOT[0], PIVOT[1], BODY_TOP + 4))
    P.append(Part("lever_clevis", fuse(*cheeks, base, piston), STEEL, "arm_base", tol=0.15))
    P.append(Part("lever_pin", pin, STEEL_DK, "arm_base", tol=0.1))
    post = fuse(cyl(15, 8, (PIVOT[0], PIVOT[1], BODY_TOP)), cyl(11, PIVOT[2] - 30 - BODY_TOP, (PIVOT[0], PIVOT[1], BODY_TOP)))
    post = post.cut(cyl(6.6, 200, (PIVOT[0], PIVOT[1], BODY_TOP + 2)))
    P.append(Part("lift_post", post, STEEL_DK, "furnace", tol=0.2))
    # wall thermocouple, Type N: ceramic sheath from the wall hole up over the top insulation to its plug behind the post
    pa = math.radians(TC_PLUG_ANGLE)
    plug_c = np.array([TC_PLUG_R * math.cos(pa), TC_PLUG_R * math.sin(pa), BODY_TOP])
    p0 = np.array([tc_xy[0], tc_xy[1], RIM - 40])
    p1 = np.array([tc_xy[0], tc_xy[1], BODY_TOP + 6])
    leg = plug_c + [0, 0, 6] - p1
    leg_len = float(np.linalg.norm(leg)) - 9.0
    tc = fuse(cyl(1.9, p1[2] - p0[2], p0), along(cyl(1.9, leg_len, (0, 0, 0)), p1, leg / np.linalg.norm(leg)),
              sphere(1.9, p1))
    plug = cyl(9, 26, plug_c + np.array([0, 0, -13]))
    P.append(Part("thermocouple", tc, CERAMIC, "tc", tol=0.1))
    P.append(Part("tc_plug", plug, BLACK, "furnace", tol=0.2))
    # connector plate at the back left (three plugs) and the water-cooled coil leads on the left side
    b = math.radians(150.0)
    cp = np.array([(BODY_R + 4) * math.cos(b), (BODY_R + 4) * math.sin(b), 1250.0])
    plate = cq.Workplane("XY").box(10, 70, 46).val().rotate(V(0, 0, 0), V(0, 0, 1), 150).translate(V(*cp))
    plugs = [along(cyl(8, 16), cp + np.array([0, 0, dz]) + 4 * np.array([math.cos(b), math.sin(b), 0]),
                   (math.cos(b), math.sin(b), 0)) for dz in (-14, 0, 14)]
    P.append(Part("connector_plate", fuse(plate, *plugs), STEEL_DK, "furnace", tol=0.2, cut=False))
    for k, dy in enumerate((-35.0, -5.0)):
        a0 = np.array([-BODY_R - 2, dy, 1195.0 + 12 * k])
        P.append(Part(f"coil_lead{k}", fuse(along(cyl(9, 60), a0, (-1, 0, 0)),
                                            along(cyl(9, 300), a0 + np.array([-60, 0, 0]), (0, 1, -0.15))),
                      BLACK, "furnace", tol=0.3, cut=False))
    # charge: four 6063 rods, 17 mm x 100 mm (~245 g), standing in the annulus round the rod
    for k, ang in enumerate(SLUG_ANGLES):
        c = SLUG_R * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        slug = cq.Workplane("XY").circle(SLUG_D / 2).extrude(SLUG_L).edges().chamfer(0.8).val()
        P.append(Part(f"slug{k}", slug.translate(V(c[0], c[1], Z_CR + 0.2)), ALU, f"slug{k}", tol=0.1, cut=False))
    return P


def _plan(r, ext, n_arc=14):
    """Outline in plan (x, y): a half circle of radius r on the -x side, straight sides out to x = ext on the +x side
    (the rectangular extension over the blue cabinet's side, T4 3:08 and 5:41)."""
    pts = [(ext, -r), (ext, r)]
    pts += [(r * math.cos(math.pi / 2 + math.pi * k / n_arc), r * math.sin(math.pi / 2 + math.pi * k / n_arc))
            for k in range(n_arc + 1)]
    return pts


def _prism(r, ext, z0, h, taper=0.0):
    wp = cq.Workplane("XY").workplane(offset=z0).polyline(_plan(r, ext)).close()
    return wp.extrude(h, taper=taper).val()


def lid_params() -> dict:
    return dict(LID)


def facet_plane(p: dict, face: str, s: float, turned: bool = True) -> tuple:
    """(origin, normal) of the lid's sloping facet at fraction s (0 = its foot, 1 = the flat top). face 'front' is the
    knob's side and 'left' the window's, named in the lid's own frame; in the model frame (turned) the knob's facet faces
    +x (right) and the window's -y (front)."""
    r, r1, h1, h2 = p["r"], p["r1"], p["h1"], p["h2"]
    t = math.atan2(r - r1, h2)
    rr = r - (r - r1) * s
    z = BODY_TOP + h1 + h2 * s
    if face == "front":
        o, n = np.array([0.0, -rr, z]), np.array([0, -math.cos(t), math.sin(t)])
    else:
        o, n = np.array([-rr, 0.0, z]), np.array([-math.cos(t), 0, math.sin(t)])
    return (lid_turn(o), lid_turn_vec(n)) if turned else (o, n)


def knob_centre(p: dict | None = None, turned: bool = True) -> np.ndarray:
    """Centre of the lid's black ball knob (shut): a stalk off the knob facet's foot (T4 5:41); in the model frame, on
    the right, a little in front of the axis, to the right of the window (DAL PR 189)."""
    p = p or LID
    kb, _ = facet_plane(p, "front", 0.12, turned=False)
    kd = np.array([0.62, -0.15, 0.77])
    c = kb + np.array([-35.0, 0, 0]) + kd / np.linalg.norm(kd) * 40.0
    return lid_turn(c) if turned else c


def knob_stalk_dir(turned: bool = True) -> np.ndarray:
    kd = np.array([0.62, -0.15, 0.77])
    kd = kd / np.linalg.norm(kd)
    return lid_turn_vec(kd) if turned else kd


def hinge_point(p: dict | None = None, turned: bool = True) -> np.ndarray:
    p = p or LID
    h = np.array([0.0, p["r"] + p["hinge_off"], BODY_TOP + 6.0])
    return lid_turn(h) if turned else h


def latch_geom(p: dict | None = None, turned: bool = True) -> dict:
    """The draw latch on the housing's flat (y = -BODY_R), third pass. zf..zf+L is the lever's length (the fitted
    ``latch_len``), from its free lower end up to its top; ``pivot`` is the lever's hinge near its top, ``loop_pivot`` the
    loop's hinge on the lever (lever shut), ``hook`` where the loop's cross bar sits on the keeper's lip, ``bolt_z`` the
    height of the pneumatic bolt's rod through the base's flanges. 'foot' is the cast hold-down foot under the lever
    (not part of the latch: T4 5:41). 'out' is the face's outward normal and 'along' the pins' axis. In the model frame
    (turned) the latch is on the housing's right face, the bolt running back into the blue cabinet."""
    p = p or LID
    yface = -BODY_R
    zf = Z_PLATFORM[1] + 38.0
    L = p["latch_len"]
    lx = p["latch_x"]
    zp = zf + L - LATCH_PIVOT_DROP
    pivot = np.array([lx, yface - 15.0, zp])
    loop_pivot = pivot + np.array([0.0, LOOP_INBOARD, -LOOP_DROP])
    keeper = np.array([lx, -p["r"], BODY_TOP + 26.0])
    hook = np.array([lx, -p["r"] - KEEPER_LIP_OUT, keeper[2] - 2.0])
    g = dict(pivot=pivot, loop_pivot=loop_pivot, x=lx, yface=yface, zf=zf, length=L, keeper=keeper, hook=hook,
             loop_len=float(np.linalg.norm(hook - loop_pivot)), bolt_z=zf + 0.55 * L, cabinet_x=p["cabinet_x"],
             foot=np.array([lx, yface - 14.0, zf - 36.0]), out=np.array([0.0, -1.0, 0.0]), along=np.array([1.0, 0.0, 0.0]))
    if turned:          # x, yface, cabinet_x stay the lid-frame numbers; points and directions are turned
        for k in ("pivot", "loop_pivot", "keeper", "hook", "foot"):
            g[k] = lid_turn(g[k])
        g["out"], g["along"] = lid_turn_vec(g["out"]), lid_turn_vec(g["along"])
    return g


def _hinge_m(point, axis, deg) -> np.ndarray:
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
    m = np.eye(4)
    m[:3, :3] = R
    m[:3, 3] = np.asarray(point, float) - R @ np.asarray(point, float)
    return m


def latch_toggle(p: dict | None = None, n: int = 151) -> dict:
    """The over-centre sums: the loop's pivot-to-hook distance as the lever opens (deg, 0 = shut), its peak (dead
    centre) and the draw: how much further the loop would have to stretch to pass dead centre, which is what clamps
    the lid onto its O-ring. Positive torque at 0 deg = the loop's pull holds the lever shut."""
    g = latch_geom(p, turned=False)
    P, Q0, K = g["pivot"], g["loop_pivot"], g["hook"]
    out = []
    for d in np.linspace(0.0, LATCH_OPEN_DEG, n):
        Q = (_hinge_m(P, (-1.0, 0.0, 0.0), d) @ np.r_[Q0, 1.0])[:3]
        out.append((float(d), float(np.linalg.norm(K - Q))))
    ds, ls = np.array(out).T
    k = int(np.argmax(ls))
    r, F = Q0 - P, K - Q0
    torque = float(r[1] * F[2] - r[2] * F[1])            # about +x; + turns the lower end inward, onto the base
    return dict(rest_mm=float(ls[0]), dead_centre_deg=float(ds[k]), peak_mm=float(ls[k]), draw_mm=float(ls[k] - ls[0]),
                holding_torque_sign=int(np.sign(torque)), curve=[(round(a, 1), round(b, 3)) for a, b in out[::10]])


def loop_aim_deg(latch_value: float, p: dict | None = None) -> float:
    """The loop's angle (deg, about its pivot, relative to the lever) that keeps its cross bar on the keeper's hook
    while the lever is at ``latch_value``: the loop is still hooked on, so it points from its pivot at the hook."""
    g = latch_geom(p, turned=False)
    Ml = _hinge_m(g["pivot"], (-1.0, 0.0, 0.0), LATCH_OPEN_DEG * latch_value)
    Q = (Ml @ np.r_[g["loop_pivot"], 1.0])[:3]
    d_rest = g["hook"] - g["loop_pivot"]
    d_now = np.linalg.inv(Ml[:3, :3]) @ (g["hook"] - Q)          # in the lever's own (shut) frame
    a0 = math.atan2(d_rest[2], d_rest[1])
    a1 = math.atan2(d_now[2], d_now[1])
    return math.degrees(a0 - a1)          # the 'loop' joint turns about -x


def joints() -> dict:
    """Every joint chapter 2 can drive. value 0 = as built (lid shut, lever shut with its loop hooked on the keeper,
    bolt in), 1 = `deg` or `vec` on. 'point' is on the axis. Lid: swing about the back hinge, on the -x axis so that
    positive opens (T4 1:53, 2:28: it stands up behind the furnace). Latch (third pass): the lever swings about its top
    pivot, so that positive takes its free lower end out (away from the face) and up, ~150 deg. Loop: a child of the
    latch (``parent``), about its own pivot on the lever; positive lifts its cross bar out off the keeper and lets it
    fall to dangle (180 deg). Bolt: slides back towards the blue cabinet. Use ``joint_world`` to compose a child with
    its parent. The lid, latch, loop and bolt axes are the lid frame's, turned LID_TURN_DEG: the lid hinges on the left
    and opens up and over to the left."""
    g = latch_geom()
    return {
        "lid": dict(kind="hinge", point=hinge_point(), axis=tuple(lid_turn_vec((-1.0, 0.0, 0.0))), deg=LID_OPEN_DEG,
                    parts=LID_PARTS),
        "latch": dict(kind="hinge", point=g["pivot"], axis=tuple(lid_turn_vec((-1.0, 0.0, 0.0))), deg=LATCH_OPEN_DEG,
                      parts=("latch_lever",)),
        "loop": dict(kind="hinge", point=g["loop_pivot"], axis=tuple(lid_turn_vec((-1.0, 0.0, 0.0))),
                     deg=LOOP_OPEN_DEG, parts=("latch_loop",), parent="latch"),
        "bolt": dict(kind="slide", vec=tuple(lid_turn_vec((BOLT_TRAVEL, 0.0, 0.0))), parts=("latch_bolt",)),
        # chamber door: vertical hinge at the back edge; the free (front) edge swings out to -x, hence the -z axis
        "door": dict(kind="hinge", point=(DOOR_HINGE[0], DOOR_HINGE[1], 0.0), axis=(0.0, 0.0, -1.0), deg=DOOR_OPEN_DEG,
                     parts=DOOR_PARTS),
        # door clamps: swing in the front face's plane about the pin along +y, rod from pointing left to pointing right
        **{f"clamp{k}": dict(kind="hinge", point=tuple(float(c) for c in CLAMP_PTS[k]), axis=(0.0, 1.0, 0.0),
                             deg=CLAMP_OPEN_DEG, parts=(f"clamp{k}",)) for k in range(2)},
        # the cone's toggle latches (PR 318, 2026-12-31): each swings its grip out and up, the left one to -x
        **{name: dict(kind="hinge", point=(x, HANDLE_Y - 4.0, HANDLE_PIVOT_Z), axis=(0.0, s, 0.0), deg=HANDLE_OPEN_DEG,
                      parts=(name, name + "_grip"))
           for name, x, s in zip(HANDLE_NAMES, HANDLE_X, (1.0, -1.0))},
    }


def joint_matrix(name: str, value: float) -> np.ndarray:
    """4x4 transform of a joint's parts at value (0..1) of its travel, about its axis as built (for a child joint,
    in its parent's frame: compose with the parent's, or use joint_world)."""
    j = joints()[name]
    m = np.eye(4)
    if j["kind"] == "slide":
        m[:3, 3] = np.asarray(j["vec"], float) * value
        return m
    a = np.asarray(j["axis"], float)
    a = a / np.linalg.norm(a)
    t = math.radians(j["deg"] * value)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
    m[:3, :3] = R
    m[:3, 3] = np.asarray(j["point"], float) - R @ np.asarray(j["point"], float)
    return m


def joint_world(name: str, values: dict) -> np.ndarray:
    """The world (model-frame) transform of a joint's parts, its parents' joints composed in: values {joint: 0..1}."""
    j = joints()[name]
    m = joint_matrix(name, float(values.get(name, 0.0)))
    if j.get("parent"):
        m = joint_world(j["parent"], values) @ m
    return m


def hood_parts(p: dict | None = None) -> list[Part]:
    """The lid (a cast, faceted shell hinged at the back), its knob, window slot, hinge, the housing's flat, and the
    draw latch with its pneumatic bolt. From T4 (1F9_4ccwhss) 1:53, 3:08, 5:08, 5:41, 6:05: notes/repowder_refine.md."""
    p = p or LID
    P = []
    r, r1, h1, h2, ext, w = p["r"], p["r1"], p["h1"], p["h2"], p["ext"], p["wall"]
    taper = math.degrees(math.atan2(r - r1, h2))
    eb = ext - 6.0
    shell = box(0, eb, -BODY_R, BODY_R, Z_PLATFORM[1], BODY_TOP).cut(
        box(-1, eb - 3, -BODY_R + 3, BODY_R - 3, Z_PLATFORM[1] + 5, BODY_TOP - 5)).cut(
        cyl(100, 40, (0, 0, BODY_TOP - 8))).cut(
        cyl(BODY_R - 3, 12, (0, 0, Z_PLATFORM[1] - 1)))      # no floor plate inside the round body: the crucible's
    #                                                          shank and the bottom insulation pass there (#353's crucible clip)
    P.append(Part("furnace_ext", shell, STEEL, "furnace", tol=0.4))
    outer = _prism(r, ext, BODY_TOP, h1).fuse(_prism(r, ext, BODY_TOP + h1, h2, taper=taper))
    inner = _prism(r - w, ext - w, BODY_TOP - 1, h1 + 1).fuse(_prism(r - w, ext - w, BODY_TOP + h1, h2 - w, taper=taper))
    hood = outer.cut(inner).clean()
    # the window: DAL PR 189's 60 x 64 mm glass-ceramic pane in a polished plate (~112 x 105, 4 mm proud, 8 screws),
    # on the window facet where the top camera's line to the melt crosses it (#327 had a 26 x 84 slot from T4 5:16)
    W_ = LID_WINDOW
    o_w, n_w = facet_plane(p, "left", W_["s"], turned=False)
    win_plane = cq.Plane(origin=V(*(o_w - n_w * 2.0)), xDir=V(0, 1, 0), normal=V(*n_w))
    hood = hood.cut(cq.Workplane(win_plane).rect(W_["w"], W_["h"]).extrude(6).val())
    o_f, n_f = facet_plane(p, "front", 0.5, turned=False)
    P.append(Part("hood", hood, STEEL, "hood", tol=0.4))
    P.append(Part("hood_window", cq.Workplane(win_plane).rect(W_["w"], W_["h"]).extrude(2.5).val(), (0.12, 0.13, 0.15),
                  "hood", tol=0.2))
    pl_plane = cq.Plane(origin=V(*(o_w + n_w * 0.0)), xDir=V(0, 1, 0), normal=V(*n_w))
    plate = cq.Workplane(pl_plane).rect(W_["plate_w"], W_["plate_h"]).extrude(W_["plate_t"]).val().cut(
        cq.Workplane(pl_plane).rect(W_["w"] - 6, W_["h"] - 6).extrude(10).val())
    for i in range(8):
        a_ = 2 * math.pi * (i + 0.5) / 8
        sx, sy = 0.5 * (W_["plate_w"] - 14) * math.cos(a_) / max(abs(math.cos(a_)), abs(math.sin(a_))), \
            0.5 * (W_["plate_h"] - 14) * math.sin(a_) / max(abs(math.cos(a_)), abs(math.sin(a_)))
        sp = cq.Plane(origin=V(*(o_w + n_w * W_["plate_t"])), xDir=V(0, 1, 0), normal=V(*n_w))
        plate = plate.fuse(cq.Workplane(sp).center(sx, sy).circle(3.5).extrude(2.0).val())
    P.append(Part("hood_window_plate", plate, (0.86, 0.87, 0.89), "hood", tol=0.2))
    lab = cq.Plane(origin=V(*(o_f + np.array([30.0, 0, 0]) - n_f * 0.5)), xDir=V(1, 0, 0), normal=V(*n_f))
    P.append(Part("hood_hot_label", cq.Workplane(lab).polygon(3, 22).extrude(2).val(), YELLOW, "hood", tol=0.1))
    kb, _ = facet_plane(p, "front", 0.12, turned=False)
    kb = kb + np.array([-35.0, 0, 0])
    kd = np.array([0.62, -0.15, 0.77])
    kd /= np.linalg.norm(kd)
    P.append(Part("hood_knob", fuse(along(cyl(5, 30), kb, kd), sphere(14, kb + kd * 40)), BLACK, "hood", tol=0.2))
    hp = hinge_point(p, turned=False)
    barrel = cyl(8, 150, (-75, hp[1], hp[2]), (1, 0, 0))
    bracket = box(-75, 75, BODY_R - 8, hp[1] + 8, BODY_TOP - 55, BODY_TOP - 8)
    P.append(Part("hood_hinge", fuse(barrel, bracket), STEEL_DK, "furnace", tol=0.2))
    leaf = box(-75, 75, r - 3, hp[1] + 6, BODY_TOP + 2, BODY_TOP + 62)
    scr = [along(cyl(4, 3), (sx, hp[1] + 6, BODY_TOP + 40), (0, 1, 0)) for sx in (-55, 0, 55)]
    P.append(Part("hood_hinge_leaf", fuse(leaf, *scr), STEEL_DK, "hood", tol=0.2))
    g = latch_geom(p, turned=False)
    lx, yf, zf, L = g["x"], g["yface"], g["zf"], g["length"]
    pv, qv, hk = g["pivot"], g["loop_pivot"], g["hook"]
    # the hold-down foot (cast, with its hex bolt): fixed, under the lever's free end; not part of the latch (T4 5:41).
    # Its old name, latch_foot, is kept for register.py's picks.
    foot = fuse(box(lx - 28, lx + 28, yf - 12, yf, zf - 22, zf + 4), box(lx - 22, lx + 22, yf - 12, yf - 2, zf - 40, zf - 22),
                along(cyl(8, 10), (lx, yf - 14, zf - 36), (0, 1, 0)))
    P.append(Part("latch_foot", foot, STEEL, "furnace", tol=0.2))
    # the base: a stainless plate on the housing's flat from just under the seam down about half the lever, three
    # screws on its centre line, two side flanges bent out 12 mm with the pivot pin at their tops and holes for the
    # bolt's rod near their lower ends (T4 5:35.5)
    zb0, zb1 = BODY_TOP - 0.5 * L - 8.0, BODY_TOP - 6.0
    base = fuse(box(lx - 22, lx + 22, yf - 4, yf, zb0, zb1),
                box(lx - 22, lx - 19.5, yf - 16, yf - 4, zb0 + 10, zb1), box(lx + 19.5, lx + 22, yf - 16, yf - 4, zb0 + 10, zb1),
                *[along(cyl(3.2, 1.5), (lx, yf - 4, z), (0, -1, 0)) for z in np.linspace(zb0 + 14, zb1 - 14, 3)])
    base = base.cut(along(cyl(3.4, 60), (lx - 30, yf - 11, g["bolt_z"]), (1, 0, 0)))
    P.append(Part("latch_base", base, (0.70, 0.71, 0.73), "furnace", tol=0.15))
    P.append(Part("latch_pin", along(cyl(3.0, 58), (lx - 29, pv[1], pv[2]), (1, 0, 0)), STEEL_DK, "furnace", tol=0.1))
    # the lever: a channel hanging down from the pin, its web outside the base's flanges, its flanges wrapping them
    zl0, zl1 = zf, zf + L
    web = box(lx - 26, lx + 26, yf - 22, yf - 19.5, zl0, zl1)
    flanges = [box(sx0, sx1, yf - 22, yf - 6, zl0 + 4, zl1) for sx0, sx1 in ((lx - 26, lx - 23.5), (lx + 23.5, lx + 26))]
    toe = box(lx - 26, lx + 26, yf - 30, yf - 19.5, zl0, zl0 + 6)          # the free end, turned out: where it is pulled
    lever = fuse(web, *flanges, toe).cut(along(cyl(3.4, 70), (lx - 35, pv[1], pv[2]), (1, 0, 0)))
    P.append(Part("latch_lever", lever, STEEL, "latch_lever", tol=0.2))
    # the loop: a wire bail, two legs from its pivot on the lever's flanges up to a cross bar that hooks over the
    # keeper's lip; its pivot 4 mm inboard of and 16 mm under the lever's (the over-centre offset, ours)
    up = hk - qv
    ln = float(np.linalg.norm(up))
    u = up / ln
    legs = [along(cyl(2.2, ln + 2.0), (lx + sx, qv[1], qv[2]), tuple(u)) for sx in (-21.5, 21.5)]
    bar = along(cyl(2.4, 47.0), (lx - 23.5, hk[1], hk[2]), (1, 0, 0))
    eyes = [along(cyl(3.6, 3.0), (lx + sx, qv[1], qv[2]), (1, 0, 0)) for sx in (-23.0, 20.0)]
    P.append(Part("latch_loop", fuse(*legs, bar, *eyes), STEEL_DK, "latch_loop", tol=0.12))
    # the keeper, on the lid: a plate with two screws and a bent lip the cross bar hooks under
    k = g["keeper"]
    kp = fuse(box(lx - 26, lx + 26, k[1] - 3, k[1], k[2] - 8, k[2] + 38),
              box(lx - 24, lx + 24, hk[1] - 2.5, k[1] - 3, hk[2] + 2.0, hk[2] + 6.0),
              box(lx - 24, lx + 24, hk[1] - 2.5, hk[1], hk[2] + 2.0, hk[2] + 12.0),
              *[along(cyl(3.5, 2), (lx + sx, k[1] - 3, k[2] + 30), (0, -1, 0)) for sx in (-19, 19)])
    P.append(Part("latch_keeper", kp, STEEL, "hood", tol=0.2))
    # the pneumatic bolt: a rod from the blue cabinet through the base's flanges near their lower ends; in (0), its tip
    # passes the lever's left flange so the lever can't swing; back (1), it clears the lever's right flange
    bx0 = lx - 30.0
    bolt = cyl(3.0, g["cabinet_x"] + 30 - bx0, (bx0, yf - 11, g["bolt_z"]), (1, 0, 0))
    P.append(Part("latch_bolt", bolt, STEEL_DK, "latch_bolt", tol=0.1))
    P.append(Part("bolt_housing", box(g["cabinet_x"] - 6, g["cabinet_x"] + 6, yf - 20, yf - 3, g["bolt_z"] - 14, g["bolt_z"] + 14),
                  BLACK, "furnace", tol=0.2))
    for part in P:                       # the whole assembly turned onto the machine (LID_TURN_DEG; see the constant)
        part.shape = part.shape.rotate(V(0, 0, 0), V(0, 0, 1), LID_TURN_DEG)
    return P


def chamber_solid(inset: float = 0.0) -> cq.Shape:
    """The chamber's outline as a solid, shrunk by `inset` all round (CH_WALL gives the inside)."""
    x0, x1 = CH_X[0] + inset, CH_X[1]
    y0, y1 = CH_Y[0] + inset, CH_Y[1] - inset
    z0, z1 = CH_BOTTOM + inset, CH_TOP - inset
    plan = (cq.Workplane("XY").workplane(offset=z0).moveTo(x0, y0).lineTo(x1, y0)
            .threePointArc((x1 + y1, 0.0), (x1, y1)).lineTo(x0, y1).close().extrude(z1 - z0)).val()
    c = SLOPE_C + inset * math.sqrt(2)          # underside plane z = c - x, moved inwards by `inset`
    below = (cq.Workplane("XZ").workplane(offset=-1000).polyline([(-1000, c + 1000), (c + 1000, -1000), (-1000, -1000)])
             .close().extrude(2000)).val()
    return plan.cut(below)


def u_shape(w, z0, z1, x, thick):
    """A U (flat top, round bottom) in the y-z plane, `thick` deep in x from `x`."""
    r = w / 2
    return (cq.Workplane("YZ").workplane(offset=x).moveTo(-r, z1).lineTo(r, z1).lineTo(r, z0 + r)
            .threePointArc((0, z0), (-r, z0 + r)).close().extrude(thick)).val()


def hose(pts, r: float) -> cq.Shape:
    """A round hose of radius r swept along a spline through pts (model frame)."""
    vs = [V(*map(float, p)) for p in pts]
    path = cq.Wire.assembleEdges([cq.Edge.makeSpline(vs)])
    t0 = path.tangentAt(0.0)
    x0 = t0.cross(V(0, 0, 1)) if abs(t0.z) < 0.9 else t0.cross(V(1, 0, 0))
    plane = cq.Plane(origin=vs[0], xDir=x0.normalized(), normal=t0)
    return cq.Workplane(plane).circle(r).sweep(cq.Workplane().add(path), transition="round").val()


def hose_paths() -> dict:
    """The cone's two cooling-water hoses (model frame): from the coupling down to the floor and up its far leg into
    the cabinet (Audrey's photos A and B: the Ø18 hose; the loop's far leg spans 166-184 mm from the axis, its center line at 175,
    Dec 30), and the second hose
    from the barbed fitting behind the elbow. Their routes past what the photos show are assumed."""
    cx, fy = CHUTE_X, FR_Y[0]
    far = dim("couplings.loop_far_r")
    zf = COUPLING_Z[0] - dim("couplings.fitting_d")
    first = [(COUPLING_X, 0, zf), (COUPLING_X, -4, zf - 60), (COUPLING_X + 8, -10, 42), (cx + 118, -14, 15),
             (cx + 150, -8, 28), (cx + far - 3, -4, 60), (cx + far, 0, 100), (cx + far, 22, 200), (cx + far + 4, 70, 300),
             (cx + far + 14, fy - 10, 360), (cx + far + 18, fy + 12, 380)]
    second = [(COUPLING_X - 16, 26, STUB_Z - 6), (COUPLING_X - 12, 40, STUB_Z - 60), (cx + 112, 62, 150),
              (cx + 130, 100, 92), (cx + 150, fy - 8, 84), (cx + 158, fy + 12, 90)]
    return {"first": first, "second": second}


def cone_parts() -> list[Part]:
    """The cone under the chamber as measured (Dec 4 calipers, Dec 29 readings), in place of the videos' short cone:
    its KF-50 flange (75.89 OD, bore 48.88), sealing face KF_FACE = 246 above the floor; the neck (55.2) and spigot (40);
    the Ø15.6 side port at 0 deg, 12.4 above the face, out to 48.3 from the axis; the water-jacketed funnel up to a frame
    under the chamber's underside (425); the frame's two toggle latches with green grips, hanging to 335 (90 under the
    underside); and the cooling-water couplings at 0 deg, closest edge 65.97 from the axis, body Ø33.64, its bottom 63
    under the face, with their hoses looping to the floor. The funnel, jacket, frame and latch shapes are DAL's design
    numbers (params.py, cad/parts.py cone_section), not measured: dims.json says which is which."""
    P = []
    cx = CHUTE_X
    rb, rf, rn = dim("cone.bore") / 2, dim("cone.flange_od") / 2, dim("cone.neck_od") / 2
    tf, L = dim("cone.flange_t"), dim("cone.spigot_len")
    z1 = KF_FACE + L                                  # the spigot's top, where the funnel starts
    rt, h = dim("cone.top_d") / 2, dim("cone.h")
    fx, fy, ft = dim("cone.frame")
    zt = CH_BOTTOM - ft                               # the frame's underside
    spigot = lathe([(rb, 0), (rf, 0), (rf, tf * 0.5), (rn, tf), (rn, L + 2), (rb, L + 2)], KF_FACE, cx)
    zp = KF_FACE + dim("cone.side_port_under") + dim("cone.side_port_od") / 2
    a = math.radians(dim("cone.side_port_deg"))
    d = np.array([math.cos(a), math.sin(a), 0.0])
    port = along(cyl(dim("cone.side_port_od") / 2, dim("cone.side_port_reach") - rb - 1.0),
                 np.array([cx, 0.0, zp]) + d * (rb + 1.0), d)
    funnel = lathe([(rb, z1 - 2), (rn + 14, z1 - 2), (rt + 16, z1 + h - 6), (rt + 16, zt), (rt - 3, zt),
                    (rt - 3, z1 + h - 4), (rb + 2, z1 + 3)], 0.0, cx)
    frame = (cq.Workplane("XY").rect(fx, fy).extrude(ft).edges("|Z").fillet(18).faces(">Z").workplane()
             .hole(rt * 2 - 4)).val().translate(V(cx, 0, zt))
    bases = [box(x - 13, x + 13, -fy / 2 - 12, -fy / 2 + 2, CH_BOTTOM - 30, zt) for x in HANDLE_X]
    cone = fuse(spigot, port, funnel, frame, *bases).cut(cyl(rb, L + 20, (cx, 0, KF_FACE - 5)))
    P.append(Part("chute", cone, STEEL, "chamber", tol=0.3))
    # the toggle latches: a bar from its pivot on the base, a green grip at the bottom; swung out by their joints
    for name, x in zip(HANDLE_NAMES, HANDLE_X):
        y = HANDLE_Y - 4.0
        latch = fuse(box(x - 4, x + 4, y - 4, y + 4, HANDLE_BOTTOM + 26, HANDLE_PIVOT_Z + 4),
                     cyl(5, 14, (x, y - 7, HANDLE_PIVOT_Z), (0, 1, 0)))
        P.append(Part(name, latch, STEEL_DK, name, tol=0.2, cut=False))
        P.append(Part(name + "_grip", cyl(7.0, 32.0, (x, y, HANDLE_BOTTOM)), GREEN, name, tol=0.2, cut=False))
    # the water couplings on the 0 deg line: the jacket's stub, an elbow, a nickel fitting down to the coupling body,
    # the 20 mm fitting under it; a barbed fitting behind the elbow for the second hose
    zc0, zc1 = COUPLING_Z
    fd = dim("couplings.fitting_d")
    coup = [cyl(9.0, COUPLING_X - cx - 30.0, (cx + 30.0, 0, STUB_Z), (1, 0, 0)), sphere(11.0, (COUPLING_X, 0, STUB_Z)),
            cyl(10.5, STUB_Z - zc1, (COUPLING_X, 0, zc1)),
            cq.Workplane("XY").polygon(6, dim("couplings.body_d") * 1.06).extrude(zc1 - zc0).val()
            .translate(V(COUPLING_X, 0, zc0)).intersect(cyl(dim("couplings.body_d") / 2, zc1 - zc0, (COUPLING_X, 0, zc0))),
            cyl(fd / 2, fd, (COUPLING_X, 0, zc0 - fd)),
            cyl(6.0, 46.0, (cx + 30.0, 26, STUB_Z - 6), (1, 0, 0))]
    P.append(Part("cone_couplings", compound(*coup), (0.80, 0.80, 0.78), "couplings", tol=0.2, cut=False))
    hr = dim("couplings.hose_d") / 2
    P.append(Part("cone_hoses", compound(*[hose(p, hr) for p in hose_paths().values()]), BLACK, "couplings",
                  tol=0.4, cut=False))
    return P


def chamber_parts() -> list[Part]:
    P = []
    x0 = CH_X[0]
    y0 = CH_Y[0]
    shell = chamber_solid().cut(chamber_solid(CH_WALL))
    shell = shell.cut(u_shape(DOOR_OPEN_W, DOOR_Z[0] + 12, DOOR_Z[1] - 12, x0 - 5, CH_WALL + 10))   # door opening
    shell = shell.cut(along(cyl(45, 40), VIEWPORT + VIEWPORT_N * 10, -VIEWPORT_N))                  # view port
    shell = shell.cut(cyl(52, 30, (CHUTE_X, 0, CH_BOTTOM - 10)))                                   # to the cone
    shell = shell.cut(cyl(22, 30, (0, 0, CH_TOP - 15)))                                            # from the furnace
    P.append(Part("chamber", shell.clean(), STEEL, "chamber", tol=0.5))
    # vertical slots on the front face, above the sloped underside and clear of the view port
    slots = []
    for k in range(9):
        x = -40 + 30 * k
        zb = max(CH_BOTTOM, SLOPE_C - x) + 45
        zt = (925.0 if abs(x - VIEWPORT[0]) < 100 else 960.0) - 10 * (k % 2)
        if zt - zb > 40:
            slots.append(box(x - 4, x + 4, y0 - 1.5, y0 + 0.5, zb, zt))
    P.append(Part("chamber_slots", compound(*slots), STEEL_DK, "chamber", tol=0.3))
    # view port: dark-grey 12-sided cover with the light-blue glass, tilted down at the plate
    vp = cq.Workplane("XY").polygon(12, 168).extrude(46).val().cut(cyl(37.5, 60, (0, 0, -5)))   # DAL #189: 168 across corners, 75 opening
    P.append(Part("viewport_flange", along(vp, VIEWPORT - VIEWPORT_N * 6, VIEWPORT_N), FLANGE, "chamber", tol=0.3))
    P.append(Part("viewport_glass", along(cyl(31.5, 6), VIEWPORT + VIEWPORT_N * 4, VIEWPORT_N), GLASS, "chamber",
                  opacity=0.8, tol=0.2))
    # door on the left face, hinged at its front edge; the stack goes through its lower half at STACK_ANGLE, in a
    # housing whose bore passes the sonotrode's KF50 flange, the booster and the transducer
    door = u_shape(DOOR_W, DOOR_Z[0], DOOR_Z[1], x0 - DOOR_T, DOOR_T)
    door = door.fuse(u_shape(DOOR_W - 50, DOOR_Z[0] + 25, DOOR_Z[1] - 25, x0 - DOOR_T - 10, 10))
    for z in DCLAMP_Z:       # the ears the bolts lie through, on the door's front edge (assumed 8 x 22 mm)
        door = door.fuse(box(x0 - DOOR_T, x0 - DOOR_T + 8, CH_Y[0] - 20, -DOOR_W / 2 + 2, z - 11, z + 11))
    door = door.cut(along(cyl(40, 200), PORT - STACK_DIR * 100, STACK_DIR))      # the stack crosses the door plane at PORT
    door = door.fuse(along(tube(49, 40, 60), PORT - STACK_DIR * 60, STACK_DIR))
    sight = np.array([x0 - DOOR_T - 10, -45.0, 1060.0])
    door = door.fuse(along(tube(30, 22, 12), sight, (-1, 0, 0)))
    hx, hy = DOOR_HINGE
    knuckle_z = [(DOOR_Z[0] + 70, DOOR_Z[0] + 110), (DOOR_Z[1] - 120, DOOR_Z[1] - 80)]       # on the door
    fixed_z = [(DOOR_Z[0] + 112, DOOR_Z[0] + 150), (DOOR_Z[1] - 78, DOOR_Z[1] - 40)]       # on the chamber
    for z0, z1 in knuckle_z:
        door = door.fuse(cyl(7, z1 - z0, (hx, hy, z0))).fuse(box(hx - 2, x0 - 4, DOOR_W / 2 - 6, hy, z0, z1))
    P.append(Part("door", door.clean(), STEEL, "door", tol=0.4))
    # the housing's KF clamp: a ring round the tube with a black wing knob on a screw (T5 24:46, 27:56 and 28:45: a
    # polished clamp with a black wing nut). Sizes and the wing's position on the ring are assumed.
    kf0 = PORT - STACK_DIR * (60.0 - 10.0)
    kf = along(tube(60, 49, 14), kf0, STACK_DIR)
    up = np.array([-STACK_DIR[2], 0.0, STACK_DIR[0]])
    wing_c = kf0 + STACK_DIR * 7 + up * 76
    wing = fuse(along(cyl(3.5, 30), kf0 + STACK_DIR * 7 + up * 56, up),
                *[along(cyl(5, 12), wing_c + np.array([0, 15 * s_, 0]), (0, 1, 0)) for s_ in (-1, 1)])
    P.append(Part("door_kf_clamp", fuse(kf, wing), BLACK, "door", tol=0.3, cut=False))
    P.append(Part("door_glass", along(cyl(22, 4), sight + np.array([-4, 0, 0]), (-1, 0, 0)), GLASS, "door",
                  opacity=0.8, tol=0.2))
    P.append(Part("door_hinge", compound(*[fuse(cyl(7, z1 - z0, (hx, hy, z0)), box(hx - 2, x0 + 8, CH_Y[1], hy + 6, z0, z1))
                                           for z0, z1 in fixed_z]), STEEL_DK, "chamber", tol=0.2, cut=False))
    # swing bolts with black star (T) knobs on the front face near its left edge (see CLAMP_PTS): a bracket block on
    # the face with a pin along y, and a rod that lies left through an ear on the door's front edge, knob outside it.
    # Values at 0 = closed; 1 = swung 180 deg about the pin, over the top, to point along the face towards the hood.
    for k, pt in enumerate(CLAMP_PTS):
        bracket = fuse(box(pt[0] - 16, pt[0] + 16, CH_Y[0] - 6, CH_Y[0], pt[2] - 16, pt[2] + 16),
                       cyl(8, 8, (pt[0], CH_Y[0] - 6, pt[2]), (0, -1, 0)))
        P.append(Part(f"clamp_body{k}", bracket, STEEL_DK, "chamber", tol=0.2, cut=False))
        kc = pt + np.array([-CLAMP_REACH, 0.0, 0.0])
        lobes = [along(cyl(5, 10), kc + 13 * np.array([0, math.cos(t), math.sin(t)]) + np.array([-8, 0, 0]), (-1, 0, 0))
                 for t in np.linspace(0, 2 * math.pi, 5, endpoint=False)]
        bolt = fuse(along(cyl(6, 6), pt + np.array([0, -4.0, 0]), (0, -1, 0)),         # the pin's round head
                    along(cyl(3.5, CLAMP_REACH), pt, (-1, 0, 0)),
                    along(cyl(10, 14), kc + np.array([-8, 0, 0]), (-1, 0, 0)), *lobes)
        P.append(Part(f"clamp{k}", bolt, BLACK, f"clamp{k}", tol=0.2, cut=False))
    # catch bowl round the outlet, on the chamber floor
    P.append(Part("catch_bowl", lathe([(46, 0), (52, 0), (56, 22), (53, 22), (49, 4), (46, 4)], CH_BOTTOM + CH_WALL,
                                      CHUTE_X, 0), STEEL_DK, "bowl", tol=0.3))
    # splash-protection plate: a round disc on three legs, sitting in the container's top flange (T5 2:17-2:57)
    zt = CVALVE_Z[1]
    disc = lathe([(0, zt - 7), (37, zt - 7), (37, zt), (50, zt), (50, zt + 2), (35, zt + 2), (35, zt - 4.5),
                  (0, zt - 4.5)], 0.0, CHUTE_X)          # a shallow dish whose rim lies on the container's top face
    P.append(Part("splash_plate", disc, STEEL, "splash", tol=0.2))
    # the measured cone, its toggle latches and its water couplings (cone_parts); then the cup: the videos' valve,
    # flange clamp and airlock container, moved down onto the measured joint (CUP_PARTS; parts(cup=False) leaves it off)
    P += cone_parts()
    P.append(Part("valve", fuse(tube(56, 38, VALVE_Z[1] - VALVE_Z[0], (CHUTE_X, 0, VALVE_Z[0])),
                                box(CHUTE_X - 10, CHUTE_X + 10, -95, -56, VALVE_Z[0] + 6, VALVE_Z[1] - 6)),
                  STEEL_DK, "chamber", tol=0.3))
    P.append(Part("valve_handle", box(CHUTE_X - 5, CHUTE_X + 95, -110, -95, VALVE_Z[0] + 8, VALVE_Z[1] - 8),
                  GREEN, "chamber", tol=0.2))
    h = CONT_Z[1] - CONT_Z[0]
    cont = lathe([(0, 0), (CONT_R - 12, 0), (CONT_R, 12), (CONT_R, h - 12), (52, h - 4), (52, h), (0, h)],
                 CONT_Z[0], CHUTE_X)
    cont = cont.cut(lathe([(0, 4), (CONT_R - 15, 4), (CONT_R - 4, 15), (CONT_R - 4, h - 14), (40, h - 6),
                           (40, h + 5), (0, h + 5)], CONT_Z[0], CHUTE_X))
    cont = cont.fuse(tube(54, 40, CVALVE_Z[1] - CVALVE_Z[0], (CHUTE_X, 0, CVALVE_Z[0])))
    cont = cont.fuse(box(CHUTE_X - 8, CHUTE_X + 8, -88, -54, CVALVE_Z[0] + 5, CVALVE_Z[1] - 5))
    P.append(Part("container", cont.clean(), STEEL, "container", tol=0.4))
    P.append(Part("container_handle", box(CHUTE_X - 4, CHUTE_X + 85, -100, -88, CVALVE_Z[0] + 7,
                                          CVALVE_Z[1] - 7), RED, "container", tol=0.2))
    # flange clamp: two hinged halves (front and back) that close round the joint; the wing screw on the front half
    zc = (CLAMP_Z[0] + CLAMP_Z[1]) / 2
    ring = tube(64, 56.5, CLAMP_Z[1] - CLAMP_Z[0] + 8, (CHUTE_X, 0, CLAMP_Z[0] - 4))
    for name, ys in (("flange_clamp", (-200, 0)), ("flange_clamp_b", (0, 200))):
        half = ring.intersect(box(CHUTE_X - 100, CHUTE_X + 100, ys[0], ys[1], 0, 2000))
        if name == "flange_clamp":
            half = fuse(half, cyl(5, 30, (CHUTE_X, -63, zc), (0, -1, 0)), sphere(8, (CHUTE_X, -97, zc)))
        P.append(Part(name, half, STEEL_DK, name, tol=0.3))
    return P


def frame(shape: cq.Shape, origin, ex, ey, ez) -> cq.Shape:
    """Place a part built on its own x, y, z axes at `origin`, those axes turned to ex, ey, ez (right-handed, unit)."""
    from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Trsf
    t = gp_Trsf()
    t.SetDisplacement(gp_Ax3(), gp_Ax3(gp_Pnt(*map(float, origin)), gp_Dir(*map(float, ez)), gp_Dir(*map(float, ex))))
    return shape.moved(cq.Location(t))


def stack_parts(setup: StackSetup = SETUP) -> list[Part]:
    """The ultrasonic stack along STACK_DIR, built back from the Ti sonotrode's tip face (tip_of(setup)), and out from it:
    the connector, the plate hung from its hole and clocked by setup.clock, and the upper sonotrode. Each part is built
    in the stack's own frame (x along the plate towards its free end, z along the axis, out of the door into the chamber,
    z = 0 at the tip face) and placed with frame()."""
    P = []
    tip = tip_of(setup)
    al, ac = plate_dirs(setup.clock)

    def put(shape):
        return frame(shape, tip, al, ac, STACK_DIR)

    def zc(r, z0, z1):                     # a cylinder on the axis from z0 to z1, in the stack's frame
        return cyl(r, z1 - z0, (0, 0, z0))

    # the plate: 119.6 x 20.8 x 2.5, its back face on the tip, hung by the hole HOLE_E from one end
    plate = cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_T, centered=(True, True, False)).edges("|Z").fillet(3.0).val()
    plate = plate.translate(V(PLATE_L / 2 - HOLE_E, 0, 0)).cut(zc(HOLE_D / 2, -1, PLATE_T + 1))
    P.append(Part("plate", put(plate), CARBON, "plate", tol=0.1, cut=False))
    # the connector: two M8 halves and the 8 mm ring between them, which hides in the Ti sonotrode's tip
    conn = fuse(zc(CONN_R - 0.2, -CONN_HALF - CONN_RING, -CONN_RING), zc(CONN_R, -CONN_RING, 0.0),
                zc(CONN_R - 0.2, 0.0, CONN_HALF))
    for z in np.arange(-CONN_HALF - CONN_RING + 2.0, -CONN_RING - 0.5, 2.5).tolist() + \
            np.arange(1.5, CONN_HALF - 0.5, 2.5).tolist():                                   # a few threads
        conn = conn.cut(tube(CONN_R + 1, CONN_R - 0.7, 0.8, (0, 0, z)))
    P.append(Part("connector", put(conn.clean()), TITANIUM, "connector", tol=0.05, cut=False))
    # the upper sonotrode (W-Ni-Fe): on the connector's outer half, its face against the plate
    up = cq.Workplane("XY").circle(UPPER_R).extrude(UPPER_L).faces(">Z").edges().chamfer(1.2).val()
    up = up.translate(V(0, 0, PLATE_T)).cut(zc(CONN_R + 0.4, PLATE_T - 1, CONN_HALF + 0.6))
    P.append(Part("upper_sonotrode", put(up), W_ALLOY, "upper", tol=0.1, cut=False))
    # Ti sonotrode: M8 bore and wrench flats at the tip, KF50 flange and a collar at the booster end (back 108-122 mm)
    sono = fuse(zc(SONO_R, -128, 0), zc(17, -122, -114), zc(37, -116, -108))
    sono = sono.cut(zc(CONN_R + 0.4, -CONN_HALF - CONN_RING - 1.0, 1.0))
    for x0, x1 in ((SONO_FLATS / 2, SONO_R + 2), (-SONO_R - 2, -SONO_FLATS / 2)):
        sono = sono.cut(box(x0, x1, -SONO_R - 2, SONO_R + 2, -14, -2))
    P.append(Part("sonotrode", put(sono.clean()), TITANIUM, "sonotrode", tol=0.15, cut=False))
    # booster (1.5:1), transducer and its protective cover: as before, measured back from the tip
    boost = fuse(zc(20, -250, -130), zc(34, -195, -185))
    P.append(Part("booster", put(boost), (0.72, 0.73, 0.76), "booster", tol=0.15, cut=False))
    trans = fuse(zc(36, -350, -250), zc(30, -360, -350), zc(9, -385, -360))
    P.append(Part("transducer", put(trans), (0.25, 0.27, 0.30), "transducer", tol=0.2, cut=False))
    cover = fuse(tube(50, 46, 170, (0, 0, -402)), zc(50, -407, -402).cut(zc(12, -412, -400)),
                 tube(62, 46, 8, (0, 0, -240)))
    P.append(Part("stack_cover", put(cover.clean()), STEEL, "cover", tol=0.3, cut=False))
    return P


# label anchors on the frame (used by the animations and the hero stills)
PANEL_C = np.array([FR_X[1] - 145.0, FR_Y[0] + 20.0, 1350.0])
SWITCH_C = np.array([FR_X[1] - 110.0, FR_Y[0] - 14.0, 1100.0])
# The touchscreen (Audrey, Dec 30: installed, photo E6) on a two-link swing arm, a full-motion monitor mount, from a
# wall plate on the cabinet's front face just above the main switch, beside the chamber's round end (photos G4, G5,
# 8210, 8214). Taped: the plate's top and height, the links, the pivots, the screen's height and depth, and where it
# tilts (photo_readings_2026-12-30.md). Estimated: the plate's x, the screen's width and the pose, drawn as in photo
# E (dims.json touchscreen.*). Heights are above photo H's tape zero, read as the floor (+134 if it is the rail).
HMI_PLATE_X = ax(dim("touchscreen.plate_x"))
HMI_PLATE_Z = (dim("touchscreen.plate_top_z") - dim("touchscreen.plate_h"), dim("touchscreen.plate_top_z"))
_bars = dim("touchscreen.plate_bars")                                                   # mm down from the top
HMI_BARS_Z = [(HMI_PLATE_Z[1] - _bars[k + 1], HMI_PLATE_Z[1] - _bars[k]) for k in (0, 2)]
HMI_ARM_Z = (min(min(b) for b in HMI_BARS_Z) + max(max(b) for b in HMI_BARS_Z)) / 2     # 1243.5: the arm's mid-height
HMI_LINKS = tuple(dim("touchscreen.links"))                                              # (200, 142), pivot to pivot
HMI_PIVOT_D = tuple(dim("touchscreen.pivot_d"))                                          # wall plate, link, head tilt
HMI_W, HMI_H, HMI_D = dim("touchscreen.screen")                                          # 400 (assumed) x 300 x 59
HMI_TURN = dim("touchscreen.pose")[2]                                                    # deg about z: -25 faces front-left
HMI_C = np.array([ax(dim("touchscreen.pose")[0]), dim("touchscreen.pose")[1],
                  HMI_ARM_Z + dim("touchscreen.tilt_below_top") - HMI_H / 2])          # the screen's center
HMI_P0 = np.array([HMI_PLATE_X, FR_Y[0] - 8.0 - HMI_PIVOT_D[0] / 2 - 1.0, HMI_ARM_Z])   # the wall plate's pivot axis


def _hmi_turn(v):
    t = math.radians(HMI_TURN)
    return np.array([v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t), v[2]])


HMI_P2 = HMI_C + _hmi_turn((0.0, HMI_D / 2 + 16.0, HMI_ARM_Z - HMI_C[2]))   # the head's tilt pivot, behind the screen


def _hmi_elbow():
    """The elbow between the wall plate's pivot and the head's, with the links' measured lengths, on the side away from
    the screen's face (behind it)."""
    a_, b_ = HMI_LINKS
    d = HMI_P2[:2] - HMI_P0[:2]
    L = float(np.linalg.norm(d))
    if not abs(a_ - b_) <= L <= a_ + b_:
        raise ValueError(f"touchscreen.pose: the head is {L:.0f} mm from the wall plate's pivot; the arm reaches "
                         f"{abs(a_ - b_):.0f}-{a_ + b_:.0f}")
    e = d / L
    along_ = (a_ ** 2 - b_ ** 2 + L ** 2) / (2 * L)
    h = math.sqrt(max(a_ ** 2 - along_ ** 2, 0.0))
    back = _hmi_turn((0.0, 1.0, 0.0))[:2]
    best = None
    for sgn in (1.0, -1.0):
        p = HMI_P0[:2] + along_ * e + sgn * h * np.array([-e[1], e[0]])
        score = float(np.dot(p - HMI_C[:2], back))
        if best is None or score > best[0]:
            best = (score, p)
    return np.array([best[1][0], best[1][1], HMI_ARM_Z])


HMI_P1 = _hmi_elbow()


def _hbar(a, b, t, z0, z1) -> cq.Shape:
    """A flat bar t thick between two points' (x, y), from z0 to z1."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b[:2] - a[:2]))
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return box(0.0, L, -t / 2, t / 2, z0, z1).rotate(V(0, 0, 0), V(0, 0, 1), ang).translate(V(a[0], a[1], 0.0))


def frame_parts() -> list[Part]:
    """The blue frame: the machine's own cabinet. The induction generator, PLC, relays and pneumatics are built into it
    (side doors left and right), so there is no separate electrical cabinet."""
    P = []
    fx0, fx1 = FR_X
    fy0, fy1 = FR_Y
    P.append(Part("floor", box(-1100, 1450, -700, 1550, -6, 0), FLOOR, "static", tol=2.0, cut=False))
    # the base rails (blue in Audrey's photos A and C) and a leveling foot under each end (measured: dims.json)
    w2, (rz0, rz1) = RAIL_W / 2, RAIL_Z
    rails = [box(x - w2, x + w2, RAIL_Y0, fy1, rz0, rz1) for x in FEET_X]
    rails += [box(FEET_X[0] - w2, FEET_X[1] + w2, fy1 - RAIL_W, fy1, rz0, rz1)]
    P.append(Part("base_frame", fuse(*rails), BLUE, "static", tol=1.0, cut=False))
    feet = [fuse(cyl(10, rz0 + 1, (x, y, 0)), cyl(FOOT_R, 12, (x, y, 0))) for x in FEET_X for y in FEET_Y]
    P.append(Part("feet", compound(*feet), FRAME, "static", tol=0.5, cut=False))
    body = rbox(fx0, fx1, fy0, fy1, FR_Z[0], FR_Z[1], 12)
    nx0, nx1, nz0, nz1 = fx1 - 250, fx1 - 40, FR_Z[1] - 130 - 355, FR_Z[1] - 130     # recess for the GU 500 panel
    body = body.cut(box(nx0, nx1, fy0 - 5, fy0 + 40, nz0, nz1))
    P.append(Part("cabinet", body, BLUE, "static", tol=0.8, cut=False))
    # side doors (left: air, argon, pneumatics; right: PLC, relays, generator control), shown by a seam and a handle
    for side, x in (("l", fx0 - 1.5), ("r", fx1 + 1.5)):
        seam = box(min(x, x + (1 if side == "r" else -1)) - 0.5, max(x, x + (1 if side == "r" else -1)) + 0.5,
                   fy0 + 40, fy1 - 40, FR_Z[0] + 60, FR_Z[1] - 60).cut(
            box(x - 3, x + 3, fy0 + 46, fy1 - 46, FR_Z[0] + 66, FR_Z[1] - 66))
        handle = box(x - 6 if side == "l" else x, x if side == "l" else x + 6, fy0 + 70, fy0 + 90, 1020, 1120)
        P.append(Part(f"side_door_{side}", fuse(seam, handle), (0.05, 0.14, 0.40), "static", tol=0.3, cut=False))
    # melting control panel ("GU 500 AMA") in its recess: white housing, blue LCD, keypad
    px0, px1, pz0, pz1 = nx0 + 35, nx1 - 35, nz1 - 25 - 195, nz1 - 25
    py = fy0 + 40
    P.append(Part("control_panel", rbox(px0, px1, py - 12, py, pz0, pz1, 6), PANEL, "static", tol=0.3, cut=False))
    P.append(Part("panel_lcd", box(px0 + 14, px1 - 14, py - 15, py - 12, pz1 - 80, pz1 - 22), LCD, "static", tol=0.2,
                  cut=False))
    # T4 5:41 and wRc8p2 (T1) 30:13: a row of five soft keys under the LCD, then a pad of two rows of five round keys
    # (the right-hand column with lit LEDs); the old three rows of squares were a guess
    keys = [box(px0 + 14 + 23 * i, px0 + 32 + 23 * i, py - 16, py - 12, pz0 + 74, pz0 + 84) for i in range(5)]
    keys += [fuse(cyl(7, 4, (px0 + 22 + 23 * i, py - 12, pz0 + 22 + 26 * j), (0, -1, 0))) for i in range(5)
             for j in range(2)]
    P.append(Part("panel_keys", compound(*keys), (0.35, 0.36, 0.40), "static", tol=0.2, cut=False))
    # main switch under the panel, right of the chamber: yellow plate, red rotary handle
    sx, sz = SWITCH_C[0], SWITCH_C[2]
    P.append(Part("main_switch", box(sx - 40, sx + 40, fy0 - 10, fy0, sz - 45, sz + 45), YELLOW, "static", tol=0.2,
                  cut=False))
    P.append(Part("main_switch_handle", fuse(cyl(22, 14, (sx, fy0 - 10, sz), (0, -1, 0)),
                                            box(sx - 10, sx + 10, fy0 - 40, fy0 - 20, sz - 35, sz + 37)), RED,
                  "switch", tol=0.2, cut=False))
    # the touchscreen (15.6 in, Weintek cMT2166X in the videos) on its two-link arm (see HMI_C): the wall plate with its
    # pivot barrel, the first link's two bars, the elbow, the second link, and the head's tilt joint on a VESA plate
    p0, p1, p2 = HMI_P0, HMI_P1, HMI_P2
    r0, r1, r2 = (d / 2 for d in HMI_PIVOT_D)
    bz0, bz1 = min(min(b) for b in HMI_BARS_Z), max(max(b) for b in HMI_BARS_Z)
    plate = box(HMI_PLATE_X - 35, HMI_PLATE_X + 35, fy0 - 8, fy0, *HMI_PLATE_Z)
    plate = plate.fuse(box(HMI_PLATE_X - 8, HMI_PLATE_X + 8, p0[1], fy0 - 8, bz0 - 4, bz1 + 4))
    link1 = [_hbar(p0, p1, 12, z0, z1) for z0, z1 in HMI_BARS_Z]
    link2 = _hbar(p1, p2, 14, HMI_ARM_Z - 14, HMI_ARM_Z + 14)
    wd = _hmi_turn((1.0, 0.0, 0.0))
    head = fuse(along(cyl(r2, 60), p2 - wd * 30, wd),
                along(cyl(55, 6), HMI_C + _hmi_turn((0, HMI_D / 2, 0)), _hmi_turn((0, 1, 0))),
                along(cyl(8, 16), HMI_C + _hmi_turn((0, HMI_D / 2, HMI_ARM_Z - HMI_C[2])), _hmi_turn((0, 1, 0))))
    arm = fuse(plate, cyl(r0, bz1 - bz0 + 8, (p0[0], p0[1], bz0 - 4)), *link1, cyl(r1, bz1 - bz0 + 8, (p1[0], p1[1], bz0 - 4)),
               link2, cyl(r1, 36, (p2[0], p2[1], HMI_ARM_Z - 18)), head)
    P.append(Part("hmi_arm", arm, BLACK, "static", tol=0.4, cut=False))
    hw, hh, hd = HMI_W / 2, HMI_H / 2, HMI_D / 2
    hmi = rbox(-hw, hw, -hd, hd, -hh, hh, 8)
    hmi_screen = box(-hw + 14, hw - 14, -hd - 4, -hd + 1, -112, 112)
    widgets = [box(-170 + 70 * i, -120 + 70 * i, -hd - 6, -hd - 3, 40 - 40 * j, 62 - 40 * j)
               for i in range(5) for j in range(3) if (i + j) % 2 == 0]
    rot = lambda s: s.rotate(V(0, 0, 0), V(0, 0, 1), HMI_TURN).translate(V(*HMI_C))
    P.append(Part("hmi", rot(hmi), BLACK, "static", tol=0.4, cut=False))
    P.append(Part("hmi_screen", rot(hmi_screen), SCREEN, "static", tol=0.3, cut=False))
    P.append(Part("hmi_widgets", rot(compound(*widgets)), (0.55, 0.70, 0.85), "static", tol=0.3, cut=False))
    P.append(Part("cabinet_ports", compound(cyl(30, 14, (fx0, 450, 660), (-1, 0, 0)),
                                            cyl(12, 12, (fx0, 520, 1180), (-1, 0, 0))), STEEL_DK, "static",
                  tol=0.3, cut=False))
    # the furnace's top plate: the chamber's lid, D-shaped like the chamber
    # it reaches 40 mm past the chamber's left face, under the furnace body's overhang
    xl = CH_X[0] - 40.0
    top = (cq.Workplane("XY").workplane(offset=Z_PLATFORM[0]).moveTo(xl, CH_Y[0]).lineTo(CH_X[1], CH_Y[0])
           .threePointArc((CH_RIGHT, 0.0), (CH_X[1], CH_Y[1])).lineTo(xl, CH_Y[1]).close()
           .extrude(Z_PLATFORM[1] - Z_PLATFORM[0])).val().cut(cyl(20, 40, (0, 0, Z_PLATFORM[0] - 10)))
    P.append(Part("platform", top, STEEL, "furnace", tol=0.5))
    return P


def utility_parts() -> list[Part]:
    P = []
    # argon 5N cylinder, chained at the back left, with a two-gauge regulator
    ax, ay = -560.0, 760.0
    bottle = fuse(cyl(115, 1250, (ax, ay, 0)), sphere(115, (ax, ay, 1250)), cyl(30, 140, (ax, ay, 1300)))
    P.append(Part("argon_cylinder", bottle, ARGON_BOTTLE, "utilities", tol=1.0, cut=False))
    reg = fuse(cyl(16, 70, (ax, ay, 1440)), cyl(30, 60, (ax, ay - 30, 1495), (0, 1, 0)),
               cyl(26, 16, (ax - 40, ay - 10, 1470), (0, -1, 0)), cyl(26, 16, (ax + 40, ay - 10, 1470), (0, -1, 0)),
               cyl(8, 90, (ax - 40, ay, 1470), (1, 0, 0)))
    P.append(Part("argon_regulator", reg, BRASS, "utilities", tol=0.3, cut=False))
    P.append(Part("argon_gauges", compound(cyl(22, 2, (ax - 40, ay - 26, 1470), (0, -1, 0)),
                                           cyl(22, 2, (ax + 40, ay - 26, 1470), (0, -1, 0))), PANEL, "utilities",
                  tol=0.2, cut=False))
    # vacuum pump on the floor at the left, oil sight glass on its end
    vx, vy = -650.0, 230.0
    pump = fuse(rbox(vx - 230, vx + 230, vy - 110, vy + 110, 0, 40, 10), cyl(95, 230, (vx - 220, vy, 150), (1, 0, 0)),
                rbox(vx + 20, vx + 210, vy - 100, vy + 100, 40, 260, 20))
    P.append(Part("vacuum_pump", pump, PUMP, "utilities", tol=0.8, cut=False))
    P.append(Part("pump_sight_glass", cyl(18, 4, (vx + 60, vy - 103, 110), (0, -1, 0)), (0.95, 0.70, 0.15),
                  "utilities", tol=0.2, cut=False))
    # heat exchanger (recirculating, chilled-water side) behind the cabinet on the right
    hx0 = np.array([680.0, 140.0])
    hxb = rbox(hx0[0], hx0[0] + 480, hx0[1], hx0[1] + 560, 0, 900, 15)
    P.append(Part("heat_exchanger", hxb, HX, "utilities", tol=0.8, cut=False))
    grille = [box(hx0[0] + 60, hx0[0] + 420, hx0[1] - 3, hx0[1], 120 + 40 * k, 136 + 40 * k) for k in range(9)]
    P.append(Part("hx_grille", compound(*grille), (0.55, 0.57, 0.60), "utilities", tol=0.3, cut=False))
    P.append(Part("hx_display", box(hx0[0] + 140, hx0[0] + 340, hx0[1] - 4, hx0[1], 700, 800), SCREEN, "utilities",
                  tol=0.3, cut=False))
    # compressed-air drop: filter-regulator on the wall at the back left
    P.append(Part("air_frl", fuse(box(-320, -230, 980, 1000, 1350, 1520), cyl(26, 40, (-275, 960, 1430), (0, 1, 0))),
                  (0.35, 0.36, 0.40), "utilities", tol=0.3, cut=False))
    return P


def pipe_routes() -> dict[str, dict]:
    """Utility lines as centre-line polylines (rendered as tubes by PyVista, not CadQuery)."""
    cover_end = on_axis(401)
    fx0, fx1 = FR_X
    return {
        "water_supply": dict(color=WATER_IN, r=7, pts=[(678, 300, 260), (640, 320, 150), (600, 360, 140),
                                                        (fx1 + 2, 400, 400), (fx1 + 2, 420, 900)]),
        "water_return": dict(color=WATER_OUT, r=7, pts=[(678, 360, 290), (645, 380, 170), (605, 420, 160),
                                                         (fx1 + 2, 460, 420), (fx1 + 2, 480, 950)]),
        "argon": dict(color=ARGON_LINE, r=4, pts=[(-600, 755, 1470), (-650, 740, 1440), (-520, 700, 1200),
                                                  (-300, 560, 1150), (fx0 - 2, 520, 1180)]),
        "air": dict(color=AIR_LINE, r=4, pts=[(-275, 955, 1430), (-275, 880, 1300), (-330, 400, 800),
                                              (-340, 0, 640), tuple(cover_end + np.array([-20, 0, -8]))]),
        "vacuum": dict(color=VAC_LINE, r=17, pts=[(-500, 230, 270), (-470, 240, 420), (-380, 330, 560),
                                                  (-280, 420, 640), (fx0 - 2, 450, 660)]),
        # the ultrasonic tower's cable (PR 318): from the stack cover's end, at its lowest TOWER_CABLE_LOW (Audrey:
        # 620 above the floor), to the cabinet's left side; the route is assumed
        "tower_cable": dict(color=BLACK, r=5, pts=tower_cable_pts()),
    }


TOWER_CABLE_LOW = dim("tower.cable_low_z")


def tower_cable_pts() -> list:
    """The tower cable's control points, its sag placed so the drawn spline's lowest point is TOWER_CABLE_LOW."""
    e = on_axis(401) + np.array([-14.0, 0.0, -12.0])
    fx0 = FR_X[0]
    low = TOWER_CABLE_LOW + 3.9
    return [tuple(e), (e[0] - 10, 40.0, low + 12), (-300.0, 170.0, low), (-200.0, 280.0, low + 20),
            (fx0 - 3, 330.0, 700.0)]


def room_parts() -> list[Part]:
    """The surroundings, kept apart from the machine (group "room"; parts(room=True) adds them): the concrete floor
    round Mark A with the tape cross, the antistatic mat, the walkway line 400 mm in front of Mark A, the walls left,
    right and behind, the ceiling, the nearest outlet and the big red switch (Audrey, Dec 29; dims.json)."""
    P = []
    a = MARK_A
    wl, wr, wb = ax(dim("room.wall_left_x")), ax(dim("room.wall_right_x")), dim("room.wall_back_y")
    zc = dim("room.ceiling_z")
    y_front = dim("room.walkway_y") - 1600.0
    P.append(Part("room_floor", box(wl, wr, y_front, wb, -20.0, -6.0), (0.72, 0.72, 0.70), "room", tol=2.0,
                  cut=False))
    m0, m1, m2, m3 = dim("room.mat")
    P.append(Part("room_mat", box(ax(m0), ax(m1), m2, m3, 0.0, dim("room.mat_t")), (0.36, 0.37, 0.40), "room",
                  tol=1.0, cut=False))
    yw = dim("room.walkway_y")
    P.append(Part("room_walkway_line", box(wl, wr, yw - 25.0, yw, 0.0, 1.0), (0.85, 0.12, 0.10), "room", tol=1.0,
                  cut=False))
    tape = compound(box(a[0] - 60, a[0] + 60, -12, 12, 0.0, 0.4), box(a[0] - 12, a[0] + 12, -90, 90, 0.0, 0.4))
    P.append(Part("room_mark_a", tape, (0.93, 0.89, 0.72), "room", tol=0.3, cut=False))
    P.append(Part("room_walls", compound(box(wl - 120.0, wl, y_front, wb + 120.0, 0.0, zc),
                                         box(wr, wr + 120.0, y_front, wb + 120.0, 0.0, zc),
                                         box(wl, wr, wb, wb + 120.0, 0.0, zc)), (0.86, 0.85, 0.82), "room", tol=2.0,
                  cut=False))
    P.append(Part("room_ceiling", box(wl, wr, y_front, wb, zc, zc + 60.0), (0.80, 0.80, 0.80), "room", tol=2.0,
                  cut=False))
    o = dim("room.outlet")
    P.append(Part("room_outlet", box(ax(o[0]) - 40, ax(o[0]) + 40, o[1] - 30, o[1], o[2] - 60, o[2] + 60),
                  (0.95, 0.95, 0.93), "room", tol=0.5, cut=False))
    s = dim("room.red_switch")
    P.append(Part("room_red_switch", fuse(box(ax(s[0]) - 70, ax(s[0]) + 70, s[1] - 60, s[1], s[2] - 90, s[2] + 90),
                                          cyl(32, 30, (ax(s[0]), s[1] - 60, s[2]), (0, -1, 0))),
                  RED, "room", tol=0.5, cut=False))
    a = dim("services.compressed_air")   # E3: the copper compressed-air line from the ceiling into the cabinet's top
    P.append(Part("room_air_drop", cyl(3.0, zc - FR_Z[1], (ax(a[0]), a[1], FR_Z[1])), COPPER, "room", tol=0.3,
                  cut=False))
    return P


def zone_parts() -> list[Part]:
    """Keep-out volumes from the readings (group "zones", see-through): the handles' sweep when a person works them
    (180 mm beyond the underside's 240, to x +-300 about the axis, above the KF face), and the 111 mm circle about
    Mark A that the cone's swing-out path must keep clear (whether and where it swings is open), and Audrey's stay-out
    zone of Dec 30: everything right of the couplings' closest edge, from the couplings down to the floor (its left edge
    and the floor measured; its top, front, back and right end assumed: dims.json zones.stay_out_*)."""
    reach = dim("chamber.depth") / 2 + dim("handles.clear_beyond")
    hz = box(CHUTE_X - reach, CHUTE_X + reach, CH_Y[0] - 40.0, CH_Y[0] + 40.0, KF_FACE, CH_BOTTOM)
    sw = cyl(dim("cone.swing_clear_r"), KF_FACE, (CHUTE_X, 0, 0))
    sx, sy, sz = dim("zones.stay_out_x"), dim("zones.stay_out_y"), dim("zones.stay_out_z")
    so = box(ax(sx[0]), ax(sx[1]), sy[0], sy[1], sz[0], sz[1])
    return [Part("zone_handles", hz, (0.95, 0.75, 0.10), "zones", opacity=0.25, tol=1.0, cut=False),
            Part("zone_cone_swing", sw, (0.95, 0.45, 0.10), "zones", opacity=0.25, tol=1.0, cut=False),
            Part("zone_stay_out", so, (0.85, 0.15, 0.50), "zones", opacity=0.25, tol=1.0, cut=False)]


# How each part's place and size are known (PR 318): "measured" (from the readings at the machine), "partly" (its
# place or main size measured, the rest from the videos or assumed), "video", "vendor" or "assumed". Parts not listed
# are "video". The comparison is in notes/repowder_readings.md; dims.json has each number.
PART_STATUS = {
    "chute": "measured", "cone_couplings": "measured", "cone_hoses": "partly",
    "cone_latch_l": "partly", "cone_latch_l_grip": "partly", "cone_latch_r": "partly", "cone_latch_r_grip": "partly",
    "chamber": "partly", "chamber_slots": "partly", "catch_bowl": "partly", "cabinet": "partly",
    "base_frame": "measured", "feet": "measured", "floor": "measured",
    "argon_cylinder": "assumed", "argon_regulator": "assumed", "argon_gauges": "assumed", "vacuum_pump": "assumed",
    "pump_sight_glass": "assumed", "heat_exchanger": "assumed", "hx_grille": "assumed", "hx_display": "assumed",
    "air_frl": "assumed", "valve": "video", "valve_handle": "video",
    "room_floor": "measured", "room_mat": "partly", "room_walkway_line": "measured", "room_mark_a": "measured",
    "room_walls": "measured", "room_ceiling": "partly", "room_outlet": "measured", "room_red_switch": "measured",
    "zone_handles": "measured", "zone_cone_swing": "measured", "zone_stay_out": "partly",
    "hmi_arm": "partly", "hmi": "partly", "hmi_screen": "partly", "hmi_widgets": "partly", "room_air_drop": "partly",
}


def part_status(name: str) -> str:
    return PART_STATUS.get(name, "video")


def parts(cup: bool = True, room: bool = False, zones: bool = False) -> list[Part]:
    """Every part, as built. cup=False leaves the cup off (CUP_PARTS; off at the machine since Dec 2026); room=True adds
    the surroundings and zones=True the keep-out volumes, which meshes() and the scenes never include."""
    P = furnace_parts() + hood_parts() + chamber_parts() + stack_parts() + frame_parts() + utility_parts()
    if not cup:
        P = [p for p in P if p.name not in CUP_PARTS]
    if room:
        P += room_parts()
    if zones:
        P += zone_parts()
    return P


# ------------------------------------------------------------------------ variants built per frame
def pool_solid(level: float) -> cq.Shape:
    """Melt standing `level` mm above Z_CR (negative: still in the floor cone), round the rod."""
    rr = SEALING_ROD_D / 2 + 0.4
    if level <= floor_z(rr) + 0.5:
        level = floor_z(rr) + 0.5
    if level >= 0:
        pts = [(rr, floor_z(rr)), (CRUCIBLE_ID / 2 - 0.3, -0.3), (CRUCIBLE_ID / 2 - 0.3, level), (rr, level)]
    else:
        r_l = CRUCIBLE_ID / 2 * (1 + level / FLOOR_CONE_H)
        pts = [(rr, floor_z(rr)), (r_l - 0.3, level), (rr, level)]
    return lathe(pts, Z_CR)


def powder_solid(level: float) -> cq.Shape:
    """Powder heap in the container, `level` mm deep at the wall, slightly heaped in the middle."""
    level = max(level, 2.0)
    r = CONT_R - 5
    pts = [(0, 4), (r - 14, 4), (r, 18), (r, level), (0, level + min(18.0, level * 0.3))]
    if level < 18:
        pts = [(0, 4), (r - 14, 4), (r - 14 + level * 0.7, level), (0, level + 3)]
    return lathe(pts, CONT_Z[0], CHUTE_X)


# ------------------------------------------------------------------------------- tessellation
def _poly(shape: cq.Shape, tol: float):
    import pyvista as pv
    verts, tris = shape.tessellate(tol, 0.3)
    if not tris:
        return None
    pts = np.array([(v.x, v.y, v.z) for v in verts], float)
    faces = np.hstack([[3, *t] for t in tris]).astype(np.int64)
    return pv.PolyData(pts, faces)


def tess(shape: cq.Shape, tol: float = 0.4, split_cut: bool = False):
    """PyVista mesh of a CadQuery shape. With split_cut, returns (body, cut faces lying on y = 0)."""
    import pyvista as pv
    body, cut = [], []
    for f in shape.Faces():
        p = _poly(f, tol)
        if p is None:
            continue
        if split_cut and f.geomType() == "PLANE":
            bb = f.BoundingBox()
            if abs(bb.ymin) < 1e-4 and abs(bb.ymax) < 1e-4:
                cut.append(p)
                continue
        body.append(p)

    def merge(ps):
        if not ps:
            return None
        m = pv.merge(ps, merge_points=False) if len(ps) > 1 else ps[0]
        return m.compute_normals(split_vertices=True, feature_angle=40, auto_orient_normals=False)

    return (merge(body), merge(cut)) if split_cut else merge(body)


def halve(shape: cq.Shape) -> cq.Shape:
    """Keep y >= 0 (the camera looks from -y, so the cut faces point at it)."""
    return shape.cut(box(-3000, 3000, -3000, 0, -3000, 3000))


def _source_hash() -> str:
    """The model's source and the stack's set-up (VIZ3D_STACK), so each set-up has its own cached meshes."""
    return hashlib.sha1(Path(__file__).read_bytes() + DIMS_PATH.read_bytes() + repr(SETUP).encode()).hexdigest()[:12]


def meshes(force: bool = False) -> dict:
    """{name: dict(whole=mesh, half=mesh or None, half_cut=mesh or None, color, group, opacity)} (cached)."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"meshes_{_source_hash()}.pkl"
    if path.exists() and not force:
        return pickle.loads(path.read_bytes())
    out = {}
    for p in parts():
        whole = tess(p.shape, p.tol)
        half = half_cut = None
        gone = False
        if p.cut:
            try:
                h = halve(p.shape)
                if h.isValid() and h.Volume() > 1e-3:
                    half, half_cut = tess(h, p.tol, split_cut=True)
                else:
                    gone = p.shape.BoundingBox().ymax <= 1e-6
            except Exception as exc:  # noqa: BLE001 - a failed boolean just means no cutaway for that part
                print("halve failed:", p.name, exc)
        out[p.name] = dict(whole=whole, half=half, half_cut=half_cut, color=p.color, group=p.group,
                           opacity=p.opacity, cut=p.cut, gone=gone)
    path.write_bytes(pickle.dumps(out))
    return out


def variant_meshes(force: bool = False) -> dict:
    """Melt-pool and powder-heap meshes at a series of levels (whole and halved), cached."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"variants_{_source_hash()}.pkl"
    if path.exists() and not force:
        return pickle.loads(path.read_bytes())
    pool_levels = np.linspace(-14, 37, 35)
    powder_levels = np.linspace(3, 70, 24)
    out = {"pool_levels": pool_levels, "powder_levels": powder_levels, "pool": [], "pool_half": [],
           "powder": [], "powder_half": []}
    for lv in pool_levels:
        s = pool_solid(lv)
        out["pool"].append(tess(s, 0.1))
        out["pool_half"].append(tess(halve(s), 0.1, split_cut=True))
    for lv in powder_levels:
        s = powder_solid(lv)
        out["powder"].append(tess(s, 0.3))
        out["powder_half"].append(tess(halve(s), 0.3, split_cut=True))
    path.write_bytes(pickle.dumps(out))
    return out


if __name__ == "__main__":
    import time
    t = time.time()
    m = meshes(force=True)
    print(f"{len(m)} parts in {time.time() - t:.0f} s")
    for k, v in m.items():
        print(f"  {k:22s} {v['group']:12s} {v['whole'].n_cells if v['whole'] is not None else 0:7d} tris"
              f"{'  (cutaway)' if v['half'] is not None else ''}")
    t = time.time()
    variant_meshes(force=True)
    print(f"variants in {time.time() - t:.0f} s")
