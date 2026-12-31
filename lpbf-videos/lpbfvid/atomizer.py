"""PR 318's detailed rePowder, standing where PR 441 puts the atomizer station in CB154.

The machine is PR 318's own model (`vertical-lab/repowder/model.py`), at the commit `fetch_sources.sh` pins as RP_SHA
(e80a925, 2026-12-31: refined with Audrey Christiansen's Dec 29 readings at the machine; every dimension, with its
source and status, is in `repowder/dims.json` beside it, and `repowder/export/README.md` describes it), loaded with its
own loader
(`alloy_atomize.load_rp`: every part in a group `rp:<name>` riding on the group `rp`, the furnace and chamber
parts added whole and halved so `cut()` can open them). Its melt pool, powder heap, pour stream, plate film,
droplets and argon tint are PR 318's too (`alloy_atomize.Pool`, `Powder`, `add_stream`, `Particles`, `add_gas`).
Nothing of the machine is redrawn here.

    room = cb154.Room(sc, skip_stations=("atomizer",))        # or stage.build(sc, skip_stations=("atomizer",))
    atom = atomizer.Atomizer(sc, room)
    atom.W((0, 0, 1300))            # a point in the model's frame -> world
    atom.hood(110)                  # lid swung up, degrees (0 shut)
    atom.lever(95)                  # sealing-rod lever swung up, degrees (0 down, the rod in the pour hole)
    atom.rod_lift(12)               # the rod lifted: the pour hole open
    atom.cut(1.0)                   # furnace and chamber cut open at the model's y = 0 (seen from the front)
    atom.set_crucible(False)        # the furnace's own crucible hidden (an arm is bringing one)
    atom.seat                       # 4x4 world: where a crucible's base centre sits in the coil
    atom.crucible_mesh()            # the crucible alone, base centre at the origin (for the ones on the bench)
    atom.container_group            # "rp:container": the powder container under the chamber (see powdercan.py)

Frame: the model's is millimetres, z up from the floor, the furnace axis at x = y = 0, the operator at -y, the
cabinet behind at +y. PR 441's station also faces page-down (world -y), so the model is only translated. Mark A, the
point Audrey taped on the floor under the cone's axis and the origin of PR 318's export, is model (288, 0, 0)
(M.MARK_A): `atom.mark_a(p)` turns a model point into Mark A's frame.

Where it stands: PR 441's station is the centre of a 1000 x 800 mm footprint at plan (7.15, 1.65) ft. The model's
footprint as the videos drew it (base frame and feet, 764 x 815 mm, centre FOOT_C) is centred there and then moved
80 mm toward page-right and 32 mm toward the page-top wall (SHIFT), still inside PR 441's envelope side to side.
Without that the model's ultrasonic stack, which reaches 635 mm left of the footprint's centre where PR 441's simple
model reaches 460, would stand 69 mm inside the consumables desk's end and 25 mm inside the heat exchanger. Since
e80a925 the base rails and feet are measured (x -212..533, y 4..665 in the model's frame, BASE_FRAME): 96 mm further
left, starting 154 mm further back. The cabinet, chamber and furnace are where they were relative to the furnace axis,
apart from the cabinet's front (17 mm nearer the operator) and underside (41 mm lower) and the chamber's underside
(5 mm higher), so the placement keeps FOOT_C, and the furnace axis stays where it was in CB154. Re-centring on the
measured feet would move the whole machine 96.5 mm toward page-right and 77 mm toward the aisle, and every arm path
video 4a plans against it.

What changed at e80a925 that the videos see (PR 318's own list: byu-vcl PR 318, issuecomment-8238872463):
  * the cone under the chamber is the measured one (KF-50 flange face 246 mm up, neck, spigot, side port at 0 deg,
    funnel and frame), with its two toggle latches (green grips down to 335) and the water couplings and hoses on its
    right (0 deg) side, in place of the videos' short cone;
  * the cup (the clamp, the container with its own valve and lever, the splash plate) is the videos', moved 50 mm
    down onto the measured joint (M.CUP_DZ): the container's base is at z 10, its lever's outer end at z 225;
  * the videos' valve between the cone and the clamp is not on the measured machine (M.VIDEO_ONLY); PR 318 keeps it in
    model.py for older scenes and leaves it out of every export, and so does this (HIDE);
  * the blue cabinet's front is at y 148 and its underside at z 134; the base rails and feet as above; the tower's
    cable, sagging to 620 mm, is drawn (the other pipe runs stay out, below).

One correction to PR 318's numbers is made here (DIM_FIXES), before its meshes are built: the hose loop's far leg.

Audrey's keep-out (digital-alloy-lab readings.md, "What changes" 4, her answer of Dec 30): stay out of everything
right of the couplings, from the couplings down to the floor, from 65.97 mm right of the cone's axis. KEEP_OUT is that
box in Mark A's frame, and lpbfvid.keepout checks the arms and the lift against it frame by frame (ARM_AUDIT=1).

Left out, because CB154 already has them where PR 441 documents them or because they are marks, not objects:
the model's own floor, argon cylinder, vacuum pump, heat exchanger, air unit and the pipe runs to them; the
coloured widgets on its touchscreen and the hot-surface sticker on the lid; the four cold slugs in the crucible
(this cycle's charge is dosed into the crucible); and the videos' valve (above). The model carries no lettering.
"""
from __future__ import annotations

import hashlib
import json

import numpy as np

from . import base
from .base import R, T

import alloy_atomize as AA        # noqa: E402  (PR 318)

M = AA.M
g = AA.g

if not hasattr(M, "KF_FACE"):
    raise SystemExit(f"{M.__file__} is PR 318's rePowder model from before 2026-12-31: run ./fetch_sources.sh, which "
                     "lays repowder/model.py and dims.json over the pipeline at RP_SHA")

# Corrections to PR 318's dims.json, made before its meshes are built (and in their cache's key, so a mesh cache built
# without them is never read back with them, or the other way round). Not changed upstream: PR 318 is its own thread.
DIM_FIXES = {
    # the hose loop's far leg: Audrey's 166 mm was taken to the hose's near side (her answer of Dec 30 to photo
    # question 4, digital-alloy-lab readings.md), so the 18 mm hose spans 166-184 mm from the axis and its centre line,
    # which hose_paths() places, is at 175 (Sterling, PR 488, 2026-12-31)
    "couplings.loop_far_r": 175.0,
}
for _k, _v in DIM_FIXES.items():
    if M.DIMS[_k]["value"] != _v:
        M.DIMS[_k] = dict(M.DIMS[_k], value=_v, was=M.DIMS[_k]["value"], fixed_in="lpbf-videos/lpbfvid/atomizer.py")
if not getattr(M._source_hash, "with_fixes", False):
    _hash0 = M._source_hash

    def _source_hash():
        return hashlib.sha1((_hash0() + json.dumps(DIM_FIXES, sort_keys=True)).encode()).hexdigest()[:12]
    _source_hash.with_fixes = True
    M._source_hash = _source_hash

# where the model stands (see the docstring): FOOT_C is the model point put at PR 441's station centre, less SHIFT. It is
# the centre of the base frame and feet as the videos drew them (x -125..639, y -150..665); the measured ones (e80a925)
# are BASE_FRAME, centre (160.5, 334.5), and the placement keeps FOOT_C so the furnace axis stays put
FOOT_C = (257.0, 257.5)
SHIFT = (80.0, 32.0)              # see the docstring
BASE_FRAME = (M.FEET_X[0] - M.RAIL_W / 2, M.FEET_X[1] + M.RAIL_W / 2, M.RAIL_Y0, M.FR_Y[1])   # x0, x1, y0, y1
HIDE = ("argon_cylinder", "argon_regulator", "argon_gauges", "vacuum_pump", "pump_sight_glass", "heat_exchanger",
        "hx_grille", "hx_display", "air_frl", "hmi_widgets", "hood_hot_label", "slug0", "slug1", "slug2", "slug3",
        *M.VIDEO_ONLY)
SHOW_PIPES = ("tower_cable",)     # of the model's pipe runs, only the tower's cable (Audrey: its low point at 620)
CRUCIBLE_ACTORS = ("crucible", "crucible#cut", "w:crucible")
HOOD_OPEN = AA.HOOD_OPEN          # 110 degrees
LEVER_UP = M.ARM_RAISED           # 95 degrees
# the container, which hangs on the cone's KF joint: its base centre, and its valve lever's outer end on it. The lever
# is the one alloy_atomize.movie, section 5, takes the container by; the points are the container's own, so they move
# with the cup (M.CUP_DZ: -50 at e80a925, the base from z 60 to 10 and the lever's end from z 275 to 225)
CONT_BASE = np.array([M.CHUTE_X, 0.0, M.CONT_Z[0]])
HANDLE_ON_CAN = np.array([68.0, -94.0, 215.0])
HANDLE = CONT_BASE + HANDLE_ON_CAN               # (356, -94, 225), model frame
# Audrey's keep-out, Mark A's frame (x0, x1, y0, y1, z0, z1): x from the couplings' closest edge (couplings.edge_r,
# 65.97) to the cabinet's right side (cabinet.x); z from the floor up to the couplings' top (the elbow on their stub, 11
# mm round its centre at couplings.stub_z, 320). Those are hers ("from the couplings down to the floor"). Its depth is
# our reading: from the chamber's front face (chamber.front_y, -120) back to the cabinet's front (cabinet.front_y, 148),
# the space under the chamber where the couplings and both hoses hang (the hoses reach y -23 at the front), since the
# same note says "the arm works from the left or the front". KEEP_OUT_Y0_STRICT is the other reading, the floor in
# front of it out to the walkway line too (room.walkway_y, -400)
KEEP_OUT = (M.dim("couplings.edge_r"), M.dim("cabinet.x")[1], M.dim("chamber.front_y"), M.dim("cabinet.front_y"),
            0.0, M.dim("couplings.stub_z") + 11.0)
KEEP_OUT_Y0_STRICT = M.dim("room.walkway_y")


class Atomizer:
    group = "rp"

    def __init__(self, sc, room, effects=True):
        self.sc, self.room = sc, room
        sx, sy = room.station("atomizer")["xy"]
        self.origin = np.array([sx - FOOT_C[0] + SHIFT[0], sy - FOOT_C[1] + SHIFT[1], 0.0])
        AA.RP[:] = self.origin                     # alloy_atomize's own helpers (W, cam, knob_grasp) follow
        self.meshes = AA.load_rp(sc)               # sets sc.gmat["rp"] = T(RP)
        sc.parent["rp"] = room.group
        for n in list(sc.actors):
            base_name = n[2:] if n.startswith("w:") else n.split("#")[0]
            if base_name in HIDE or (n.startswith("rp pipe ") and n[len("rp pipe "):] not in SHOW_PIPES):
                sc.alpha[n] = 0.0
                sc.base_alpha[n] = 0.0
        # the nozzle and its holder stay in the furnace when the crucible is lifted out
        sc.parent[g("nozzle")] = "rp"
        sc.parent[g("holder")] = "rp"
        self.crucible_z0 = float(self.meshes["crucible"]["whole"].bounds[4])      # 1185 mm: the crucible's base
        self.rim_z = float(M.RIM)
        self.container_group = g("container")
        self.crucible_group = g("crucible")
        self.has_crucible = True
        self.pool = self.powder = self.spray = None
        if effects:
            self.pool = AA.Pool(sc, level=-30)
            self.powder = AA.Powder(sc, level=0)
            AA.add_stream(sc)
            AA.add_gas(sc)
            self.spray = AA.Particles(sc, "spray", AA.MELT, size=5.0, slowmo=0.22, seed=3)
        self.state = dict(hood=0.0, lever=0.0, rod=0.0, cut=0.0, clamp=1.0)
        self.hood(0.0)
        self.lever(0.0)
        self.flange_clamp(1.0)
        self.cut(0.0)

    # ------------------------------------------------------------------ frames
    def W(self, p):
        """A point in the model's frame -> world."""
        return np.asarray(p, float) + self.origin

    @staticmethod
    def mark_a(p):
        """A point in the model's frame -> Mark A's (PR 318's export: the floor under the cone's axis)."""
        return np.asarray(p, float) - M.MARK_A

    def from_world(self, p):
        """A world point -> Mark A's frame."""
        return np.asarray(p, float) - self.origin - M.MARK_A

    def cam(self, eye, at):
        """A camera given in the model's frame."""
        return [tuple(self.W(eye)), tuple(self.W(at)), (0, 0, 1)]

    @property
    def seat(self):
        """4x4 world: a crucible's base centre when it sits in the coil."""
        return T(self.W((0.0, 0.0, self.crucible_z0)))

    @property
    def furnace_top(self):
        """World point on the furnace axis at the housing's top (the lid's seat), 1345 mm up."""
        return self.W((0.0, 0.0, M.BODY_TOP))

    def crucible_mesh(self):
        """The model's crucible alone, its base centre at the origin, z up (115 mm tall, 76 mm across)."""
        return self.meshes["crucible"]["whole"].translate((0.0, 0.0, -self.crucible_z0), inplace=False)

    def top_insulation_mesh(self):
        """The top insulation (the filling cone that sits on the crucible's rim), its underside centre at the origin."""
        return self.meshes["top_insulation"]["whole"].translate((0.0, 0.0, -self.rim_z), inplace=False)

    # ------------------------------------------------------------------ the furnace's own crucible and cone
    def set_crucible(self, present: bool):
        """Show or hide the furnace's own crucible (hidden while an arm carries one in or out)."""
        self.has_crucible = bool(present)
        for n in CRUCIBLE_ACTORS:
            if n in self.sc.actors:
                self.sc.alpha[n] = 1.0 if present else 0.0

    def set_top_insulation(self, present: bool):
        for n in ("top_insulation", "top_insulation#cut", "w:top_insulation"):
            if n in self.sc.actors:
                self.sc.alpha[n] = 1.0 if present else 0.0

    # ------------------------------------------------------------------ joints (alloy_atomize's own)
    def hood(self, deg):
        self.state["hood"] = float(deg)
        AA.hood(self.sc, deg)

    def lever(self, deg):
        self.state["lever"] = float(deg)
        AA.lever(self.sc, deg)

    def rod_lift(self, mm):
        self.state["rod"] = float(mm)
        AA.rod_lift(self.sc, mm)

    def flange_clamp(self, f):
        """1 shut round the container's joint, 0 open."""
        self.state["clamp"] = float(f)
        AA.flange_clamp(self.sc, f)

    def cut(self, f, part="all"):
        """0 whole .. 1 cut open at the model's y = 0. part: "all", "furnace" or "chamber"."""
        self.state["cut"] = float(f)
        groups = None if part == "all" else (AA.FUR_G if part == "furnace" else AA.CH_G)
        AA.set_cut(self.sc, f, groups)

    def coil_glow(self, on):
        AA.coil_glow(self.sc, on)

    def gas(self, a):
        AA.set_gas(self.sc, a)

    def stream(self, on, thick=1.0, frac=1.0):
        AA.stream(self.sc, on, thick, frac)

    def film(self, on):
        AA.film(self.sc, on)

    def shake(self, on):
        AA.shake(self.sc, on)

    def to(self, **target):
        """update(u): hood / lever / rod / clamp / cut eased from where they are to `target`."""
        start = {}
        setters = dict(hood=self.hood, lever=self.lever, rod=self.rod_lift, clamp=self.flange_clamp, cut=self.cut)

        def up(u):
            if not start:
                start.update({k: self.state[k] for k in target})
            for k, v in target.items():
                setters[k](start[k] + (v - start[k]) * u)
            if u >= 1.0:
                start.clear()
        return up

    # ------------------------------------------------------------------ the powder container
    def container_base(self):
        """World point: the container's base centre where it hangs under the chamber (model z 10 since e80a925)."""
        return self.W(CONT_BASE)

    def handle_grasp(self):
        """4x4 world tool pose on the container's handle bar while it hangs on the machine: level, from the front
        and a little from the right, fingers closing vertically (PR 318's own grasp, alloy_atomize.movie section 5)."""
        import math
        import props as P
        a = np.array([math.sin(math.radians(-15.0)), math.cos(math.radians(-15.0)), 0.0])
        return P.tcp_frame(self.W(HANDLE), a, 90.0)
