"""The UR10e's moves in S1-S3, run in MuJoCo on the Menagerie UR10e, -> arm_tracks.json (issue 577).

Input: the reference shots_program.Program.plan() writes to /tmp/vwork/arm_ref.json (30 frames a second; each move
planned against the vertical-lab scene with the repo's planner: every IK branch nearest first, the straight joint line
checked with FCL against the drawn meshes, RRT-Connect round anything it hits). Here each unit's arm follows that
reference in MuJoCo:

* the model is MuJoCo Menagerie's ``universal_robots_ur10e/ur10e.xml`` (its commit is recorded), with one change: the
  flange site ``attachment_site`` moved from y = 0.100 m to UR's d6 = 0.11655 m, so that the flange is where UR's
  published kinematics (and the repo's ur_arm.py) put it. Its base keeps Menagerie's quat (0 0 0 -1): with it,
  Menagerie's joint angles and the repo's agree to 0.0 deg and (after the site fix) under 0.01 mm;
* added for the checks: the MiR250 (800 x 580 x 300 mm), its cabinet and mounting plate (props.py's sizes), the floor,
  a box model of the Robotiq 2F-85 (body and two fingers whose spacing follows the grip) and the sample carrier when
  it is held;
* the six Menagerie actuators (position servos, kp 5000, kv 500, Menagerie's torque limits) track the reference with
  an inverse-dynamics feedforward (mj_inverse on the reference) and a velocity feedforward, 600 Hz; the joint angles
  are MuJoCo's, sampled at 30 fps;
* at a cut between shots (a unit jumps to its next station) the arm is set to the reference and starts at rest.

Checks, written into arm_tracks.json: MuJoCo contacts every simulation step (arm against itself, against the MiR,
cabinet and floor, the gripper and held carrier against the arm); joint limits; joint speeds against the UR10e's
rated speeds; the flange's agreement with ur_arm.fk; the tracking error at the tool. The scene itself (the Shuttles,
trays, machines, the other unit) is checked separately, on the rendered state, by the repo's FCL auditor
(collide.Auditor, round 11's rules; animatic.py's ``audit`` command).

    python3 arm_tracks.py            # /tmp/vwork/arm_ref.json -> arm_tracks.json
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parent
sys.path.insert(0, str(VL))
import ur_arm  # noqa: E402

MENAGERIE = Path("/tmp/menagerie_dl/mm")
UR = MENAGERIE / "universal_robots_ur10e"
REF = Path("/tmp/vwork/arm_ref.json")
OUT = HERE / "arm_tracks.json"
FPS = 30
SUB = 20                                     # simulation steps a frame: 600 Hz
D6 = 0.11655                                 # UR10e d6 (m)
RATED_DEG_S = [120.0, 120.0, 180.0, 180.0, 180.0, 180.0]   # UR10e data sheet: base and shoulder 120, the rest 180
JOINTS = ["shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint", "wrist_1_joint", "wrist_2_joint",
          "wrist_3_joint"]


def menagerie_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(MENAGERIE), "rev-parse", "HEAD"], capture_output=True,
                              text=True).stdout.strip() or "c78175e250ba36b0c131b8886bdce64eb77bb22a"
    except Exception:                         # noqa: BLE001
        return "c78175e250ba36b0c131b8886bdce64eb77bb22a"


def pad_x(c: float) -> float:
    """|x| (m) of a 2F-85 pad face at closure c (ur_arm's gripper model)."""
    px, pz = ur_arm._PAD
    G = ur_arm.gripper_fk(c)
    return float((G["left_finger_tip"] @ np.array([-px, 0, pz, 1.0]))[0]) / 1000.0


def build_xml(off: np.ndarray) -> str:
    """Menagerie's UR10e with the flange fixed, a 2F-85 box model and the carrier on the flange, on a MiR250 box.
    The world frame is the arm's root frame in the scene (the cabinet's top, 130 mm left of the MiR's centre)."""
    src = (UR / "ur10e.xml").read_text()
    src = src.replace('meshdir="assets"', f'meshdir="{UR / "assets"}"')
    assert '<site name="attachment_site" pos="0 0.1 0" quat="-1 1 0 0"/>' in src
    tcp = ur_arm.TCP_MM / 1000.0
    o = np.asarray(off, float)
    cz = (o[2, 3]) / 1000.0 + tcp                 # the carrier's underside along the flange's z (m)
    bw, bl, bh = 0.110, 0.170, 0.020
    gw, gl, gt = 0.050, 0.080, 0.066
    grip = f'''
                  <site name="attachment_site" pos="0 {D6} 0" quat="-1 1 0 0"/>
                  <body name="gripper" pos="0 {D6} 0" quat="-1 1 0 0">
                    <geom name="gr_body" type="box" size="0.030 0.0375 0.0505" pos="0 0 0.0505" rgba=".2 .2 .2 1"/>
                    <body name="finger_l" pos="0 0 0">
                      <joint name="finger_l" type="slide" axis="1 0 0" range="0 0.08" damping="5"/>
                      <geom name="gr_finger_l" type="box" size="0.006 0.012 0.0285" pos="0.006 0 0.141" rgba=".3 .3 .3 1"/>
                    </body>
                    <body name="finger_r" pos="0 0 0">
                      <joint name="finger_r" type="slide" axis="-1 0 0" range="0 0.08" damping="5"/>
                      <geom name="gr_finger_r" type="box" size="0.006 0.012 0.0285" pos="-0.006 0 0.141" rgba=".3 .3 .3 1"/>
                    </body>
                    <body name="carrier" pos="0 0 {cz:.5f}" quat="0 1 0 0">
                      <geom name="car_plate" type="box" size="{bw / 2} {bl / 2} {bh / 2}" pos="0 0 {bh / 2}" rgba=".24 .61 .91 1"/>
                      <geom name="car_grip" type="box" size="{gw / 2 - 0.001} {gl / 2} {(gt - bh) / 2}" pos="0 0 {bh + (gt - bh) / 2}" rgba=".2 .2 .2 1"/>
                    </body>
                  </body>'''
    src = src.replace('<site name="attachment_site" pos="0 0.1 0" quat="-1 1 0 0"/>', grip)
    # the MiR250, its cabinet and the mounting plate, in the arm's root frame (props.py: MIR, CAB_H, AMR_TOP; the
    # cabinet 40 mm in from the MiR's ends and 30 mm from its sides; the arm 130 mm left of the MiR's centre)
    mount = '''
    <geom name="floor" type="plane" size="5 5 0.1" pos="0 0 -0.800" rgba=".8 .8 .8 1"/>
    <geom name="mir" type="box" size="0.400 0.290 0.150" pos="0 -0.130 -0.650" rgba=".9 .9 .9 1"/>
    <geom name="cabinet" type="box" size="0.360 0.260 0.240" pos="0 -0.130 -0.260" rgba=".85 .85 .85 1"/>
    <geom name="plate" type="box" size="0.170 0.260 0.010" pos="0 -0.130 -0.010" rgba=".5 .5 .5 1"/>
    <body name="base" '''
    src = src.replace('<body name="base" ', mount, 1)
    act = '''
    <position name="finger_l" joint="finger_l" kp="2000" ctrlrange="0 0.08"/>
    <position name="finger_r" joint="finger_r" kp="2000" ctrlrange="0 0.08"/>
  </actuator>'''
    src = src.replace("</actuator>", act, 1)
    src = src.replace('<option integrator="implicitfast"/>',
                      f'<option integrator="implicitfast" timestep="{1.0 / (FPS * SUB):.8f}"/>')
    return src


def finger_q(c: float) -> float:
    """Each finger box's slide (m) from the centre line, so its inner face is where the pad's face is at closure c."""
    return max(0.0, pad_x(c))


def main():
    ref = json.loads(REF.read_text())
    off = np.asarray(ref["off"], float)
    xml = build_xml(off)
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    jid = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, j) for j in JOINTS]
    qadr = [m.jnt_qposadr[j] for j in jid]
    vadr = [m.jnt_dofadr[j] for j in jid]
    fl = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "finger_l")
    fr = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "finger_r")
    site = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "attachment_site")
    gname = {i: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, i) or f"geom{i}" for i in range(m.ngeom)}
    bname = {i: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, i) for i in range(m.nbody)}
    car_geoms = [i for i, n in gname.items() if n.startswith("car_")]
    world_geoms = {i for i in range(m.ngeom) if m.geom_bodyid[i] == 0}
    base_body = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "base")
    shoulder = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "shoulder_link")
    kp, kv = 5000.0, 500.0

    n = len(ref["shots"])
    out_units = []
    checks = dict(contacts=[], per_unit=[])
    for ui, U in enumerate(ref["units"]):
        qr = np.asarray(U["q"], float)                     # reference joints (rad), one row a frame
        gr = np.asarray(U["grip"], float)
        held = np.array([c["mode"] == "held" and c["unit"] == ui for c in ref["carrier"]])
        shots = ref["shots"]
        cut = np.zeros(n, bool)
        cut[0] = True
        base = np.asarray(U["base"], float)
        for f in range(1, n):
            jump = np.abs(qr[f] - qr[f - 1]).max() > math.radians(20.0) or \
                np.hypot(*(base[f, :2] - base[f - 1, :2])) > 300.0 or shots[f] != shots[f - 1] and (
                    np.abs(qr[f] - qr[f - 1]).max() > 1e-6 or np.abs(base[f] - base[f - 1]).max() > 1e-6)
            cut[f] = bool(jump)
        qdot_ref = np.zeros_like(qr)
        for f in range(1, n - 1):
            a = f - 1 if not cut[f] else f
            b = f + 1 if not cut[f + 1] else f
            if b > a:
                qdot_ref[f] = (qr[b] - qr[a]) * FPS / (b - a)
        qacc_ref = np.zeros_like(qr)
        for f in range(1, n - 1):
            a = f - 1 if not cut[f] else f
            b = f + 1 if not cut[f + 1] else f
            if b > a:
                qacc_ref[f] = (qdot_ref[b] - qdot_ref[a]) * FPS / (b - a)
        dinv = mujoco.MjData(m)
        q_out = np.zeros_like(qr)
        track_mm = np.zeros(n)
        contacts = []
        mujoco.mj_resetData(m, d)
        for f in range(n):
            if cut[f]:
                d.qpos[qadr] = qr[f]
                d.qvel[:] = 0.0
                d.qpos[m.jnt_qposadr[fl]] = d.qpos[m.jnt_qposadr[fr]] = finger_q(gr[f])
                mujoco.mj_forward(m, d)
            on = held[f]
            for g in car_geoms:
                m.geom_contype[g] = 1 if on else 0
                m.geom_conaffinity[g] = 1 if on else 0
            q_out[f] = d.qpos[qadr]             # the state at the frame's own time, before stepping on to the next
            f1 = min(f + 1, n - 1) if not (f + 1 < n and cut[f + 1]) else f
            for k in range(SUB):
                u = k / SUB
                q_t = qr[f] + (qr[f1] - qr[f]) * u
                v_t = qdot_ref[f] + (qdot_ref[f1] - qdot_ref[f]) * u
                d.ctrl[:6] = q_t + (kv / kp) * v_t
                fq = finger_q(gr[f] + (gr[f1] - gr[f]) * u)
                d.ctrl[6] = d.ctrl[7] = fq
                # feedforward from the controller's own model: inverse dynamics of the reference (gravity,
                # Coriolis, inertia, joint damping), the servos correcting what is left
                a_t = qacc_ref[f] + (qacc_ref[f1] - qacc_ref[f]) * u
                dinv.qpos[:] = d.qpos
                dinv.qpos[qadr] = q_t
                dinv.qvel[:] = 0.0
                dinv.qvel[vadr] = v_t
                dinv.qacc[:] = 0.0
                dinv.qacc[vadr] = a_t
                mujoco.mj_inverse(m, dinv)
                d.qfrc_applied[:] = 0.0
                d.qfrc_applied[vadr] = dinv.qfrc_inverse[vadr]
                mujoco.mj_step(m, d)
                for c in d.contact[:d.ncon]:
                    if c.dist > -0.001:
                        continue
                    g1, g2 = int(c.geom1), int(c.geom2)
                    b1, b2 = int(m.geom_bodyid[g1]), int(m.geom_bodyid[g2])
                    pair = tuple(sorted((gname[g1], gname[g2])))
                    # the arm's base sits on its plate, the shoulder over it: allowed, as the repo's audit allows
                    if {b1, b2} & {base_body} and (g1 in world_geoms or g2 in world_geoms):
                        continue
                    if {b1, b2} == {base_body, shoulder}:
                        continue
                    contacts.append(dict(frame=f, sub=k, pair=pair, depth_mm=round(-c.dist * 1000, 2)))
            fk = ur_arm.fk("ur10e", q_out[f])["tool0"]
            fr_ = ur_arm.fk("ur10e", qr[f])["tool0"]
            track_mm[f] = float(np.linalg.norm(fk[:3, 3] - fr_[:3, 3]))
        # flange agreement: MuJoCo's attachment site against ur_arm.fk, on the joints MuJoCo produced
        errs = []
        for f in range(0, n, 15):
            d.qpos[qadr] = q_out[f]
            mujoco.mj_kinematics(m, d)
            p = d.site_xpos[site] * 1000.0
            Rm = d.site_xmat[site].reshape(3, 3)
            F = ur_arm.fk("ur10e", q_out[f])["tool0"]
            ang = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(Rm.T @ F[:3, :3]) - 1) / 2))))
            errs.append((float(np.linalg.norm(p - F[:3, 3])), ang))
        errs = np.array(errs)
        # joint speeds (MuJoCo's joints), away from cuts
        qd = np.zeros_like(q_out)
        for f in range(1, n):
            if not cut[f]:
                qd[f] = (q_out[f] - q_out[f - 1]) * FPS
        qd_deg = np.degrees(np.abs(qd))
        lim = np.array([[m.jnt_range[j][0], m.jnt_range[j][1]] for j in jid])
        within = bool(np.all((q_out >= lim[:, 0] - 1e-6) & (q_out <= lim[:, 1] + 1e-6)))
        over = {JOINTS[j]: int((qd_deg[:, j] > RATED_DEG_S[j]).sum()) for j in range(6)}
        by_pair: dict = {}
        for c in contacts:
            k = " / ".join(c["pair"])
            e = by_pair.setdefault(k, dict(steps=0, frames=set(), max_depth_mm=0.0))
            e["steps"] += 1
            e["frames"].add(c["frame"])
            e["max_depth_mm"] = max(e["max_depth_mm"], c["depth_mm"])
        pairs = [dict(pair=k, steps=v["steps"], frames=len(v["frames"]), first_frame=min(v["frames"]),
                      last_frame=max(v["frames"]), max_depth_mm=v["max_depth_mm"]) for k, v in by_pair.items()]
        checks["per_unit"].append(dict(
            unit=ui, frames=n, cuts=[int(f) for f in np.nonzero(cut)[0]],
            mujoco_contacts=dict(steps=len(contacts), frames=len({c["frame"] for c in contacts}), pairs=pairs,
                                 rule="any contact deeper than 1 mm between two of: the arm's Menagerie collision "
                                      "capsules, the 2F-85 box model, the held carrier, the MiR250, its cabinet, "
                                      "its mounting plate, the floor (the base on its plate allowed)"),
            joint_limits_ok=within,
            max_speed_deg_s={JOINTS[j]: round(float(qd_deg[:, j].max()), 1) for j in range(6)},
            frames_over_rated_speed=over,
            flange_vs_ur_arm_fk=dict(max_mm=round(float(errs[:, 0].max()), 4), max_deg=round(float(errs[:, 1].max()), 4)),
            tracking_mm=dict(max=round(float(track_mm.max()), 2), p99=round(float(np.percentile(track_mm, 99)), 2),
                             median=round(float(np.median(track_mm)), 3))))
        out_units.append(dict(name=f"unit{ui}", base=np.round(base, 2).tolist(),
                              q_rad=np.round(q_out, 6).tolist(), grip=np.round(gr, 4).tolist(),
                              q_ref_rad=np.round(qr, 6).tolist()))
        print(json.dumps(checks["per_unit"][-1])[:1500], flush=True)
    keyframes = [dict(r, frame0=int(round(r["t0"] * FPS)), frame1=int(round(r.get("t1", r["t0"]) * FPS)))
                 for r in ref["log"] if r.get("ok")]
    res = dict(
        about="The two UR10e arms and their MiR250 bases in S1-S3 (frames 0-2099, 0-70 s) of the Dec 18 video, "
              "issue 577. base: [x mm, y mm, heading deg] of each MiR250 in the vertical-lab scene's world frame "
              "(warehouse/setup_lab unit frame: the arm's root is at (0, 130, 800) mm in it). q_rad: the six joint "
              "angles in radians (UR order: shoulder pan, shoulder lift, elbow, wrist 1, wrist 2, wrist 3), as MuJoCo "
              "ran them; q_ref_rad: the planned reference they track. grip: the 2F-85's closure, 0 open to 1 closed. "
              "One row a frame at 30 fps.",
        fps=FPS, frames=[0, n], seconds=[0.0, n / FPS],
        model=dict(source="MuJoCo Menagerie, universal_robots_ur10e/ur10e.xml", menagerie_commit=menagerie_commit(),
                   xml_sha256=hashlib.sha256((UR / "ur10e.xml").read_bytes()).hexdigest(),
                   changes=["attachment_site (the flange) moved from y = 0.100 m to UR's d6 = 0.11655 m",
                            "added: a box model of the Robotiq 2F-85 (body and two sliding fingers) and the held "
                            "sample carrier on the flange; the MiR250, cabinet, plate and floor as boxes"],
                   mujoco_version=mujoco.__version__, timestep_s=1.0 / (FPS * SUB),
                   control="Menagerie's position servos (kp 5000, kv 500, its torque limits) with an "
                           "inverse-dynamics feedforward (mj_inverse on the reference) and velocity feedforward; "
                           "reset to the reference at each cut"),
        planner="shots_program.Program.plan(): the repo's robot.joint_to against the vertical-lab scene (every IK "
                "branch nearest first; the straight joint line checked with FCL on the drawn meshes; RRT-Connect "
                "round anything it hits)",
        units=out_units, shots=ref["shots"], carrier=ref["carrier"], carrier_segments=ref["carrier_segments"],
        trays_out=ref["trays_out"], carrier_offset_in_tcp=ref["off"], grip_hold=ref["c_hold"], spots=ref["spots"],
        keyframes=keyframes, checks=checks)
    OUT.write_text(json.dumps(res, separators=(",", ":")))
    print(f"-> {OUT} ({OUT.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
