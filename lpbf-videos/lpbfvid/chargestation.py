"""The charge station inside the atomizer enclosure (lpbfvid.places): PR 318's chapter 1, moved into CB154.

    st = stage.build(sc, skip_stations=("atomizer", "doser"))
    cs = chargestation.Station(sc, st.room.group)                # the doser, the press, the rack, 4 cups and plugs
    cs.carrier(arm)                                              # PR 318's cup carrier on a MobileArm's cabinet top
    cs.car.to(shuttle=0.0)                                       # carousel.Carousel's own moves
    cs.vp.to(guard=0.0)                                          # alloy_press.VacPress's own moves
    cs.stream(on, top_mm)                                        # the dose falling from the auger's exit into the cup

Everything here is PR 318's own (none of it is redrawn), placed as lpbfvid.places says:

* the **multi-doser** (``carousel.Carousel``, the chain carousel v5, round 14's dose post with the draft shield and
  the nest a charge cup sits in) on the doser's table by the page-right wall, its shuttle's port to the room;
* the **vacuum press** (``alloy_press.VacPress``: the Specac Atlas Autotouch 15T, the lab's evacuable die round #222's
  F1 sleeve, the punch's rest, the pump, the valves and the Pirani gauge) on the press table, front to the room;
* **#222's charge rack** (``charge.rack``) beside the press: four 5N Al cups in its front row, their plugs behind;
* the **cups and plugs** themselves (``charge.cup``, ``charge.plug``, whole and halved), each cup's bore holding
  PR 318's two powder layers: the Si dose, then the AlSi10Mg top-up to the set plug's line (``alloy_press``);
* the **cup carrier** on the arm's cabinet top (``charge.carrier``, where chapter 2's tong takes the cups from).

The one thing drawn differently is the falling dose. PR 318 draws it as points, and the Unreal cook (unreal/cook.py)
turns every point into a 0.8 mm tetrahedron, so the dose in video 4's first Unreal pass did not show (Sterling, PR
488: "the powder dosing process didn't render"). Here it is a mesh: a thin column from the auger's exit down to the
powder's top in the cup, with a few grains along it.
"""
from __future__ import annotations

import math

import numpy as np
import pyvista as pv

from . import places as PL
from .base import R, S, T

import alloy_press as AP          # noqa: E402  (PR 318)
import carousel as CA             # noqa: E402
import charge as C                # noqa: E402
import props as P                 # noqa: E402
import vacuum_press as VPm        # noqa: E402
import animate as A               # noqa: E402

N_CUPS = 4
METAL = "Al"                      # PR 318's Al-10Si run: four 5N Al cups, Si dosed, AlSi10Mg topped up
POWDER = "Si"
TOPUP = AP.TOPUP[METAL][0]        # "AlSi10Mg"
MODULE = {"Si": 5, TOPUP: AP.TOPUP_MODULE[METAL]}    # carousel modules (0-based), PR 318's (alloy_charge.MODULE)
CUP_C = C.AL_5N
CARRIER_AT = (A.BUFFER_LOCAL[0], A.BUFFER_LOCAL[1], P.AMR_TOP - 20.0)    # PR 318's (alloy_atomize.CARRIER_AT)
STREAM_C = C.POWDERS[POWDER][0]


def _recipe():
    """PR 318's Al-10Si run with the bore tapped full to the set plug (alloy_press.pressed_recipe): the column heights
    (mm above the straight bore's floor) of the Si dose alone and of the bore filled with the AlSi10Mg top-up, and the
    grams of each, per cup."""
    r = AP.pressed_recipe()["runs"]["Al-10Si"]
    return r


RUN = _recipe()
H_SI, H_SET = float(RUN["column_mm_alloying"]), float(RUN["column_mm_set"])


class Station:
    def __init__(self, sc, parent: str, cups: bool = True):
        self.sc, self.parent = sc, parent
        h_d, h_p = PL.DOSER_TABLE["h"], PL.PRESS_TABLE["h"]
        # ---- the multi-doser: round 14's station (the dose post, its nest for a cup, the draft shield)
        CA.NEST = "cup"
        sc.gmat["md"] = T((PL.DOSER_XY[0], PL.DOSER_XY[1], h_d)) @ R((0, 0, 1), PL.DOSER_YAW)
        sc.parent["md"] = parent
        self.car = CA.Carousel(sc, "md", shuttle=1.0)
        self.rig = "md"
        # ---- the vacuum press
        sc.gmat["press_base"] = T((PL.PRESS_XY[0], PL.PRESS_XY[1], h_p))
        sc.parent["press_base"] = parent
        self.vp = AP.VacPress(sc, "press_base", (0.0, 0.0), 0.0)
        # PR 318 round 11 (alloy_charge.Charge): the rest's pocket cut into its post, and the O-ring a soft part
        rx, ry = AP.REST_LOCAL
        ri, z1, z0 = VPm.NOSE_R + 0.5, AP.REST_TOP, AP.REST_TOP - AP.REST_POCKET
        post = C.lathe([(0, 0), (20.0, 0), (20.0, z1), (ri, z1), (ri, z0), (0, z0)], res=48)
        sc.set_mesh("vpress/rest", post.translate((rx, ry, 0), inplace=False).merge(
            C._box(rx - 45, rx + 45, ry - 45, ry + 45, 0, 10)))
        sc.soft = set(getattr(sc, "soft", ())) | {"vpress/oring", "vpress/oring_cut"}
        # PR 318 round 14: the brush cup in the punch's rest and the bore wand on its own rest (alloy_press.Cleaner)
        self.cl = AP.Cleaner(sc, self.vp)
        sc.frame_hooks.append(lambda sc_: self.cl.hose() if self.cl.at == "held" else None)
        # ---- #222's rack beside it: cups in front, plugs behind
        body, rims, self.seats = C.rack(N_CUPS)
        sc.add("crack/body", body, P.RACK_C, "crack")
        sc.add("crack/rims", rims, C.PRINT, "crack")
        sc.parent["crack"] = parent
        sc.gmat["crack"] = T((PL.PLUG_XY[0], PL.PLUG_XY[1], h_p))
        # ---- the falling dose, rig frame
        sc.add("v4a/stream", pv.PolyData(np.zeros((1, 3))), STREAM_C, self.rig, shown=False, specular=0.05,
               ambient=0.35)
        self.powder_h = [0.0] * N_CUPS          # top of the Si layer above the bore floor (mm)
        self.powder_h2 = [0.0] * N_CUPS         # top of the top-up layer
        self.squeeze = [1.0] * N_CUPS           # pressing scales both layers by this
        self.point = [False] * N_CUPS
        self.cut_on = [False] * N_CUPS
        self.has_cups = cups
        if cups:
            self._cups()
        self.carriers = {}
        self.apply()

    # ------------------------------------------------------------------------------------------ cups and plugs
    def _cups(self):
        sc = self.sc
        unit, point = C.unit_powder(cut=True), C.drill_point_fill(cut=True)
        for i in range(N_CUPS):
            g = f"cup{i}"
            sc.add(f"{g}/whole", C.cup(), CUP_C, g, specular=0.7)
            sc.add(f"{g}/cut", C.cup(cut=True), CUP_C, g, specular=0.7, shown=False)
            sc.add(f"{g}/point", point, C.POWDERS[POWDER][0], g, shown=False, specular=0.05)
            sc.add(f"{g}/powder", unit, C.POWDERS[POWDER][0], f"{g}_pw", shown=False, specular=0.05)
            sc.add(f"{g}/powder2", unit, AP.TOPUP_COL[TOPUP], f"{g}_pw2", shown=False, specular=0.05)
            for k in ("pw", "pw2"):
                sc.parent[f"{g}_{k}"] = g
                sc.gmat[f"{g}_{k}"] = T((0, 0, C.FLOOR_Z + 0.05)) @ S((1, 1, 0.01))
            sc.parent[g] = "crack"
            sc.gmat[g] = T(self.seats["cup"][i])
            p = f"plug{i}"
            sc.add(f"{p}/whole", C.plug(), CUP_C, p, specular=0.7)
            sc.add(f"{p}/cut", C.plug(cut=True), CUP_C, p, specular=0.7, shown=False)
            sc.add(f"{p}/chan", VPm.channel_strip(), VPm.DARK, p)
            sc.add(f"{p}/chan_cut", VPm.channel_strip(cut=True), VPm.DARK, p, shown=False)
            sc.parent[p] = "crack"
            sc.gmat[p] = T(self.seats["plug"][i])

    def carrier(self, arm):
        """PR 318's cup carrier on a MobileArm's cabinet top, in place of the MiR's one-vial buffer holder."""
        sc = self.sc
        mesh, seats = C.carrier()
        name = f"{arm.name}/cup carrier"
        sc.add(name, mesh.translate(CARRIER_AT, inplace=False), P.RACK_C, arm.cab)
        for n in (f"{arm.name}/holder",):           # gone, not hidden: a hidden actor still collides
            if n in sc.actors:
                import atom_latch as AL
                AL.drop_actor(sc, n)
        self.carriers[arm.name] = (arm, np.array(CARRIER_AT), seats)
        return name

    def apply(self):
        sc = self.sc
        if self.has_cups:
            for i in range(N_CUPS):
                k = self.squeeze[i]
                h1, h2 = self.powder_h[i] * k, max(self.powder_h2[i], self.powder_h[i]) * k
                sc.gmat[f"cup{i}_pw"] = T((0, 0, C.FLOOR_Z + 0.05)) @ S((1, 1, max(h1, 0.01)))
                sc.gmat[f"cup{i}_pw2"] = T((0, 0, C.FLOOR_Z + 0.05 + h1)) @ S((1, 1, max(h2 - h1, 0.01)))
                self._show_cut(i)
        self.vp.apply()

    def _show_cut(self, i):
        sc, on = self.sc, self.cut_on[i]
        sc.alpha[f"cup{i}/whole"] = 0.0 if on else 1.0
        sc.alpha[f"cup{i}/cut"] = 1.0 if on else 0.0
        sc.alpha[f"plug{i}/whole"] = 0.0 if on else 1.0
        sc.alpha[f"plug{i}/cut"] = 1.0 if on else 0.0
        sc.alpha[f"plug{i}/chan"] = 0.0 if on else 1.0
        sc.alpha[f"plug{i}/chan_cut"] = 1.0 if on else 0.0
        sc.alpha[f"cup{i}/point"] = 1.0 if on and self.point[i] else 0.0
        sc.alpha[f"cup{i}/powder"] = 1.0 if on and self.powder_h[i] > 0.05 else 0.0
        sc.alpha[f"cup{i}/powder2"] = 1.0 if on and self.powder_h2[i] > self.powder_h[i] + 0.05 else 0.0

    def cut(self, i, on: bool, die: bool | None = None):
        """Cup i (and its plug) halved, so a close-up sees the powder; die: the press's die halved too."""
        self.cut_on[i] = bool(on)
        self._show_cut(i)
        if die is not None:
            self.vp.cutaway = bool(on and die)
            self.vp.apply()

    # ------------------------------------------------------------------------------------------ the dose
    @staticmethod
    def stream_color(layer: int):
        return STREAM_C if layer == 0 else AP.TOPUP_COL[TOPUP]

    def stream(self, i: int | None, t: float = 0.0, on: float = 1.0, color=None):
        """The dose falling from the auger's exit into cup i's bore on the nest (rig frame): a 1.4 mm column, its top
        `on` of the way down (0..1, as the stream starts) and a few loose grains round it. i None: hidden."""
        sc = self.sc
        if i is None or on <= 0.0:
            sc.alpha["v4a/stream"] = 0.0
            return
        top = self.car.exit_point()
        bottom = CA.seat_z_of("cup") + C.FLOOR_Z + max(self.powder_h[i], self.powder_h2[i]) + 0.5
        length = (top[2] - bottom) * min(1.0, on)
        col = pv.Cylinder(center=(top[0], top[1], top[2] - length / 2), direction=(0, 0, 1), radius=0.7,
                          height=max(length, 0.5), resolution=10, capping=True).triangulate()
        parts = [col]
        n = 12
        for k in range(n):            # grains a little off the column, falling with it
            s = ((k / n) + t * 1.7) % 1.0
            if s > on:
                continue
            ang = k * 2.3
            z = top[2] - (top[2] - bottom) * s
            parts.append(pv.Icosphere(radius=0.55, center=(top[0] + 1.6 * math.cos(ang), top[1] + 1.6 * math.sin(ang),
                                                           z), nsub=0))
        sc.set_mesh("v4a/stream", parts[0].merge(parts[1:]))
        if color is not None:
            sc.actors["v4a/stream"].GetProperty().SetColor(tuple(float(c) for c in color))
        sc.alpha["v4a/stream"] = 1.0

    # ------------------------------------------------------------------------------------------ places (world)
    def _w(self, group, xyz):
        return (self.sc.world(group) @ np.r_[np.asarray(xyz, float), 1.0])[:3]

    def rack_cup(self, i):
        return self._w("crack", self.seats["cup"][i])

    def rack_plug(self, i):
        return self._w("crack", self.seats["plug"][i])

    def nest_cup(self):
        """Base centre of a cup in the nest on the dose post, world."""
        return self._w(self.rig, CA.vessel_at("cup", 0.0, 1.0))

    def hand_cup(self):
        """Base centre of a cup on the shuttle's fork at the hand-over, outside the doser's port, world."""
        return self._w(self.rig, CA.vessel_at("cup", 1.0, 0.0))

    def port_dir(self):
        """Unit vector, world, from the hand-over into the doser (the shuttle's travel inward)."""
        a = self._w(self.rig, CA.vessel_at("cup", 1.0, 0.0))
        b = self._w(self.rig, CA.vessel_at("cup", 0.0, 0.0))
        d = b - a
        d[2] = 0.0
        return d / np.linalg.norm(d)

    def press_seat(self, eject=None):
        """Base centre of a cup on the press's raised ejector pin, the die's shuttle out (world)."""
        return self.vp.cup_seat_at(VPm.VP["eject"] if eject is None else eject)

    def carrier_seat(self, arm, k):
        _, base, seats = self.carriers[arm.name]
        return self._w(arm.cab, base + np.asarray(seats[k], float))
