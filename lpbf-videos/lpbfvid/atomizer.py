"""PR 318's detailed rePowder, standing where PR 441 puts the atomizer station in CB154.

The machine is PR 318's own model (`vertical-lab/repowder/model.py`), loaded with its own loader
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
cabinet behind at +y. PR 441's station also faces page-down (world -y), so the model is only translated.

Where it stands: PR 441's station is the centre of a 1000 x 800 mm footprint at plan (7.15, 1.65) ft. The model's
own footprint (base frame and feet, 764 x 815 mm) is centred there and then moved 80 mm toward page-right and
32 mm toward the page-top wall (SHIFT), still inside PR 441's envelope side to side. Without that the model's
ultrasonic stack, which reaches 635 mm left of the footprint's centre where PR 441's simple model reaches 460,
would stand 69 mm inside the consumables desk's end and 25 mm inside the heat exchanger.

Left out, because CB154 already has them where PR 441 documents them or because they are marks, not objects:
the model's own floor, argon cylinder, vacuum pump, heat exchanger, air unit and the pipe runs to them; the
coloured widgets on its touchscreen and the hot-surface sticker on the lid; the four cold slugs in the crucible
(this cycle's charge is dosed into the crucible). The model carries no lettering.
"""
from __future__ import annotations

import numpy as np

from . import base
from .base import R, T

import alloy_atomize as AA        # noqa: E402  (PR 318)

M = AA.M
g = AA.g

FOOT_C = (257.0, 257.5)           # centre of the model's base frame and feet (x -125..639, y -150..665), model frame
SHIFT = (80.0, 32.0)              # see the docstring
HIDE = ("argon_cylinder", "argon_regulator", "argon_gauges", "vacuum_pump", "pump_sight_glass", "heat_exchanger",
        "hx_grille", "hx_display", "air_frl", "hmi_widgets", "hood_hot_label", "slug0", "slug1", "slug2", "slug3")
CRUCIBLE_ACTORS = ("crucible", "crucible#cut", "w:crucible")
HOOD_OPEN = AA.HOOD_OPEN          # 110 degrees
LEVER_UP = M.ARM_RAISED           # 95 degrees
HANDLE = np.array([356.0, -94.0, 275.0])     # the container's handle bar, at its outer end (alloy_atomize.movie, section 5)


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
            if base_name in HIDE or n.startswith("rp pipe "):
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
        """World point: the container's base centre where it hangs under the chamber."""
        return self.W((M.CHUTE_X, 0.0, M.CONT_Z[0]))

    def handle_grasp(self):
        """4x4 world tool pose on the container's handle bar while it hangs on the machine: level, from the front
        and a little from the right, fingers closing vertically (PR 318's own grasp, alloy_atomize.movie section 5)."""
        import math
        import props as P
        a = np.array([math.sin(math.radians(-15.0)), math.cos(math.radians(-15.0)), 0.0])
        return P.tcp_frame(self.W(HANDLE), a, 90.0)
