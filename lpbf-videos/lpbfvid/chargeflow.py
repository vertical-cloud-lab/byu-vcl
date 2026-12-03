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
import robot as RB                # noqa: E402
import vacuum_press as VPm        # noqa: E402

CUP_GRASP = 45.0                  # alloy_charge's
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
        step(1.6 * f, both(ap.pre(lvl(p0 - d0 * bk + (0, 0, 30), d0), lvl(p0, d0), OPEN_RACK), rb.grip_to(OPEN_RACK)),
             hold=H(0.05), cam=self.cam_rack() if detail else None, fov=40.0)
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
        step(1.3 * f, ap.pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), lvl(c_r + (0, 0, 30), d1)), hold=H(0.05),
             cam=self.cam_rack() if detail else None, fov=40.0)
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
        step(1.2 * f, both(ap.pre(dwn(g0 + (0, 0, 120)), dwn(g0), OPEN_PLUG), rb.grip_to(OPEN_PLUG)), hold=H(0.05),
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
        step(1.2 * f, both(ap.pre(lvl(c_r - d1 * bk + (0, 0, 30), d1), lvl(c_r, d1), OPEN_RACK), rb.grip_to(OPEN_RACK)),
             hold=H(0.05))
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
        self.from_fork(i, f, H, detail)
        self.to_carrier(i, i, f, H, detail)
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

    def carrier_plans(self, i, k):
        """Ways to set the held cup i in carrier pocket k, nearest PR 318's direction first: (d, bc, q0), a level
        direction, how far back the line in starts, and the IK branch to start it in, such that in that one branch the
        line in 40 mm up, the 40 mm down into the pocket, the fingers opening and the line back out at the grasp height
        are all clear, the last two with the cup left in the pocket. PR 318's aim() checks the way out with the cup
        still in the hand, dragged back through the carrier's wall, so beside the base cameras it found no clear
        direction at all and its fallback put the fingers through the left one."""
        import collide
        rb, sc, cs, arm = self.rb, self.sc, self.cs, self.arm
        c = cs.carrier_seat(arm, k) + (0, 0, CUP_GRASP)
        cup, plug = f"cup{i}", f"plug{i}"
        only = {cup, plug, arm.cab}
        chk = rb.checker()
        W = chk.snapshot()
        inv = np.linalg.inv(sc.world(rb.root))
        g_held, off = rb.held
        gm0 = sc.gmat[g_held].copy()
        pref = -(sc.world(arm.cab)[:2, 1])                    # toward the MiR's -y side, as PR 318's (0, -1)
        a0 = math.atan2(pref[0], pref[1])
        angs = sorted(range(-180, 180, 5), key=lambda g: abs((math.radians(g) - a0 + math.pi) % (2 * math.pi) - math.pi))

        def clear(path, close, world, allow=frozenset()):
            return not any(chk.collisions(q, close, world, set(allow), first=True) for q in path)
        for bc in (170, 120, 90):
            for g in angs:
                a = math.radians(g)
                d = np.array([math.sin(a), math.cos(a), 0.0])

                def P(back, up):
                    return lvl(np.asarray(c) - d * back + (0, 0, up), d)
                for q0 in collide.ik_all(rb.model, inv @ P(bc, 40), rb.q):
                    if chk.collisions(q0, GRIP_CUP, W, set(), first=True):
                        continue
                    p_in = self._track(q0, P(bc, 40), P(0, 40))
                    if p_in is None or not clear(p_in, GRIP_CUP, W):
                        continue
                    p_dn = self._track(p_in[-1], P(0, 40), P(0, 0), n=6)
                    if p_dn is None:
                        continue
                    if not clear(p_dn, GRIP_CUP, W, chk.touching(p_dn[-1], GRIP_CUP, W) & only):
                        continue
                    p_out = self._track(p_dn[-1], P(0, 0), P(bc, 0))
                    if p_out is None:
                        continue
                    # the cup left in the pocket, the hand empty: the fingers open, then the line back out
                    sc.gmat[g_held] = rb.tcp_world(p_dn[-1]) @ off
                    rb.held = None
                    try:
                        W2 = chk.snapshot()
                        allow = (chk.touching(p_dn[-1], OPEN_CUP, W2) & only) | {cup, plug}
                        ok = clear([p_dn[-1]], OPEN_CUP, W2, allow) and clear(p_out, OPEN_CUP, W2, allow)
                    finally:
                        sc.gmat[g_held] = gm0
                        rb.held = (g_held, off)
                        chk.snapshot()
                    if ok:
                        yield d, bc, q0

    def to_carrier(self, i, k, f, H, detail):
        rb, step, ap, cs, arm = self.rb, self.step, self.ap, self.cs, self.arm
        c = cs.carrier_seat(arm, k) + (0, 0, CUP_GRASP)
        import collide
        plan = None
        for n_, (d, bc, q0) in enumerate(self.carrier_plans(i, k)):
            # the first that the joint planner can reach from here (from the doser's fork, the nearest pre-pose for
            # the last pocket has no path round the arm's own cabinet in 10000 tries)
            got, _ = collide.plan_joint_move(rb.checker(), rb.q, q0, rb.close, iters=1500, retry=False)
            if got is not None:
                plan = (d, bc, q0)
                break
            if n_ >= 11:
                break
        if plan is not None:
            d, bc, q0 = plan
            go = rb.joint_to(q1=q0)
        else:
            print(f"warning: no clear way to carrier pocket {k} for cup {i}", flush=True)
            bc = 170
            d = ap.aim(c, [(bc, 40, GRIP_CUP), (0, 40, GRIP_CUP), (0, 1, GRIP_CUP)], ap.radial(c),
                       only={f"cup{i}", f"plug{i}", arm.cab})
            go = ap.pre(lvl(c - d * bc + (0, 0, 40), d), lvl(c + (0, 0, 40), d))
        step(1.6 * f, go, hold=H(0.05), cam=self.cam_carrier() if detail else None, fov=40.0)
        step(0.7 * f, rb.line_to(lvl(c + (0, 0, 40), d)), hold=H(0.05))
        step(0.6 * f, rb.line_to(lvl(c, d)), hold=H(0.05))
        step(0.4 * f, rb.grip_to(OPEN_CUP), hold=H(0.05))
        rb.release(arm.cab)
        step(0.7 * f, rb.line_to(lvl(c - d * bc, d)), hold=H(0.05))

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
