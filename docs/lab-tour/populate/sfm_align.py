"""Put a structure-from-motion reconstruction of the walk into plan coordinates.

    python populate/sfm_align.py SPARSE_DIR [SPARSE_DIR ...]      # COLMAP models (pycolmap), e.g. /tmp/work/sfm/B/sparse/0

Each COLMAP model has its own scale, origin and orientation. This fits the 7-parameter similarity
(rotation, translation, scale) that takes it into plan coordinates (X = x, Y = height, Z = y, as in populate.js) by
minimising, over every frame of the model at once:
  - the reprojection error of the landmarks in populate/landmarks.json (doors, jambs, counter edges ... of known
    position) seen in any of the model's frames, through that frame's SfM pose, and
  - the two weak priors register.py uses for single frames: each camera about 1.45 +- 0.3 m above the floor, held
    level (roll 0 +- 6 degrees). With dozens of frames these pin the vertical and the floor height firmly.
  - optionally (FLOOR=1) the floor: the lowest horizontal layer of SfM points, found by RANSAC, has to land at
    height 0. A model whose landmarks are all in one frame otherwise has a free scale about that frame (every camera
    at about the same height satisfies the height prior at any scale). Beware: the sealed concrete is glossy, and
    its reflections reconstruct as a layer of points below the floor, which this can mistake for the floor.
  - optionally (PLANES, JSON) known planes: [{"axis": 0, "value": 7.858, "box": [[x0, h0, y0], [x1, h1, y1]]}]
    pulls the model's points that the first fit puts inside the box onto the plane x = 7.858 (axis 0: x, 1: h,
    2: y), e.g. a whiteboard's marker strokes onto its wall, then fits again.
ANCHOR=sfm_poses.json instead fits a model through frames it shares with models already aligned (no landmarks): the
rotation from those frames' orientations, translation and scale from their centres, and PLANES as above. That is how
phone A's frames (a joint model of both phones) and the PiPER corner (a model joined to the island's frames) were
posed; with its shared frames bunched at one end, the PiPER corner's scale needed the north wall as a plane.
It writes populate/sfm_poses.json (every registered frame's pose in plan coordinates, as in poses.json) and
populate/sfm_points.npz (the model's 3-D points in plan coordinates with their colours and track lengths), or both
into the directory SFM_OUT (env) instead, e.g. to align one more model and merge its poses by hand.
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


def floor_points(frames, xyz, ntrack, rng=np.random.default_rng(0)):
    """The floor's SfM points: the lowest plane, within 10 degrees of level, that a good share of the low points lie on."""
    down = np.mean([R[1] for R, _ in frames.values()], axis=0)
    down /= np.linalg.norm(down)
    d, cams = xyz @ down, np.array([C @ down for _, C in frames.values()])
    lo = np.percentile(d[ntrack >= 3], 99.5)
    span = lo - np.median(cams)
    cand = xyz[(ntrack >= 3) & (d > np.median(cams) + 0.5 * span)]
    if len(cand) < 30:
        return None
    tol, best = 0.012 * span, None
    for _ in range(2000):
        a, b, c = cand[rng.choice(len(cand), 3, replace=False)]
        n = np.cross(b - a, c - a)
        if np.linalg.norm(n) < 1e-12:
            continue
        n /= np.linalg.norm(n)
        if abs(n @ down) < np.cos(np.radians(10)):
            continue
        inl = np.abs((cand - a) @ n) < tol
        score = inl.sum() * (1 + 0.5 * ((a @ down) - np.median(cams)) / span)   # prefer the lowest of similar planes
        if best is None or score > best[0]:
            best = (score, inl)
    if best is None or best[1].sum() < 25:
        return None
    pts = cand[best[1]]
    return pts[rng.choice(len(pts), min(150, len(pts)), replace=False)]


def residuals(q, frames, obs, w_prior, floor=None, planes=()):
    res = []
    for axis, value, pts in planes:
        Q, s = Rotation.from_rotvec(q[:3]).as_matrix(), np.exp(q[6])
        v = (s * (Q @ pts.T)).T[:, axis] + q[3 + axis]
        res.extend((v - value) / 0.03 * np.sqrt(12.0 / len(pts)))
    if floor is not None:
        Q, s = Rotation.from_rotvec(q[:3]).as_matrix(), np.exp(q[6])
        h = (s * (Q @ floor.T)).T[:, 1] + q[4]
        res.extend(h / 0.03 * np.sqrt(12.0 / len(floor)))      # 3 cm per unit; the whole floor weighs about 12 observations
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


def fit(frames, obs, init=None, floor=None, planes=(), only_init=False):
    w_prior = 1.0 / np.sqrt(max(1, len(frames) / 8))        # the priors of many frames count as about 8 frames' worth
    starts = []
    if init is not None:
        starts.append(init)
    if only_init:
        r = least_squares(residuals, init, args=(frames, obs, w_prior, floor, planes), loss='soft_l1', f_scale=6.0, max_nfev=600)
        return r.x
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
            r = least_squares(residuals, q0, args=(frames, obs, w_prior, floor), loss='soft_l1', f_scale=6.0, max_nfev=300)
        except Exception:
            continue
        cost = np.sum(r.fun ** 2)
        if best is None or cost < best[0]:
            best = (cost, r.x)
    return best[1]


def write_model(q, path, frames, xyz, rgb, ntrack, out_poses, all_pts):
    Q, s = Rotation.from_rotvec(q[:3]).as_matrix(), np.exp(q[6])
    hs = []
    for name, (R0, C0) in sorted(frames.items()):
        R, C = to_plan(q, R0, C0)
        phone = name[-1]
        f = LENS[phone][0]
        fwd = R[2]
        hs.append(C[1])
        out_poses[name] = dict(phone=phone, f=f, fovY=float(np.degrees(2 * np.arctan(H_IMG / 2 / f))),
                               pos=[round(float(v), 4) for v in C], R=[[round(float(v), 6) for v in row] for row in R],
                               plan=dict(x=round(float(C[0]), 3), y=round(float(C[2]), 3), h=round(float(C[1]), 3),
                                         heading_deg=round(float(np.degrees(np.arctan2(fwd[2], fwd[0]))), 1),
                                         pitch_deg=round(float(np.degrees(np.arcsin(fwd[1]))), 1)),
                               model=path)
    print(f'  camera height {np.median(hs):.2f} m median ({np.percentile(hs, 10):.2f}-{np.percentile(hs, 90):.2f})')
    P = (s * (Q @ xyz.T)).T + q[3:6]
    all_pts.append(np.c_[P, rgb, ntrack])


def fit_anchored(frames, anchor, xyz, ntrack, planes_spec):
    """ANCHOR mode: a model that shares frames with ones already posed. The rotation is the mean of what those
    frames' orientations ask for (better conditioned than their centres when they are bunched together), then
    translation and scale fit their centres (2 cm) and, optionally, PLANES points (5 cm) picked by a first fit."""
    names = [n for n in frames if n in anchor]
    if len(names) < 3:
        return None
    M = sum(np.array(anchor[n]['R']).T @ frames[n][0] for n in names)
    u, _, vt = np.linalg.svd(M)
    Q = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ vt))]) @ vt
    X = np.array([Q @ frames[n][1] for n in names]); Y = np.array([anchor[n]['pos'] for n in names])
    mx, my = X.mean(0), Y.mean(0)
    s0 = np.sum((X - mx) * (Y - my)) / np.sum((X - mx) ** 2)
    p0 = np.r_[my - s0 * mx, np.log(s0)]
    planes = []
    for pl in planes_spec:
        P = np.exp(p0[3]) * (Q @ xyz.T).T + p0[:3]
        inside = (ntrack >= 3) & np.all((P >= pl['box'][0]) & (P <= pl['box'][1]), axis=1)
        print(f'  plane {"xhy"[pl["axis"]]} = {pl["value"]}: {inside.sum()} points, at {np.median(P[inside][:, pl["axis"]]):.3f} median from the frames alone')
        planes.append((pl['axis'], pl['value'], Q @ xyz[inside].T))

    def res(p):
        r = [((np.exp(p[3]) * X + p[:3]) - Y).ravel() / 0.02]
        for axis, value, pts in planes:
            r.append((np.exp(p[3]) * pts[axis] + p[axis] - value) / 0.05)
        return np.concatenate(r)
    p = least_squares(res, p0, loss='soft_l1', f_scale=2.0).x
    q = np.r_[Rotation.from_matrix(Q).as_rotvec(), p]
    rc = np.linalg.norm(np.exp(p[3]) * X + p[:3] - Y, axis=1)
    ang = [np.degrees(np.linalg.norm(Rotation.from_matrix(frames[n][0] @ Q.T @ np.array(anchor[n]['R']).T).as_rotvec())) for n in names]
    print(f'  {len(names)} frames already posed: centres within {np.median(rc):.3f} m median ({rc.max():.3f} max), '
          f'orientations within {np.median(ang):.2f} deg median ({max(ang):.2f} max); scale {np.exp(p0[3]):.4f} from the frames alone, {np.exp(p[3]):.4f} fitted')
    for axis, value, pts in planes:
        v = np.exp(p[3]) * pts[axis] + p[axis]
        print(f'    plane {"xhy"[axis]} = {value}: now at {np.median(v):.3f} median ({np.percentile(v, 25):.3f} to {np.percentile(v, 75):.3f})')
    return q


def main():
    lm = json.load(open(os.path.join(HERE, 'landmarks.json')))
    known = json.load(open(os.path.join(HERE, 'poses.json')))
    anchor = json.load(open(os.path.join(HERE, os.environ['ANCHOR']))) if os.environ.get('ANCHOR') else None
    out_poses, all_pts = {}, []
    for path in sys.argv[1:]:
        rec, frames, xyz, rgb, ntrack = load(path)
        if anchor is not None:
            print(f'{path}: {len(frames)} frames, {len(xyz)} points')
            q = fit_anchored(frames, anchor, xyz, ntrack, json.loads(os.environ.get('PLANES', '[]')))
            if q is None:
                print('  fewer than 3 frames already posed: skipped')
                continue
            write_model(q, path, frames, xyz, rgb, ntrack, out_poses, all_pts)
            continue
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
        floor = floor_points(frames, xyz, ntrack) if os.environ.get('FLOOR', '0') == '1' else None
        if floor is not None:
            print(f'  floor: {len(floor)} points')
        q = fit(frames, obs, init, floor)
        planes = []
        for pl in json.loads(os.environ.get('PLANES', '[]')):
            Q, s = Rotation.from_rotvec(q[:3]).as_matrix(), np.exp(q[6])
            P = (s * (Q @ xyz.T)).T + q[3:6]
            inside = (ntrack >= 3) & np.all((P >= pl['box'][0]) & (P <= pl['box'][1]), axis=1)
            print(f'  plane {"xhy"[pl["axis"]]} = {pl["value"]}: {inside.sum()} points')
            planes.append((pl['axis'], pl['value'], xyz[inside]))
        if planes:
            floor = None
            q = fit(frames, obs, q, None, planes, only_init=True)
            Q, s = Rotation.from_rotvec(q[:3]).as_matrix(), np.exp(q[6])
            for axis, value, pts in planes:
                v = (s * (Q @ pts.T)).T[:, axis] + q[3 + axis]
                print(f'    now at {np.median(v):.3f} median ({np.percentile(v, 10):.3f} to {np.percentile(v, 90):.3f})')
        for name, o in {**obs, **held}.items():
            rr = np.abs(residuals(q, {name: frames[name]}, {name: o}, 0.0)[:-2])
            print(f'    {name}{" (held out)" if name in held else ""}: {rr.mean():.1f} px mean / {rr.max():.1f} max')
        Q, s = Rotation.from_rotvec(q[:3]).as_matrix(), np.exp(q[6])
        r = residuals(q, frames, obs, 0.0)
        nl = sum(2 * len(p) + len(l) for p, l, _, _ in obs.values())
        lr = np.abs(r[:nl])
        hs = [to_plan(q, R, C)[1][1] for R, C in frames.values()]
        if floor is not None:
            fh = (s * (Q @ floor.T)).T[:, 1] + q[4]
            print(f'  floor points at height {np.median(fh):+.3f} m median ({np.percentile(fh, 10):+.3f} to {np.percentile(fh, 90):+.3f})')
        print(f'  scale {s:.3f}; landmark residual {lr.mean():.1f} px mean / {lr.max():.1f} max ({nl}); '
              f'camera height {np.median(hs):.2f} m median ({np.percentile(hs, 10):.2f}-{np.percentile(hs, 90):.2f})')
        write_model(q, path, frames, xyz, rgb, ntrack, out_poses, all_pts)
    odir = os.environ.get('SFM_OUT', HERE)
    json.dump(out_poses, open(os.path.join(odir, 'sfm_poses.json'), 'w'), indent=1)
    if all_pts:
        A = np.concatenate(all_pts)
        np.savez_compressed(os.path.join(odir, 'sfm_points.npz'), xyz=A[:, :3].astype(np.float32), rgb=A[:, 3:6].astype(np.uint8),
                            track=A[:, 6].astype(np.int16))
        print(f'{len(out_poses)} frames, {len(A)} points -> sfm_poses.json, sfm_points.npz')


if __name__ == '__main__':
    main()
