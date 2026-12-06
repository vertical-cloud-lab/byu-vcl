"""The alloy workflow, start to finish (#303), chapter 1: the atomizer charge, made up on tray B of the VLM.

    xvfb-run -a python3 alloy_charge.py            # -> out/alloy_charge.gif, out/mp4/alloy_charge.mp4, .json, stills
    PREVIEW=1 xvfb-run -a python3 alloy_charge.py  # the last frame of each sub-step -> /tmp/preview_alloy_charge.png
    ARM_AUDIT=1 xvfb-run -a python3 alloy_charge.py   # no render: every frame collision-checked -> out/collisions/

Round 15 (#303: the chapters in one lab): staged in the whole lab as the set-up movie leaves it, as chapters 2-7 are
(``setup_lab.build``: both 9150 mm Shuttles, trays A-S with their UPSs, AirGradients and cameras, the bay's roof and
ceiling cameras, the floor, the safety assets), with MiR250 + UR10e unit 0 (``setup_lab.Unit``) docked at Shuttle 1's
opening, where round 2's one-Shuttle lab (``animate.Lab``) parked it. Only tray B, the one this chapter presents, is
loaded (``VLAB_ONLY_TRAYS``, which defaults to B here), and the cladding is opaque, as in chapters 4-7;
``VLAB_ONLY_TRAYS=all`` loads every tray and draws the cladding see-through.

This replaces round 2's vial (``animate.workflow``: a 20 mL vial dosed, then liquid added in the CubXL). The rePowder
melts what it is given as **charge cups**: the lab's own (#222, ``charge.py``), turned from high-purity bar, each
filled with powder by the multi-doser and closed with a vented plug pressed home into its bore. Four go into the
crucible a run (byu-vcl PR #318), so the rack on tray B holds eight: four 5N Al cups for this run's Al-10Si and four
oxygen-free Cu cups for a 90/10 Cu-Ni run (DAL #162, #219), each with a plug of its own metal.

The two versions of this chapter written for PR #318's review are merged here:

* **Dosing and weighing** (round 21, #518: the multi-doser is powder-doser's chain carousel v12, ``carousel.py``;
  rounds 9-20 drew v5). The balance (v12's: an HR-202i's chamber, 220 g x 0.1 mg, in a 315 mm draft cage under v12's
  dosing lid) stands under the doser's dose point and touches nothing of it. The arm sets each cup, level, on the tines
  of our vessel shuttle outside the doser, under the powder's own funnel on the shuttle's upper tine; the shuttle
  carries both in between the frame's -y rungs and through a notch in the balance's -y door, lowers the cup into the
  nest on our dose post on the pan and stays, the funnel's tip 4 mm over the cup's mouth, while the cup is dosed by
  weight (quarter auger turns, a reading after each); then it backs out, our shutter over the notch shuts and the
  balance reads. One funnel per powder (Si, AlSi10Mg, Ni, Cu), its band in the alloy family's colour
  (colour_coding.FAMILY: blue for Al, orange for Cu): the arm swaps them from their stand when the powder changes, so
  only the cup and that powder's funnel touch the powder. (Round 8 had a funnel per powder in a fork at the station;
  rounds 9-20 had none.)
* **The plug pressed home under vacuum** (was this file's vacuum-press rewrite; ``alloy_press.py``). The bore is filled
  to where the plug is set: the alloying powder (Si, Ni), then a top-up of the cup's own metal (AlSi10Mg, Cu). The plug
  goes into the cup's mouth at the rack, and a Specac Atlas Autotouch 15T with the lab's evacuable die round #222's F1
  sleeve pumps the die down and drives the plug to flush on a set load (DAL #140).

So each cup is dosed twice, one powder at a time, so the chain indexes only when the powder changes: all four cups of
a run get their alloying powder, then each is topped up to the plug line, weighed both times on the pan it is dosed
on, plugged, pressed, and put on the MiR250's carrier (Al, for the atomizer, chapter 2, ``alloy_atomize.py``) or back
in the rack (Cu, for its own run). Tray B goes back into storage.

Every arm move is a straight line of the grasp point or a joint move between two solved poses (``robot.py``), as in
``animate.workflow``; joint moves are collision-checked and planned round obstacles (``collide.py``). The cups and
are always held level (fingers closing sideways), so a cup never tilts in the gripper; the plugs are taken from above.
Close-ups cut the cup, powder, plug and die in half (``charge.lathe``).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys

import numpy as np
import pyvista as pv

import scene
scene.GIF_FPS = 4                      # a ~4-minute GIF under 4.9 MB (the MP4 keeps every frame, 15 fps); at
scene.GIF_SIZE = (512, 288)            # 560 x 315 the last render's came out at 5.3 MB
from scene import Scene, T, R, S, OUT  # noqa: E402

import animate as A                    # noqa: E402
import carousel as CR                  # noqa: E402
CR.NEST = "cup"                        # round 14: the dose post's nest is the charge cup's (carousel.NEST)
CR.TINE = True                         # round 21: the shuttle's upper tine, for the powders' funnels (carousel.TINE)
import alloy_press as AP               # noqa: E402
import charge as C                     # noqa: E402
import vacuum_press as VPm             # noqa: E402
import lab                             # noqa: E402
import props as P                      # noqa: E402
import setup_lab as SL                 # noqa: E402
import vlm as V                        # noqa: E402
import warehouse as W                  # noqa: E402
from robot import both                 # noqa: E402

sys.path.insert(0, str(lab.HERE / "lab_models"))
import labware as LW                   # noqa: E402

NAME = "alloy_charge"
TITLE = "Vertical cloud lab, the alloy route 1/7: the charge cups"
# the punch's rest, 40 mm further left than alloy_press puts it (still in front of the control tower): with eight cups
# the rack's first plug stands beside the rest, and taking it from above put the gripper's knuckles in the rest's post
AP.REST_LOCAL = (110.0, AP.REST_LOCAL[1])
# tray B frame. Left to right: the vacuum press (alloy_press.PRESS_AT), the cup rack in front, the multi-doser (v12
# since round 21) with the balance under its station (animate.LOADS), its -y side toward the arm
RACK_AT = (-250.0, -372.0)             # where round 2's vial rack stood
SLOTS = [("Al", "Si")] * 4 + [("Cu", "Ni")] * 4     # rack seat -> (cup metal, alloying powder)
MODULE = {"Si": 5, "Ni": 2, "AlSi10Mg": AP.TOPUP_MODULE["Al"], "Cu": AP.TOPUP_MODULE["Cu"]}   # carousel modules
#                                        (0-based): the two alloying powders and the two top-ups
CUP_GRASP = 45.0                       # grasp point above a cup's base (its top 18.5 mm higher)
PLUG_GRASP = 23.5                      # above a plug's base: the pads' lower ends 4 mm over it, 1 mm over the rack
                                       # (round 11: 21.5 put them 3 mm into the rack round the plug's pocket)
GRIP_CUP = 0.80                        # 2F-85 closure on the 19.05 mm cup: gap = 28 - 90 (c - 0.70) (ur_arm.gripper_fk)
GRIP_PLUG = 0.87                       # on the 12.7 mm plug
OPEN_CUP = 0.66                        # 31.6 mm between the pads: clear of a neighbouring cup in a pocket row
OPEN_RACK = 0.75                       # 23.5 mm, 2.2 mm a side, at the rack: its cups stand 40 mm apart, and the cups
#                                        nearest the arm's base are reached at an angle, past their neighbours
OPEN_PLUG = 0.60
CARRIER_LOCAL = A.BUFFER_LOCAL         # the MiR's cup carrier stands where round 2's one-vial holder stood
METAL_C = {"Al": C.AL_5N, "Cu": C.CU}
CUP_NAME = {"Al": "5N Al", "Cu": "OFE Cu"}
TOL = 0.01                             # dose tolerance, fraction of the dose (assumed)
ERR = [0.0006, -0.0013, 0.0009, -0.0004, 0.0011, -0.0008, 0.0003, -0.0010]   # each cup's dose off its target (made
#                                        up, inside TOL: the readings shown)
F_DETAIL = {"Al": 0.55, "Cu": 0.36}    # the first cup of each run, shown in full
F_FAST = 0.10                          # the other three of each run: a time-lapse, no holds, its short moves cut
FAST_CUT = 0.10                        # (s): in the time-lapse, a sub-step shorter than this is done between frames

CAM_WORK = [(-1500, -4300, 2500), (-60, -1450, 1020), (0, 0, 1)]
CAM_RACK = [(-1150, -2650, 1800), (-330, -1360, 960), (0, 0, 1)]
CAM_AMR = [(1300, -4100, 1900), (-250, -1900, 1000), (0, 0, 1)]
CAM_RIGHT = [(1900, -3900, 2200), (520, -1420, 1000), (0, 0, 1)]

RECIPE = C.recipe()
REWEIGH_ERR = [-0.0003, 0.0002, -0.0004, 0.0001, -0.0002, 0.0003, -0.0001, -0.0005]   # each pressed cup's reading off
#                                        its expected mass, g (made up, inside the ±1.0 mg check: the readings shown)
STILLS = {}                            # name -> frame, cut from the MP4 after the render (out/alloy_charge_<name>.png)
# round 21 (#518): one funnel per powder (ours, carousel.funnel_meshes), its band in the alloy family's colour
# (colour_coding.FAMILY: blue for the Al family, orange for Cu), on a stand (ours) on tray B in front of the doser,
# right of the shuttle's rail
FUNNELS = ["Si", "AlSi10Mg", "Ni", "Cu"]   # the stand's seats, -x to +x; the Si funnel starts on the shuttle
FUN_FAMILY = {"Si": "Al", "AlSi10Mg": "Al", "Ni": "Cu", "Cu": "Cu"}
FUN_WHITE = (0.93, 0.93, 0.91)         # printed PP
FSTAND_AT = (250.0, -430.0)            # the stand's centre, rig frame (tray x 400, y -380): 34 mm from the tray's
#                                        front edge, as the cups' rack is, its -x end 27 mm right of the shuttle's carriage
FUN_LIFT = 15.0                        # a funnel comes off its seat 15 mm (its stem is 8 mm in the bore)
GRIP_FUN = 0.635                       # on a funnel's 34 mm band: gap = 28 - 90 (c - 0.70)
OPEN_FUN = 0.50                        # 46 mm between the pads, 6 mm a side


def family_rgb(fam: str) -> tuple:
    import colour_coding as CC
    h = CC.FAMILY[fam]["rgb"]
    return tuple(int(h[k:k + 2], 16) / 255 for k in (1, 3, 5))


def cam_near(p, off, look=(0.0, 0.0, 0.0)):
    """A camera at p + off looking at p + look (world)."""
    p = np.asarray(p, float)
    return [tuple(p + off), tuple(p + np.asarray(look, float)), (0, 0, 1)]


def lvl(p, toward=(0.0, 1.0, 0.0)):
    """Gripper level, pointing along `toward`, fingers closing sideways (props.tcp_frame)."""
    return P.tcp_frame(np.asarray(p, float), toward, 0.0)


def dwn(p):
    """Gripper pointing straight down, fingers closing along world x (along a rack's row)."""
    return P.tcp_frame(np.asarray(p, float), (0, 0, -1), 0.0)


def _model_meshes(parts) -> list[tuple[str, pv.PolyData, tuple, float, float]]:
    """[(material, mesh, colour, opacity, specular)] of a list of (name, cq shape, material), merged by material."""
    by = {}
    for _, shape, mat in parts:
        sh = shape.val() if len(shape.vals()) == 1 else LW.cq.Compound.makeCompound(shape.vals())
        by.setdefault(mat, []).append(lab.to_mesh(sh, 0.4))
    out = []
    for mat, ms in by.items():
        r, g, b, a, spec = lab.MATS[mat]
        out.append((mat, lab._merge(ms), (r, g, b), a, spec))
    return out


class Charge:
    """The charge rack, the vacuum press (``alloy_press.VacPress``), the cups and plugs, our pedestal on the doser's
    balance pan and the MiR's carrier, added to the lab (round 15: ``setup_lab.build``'s; ``A.Lab`` before); the vial,
    its rack, its riser and the one-vial holder are hidden. Each cup's bore holds two powder layers (the alloying
    powder, then the top-up of the cup's own metal), squeezed together when pressed. vp: the press setup_lab.build put
    on tray B (one is made if VLAB_ONLY_TRAYS left tray B out)."""

    def __init__(self, sc: Scene, L: A.Lab, vp=None):
        self.sc, self.L = sc, L
        rig = L.eq_groups["B"][1]
        self.rig = rig
        self.amr = L.amr_group                    # round 15: the docked unit's cabinet (setup_lab.Unit), was "amr"
        unit = self.amr[:-len("_cab")]
        for n in ("vial/glass", f"{L.eq_groups['B'][0]}/rack", f"{L.eq_groups['B'][0]}/vials", f"{unit}/holder"):
            sc.alpha[n] = 0.0
            sc.base_alpha[n] = 0.0
        # the rack, on tray B
        body, rims, self.seats = C.rack()
        sc.add("crack/body", body, P.RACK_C, "crack")
        sc.add("crack/rims", rims, C.PRINT, "crack")
        sc.parent["crack"] = "tray_B"
        sc.gmat["crack"] = T((*RACK_AT, V.T_FLOOR))
        # the vacuum press, its die and the punch's rest. Round 15: setup_lab.build's (its guard put up in build())
        self.vp = vp if vp is not None else AP.VacPress(sc, "tray_B", AP.PRESS_AT, V.T_FLOOR)
        # round 11: the rest's pocket cut into its post (0.5 mm round the punch's 19.2 mm nose). alloy_press draws the
        # post solid with a rim on top, so the punch on its rest stood with its nose 22 mm inside the plastic, which
        # the stricter audit (collide.depth) reads as 25 mm; the other scenes that draw the press never handle it
        rx, ry = AP.REST_LOCAL
        ri, z1, z0 = VPm.NOSE_R + 0.5, AP.REST_TOP, AP.REST_TOP - AP.REST_POCKET
        post = C.lathe([(0, 0), (20.0, 0), (20.0, z1), (ri, z1), (ri, z0), (0, z0)], res=48)
        sc.set_mesh("vpress/rest", post.translate((rx, ry, 0), inplace=False).merge(
            C._box(rx - 45, rx + 45, ry - 45, ry + 45, 0, 10)))
        # round 11: the punch's O-ring is an elastomer seal, drawn uncompressed: a 2.4 mm section reaching 20.4 mm
        # across, in the catch ring's 19.30 mm bore, which squeezes it 0.55 mm a side (23 %), as a seal is meant to be
        # squeezed. The collision checks leave such soft parts out (collide: sc.soft), as they do liquids
        sc.soft = set(getattr(sc, "soft", ())) | {"vpress/oring", "vpress/oring_cut"}
        # round 14: the brush cup in the punch's rest and the bore wand on its own rest (alloy_press.Cleaner)
        self.cl = AP.Cleaner(sc, self.vp)
        # the MiR's carrier
        mesh, self.carrier_seats = C.carrier()
        sc.add("amr/carrier", mesh.translate((*CARRIER_LOCAL, P.AMR_TOP - 20), inplace=False), P.RACK_C, self.amr)
        self.carrier_base = np.array([*CARRIER_LOCAL, P.AMR_TOP - 20])
        # cups and plugs, in the rack
        unit, point = C.unit_powder(cut=True), C.drill_point_fill(cut=True)
        self.powder_h = [0.0] * len(SLOTS)        # top of the alloying layer, above the bore floor (mm)
        self.powder_h2 = [0.0] * len(SLOTS)       # top of the top-up layer
        self.squeeze = [1.0] * len(SLOTS)         # pressing scales both layers by this
        self._point = [False] * len(SLOTS)
        for i, (metal, pw) in enumerate(SLOTS):
            g = f"cup{i}"
            top = AP.TOPUP[metal][0]
            sc.add(f"{g}/whole", C.cup(), METAL_C[metal], g, specular=0.7)
            sc.add(f"{g}/cut", C.cup(cut=True), METAL_C[metal], g, specular=0.7, shown=False)
            sc.add(f"{g}/point", point, C.POWDERS[pw][0], g, shown=False, specular=0.05)
            sc.add(f"{g}/powder", unit, C.POWDERS[pw][0], f"{g}_pw", shown=False, specular=0.05)
            sc.add(f"{g}/powder2", unit, AP.TOPUP_COL[top], f"{g}_pw2", shown=False, specular=0.05)
            for k in ("pw", "pw2"):
                sc.parent[f"{g}_{k}"] = g
                sc.gmat[f"{g}_{k}"] = T((0, 0, C.FLOOR_Z + 0.05)) @ S((1, 1, 0.01))
            sc.parent[g] = "crack"
            sc.gmat[g] = T(self.seats["cup"][i])
            p = f"plug{i}"
            sc.add(f"{p}/whole", C.plug(), METAL_C[metal], p, specular=0.7)
            sc.add(f"{p}/cut", C.plug(cut=True), METAL_C[metal], p, specular=0.7, shown=False)
            sc.add(f"{p}/chan", VPm.channel_strip(), VPm.DARK, p)
            sc.add(f"{p}/chan_cut", VPm.channel_strip(cut=True), VPm.DARK, p, shown=False)
            sc.parent[p] = "crack"
            sc.gmat[p] = T(self.seats["plug"][i])
        # round 21: the powders' funnels, the Si one on the shuttle's upper tine and the others on their stand
        car = L.carousel
        stand, self.fseats = CR.funnel_stand(len(FUNNELS))
        sc.add("fstand/body", stand, CR.OURS, "fstand", specular=0.3)
        sc.parent["fstand"] = rig
        sc.gmat["fstand"] = T((*FSTAND_AT, 0.0))
        fm = CR.funnel_meshes()
        for j, pw in enumerate(FUNNELS):
            g = f"fun_{pw}"
            sc.add(f"{g}/body", fm["body"], FUN_WHITE, g, specular=0.3)
            sc.add(f"{g}/band", fm["band"], family_rgb(FUN_FAMILY[pw]), g, specular=0.2)
            if j == 0:                            # on the tine; the fork group's frame is the rig's at the nest
                sc.parent[g] = car.fork_group
                sc.gmat[g] = T(CR.funnel_tip_at(0.0, 0.0))
            else:
                sc.parent[g] = "fstand"
                sc.gmat[g] = T(self.fseats[j])
        self.fun_on = FUNNELS[0]
        self.apply()

    # ------------------------------------------------------------------------------------------ state
    def apply(self):
        sc = self.sc
        for i in range(len(SLOTS)):
            k = self.squeeze[i]
            h1, h2 = self.powder_h[i] * k, self.powder_h2[i] * k
            sc.gmat[f"cup{i}_pw"] = T((0, 0, C.FLOOR_Z + 0.05)) @ S((1, 1, max(h1, 0.01)))
            sc.gmat[f"cup{i}_pw2"] = T((0, 0, C.FLOOR_Z + 0.05 + h1)) @ S((1, 1, max(h2 - h1, 0.01)))
        self.vp.apply()

    def cut(self, i, on: bool, sleeve=False):
        """Swap cup i (and its plug and the die) for the half-section versions."""
        sc = self.sc
        sc.alpha[f"cup{i}/whole"] = 0.0 if on else 1.0
        sc.alpha[f"cup{i}/cut"] = 1.0 if on else 0.0
        sc.alpha[f"plug{i}/whole"] = 0.0 if on else 1.0
        sc.alpha[f"plug{i}/cut"] = 1.0 if on else 0.0
        sc.alpha[f"plug{i}/chan"] = 0.0 if on else 1.0
        sc.alpha[f"plug{i}/chan_cut"] = 1.0 if on else 0.0
        sc.alpha[f"cup{i}/point"] = 1.0 if on and self._point[i] else 0.0
        sc.alpha[f"cup{i}/powder"] = 1.0 if on and self.powder_h[i] > 0.05 else 0.0
        sc.alpha[f"cup{i}/powder2"] = 1.0 if on and self.powder_h2[i] > self.powder_h[i] + 0.05 else 0.0
        if sleeve is not None:
            self.vp.cutaway = bool(on and sleeve)
            self.vp.apply()

    # ------------------------------------------------------------------------------------------ places (world)
    def _w(self, group, xyz):
        return (self.sc.world(group) @ np.r_[np.asarray(xyz, float), 1.0])[:3]

    def rack_cup(self, i):
        return self._w("crack", self.seats["cup"][i])

    def rack_plug(self, i):
        return self._w("crack", self.seats["plug"][i])

    def bal_cup(self):
        """Base centre of a cup on our pedestal on the doser's balance pan, world."""
        return self._w(self.rig, CR.vessel_at("cup", 0.0, 1.0))

    def hand_cup(self):
        """Base centre of a cup on the shuttle's fork at the hand-over, outside the doser's -y panel, world."""
        return self._w(self.rig, CR.vessel_at("cup", 1.0, 0.0))

    station_cup = bal_cup

    def tine_grasp(self):
        """Round 21: the grasp point (its band's middle) of a funnel on the shuttle's upper tine at the hand-over, world."""
        return self._w(self.rig, CR.funnel_tip_at(1.0, 0.0) + (0.0, 0.0, CR.FUNNEL["grasp"]))

    def fstand_grasp(self, pw):
        """Round 21: the grasp point of funnel pw on its seat on the stand, world."""
        return self._w("fstand", self.fseats[FUNNELS.index(pw)] + (0.0, 0.0, CR.FUNNEL["grasp"]))

    def nest_seat(self, eject=None):
        """Base centre of a cup on the press's raised ejector pin, shuttle out (world)."""
        return self.vp.cup_seat_at(VPm.VP["eject"] if eject is None else eject)

    def carrier_seat(self, k):
        return self._w(self.amr, self.carrier_base + self.carrier_seats[k])


def stream_points(L: A.Lab, K: Charge, i: int, t: float, on: float) -> np.ndarray:
    """The dose, rig frame: grains falling from the auger's exit straight down the 8 mm column, through the funnel,
    into cup i's bore on the pan (the exit stays on the hinge axis, over the pan's centre, at every tilt)."""
    top = L.carousel.exit_point()
    bottom = CR.seat_base_z("cup") + C.FLOOR_Z + max(K.powder_h[i], K.powder_h2[i]) + 1.0
    n = 36
    s = (np.arange(n) / n + t * 1.7) % 1.0
    s = s[s < on]
    if not len(s):
        return np.zeros((0, 3))
    k = np.arange(len(s))
    return np.c_[top[0] + np.cos(k * 2.3) * 1.6, top[1] + np.sin(k * 2.3) * 1.6, top[2] - (top[2] - bottom) * s ** 2]


def build():
    """Round 15 (#303, round 14's review (D): chapter 1 was still in round 2's one-Shuttle lab): the lab as the set-up
    movie leaves it (setup_lab.build), as alloy_powder.build stages chapter 4, with unit 0 docked at Shuttle 1's
    opening (warehouse.dock_pose("vlm") is round 2's AMR_XY, so every pose at tray B is round 14's). -> (scene, lab,
    unit, the press setup_lab put on tray B or None)."""
    if "VLAB_ONLY_TRAYS" not in os.environ:    # tray B only unless asked (=all: every tray, the cladding see-through):
        os.environ["VLAB_ONLY_TRAYS"] = "B"    # round 14's runs gave this chapter 3-4 GB, the whole lab takes 6
    elif os.environ["VLAB_ONLY_TRAYS"].lower() == "all":
        del os.environ["VLAB_ONLY_TRAYS"]
    data = lab.meshes()
    idata = SL.load_all()
    sc, L, F, items, rigs, units, util, ulabel, vp = SL.build(data, idata, name=NAME, title=TITLE,
                                                               highlight=MODULE["Si"])
    sc.gif = not (scene.PREVIEW or scene.AUDIT)
    SL.add_bay_cams(sc)
    u = units[0]
    u.set(W.dock_pose("vlm"))
    L.robot = u.robot
    L.amr_group = f"{u.name}_cab"
    L.units, L.items, L.floor = units, items, F
    # VLAB_ONLY_TRAYS=B loads only tray B; the cladding is then opaque, as on a real Kardex (chapters 4-7)
    L.skin(0.0 if os.environ.get("VLAB_ONLY_TRAYS") else 1.0)(1.0)
    L.show_gauges = True
    if vp is not None:                         # setup_lab stores it with its guard down; this chapter starts with it up,
        vp.st["guard"] = 1.0                   # as round 14's did
        vp.apply()
    return sc, L, u, vp


def fast_collisions(sc, L, u, trays=("B",), reach=2800.0):
    """As alloy_powder.fast_collisions: the arm's collision world (collide.World) is tray B and whatever stands within
    `reach` of the arm's base, which stays at Shuttle 1's dock all chapter; the trays left in their slots are left out.
    The planner and the audit see the same world. Only this chapter's arm is audited: unit 1 stays on its charger."""
    import collide as CL
    keep, drop = set(), set()
    for k in L.tray:
        (keep if k in trays else drop).update(CL._subtree(sc, f"tray_{k}"))
    base = np.array([[u.pose[0] + A.ARM_LOCAL[0], u.pose[1] + A.ARM_LOCAL[1]]])
    only, known = {}, set(sc.actors)

    def near(name, actor):
        g = sc.group_of.get(name)
        if g in drop:
            return False
        if g in keep:
            return True
        inp = actor.GetMapper().GetInput()
        if inp is None or inp.GetNumberOfPoints() == 0:
            return False
        b = np.array(inp.GetBounds()).reshape(3, 2)
        c = np.array([[b[0, i], b[1, j], b[2, k]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        w = (sc.world(g) @ np.c_[c, np.ones(8)].T).T[:, :3]
        lo, hi = w.min(axis=0), w.max(axis=0)
        d = np.linalg.norm(np.maximum(np.maximum(lo[:2] - base, base - hi[:2]), 0.0), axis=1).min()
        return d < reach and lo[2] < reach + P.AMR_TOP

    for name, actor in sc.actors.items():
        if near(name, actor):
            only[name] = actor

    class FastWorld(CL.World):
        def refresh(self):
            full = self.sc.actors
            if len(full) != len(known):                     # actors added since: keep those near too
                for name in set(full) - known:
                    known.add(name)
                    if near(name, full[name]):
                        only[name] = full[name]
            self.sc.actors = only
            try:
                CL.World.refresh(self)
            finally:
                self.sc.actors = full

    sc._collide_world = FastWorld(sc)
    sc.robots = [r for r in getattr(sc, "robots", []) if r is u.robot]
    print(f"collision world: {len(only)} of {len(sc.actors)} actors", flush=True)


def movie():
    sc, L, u, vp = build()
    if os.environ.get("CHARGE_FXAA"):          # FXAA in place of SSAA: about a quarter of the pixel work, for a render
        sc.pl.disable_anti_aliasing()           # on a loaded machine (scene.py's default is SSAA)
        sc.pl.enable_anti_aliasing("fxaa")
    # round 15: the 9:22 clip's whole-lab opening view (A.CAM_LAB_OPEN, clear of the south row); from round 2's
    # CAM_WIDE the second Shuttle filled half the frame
    sc.cam = list(A.CAM_LAB_OPEN)
    K = Charge(sc, L, vp)
    fast_collisions(sc, L, u)
    rb, car = L.robot, L.carousel
    sc.parent["stream"] = K.rig
    sc.frame_hooks.append(lambda sc_: K.cl.hose() if K.cl.at == "held" else None)   # round 14: the wand's hose
    auditor = None
    if os.environ.get("ARM_AUDIT_PARTIAL") and sc.auditor is not None:     # the audit so far, every 300 frames
        mark = [0]

        def partial(sc):
            if sc.n >= mark[0] + 300:
                mark[0] = sc.n
                rep = sc.auditor.report()
                rep["label"] = sc.label
                with open(os.environ["ARM_AUDIT_PARTIAL"], "w") as fh:
                    json.dump(rep, fh, indent=1)
                print(f"audit so far: {rep['frames_with_collisions']} of {rep['frames_checked']} frames, "
                      f"at {sc.label}", flush=True)
        sc.frame_hooks.append(partial)
    if not os.environ.get("ARM_AUDIT"):
        import time
        t_start = time.time()
        if os.environ.get("ARM_AUDIT_RENDER"):          # render and check every frame in the same pass
            import collide
            auditor = collide.Auditor(sc)
            sc.frame_hooks.append(auditor)

        last = [0]

        def progress(sc):
            if sc.n >= last[0] + 300:
                last[0] = sc.n
                print(f"frame {sc.n}, {time.time() - t_start:.0f} s", flush=True)
        sc.frame_hooks.append(progress)
    PRES = AP.write_recipe()
    PRUN = {"Al": PRES["runs"]["Al-10Si"], "Cu": PRES["runs"]["Cu-10Ni"]}
    run = RECIPE["runs"]
    cup_g = {"Al": run["Al-10Si"]["cups"][0]["cup_g"], "Cu": run["Cu-10Ni"]["cups"][0]["cup_g"]}
    L.extra_gauges = [("Arm", f"{A.ROBOT_NAME}, parked"), ("Doser", "v12, module 1 at the station"),
                      ("HR-202i", "0.0000 g  (220 g x 0.1 mg)"), ("Press", "shuttle out, guard up"),
                      ("Charge", "0 of 4 Al-10Si, 0 of 4 Cu-10Ni cups made up")]
    L.apply_state()
    n = 6
    made = {"Al": 0, "Cu": 0}

    def cam_side():                            # the doser's front and -y side (the tray at the opening)
        return cam_near(K.bal_cup(), (-1050.0, -820.0, 420.0), (40.0, -60.0, 60.0))

    def cam_close():
        """Round 21: the cup in the nest under its funnel, straight through the -y panel's port and the balance's door
        (40 mm right of the shuttle's column, over the upper rung); from -x -y, v12's motor block and rungs filled the
        view (#518 review)."""
        return cam_near(K.bal_cup(), (40.0, -420.0, 130.0), (0.0, 0.0, 60.0))

    def cam_wide_dose():                       # the station over the balance
        return cam_near(K.bal_cup(), (-1300.0, -1250.0, 700.0), (60.0, 0.0, 220.0))
    read = {}                                  # cup -> (after the alloying powder, after the top-up), g
    reweighed = {}                             # round 14: cup -> the reading after the press fit, against the expected
    base_xy = sc.world(rb.root)[:2, 3].copy()           # the arm's base; the MiR stays parked for the chapter

    def charge_line():
        L.note(4, "Charge", f"{made['Al']} of 4 Al-10Si, {made['Cu']} of 4 Cu-10Ni cups made up")

    def line_clear(chk, W, inv, T0, T1, c, only, n=20, free=()):
        """Whether some IK branch at T0, clear, follows the straight tool line to T1 without a wrist flip and clear of
        everything but `only` (at T1, where the gripper may touch what it takes) and `free` (anywhere: the part the arm
        will be carrying along this line), as pre() will need."""
        import collide
        import ur_arm
        from scipy.spatial.transform import Rotation, Slerp
        sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([T0[:3, :3], T1[:3, :3]])))
        for q0 in collide.ik_all(rb.model, inv @ T0, rb.q):
            if chk.collisions(q0, c, W, set(free), first=True):
                continue
            q, path, ok = q0, [], True
            for s_ in np.linspace(0.0, 1.0, n + 1)[1:]:
                M = np.eye(4)
                M[:3, :3] = sl([s_]).as_matrix()[0]
                M[:3, 3] = T0[:3, 3] + (T1[:3, 3] - T0[:3, 3]) * s_
                qn = ur_arm.ik(rb.model, inv @ M, q)
                if np.abs(qn - q).max() > np.radians(25):
                    ok = False
                    break
                q = qn
                path.append(q)
            if not ok:
                continue
            allow = (chk.touching(path[-1], c, W) & set(only or ())) | set(free)
            if not any(chk.collisions(x, c, W, allow, first=True) for x in path):
                return True
        return False

    def aim(p, offs, prefer, step=15, close=None, only=None, fallback=True, lines=()):
        """The horizontal direction to aim a level gripper at p: the clear one nearest `prefer`. offs lists the poses
        the moves use, as (distance back along the direction, height up) from p; each must have an IK solution clear of
        everything (collide.py), and the arm's own links, with what it holds. Square to the tray, a target near the
        arm's base or off to one side folds the arm into itself; the cups and the punch are round, so any horizontal
        approach grips them. An entry of offs may carry a third number, the gripper's closure there; `close` is the
        default (the closure as it is now if None). `only`: the groups the gripper may touch at the contact pose
        (default: whatever it touches there), so that an open fingertip brushing the next cup in a rack rules a
        direction out; if no direction passes with it, any contact there is allowed, as before. `lines`: straight
        tool lines ((back, up), (back, up), closure, free groups) that must also be clear in one IK branch
        (line_clear)."""
        import collide
        chk = rb.checker()
        W = chk.snapshot()
        c = rb.close if close is None else close
        a0 = math.atan2(prefer[0], prefer[1])
        angs = sorted(range(-180, 180, step),
                      key=lambda g: abs((math.radians(g) - a0 + math.pi) % (2 * math.pi) - math.pi))
        inv = np.linalg.inv(sc.world(rb.root))
        for g in angs:
            a = math.radians(g)
            d = np.array([math.sin(a), math.cos(a), 0.0])
            ok = True
            for o in offs:
                back, up = o[:2]
                cc = o[2] if len(o) > 2 else c
                Tb = inv @ lvl(np.asarray(p, float) - d * back + (0, 0, up), d)
                contact = back < 1 and up < 3
                good = False
                for q in collide.ik_all(rb.model, Tb, rb.q):
                    allow = chk.touching(q, cc, W) if contact else set()
                    if only is not None:
                        allow &= set(only)
                    if not chk.collisions(q, cc, W, allow, first=True):
                        good = True
                        break
                if not good:
                    ok = False
                    break
            for (b0, u0), (b1, u1), cc, free in (lines if ok else ()):
                P = np.asarray(p, float)
                if not line_clear(chk, W, inv, lvl(P - d * b0 + (0, 0, u0), d), lvl(P - d * b1 + (0, 0, u1), d), cc,
                                  only, free=free):
                    ok = False
                    break
            if ok:
                return d
        if not fallback:
            return None
        if only is not None:
            print(f"note: {sc.label}: no level approach at {np.round(p).tolist()} touching only {sorted(only)}; "
                  f"any contact allowed", flush=True)
            return aim(p, offs, prefer, step, close, None)
        print(f"warning: no clear level approach at {np.round(p).tolist()}", flush=True)
        return np.array([prefer[0], prefer[1], 0.0], float)

    def radial(p, ref=(0.0, 1.0), lim=35.0):
        """A level gripper aimed along the line from the arm's base to p, within `lim` degrees of `ref`."""
        v = np.asarray(p[:2], float) - base_xy
        a, a0 = math.atan2(v[0], v[1]), math.atan2(ref[0], ref[1])
        da = (a - a0 + math.pi) % (2 * math.pi) - math.pi
        da = max(-math.radians(lim), min(math.radians(lim), da))
        return np.array([math.sin(a0 + da), math.cos(a0 + da), 0.0])

    def pre(T_pre, T_at, close=None):
        """A joint move to T_pre in an IK branch from which the straight line on to T_at is clear and doesn't flip
        (collide.py), the nearest such; else the planner's own choice of branch. The planner picks a clear branch for
        the pose itself, but the line that follows may cross a wrist flip in it, or sweep the forearm into the rack."""
        import collide
        import ur_arm
        from scipy.spatial.transform import Rotation, Slerp
        c = rb.close if close is None else close
        chk = rb.checker()
        W = chk.snapshot()
        inv = np.linalg.inv(sc.world(rb.root))
        sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([T_pre[:3, :3], T_at[:3, :3]])))
        for q0 in collide.ik_all(rb.model, inv @ T_pre, rb.q):
            if chk.collisions(q0, c, W, set(), first=True):
                continue
            q, path, ok = q0, [q0], True
            for s_ in np.linspace(0.0, 1.0, 21)[1:]:
                M = np.eye(4)
                M[:3, :3] = sl([s_]).as_matrix()[0]
                M[:3, 3] = T_pre[:3, 3] + (T_at[:3, 3] - T_pre[:3, 3]) * s_
                qn = ur_arm.ik(rb.model, inv @ M, q)
                if np.abs(qn - q).max() > np.radians(25):
                    ok = False
                    break
                q = qn
                path.append(q)
            if not ok:
                continue
            allow = chk.touching(path[-1], c, W)
            if any(chk.collisions(x, c, W, allow, first=True) for x in path[1:]):
                continue
            return rb.joint_to(q1=q0)
        print(f"note: {sc.label}: no IK branch with a clear line on from {np.round(T_pre[:3, 3]).tolist()}",
              flush=True)
        return rb.joint_to(Tw=T_pre)

    rack_dir, rack_bk = {}, {}

    def rack_aim(i):
        """The level direction to rack cup i, and how far back the approach starts (rack_bk[i]): the open fingertips
        (OPEN_RACK) may touch cup i and its rack, not the cups beside it. The cups nearest the arm's base can't be
        reached square from 150 mm back, so a shorter approach is tried before an angled one is ruled out."""
        if i not in rack_dir:
            p0 = K.rack_cup(i) + (0, 0, CUP_GRASP)
            only = {f"cup{i}", f"plug{i}", "crack"}
            for bk in (150, 110, 80):
                d = aim(p0, [(bk, 30, OPEN_RACK), (0, 0, OPEN_RACK), (0, 30, GRIP_CUP), (bk, 0, OPEN_RACK)],
                        radial(p0), step=5, only=only, fallback=False,
                        lines=[((bk, 30), (0, 0), OPEN_RACK, ()),
                               ((bk, 30), (0, 30), GRIP_CUP, (f"cup{i}", f"plug{i}"))])
                if d is not None:
                    break
            else:                        # its poses clear, but no IK branch with clear lines between them
                bk = 150
                print(f"note: {sc.label}: rack cup {i + 1}: no approach with clear lines; poses only", flush=True)
                d = aim(p0, [(bk, 30, OPEN_RACK), (0, 0, OPEN_RACK), (0, 30, GRIP_CUP), (bk, 0, OPEN_RACK)],
                        radial(p0), step=5, only=only)
            rack_dir[i], rack_bk[i] = d, bk
        return rack_dir[i]

    # ------------------------------------------------------------------ 1. tray B down
    cap = ("The alloy route, start to finish. First the charge: the atomizer melts cups, the lab's own (#222), turned "
           "from high-purity bar, filled with powder and closed with a vented plug pressed home. Four go into the "
           "crucible a run: tray B holds four 5N Al cups for this run's Al-10Si and four oxygen-free Cu cups for a "
           "90/10 Cu-Ni run.")
    sc.step(f"1/{n}", cap, 1.0, None, hold=0.6,
            labels=[("tray B: powder dosing and the charge", (V.TRAY_W / 2 - 300, *V.SLOTS["R3"]), (0.84, 0.34))])
    L.fetch("B", f"1/{n}", cap, cam=CAM_WORK)
    sc.step(f"1/{n}", cap, 1.6, None, hold=2.2, cam_to=CAM_WORK,
            labels=[("charge rack: 4 x 5N Al and 4 x OFE Cu cups, a plug for each", K.rack_cup(1) + (0, 0, 70),
                     (0.16, 0.18)),
                    ("vacuum press, on tray B since set-up: Specac Atlas Autotouch 15T, our die round F1",
                     K.vp.die_top() + (0, 0, 300), (0.10, 0.36)),
                    ("multi-doser: chain carousel v12 (powder-doser #185 at 831f0cb)", K.bal_cup() + (120, 60, 600),
                     (0.66, 0.12)),
                    ("the balance in its draft cage, under the dose point", K.bal_cup() + (-60, 0, -120),
                     (0.46, 0.62))])
    cap = ("The multi-doser is powder-doser's chain carousel v12, its newest: the electronics carriage docks under the "
           "module at the station, tilts it 30° and turns its auger, and the powder falls through a hole in v12's lid "
           "over a balance in a tall draft cage (220 g to 0.1 mg), which stands under the dose point touching nothing "
           "of the doser. Ours round it: a dose post on the pan with a nest that holds the cup, a shuttle that carries "
           "the cup and its powder's funnel in through a notch in the balance's door, and a shutter over the notch. "
           "The funnel's rim stands 56 mm under the auger's exit, its tip 4 mm over the cup's mouth.")
    sc.step(f"1/{n}", cap, 1.4, None, hold=3.0, cam_to=cam_side(),
            labels=[("our shutter, over a notch in the balance's -y door", K.bal_cup() + (40, -100, 100), (0.70, 0.30)),
                    ("our dose post and nest, on the pan", K.bal_cup() + (0, 0, -60), (0.70, 0.62)),
                    ("our vessel shuttle and the Si funnel, through a port in the -y panel", K.hand_cup() + (0, 0, -40),
                     (0.24, 0.70)),
                    ("the other powders' funnels on their stand: blue Al family, orange Cu",
                     K.fstand_grasp("Ni") + (0, 0, 40), (0.10, 0.45))])

    def park(st, f, H, cam=None, cap=None):
        sc.step(st, cap, 1.1 * f, rb.joint_to(A.PARK_RAD), hold=H(0.05), cam_to=cam)
        L.note(0, "Arm", "parked")

    # ------------------------------------------------------------------ the cup's moves (round 21: v12 and the shuttle)
    def hand_aim():
        """The level direction to the cup on the shuttle's tines at the hand-over (as rack_aim): the open fingertips
        may touch the cup and the fork, nothing else (round 21: not the funnel 8 mm over the cup's rim, nor its tine's
        post, which stands in front of a gripper coming from -x -y). The cup comes and goes 3 mm over the tines."""
        if "hand" not in rack_dir:
            p0 = K.hand_cup() + (0, 0, CUP_GRASP)
            rack_dir["hand"] = aim(p0, [(150, 3, GRIP_CUP), (0, 3, GRIP_CUP), (0, 0, OPEN_CUP), (150, 0, OPEN_CUP)],
                                   (0.7, 0.7), step=5, only={car.fork_group, *(f"cup{j}" for j in range(len(SLOTS)))},
                                   lines=[((150, 3), (0, 3), GRIP_CUP, ()), ((0, 0), (150, 0), OPEN_CUP, ())])
        return rack_dir["hand"]

    def shuttle_in(i, st, cap, f, H, detail):
        """Round 21: our shutter over the notch in the balance's -y door slides open; the shuttle carries the cup and its
        funnel in (low between the frame's -y rungs, up 96 mm at Y_LIFT, level into the chamber), lowers the cup into
        the nest's ring and goes 4 mm on down its grooves. It stays: the funnel's tip is 4 mm over the cup's mouth."""
        L.note(1, "Doser", "shuttle: the cup in, under its funnel")
        sc.step(st, cap, 0.5 * f, car.to(door=1.0), hold=H(0.05), cam_to=cam_close() if detail else None)
        sc.step(st, cap, 2.4 * f, car.to(shuttle=0.0), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, car.to(fork=A.SET_U), hold=0.0)
        car.reparent(f"cup{i}", K.rig)
        sc.step(st, cap, 0.3 * f, car.to(fork=1.0), hold=H(0.05))

    def shuttle_back(i, st, cap, f, H, detail):
        """Round 21: the shuttle backs out of the chamber with its funnel, its tines out of the nest's grooves, and the
        shutter shuts, so the balance reads with only the post and the cup on the pan and the door closed."""
        L.note(1, "Doser", "shuttle back, the shutter shut")
        sc.step(st, cap, 0.8 * f, car.to(shuttle=CR.weigh_at("cup")), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, car.to(door=0.0), hold=H(0.05))

    def shuttle_out(i, st, cap, f, H, detail):
        L.note(1, "Doser", "shuttle: the cup out")
        sc.step(st, cap, 0.4 * f, car.to(door=1.0), hold=H(0.05))
        sc.step(st, cap, 0.8 * f, car.to(shuttle=0.0), hold=H(0.05))
        sc.step(st, cap, 0.3 * f, car.to(fork=A.SET_U), hold=0.0)
        car.reparent(f"cup{i}", car.fork_group)
        sc.step(st, cap, 0.4 * f, car.to(fork=0.0), hold=H(0.05))
        sc.step(st, cap, 2.4 * f, car.to(shuttle=1.0), hold=H(0.05))
        sc.step(st, cap, 0.5 * f, car.to(door=0.0), hold=H(0.05))

    def fun_aim(key, p, touch, prefer):
        """Round 21: the level direction to a funnel's band at p (as hand_aim), cached by place: in from 150 mm back,
        the pads open 6 mm a side, and up FUN_LIFT with it closed; the open pads may touch only `touch` (the funnel and
        its seat). Pointing down won't do at the hand-over: the wrist, 41 mm from the -y panel, is wider than that."""
        if key not in rack_dir:
            rack_dir[key] = aim(p, [(150, 0, OPEN_FUN), (0, 0, OPEN_FUN), (0, 0, GRIP_FUN), (0, FUN_LIFT, GRIP_FUN),
                                    (150, FUN_LIFT, GRIP_FUN)], prefer, step=5, only=set(touch),
                                lines=[((150, 0), (0, 0), OPEN_FUN, ())])
        return rack_dir[key]

    def swap_funnel(new, st, cap, f, H, detail):
        """Round 21 (#518): at the hand-over, with no cup on the shuttle, the funnel on its upper tine goes back to its
        seat on the stand and the next powder's goes on, each taken level by its band and lifted off its seat."""
        old = K.fun_on
        if old == new:
            return
        L.note(0, "Arm", f"funnels: {old} off the shuttle, {new} on")
        pt = K.tine_grasp()
        dt = fun_aim("fun_tine", pt, {f"fun_{old}", car.fork_group}, (0.7, 0.7))
        ps_old, ps_new = K.fstand_grasp(old), K.fstand_grasp(new)
        ds_old = fun_aim(f"fun_{old}", ps_old, {"fstand"}, (0.0, 1.0))
        ds_new = fun_aim(f"fun_{new}", ps_new, {f"fun_{new}", "fstand"}, (0.0, 1.0))
        up = np.array([0.0, 0.0, FUN_LIFT])
        for pw, src, ds, dst, dd, parent in ((old, pt, dt, ps_old, ds_old, "fstand"),
                                             (new, ps_new, ds_new, pt, dt, car.fork_group)):
            sc.step(st, cap, 1.0 * f, both(pre(lvl(src - ds * 150, ds), lvl(src, ds), OPEN_FUN), rb.grip_to(OPEN_FUN)),
                    hold=H(0.05))
            sc.step(st, cap, 0.6 * f, rb.line_to(lvl(src, ds)), hold=H(0.05))
            sc.step(st, cap, 0.3 * f, rb.grip_to(GRIP_FUN), hold=H(0.05))
            rb.grasp(f"fun_{pw}")
            sc.step(st, cap, 0.3 * f, rb.line_to(lvl(src + up, ds)), hold=0.0)
            sc.step(st, cap, 0.5 * f, rb.line_to(lvl(src + up - ds * 150, ds)), hold=H(0.05))
            sc.step(st, cap, 1.0 * f, pre(lvl(dst + up - dd * 150, dd), lvl(dst + up, dd)), hold=H(0.05))
            sc.step(st, cap, 0.6 * f, rb.line_to(lvl(dst + up, dd)), hold=H(0.05))
            sc.step(st, cap, 0.3 * f, rb.line_to(lvl(dst, dd)), hold=H(0.05))
            sc.step(st, cap, 0.3 * f, rb.grip_to(OPEN_FUN), hold=H(0.05))
            rb.release(parent)
            sc.step(st, cap, 0.5 * f, rb.line_to(lvl(dst - dd * 150, dd)), hold=H(0.05))
        K.fun_on = new
        L.note(0, "Arm", f"the {new} funnel on the shuttle")

    def rack_to_balance(i, st, cap, f, H, detail):
        p0 = K.rack_cup(i) + (0, 0, CUP_GRASP)
        d0 = rack_aim(i)
        bk = rack_bk[i]
        ph = K.hand_cup() + (0, 0, CUP_GRASP)
        dh = hand_aim()
        sc.step(st, cap, 1.6 * f, both(pre(lvl(p0 - d0 * bk + (0, 0, 30), d0), lvl(p0, d0), OPEN_RACK),
                                       rb.grip_to(OPEN_RACK)), hold=H(0.05), cam_to=CAM_WORK if detail else None)
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(p0, d0)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        sc.step(st, cap, 0.6 * f, rb.line_to(lvl(p0 + (0, 0, 30), d0)), hold=0.0)
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(p0 - d0 * bk + (0, 0, 30), d0)), hold=H(0.05))
        to_fork(st, cap, f, H)

    def to_fork(st, cap, f, H):
        """The cup the arm holds, onto the shuttle's fork at the hand-over outside the doser's -y panel."""
        ph = K.hand_cup() + (0, 0, CUP_GRASP)
        dh = hand_aim()
        sc.step(st, cap, 1.4 * f, pre(lvl(ph - dh * 150 + (0, 0, 3), dh), lvl(ph + (0, 0, 3), dh)), hold=H(0.05))
        sc.step(st, cap, 1.0 * f, rb.line_to(lvl(ph + (0, 0, 3), dh)), hold=H(0.05))
        sc.step(st, cap, 0.3 * f, rb.line_to(lvl(ph, dh)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(OPEN_CUP), hold=H(0.05))
        rb.release(car.fork_group)
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(ph - dh * 150, dh)), hold=H(0.05))

    def weigh(i, value, what, st, cap, f, H, detail, still=None):
        """The reading settles with the shutter shut and the station still: the cup is weighed where it was dosed
        (the module stays docked and tilted while it is on the post, its auger stopped)."""
        def settle(u, value=value):
            v = value + 0.0007 * math.sin(u * 19) * (1 - u)
            L.note(2, "HR-202i", f"{v:.4f} g{'  stable: ' + what if u > 0.85 else ''}")
        if still:
            STILLS[still] = sc.n + int(round(1.4 * f * scene.FPS)) + int(round(0.6 * scene.FPS))
        sc.step(st, cap, 1.4 * f, settle, hold=2.6 if detail else 0.0)

    def from_fork(i, st, cap, f, H, detail):
        """Cup i, from the shuttle's fork at the hand-over, into the gripper."""
        ph = K.hand_cup() + (0, 0, CUP_GRASP)
        dh = hand_aim()
        sc.step(st, cap, 1.3 * f, both(pre(lvl(ph - dh * 150, dh), lvl(ph, dh), OPEN_CUP), rb.grip_to(OPEN_CUP)),
                hold=H(0.05), cam_to=CAM_WORK if detail else None)
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(ph, dh)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        sc.step(st, cap, 0.3 * f, rb.line_to(lvl(ph + (0, 0, 3), dh)), hold=0.0)
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(ph - dh * 150 + (0, 0, 3), dh)), hold=H(0.05))

    def balance_to_rack(i, st, cap, f, H, detail):
        d1 = rack_aim(i)
        bk = rack_bk[i]
        c_r = K.rack_cup(i) + (0, 0, CUP_GRASP)
        from_fork(i, st, cap, f, H, detail)
        sc.step(st, cap, 1.3 * f, pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), lvl(c_r + (0, 0, 30), d1)), hold=H(0.05),
                cam_to=CAM_RACK if detail else None)
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c_r + (0, 0, 30), d1)), hold=H(0.05))
        sc.step(st, cap, 0.5 * f, rb.line_to(lvl(c_r, d1)), hold=H(0.05))       # round 11: on its seat, not 1 mm over
        sc.step(st, cap, 0.4 * f, rb.grip_to(OPEN_RACK), hold=H(0.05))
        rb.release("crack")
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c_r - d1 * bk, d1)), hold=H(0.05))

    def dock(m, st, cap, f, H, detail, ghost=False, cam=None):
        """Index to module m if it isn't at the station, dock it and tilt it 30° (v12's EC parks 361 mm up and over;
        the post and the cup stand clear under it whatever it does)."""
        if car.state["shift"] != car.index_to(m):
            L.note(1, "Doser", f"indexing to module {m + 1}")
            sc.step(st, cap, 2.2 * f, car.to(shift=car.index_to(m)), hold=H(0.1), cam_to=cam)
            cam = None
        L.note(1, "Doser", f"module {m + 1} docking")
        sc.step(st, cap, 1.2 * f, both(car.to(ext=CR.DOCK_EXT, magnet_on=True), car.ghost(0.18) if ghost else None),
                hold=H(0.1), cam_to=cam)
        sc.step(st, cap, 1.3 * f, car.to(tilt=CR.TILT), hold=H(0.05))
        L.note(1, "Doser", f"module {m + 1} docked, tilted 30°")

    def undock(m, st, cap, f, H, ghost=False):
        L.note(1, "Doser", f"module {m + 1} back, parking")
        sc.step(st, cap, 1.0 * f, car.to(tilt=0.0), hold=H(0.05))
        sc.step(st, cap, 0.9 * f, both(car.to(ext=0.0, magnet_on=False), car.ghost(1.0) if ghost else None),
                hold=H(0.1))
        L.note(1, "Doser", f"module {m + 1} parked")

    def dose(i, layer, st, caps, f, H, detail, still=None, still_w=None, weigh_what=""):
        """Round 21's station cycle for one layer: index, dock and tilt with the post empty; the shuttle sets cup i in
        the nest and stays, its funnel over the cup's mouth; dose by weight (quarter turns, a reading after each), 56 mm
        onto the funnel's cone and down its stem into the bore (layer 0: the alloying powder, to its column; layer 1:
        the top-up, to the set plug's line); one reverse turn at the tilt with the cup still under the exit; the
        shuttle backs out and the shutter shuts, and the reading settles; the shuttle takes the cup out; tilt back and
        park. caps: (docking and in, dosing, weighing, out)."""
        metal, pw = SLOTS[i]
        pr = PRUN[metal]
        pname = pw if layer == 0 else AP.TOPUP[metal][0]
        grams = pr["alloying_g"] * (1 + ERR[i]) if layer == 0 else topup_g(i)
        h_from = 0.0 if layer == 0 else pr["column_mm_alloying"]
        h_to = pr["column_mm_alloying"] if layer == 0 else pr["column_mm_set"]
        m = MODULE[pname]
        g0 = cup_g[metal] if layer == 0 else read[i][0]           # on the pan before this dose
        ghost = m == MODULE["Si"]
        seat = K.bal_cup()
        cam_dose = cam_close()
        c_in, c_dose, c_weigh, c_out = caps
        dock(m, st, c_in, f, H, detail, ghost=ghost, cam=cam_wide_dose() if detail else None)
        L.note(2, "HR-202i", "0.0000 g  tared (the post)")
        shuttle_in(i, st, c_in, f, H, detail)
        L.note(2, "HR-202i", f"{g0:.4f} g")
        if detail:                             # round 14: time to read what changed (the caption is the station's)
            sc.step(st, c_in, 0.6, None, hold=2.4, cam_to=cam_dose)
            K.cut(i, True, sleeve=None)
        L.note(1, "Doser", f"module {m + 1} tilted, dosing {pname} by auger turns")
        spin0 = car.state["spin"]
        stt = car.to(spin=spin0 + 2 * math.pi * 2.0)              # eight quarter turns, a reading after each

        def run(u, stt=stt):
            stt(u)
            on = 1.0 if 0.05 < u < 0.95 else 0.0
            pts = stream_points(L, K, i, u * 6.0, on)
            sc.alpha["stream"] = 1.0 if len(pts) else 0.0
            if len(pts):
                sc.set_mesh("stream", pv.PolyData(pts))
            k = min(1.0, max(0.0, (u - 0.12) / 0.83))
            if layer == 0:
                K._point[i] = k > 0.02
                K.powder_h[i] = h_to * max(0.0, (k - 0.08) / 0.92)
                K.powder_h2[i] = K.powder_h[i]
            else:
                K.powder_h2[i] = h_from + (h_to - h_from) * k
            K.apply()
            if detail:
                K.cut(i, True, sleeve=None)
            kq = math.floor(k * 8.0 + 1e-6) / 8.0                  # the balance reads after each quarter turn
            L.note(1, "Doser", f"module {m + 1}: dose-to {grams:.2f} g {pname}, quarter auger turns")
            L.note(2, "HR-202i", f"{g0 + grams * kq:.4f} g")
        if still:
            STILLS[still] = sc.n + int(round(3.4 * f * 0.8 * scene.FPS))
        sc.step(st, c_dose, 3.4 * f, run, hold=2.6 if detail else 0.0, live=False)
        sc.alpha["stream"] = 0.0
        if layer == 0:
            K.powder_h[i] = h_to
            K._point[i] = True
        K.powder_h2[i] = h_to
        K.apply()
        L.note(1, "Doser", f"module {m + 1}: one turn back at the tilt")
        sc.step(st, c_dose, 0.7 * f, car.to(spin=spin0 + 2 * math.pi), hold=H(0.05))
        K.cut(i, False, sleeve=None)
        value = read[i][0] if layer == 0 else read[i][1]
        shuttle_back(i, st, c_weigh, f, H, detail)
        weigh(i, value, weigh_what, st, c_weigh, f, H, detail, still=still_w)
        shuttle_out(i, st, c_out, f, H, detail)
        L.note(2, "HR-202i", "0.0000 g")
        undock(m, st, c_out, f, H, ghost=ghost)

    def reweigh(i, st, caps, f, H, detail, value, what, still=None):
        """Round 14 (Sterling: "We should probably be weighing the cups again after doing the press fit"): the pressed
        cup back on the nest, read, out. Round 21: v12's carriage stays parked for it (v5's parked over the post)."""
        c_in, c_weigh, c_out = caps
        L.note(2, "HR-202i", "0.0000 g  tared (the post)")
        shuttle_in(i, st, c_in, f, H, detail)
        shuttle_back(i, st, c_weigh, f, H, detail)
        weigh(i, value, what, st, c_weigh, f, H, detail, still=still)
        shuttle_out(i, st, c_out, f, H, detail)
        L.note(2, "HR-202i", "0.0000 g")

    def topup_g(i):
        """The top-up, from the weighed alloying dose: for Cu-10Ni the Cu that keeps the cup at 10 wt % Ni; for
        Al-10Si the AlSi10Mg is itself 10 % Si, so the run's AlSi10Mg dose."""
        metal = SLOTS[i][0]
        pr = PRUN[metal]
        m_pw = read[i][0] - cup_g[metal]
        if metal == "Cu":
            return 9.0 * m_pw - pr["cup_plus_plug_g"]
        return pr["top_up_g"]

    def funnel_for(pname, st, f, H, detail):
        """Round 21: the powder's own funnel onto the shuttle, if another is on it (the first cup of a powder only)."""
        if K.fun_on == pname:
            return
        fam = {"Al": "blue, the Al family's colour", "Cu": "orange, the Cu family's colour"}[FUN_FAMILY[pname]]
        cap = (f"The powder changes, so the funnel does: one funnel per powder, so none carries another's dust. The arm "
               f"takes the {K.fun_on} funnel off the shuttle's upper tine by its band, level, sets it back in its seat "
               f"on the stand and puts the {pname} funnel on (its band {fam}, the powder's name on it)."
               if detail else None)
        # round 21 (#518 review): from high on the +x -y side, over the stand, so the arm comes in from the edge of the
        # view; from -x -y its upper arm and forearm filled it
        cam = cam_near(sc.world("fstand")[:3, 3], (416.0, -440.0, 740.0), (-80.0, 60.0, 100.0))
        sc.step(st, cap, 0.5 * f, None, hold=0.6 if detail else 0.0, cam_to=cam if detail else None,
                labels=[(f"the {pname} funnel", K.fstand_grasp(pname) + (0, 0, 40), (0.80, 0.78)),
                        (f"the {K.fun_on} funnel, on the shuttle", K.tine_grasp() + (0, 0, 40), (0.70, 0.12))]
                if detail else ())
        swap_funnel(pname, st, cap, f, H, detail)

    # ------------------------------------------------------------------ layer 1: the alloying powder, weighed
    def layer1(i, fast):
        metal, pw = SLOTS[i]
        detail = not fast
        f = F_FAST if fast else F_DETAIL[metal]
        H = (lambda x: x) if detail else (lambda x: 0.0)
        pr = PRUN[metal]
        st = f"{2 if metal == 'Al' else 4}/{n}"
        first = detail and metal == "Al"
        cap = None
        read[i] = [cup_g[metal] + pr["alloying_g"] * (1 + ERR[i]), None]
        r = read[i][0]
        caps = (None, None, None, None)
        if detail:
            cap = (f"The {A.ROBOT_NAME} takes an empty {CUP_NAME[metal]} cup from the rack, level, and sets it on the "
                   f"tines of our shuttle outside the doser, under the Si funnel on its upper tine (the 108 mm between "
                   f"v12's -y rungs won't pass the gripper's 127 mm knuckles)." if first else
                   f"The first Cu cup in full, as the Al cups, under the Ni funnel.")
            caps = ((f"With nothing on the post, the carousel brings module {MODULE[pw] + 1} ({pw}) to the station; "
                     f"the P16s lift the electronics carriage to dock it and it tilts 30°. Our shutter over the notch "
                     f"in the balance's -y door slides open and the shuttle carries the cup in under its funnel: low "
                     f"between the frame's rungs, up 96 mm, level into the chamber. It lowers the cup into the nest on "
                     f"our dose post (a 4 mm ring round its foot) and goes on 4 mm down the nest's grooves; the funnel "
                     f"stays over the cup's mouth, 4 mm up." if first else
                     f"Module {MODULE[pw] + 1} (Ni) docks and tilts; the cup goes into the nest under the Ni funnel."),
                    (f"Dose-to turns the auger a quarter turn at a time and reads the balance after each, to "
                     f"{pr['alloying_g']:.2f} g: the powder falls 56 mm onto the funnel's 32 mm cone (v12 doses into a "
                     f"beaker 33 mm down; round 14's cup was 45 mm down, round 9's 153) and its stem puts it in the "
                     f"cup's 1/2 in bore, up to {pr['column_mm_alloying']:.0f} mm; then one turn back, the cup still "
                     f"under the exit. Cut open here: the bore fills from the 118° drill point." if first else
                     f"Module {MODULE[pw] + 1} doses {pr['alloying_g']:.2f} g of Ni, {pr['column_mm_alloying']:.0f} mm "
                     f"up the bore."),
                    (f"The shuttle backs out with the funnel and the shutter shuts; the station still, the reading "
                     f"settles: {r:.4f} g, the cup's "
                     f"{cup_g[metal]:.2f} g (weighed once, when it was turned) plus {r - cup_g[metal]:.4f} g of {pw} "
                     f"against {pr['alloying_g']:.2f} g. Inside ±{TOL * 100:.0f} % (assumed), it goes on; a short cup "
                     f"gets another quarter turn where it stands." if first else
                     f"{r:.4f} g: {r - cup_g[metal]:.4f} g of Ni against {pr['alloying_g']:.2f} g. A Cu cup is "
                     f"{r:.0f} g here, well inside the HR-202i's 220 g."),
                    "The shuttle brings it out, the module tilts back and parks; back to the rack, to wait for its "
                    "top-up.")
            L.note(0, "Arm", f"{CUP_NAME[metal]} cup {i + 1}: rack to the balance")
        funnel_for(pw, st, f, H, detail)
        rack_to_balance(i, st, cap, f, H, detail)
        park(st, f, H, cam=cam_wide_dose() if detail else None, cap=cap)
        dose(i, 0, st, caps, f, H, detail, still="dose" if first else None, still_w="weigh" if first else None,
             weigh_what=f"{r - cup_g[metal]:.4f} g {pw}")
        if detail:
            L.note(0, "Arm", f"cup {i + 1}: balance to the rack")
        balance_to_rack(i, st, caps[3], f, H, detail)

    # ------------------------------------------------------------------ layer 2: the top-up, weighed, plug, press, away
    def layer2(i, fast):
        metal, pw = SLOTS[i]
        detail = not fast
        f = F_FAST if fast else F_DETAIL[metal]
        H = (lambda x: x) if detail else (lambda x: 0.0)
        pr = PRUN[metal]
        top_name = AP.TOPUP[metal][0]
        first = detail and metal == "Al"
        st = f"{3 if metal == 'Al' else 5}/{n}"
        cap = None
        g_top = topup_g(i)
        read[i][1] = read[i][0] + g_top * (1 + 0.5 * ERR[(i + 3) % len(ERR)])
        r1, r2 = read[i]
        caps = (None, None, None, None)
        if detail:
            cap = (f"Then the top-up, the cup's own metal: back to the doser's shuttle." if first else
                   f"The first Cu cup again, for its Cu.")
            caps = ((f"Module {MODULE[top_name] + 1} ({top_name}) comes to the station, docks and tilts; the cup goes "
                     f"back into the nest, under the {top_name} funnel." if first else
                     f"Module {MODULE[top_name] + 1} (Cu) docks; into the nest, under the Cu funnel."),
                    (f"Module {MODULE[top_name] + 1}, {top_name}: {g_top:.2f} g tops the bore up to where the plug "
                     f"will stand, {pr['column_mm_set']:.0f} mm up, so the plug has powder to press. AlSi10Mg is itself "
                     f"10 % Si, so the cup stays Al-10Si." if first else
                     f"Module {MODULE[top_name] + 1}: {g_top:.2f} g of Cu, worked out from the Ni the balance read so "
                     f"the cup stays 10 wt % Ni, tops the bore up to the plug line."),
                    (f"{r2:.4f} g: {r1 - cup_g[metal]:.4f} g of {pw} and {r2 - r1:.4f} g of {top_name}, tapped "
                     f"{pr['column_mm_set']:.0f} mm up the bore."),
                    "Out, and back to the rack for its plug.")
            L.note(0, "Arm", f"cup {i + 1}: rack to the balance")
        funnel_for(top_name, st, f, H, detail)
        rack_to_balance(i, st, cap, f, H, detail)
        park(st, f, H, cam=cam_wide_dose() if detail else None, cap=cap)
        dose(i, 1, st, caps, f, H, detail, weigh_what=f"{r2 - r1:.4f} g {top_name}")
        balance_to_rack(i, st, caps[3], f, H, detail)
        # -------------------------------------------------- the plug, at the rack; then the cup onto the press's pin
        vp = K.vp
        d1 = rack_aim(i)
        c_r = K.rack_cup(i) + (0, 0, CUP_GRASP)
        if detail:
            cap = (f"Its plug goes into the mouth at the rack, on its 15° lead-in, 8.0 mm proud: low down, where the "
                   f"gripper can come at it from above. (The press works too high for that: the wrist would hit the "
                   f"VLM's opening.)" if first else "The plug, into the mouth at the rack.")
            L.note(0, "Arm", f"plug {i + 1}: into its cup")
        g0 = K.rack_plug(i) + (0, 0, PLUG_GRASP)
        sc.step(st, cap, 1.2 * f, both(pre(dwn(g0 + (0, 0, 120)), dwn(g0), OPEN_PLUG), rb.grip_to(OPEN_PLUG)),
                hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(dwn(g0)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(GRIP_PLUG), hold=H(0.05))
        rb.grasp(f"plug{i}")
        sc.step(st, cap, 0.6 * f, rb.line_to(dwn(g0 + (0, 0, 120))), hold=H(0.05))
        lead = C.PLUG_LEADIN_L * 0.98                       # the lead-in lets the plug stand 1.5 mm in the mouth
        top = K.rack_cup(i) + (0, 0, C.SLUG_L)
        g1 = top + (0, 0, PLUG_GRASP - lead)
        sc.step(st, cap, 1.1 * f, pre(dwn(g1 + (0, 0, 110)), dwn(g1 + (0, 0, 3))), hold=H(0.05))
        sc.step(st, cap, 0.8 * f, rb.line_to(dwn(g1 + (0, 0, 3))), hold=H(0.05))
        sc.step(st, cap, 0.3 * f, rb.line_to(dwn(g1)), hold=H(0.05))
        sc.step(st, cap, 0.3 * f, rb.grip_to(OPEN_PLUG), hold=H(0.05))
        rb.release(f"cup{i}")
        sc.step(st, cap, 0.6 * f, rb.line_to(dwn(g1 + (0, 0, 140))), hold=H(0.05))
        if detail:
            cap = (f"Then the cup, its plug riding in the mouth, goes to the vacuum press (a Specac Atlas Autotouch 15T, on "
                   f"tray B since set-up). The arm stands it on the raised ejector pin of the lab's evacuable die, its "
                   f"bottom {VPm.CATCH:.0f} mm down in the catch ring on F1, so it can't tip; the pin lowers it into F1, "
                   f"#222's steel sleeve." if first else
                   "Into the die's catch ring, on the pin, which lowers it into F1.")
            L.note(0, "Arm", f"cup {i + 1}: rack to press")
        bk = rack_bk[i]
        sc.step(st, cap, 1.2 * f, both(pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), lvl(c_r, d1), OPEN_RACK),
                                       rb.grip_to(OPEN_RACK)), hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c_r, d1)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        sc.step(st, cap, 0.6 * f, rb.line_to(lvl(c_r + (0, 0, 30), d1)), hold=0.0)
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c_r - d1 * bk + (0, 0, 30), d1)), hold=H(0.05))
        q_up = vp.cup_seat() + (0, 0, CUP_GRASP)
        dq = aim(q_up, [(170, 50), (0, 50), (0, 1), (170, 0)], radial(q_up))
        cam_press = cam_near(vp.die_top(), (-430.0, -760.0, 420.0), (60.0, 0.0, 40.0))
        sc.step(st, cap, 1.5 * f, pre(lvl(q_up - dq * 170 + (0, 0, 50), dq), lvl(q_up + (0, 0, 50), dq)), hold=H(0.05),
                cam_to=cam_press if detail else None,
                labels=[] if not first else [
                    ("vacuum press, on tray B since set-up: Specac Atlas Autotouch 15T", vp.die_top() + (120, 150, 260),
                     (0.56, 0.20)),
                    ("our evacuable die round F1, on its shuttle", vp.die_top() + (30, 0, -30), (0.16, 0.62)),
                    (f"catch ring: holds the cup's bottom {VPm.CATCH:.0f} mm", vp.die_top() + (-12, -6, 0), (0.62, 0.70)),
                    ("vacuum pump, valves, gauge", vp.world("vpress", (-420, -20, 240)), (0.12, 0.34))])
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(q_up + (0, 0, 50), dq)), hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(q_up, dq)), hold=H(0.05))     # round 11: on the pin, not 1 mm over
        sc.step(st, cap, 0.4 * f, rb.grip_to(OPEN_CUP), hold=H(0.05))
        rb.release("vp_pin")
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(q_up - dq * 170, dq)), hold=H(0.05), labels=[])
        sc.step(st, cap, 0.9 * f, vp.to(e=0.0), hold=H(0.05))
        L.note(3, "Press", "cup in F1, plug 8.0 mm proud")
        # the punch, from its rest, into the die on the plug, held level by its flange: its O-ring seals the bore
        if detail:
            cap = ("Then the die's punch, from its rest beside the press, held level by its flange. It goes down into "
                   "the die's bore and stands on the plug; its O-ring seals the bore, and the channel across the plug's "
                   "top (DAL #156) keeps the vent open under it." if first else "The punch, from its rest into the die.")
            L.note(0, "Arm", "punch: rest to die")
        gp = vp.punch_grasp_rest()
        gd = vp.punch_grasp_die()
        # round 21 (V4): lifted 80 mm clear of its rest, not 20, before the move to the die: the fingers on the flange
        # were level with the bore wand's handle on its rest 70 mm away, and the move's first frame took the right
        # fingertip 3 mm into it (the first Cu cup, frame 3820)
        dp = aim(gp, [(150, 0), (0, 0), (0, AP.REST_POCKET + 80)], radial(gp))
        dd = aim(gd, [(0, 32), (0, 2), (0, 0), (160, 0)], radial(gd))
        sc.step(st, cap, 1.3 * f, both(pre(lvl(gp - dp * 150, dp), lvl(gp, dp), AP.OPEN_FLANGE),
                                       rb.grip_to(AP.OPEN_FLANGE)), hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gp, dp)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(AP.GRIP_FLANGE), hold=H(0.05))
        rb.grasp("vp_punch")
        vp.punch_at = "held"
        sc.step(st, cap, 0.6 * f, rb.line_to(lvl(gp + (0, 0, AP.REST_POCKET + 80), dp)), hold=H(0.05))
        sc.step(st, cap, 1.1 * f, pre(lvl(gd + (0, 0, 32), dd), lvl(gd + (0, 0, 2), dd)), hold=H(0.05))
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(gd + (0, 0, 2), dd)), hold=H(0.05))
        sc.step(st, cap, 0.3 * f, rb.line_to(lvl(gd, dd)), hold=H(0.05))
        sc.step(st, cap, 0.3 * f, rb.grip_to(AP.OPEN_FLANGE), hold=H(0.05))
        rb.release("vp_shuttle")
        vp.punch_into_die()
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gd - dd * 160, dd)), hold=H(0.05))
        park(st, f, H, cap=cap)
        # -------------------------------------------------- the press cycle, under vacuum
        if detail:
            cap = ("The shuttle carries the die in under the leadscrew and the guard comes down: the press won't start "
                   "with it up. V1 opens to the pump, slowly at first through the needle valve so the powder stays put. "
                   "Air leaves the cup through the plug's vent and out of the die's port: under 1 mbar in about 2 min."
                   if first else "Shuttle in, guard down, pumped below 1 mbar.")
            L.note(3, "Press", "shuttle in, guard down")
        in_c = vp.world("vpress", (VPm.AXX, VPm.AXY, VPm.Z_PISTON + VPm.CUP_BASE + 52.0))
        cam_cut = cam_near(in_c, (110.0, -300.0, 70.0), (0.0, 0.0, 0.0))
        sc.step(st, cap, 1.2 * f, vp.to(y=VPm.AXY), hold=H(0.05), cam_to=cam_near(
            in_c, (420.0, -880.0, 380.0), (0.0, 40.0, 40.0)) if detail else None)
        sc.step(st, cap, 1.0 * f, vp.to(guard=0.0), hold=H(0.05))
        if detail:
            K.cut(i, True, sleeve=True)
        plug_local = sc.gmat[f"plug{i}"].copy()
        plug_z0 = float(plug_local[2, 3])

        def pump(u):
            vp.st["mbar"] = 1013.0 * (0.8 / 1013.0) ** u
            vp.apply()
            on = 0.02 < u < 0.9 and detail
            sc.alpha["vpress/air"] = 1.0 if on else 0.0
            if on:
                vp.air(f"cup{i}", u * 3.0, plug_z0)
            L.note(3, "Press", vp.gauge())
        sc.step(st, cap, 3.0 * f, pump, hold=H(0.2), cam_to=cam_cut if detail else None, live=False)
        sc.alpha["vpress/air"] = 0.0
        if detail:
            cap = (f"Start: program 1 pumps up to {AP.SET_T:.1f} t ({AP.SET_T * 9.80665:.1f} kN). The ram lifts the die "
                   f"2 mm to the leadscrew, then drives the plug {VPm.TRAVEL:.1f} mm to flush: the powder goes from "
                   f"{100 * pr['rel_density_set']:.0f} to {100 * pr['rel_density_flush']:.0f} % dense, with no air in it "
                   f"(DAL #140). It holds a minute, topping the load up as the powder settles; at flush the punch's "
                   f"collar lands on the catch ring, and F1 under it takes what's left." if first else
                   f"{AP.SET_T:.1f} t: the plug goes {VPm.TRAVEL:.1f} mm to flush, the powder from "
                   f"{100 * pr['rel_density_set']:.0f} to {100 * pr['rel_density_flush']:.0f} % dense.")
        h_set = pr["column_mm_set"]

        def press(u):
            r = (VPm.GAP + VPm.TRAVEL) * u
            x = max(0.0, r - VPm.GAP)
            vp.st["ram"], vp.st["x"] = r, x
            vp.st["load"] = AP.SET_T * (0.0 if r <= VPm.GAP else min(1.0, 0.25 * (x / VPm.TRAVEL) + 0.75 *
                                                                     (x / VPm.TRAVEL) ** 3))
            sc.gmat[f"plug{i}"] = T((0, 0, -x)) @ plug_local
            K.squeeze[i] = (h_set - x) / h_set
            K.apply()
            L.note(3, "Press", vp.gauge())
        if first:
            STILLS["press"] = sc.n + int(round(3.0 * f * scene.FPS * 0.92))
        sc.step(st, cap, 3.0 * f, press, hold=H(0.05))
        L.note(3, "Press", vp.gauge() + ", holding")
        sc.step(st, cap, 0.8 * f, None, hold=0.6 if detail else 0.0)
        if detail:
            cap = ("Slow release; V2 lets dry argon into the die, so the cup sees no air until it is out; the guard goes "
                   "up and the shuttle brings the die out. The plug is flush with the rim." if first else
                   "Released, vented with dry Ar, out.")
        sc.step(st, cap, 1.0 * f, vp.to(load=0.0, ram=0.0), hold=H(0.05))
        sc.step(st, cap, 1.2 * f, vp.to(mbar=1013.0), hold=H(0.05))
        L.note(3, "Press", vp.gauge() + ", vented with Ar")
        K.cut(i, False, sleeve=True)
        sc.step(st, cap, 1.0 * f, vp.to(guard=1.0), hold=H(0.05), cam_to=cam_press if detail else None)
        sc.step(st, cap, 1.2 * f, vp.to(y=VPm.Y_OUT), hold=H(0.05))
        L.note(3, "Press", "shuttle out, plug flush")
        # the punch back to its rest; the pin pushes the cup up out of F1
        if detail:
            cap = (f"The arm lifts the punch off, now the die is vented (under vacuum it would be held down with about "
                   f"30 N), and puts it back on its rest, which is a brush cup: a ring of nylon bristles in its pocket, "
                   f"drawn on by a vacuum line. In and out twice, the punch's nose, collar and O-ring leave their fines "
                   f"there. The pin pushes the cup up out of F1 and stops with its bottom {VPm.CATCH:.0f} mm in the "
                   f"catch ring." if first else
                   "The punch through its brush cup onto its rest; the pin pushes the cup up into the catch ring.")
            L.note(0, "Arm", "punch: die to its brush-cup rest")
        gd2 = vp.punch_grasp_die() - (0, 0, VPm.TRAVEL)
        sc.step(st, cap, 1.2 * f, both(pre(lvl(gd2 - dd * 160, dd), lvl(gd2, dd), AP.OPEN_FLANGE),
                                       rb.grip_to(AP.OPEN_FLANGE)), hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gd2, dd)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(AP.GRIP_FLANGE), hold=H(0.05))
        rb.grasp("vp_punch")
        vp.punch_at = "held"
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gd2 + (0, 0, 40), dd)), hold=H(0.05))
        sc.step(st, cap, 1.1 * f, pre(lvl(gp + (0, 0, AP.REST_POCKET + 20), dp), lvl(gp + (0, 0, 1), dp)),
                hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gp + (0, 0, 1), dp)), hold=H(0.05))
        L.note(3, "Press", "punch: brushed and vacuumed in its rest")
        for _ in range(2):                    # round 14: in and out of the brush ring, twice
            sc.step(st, cap, 0.4 * f, rb.line_to(lvl(gp + (0, 0, 16), dp)), hold=0.0)
            sc.step(st, cap, 0.4 * f, rb.line_to(lvl(gp + (0, 0, 1), dp)), hold=0.0)
        sc.step(st, cap, 0.3 * f, rb.grip_to(AP.OPEN_FLANGE), hold=H(0.05))
        rb.release("vpress")
        vp.punch_rest()
        vp.st["x"] = 0.0
        sc.step(st, cap, 0.6 * f, rb.line_to(lvl(gp - dp * 150, dp)), hold=H(0.05))
        sc.step(st, cap, 0.8 * f, vp.to(e=VPm.VP["eject"]), hold=H(0.05))
        L.note(3, "Press", "cup ejected, shuttle out")
        made[metal] += 1
        charge_line()
        # -------------------------------------------------- round 14: weighed again, on the doser's balance
        q = K.nest_seat() + (0, 0, CUP_GRASP)
        plug_g = pr["cup_plus_plug_g"] - cup_g[metal]
        expect = r2 + plug_g
        meas = expect + REWEIGH_ERR[i]
        reweighed[i] = dict(before_press_g=round(r2, 4), plug_g=round(plug_g, 4), expected_g=round(expect, 4),
                            measured_g=round(meas, 4), difference_mg=round(1000 * (meas - expect), 1))
        caps = (None, None, None)
        if detail:
            cap = ("Pressed, the cup goes back to the doser to be weighed again (Sterling, PR #318), so a run records "
                   "each charge as pressed and catches powder lost at the press." if first else
                   "Back to the doser, to be weighed again.")
            caps = (("The cup goes back into the nest, under the AlSi10Mg funnel; nothing is dosed, and the module "
                     "at the station stays parked." if first else "Into the nest."),
                    (f"{meas:.4f} g: {r2:.4f} g before pressing plus its {plug_g:.4f} g plug (weighed once, when it "
                     f"was turned) is {expect:.4f} g, so {1000 * (meas - expect):+.1f} mg: inside ±1.0 mg, no powder "
                     f"lost. The reading goes into the run's record with the cup's serial." if first else
                     f"{meas:.4f} g against {expect:.4f} g expected: {1000 * (meas - expect):+.1f} mg."),
                    "Out again.")
            L.note(0, "Arm", f"cup {i + 1}: press to the balance")
        sc.step(st, cap, 1.2 * f, both(pre(lvl(q - dq * 170, dq), lvl(q, dq), OPEN_CUP), rb.grip_to(OPEN_CUP)),
                hold=H(0.05),
                cam_to=cam_near(K.nest_seat(0.0), (-520.0, -760.0, 470.0), (60.0, 0.0, 60.0)) if detail else None)
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(q, dq)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        sc.step(st, cap, 0.6 * f, rb.line_to(lvl(q + (0, 0, 40), dq)), hold=0.0)
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(q - dq * 170 + (0, 0, 40), dq)), hold=H(0.05))
        to_fork(st, cap, f, H)
        park(st, f, H, cam=cam_wide_dose() if detail else None, cap=cap)
        reweigh(i, st, caps, f, H, detail, meas, f"{1000 * (meas - expect):+.1f} mg against the expected",
                still="reweigh" if first else None)
        # -------------------------------------------------- away: Al cups to the MiR's carrier, Cu cups to the rack
        if detail:
            charged = meas
            cap = (f"The charged cup, {charged:.1f} g, its plug flush on {r2 - cup_g[metal]:.1f} g of powder pressed to "
                   f"{100 * pr['rel_density_flush']:.0f} % under vacuum, goes onto the carrier on the MiR250's cabinet, "
                   f"beside the arm, for the atomizer." if metal == "Al" else
                   f"The charged Cu cup, {charged:.1f} g, goes back on the rack for its own run.")
            L.note(0, "Arm", f"cup {i + 1}: balance to the {'MiR' if metal == 'Al' else 'rack'}")
        from_fork(i, st, cap, f, H, detail)
        if metal == "Al":
            k = sum(1 for s in SLOTS[:i] if s[0] == "Al")
            c = K.carrier_seat(k) + (0, 0, CUP_GRASP)
            # round 15: #364's left base camera stood by the carrier's third pocket (the row now straddles it:
            # charge.CARRIER_Y0); with no clear approach the fallback from 170 mm back put the wrist in the Kardex's
            # bay (1 frame at 6 fps, as on the old lab): shorter approaches, at 5° steps, before any contact is allowed
            # and, as at the rack, the straight lines in and out clear in one IK branch: the first cup's line in from
            # beyond the cabinet's end went through the left camera (2 frames at 12 fps)
            for bc in (170, 120, 90):
                d = aim(c, [(bc, 40, GRIP_CUP), (0, 40, GRIP_CUP), (0, 1, GRIP_CUP), (0, 1, OPEN_CUP),
                            (bc, 0, OPEN_CUP)], (0.0, -1.0), step=15 if bc == 170 else 5,
                        only={f"cup{i}", f"plug{i}", K.amr}, fallback=False,
                        lines=[((bc, 40), (0, 40), GRIP_CUP, (f"cup{i}", f"plug{i}")),
                               ((0, 0), (bc, 0), OPEN_CUP, (f"cup{i}", f"plug{i}"))])
                if d is not None:
                    break
            else:
                bc = 170
                d = aim(c, [(bc, 40, GRIP_CUP), (0, 40, GRIP_CUP), (0, 1, GRIP_CUP), (0, 1, OPEN_CUP),
                            (bc, 0, OPEN_CUP)], (0.0, -1.0), only={f"cup{i}", f"plug{i}", K.amr})
            sc.step(st, cap, 1.6 * f, pre(lvl(c - d * bc + (0, 0, 40), d), lvl(c + (0, 0, 40), d)), hold=H(0.05),
                    cam_to=CAM_AMR if detail else None)
            sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c + (0, 0, 40), d)), hold=H(0.05))
            sc.step(st, cap, 0.6 * f, rb.line_to(lvl(c, d)), hold=H(0.05))
            sc.step(st, cap, 0.4 * f, rb.grip_to(OPEN_CUP), hold=H(0.05))
            rb.release(K.amr)
            sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c - d * bc, d)), hold=H(0.05))
        else:
            sc.step(st, cap, 1.4 * f, pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), lvl(c_r + (0, 0, 30), d1)),
                    hold=H(0.05), cam_to=CAM_RACK if detail else None)
            sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c_r + (0, 0, 30), d1)), hold=H(0.05))
            sc.step(st, cap, 0.5 * f, rb.line_to(lvl(c_r, d1)), hold=H(0.05))
            sc.step(st, cap, 0.4 * f, rb.grip_to(OPEN_RACK), hold=H(0.05))
            rb.release("crack")
            sc.step(st, cap, 0.7 * f, rb.line_to(lvl(c_r - d1 * bk, d1)), hold=H(0.05))
        # -------------------------------------------------- round 14: the die's bore, brushed and vacuumed
        if detail:
            cap = ("Before the next cup, the die: the pin goes down, and the arm takes the bore wand from its rest beside "
                   "the punch's, a 19.6 mm nylon brush on a hollow stem with its own vacuum line. Down F1 to 5 mm over "
                   "the pin, two strokes up through the catch ring, back to its rest: the fines the escaping air left "
                   "in the bore go up the wand." + (" At a change of run the bore and the punch are swabbed with IPA "
                                                     "as well (notes)." if first else "") if first or metal == "Cu"
                   else "The bore, brushed and vacuumed.")
        clean_die(st, cap, f, H, detail, still="clean" if first else None)
        park(st, f, H, cap=cap)

    def clean_die(st, cap, f, H, detail, still=None):
        """Round 14: the bore wand from its rest, down the die's bore (shuttle out, pin down), two strokes, back."""
        cl, vp = K.cl, K.vp
        cam_bore = cam_near(vp.die_top(), (-330.0, -560.0, 330.0), (40.0, 0.0, 30.0))
        L.note(3, "Press", "the bore: brushed and vacuumed")
        L.note(0, "Arm", "the bore wand: the die's bore")
        sc.step(st, cap, 0.7 * f, vp.to(e=0.0), hold=H(0.05), cam_to=cam_bore if detail else None)
        gw = cl.grasp_rest()
        gd = cl.grasp_die()
        lift = AP.WAND_POCKET + 20.0
        over = gd + (0, 0, VPm.BODY_TOP - VPm.CUP_BASE - AP.WAND_LOW + 20.0)    # the brush's foot 20 mm over the die
        dw = aim(gw, [(150, 0, AP.OPEN_FLANGE), (0, 0, AP.OPEN_FLANGE), (0, lift, AP.GRIP_FLANGE)], radial(gw),
                 only={"vp_wand", "vpress"})
        dd = aim(over, [(0, 0, AP.GRIP_FLANGE), (0, -(over[2] - gd[2]), AP.GRIP_FLANGE),
                        (0, -(over[2] - gd[2]) + AP.WAND_STROKE, AP.GRIP_FLANGE)], radial(over), only={"vp_wand"})
        sc.step(st, cap, 1.2 * f, both(pre(lvl(gw - dw * 150, dw), lvl(gw, dw), AP.OPEN_FLANGE),
                                       rb.grip_to(AP.OPEN_FLANGE)), hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gw, dw)), hold=H(0.05))
        sc.step(st, cap, 0.4 * f, rb.grip_to(AP.GRIP_FLANGE), hold=H(0.05))
        rb.grasp("vp_wand")
        cl.at = "held"
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gw + (0, 0, lift), dw)), hold=H(0.05))
        sc.step(st, cap, 1.2 * f, pre(lvl(over, dd), lvl(gd, dd)), hold=H(0.05))
        sc.step(st, cap, 0.9 * f, rb.line_to(lvl(gd, dd)), hold=H(0.05))
        if still:
            STILLS[still] = sc.n + int(round(0.25 * f * scene.FPS))
        for _ in range(2):
            sc.step(st, cap, 0.5 * f, rb.line_to(lvl(gd + (0, 0, AP.WAND_STROKE), dd)), hold=0.0)
            sc.step(st, cap, 0.5 * f, rb.line_to(lvl(gd, dd)), hold=0.0)
        sc.step(st, cap, 0.8 * f, rb.line_to(lvl(over, dd)), hold=2.0 if detail else 0.0)
        sc.step(st, cap, 1.2 * f, pre(lvl(gw + (0, 0, lift), dw), lvl(gw + (0, 0, 1), dw)), hold=H(0.05))
        sc.step(st, cap, 0.7 * f, rb.line_to(lvl(gw + (0, 0, 1), dw)), hold=H(0.05))
        sc.step(st, cap, 0.3 * f, rb.grip_to(AP.OPEN_FLANGE), hold=H(0.05))
        rb.release("vpress")
        cl.wand_rest()
        sc.step(st, cap, 0.6 * f, rb.line_to(lvl(gw - dw * 150, dw)), hold=H(0.05))
        sc.step(st, cap, 0.7 * f, vp.to(e=VPm.VP["eject"]), hold=H(0.05))
        L.note(3, "Press", "shuttle out, pin up: ready")

    pa, pc = PRUN["Al"], PRUN["Cu"]
    # ------------------------------------------------------------------ 2. the four Al cups' Si, the first in full
    layer1(0, fast=False)
    cap = (f"The same for the other three Al cups, shown faster: {pa['alloying_g']:.2f} g of Si each, dosed by weight "
           f"on the pan.")
    sc.step(f"2/{n}", cap, 0.6, None, hold=1.2, cam_to=CAM_WORK)
    for i in (1, 2, 3):
        with_caption(sc, cap, lambda i=i: layer1(i, fast=True), cut=True)
    # ------------------------------------------------------------------ 3. top-up, plug, press: the first in full
    layer2(0, fast=False)
    cap = (f"The other three Al cups the same way, faster: {pa['top_up_g']:.2f} g of AlSi10Mg each, weighed, plugged, "
           f"pressed at {AP.SET_T:.1f} t under vacuum and onto the MiR250. Four cups make the run's "
           f"{4 * pa['charged_cup_g']:.1f} g of Al-10Si.")
    sc.step(f"3/{n}", cap, 0.6, None, hold=1.4, cam_to=CAM_WORK)
    for i in (1, 2, 3):
        with_caption(sc, cap, lambda i=i: layer2(i, fast=True), cut=True)
    # ------------------------------------------------------------------ 4. the four Cu cups' Ni
    layer1(4, fast=False)
    cap = (f"Then the Cu-10Ni run, the other three Cu cups' Ni, faster: {pc['alloying_g']:.2f} g each, dosed by "
           f"weight. Only the cup and that powder's own funnel touch it, so no Al run powder reaches a Cu cup.")
    sc.step(f"4/{n}", cap, 0.5, None, hold=0.9, cam_to=CAM_WORK)
    for i in (5, 6, 7):
        with_caption(sc, cap, lambda i=i: layer1(i, fast=True), cut=True)
    # ------------------------------------------------------------------ 5. the Cu cups' top-up, plug, press
    layer2(4, fast=False)
    cap = (f"The other three Cu cups, faster: Cu to the plug line, weighed, plugged and pressed. A charged Cu cup is "
           f"{pc['charged_cup_g']:.0f} g. They go back on the rack for their own run.")
    sc.step(f"5/{n}", cap, 0.5, None, hold=0.9, cam_to=CAM_WORK)
    for i in (5, 6, 7):
        with_caption(sc, cap, lambda i=i: layer2(i, fast=True), cut=True)
    with_caption(sc, cap, lambda: park(f"5/{n}", 0.4, lambda x: 0.0))
    # ------------------------------------------------------------------ 6. tray B up; ready for the atomizer
    al_g = sum(read[i][1] - cup_g["Al"] + pa["cup_plus_plug_g"] for i in range(4))
    cu_g = sum(read[i][1] - cup_g["Cu"] + pc["cup_plus_plug_g"] for i in range(4, 8))
    cap = (f"Made up: four Al-10Si cups, {al_g:.1f} g together, on the MiR250 for the rePowder, and four 90/10 Cu-Ni "
           f"cups on the rack, {cu_g:.1f} g, for their own run (designed compositions, if every gram dissolves; "
           f"out/alloy_recipe_pressed.json). Tray B goes back into storage.")
    L.store("B", f"6/{n}", cap, cam=CAM_AMR)
    L.note(0, "Arm", "parked; next: the atomizer")
    sc.step(f"6/{n}", cap, 1.6, None, hold=2.4, still=True,
            # round 15: from the arm's side, over the Class D unit: from the back left (round 14) the left base
            # camera's post and case stood in front of the cups
            cam_to=cam_near((K.carrier_seat(1) + K.carrier_seat(2)) / 2, (780.0, -330.0, 520.0), (0.0, 0.0, 25.0)),
            labels=[("four charged 5N Al cups, for the rePowder", (K.carrier_seat(1) + K.carrier_seat(2)) / 2 + (0, 0, 90),
                     (0.30, 0.25))])
    print(f"highest forearm/wrist point {rb.max_z_world:.0f} mm; opening top {V.Z_OPEN_TOP:.0f} mm", flush=True)
    print(f"{sc.n} frames, {sc.n / scene.FPS:.1f} s", flush=True)
    out = sc.save()
    if not (scene.PREVIEW or os.environ.get("ARM_AUDIT")):
        cut_stills()
        jp = OUT / ("clean" if scene.HD else "") / f"{NAME}.json"
        try:
            j = json.loads(jp.read_text())
            j["reweighed_after_press"] = {f"cup{k + 1}": v for k, v in sorted(reweighed.items())}
            jp.write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
        except (OSError, ValueError):
            pass
    if auditor is not None:
        auditor.save()
    return out


def cut_stills():
    """out/alloy_charge_<name>.png: the frames STILLS names, cut from the MP4 (alloy_route.SHEET uses _press). A 1080p
    render (VIZ3D_HD=1) writes its MP4 to out/hd/ and its JSON to out/clean/ (scene.py): the stills come from there."""
    mp4 = OUT / ("hd" if scene.HD else "mp4") / f"{NAME}.mp4"
    jp = OUT / ("clean" if scene.HD else "") / f"{NAME}.json"
    for name, k in STILLS.items():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", f"select=eq(n\\,{int(k)})",
                        "-vframes", "1", str(OUT / f"{NAME}_{name}.png")], check=False)
    jp.write_text(json.dumps(dict(json.loads(jp.read_text()), stills=STILLS), indent=1, ensure_ascii=False) + "\n")


def with_caption(sc, cap, fn, cut=False):
    """Run fn() with every sub-step that has no caption of its own given `cap`. cut=True (the time-lapse): a sub-step
    shorter than FAST_CUT with no hold happens between two frames (its update run to the end at once), so a cup's
    approach, grip and retreat cost no frames and the joint moves, the dose and the press stroke carry the cut."""
    orig = sc.step

    def step(label, caption, seconds, update=None, hold=1.2, cam_to=None, labels=(), **kw):
        if cut and seconds < FAST_CUT and hold <= 0 and not labels:
            if update is not None:
                update(1.0)
            if cam_to is not None:
                sc.cam = list(cam_to)
            return None
        return orig(label, caption if caption is not None else cap, seconds, update, hold=hold, cam_to=cam_to,
                    labels=labels, **kw)
    sc.step = step
    try:
        fn()
    finally:
        sc.step = orig


def tray_xyz(L: A.Lab, xyz) -> np.ndarray:
    return (L.sc.world("tray_B") @ np.r_[np.asarray(xyz, float), 1.0])[:3]


if __name__ == "__main__":
    movie()
