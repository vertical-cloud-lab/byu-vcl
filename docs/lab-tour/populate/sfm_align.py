"""Put a structure-from-motion reconstruction of the walk into plan coordinates.

    python populate/sfm_align.py SPARSE_DIR [SPARSE_DIR ...]      # COLMAP models (pycolmap), e.g. /tmp/work/sfm/B/sparse/0

Each COLMAP model has its own scale, origin and orientation. This fits the 7-parameter similarity
(rotation, translation, scale) that takes it into plan coordinates (X = x, Y = height, Z = y, as in populate.js) by
minimising, over every frame of the model at once:
  - the reprojection error of the landmarks in populate/landmarks.json (doors, jambs, counter edges ... of known
    position) seen in any of the model's frames, through that frame's SfM pose, and
  - the two weak priors register.py uses for single frames: each camera about 1.45 +- 0.3 m above the floor, held
    level (roll 0 +- 6 degrees). With dozens of frames these pin the vertical and the floor height firmly.
It writes populate/sfm_poses.json (every registered frame's pose in plan coordinates, as in poses.json) and
populate/sfm_points.npz (the model's 3-D points in plan coordinates with their colours and track lengths).
"""
import json
import os
import sys

import numpy as np
import pycolmap
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from register import K_of, LENS, H_IMG, H_PRIOR, H_SD, ROLL_SD, parse, project   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    rec = pycolmap.Reconstruction(path)
    frames = {}
    for iid, im in rec.images.items():
        if not im.has_pose:
            continue
        cfw = im.cam_from_world() if callable(getattr(im, 'cam_from_world', None)) else im.cam_from_world
        R = np.array(cfw.rotation.matrix())
        t = np.array(cfw.translation)
        frames[os.path.splitext(im.name)[0]] = (R, -R.T @ t)
    xyz, rgb, ntrack = [], [], []
    for pid, p in rec.points3D.items():
        xyz.append(p.xyz); rgb.append(p.color); ntrack.append(p.track.length())
    return rec, frames, np.array(xyz), np.array(rgb), np.array(ntrack)


def to_plan(q, R, C):
    """similarity q = (rotvec 3, T 3, log s) applied to an SfM camera (R world->cam, centre C)."""
    Q = Rotation.from_rotvec(q[:3]).as_matrix()
    s = np.exp(q[6])
    return R @ Q.T, s * Q @ C + q[3:6]


def residuals(q, frames, obs, w_prior):
    res = []
    for name, (pts, lines, K, dist) in obs.items():
        R, C = to_plan(q, *frames[name])
        for uv, X, _ in pts:
            res.extend(project(R, C, X, K, dist)[0] - uv)
        for uv, A, B, _ in lines:
            a, b = project(R, C, [A, B], K, dist)
            d = b - a
            n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
            res.append(float((uv - a) @ n))
    for name, (R0, C0) in frames.items():
        R, C = to_plan(q, R0, C0)
        res.append(w_prior * (C[1] - H_PRIOR) / H_SD * 3.0)
        res.append(w_prior * np.arcsin(np.clip(R[0][1], -1, 1)) / ROLL_SD * 3.0)    # camera x axis level
    return np.array(res)


def fit(frames, obs, init=None):
    w_prior = 1.0 / np.sqrt(max(1, len(frames) / 8))        # the priors of many frames count as about 8 frames' worth
    starts = []
    if init is not None:
        starts.append(init)
    # rough starts: gravity from the mean camera "down" (image y) axis, every heading, a range of scales
    down = np.mean([R[1] for R, _ in frames.values()], axis=0)
    down /= np.linalg.norm(down)
    base = Rotation.align_vectors([[0, -1, 0]], [down])[0]       # SfM "down" -> plan -Y
    cen = np.mean([C for _, C in frames.values()], axis=0)
    for yaw in np.radians(np.arange(0, 360, 30)):
        Q = Rotation.from_euler('y', yaw) * base
        for s in (0.3, 1.0, 3.0):
            T = np.array([4.0, H_PRIOR, 5.0]) - s * Q.apply(cen)
            starts.append(np.r_[Q.as_rotvec(), T, np.log(s)])
    best = None
    for q0 in starts:
        try:
            r = least_squares(residuals, q0, args=(frames, obs, w_prior), loss='soft_l1', f_scale=6.0, max_nfev=300)
        except Exception:
            continue
        cost = np.sum(r.fun ** 2)
        if best is None or cost < best[0]:
            best = (cost, r.x)
    return best[1]


def main():
    lm = json.load(open(os.path.join(HERE, 'landmarks.json')))
    known = json.load(open(os.path.join(HERE, 'poses.json')))
    out_poses, all_pts = {}, []
    for path in sys.argv[1:]:
        rec, frames, xyz, rgb, ntrack = load(path)
        obs, skip = {}, set(os.environ.get('LM_EXCLUDE', '').split(','))   # LM_EXCLUDE=t0489_B: fit without it, report it
        for name in frames:
            if name in lm:
                K, dist = K_of(name[-1])
                pts, lines = parse(lm[name])
                obs[name] = (pts, lines, K, dist)
        print(f'{path}: {len(frames)} frames, {len(xyz)} points; landmark frames: {sorted(obs) or "none"}')
        if not obs:
            continue
        init = None
        for name in obs:
            if name in known and known[name]['residual_px']['mean'] < 6:
                Rp, Cp = np.array(known[name]['R']), np.array(known[name]['pos'])
                Rs, Cs = frames[name]
                Q = Rp.T @ Rs
                for s in (1.0,):
                    init = np.r_[Rotation.from_matrix(Q).as_rotvec(), Cp - s * Q @ Cs, np.log(s)]
        held = {k: v for k, v in obs.items() if k in skip}
        obs = {k: v for k, v in obs.items() if k not in skip}
        q = fit(frames, obs, init)
        for name, o in {**obs, **held}.items():
            rr = np.abs(residuals(q, {name: frames[name]}, {name: o}, 0.0)[:-2])
            print(f'    {name}{" (held out)" if name in held else ""}: {rr.mean():.1f} px mean / {rr.max():.1f} max')
        Q, s = Rotation.from_rotvec(q[:3]).as_matrix(), np.exp(q[6])
        r = residuals(q, frames, obs, 0.0)
        nl = sum(2 * len(p) + len(l) for p, l, _, _ in obs.values())
        lr = np.abs(r[:nl])
        hs = [to_plan(q, R, C)[1][1] for R, C in frames.values()]
        print(f'  scale {s:.3f}; landmark residual {lr.mean():.1f} px mean / {lr.max():.1f} max ({nl}); '
              f'camera height {np.median(hs):.2f} m median ({np.percentile(hs, 10):.2f}-{np.percentile(hs, 90):.2f})')
        for name, (R0, C0) in sorted(frames.items()):
            R, C = to_plan(q, R0, C0)
            phone = name[-1]
            f = LENS[phone][0]
            fwd = R[2]
            out_poses[name] = dict(phone=phone, f=f, fovY=float(np.degrees(2 * np.arctan(H_IMG / 2 / f))),
                                   pos=[round(float(v), 4) for v in C], R=[[round(float(v), 6) for v in row] for row in R],
                                   plan=dict(x=round(float(C[0]), 3), y=round(float(C[2]), 3), h=round(float(C[1]), 3),
                                             heading_deg=round(float(np.degrees(np.arctan2(fwd[2], fwd[0]))), 1),
                                             pitch_deg=round(float(np.degrees(np.arcsin(fwd[1]))), 1)),
                                   model=path)
        P = (s * (Q @ xyz.T)).T + q[3:6]
        all_pts.append(np.c_[P, rgb, ntrack])
    json.dump(out_poses, open(os.path.join(HERE, 'sfm_poses.json'), 'w'), indent=1)
    if all_pts:
        A = np.concatenate(all_pts)
        np.savez_compressed(os.path.join(HERE, 'sfm_points.npz'), xyz=A[:, :3].astype(np.float32), rgb=A[:, 3:6].astype(np.uint8),
                            track=A[:, 6].astype(np.int16))
        print(f'{len(out_poses)} frames, {len(A)} points -> sfm_poses.json, sfm_points.npz')


if __name__ == '__main__':
    main()
