"""PR 318's chapter 1 (alloy_charge.movie), at the charge station inside the enclosure (lpbfvid.chargestation).

    cf = chargeflow.ChargeFlow(sc, cs, arm, step)    # arm 1 at places.CHARGE_STOP, cs = chargestation.Station
    for i in range(4): cf.layer1(i, fast=i > 0)      # each 5N Al cup gets its Si, dosed by weight on the doser's pan
    for i in range(4): cf.layer2(i, fast=i > 0)      # the AlSi10Mg top-up, the plug, the vacuum press, weighed again,
                                                     # and onto the carrier on arm 1's cabinet

Everything here is PR 318's chapter 1, move for move, with its approach finders (lpbfvid.approach) and its grips: the
cups held level from the side, the plugs from above; the doser's shuttle carries each cup in through the draft
shield's door onto the nest on the dose post, the auger doses it there by weight, one reverse turn, and the shuttle
brings it out; the plug is set in the cup's mouth at the rack, 8 mm proud; the cup goes onto the press's ejector pin,
the punch from its brush-cup rest into the die, the shuttle in, the guard down, the die pumped below 1 mbar through
the plug's vent, the plug driven to flush, vented with argon, the punch back through its brush cup (in and out twice),
the cup ejected; weighed again on the doser; onto the carrier; the die's bore brushed and vacuumed with the wand.

What differs: no captions or gauge readouts (text-free), and the station is turned round the room as lpbfvid.places
puts it, so the cameras are placed from the station's own parts. The dose is drawn as a mesh (chargestation.stream).
"""
from __future__ import annotations

import math

import numpy as np

from . import approach
from .approach import lvl, dwn
from .base import T

import alloy_press as AP          # noqa: E402  (PR 318)
import animate as A               # noqa: E402
import carousel as CA             # noqa: E402
import charge as C                # noqa: E402
import props as P                 # noqa: E402
import robot as RB                # noqa: E402
import vacuum_press as VPm        # noqa: E402

CUP_GRASP = 45.0                  # alloy_charge's
TOP_G = C.SLUG_L - 11.0           # the TCP of a top-down grip of the cup's upper wall, above its base (the pads on its top
TOP_UP = 100.0                    # 22 mm, the plug's end inside them); how far above that the grip's moves start
FINE_DEG = 0.3                    # the joint moves' second check (_joint_fine), and with something in the hand: the
FINE_DEG_HELD = 0.1               # bore wand grazed the press's shuttle by 0.3 mm between two 0.3 deg samples
PLUG_GRASP = 23.5
GRIP_CUP, GRIP_PLUG = 0.80, 0.87
OPEN_CUP, OPEN_RACK, OPEN_PLUG = 0.66, 0.75, 0.60
F_DETAIL, F_FAST = 0.75, 0.12     # PR 318: 0.55 and 0.10 with captions to read; a little slower with none
both = RB.both


def cam_near(p, off, look=(0.0, 0.0, 0.0)):
    p = np.asarray(p, float)
    return [tuple(p + np.asarray(off, float)), tuple(p + np.asarray(look, float)), (0.0, 0.0, 1.0)]


class ChargeFlow:
    def __init__(self, sc, cs, arm, step):
        self.sc, self.cs, self.arm, self.rb, self.step = sc, cs, arm, arm.rb, step
        self.car, self.vp, self.cl = cs.car, cs.vp, cs.cl
        self.ap = approach.Approach(sc, arm.rb)
        self.rack_dir, self.rack_bk = {}, {}
        self.made = 0
        self._joint0 = self.rb.joint_to
        self.rb.joint_to = self._joint_fine

    def finish(self):
        """The arm's own joint_to back (the furnace and the container were audited with it)."""
        self.rb.joint_to = self._joint0

    def _joint_fine(self, q1=None, Tw=None, check=True):
        """rb.joint_to, its path checked again at FINE_DEG (FINE_DEG_HELD with something in the hand) and, if it
        grazes anything there, planned again with the planner's own steps that fine. PR 318's planner checks each segment at 1.5 deg of the joint that moves most,
        which near full reach is 30 mm or more at the fingertips: the audit (every frame) caught a fingertip 6 mm into
        the rePowder's chamber, and the bore wand 0.3 mm into the press's shuttle, between two of its samples."""
        import collide
        rb = self.rb
        go = self._joint0(q1=q1, Tw=Tw, check=check)
        if not check:
            return go
        path = next((c.cell_contents for c in (go.__closure__ or ()) if isinstance(c.cell_contents, list)), None)
        if path is None or self._path_clear(path):
            return go
        old = collide.STEP_RAD
        collide.STEP_RAD = math.radians(self._fine_deg())
        try:
            go = self._joint0(q1=path[-1], check=True)
        finally:
            collide.STEP_RAD = old
        path = next((c.cell_contents for c in (go.__closure__ or ()) if isinstance(c.cell_contents, list)), None)
        ok = path is not None and self._path_clear(path)
        print(f"note: joint move at frame {self.sc.n} planned again at {self._fine_deg()} deg: "
              f"{'clear' if ok else 'still grazes something'}", flush=True)
        return go

    def _fine_deg(self):
        return FINE_DEG if self.rb.held is None else FINE_DEG_HELD

    def _path_clear(self, path):
        rb = self.rb
        chk = rb.checker()
        W = chk.snapshot()
        step = math.radians(self._fine_deg())
        for a, b in zip(path[:-1], path[1:]):
            a, b = np.asarray(a, float), np.asarray(b, float)
            n = max(1, int(math.ceil(np.abs(b - a).max() / step)))
            for j in range(1, n + 1):
                if chk.collisions(a + (b - a) * (j / n), rb.close, W, set(), first=True):
                    return False
        return True

    # ------------------------------------------------------------------------------------------ cameras (world)
    def rig_w(self, p):
        return (self.sc.world(self.cs.rig) @ np.r_[np.asarray(p, float), 1.0])[:3]

    def cam_rig(self, eye_local, at_local):
        """A camera given in the doser's own frame (its port on -y), so it turns with the station."""
        return [tuple(self.rig_w(eye_local)), tuple(self.rig_w(at_local)), (0.0, 0.0, 1.0)]

    def cam_close(self):          # the nest, through the shield, from the port's side
        n = CA.vessel_at("cup", 0.0, 1.0)
        return self.cam_rig(n + (-260.0, -430.0, 170.0), n + (0.0, 0.0, 60.0))

    def cam_dose(self):           # the dose falling into the cut-open cup
        n = CA.vessel_at("cup", 0.0, 1.0)
        return self.cam_rig(n + (-150.0, -260.0, 100.0), n + (0.0, 0.0, 70.0))

    def cam_wide_dose(self):      # the doser and the arm in front of it
        n = CA.vessel_at("cup", 0.0, 1.0)
        return self.cam_rig(n + (-900.0, -1500.0, 750.0), n + (0.0, -350.0, 150.0))

    def cam_rack(self):
        p = self.cs.rack_cup(1)
        return cam_near(p, (-380.0, -900.0, 650.0), (120.0, 0.0, 40.0))

    def cam_press(self):
        return cam_near(self.vp.die_top(), (-430.0, -760.0, 420.0), (60.0, 0.0, 40.0))

    def cam_cut(self):
        in_c = self.vp.world("vpress", (VPm.AXX, VPm.AXY, VPm.Z_PISTON + VPm.CUP_BASE + 52.0))
        return cam_near(in_c, (110.0, -300.0, 70.0), (0.0, 0.0, 0.0))

    def cam_press_in(self):
        in_c = self.vp.world("vpress", (VPm.AXX, VPm.AXY, VPm.Z_PISTON + VPm.CUP_BASE + 52.0))
        return cam_near(in_c, (420.0, -880.0, 380.0), (0.0, 40.0, 40.0))

    def cam_carrier(self):
        p = self.cs.carrier_seat(self.arm, 1)
        return cam_near(p, (-700.0, -900.0, 700.0), (0.0, 120.0, 0.0))

    # ------------------------------------------------------------------------------------------ helpers
    def park(self, f, H, cam=None, fov=None):
        self.step(1.1 * f, self.rb.joint_to(q1=np.radians(A.PARK_DEG)), hold=H(0.05), cam=cam, fov=fov)

    def rack_aim(self, i):
        """alloy_charge.rack_aim: the level direction to rack cup i, and how far back the approach starts."""
        if i not in self.rack_dir:
            ap, cs = self.ap, self.cs
            p0 = cs.rack_cup(i) + (0, 0, CUP_GRASP)
            only = {f"cup{i}", f"plug{i}", "crack"}
            for bk in (150, 110, 80):
                d = ap.aim(p0, [(bk, 30, OPEN_RACK), (0, 0, OPEN_RACK), (0, 30, GRIP_CUP), (bk, 0, OPEN_RACK)],
                           ap.radial(p0), step=5, only=only, fallback=False,
                           lines=[((bk, 30), (0, 0), OPEN_RACK, ()),
                                  ((bk, 30), (0, 30), GRIP_CUP, (f"cup{i}", f"plug{i}"))])
                if d is not None:
                    break
            else:
                bk = 150
                print(f"note: rack cup {i + 1}: no approach with clear lines; poses only", flush=True)
                d = ap.aim(p0, [(bk, 30, OPEN_RACK), (0, 0, OPEN_RACK), (0, 30, GRIP_CUP), (bk, 0, OPEN_RACK)],
                           ap.radial(p0), step=5, only=only)
            self.rack_dir[i], self.rack_bk[i] = d, bk
        return self.rack_dir[i]

    def hand_aim(self):
        if "hand" not in self.rack_dir:
            ap, cs = self.ap, self.cs
            p0 = cs.hand_cup() + (0, 0, CUP_GRASP)
            self.rack_dir["hand"] = ap.aim(
                p0, [(150, 6, GRIP_CUP), (0, 6, GRIP_CUP), (0, 0, OPEN_CUP), (150, 0, OPEN_CUP)], tuple(cs.port_dir()[:2]),
                step=5, only={self.car.fork_group, *(f"cup{j}" for j in range(4))},
                lines=[((150, 6), (0, 6), GRIP_CUP, ()), ((0, 0), (150, 0), OPEN_CUP, ())])
        return self.rack_dir["hand"]

    # ------------------------------------------------------------------------------------------ the doser
    def shuttle_in(self, i, f, H, cam=None):
        car, step = self.car, self.step
        step(0.5 * f, car.to(shield_door=1.0), hold=H(0.05), cam=cam)
        step(1.6 * f, car.to(shuttle=0.0), hold=H(0.05))
        step(0.4 * f, car.to(fork=A.SET_U))
        car.reparent(f"cup{i}", self.cs.rig)
        step(0.3 * f, car.to(fork=1.0), hold=H(0.05))
        step(1.3 * f, car.to(shuttle=1.0), hold=H(0.05))
        step(0.5 * f, car.to(shield_door=0.0, fork=0.0), hold=H(0.05))

    def shuttle_out(self, i, f, H):
        car, step = self.car, self.step
        step(0.5 * f, car.to(shield_door=1.0, fork=1.0), hold=H(0.05))
        step(1.3 * f, car.to(shuttle=0.0), hold=H(0.05))
        step(0.3 * f, car.to(fork=A.SET_U))
        car.reparent(f"cup{i}", car.fork_group)
        step(0.4 * f, car.to(fork=0.0), hold=H(0.05))
        step(1.5 * f, car.to(shuttle=1.0), hold=H(0.05))
        step(0.5 * f, car.to(shield_door=0.0), hold=H(0.05))

    def dock(self, m, f, H, cam=None, fov=None):
        car, step = self.car, self.step
        if car.state["shift"] != car.index_to(m):
            step(2.2 * f, car.to(shift=car.index_to(m)), hold=H(0.1), cam=cam, fov=fov)
            cam = None
        step(1.2 * f, car.to(ext=CA.DOCK_EXT, magnet_on=True), hold=H(0.1), cam=cam, fov=fov)
        step(1.3 * f, car.to(tilt=CA.TILT), hold=H(0.05))

    def undock(self, f, H):
        car, step = self.car, self.step
        step(1.0 * f, car.to(tilt=0.0), hold=H(0.05))
        step(0.9 * f, car.to(ext=0.0, magnet_on=False), hold=H(0.1))

    def dose(self, i, layer, f, H, detail):
        """alloy_charge.dose: dock, the cup in, dose by quarter turns to the layer's column, one turn back, settle,
        out, park the module."""
        cs, car, step = self.cs, self.car, self.step
        from .chargestation import MODULE, POWDER, TOPUP, H_SI, H_SET
        m = MODULE[POWDER if layer == 0 else TOPUP]
        h_from = 0.0 if layer == 0 else H_SI
        h_to = H_SI if layer == 0 else H_SET
        self.dock(m, f, H, cam=self.cam_wide_dose() if detail else None, fov=38.0)
        self.shuttle_in(i, f, H, cam=self.cam_close() if detail else None)
        if detail:
            cs.cut(i, True)
            step(0.6, None, hold=0.8, cam=self.cam_dose(), fov=36.0)
        spin0 = car.state["spin"]
        stt = car.to(spin=spin0 + 2 * math.pi * 2.0)
        col = cs.stream_color(layer)

        def run(u):
            stt(u)
            on = min(1.0, max(0.0, (u - 0.04) / 0.06)) if u < 0.95 else 0.0
            cs.stream(i, u * 6.0, on, color=col)
            k = min(1.0, max(0.0, (u - 0.12) / 0.83))
            if layer == 0:
                cs.point[i] = k > 0.02
                cs.powder_h[i] = h_to * max(0.0, (k - 0.08) / 0.92)
                cs.powder_h2[i] = cs.powder_h[i]
            else:
                cs.powder_h2[i] = h_from + (h_to - h_from) * k
            cs.apply()
        step(3.4 * f, run, hold=1.2 if detail else 0.0)
        cs.stream(None)
        if layer == 0:
            cs.powder_h[i] = h_to
            cs.point[i] = True
        cs.powder_h2[i] = h_to
        cs.apply()
        step(0.7 * f, car.to(spin=spin0 + 2 * math.pi), hold=H(0.05))
        cs.cut(i, False)
        step(1.4 * f, None, hold=1.0 if detail else 0.0, cam=self.cam_close() if detail else None, fov=36.0)   # weigh
        self.shuttle_out(i, f, H)
        self.undock(f, H)

    def reweigh(self, i, f, H, detail):
        """Round 14: the pressed cup back on the nest, read, out (the module docks and tilts only to clear the post)."""
        car, step = self.car, self.step
        step(1.2 * f, car.to(ext=CA.DOCK_EXT, magnet_on=True), hold=H(0.1),
             cam=self.cam_wide_dose() if detail else None, fov=38.0)
        step(1.3 * f, car.to(tilt=CA.TILT), hold=H(0.05))
        self.shuttle_in(i, f, H, cam=self.cam_close() if detail else None)
        step(1.4 * f, None, hold=1.0 if detail else 0.0)
        self.shuttle_out(i, f, H)
        self.undock(f, H)

    # ------------------------------------------------------------------------------------------ the arm's moves
    def rack_to_fork(self, i, f, H, detail):
        rb, step, ap, cs = self.rb, self.step, self.ap, self.cs
        p0 = cs.rack_cup(i) + (0, 0, CUP_GRASP)
        d0 = self.rack_aim(i)
        bk = self.rack_bk[i]
        cup, plug = f"cup{i}", f"plug{i}"
        go = self.chain_pre(lvl(p0 - d0 * bk + (0, 0, 30), d0), [
            (lvl(p0, d0), OPEN_RACK, {cup, plug, "crack"}, None),
            (lvl(p0 + (0, 0, 30), d0), GRIP_CUP, {cup, plug, "crack"}, ("grasp", cup)),
            (lvl(p0 - d0 * bk + (0, 0, 30), d0), GRIP_CUP, set(), None)], OPEN_RACK)
        if go is None:
            print(f"note: rack cup {i}: no branch with the way in and out clear", flush=True)
            go = ap.pre(lvl(p0 - d0 * bk + (0, 0, 30), d0), lvl(p0, d0), OPEN_RACK)
        step(1.6 * f, both(go, rb.grip_to(OPEN_RACK)), hold=H(0.05), cam=self.cam_rack() if detail else None, fov=40.0)
        step(0.8 * f, rb.line_to(lvl(p0, d0)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        step(0.6 * f, rb.line_to(lvl(p0 + (0, 0, 30), d0)))
        step(0.8 * f, rb.line_to(lvl(p0 - d0 * bk + (0, 0, 30), d0)), hold=H(0.05))
        self.to_fork(f, H, detail)

    def to_fork(self, f, H, detail=False):
        rb, step, ap, cs = self.rb, self.step, self.ap, self.cs
        ph = cs.hand_cup() + (0, 0, CUP_GRASP)
        dh = self.hand_aim()
        step(1.4 * f, ap.pre(lvl(ph - dh * 150 + (0, 0, 6), dh), lvl(ph + (0, 0, 6), dh)), hold=H(0.05),
             cam=self.cam_wide_dose() if detail else None, fov=38.0)
        step(1.0 * f, rb.line_to(lvl(ph + (0, 0, 6), dh)), hold=H(0.05))
        step(0.3 * f, rb.line_to(lvl(ph, dh)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(OPEN_CUP), hold=H(0.05))
        rb.release(self.car.fork_group)
        step(0.8 * f, rb.line_to(lvl(ph - dh * 150, dh)), hold=H(0.05))

    def from_fork(self, i, f, H, detail):
        rb, step, ap, cs = self.rb, self.step, self.ap, self.cs
        ph = cs.hand_cup() + (0, 0, CUP_GRASP)
        dh = self.hand_aim()
        step(1.3 * f, both(ap.pre(lvl(ph - dh * 150, dh), lvl(ph, dh), OPEN_CUP), rb.grip_to(OPEN_CUP)), hold=H(0.05))
        step(0.8 * f, rb.line_to(lvl(ph, dh)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        step(0.3 * f, rb.line_to(lvl(ph + (0, 0, 6), dh)))
        step(0.8 * f, rb.line_to(lvl(ph - dh * 150 + (0, 0, 6), dh)), hold=H(0.05))

    def fork_to_rack(self, i, f, H, detail):
        rb, step, ap, cs = self.rb, self.step, self.ap, self.cs
        d1 = self.rack_aim(i)
        bk = self.rack_bk[i]
        c_r = cs.rack_cup(i) + (0, 0, CUP_GRASP)
        self.from_fork(i, f, H, detail)
        cup, plug = f"cup{i}", f"plug{i}"
        go = self.chain_pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), [
            (lvl(c_r + (0, 0, 30), d1), GRIP_CUP, set(), None),
            (lvl(c_r, d1), GRIP_CUP, {"crack"}, None),
            (lvl(c_r + (0, 0, 30), d1), OPEN_RACK, {cup, plug, "crack"}, ("release", None)),
            (lvl(c_r - d1 * bk + (0, 0, 30), d1), OPEN_RACK, set(), None)], GRIP_CUP)
        if go is None:
            print(f"note: rack cup {i}: no branch with the way in and out clear", flush=True)
            go = ap.pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), lvl(c_r + (0, 0, 30), d1))
        step(1.3 * f, go, hold=H(0.05), cam=self.cam_rack() if detail else None, fov=40.0)
        step(0.7 * f, rb.line_to(lvl(c_r + (0, 0, 30), d1)), hold=H(0.05))
        step(0.5 * f, rb.line_to(lvl(c_r, d1)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(OPEN_RACK), hold=H(0.05))
        rb.release("crack")
        # out the way it came in, 30 mm up (PR 318 backs out level at the grasp's height: from the far end of this rack
        # that leaves the forearm in the rePowder's HMI)
        step(0.3 * f, rb.line_to(lvl(c_r + (0, 0, 30), d1)), hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(c_r - d1 * bk + (0, 0, 30), d1)), hold=H(0.05))

    # ------------------------------------------------------------------------------------------ the layers
    def layer1(self, i, fast):
        detail = not fast
        f = F_FAST if fast else F_DETAIL
        H = (lambda x: x) if detail else (lambda x: 0.0)
        self.rack_to_fork(i, f, H, detail)
        self.park(f, H)
        self.dose(i, 0, f, H, detail)
        self.fork_to_rack(i, f, H, detail)

    def layer2(self, i, fast):
        detail = not fast
        f = F_FAST if fast else F_DETAIL
        H = (lambda x: x) if detail else (lambda x: 0.0)
        rb, step, ap, cs, vp = self.rb, self.step, self.ap, self.cs, self.vp
        self.rack_to_fork(i, f, H, detail)
        self.park(f, H)
        self.dose(i, 1, f, H, detail)
        self.fork_to_rack(i, f, H, detail)
        # ---- the plug, at the rack, 8 mm proud on its lead-in
        d1 = self.rack_aim(i)
        c_r = cs.rack_cup(i) + (0, 0, CUP_GRASP)
        g0 = cs.rack_plug(i) + (0, 0, PLUG_GRASP)
        # the fingers open first, then the joint move: the move is planned and checked (_joint_fine) with the fingers as
        # they are, and opening them during it put the right one 0.3 mm into the rePowder's cabinet and its right side
        # door once PR 318's measured model (e80a925) brought the cabinet's front 17 mm forward (frames 3043-3047)
        step(0.2 * f, rb.grip_to(OPEN_PLUG))
        step(1.2 * f, ap.pre(dwn(g0 + (0, 0, 120)), dwn(g0), OPEN_PLUG), hold=H(0.05),
             cam=self.cam_rack() if detail else None, fov=36.0)
        step(0.7 * f, rb.line_to(dwn(g0)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(GRIP_PLUG), hold=H(0.05))
        rb.grasp(f"plug{i}")
        step(0.6 * f, rb.line_to(dwn(g0 + (0, 0, 120))), hold=H(0.05))
        lead = C.PLUG_LEADIN_L * 0.98
        top = cs.rack_cup(i) + (0, 0, C.SLUG_L)
        g1 = top + (0, 0, PLUG_GRASP - lead)
        step(1.1 * f, ap.pre(dwn(g1 + (0, 0, 110)), dwn(g1 + (0, 0, 3))), hold=H(0.05))
        step(0.8 * f, rb.line_to(dwn(g1 + (0, 0, 3))), hold=H(0.05))
        step(0.3 * f, rb.line_to(dwn(g1)), hold=H(0.05))
        step(0.3 * f, rb.grip_to(OPEN_PLUG), hold=H(0.05))
        rb.release(f"cup{i}")
        # back up the line it came down (checked clear by pre() above); 30 mm higher put the upper arm in the press table
        step(0.6 * f, rb.line_to(dwn(g1 + (0, 0, 105))), hold=H(0.05))
        # ---- the cup onto the press's raised ejector pin; the pin lowers it into F1
        bk = self.rack_bk[i]
        go = self.chain_pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), [
            (lvl(c_r, d1), OPEN_RACK, {f"cup{i}", f"plug{i}", "crack"}, None),
            (lvl(c_r + (0, 0, 30), d1), GRIP_CUP, {f"cup{i}", f"plug{i}", "crack"}, ("grasp", f"cup{i}")),
            (lvl(c_r - d1 * bk + (0, 0, 30), d1), GRIP_CUP, set(), None)], OPEN_RACK)
        if go is None:
            print(f"note: rack cup {i}: no branch with the way in and out clear", flush=True)
            go = ap.pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), lvl(c_r, d1), OPEN_RACK)
        step(1.2 * f, both(go, rb.grip_to(OPEN_RACK)), hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(c_r, d1)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        step(0.6 * f, rb.line_to(lvl(c_r + (0, 0, 30), d1)))
        step(0.7 * f, rb.line_to(lvl(c_r - d1 * bk + (0, 0, 30), d1)), hold=H(0.05))
        q_up = vp.cup_seat() + (0, 0, CUP_GRASP)
        dq = ap.aim(q_up, [(170, 50), (0, 50), (0, 1), (170, 0)], ap.radial(q_up))
        self.dq = dq
        step(1.5 * f, ap.pre(lvl(q_up - dq * 170 + (0, 0, 50), dq), lvl(q_up + (0, 0, 50), dq)), hold=H(0.05),
             cam=self.cam_press() if detail else None, fov=38.0)
        step(0.8 * f, rb.line_to(lvl(q_up + (0, 0, 50), dq)), hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(q_up, dq)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(OPEN_CUP), hold=H(0.05))
        rb.release("vp_pin")
        step(0.7 * f, rb.line_to(lvl(q_up - dq * 170, dq)), hold=H(0.05))
        step(0.9 * f, vp.to(e=0.0), hold=H(0.05))
        # ---- the punch, from its brush-cup rest into the die, on the plug
        gp = vp.punch_grasp_rest()
        gd = vp.punch_grasp_die()
        dp = ap.aim(gp, [(150, 0), (0, 0), (0, AP.REST_POCKET + 20)], ap.radial(gp))
        dd = ap.aim(gd, [(0, 32), (0, 2), (0, 0), (160, 0)], ap.radial(gd))
        step(1.3 * f, both(ap.pre(lvl(gp - dp * 150, dp), lvl(gp, dp), AP.OPEN_FLANGE), rb.grip_to(AP.OPEN_FLANGE)),
             hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(gp, dp)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(AP.GRIP_FLANGE), hold=H(0.05))
        rb.grasp("vp_punch")
        vp.punch_at = "held"
        step(0.6 * f, rb.line_to(lvl(gp + (0, 0, AP.REST_POCKET + 20), dp)), hold=H(0.05))
        step(1.1 * f, ap.pre(lvl(gd + (0, 0, 32), dd), lvl(gd + (0, 0, 2), dd)), hold=H(0.05))
        step(0.8 * f, rb.line_to(lvl(gd + (0, 0, 2), dd)), hold=H(0.05))
        step(0.3 * f, rb.line_to(lvl(gd, dd)), hold=H(0.05))
        step(0.3 * f, rb.grip_to(AP.OPEN_FLANGE), hold=H(0.05))
        rb.release("vp_shuttle")
        vp.punch_into_die()
        step(0.7 * f, rb.line_to(lvl(gd - dd * 160, dd)), hold=H(0.05))
        self.park(f, H)
        # ---- the press cycle, under vacuum
        step(1.2 * f, vp.to(y=VPm.AXY), hold=H(0.05), cam=self.cam_press_in() if detail else None, fov=36.0)
        step(1.0 * f, vp.to(guard=0.0), hold=H(0.05))
        if detail:
            cs.cut(i, True, die=True)
        plug_local = self.sc.gmat[f"plug{i}"].copy()
        plug_z0 = float(plug_local[2, 3])
        sc = self.sc

        def pump(u):
            vp.st["mbar"] = 1013.0 * (0.8 / 1013.0) ** u
            vp.apply()
            on = 0.02 < u < 0.9 and detail
            sc.alpha["vpress/air"] = 1.0 if on else 0.0
            if on:
                vp.air(f"cup{i}", u * 3.0, plug_z0)
        step(3.0 * f, pump, hold=H(0.2), cam=self.cam_cut() if detail else None, fov=30.0)
        sc.alpha["vpress/air"] = 0.0
        from .chargestation import H_SET
        h_set = H_SET

        def press(u):
            r = (VPm.GAP + VPm.TRAVEL) * u
            x = max(0.0, r - VPm.GAP)
            vp.st["ram"], vp.st["x"] = r, x
            vp.st["load"] = AP.SET_T * (0.0 if r <= VPm.GAP else min(1.0, 0.25 * (x / VPm.TRAVEL) + 0.75 *
                                                                     (x / VPm.TRAVEL) ** 3))
            sc.gmat[f"plug{i}"] = T((0, 0, -x)) @ plug_local
            cs.squeeze[i] = (h_set - x) / h_set
            cs.apply()
        step(3.0 * f, press, hold=H(0.05))
        step(0.8 * f, None, hold=0.6 if detail else 0.0)
        step(1.0 * f, vp.to(load=0.0, ram=0.0), hold=H(0.05))
        step(1.2 * f, vp.to(mbar=1013.0), hold=H(0.05))
        cs.cut(i, False, die=False)
        step(1.0 * f, vp.to(guard=1.0), hold=H(0.05), cam=self.cam_press() if detail else None, fov=38.0)
        step(1.2 * f, vp.to(y=VPm.Y_OUT), hold=H(0.05))
        # ---- the punch back through its brush cup to its rest; the pin pushes the cup up into the catch ring
        gd2 = vp.punch_grasp_die() - (0, 0, VPm.TRAVEL)
        step(1.2 * f, both(ap.pre(lvl(gd2 - dd * 160, dd), lvl(gd2, dd), AP.OPEN_FLANGE), rb.grip_to(AP.OPEN_FLANGE)),
             hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(gd2, dd)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(AP.GRIP_FLANGE), hold=H(0.05))
        rb.grasp("vp_punch")
        vp.punch_at = "held"
        step(0.7 * f, rb.line_to(lvl(gd2 + (0, 0, 40), dd)), hold=H(0.05))
        step(1.1 * f, ap.pre(lvl(gp + (0, 0, AP.REST_POCKET + 20), dp), lvl(gp + (0, 0, 1), dp)), hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(gp + (0, 0, 1), dp)), hold=H(0.05))
        for _ in range(2):
            step(0.4 * f, rb.line_to(lvl(gp + (0, 0, 16), dp)))
            step(0.4 * f, rb.line_to(lvl(gp + (0, 0, 1), dp)))
        step(0.3 * f, rb.grip_to(AP.OPEN_FLANGE), hold=H(0.05))
        rb.release("vpress")
        vp.punch_rest()
        vp.st["x"] = 0.0
        step(0.6 * f, rb.line_to(lvl(gp - dp * 150, dp)), hold=H(0.05))
        step(0.8 * f, vp.to(e=VPm.VP["eject"]), hold=H(0.05))
        self.made += 1
        # ---- weighed again on the doser
        q = cs.press_seat() + (0, 0, CUP_GRASP)
        step(1.2 * f, both(ap.pre(lvl(q - dq * 170, dq), lvl(q, dq), OPEN_CUP), rb.grip_to(OPEN_CUP)), hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(q, dq)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(f"cup{i}")
        step(0.6 * f, rb.line_to(lvl(q + (0, 0, 40), dq)))
        step(0.7 * f, rb.line_to(lvl(q - dq * 170 + (0, 0, 40), dq)), hold=H(0.05))
        self.to_fork(f, H, detail)
        self.park(f, H)
        self.reweigh(i, f, H, detail)
        # ---- onto the carrier on arm 1's cabinet
        self.from_fork_top(i, f, H, detail)
        self.to_carrier_top(i, i, f, H, detail)
        # ---- the die's bore, brushed and vacuumed
        self.clean_die(f, H, detail)
        self.park(f, H)

    def _track(self, q, T0, T1, n=16):
        """The joint path along the straight tool line T0 -> T1 from q (at T0), or None where the arm would flip."""
        import ur_arm
        from scipy.spatial.transform import Rotation, Slerp
        inv = np.linalg.inv(self.sc.world(self.rb.root))
        sl = Slerp([0.0, 1.0], Rotation.from_matrix(np.stack([T0[:3, :3], T1[:3, :3]])))
        path = []
        for s_ in np.linspace(0.0, 1.0, n + 1)[1:]:
            M = np.eye(4)
            M[:3, :3] = sl([s_]).as_matrix()[0]
            M[:3, 3] = T0[:3, 3] + (T1[:3, 3] - T0[:3, 3]) * s_
            qn = ur_arm.ik(self.rb.model, inv @ M, q)
            if np.abs(qn - q).max() > np.radians(25):
                return None
            path.append(qn)
            q = qn
        return path

    def chain_pre(self, T_pre, legs, close0):
        """A joint move to T_pre in an IK branch from which every leg after it is clear in that same branch, or None.
        ap.pre() checks only the first line on; the line_to()s after it follow whatever branch that leaves the arm in,
        and from the rack's far end some branches put the forearm or upper arm in the rePowder's HMI on the way down
        or back. legs: (T_end, close, allow, event): a straight tool line to T_end with the fingers at `close`; the
        gripper or held part may touch the groups in `allow` (where it does at the leg's ends) at the leg's first two
        and last two samples; event None, ("grasp", group) or ("release", None) takes effect (as a what-if) before
        the leg starts. Nearest branch to the arm's present pose first."""
        import collide
        rb, sc = self.rb, self.sc
        chk = rb.checker()
        inv = np.linalg.inv(sc.world(rb.root))
        cands = collide.ik_all(rb.model, inv @ T_pre, rb.q)
        cands.sort(key=lambda q: float(np.abs((np.asarray(q) - rb.q + np.pi) % (2 * np.pi) - np.pi).sum()))
        for q0 in cands:
            if chk.collisions(q0, close0, chk.snapshot(), set(), first=True):
                continue
            held0 = rb.held
            saved = {}
            q, T_prev, ok = q0, T_pre, True
            try:
                for T_end, close, allow, event in legs:
                    if event is not None and event[0] == "grasp":
                        g = event[1]
                        saved.setdefault(g, (sc.parent.get(g), sc.gmat[g].copy()))
                        Wg = sc.world(g)
                        sc.parent.pop(g, None)
                        sc.gmat[g] = Wg
                        rb.held = (g, np.linalg.inv(rb.tcp_world(q)) @ Wg)
                    elif event is not None and event[0] == "release":
                        g, off = rb.held
                        saved.setdefault(g, (sc.parent.get(g), sc.gmat[g].copy()))
                        sc.gmat[g] = rb.tcp_world(q) @ off
                        rb.held = None
                    path = self._track(q, T_prev, T_end, n=12)
                    if path is None:
                        ok = False
                        break
                    W = chk.snapshot()
                    pts = [q] + path
                    for j, x in enumerate(pts):
                        end = j < 2 or j >= len(pts) - 2
                        al = (chk.touching(x, close, W) & set(allow)) if end else set()
                        if chk.collisions(x, close, W, al, first=True):
                            ok = False
                            break
                    if not ok:
                        break
                    q, T_prev = path[-1], T_end
            finally:
                rb.held = held0
                for g, (par, gm) in saved.items():
                    if par is None:
                        sc.parent.pop(g, None)
                    else:
                        sc.parent[g] = par
                    sc.gmat[g] = gm
                chk.snapshot()
            if ok:
                return rb.joint_to(q1=q0)
        return None

    def _tdown(self, p, s):
        """The tool pointing straight down at p, turned s degrees about the vertical (props.tcp_frame)."""
        return P.tcp_frame(tuple(float(v) for v in p), (0.0, 0.0, -1.0), float(s))

    def top_plans(self, g, cup, plug, fixture, place, n_max=6):
        """Top-down grips of a cup's upper wall, the TCP at g (TOP_G above the cup's base): [(spin, q0)], q0 the IK
        branch TOP_UP above g from which the whole sequence is clear in that one branch: the line down, the fingers
        closing on the cup (place=False, the cup standing in `fixture`) or opening off it (place=True, the cup in the
        hand going into `fixture`), and the line back up, the cup in the hand where it is held. Nearest the arm's
        present pose first. The level grip PR 318 set the cups into the carrier with can't do it here: the carrier is
        on the cabinet top beside the arm's own base, between camera L and the tong's holder, and only one direction
        into one of its middle two pockets was clear (the furnace's tong reaches all four from above)."""
        import collide
        rb, sc = self.rb, self.sc
        chk = rb.checker()
        inv = np.linalg.inv(sc.world(rb.root))
        out = []

        def hit(path, close, W, allow=()):
            return any(chk.collisions(q, close, W, set(allow), first=True) for q in path)
        for s in range(0, 360, 15):
            T_up, T_at = self._tdown(g + (0, 0, TOP_UP), s), self._tdown(g, s)
            for q0 in collide.ik_all(rb.model, inv @ T_up, rb.q):
                p_dn = self._track(q0, T_up, T_at, n=10)
                if p_dn is None:
                    continue
                p_up = self._track(p_dn[-1], T_at, T_up, n=10)
                if p_up is None:
                    continue
                W = chk.snapshot()
                if not place:
                    if hit([q0], OPEN_CUP, W):
                        continue
                    al = chk.touching(p_dn[-1], OPEN_CUP, W) & {cup, plug}
                    if hit(p_dn, OPEN_CUP, W, al) or hit([p_dn[-1]], GRIP_CUP, W, {cup, plug}):
                        continue
                    par0, gm0 = sc.parent.get(cup), sc.gmat[cup].copy()      # what if it were taken: up with it
                    Wc = sc.world(cup)
                    sc.parent.pop(cup, None)
                    sc.gmat[cup] = Wc
                    rb.held = (cup, np.linalg.inv(rb.tcp_world(p_dn[-1])) @ Wc)
                    try:
                        W2 = chk.snapshot()
                        al2 = chk.touching(p_dn[-1], GRIP_CUP, W2) & {fixture}
                        bad = hit(p_up[:2], GRIP_CUP, W2, al2) or hit(p_up[2:], GRIP_CUP, W2)
                    finally:
                        rb.held = None
                        if par0 is not None:
                            sc.parent[cup] = par0
                        sc.gmat[cup] = gm0
                        chk.snapshot()
                else:
                    if hit([q0], GRIP_CUP, W):
                        continue
                    al = chk.touching(p_dn[-1], GRIP_CUP, W) & {fixture}
                    if hit(p_dn[:-2], GRIP_CUP, W) or hit(p_dn[-2:], GRIP_CUP, W, al):
                        continue
                    g_held, off = rb.held                                  # what if it were let go: up without it
                    gm0 = sc.gmat[g_held].copy()
                    sc.gmat[g_held] = rb.tcp_world(p_dn[-1]) @ off
                    rb.held = None
                    try:
                        W2 = chk.snapshot()
                        al2 = (chk.touching(p_dn[-1], OPEN_CUP, W2) & {cup, plug, fixture}) | {cup, plug}
                        bad = hit([p_dn[-1]] + p_up, OPEN_CUP, W2, al2)
                    finally:
                        sc.gmat[g_held] = gm0
                        rb.held = (g_held, off)
                        chk.snapshot()
                if not bad:
                    out.append((s, q0))
                    break
            if len(out) >= n_max:
                break
        out.sort(key=lambda x: float(np.abs((np.asarray(x[1]) - rb.q + np.pi) % (2 * np.pi) - np.pi).sum()))
        return out

    def top_move(self, g, cup, plug, fixture, place, what):
        """A planned joint move to TOP_UP above g in the first of top_plans() the planner reaches from here; the spin."""
        import collide
        rb = self.rb
        plans = self.top_plans(g, cup, plug, fixture, place)
        close = GRIP_CUP if place else OPEN_CUP
        for s, q0 in plans:
            got, info = collide.plan_joint_move(rb.checker(), rb.q, q0, close, iters=1500, retry=False)
            if got is not None:
                return s, rb.joint_to(q1=q0)
        print(f"warning: no clear top-down way to {what} ({len(plans)} candidate(s), none reached)", flush=True)
        if plans:
            return plans[0][0], rb.joint_to(q1=plans[0][1])
        return 0.0, rb.joint_to(Tw=self._tdown(g + (0, 0, TOP_UP), 0.0))

    def from_fork_top(self, i, f, H, detail):
        """The cup off the doser's fork at the hand-over, gripped from above by its upper wall, for the carrier."""
        rb, step, cs = self.rb, self.step, self.cs
        cup, plug = f"cup{i}", f"plug{i}"
        g = cs.hand_cup() + (0, 0, TOP_G)
        s, go = self.top_move(g, cup, plug, self.car.fork_group, False, f"the fork for cup {i}")
        step(1.3 * f, both(go, rb.grip_to(OPEN_CUP)), hold=H(0.05))
        step(0.8 * f, rb.line_to(self._tdown(g, s)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(GRIP_CUP), hold=H(0.05))
        rb.grasp(cup)
        step(0.8 * f, rb.line_to(self._tdown(g + (0, 0, TOP_UP), s)), hold=H(0.05))

    def to_carrier_top(self, i, k, f, H, detail):
        """Cup i into carrier pocket k from above, as the furnace's tong will take it out."""
        rb, step, cs, arm = self.rb, self.step, self.cs, self.arm
        cup, plug = f"cup{i}", f"plug{i}"
        g = cs.carrier_seat(arm, k) + (0, 0, TOP_G)
        s, go = self.top_move(g, cup, plug, arm.cab, True, f"carrier pocket {k} for cup {i}")
        step(1.6 * f, go, hold=H(0.05), cam=self.cam_carrier() if detail else None, fov=40.0)
        step(0.9 * f, rb.line_to(self._tdown(g, s)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(OPEN_CUP), hold=H(0.05))
        rb.release(arm.cab)
        step(0.7 * f, rb.line_to(self._tdown(g + (0, 0, TOP_UP), s)), hold=H(0.05))

    def clean_die(self, f, H, detail):
        """Round 14: the bore wand from its rest, down the die's bore (shuttle out, pin down), two strokes, back."""
        rb, step, ap, cl, vp = self.rb, self.step, self.ap, self.cl, self.vp
        step(0.7 * f, vp.to(e=0.0), hold=H(0.05))
        gw = cl.grasp_rest()
        gd = cl.grasp_die()
        lift = AP.WAND_POCKET + 20.0
        over = gd + (0, 0, VPm.BODY_TOP - VPm.CUP_BASE - AP.WAND_LOW + 20.0)
        dw = ap.aim(gw, [(150, 0, AP.OPEN_FLANGE), (0, 0, AP.OPEN_FLANGE), (0, lift, AP.GRIP_FLANGE)], ap.radial(gw),
                    only={"vp_wand", "vpress"})
        dd = ap.aim(over, [(0, 0, AP.GRIP_FLANGE), (0, -(over[2] - gd[2]), AP.GRIP_FLANGE),
                           (0, -(over[2] - gd[2]) + AP.WAND_STROKE, AP.GRIP_FLANGE)], ap.radial(over), only={"vp_wand"})
        step(1.2 * f, both(ap.pre(lvl(gw - dw * 150, dw), lvl(gw, dw), AP.OPEN_FLANGE), rb.grip_to(AP.OPEN_FLANGE)),
             hold=H(0.05), cam=self.cam_press() if detail else None, fov=38.0)
        step(0.7 * f, rb.line_to(lvl(gw, dw)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(AP.GRIP_FLANGE), hold=H(0.05))
        rb.grasp("vp_wand")
        cl.at = "held"
        step(0.7 * f, rb.line_to(lvl(gw + (0, 0, lift), dw)), hold=H(0.05))
        step(1.2 * f, ap.pre(lvl(over, dd), lvl(gd, dd)), hold=H(0.05))
        step(0.9 * f, rb.line_to(lvl(gd, dd)), hold=H(0.05))
        for _ in range(2):
            step(0.5 * f, rb.line_to(lvl(gd + (0, 0, AP.WAND_STROKE), dd)))
            step(0.5 * f, rb.line_to(lvl(gd, dd)))
        step(0.8 * f, rb.line_to(lvl(over, dd)), hold=H(0.3))
        step(1.2 * f, ap.pre(lvl(gw + (0, 0, lift), dw), lvl(gw + (0, 0, 1), dw)), hold=H(0.05))
        step(0.7 * f, rb.line_to(lvl(gw + (0, 0, 1), dw)), hold=H(0.05))
        step(0.3 * f, rb.grip_to(AP.OPEN_FLANGE), hold=H(0.05))
        rb.release("vpress")
        cl.wand_rest()
        step(0.6 * f, rb.line_to(lvl(gw - dw * 150, dw)), hold=H(0.05))
        step(0.7 * f, vp.to(e=VPm.VP["eject"]), hold=H(0.05))
