"""Metric, levelled points and cameras for one stretch of take 2's walk, ready to register to the floor plan.

    python populate/fuse_stretch.py OUT --piece 0 --name start --t0 20 --t1 86   # models from remap_fixed.py

Like ../take2/mesh.py's first two steps, but for a model with one camera per phone (sfm2.py):
1. Each depth map (Depth Anything V2, metric indoor) is fitted to the COLMAP points its frame sees with a
   scale and a tilt; the median scale gives metres per COLMAP unit for the stretch.
2. Up is the direction most nearly perpendicular to every phone's left-right axis (the phones were held
   level); the floor is the lowest strong level under the cameras.
3. Every 4th depth pixel of every kept frame is back-projected through that phone's own lens model and the
   points are averaged on a 3 cm grid, keeping cells seen by 2+ frames.
Writes OUT/stretch/<name>/points.npz (xyz in metres, z up, floor at 0; rgb; views) and frame.json (the
transform from COLMAP, every camera's pose in this frame, and each depth map's fitted correction, so
populate/lift.py can turn any pixel into a 3-D point).
"""
import argparse
import csv
import glob
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'take2'))
from mesh import fit_tilt, local_floor, pose  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('out')
    ap.add_argument('--piece', default='0')
    ap.add_argument('--sparse', default='sparse_fixed', help='folder under OUT holding the models')
    ap.add_argument('--name', required=True)
    ap.add_argument('--t0', type=float, default=-1)
    ap.add_argument('--t1', type=float, default=1e9)
    ap.add_argument('--max-spread', type=float, default=0.2)
    ap.add_argument('--max-depth', type=float, default=4.5)
    ap.add_argument('--voxel', type=float, default=0.03)
    ap.add_argument('--edge', type=float, default=0.04)
    a = ap.parse_args()
    import pycolmap

    rec = pycolmap.Reconstruction(os.path.join(a.out, a.sparse, a.piece))
    times = {r['stem']: float(r['t_a_s']) for r in csv.DictReader(open(os.path.join(a.out, 'frames.csv')))}
    by_name = {im.name: im for im in rec.images.values() if im.has_pose}
    first = sorted(glob.glob(os.path.join(a.out, 'depth', '*.npy')))[0]
    DH, DW = np.load(first).shape
    rays_by_cam = {}
    for cid, cam in rec.cameras.items():
        sx = cam.width / DW
        uu, vv = np.meshgrid((np.arange(DW) + 0.5) * sx, (np.arange(DH) + 0.5) * sx)
        xy = cam.cam_from_img(np.stack([uu.ravel(), vv.ravel()], 1))
        rays_by_cam[cid] = (np.concatenate([xy, np.ones((len(xy), 1))], 1).reshape(DH, DW, 3), sx)

    items, scales = [], []
    for n, im in sorted(by_name.items()):
        if not (a.t0 <= times[n[:5]] < a.t1):
            continue
        path = os.path.join(a.out, 'depth', n.replace('.jpg', '.npy'))
        if not os.path.exists(path):
            continue
        cam = rec.cameras[im.camera_id]
        R, t = pose(im)
        pts = [(p.xy, p.point3D_id) for p in im.points2D if p.has_point3D()]
        if len(pts) < 40:
            continue
        d = np.load(path).astype(np.float32)
        sx = rays_by_cam[im.camera_id][1]
        uv = np.array([q[0] for q in pts])
        X = np.array([rec.points3D[q[1]].xyz for q in pts])
        z = (X @ R.T + t)[:, 2]
        dp = d[np.clip((uv[:, 1] / sx).astype(int), 0, DH - 1), np.clip((uv[:, 0] / sx).astype(int), 0, DW - 1)]
        ok = (z > 0) & (dp > 0.1)
        if ok.sum() < 40:
            continue
        uvn = np.stack([uv[ok, 0] / cam.width * 2 - 1, uv[ok, 1] / cam.height * 2 - 1], 1)
        coef, spread = fit_tilt(uvn, np.log(z[ok] / dp[ok]))
        items.append(dict(name=n, cid=im.camera_id, R=R, t=t, coef=coef, spread=spread, path=path))
        scales.append(coef[0])
    m_per_unit = float(np.exp(-np.median(scales)))
    kept = [it for it in items if it['spread'] <= a.max_spread]
    print(f'{a.name}: {len(items)} frames, {len(kept)} kept; 1 COLMAP unit = {m_per_unit:.3f} m', flush=True)
    gu, gv = np.meshgrid((np.arange(DW) + 0.5) / DW * 2 - 1, (np.arange(DH) + 0.5) / DH * 2 - 1)

    def corrected(it):
        d = np.load(it['path']).astype(np.float32)
        c = it['coef']
        d = d * np.exp(c[0] + c[1] * gu + c[2] * gv).astype(np.float32) * m_per_unit
        gy, gx = np.gradient(d)
        bad = cv2.dilate((np.hypot(gx, gy) / np.maximum(d, 1e-3) > a.edge).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        d[bad] = 0
        return d

    rights = np.array([it['R'].T @ [1.0, 0, 0] for it in kept])
    ups = np.array([it['R'].T @ [0, -1.0, 0] for it in kept])
    up = np.linalg.eigh(rights.T @ rights)[1][:, 0]
    up = up if up @ ups.mean(0) > 0 else -up
    centres = np.array([-it['R'].T @ it['t'] * m_per_unit for it in kept])
    rng = np.random.default_rng(0)
    hts, cache = [], []
    for it, C in zip(kept, centres):
        dd = corrected(it)
        rays = rays_by_cam[it['cid']][0]
        sel = (rng.random(dd.shape) < 0.05) & (dd > 0.2) & (dd < a.max_depth)
        X = (rays[sel] * dd[sel][:, None] - it['t'] * m_per_unit) @ it['R']
        hts.append((X - C) @ up)
    floor_rel = local_floor(hts)
    floor_abs = centres @ up + floor_rel
    fl = float(np.median(floor_abs))
    zax = up
    walk = centres - centres.mean(0)
    walk -= np.outer(walk @ zax, zax)
    xax = np.linalg.eigh(walk.T @ walk)[1][:, -1]
    xax -= (xax @ zax) * zax
    xax /= np.linalg.norm(xax)
    Rw = np.stack([xax, np.cross(zax, xax), zax])
    tw = np.array([0, 0, -fl])
    print(f'  phones {-np.median(floor_rel):.2f} m above the floor', flush=True)

    # dense points
    acc = {}
    sub = (slice(1, None, 4), slice(1, None, 4))
    for k, it in enumerate(kept):
        R, t = it['R'], it['t']
        Rc = R @ Rw.T
        tc = t * m_per_unit - Rc @ tw
        dd = corrected(it)[sub]
        rays = rays_by_cam[it['cid']][0][sub]
        ok = (dd > 0.2) & (dd < a.max_depth)
        P = (rays[ok] * dd[ok][:, None] - tc) @ Rc
        img = cv2.imread(os.path.join(a.out, 'images', it['name']))
        sx = rays_by_cam[it['cid']][1]
        vv, uu = np.nonzero(ok)
        col = img[np.clip(((vv * 4 + 1.5) * sx).astype(int), 0, img.shape[0] - 1),
                  np.clip(((uu * 4 + 1.5) * sx).astype(int), 0, img.shape[1] - 1)][:, ::-1]
        keys = np.floor(P / a.voxel).astype(np.int64)
        kk = (keys[:, 0] + 100000) * 10**10 + (keys[:, 1] + 100000) * 10**5 + (keys[:, 2] + 1000)
        for key, p, c in zip(kk.tolist(), P, col):
            e = acc.get(key)
            if e is None:
                acc[key] = [p.copy(), c.astype(np.float64), 1, {k}]
            else:
                e[0] += p; e[1] += c; e[2] += 1; e[3].add(k)
        it['Rc'], it['tc'] = Rc, tc
    vals = [v for v in acc.values() if len(v[3]) >= 2]
    xyz = np.array([v[0] / v[2] for v in vals], np.float32)
    rgb = np.array([v[1] / v[2] for v in vals]).clip(0, 255).astype(np.uint8)
    views = np.array([len(v[3]) for v in vals], np.int32)
    dst = os.path.join(a.out, 'stretch', a.name)
    os.makedirs(dst, exist_ok=True)
    np.savez_compressed(os.path.join(dst, 'points.npz'), xyz=xyz, rgb=rgb, views=views)
    cams = {}
    for it in kept:
        cam = rec.cameras[it['cid']]
        cams[it['name']] = dict(R=it['Rc'].tolist(), t=it['tc'].tolist(), C=(-it['Rc'].T @ it['tc']).tolist(),
                                time=times[it['name'][:5]], cam=it['cid'], coef=list(map(float, it['coef'])))
    camd = {str(cid): dict(model=cam.model.name, width=cam.width, height=cam.height, params=list(map(float, cam.params)))
            for cid, cam in rec.cameras.items()}
    json.dump(dict(piece=a.piece, name=a.name, t0=a.t0, t1=a.t1, m_per_unit=m_per_unit, Rw=Rw.tolist(), tw=tw.tolist(),
                   depth_grid=[DW, DH], cameras=camd, cams=cams), open(os.path.join(dst, 'frame.json'), 'w'))
    print(f'  {len(xyz)} points ({a.voxel * 100:g} cm cells seen by 2+ frames) -> {dst}', flush=True)


if __name__ == '__main__':
    main()
