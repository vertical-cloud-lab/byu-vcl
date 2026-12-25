"""The powder collected after a run: the pot off the rePowder, lidded, and a clean one on (PR #353, PR #318, #303).

DAL SOP "Powder Collection and Cleaning" 1-3, 10 and 178_sop "After a run", powder collection 1-3 (T2 43:37, 50:32):
with the chamber vented, cold and open, brush the powder off the cone, the view port and the catch bowl down into the
collection cup, in a circle; let the dust settle; take the cup off; put a clean one on.

Since 2026-12-24 (Sterling, PR #318: "Update the atomizer automation plan and the container animation to use the new
twist-lock collection cup ... Render the vertical lab's version with one mobile arm") the cup is DAL's twist-collar
cup (digital-alloy-lab PR 647, its parts in twist_cup.py, from its own CAD): a steel pot that hangs from an adapter
on the cone's KF-50 flange and is locked by turning a bronze collar 45 deg. It has no valve and nothing in its bore,
and one arm takes it off: the stock cup's flange clamp, its valve, the fork that held its weight and the second unit
are gone. One MiR250 + UR10e does everything here. Its deck carries PR 647's lid fork with a clean lid, its rest stand
with a clean pot, and a stand for PR 647's fingertips (ours: PR 647 swaps them with a tool changer and a second 2F-85,
its optional lines T6-T8; here they fit onto the 2F-85's own fingertips from a stand, as chapter 5's specimen fingers
do). The cycle is PR 647's (twist_cup.py): open and 4.5 mm low, touch off up into the collar's notches, close, turn
the collar back 45 deg with the pot following the helix down, drop to 18.5 mm below seated, slide out; carry it to the
fork, push it up into the lid and lock the lid on with the same collar; the clean pot back on the same way.

The model's outlet stack (its second valve with a green handle, the flange clamp, the container with its own valve and
splash disc, and its short cone) is hidden in this clip only, and DAL's cone (PR 647's machine_cone_section.step) is
drawn in its place: repowder/model.py isn't changed, so the other clips keep the old stack.

Round 14 (Sterling, PR #318, 2026-11-20): the brush is a tool the 2F-85 can't drop (a square grip between two
collars), it lies one way only on its rest (V-blocks and a fin in a slot), and its head is disposable, one per run:
pushed onto a spring-detent spigot from a spring-fed magazine in the rest's pocket, stripped into a grounded waste can
after brushing (atom_brush.py, which also says why an ultrasonic IPA wash was not chosen).

The clip's steps: 1 the state, 2 the brush taken, 3 brushing, 4 the used head off and a fresh one on, 5 the dust
settles while the arm fits PR 647's fingertips, then the MiR250 drives to the cup, 6 the pot unlocked and slid out,
7 carried to the lid fork and its lid locked on, 8 the clean pot locked on and the fingertips put back.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import atom_base as AB                 # noqa: E402
import atom_brush as BR                # noqa: E402
import atom_latch_tools as LT          # noqa: E402
import alloy_atomize as AA             # noqa: E402
import props as P                      # noqa: E402
import robot as RB                     # noqa: E402
import twist_cup as TC                 # noqa: E402
import ur_arm as UA                    # noqa: E402
from scene import OUT, PREVIEW, AUDIT, T, R, mix, window  # noqa: E402

M = AB.M
NAME = "atom_container"
TITLE = "Vertical cloud lab: the powder pot off, lidded, and a clean one on"
CX = M.CHUTE_X                          # the outlet's axis, x (y = 0): PR 647's cone axis
A_LEFT = (-700.0, -420.0, -45.0)        # MiR250 1 front-left of the open door, for the brushing; round 15 (PR #318):
#                                         70 mm further forward, as at y -350 its back corner was 18 mm into the vacuum
#                                         pump (x -880..-420, y 120..340); 52 mm clear
A_CUP = (CX, -1030.0, 0.0)              # 2026-12-24: MiR250 1 square in front of the cup, its arm's base 900 mm in
#                                         front of the pot's axis and 800 mm up, where PR 647's reach study puts it
#                                         (ur_reach_r.py: only there does the elbow clear both the chamber and the cart)
A_FRONT = (CX - 320.0, -950.0, 0.0)     # until 2026-12-24: MiR250 1 left of the old container, for its valve (unused)
B_FRONT = (800.0, -600.0, 90.0)         # until 2026-12-24: MiR250 2 with the old container's fork (unused; kept for
#                                         atom_parks_check.py and atom_ground.py, which read it)
OLD_STACK = ("chute", "valve", "valve_handle", "flange_clamp", "flange_clamp_b", "container", "container_handle",
             "splash_plate")
GRIPPER_PAYLOAD = 5.0                   # kg, Robotiq 2F-85, form fit (Robotiq's spec sheet)
UR10E_PAYLOAD = 12.5                    # kg, UR10e (UR's spec sheet)
# MiR250 1's deck for the cup (MiR-local mm; ours: PR 647 puts the fork on a bracket off its cart's side, at (430, 40)
# from the arm's base, and doesn't place the rest stand). Both go off the cabinet's -x end: at its +x end the forearm
# met the fork's bracket while brushing (preview of 2026-12-24 00:57)
FORK_AT = (-470.0, 210.0, 1068.0)       # the lid's frame (its socket's KF-joint plane) in the fork, on a bracket off
#                                         the cabinet's -x end; the pot hangs from it 856 mm up, clear of the cabinet top
FORK_YAW = -90.0                        # deg: the fork's open side (its -y, where a lidded pot slides out) faces out of
#                                         the MiR's end, and the tool comes from there (twist_cup.grasp_frame)
REST_AT = (-470.0, 30.0, 812.0)         # the rest stand's frame (the pot's bottom) on a second bracket, beside the fork
REST_YAW = 180.0                        # its tab outward
PSI_REST = 90.0                         # the tool's yaw in the rest stand's frame: from outside the MiR's end
TIPS_AT = (-270.0, 90.0)                # PR 647's fingertips in their stand on the cabinet top (ours)
TIPS_SPIN = 0.0
BRUSH_TIP = BR.BRUSH_TIP                # the bristles' tips, TCP frame (atom_brush.py)


def drop_actor(sc, name):
    a = sc.actors.pop(name, None)
    if a is not None:
        sc.pl.remove_actor(a)
    for d in (sc.group_of, sc.alpha, sc.base_alpha, sc.cutrole, sc.ghost_of, sc.color, sc.ambient):
        d.pop(name, None)


def drop_part(sc, part):
    for n in [n for n in list(sc.actors) if n in (part, part + "#cut", "w:" + part)]:
        drop_actor(sc, n)


# ------------------------------------------------------------------------------------------------ the cup
def add_pot(sc, grp: str, parent: str, gmat, collar_deg: float, powder: bool):
    """A pot with its retaining ring (and the run's powder), and its collar as a child group turned collar_deg from
    home. Meshes in PR 647's seated frame."""
    sc.add(f"{grp} body", TC.mesh("pot_body"), TC.STEEL, grp, specular=0.55)
    sc.add(f"{grp} ring", TC.mesh("retaining_ring"), TC.STEEL_DK, grp, specular=0.4)
    if powder:
        sc.add(f"{grp} powder", TC.powder_mesh(), TC.POWDER, grp, specular=0.0)
    sc.parent[grp] = parent
    sc.gmat[grp] = gmat
    cg = grp.replace("pot", "collar")
    sc.add(cg, TC.mesh("collar"), TC.BRONZE, cg, specular=0.6)
    sc.parent[cg] = grp
    sc.gmat[cg] = TC.collar_rot(collar_deg)


def add_socket_parts(sc, grp: str, body: str, color, pins_color=TC.STEEL_DK):
    """The adapter or the lid (the same socket, O-ring and pins), in PR 647's frame."""
    sc.add(f"{grp} body", TC.mesh(body), color, grp, specular=0.5)
    sc.add(f"{grp} pins", TC.mesh("adapter_pins"), pins_color, grp, specular=0.5)
    sc.add(f"{grp} oring", TC.mesh("oring_AS568-235"), TC.FKM, grp, specular=0.1)
    sc.soft = set(getattr(sc, "soft", set())) | {f"{grp} oring"}      # squeezed by the spigot, as drawn


def tips_stand_meshes(F_tool0: np.ndarray) -> pv.PolyData:
    """A stand for PR 647's fingertips (ours), MiR-local: a base under them and a pocket round each one's far end,
    1 mm clear, from where they are on the open 2F-85 pointing down at F_tool0."""
    G = UA.gripper_fk(TC.C_OPEN)
    parts = []
    los = []
    for tip, m in TC.fingertip_meshes().items():
        b = np.asarray(m.transform(F_tool0 @ G[tip], inplace=False).bounds)
        los.append(b)
        x0, x1, y0, y1, z0 = b[0] - 1, b[1] + 1, b[2] - 1, b[3] + 1, b[4]
        w, h = 5.0, 18.0
        for bb in ((x0 - w, x0, y0 - w, y1 + w), (x1, x1 + w, y0 - w, y1 + w), (x0, x1, y0 - w, y0),
                   (x0, x1, y1, y1 + w)):
            parts.append(pv.Box(bounds=(*bb, z0 - 0.5, z0 + h)))
    lo = np.min([b[0::2] for b in los], 0)
    hi = np.max([b[1::2] for b in los], 0)
    top = P.MIR["H"] + P.CAB_H
    parts.append(pv.Box(bounds=(lo[0] - 12, hi[0] + 12, lo[1] - 12, hi[1] + 12, top, lo[2] - 0.5)))
    out = parts[0].triangulate()
    for p in parts[1:]:
        out = out.merge(p.triangulate())
    return out


def bracket_meshes() -> pv.PolyData:
    """The fork's and the rest stand's brackets off the cabinet's end (ours), MiR-local."""
    top = P.MIR["H"] + P.CAB_H
    fx, fy, fz = FORK_AT
    rx, ry, rz = REST_AT
    s = float(np.sign(fx))
    x0, x1 = s * P.CAB_X, s * (P.CAB_X + 14.0)

    def bx(xa, xb, y0, y1, z0, z1):
        return pv.Box(bounds=(min(xa, xb), max(xa, xb), y0, y1, z0, z1))
    parts = [
        bx(x0, x1, fy - 50.0, fy + 50.0, top - 60.0, fz - 21.0),          # the fork's upright
        bx(x0, fx - s * 74.0, fy - 50.0, fy + 50.0, fz - 52.0, fz - 40.0),  # its arm, under the fork's closed side
        bx(x0, rx + s * 92.0, ry - 60.0, ry + 60.0, rz - 27.0, rz - 12.0),  # the rest stand's shelf
        bx(x0, x1, ry - 60.0, ry + 60.0, top - 60.0, rz - 12.0),          # its upright
    ]
    out = parts[0].triangulate()
    for p in parts[1:]:
        out = out.merge(p.triangulate())
    return out


def level_move(rb, Tw, max_tilt=1.0, n_chk=41):
    """update(u): a joint move to the tool pose Tw that keeps the tool level (its y straight down) the whole way, so
    an open pot in the fingertips stays upright. With the tool level at both ends in the same IK branch, the straight
    joint line keeps wrist 2's axis vertical and the tool level throughout (shoulder + elbow + wrist 1 stay constant),
    which a planned move (robot.Robot.joint_to: via poses round obstacles) doesn't. Of the IK solutions at Tw, nearest
    first, the first whose line holds the tool within max_tilt deg of level and hits nothing (collide.Checker, as now);
    failing that, the one with the fewest hits, reported."""
    import collide
    sc = rb.sc
    q0 = rb.q.copy()
    Wr = sc.world(rb.root)
    sols = collide.ik_all(rb.model, np.linalg.inv(Wr) @ Tw, q0) or [rb.solve(Tw, q0)]
    cands = []
    for q in sols:                  # and each wrist joint a turn the other way: the gripper swings round the other side
        for k3 in (0, -1, 1):
            for k4 in (0, -1, 1):
                q1 = np.asarray(q, float).copy()
                q1[3] += 2 * math.pi * k3
                q1[4] += 2 * math.pi * k4
                if np.all(np.abs(q1) <= 2 * math.pi + 1e-9):
                    cands.append(q1)
    chk = rb.checker()
    world = chk.snapshot()
    best = None
    for q1 in cands:
        tilt, hits = 0.0, 0
        for u in np.linspace(0.0, 1.0, n_chk):
            q = q0 + (q1 - q0) * u
            Rt = (Wr @ UA.fk(rb.model, q)["tool0"])[:3, :3]
            tilt = max(tilt, math.degrees(math.acos(max(-1.0, min(1.0, -float(Rt[2, 1]))))))
        if tilt > max_tilt:
            continue
        what = set()
        for u in np.linspace(0.0, 1.0, n_chk)[1:-1]:
            h = chk.collisions(q0 + (q1 - q0) * u, rb.close, world)
            hits += len(h)
            what |= {(x[0], x[1], x[2]) for x in h}
        if best is None or hits < best[1]:
            best = (q1, hits, tilt, sorted(what)[:8])
        if hits == 0:
            break
    if best is None:
        raise ValueError(f"{sc.label}: no IK branch at the goal keeps the tool level from here")
    q1, hits, tilt, what = best
    print(f"{sc.name} {sc.label}: level move, the tool within {tilt:.2f} deg of level, {hits} hit(s) on the way"
          + (f": {what}" if what else ""), flush=True)

    def up(u):
        rb.set(q0 + (q1 - q0) * u)
    return up


def main():
    sc, ma, _ = AB.build(NAME, TITLE, mirs=1)
    rb = ma.rb
    AB.set_joints(sc, lid=0.0, latch=0.0, loop=0.0, bolt=1.0, door=1.0, clamp0=1.0, clamp1=1.0)
    for n in OLD_STACK:
        drop_part(sc, n)
    # DAL's cone, and PR 647's adapter on its KF-50 flange (PR 647's frame -> the model's: twist_cup.OFF)
    sc.add("tc cone", TC.mesh("machine_cone"), TC.CONE_C, "tc cone", specular=0.35)
    sc.parent["tc cone"] = "rp"
    sc.gmat["tc cone"] = T(tuple(TC.OFF))
    add_socket_parts(sc, "tc adapter", "adapter", TC.STEEL)
    sc.parent["tc adapter"] = "rp"
    sc.gmat["tc adapter"] = T(tuple(TC.OFF))
    # the full pot, locked: hanging on the pins (twist_cup.SEATED_HANG), its collar at 45 deg
    add_pot(sc, "tc pot1", "tc adapter", T((0.0, 0.0, -TC.SEATED_HANG)), TC.TWIST, powder=True)
    # the paper under the door's opening (DAL SOP Powder Collection 1)
    sc.add("atc paper", pv.Box(bounds=(-700, -120, -260, 140, 0.5, 1.5)).translate(tuple(AB.RP), inplace=False),
           (0.97, 0.97, 0.95), "floor", ambient=0.6)
    # dust on the cone, the bowl and the view port's glass: fades as it is brushed
    dust = {}
    dust["cone"] = pv.Box(bounds=(-80, 200, -95, 95, -0.8, 0.8)).rotate_y(45.0, inplace=False).translate(
        (60.0 + 0.5, 0.0, M.chamber_floor(60.0) + 1.2), inplace=False)
    dust["bowl"] = pv.Disc(center=(CX, 0, 429.5), inner=8.0, outer=47.0, normal=(0, 0, 1), c_res=48).triangulate()
    vpc = M.VIEWPORT + M.VIEWPORT_N * 6.5
    dust["viewport"] = pv.Disc(center=tuple(vpc), inner=0.0, outer=30.0, normal=tuple(M.VIEWPORT_N), c_res=36)
    for k, mesh in dust.items():
        sc.add(f"atc dust {k}", mesh.triangulate(), (0.36, 0.35, 0.33), AB.g("chamber"), opacity=0.85,
               specular=0.0)
    sc.fluids = set(getattr(sc, "fluids", set())) | {f"atc dust {k}" for k in dust}

    # MiR250 1: the brush on its rest (round 14), and for the cup the lid fork with a clean lid, the rest stand with a
    # clean pot, and PR 647's fingertips in their stand
    drop_actor(sc, "amr/cradle")
    top = P.MIR["H"] + P.CAB_H
    for name, (mesh, col) in BR.brush_meshes().items():
        sc.add(name, mesh, col, "atc brush", specular=0.35)
    brush_home = BR.rest_pose_local(top)
    sc.parent["atc brush"] = "amr"
    sc.gmat["atc brush"] = brush_home
    for name, (mesh, col) in BR.rest_meshes(top).items():
        sc.add(name, mesh, col, "amr")
    for name, (mesh, col) in BR.station_meshes(top).items():
        sc.add(name, mesh, col, "amr", specular=0.3)
    movers, fixed = BR.spring_meshes(top)
    for name, (mesh, col) in fixed.items():
        sc.add(name, mesh, col, "amr", specular=0.4)
    for name, (mesh, col) in movers.items():
        sc.add(name, mesh, col, "atc pusher", specular=0.3)
    sc.parent["atc pusher"] = "amr"
    sc.gmat["atc pusher"] = np.eye(4)
    # three heads: head 1 on the brush (sitting in the rest's pocket), heads 2 and 3 in the magazine behind it
    for k in range(3):
        grp = f"atc head{k + 1}"
        for name, (mesh, col) in BR.head_meshes(str(k + 1)).items():
            sc.add(name, mesh, col, grp, specular=0.25)
        if k == 0:
            sc.parent[grp] = "atc brush"
            sc.gmat[grp] = np.eye(4)
        else:
            sc.parent[grp] = "amr"
            sc.gmat[grp] = BR.head_slot_local(k, top)
    sc.add("tc brackets", bracket_meshes(), (0.30, 0.32, 0.36), "amr", specular=0.3)
    sc.add("tc fork", TC.mesh("lid_fork"), TC.ALU, "tc fork", specular=0.4)
    sc.parent["tc fork"] = "amr"
    sc.gmat["tc fork"] = T(FORK_AT) @ R((0, 0, 1), FORK_YAW)
    add_socket_parts(sc, "tc lid", "lid", TC.ALU)
    sc.add("tc lid valve", TC.lid_valve_mesh(), (0.78, 0.66, 0.32), "tc lid", specular=0.5)
    sc.parent["tc lid"] = "tc fork"
    sc.gmat["tc lid"] = np.eye(4)
    sc.add("tc rest", TC.mesh("rest_stand"), (0.35, 0.36, 0.38), "tc rest", specular=0.3)
    sc.parent["tc rest"] = "amr"
    sc.gmat["tc rest"] = T(REST_AT) @ R((0, 0, 1), REST_YAW)
    # the clean pot on it, its collar turned so that the tool takes it at PSI_REST (collar = yaw + 22.5)
    add_pot(sc, "tc pot2", "tc rest", T((0.0, 0.0, -TC.POT_BOTTOM)), PSI_REST - TC.NOTCH0, powder=False)
    # PR 647's fingertips, in a stand where the open 2F-85 pointing down takes them (FingerSet: they ride on its
    # fingertips once fitted, as chapter 5's specimen fingers do)
    tips_tcp = P.tcp_frame((TIPS_AT[0], TIPS_AT[1], 0.0), (0.0, 0.0, -1.0), TIPS_SPIN)
    G_open = UA.gripper_fk(TC.C_OPEN)
    reach = TC.Z_AX + 19.0                              # tool0 to the fingertips' far ends (PR 647's y_front 19)
    tool0_z = top + 12.0 + reach
    tips_tcp[2, 3] = tool0_z - UA.TCP_MM
    F_tool0 = tips_tcp @ T((0.0, 0.0, -UA.TCP_MM))
    sc.add("tcf stand", tips_stand_meshes(F_tool0), (0.30, 0.32, 0.36), "amr", specular=0.3)
    sc.parent["tcf"] = "amr"
    sc.gmat["tcf"] = T((TIPS_AT[0], TIPS_AT[1], top))
    tcf_parts = {}
    for tip, mesh in TC.fingertip_meshes().items():
        grp = f"tcf_{tip}"
        sc.add(f"tcf {tip}", mesh, (0.66, 0.70, 0.78), grp, specular=0.5)
        sc.parent[grp] = "tcf"
        sc.gmat[grp] = np.linalg.inv(T((TIPS_AT[0], TIPS_AT[1], top))) @ F_tool0 @ G_open[tip]
        tcf_parts[tip] = grp
    fs = RB.FingerSet(rb, "tcf", tcf_parts)
    AB.mir_at(ma, A_LEFT)
    if __import__("os").environ.get("ATOM_COMBINED_AUDIT") and not (PREVIEW or AUDIT):
        import collide                      # the ARM_AUDIT=1 checks run alongside the render: one pass for both
        sc.auditor = collide.Auditor(sc)
        sc.frame_hooks.append(sc.auditor)

    def rows(**kw):
        base = dict(Chamber="vented, open, cold", Pot=None, Collar=None, Lid=None, Arm=None)
        base.update(kw)
        AB.caption_rows(sc, **base)

    CAM_DOOR = AB.cam((-950, -1550, 1700), (-250, -100, 850))
    CAM_IN = AB.cam((120, -1350, 950), (110, 0, 640))       # the chamber's front half cut away (set_cut) to see in
    CAM_WIDE = AB.cam((1500, -2700, 1700), (350, -500, 500))
    CAM_END = AB.cam((-1500, -2400, 1450), (60, -520, 520))  # the cup on the machine and the lidded pot on the MiR
    sc.cam = CAM_DOOR

    # ---------------------------------------------------------------- 1. the state
    def L(p_local):
        """A MiR250 1-local point -> the world (labels, cameras)."""
        return ma.world(np.asarray(p_local, float))

    def mir_cam(eye_local, at_local):
        return [tuple(L(eye_local)), tuple(L(at_local)), (0, 0, 1)]

    zr = top + BR.REST_DZ                                   # the resting shaft's axis
    CAM_GRIP = mir_cam((-520.0, -690.0, zr + 300.0), (-230.0, -190.0, zr - 15.0))     # the grip on its rest
    CAM_REST = mir_cam((150.0, -1100.0, zr + 450.0), (150.0, -190.0, zr))               # the whole brush, the pocket
    CAM_STATION = mir_cam((600.0, -700.0, zr + 380.0), (350.0, -130.0, zr + 40.0))     # the can and its bar
    rows(Pot="locked on, full", Collar="locked (45 deg)", Lid="clean, in the fork on MiR250 1", Arm="parked",
         Brush="on its rest, a fresh head on")
    cap1 = ("After the run: cold, vented (Pressure Control off, Vent Valve), the door's two clamps swung off, then the "
            "door opened (178_sop After a run; T2 39:00). Paper under the opening catches what falls (DAL SOP 1). "
            "Under the cone: DAL's twist-collar cup (PR 647), its pot locked on.")
    sc.step("1/8", cap1, 2.4, None, hold=1.2,
            labels=[("powder on the cone, bowl, view port", tuple(AB.W((80, -40, 640))), (0.62, 0.20)),
                    ("anti-static brush on its rest, a fresh head on (ours)", tuple(L((40.0, -190.0, zr + 20.0))),
                     (0.10, 0.62)),
                    ("twist-collar cup (DAL PR 647)", tuple(AB.W((CX, -60.0, 170.0))), (0.70, 0.62))])

    # ---------------------------------------------------------------- 2. the brush
    brush_w = sc.world("atc brush")
    pre = T((0, 0, 120)) @ brush_w
    rows(Arm="takes the brush")
    cap2 = ("The arm takes the brush by its grip (ours): a square block between two collars. Flat pads on flat faces "
            "can't turn on it, and the collars, 1 mm clear of the fingertips, stop it sliding along the fingers or "
            "pivoting out of them. On its rest it lies one way only: two V-blocks, and a fin under the shaft in a slot.")
    sc.step("2/8", cap2, 2.4, AB.both(rb.joint_to(Tw=pre), rb.grip_to(0.3)), hold=0.05, cam_to=CAM_GRIP,
            labels=[("square grip between two collars (ours)", tuple(L((BR.REST[0], BR.REST[1], zr + 22.0))),
                     (0.08, 0.20)),
                    ("fin in the rest's slot: one way only", tuple(L((-200.0, -190.0, zr - 28.0))), (0.08, 0.74)),
                    ("V-blocks", tuple(L((-190.0, -170.0, zr - 12.0))), (0.66, 0.78))])
    sc.step("2/8", cap2, 0.8, rb.line_to(brush_w), hold=0.05)
    sc.step("2/8", cap2, 0.4, rb.grip_to(LT.close_for_gap(BR.GRIP_CLOSE_GAP)), hold=0.8)
    rb.grasp("atc brush")
    f_lift = rb.line_to(pre)
    feed0 = {k: sc.gmat[f"atc head{k}"].copy() for k in (2, 3)}

    def lift_feed(u):
        f_lift(u)
        w = window(u, 0.5, 1.0)
        for k in (2, 3):
            sc.gmat[f"atc head{k}"] = T((0.0, BR.POCKET_PITCH * w, 0.0)) @ feed0[k]
        sc.gmat["atc pusher"] = T((0.0, BR.POCKET_PITCH * w, 0.0))
    cap2b = ("It lifts the brush out with a fresh head on: one head per run (ours). Its spring slides the magazine's "
             "next head into the rest's pocket, ready for the end of this run.")
    rows(Brush="fresh head on; the next one in the pocket")
    sc.step("2/8", cap2b, 1.8, lift_feed, hold=0.5, cam_to=CAM_REST,
            labels=[("fresh head: orange ferrule on a spring-detent spigot", tuple(L((360.0, -190.0, zr + 150.0))),
                     (0.62, 0.20)),
                    ("magazine, spring-fed (ours)", tuple(L((360.0, -300.0, zr + 10.0))), (0.70, 0.66))])

    def tcp_for_tip(p_model, handle, bristles):
        """The TCP pose putting the bristle tips at model point p, the handle along `handle` (grip to head), the
        bristles pointing along `bristles` (tool -x)."""
        y = np.asarray(handle, float)
        y /= np.linalg.norm(y)
        x = -np.asarray(bristles, float)
        x = x - y * (x @ y)
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        Mx = np.eye(4)
        Mx[:3, 0], Mx[:3, 1], Mx[:3, 2] = x, y, z
        Mx[:3, 3] = AB.W(p_model) - Mx[:3, :3] @ BRUSH_TIP
        return Mx

    # strokes: down the cone (the 45 deg underside) to the outlet, round the bowl, round the view port's glass
    hy = np.array([0.624, 0.078, -0.778])              # the handle in through the door, steep enough to clear its sill
    #                                                    (round 12's (0.56, 0.12, -0.82) put the gripper's left finger
    #                                                    on the furnace's underside at the end of the last stroke)
    nz = np.array([-0.83, 0.0, -0.56])                 # the bristles onto the 45 deg cone
    cone = []
    for yy in (-30.0, 15.0, 60.0):
        for xx in (-40.0, 150.0):
            cone.append(tcp_for_tip((xx, yy, M.chamber_floor(xx) + 9.0), hy, nz))
    hb = np.array([0.747, 0.10, -0.665])               # the handle to the bowl: the flattest that clears the sill
    # round the bowl on a 12 mm circle centred 20 mm short of the outlet's axis, the bristles' tips at 448: round 12's
    # circle (18 mm about CX - 6, the tips at 441) put the gripper's left finger 25 mm into the door's edge on its far
    # side, and the bristles on the bowl's rim
    bowl = [tcp_for_tip((CX - 20 + 12 * math.cos(a), 12 * math.sin(a), 448.0), hb, (-0.665, 0.0, -0.747))
            for a in np.linspace(math.pi, 3 * math.pi, 13)]
    entry = tcp_for_tip((-60.0, 0.0, 860.0), hy, nz)
    rows(Arm="brushing", Brush="in use")
    cap3 = ("It brushes the powder down the cone into the pot, then round the catch bowl, in a circle (178_sop "
            "After a run 2; T2 43:37, T4 08:47). The view port is not brushed here: from the door the grip meets the "
            "stack on the open door.")
    # round 15 (PR #318): from A_LEFT's new spot (70 mm further forward, off the vacuum pump) the nearest clear branch
    # at the entry ended the bowl's circle with the forearm on MiR250 1's cabinet: take the branch that is clear down
    # the whole path (alloy_atomize.path_branch, as chapter 2's tong)
    q_entry = AA.path_branch(rb, sc, [entry] + cone + bowl, rb.close)
    sc.step("3/8", cap3, 2.4, AB.both(rb.joint_to(q1=q_entry), lambda u: AA.set_cut(sc, u, AA.CH_G)), hold=0.05,
            cam_to=CAM_IN)
    f_cone = AA.follow(rb, [entry] + cone)

    def bristles(f):                                  # the head's bristles take on the run's dust as it brushes
        sc.color["atc head1 bristles"] = mix(BR.BRISTLE_NEW, BR.BRISTLE_USED, f)

    def brush_cone(u):
        f_cone(u)
        sc.alpha["atc dust cone"] = 1.0 - window(u, 0.15, 1.0)
        bristles(0.6 * window(u, 0.1, 1.0))
    sc.step("3/8", cap3, 4.5, brush_cone, hold=0.05)
    f_bowl = AA.follow(rb, [cone[-1]] + bowl)

    def brush_bowl(u):
        f_bowl(u)
        sc.alpha["atc dust bowl"] = 1.0 - window(u, 0.2, 1.0)
        bristles(0.6 + 0.4 * window(u, 0.1, 1.0))
    sc.step("3/8", cap3, 3.6, brush_bowl, hold=0.05)
    sc.step("3/8", cap3, 1.6, rb.joint_to(Tw=entry), hold=0.05)

    # ---------------------------------------------------------------- 4. the used head off, a fresh one on
    Wm = sc.world("amr")                              # MiR250 1 stays put until step 5

    def strip_w(dx=0.0, dz=0.0):
        return Wm @ BR.strip_pose_local(top, dx, dz)

    def rest_w(dx=0.0, dz=0.0):
        return Wm @ BR.rest_pose_local(top, dx=dx, dz=dz)

    def checkers_reread():
        """What the arm holds changed under the same name (a head on or off the brush): the checkers re-read it."""
        chks = [rb._checker]
        for aud in (getattr(sc, "auditor", None), sc.__dict__.get("inline_auditor")):
            if aud is not None:
                chks += list(getattr(aud, "checkers", {}).values())
        for chk in chks:
            if chk is not None:
                chk.held_group = None

    cx_c, cy_c = BR.CAN_C
    can_lbl = tuple(L((cx_c + 20.0, cy_c + 40.0, top + BR.CAN_H - 10.0)))
    cap4 = ("The used head goes into a grounded waste can on MiR250 1 (ours). The shaft drops into the slot of a "
            "stripper bar across the can's mouth and pulls back: the bar holds the head's orange ferrule, the head "
            "comes off the spigot's spring detent and falls into the can, with this run's powder on it.")
    rows(Arm="the used head off", Brush="dusty head: into the waste")
    # round 15 (PR #318): with the base cameras' mast back on the MiR's back-left corner, the branch picked at the
    # stripper put wrist 1 into the mast as the shaft pulled back (the r15 render stopped here); take the branch that is
    # clear through the drop, the pull and the lift (alloy_atomize.path_branch), and the same for the rest below
    q_strip = AA.path_branch(rb, sc, [strip_w(dz=60.0), strip_w(), strip_w(dx=-BR.STRIP_PULL),
                                      strip_w(dx=-BR.STRIP_PULL, dz=60.0)], rb.close)
    sc.step("4/8", cap4, 2.8, AB.both(rb.joint_to(q1=q_strip), lambda u: AA.set_cut(sc, 1.0 - u, AA.CH_G)),
            hold=0.05, cam_to=CAM_STATION,
            labels=[("waste can, bonded to the MiR (ours)", can_lbl, (0.72, 0.70)),
                    ("stripper bar", tuple(L((BR.BAR_X[1], cy_c - 30.0, top + BR.STRIP[2] + 20.0))), (0.70, 0.30))])
    sc.step("4/8", cap4, 1.0, rb.line_to(strip_w()), hold=0.1)
    pull = rb.line_to(strip_w(dx=-BR.STRIP_PULL))
    off_at = 3.0 / BR.STRIP_PULL                      # the ferrule meets the bar 3 mm into the pull
    st_h = {"off": False}

    def strip(u):
        if u >= off_at and not st_h["off"]:
            pull(off_at)                              # the head comes off exactly where the bar stops it
            W1 = sc.world("atc head1")
            sc.parent.pop("atc head1", None)
            sc.gmat["atc head1"] = W1
            checkers_reread()
            st_h["off"] = True
        pull(u)
    sc.step("4/8", cap4, 1.4, strip, hold=0.1)
    W_off = sc.world("atc head1")
    drop = BR.STRIP[2] - BR.BLOCK["z"][1] - 1.5        # its block's end down onto the can's floor

    def fall(u):
        sc.gmat["atc head1"] = T((0.0, 0.0, -drop * u * u)) @ W_off
    sc.step("4/8", cap4, 0.6, fall, hold=0.3)
    Wh = sc.world("atc head1")
    sc.parent["atc head1"] = "amr"
    sc.gmat["atc head1"] = AA.inv(sc.world("amr")) @ Wh
    sc.step("4/8", cap4, 0.8, rb.line_to(strip_w(dx=-BR.STRIP_PULL, dz=60.0)), hold=0.05)
    cap4b = (f"A fresh head on: the headless shaft goes down onto its rest {BR.PUSH:.0f} mm short and pushes along its "
             "axis onto the head waiting in the pocket, until the detent clicks. One head per run, so no bristle "
             "that touched this alloy touches the next, and nothing is washed: an ultrasonic IPA bath would put "
             "reactive fines in a solvent, needs drying, and can't show the bristles' roots are clean.")
    rows(Arm="a fresh head on", Brush="headless, to its rest")
    q_rest = AA.path_branch(rb, sc, [rest_w(dx=-BR.PUSH, dz=60.0), rest_w(dx=-BR.PUSH), rest_w(dx=-BR.PUSH_SHORT),
                                     T((0, 0, 120)) @ rest_w(dx=-BR.PUSH_SHORT)], rb.close)
    sc.step("4/8", cap4b, 2.6, rb.joint_to(q1=q_rest), hold=0.05, cam_to=CAM_REST,
            labels=[("next head, in the rest's pocket", tuple(L((360.0, -190.0, zr + 10.0))), (0.66, 0.24))])
    sc.step("4/8", cap4b, 1.0, rb.line_to(rest_w(dx=-BR.PUSH)), hold=0.1)
    sc.step("4/8", cap4b, 1.4, rb.line_to(rest_w(dx=-BR.PUSH_SHORT)), hold=0.3)
    Wh2 = sc.world("atc head2")
    sc.parent["atc head2"] = "atc brush"
    sc.gmat["atc head2"] = AA.inv(sc.world("atc brush")) @ Wh2
    checkers_reread()
    rows(Brush="on its rest, a fresh head on")
    rb.release("amr")
    sc.step("4/8", cap4b, 0.4, rb.grip_to(0.3), hold=0.05)
    sc.step("4/8", cap4b, 0.7, rb.line_to(T((0, 0, 120)) @ rest_w(dx=-BR.PUSH_SHORT)), hold=0.05)


    # ---------------------------------------------------------------- 5. the dust settles; PR 647's fingertips on
    def Ts_tips():
        return sc.world("amr") @ tips_tcp

    def take(g):
        """The fingertips have closed on group g: the arm holds g from here, and the fingertips ride on it."""
        rb.release(None)
        rb.grasp(g)
        rb.reparent("tcf", g)

    def give(g, parent):
        """g goes to `parent`; the arm holds the fingertips again."""
        rb.release(parent)
        rb.grasp("tcf")

    def clock(t0, t1, **kw):
        def up(u):
            rows(**dict(kw, Clock=f"{t0 + (t1 - t0) * u:4.0f} s of 60"))
        return up

    def cam_tips():
        return mir_cam((-130.0, -680.0, top + 640.0), (-270.0, 90.0, top + 70.0))
    CAM_TIPS = cam_tips()
    st5 = dict(Pot="locked, dust settling", Collar="locked (45 deg)", Lid="clean, in the fork on MiR250 1",
               Arm="fitting PR 647's fingertips")
    cap5 = ("The dust settles for a minute before anyone reaches in again (178_sop After a run 2; T2 50:32), the pot "
            "still locked and sealed on its O-ring. Meanwhile the arm fits PR 647's fingertips for the collar: here "
            "they slip over the 2F-85's own from a stand (ours; PR 647's option is a second 2F-85 on a tool changer).")
    Ts = Ts_tips()
    sc.step("5/8", cap5, 2.0, AB.both(rb.joint_to(Tw=T((0.0, 0.0, 90.0)) @ Ts), rb.grip_to(TC.C_OPEN),
                                      clock(0, 20, **st5)), hold=0.05, cam_to=CAM_TIPS,
            labels=[("PR 647's fingertips, in their stand (stand ours)", tuple(L((TIPS_AT[0], TIPS_AT[1], top + 40.0))),
                     (0.10, 0.70))])
    sc.step("5/8", cap5, 0.9, AB.both(rb.line_to(Ts), clock(20, 32, **st5)), hold=0.05)
    rb.grasp("tcf")
    fs.on = True
    sc.step("5/8", cap5, 0.8, AB.both(rb.line_to(T((0.0, 0.0, 90.0)) @ Ts), clock(32, 42, **st5)), hold=0.05,
            labels=[])
    st5["Arm"] = "PR 647's fingertips on"
    sc.cam = list(CAM_END)      # a cut: parking, the upper arm passes right in front of the fingertips' camera
    sc.step("5/8", cap5, 1.6, AB.both(rb.joint_to(np.radians(AA.A.PARK_DEG)), clock(42, 60, **st5)), hold=0.3)
    rows(Pot="locked, settled", Collar="locked (45 deg)", Lid="clean, in the fork on MiR250 1",
         Arm="parked, PR 647's fingertips on")
    drive, secs = AB.mir_drive(ma, A_CUP)
    sc.step("5/8", "MiR250 1 drives round to the front of the cup.", secs, drive, hold=0.2, cam_to=CAM_END)

    # ---------------------------------------------------------------- 6. the pot unlocked and slid out
    S_m = sc.world("tc adapter")                          # PR 647's frame at the adapter, world

    def TCPm(psi, S=None, dy=0.0, dz=0.0, back=0.0, low=0.0):
        """The TCP for PR 647's grip: its fingertips' mid-plane on the pot's axis at frame S (default the adapter),
        the tool's yaw psi there (twist_cup.grasp_frame), the pot dz over seated, dy along S's y, `back` mm back
        along the approach, `low` mm under the collar."""
        return TC.tcp_for(TC.grasp_frame(S_m if S is None else S, psi, dy, dz, back, low))

    def dz_t(phi):
        """The pot's height over seated as its collar turns: on the helix, the dwell, then 1 mm down into the notch,
        hanging on the pins there (twist_cup.SEATED_HANG)."""
        return TC.pot_dz(phi) - TC.SEATED_HANG * float(np.clip((phi - 42.03) / 2.97, 0.0, 1.0))

    hang = -TC.SEATED_HANG
    # the 2F-85's linkage swings its fingertips 2.4 mm back along the approach as it opens from PR 647's 79 mm gap to
    # its 85: while open at the collar, the tool goes that much further in, so the ribs stay over the notches
    FWD = float(UA.gripper_fk(TC.C_CLOSED)["left_finger_tip"][2, 3] - UA.gripper_fk(TC.C_OPEN)["left_finger_tip"][2, 3])
    psiL = TC.psi_for_twist(TC.TWIST)                       # 22.5: the tool's yaw on a locked collar
    psiH = TC.psi_for_twist(0.0)                            # -22.5: on a collar at home
    CAM_CUP = AB.cam((-330.0, -470.0, 360.0), (288.0, -70.0, 150.0))
    CAM_CUP_LS = AB.cam((-430.0, -160.0, 270.0), (288.0, -40.0, 150.0))      # from the left: the tool sweeps the front
    CAM_SLIDE = AB.cam((-420.0, -980.0, 640.0), (288.0, -200.0, 180.0))
    AA.set_cut(sc, 0.0, AA.CH_G)
    st6 = dict(Pot="locked on, full", Collar="locked (45 deg)", Vented="yes (pressure switch)",
               Pot_temp="54 C at its bottom: under 60", Arm="to the cup")
    rows(**st6)
    cap6 = ("The collar is turned only when both interlocks pass (PR 647): the chamber vented (a pressure switch) and "
            "the pot's bottom under 60 C. The fingertips go in open and 4.5 mm low, touch off up under the collar and "
            "close: a ledge under it, a rib in one of its notches.")
    sc.step("6/8", cap6, 2.8, AB.both(rb.joint_to(Tw=TCPm(psiL, dz=hang, back=TC.TOOL_IN, low=TC.ENGAGE)),
                                      rb.grip_to(TC.C_OPEN)), hold=0.1, cam_to=CAM_CUP,
            labels=[("adapter on the cone's KF-50 flange (PR 647)", tuple(AB.W((CX - 40.0, -40.0, 205.0))),
                     (0.08, 0.18)),
                    ("collar, bronze: turned 45 deg to lock", tuple(AB.W((CX - 50.0, -30.0, 172.0))), (0.08, 0.80)),
                    ("pot, steel, full of powder", tuple(AB.W((CX + 40.0, -40.0, 90.0))), (0.70, 0.82))])
    sc.step("6/8", cap6, 1.1, rb.line_to(TCPm(psiL, dz=hang, low=TC.ENGAGE, back=-FWD)), hold=0.05)
    sc.step("6/8", cap6, 0.5, rb.line_to(TCPm(psiL, dz=hang, back=-FWD)), hold=0.05)
    sc.step("6/8", cap6, 0.4, AB.both(rb.line_to(TCPm(psiL, dz=hang)), rb.grip_to(TC.C_CLOSED)), hold=0.3)
    take("tc pot1")
    phis = np.linspace(TC.TWIST, 0.0, 46)
    f_un = AA.follow(rb, [TCPm(TC.psi_for_twist(p), dz=dz_t(p)) for p in phis])
    st6.update(Arm="turning the collar")

    def unlock(u):
        f_un(u)
        p = TC.TWIST * (1.0 - u)
        rows(**dict(st6, Collar=f"{p:4.1f} deg" + (": out of its notch" if 40 < p < 44 else ""),
                    Torque="3.7 N m greased, 8.9 dry; the arm stops at 9"))
    cap6b = ("It turns the collar back 45 deg: up 1 mm out of its notch, then down the three helical slots, the pot "
             "following them 6 mm down (3.7 N m greased, 8.9 dry; PR 647). The arm's limit is 9 N m.")
    sc.step("6/8", cap6b, 2.8, unlock, hold=0.3, cam_to=CAM_CUP_LS)     # a camera on the right flew through the arm
    st6.update(Pot="unlocked", Collar="home (0 deg)", Arm="sliding the pot out", Torque=None)
    rows(**st6)
    cap6c = ("It lowers the pot 18.5 mm, out of the socket and off the pins, and slides it out to the front between "
             "the base frame's rails. From here the pot is open: no valve, until the lid is on.")
    sc.step("6/8", cap6c, 0.8, rb.line_to(TCPm(psiH, dz=-TC.DROP)), hold=0.05)
    t_open = {"t": 0.0}

    tilt = {}

    def tilt_of(g):
        """How far group g's axis is off vertical (deg), kept as the largest seen per group."""
        z = sc.world(g)[:3, 2]
        a = math.degrees(math.acos(max(-1.0, min(1.0, float(z[2])))))
        tilt[g] = max(tilt.get(g, 0.0), a)

    path = {"mm": 0.0, "at": None}

    def opened(secs, f):
        t0 = t_open["t"]
        t_open["t"] += secs

        def up(u):
            f(u)
            tilt_of("tc pot1")
            p = sc.world("tc pot1")[:3, 3]                  # the open pot's path, for the notes
            if path["at"] is not None:
                path["mm"] += float(np.linalg.norm(p - path["at"]))
            path["at"] = p
            rows(**dict(st6, Open_pot=f"{t0 + secs * u:4.1f} s in the clip"))
        return up
    sc.step("6/8", cap6c, 1.6, opened(1.6, rb.line_to(TCPm(psiH, dy=TC.PULL_OUT_Y, dz=-TC.DROP))), hold=0.1,
            cam_to=CAM_SLIDE)

    # ---------------------------------------------------------------- 7. to the lid fork, the lid locked on
    S_f = sc.world("tc lid")
    lift = T((0.0, 0.0, 260.0)) @ TCPm(psiH, dy=TC.PULL_OUT_Y, dz=-TC.DROP)
    F0 = TCPm(psiH, S=S_f, dz=-TC.DROP, back=150.0)
    CAM_FORK = mir_cam((-1050.0, -520.0, 1250.0), (-470.0, 110.0, 930.0))
    st7 = dict(st6, Pot="open, full", Arm="carrying the pot")
    cap7 = ("It carries the open pot to the lid fork on its MiR250, upright and short (PR 647: about 3 m and 15-20 s "
            "from its cart; ours is closer). Argon is 1.4 times as dense as air, so the pot's top layer is what air "
            "reaches first.")
    sc.step("7/8", cap7, 1.0, opened(1.0, rb.line_to(lift)), hold=0.05)
    sc.step("7/8", cap7, 2.6, opened(2.6, level_move(rb, F0)), hold=0.05, cam_to=CAM_FORK,
            labels=[("lid fork with a clean lid (PR 647), on a bracket (ours)", tuple(L((FORK_AT[0], FORK_AT[1] + 60.0,
                                                                                         FORK_AT[2] + 10.0))),
                     (0.06, 0.16)),
                    ("rest stand with a clean pot (PR 647)", tuple(L((REST_AT[0], REST_AT[1] - 40.0,
                                                                      REST_AT[2] + 120.0))), (0.66, 0.80))])
    sc.step("7/8", cap7, 1.0, opened(1.0, rb.line_to(TCPm(psiH, S=S_f, dz=-TC.DROP))), hold=0.05)
    sc.step("7/8", cap7, 0.6, opened(0.6, rb.line_to(TCPm(psiH, S=S_f, dz=TC.pot_dz(0.0)))), hold=0.05)
    f_lk = AA.follow(rb, [TCPm(TC.psi_for_twist(p), S=S_f, dz=dz_t(p)) for p in phis[::-1]])
    st7["Arm"] = "locking the lid on"
    cap7b = ("Up into the lid's socket, and the same collar turned 45 deg locks the lid on: the helix draws it up, then "
             "1 mm down into the notch. Then a person purges it with argon through the lid's check valve (that fitting "
             "isn't designed yet).")

    def lock_lid(u):
        p = TC.TWIST * u
        f_lk(u)
        t = t_open["t"] + 2.4 * u
        rows(**dict(st7, Collar=f"{p:4.1f} deg", Open_pot=f"{t:4.1f} s in the clip" if p < 44.9 else
                    f"closed after {t:4.1f} s in the clip"))
    sc.step("7/8", cap7b, 2.4, lock_lid, hold=0.3,
            labels=[("check valve: a person purges with argon (ours: not designed yet)",
                     tuple(L((FORK_AT[0], FORK_AT[1], FORK_AT[2] + 30.0))), (0.56, 0.14))])
    t_closed = t_open["t"] + 2.4
    st7.update(Pot="lidded, in the fork", Collar="locked (45 deg)", Lid="on the full pot",
               Open_pot=f"{t_closed:4.1f} s in the clip", Arm="letting go")
    rows(**st7)
    give("tc pot1", "tc lid")
    sc.step("7/8", cap7b, 0.4, AB.both(rb.line_to(TCPm(psiL, S=S_f, dz=hang, back=-FWD)), rb.grip_to(TC.C_OPEN)),
            hold=0.05)
    sc.step("7/8", cap7b, 0.5, rb.line_to(TCPm(psiL, S=S_f, dz=hang, low=TC.ENGAGE, back=-FWD)), hold=0.05)
    sc.step("7/8", cap7b, 0.8, rb.line_to(TCPm(psiL, S=S_f, dz=hang, low=TC.ENGAGE, back=TC.TOOL_IN)), hold=0.1)

    # ---------------------------------------------------------------- 8. the clean pot on
    S_r = sc.world("tc rest") @ T((0.0, 0.0, -TC.POT_BOTTOM))     # the clean pot's seated frame, on the rest stand
    st8 = dict(Pot="clean, on the rest stand", Collar="home (0 deg)", Lid="on the full pot, in the fork",
               Arm="to the clean pot")
    rows(**st8)
    cap8 = ("A clean pot comes off the rest stand on the same MiR250, its collar already turned to home (ours: a person "
            "loads it so).")
    CAM_REST2 = mir_cam((-1000.0, -700.0, 1150.0), (-480.0, 20.0, 900.0))
    sc.step("8/8", cap8, 1.6, rb.joint_to(Tw=TCPm(PSI_REST, S=S_r, back=TC.TOOL_IN, low=TC.ENGAGE)), hold=0.05,
            cam_to=CAM_REST2)
    sc.step("8/8", cap8, 0.9, rb.line_to(TCPm(PSI_REST, S=S_r, low=TC.ENGAGE, back=-FWD)), hold=0.05)
    sc.step("8/8", cap8, 0.4, rb.line_to(TCPm(PSI_REST, S=S_r, back=-FWD)), hold=0.05)
    sc.step("8/8", cap8, 0.4, AB.both(rb.line_to(TCPm(PSI_REST, S=S_r)), rb.grip_to(TC.C_CLOSED)), hold=0.2)
    take("tc pot2")
    sc.step("8/8", cap8, 0.7, rb.line_to(T((0.0, 0.0, 80.0)) @ TCPm(PSI_REST, S=S_r)), hold=0.05)
    sc.step("8/8", cap8, 0.9, rb.line_to(T((0.0, 0.0, 80.0)) @ TCPm(PSI_REST, S=S_r, back=220.0)), hold=0.05)
    sc.step("8/8", cap8, 0.8, rb.line_to(T((0.0, 0.0, 300.0)) @ TCPm(PSI_REST, S=S_r, back=220.0)), hold=0.05)
    st8.update(Pot="clean, to the cone", Arm="carrying the clean pot")
    rows(**st8)
    print(f"{NAME}: the open pot's largest tilt from vertical while carried {tilt.get('tc pot1', 0.0):.1f} deg; "
          f"its path from the socket to under the lid {path['mm'] / 1000:.2f} m", flush=True)
    cap8b = ("It puts the clean pot on the way the full one came off: slid in under the socket, pushed up 12.5 mm onto "
             "the pins and turned 45 deg until it drops into the notches. The \"locked\" sensor (an inductive switch "
             "on one of the collar's screws) confirms it.")
    sc.cam = list(CAM_SLIDE)    # a cut: a move from CAM_REST2 passed the MiR's cabinet end at arm's length
    sc.step("8/8", cap8b, 2.6, level_move(rb, T((0.0, 0.0, 260.0)) @ TCPm(psiH, dy=TC.PULL_OUT_Y, dz=-TC.DROP)),
            hold=0.05)
    sc.step("8/8", cap8b, 1.0, rb.line_to(TCPm(psiH, dy=TC.PULL_OUT_Y, dz=-TC.DROP)), hold=0.05)
    sc.step("8/8", cap8b, 1.6, rb.line_to(TCPm(psiH, dz=-TC.DROP)), hold=0.05, cam_to=CAM_CUP)
    sc.step("8/8", cap8b, 0.7, rb.line_to(TCPm(psiH, dz=TC.pot_dz(0.0))), hold=0.05)
    f_on = AA.follow(rb, [TCPm(TC.psi_for_twist(p), dz=dz_t(p)) for p in phis[::-1]])
    st8.update(Arm="locking the clean pot on")

    def lock_on(u):
        p = TC.TWIST * u
        f_on(u)
        rows(**dict(st8, Collar=f"{p:4.1f} deg", Locked="yes (inductive sensor)" if p > 44.9 else "no"))
    sc.step("8/8", cap8b, 2.4, lock_on, hold=0.3, cam_to=CAM_CUP_LS)
    st8.update(Pot="clean, locked on", Collar="locked (45 deg)", Locked="yes (inductive sensor)",
               Arm="letting go")
    rows(**st8)
    give("tc pot2", "tc adapter")
    sc.step("8/8", cap8b, 0.4, AB.both(rb.line_to(TCPm(psiL, dz=hang, back=-FWD)), rb.grip_to(TC.C_OPEN)), hold=0.05)
    sc.step("8/8", cap8b, 0.5, rb.line_to(TCPm(psiL, dz=hang, low=TC.ENGAGE, back=-FWD)), hold=0.05)
    sc.step("8/8", cap8b, 0.9, rb.line_to(TCPm(psiL, dz=hang, low=TC.ENGAGE, back=TC.TOOL_IN)), hold=0.1)
    st8["Arm"] = "putting PR 647's fingertips back"
    rows(**st8)
    cap8c = "The fingertips go back in their stand, and the arm parks."
    Ts = Ts_tips()
    # from the MiR250's -x end: from cam_tips()'s side, the elbow hid the stand
    CAM_TIPS2 = mir_cam((-1000.0, -150.0, top + 700.0), (-270.0, 90.0, top + 60.0))
    sc.cam = list(CAM_TIPS2)    # a cut: a move there from the cup passed the MiR's cabinet end too
    sc.step("8/8", cap8c, 2.6, rb.joint_to(Tw=T((0.0, 0.0, 90.0)) @ Ts), hold=0.05)
    sc.step("8/8", cap8c, 0.9, rb.line_to(Ts), hold=0.05)
    fs.on = False
    rb.release("amr")
    sc.step("8/8", cap8c, 0.8, rb.line_to(T((0.0, 0.0, 90.0)) @ Ts), hold=0.05)
    st8["Arm"] = "parked"
    rows(**st8)
    sc.step("8/8", cap8c, 1.6, rb.joint_to(np.radians(AA.A.PARK_DEG)), hold=0.2, cam_to=CAM_END)
    held = TC.MASS["pot_empty"] + 1.6
    capN = (f"Mass: the pot {TC.MASS['pot_empty']:g} kg empty with its collar, plus 0.14-1.6 kg of powder, so up to "
            f"{held:.1f} kg in the 2F-85 (a shape hold, its form-fit rating {GRIPPER_PAYLOAD:g} kg) and with PR 647's "
            f"fingertips well under the UR10e's {UR10E_PAYLOAD:g} kg. The lidded pot rides on MiR250 1 to the sieve.")
    sc.step("8/8", capN, 0.5, None, hold=6.0)
    if not (PREVIEW or AUDIT):
        (OUT / "atom").mkdir(parents=True, exist_ok=True)
        (OUT / "atom" / "atom_container_mass.json").write_text(json.dumps(dict(
            source="digital-alloy-lab PR 647 (twist_cup.py)", pot_kg=TC.MASS["pot_empty"], powder_kg=[0.14, 1.6],
            held_max_kg=round(held, 2), gripper_form_fit_kg=GRIPPER_PAYLOAD, ur10e_kg=UR10E_PAYLOAD,
            open_pot_clip_s=round(t_closed, 1)), indent=1) + "\n")
    AB.finish(sc)
    if getattr(sc, "auditor", None) is not None and not AUDIT:
        sc.auditor.save()


if __name__ == "__main__":
    main()
