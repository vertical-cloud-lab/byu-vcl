"""Arm 1 at the rePowder's furnace: PR 318's chapter 2 moves, on the CB154 rePowder and one MobileArm.

    fx = furnace.Furnace(sc, atom, a1, step)       # step(seconds, update, hold=0, cam=None, fov=None)
    fx.unclamp()          # atom_latch.Work: the draw latch off (vented, the bolt back)
    fx.open_lid()         # the lid up and over to the left by its ball knob (below)
    fx.pin_out(); fx.lever_up(); fx.tong_take()
    for k in range(4): fx.load(k)                  # the tong carries each cup down #222's path round the sealing rod
    fx.tong_back(); fx.lever_down(); fx.pin_in()
    fx.close_lid(); fx.clamp()

What is PR 318's, unchanged (alloy_atomize.py section 2 and atom_latch.py, at the pinned commit): the latch's moves
(``atom_latch.Work.unclamp`` and ``clamp``, run from atom_latch.A_AT, where they were audited), the sealing-rod lever's
safety pin taken out by its T-handle and laid on a rest on the MiR, the lever lifted off the rod's adapter and swung
up on its pivot, the loading tong (two spring-steel bars whose handle halves are pinned to the 2F-85's fingertips)
taken from its holder on the cabinet's end, each cup carried down #222's path (tipped 4.1 deg past the rod's adapter,
then upright onto the floor cone) and let go only when standing, and all of it back.

What is ours, and why. PR 318 has a second unit (MiR250 2, at atom_latch.B_AT, front left of the furnace) swing the lid
by its knob. In CB154 that spot is inside the heat exchanger (PR 441 puts it 144 mm left of the rePowder's base),
and the front camera unit (DAL PR 189) stands out to 236 mm in front of the chamber, so no second unit fits beside
arm 1. From atom_latch.A_AT, Work.open_lid's grasps (rigid on the knob, a few tilts) find no IK branch that follows
the lid's 105 deg swing. Arm 1 does it here with a pivot grip instead: the 2F-85's pads close on the lid's 28 mm ball
knob from the right, level, their closing axis parallel to the lid's hinge, so the ball turns between the pads about
that axis as the lid swings, and the tool keeps one attitude while the knob's centre runs round the hinge. The lid's
own moves (its 105 deg, its hinge) are atom_latch's (lid_pose).

The cups are lpbfvid.chargestation's (cup0..cup3, each with its pressed plug), standing in the carrier on arm 1's
cabinet top, where chapter 2 picks them up.
"""
from __future__ import annotations

import math
import os

import numpy as np

from .base import R, T

import alloy_atomize as AA          # noqa: E402  (PR 318)
import atom_base as AB              # noqa: E402
import atom_cams as CAMS            # noqa: E402
import atom_crucible_tools as CT    # noqa: E402
import atom_latch as AL             # noqa: E402
import charge as C                  # noqa: E402
import props as P                   # noqa: E402
import robot as RB                  # noqa: E402

M = AA.M
g = AA.g
W = AB.W
PARK_Q = np.radians(AA.A.PARK_DEG)
A_AT = AL.A_AT
KNOB_GAP_OPEN = float(os.environ.get("KNOB_GAP_OPEN", "31"))
LID_GRASP = tuple(float(v) for v in os.environ.get("LID_GRASP", "90,270,30").split(","))   # see knob_grasp


def a_at_world():
    """World (x, y, heading) of atom_latch.A_AT, where arm 1 works the furnace."""
    return (float(AB.RP[0] + A_AT[0]), float(AB.RP[1] + A_AT[1]), float(A_AT[2]))


def inv(Mx):
    return np.linalg.inv(Mx)


LET_GO = 0.10          # the widest unclamp() opens the fingers (see there)


class Furnace:
    def __init__(self, sc, atom, arm, step, cams=True, cut=True):
        self.sc, self.atom, self.arm, self.rb, self.step = sc, atom, arm, arm.rb, step
        self.cut_ok = cut
        sc.AB, sc.AL = AB, AL
        # chapter 2's furnace: the lever's safety pin through its eye (soft for the audit, as there), atom_latch's
        # redrawn latch, and the joints at atmosphere (the bolt back)
        for name, (mesh, col) in CT.pin_meshes(M.Z_ARM).items():
            sc.add(name, mesh, col, "safety_pin", specular=0.4)
        sc.parent["safety_pin"] = g("arm")
        sc.gmat["safety_pin"] = np.eye(4)
        sc.soft = set(getattr(sc, "soft", ())) | set(sc.members("safety_pin"))
        AL.swap_latch(sc)
        AB.set_joints(sc, lid=0.0, latch=0.0, loop=0.0, bolt=1.0, door=0.0, clamp0=0.0, clamp1=0.0)
        if cams:            # DAL PR 189's three camera units and their displays; the top one parked for loading
            CAMS.add_units(sc)
            CAMS.set_top_arm(sc, 1.0)
        self._tong()
        # the pin's rest on the cabinet (chapter 2's, on MiR250 1)
        px, py = CT.LAY1["pin"]
        top = P.MIR["H"] + P.CAB_H
        sc.add(f"{arm.name}/pin rest", AA._bx(px - 3.0, px + 3.0, py - 15.0, py + 15.0, top, AA.PIN_REST_Z - 1.6).merge(
            AA._bx(px - 20.0, px + 20.0, py - 20.0, py + 20.0, top, top + 6.0)), CT.FIX, arm.cab)
        ov = sc.overlay
        self.work = AL.Work(sc, self.rb, self.rb, lambda **kw: None, label=lambda k: "")
        sc.overlay = ov                  # text-free: no latch inset (Work draws one over its close-ups)
        if not getattr(sc, "_text_free_step", False):     # nor its captions and labels: it calls sc.step itself
            orig = sc.step

            def step_nt(label, caption, seconds, update=None, hold=1.2, cam_to=None, labels=(), still=False, **kw):
                return orig("", "", seconds, update, hold=hold, cam_to=cam_to, labels=(), still=still, **kw)
            sc.step = step_nt
            sc._text_free_step = True
        self.lev_arc = self.lev_g = self.q_lev_off = None
        self.knob_open = AL.LT.close_for_gap(KNOB_GAP_OPEN)   # just open round the 28 mm ball: wider, the lower
                                                              # finger meets the lid's facet coming in

    # ------------------------------------------------------------------------------------------ the tong
    def _tong(self):
        """alloy_atomize.add_tong, on this arm's cabinet: the tong in a sleeve hung on the cabinet's -x end."""
        sc, arm = self.sc, self.arm
        for name, (mesh, col, grp) in AA.tong_meshes().items():
            sc.add(name, mesh, col, grp, specular=0.6)
        sc.parent["tong_a"] = sc.parent["tong_b"] = "tong"
        AA.tong_jaws(sc, 1.0)
        top = P.MIR["H"] + P.CAB_H
        z0 = top - 140.0
        x, y = AA.TONG_AT
        sleeve = C.lathe([(0.0, 0), (18.0, 0), (18.0, 140.0), (14.0, 140.0), (14.0, 6.0), (0.0, 6.0)], res=40).translate(
            (x, y, z0), inplace=False).merge(AA._bx(x + 17.0, -P.MIR["L"] / 2 + 40, y - 22, y + 22, z0 + 60, z0 + 76))
        sc.add(f"{arm.name}/tong holder", sleeve, (0.30, 0.32, 0.36), arm.cab)
        sc.parent["tong"] = arm.cab
        sc.gmat["tong"] = T((x, y, z0 + 6.0 + AA.TONG_JAW_L + 1.0)) @ R((0, 0, 1), 90.0)
        self.tong_home = sc.gmat["tong"].copy()

    # ------------------------------------------------------------------------------------------ the latch
    def unclamp(self):
        # PR 318's latch work opens the fingers fully to let the loop fall (atom_latch.Work.unclamp, let_fall), and
        # since PR 318's measured model (e80a925) put the blue cabinet's front 17 mm further forward, the left finger
        # opened 0.3 mm into it there and stayed in it backing out (frames 7302-7354 of video 4a's audit). It opens only
        # as far as it came onto the loop's legs (0.10, the same Work's approach) instead: wide enough to let them go
        g0 = self.rb.grip_to

        def grip_to(c, *a, **k):
            return g0(max(c, LET_GO), *a, **k)
        self.rb.grip_to = grip_to
        try:
            self.work.unclamp()
        finally:
            self.rb.grip_to = g0

    def clamp(self):
        self.work.clamp()

    # ------------------------------------------------------------------------------------------ the lid (ours)
    def knob_grasp(self):
        """The 2F-85 on the lid's 28 mm ball knob from the front and above, at right angles to the stalk, its pads
        either side of the ball and clear of the stalk (LID_GRASP: the stalk's tilt alpha, its turn beta round the
        stalk, the spin about the tool's axis), world, lid shut. Rigid on the knob: the hand turns with the lid."""
        if getattr(self, "_G_knob", None) is None:
            al, be, sp = (math.radians(LID_GRASP[0]), math.radians(LID_GRASP[1]), LID_GRASP[2])
            P0 = AL.lid_pose(0.0, AL.knob_grasp_model(None, 0.0))
            n = -P0[:3, 2]                                   # the stalk, lid shut (PR 318's grasp points down it)
            ball = P0[:3, 3] - 5.0 * n
            u = np.cross(n, (0.0, 0.0, 1.0))
            u /= np.linalg.norm(u)
            v = np.cross(n, u)
            a = -(math.cos(al) * n + math.sin(al) * (math.cos(be) * u + math.sin(be) * v))
            self._G_knob = P.tcp_frame(tuple(ball - 5.0 * a), tuple(a), sp)
        return self._G_knob

    def _knob_poses(self, s0, s1, n=22):
        Wj = lambda s: AB.WT(M.joint_world("lid", {"lid": s}))      # noqa: E731
        G = self.knob_grasp()
        return [Wj(s) @ inv(Wj(0.0)) @ G for s in np.linspace(s0, s1, n)]

    def _knob_branch(self, poses):
        q, hits = AL.pick_branch(self.rb, self.sc, poses, lambda w: AB.set_joints(self.sc, lid=w), self.work.c_knob,
                                 ("knob",), back=60.0, n_chk=22, score=True)
        AB.set_joints(self.sc, lid=0.0 if poses is self._open_poses else 1.0)
        print(f"lid: knob grasp {LID_GRASP}, branch hits {hits}", flush=True)
        return q

    def open_lid(self, cam=None, fov=None):
        sc, rb, step = self.sc, self.rb, self.step
        poses = self._open_poses = self._knob_poses(0.0, 1.0)
        c_knob = self.work.c_knob
        q0 = rb.q.copy()
        q_k = self._knob_branch(poses)
        rb.set(q0)
        step(1.8, RB.both(rb.joint_to(q1=rb.solve(poses[0] @ T((0, 0, -60)), q_k)), rb.grip_to(self.knob_open)), hold=0.1,
             cam=cam, fov=fov)
        step(0.8, rb.line_to(poses[0]))
        step(0.4, rb.grip_to(c_knob), hold=0.1)
        rb.events.append((sc.n, "grasp", g("knob"), g("hood")))
        path = AA.follow(rb, poses)

        def up(u):
            path(u)
            AB.set_joints(sc, lid=u)
        step(3.6, up, hold=0.2)
        rb.events.append((sc.n, "grasp", g("knob"), g("hood")))
        self.q_top = rb.q.copy()
        step(0.4, rb.grip_to(self.knob_open))
        rb.events.append((sc.n, "release", g("knob"), g("hood")))
        step(0.7, rb.line_to(poses[-1] @ T((0, 0, -60))))
        self.q_lid_back = rb.q.copy()        # close_lid comes back to the knob by these joints
        step(1.4, rb.joint_to(q1=PARK_Q))

    def close_lid(self, cam=None, fov=None):
        sc, rb, step = self.sc, self.rb, self.step
        poses = self._knob_poses(1.0, 0.0)
        c_knob = self.work.c_knob
        # back to the knob by the joints open_lid left it with: solved afresh from q_top, the same pose came out in a
        # branch whose forearm stood in the top camera unit's arm (2026-12-05 audit, frames 2957-2983 of beats 4-6)
        q_back = getattr(self, "q_lid_back", None)
        if q_back is None:
            q_back = rb.solve(poses[0] @ T((0, 0, -60)), self.q_top)
        step(1.8, RB.both(rb.joint_to(q1=q_back), rb.grip_to(self.knob_open)), hold=0.05, cam=cam, fov=fov)
        step(0.7, rb.line_to(poses[0]))
        step(0.4, rb.grip_to(c_knob))
        rb.events.append((sc.n, "grasp", g("knob"), g("hood")))
        path = AA.follow(rb, poses)

        def down(u):
            path(u)
            AB.set_joints(sc, lid=1.0 - u)
        step(3.4, down, hold=0.2)
        rb.events.append((sc.n, "grasp", g("knob"), g("hood")))
        step(0.4, rb.grip_to(self.knob_open))
        rb.events.append((sc.n, "release", g("knob"), g("hood")))
        step(0.7, rb.line_to(poses[-1] @ T((0, 0, -60))))
        step(1.4, rb.joint_to(q1=PARK_Q))

    # ------------------------------------------------------------------------------------------ the lever's pin
    def _pin(self):
        pin_g = np.array([0.0, CT.PIN_GRIP_Y, M.Z_ARM])
        Gp = P.tcp_frame(tuple(W(pin_g)), (0, 0, -1), 180.0)
        grip_pin = CT.gripper_gap_close(14.0) + 0.004
        pin_rest = T((*CT.LAY1["pin"], AA.PIN_REST_Z - M.Z_ARM)) @ T((0.0, 1.0, 0.0))    # the pin's frame, MiR-local
        return Gp, grip_pin, pin_rest

    def pin_out(self, cam=None, fov=None):
        sc, rb, step, arm = self.sc, self.rb, self.step, self.arm
        Gp, grip_pin, pin_rest = self._pin()
        step(1.4, RB.both(rb.joint_to(Tw=Gp @ T((0, 0, -110))), rb.grip_to(0.0)), hold=0.05, cam=cam, fov=fov)
        step(0.6, rb.line_to(Gp))
        self.q_pin = rb.q.copy()             # pin_in puts the pin back in by this branch
        step(0.3, rb.grip_to(grip_pin))
        rb.grasp("safety_pin")
        step(0.8, rb.line_to(T((0.0, -48.0, 0.0)) @ Gp))
        step(0.5, rb.line_to(T((0.0, -48.0, 80.0)) @ Gp))
        Gp_rest = sc.world(arm.cab) @ pin_rest @ inv(T(AB.RP)) @ Gp
        step(2.0, rb.joint_to(Tw=T((0, 0, 90)) @ Gp_rest))
        step(0.6, rb.line_to(Gp_rest))
        rb.release(arm.cab)
        sc.gmat["safety_pin"] = pin_rest
        step(0.3, rb.grip_to(0.0))
        step(0.5, rb.line_to(T((0, 0, 90)) @ Gp_rest))

    def pin_in(self, cam=None, fov=None):
        sc, rb, step = self.sc, self.rb, self.step
        Gp, grip_pin, _ = self._pin()
        Gp_src = sc.world("safety_pin") @ inv(T(AB.RP)) @ Gp
        step(2.0, RB.both(rb.joint_to(Tw=T((0, 0, 90)) @ Gp_src), rb.grip_to(0.0)), hold=0.05, cam=cam, fov=fov)
        step(0.6, rb.line_to(Gp_src))
        step(0.3, rb.grip_to(grip_pin))
        rb.grasp("safety_pin")
        step(0.5, rb.line_to(T((0, 0, 90)) @ Gp_src))
        # in the branch pin_out took the pin out by: J's nearest branch from the rest backed off the pin with the
        # forearm in the top camera unit's arm (2026-12-05 audit, frames 2947-2954 of beats 4-6)
        q_pin = getattr(self, "q_pin", None)
        if q_pin is not None:
            step(2.0, rb.joint_to(q1=rb.solve(T((0.0, -48.0, 80.0)) @ Gp, q_pin)))
        else:
            step(2.0, rb.joint_to(Tw=T((0.0, -48.0, 80.0)) @ Gp))
        step(0.5, rb.line_to(T((0.0, -48.0, 0.0)) @ Gp))
        step(0.8, rb.line_to(Gp))
        rb.release(g("arm"))
        sc.gmat["safety_pin"] = np.eye(4)
        step(0.3, rb.grip_to(0.0))
        step(0.5, rb.line_to(Gp @ T((0, 0, -100))))

    # ------------------------------------------------------------------------------------------ the rod's lever
    def lever_up(self, cam=None, fov=None):
        sc, rb, step = self.sc, self.rb, self.step
        lev_g = P.tcp_frame(W((AA.LEVER_AT, 0.0, M.Z_ARM)), (0, 0, -1), 90.0)   # from above, fingers across the bar
        piv_w = tuple(W(M.PIVOT))

        def lev_pose(u):
            return R(tuple(M.LEVER_AXIS), M.ARM_RAISED * u, piv_w) @ lev_g
        q_lev = AA.arc_branch(rb, sc, lev_g, lev_pose, lambda u: AA.lever(sc, M.ARM_RAISED * u), AA.GRIP_LEVER,
                              ("holder_arm",), back=100.0)
        step(1.8, RB.both(rb.joint_to(q1=rb.solve(lev_g @ T((0, 0, -100)), q_lev)), rb.grip_to(0.0)), hold=0.05,
             cam=cam, fov=fov)
        step(0.6, rb.line_to(lev_g))
        step(0.4, rb.grip_to(AA.GRIP_LEVER))
        rb.events.append((sc.n, "grasp", g("arm"), None))
        lev_arc = [lev_pose(u) for u in np.linspace(0.0, 1.0, 12)]
        lev_up = AA.follow(rb, lev_arc)

        def up(u):
            lev_up(u)
            AA.lever(sc, M.ARM_RAISED * u)
        step(1.6, up, hold=0.05)
        step(0.3, rb.grip_to(0.0))
        rb.events.append((sc.n, "release", g("arm"), None))
        lev_off = lev_arc[-1] @ T((0, 0, -100))
        self.q_lev_off = rb.solve(lev_off, rb.q)
        step(0.5, rb.line_to(lev_off))
        self.lev_arc, self.lev_g = lev_arc, lev_g

    def lever_down(self, cam=None, fov=None):
        sc, rb, step = self.sc, self.rb, self.step
        lev_arc = self.lev_arc
        step(1.4, RB.both(rb.joint_to(q1=self.q_lev_off), rb.grip_to(0.0)), hold=0.05, cam=cam, fov=fov)
        step(0.5, rb.line_to(lev_arc[-1]))
        step(0.3, rb.grip_to(AA.GRIP_LEVER))
        rb.events.append((sc.n, "grasp", g("arm"), None))
        lev_dn = AA.follow(rb, lev_arc[::-1])

        def down(u):
            lev_dn(u)
            AA.lever(sc, M.ARM_RAISED * (1 - u))
        step(1.4, down, hold=0.05)
        step(0.3, rb.grip_to(0.0))
        rb.events.append((sc.n, "release", g("arm"), None))
        step(0.5, rb.line_to(self.lev_g @ T((0, 0, -100))))

    # ------------------------------------------------------------------------------------------ the cups
    def tong_take(self, cam=None, fov=None):
        sc, rb, step = self.sc, self.rb, self.step
        g_home = AA.tong_tcp(sc.world("tong"))
        step(1.6, RB.both(rb.joint_to(Tw=T((0, 0, 130)) @ g_home), rb.grip_to(0.0)), hold=0.3, cam=cam, fov=fov)
        step(0.8, rb.line_to(g_home))
        step(0.4, rb.grip_to(AA.GRIP_TONG_OPEN), hold=0.3)
        rb.grasp("tong")
        step(0.9, rb.line_to(T((0, 0, 210)) @ rb.tcp_world()))

    def _hold_cup(self, cg):
        """The tong has shut on the cup: the arm holds the cup now, the tong riding on it (chapter 2's bookkeeping, so
        the audit lets a held part touch where it came from and where it goes)."""
        sc, rb = self.sc, self.rb
        tw, cw = sc.world("tong"), sc.world(cg)
        rb.events.append((sc.n, "release", "tong", None))
        sc.parent.pop(cg, None)
        sc.gmat[cg] = cw
        rb.held = (cg, inv(rb.tcp_world()) @ cw)
        rb.events.append((sc.n, "grasp", cg, self.arm.cab))
        sc.parent["tong"] = cg
        sc.gmat["tong"] = inv(cw) @ tw

    def _hold_tong(self, cg):
        sc, rb = self.sc, self.rb
        tw, cw = sc.world("tong"), sc.world(cg)
        sc.parent.pop("tong", None)
        sc.gmat["tong"] = tw
        if sc.parent.get(cg) is None:
            sc.parent[cg] = "tong"
            sc.gmat[cg] = inv(tw) @ cw
        rb.events.append((sc.n, "release", cg, None))
        rb.held = ("tong", inv(rb.tcp_world()) @ tw)
        rb.events.append((sc.n, "grasp", "tong", None))

    def _cup_down(self, k, cg):
        sc, rb = self.sc, self.rb
        sc.parent[cg] = g("crucible")
        sc.gmat[cg] = inv(sc.world(g("crucible"))) @ T(AB.RP) @ AA.cup_pose(k, AA.CUP_R, AA.cup_seat(k)[2], 0.0)
        rb.events.append((sc.n, "release", cg, g("crucible")))
        aud = getattr(sc, "auditor", None) or getattr(sc, "inline_auditor", None)
        for chk in [getattr(rb, "_checker", None)] + list(getattr(aud, "checkers", {}).values()):
            if chk is not None:                  # what the arm holds changed under the same name: re-read it
                chk.held_group = None

    def load(self, k, detail=False, cam=None, fov=None, cam_cut=None, fov_cut=None, audit=False):
        """Cup k from the carrier into the crucible, by the tong (chapter 2's moves). detail: cup 1 at full speed,
        followed down a cut-open bore (drawn only: the audit checks the whole furnace)."""
        sc, rb, step, arm = self.sc, self.rb, self.step, self.arm
        cg = f"cup{k}"
        xm = -sc.world(arm.cab)[:3, 1]
        top = (sc.world(cg) @ np.r_[0.0, 0.0, C.SLUG_L, 1.0])[:3]
        F_pick = np.eye(4)
        F_pick[:3, 0], F_pick[:3, 1], F_pick[:3, 2], F_pick[:3, 3] = xm, np.cross((0, 0, 1.0), xm), (0, 0, 1), top
        g_pick = AA.tong_tcp(F_pick)
        f = 1.0 if detail else 0.6

        def jaws(f0, f1):
            return lambda u: AA.tong_jaws(sc, f0 + (f1 - f0) * u)
        step(1.4 * f, rb.joint_to(Tw=T((0, 0, 90)) @ g_pick), hold=0.05, cam=cam, fov=fov)
        step(0.7 * f, rb.line_to(g_pick))
        step(0.4, RB.both(rb.grip_to(AA.GRIP_TONG), jaws(1.0, 0.0)), hold=0.6 if detail else 0.05)
        self._hold_cup(cg)
        step(0.6 * f, rb.line_to(T((0, 0, 150)) @ rb.tcp_world()))
        path = AA.tong_path(k)
        grips = [AA.tong_tcp(T(AB.RP) @ AA.tong_frame_for(k, Mx)) for Mx in path]
        stage = T((0, 0, 45)) @ grips[0]
        q_st = AA.path_branch(rb, sc, [stage] + grips, AA.GRIP_TONG)
        cut_in = (lambda u: AA.set_cut(sc, u, AA.FUR_G)) if (detail and self.cut_ok and not audit) else None
        mv = rb.joint_to(q1=q_st)
        step(1.3 * f, (lambda u: (mv(u), cut_in(u))) if cut_in else mv, cam=cam_cut if detail else None,
             fov=fov_cut if detail else None)
        step(0.6 * f, rb.line_to(grips[0]))
        step(1.2 * f, AA.follow(rb, grips[:4]))
        self._hold_tong(cg)
        step(0.8 * f, AA.follow(rb, grips[3:5]))
        self._hold_cup(cg)
        step(1.4 * f, AA.follow(rb, grips[4:]), hold=0.05)
        self._hold_tong(cg)
        step(0.4, RB.both(rb.grip_to(AA.GRIP_TONG_OPEN), jaws(0.0, 1.0)), hold=0.8 if detail else 0.05)
        self._cup_down(k, cg)
        lift = rb.line_to(T((0, 0, 170)) @ rb.tcp_world())
        cut_out = ((lambda u: AA.set_cut(sc, 1.0 - min(1.0, max(0.0, (u - 0.5) / 0.5)), AA.FUR_G))
                   if (detail and self.cut_ok and not audit) else None)
        step(0.8 * f, (lambda u: (lift(u), cut_out(u))) if cut_out else lift, hold=0.05)

    def tong_back(self, cam=None, fov=None):
        sc, rb, step, arm = self.sc, self.rb, self.step, self.arm
        g_home = AA.tong_tcp(sc.world(arm.cab) @ self.tong_home)
        step(1.6, rb.joint_to(Tw=T((0, 0, 220)) @ g_home), hold=0.05, cam=cam, fov=fov)
        step(0.9, rb.line_to(g_home))
        step(0.4, rb.grip_to(0.0))
        rb.release(arm.cab)
        step(0.6, rb.line_to(T((0, 0, 120)) @ rb.tcp_world()))
