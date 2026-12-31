"""Put the electrical shorts' frames into plan coordinates through the walk frames solved in the same model.

    python electrical/align.py SPARSE_ROOT OUT.json        # SPARSE_ROOT/<k>: the joint COLMAP models (run_sfm.py)

The shorts were solved by structure from motion together with the 320 walk frames that already have plan poses
(../populate/sfm_poses.json). In every model that holds at least 4 of those walk frames, the 7-parameter similarity
(scale, rotation, translation) that takes the model into plan coordinates is fitted to the walk frames' camera centres
(RANSAC over triples, inliers within 0.35 m, then a least-squares fit to the inliers), and checked against their
orientations. Every short frame in that model then gets a pose in the same convention as sfm_poses.json:
pos = camera centre [x, h, y] (m; world X = x, Y = h up, Z = y), R = OpenCV world-to-camera rotation, f and fovY for
the 720 x 1280 portrait frame.
"""
import json
import os
import sys

import numpy as np
import pycolmap

HERE = os.path.dirname(os.path.abspath(__file__))
WALK = json.load(open(os.path.join(HERE, '..', 'populate', 'sfm_poses.json')))
OBS = {}


def umeyama(src, dst):
    """s, R, t with dst ~ s R src + t (least squares)."""
    ms, md = src.mean(0), dst.mean(0)
    a, b = src - ms, dst - md
    U, S, Vt = np.linalg.svd(b.T @ a / len(src))
    D = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        D[2, 2] = -1
    R = U @ D @ Vt
    s = np.trace(np.diag(S) @ D) / (a ** 2).sum(1).mean()
    return s, R, md - s * R @ ms


def ransac(src, dst, thr=0.35, iters=4000, seed=0):
    rng = np.random.default_rng(seed)
    best = None
    n = len(src)
    for _ in range(iters):
        i = rng.choice(n, 3, replace=False)
        if np.linalg.matrix_rank(src[i] - src[i].mean(0), tol=1e-6) < 2:
            continue
        s, R, t = umeyama(src[i], dst[i])
        if not (0.01 < s < 100):
            continue
        res = np.linalg.norm((s * (R @ src.T)).T + t - dst, axis=1)
        inl = res < thr
        if best is None or inl.sum() > best.sum() or (inl.sum() == best.sum() and res[inl].mean() < best_res):
            best, best_res = inl, res[inl].mean()
    return best


def load(path):
    rec = pycolmap.Reconstruction(path)
    out = {}
    for im in rec.images.values():
        if not im.has_pose:
            continue
        cfw = im.cam_from_world() if callable(getattr(im, 'cam_from_world', None)) else im.cam_from_world
        R = np.array(cfw.rotation.matrix()); t = np.array(cfw.translation)
        cam = rec.cameras[im.camera_id]
        out[im.name] = dict(R=R, C=-R.T @ t, f=float(cam.params[0]), w=cam.width, h=cam.height,
                            k1=float(cam.params[3]) if len(cam.params) > 3 else 0.0, cam=im.camera_id)
    return rec, out


def main():
    root, out_path = sys.argv[1:3]
    poses, report = {}, []
    for k in sorted(os.listdir(root), key=lambda s: int(s) if s.isdigit() else 1e9):
        d = os.path.join(root, k)
        if not os.path.isdir(d) or not k.isdigit():
            continue
        rec, ims = load(d)
        walk = [n for n in ims if n.startswith('walk_') and n[5:-4] in WALK]
        shorts = [n for n in ims if not n.startswith('walk_')]
        row = dict(model=int(k), images=len(ims), walk=len(walk), shorts=len(shorts))
        if len(walk) < 4 or not shorts:
            report.append(row); continue
        src = np.array([ims[n]['C'] for n in walk])
        dst = np.array([WALK[n[5:-4]]['pos'] for n in walk])
        inl = ransac(src, dst)
        if inl is None or inl.sum() < 4:
            row['note'] = 'no consistent similarity'; report.append(row); continue
        s, R, t = umeyama(src[inl], dst[inl])
        res = np.linalg.norm((s * (R @ src.T)).T + t - dst, axis=1)
        # orientation check: the walk frames' rotations after the similarity vs their own plan rotations
        ang = []
        for n in np.array(walk)[inl]:
            Rp = ims[n]['R'] @ R.T                      # world(plan)-to-camera after the similarity
            Rw = np.array(WALK[n[5:-4]]['R'])
            c = (np.trace(Rp @ Rw.T) - 1) / 2
            ang.append(np.degrees(np.arccos(np.clip(c, -1, 1))))
        spread = float(np.linalg.norm(dst[inl] - dst[inl].mean(0), axis=1).max())
        row.update(inliers=int(inl.sum()), scale=round(float(s), 4), rms_m=round(float(np.sqrt((res[inl] ** 2).mean())), 3),
                   max_m=round(float(res[inl].max()), 3), rot_med_deg=round(float(np.median(ang)), 2),
                   rot_max_deg=round(float(np.max(ang)), 2), anchor_spread_m=round(spread, 2))
        report.append(row)
        if os.environ.get('OBS'):   # every posed short frame's observed 3-D points in plan coordinates, to place items
            for iid, im in rec.images.items():
                if im.name not in shorts:
                    continue
                uv, xyz = [], []
                for p2 in im.points2D:
                    if p2.has_point3D():
                        uv.append(p2.xy); xyz.append(s * R @ rec.points3D[p2.point3D_id].xyz + t)
                OBS[im.name[:-4]] = (np.array(uv, np.float32), np.array(xyz, np.float32))
        for n in shorts:
            v = ims[n]
            C = s * R @ v['C'] + t
            Rw2c = v['R'] @ R.T
            fovY = float(np.degrees(2 * np.arctan(v['h'] / 2 / v['f'])))
            poses[n[:-4]] = dict(pos=[round(float(c), 4) for c in C], R=np.round(Rw2c, 6).tolist(), f=round(v['f'], 2),
                                 k1=round(v['k1'], 4), w=v['w'], h=v['h'], fovY=round(fovY, 3),
                                 plan=dict(x=round(float(C[0]), 3), y=round(float(C[2]), 3), h=round(float(C[1]), 3)),
                                 model=f'joint/{k}', anchor=f'{int(inl.sum())} walk frames, rms {row["rms_m"]} m')
    json.dump(dict(report=report, poses=poses), open(out_path, 'w'), indent=1)
    if os.environ.get('OBS'):
        np.savez_compressed(os.environ['OBS'], **{k + '__uv': v[0] for k, v in OBS.items()}, **{k + '__xyz': v[1] for k, v in OBS.items()})
    for r in report:
        print(r)
    print(len(poses), 'short frames posed')


if __name__ == '__main__':
    main()
