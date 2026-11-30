"""Densify the sparse model with per-frame metric depth, on CPU.

    python take2/depth.py infer OUT [--step 2]   # depth maps, needs only the images
    python take2/depth.py fuse OUT               # needs OUT/sparse/0 from sfm.py

`infer` runs Depth Anything V2 (metric, indoor, small) on every `--step`-th
moment, both phones, and keeps each depth map at 640 x 360 in OUT/depth/.
It doesn't need the camera path, so it can run while sfm.py is still working.

`fuse` lines each depth map up with the COLMAP points that frame sees, so the
network only has to get depth *ratios* right: per frame, one scale is fitted
(the median of COLMAP depth / predicted depth over that frame's points). The
median over all frames of the inverse gives metres per COLMAP unit, so the
model comes out in metres. Pixels on depth edges (where the network smears
foreground into background) and beyond --max-depth are dropped, the rest are
back-projected, and the points are merged on a voxel grid, keeping only voxels
seen from at least --min-views frames. Writes OUT/dense.npz (xyz in metres,
rgb) and OUT/dense.ply.
"""
import argparse
import glob
import json
import os
import time

import numpy as np

W, H = 640, 360  # stored depth maps; was 320 x 180 for the first point-cloud tour


def infer(out, step, short_side, threads):
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation

    torch.set_num_threads(threads)
    name = 'depth-anything/Depth-Anything-V2-Metric-Indoor-Small-hf'
    proc = AutoImageProcessor.from_pretrained(name)
    proc.size = {'height': short_side, 'width': short_side}
    model = AutoModelForDepthEstimation.from_pretrained(name).eval()
    os.makedirs(os.path.join(out, 'depth'), exist_ok=True)
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(out, 'images', '*.jpg')))
    names = [n for n in names if (int(n[1:5]) - 1) % step == 0]
    t0 = time.time()
    for k, n in enumerate(names):
        dst = os.path.join(out, 'depth', n.replace('.jpg', '.npy'))
        if os.path.exists(dst):
            continue
        im = Image.open(os.path.join(out, 'images', n)).convert('RGB')
        inp = proc(images=im, return_tensors='pt')
        with torch.no_grad():
            d = model(**inp).predicted_depth[:, None]
        d = torch.nn.functional.interpolate(d, size=(H, W), mode='bilinear', align_corners=False)[0, 0]
        np.save(dst, d.numpy().astype(np.float16))
        if k % 20 == 0:
            print(f'{k + 1}/{len(names)} {n} {time.time() - t0:.0f} s', flush=True)


def pose(img):
    p = img.cam_from_world() if callable(img.cam_from_world) else img.cam_from_world
    m = p.matrix()
    return m[:, :3], m[:, 3]


def fuse(out, max_depth, voxel, min_views, edge, max_spread=0.15):
    import cv2
    import pycolmap

    rec = pycolmap.Reconstruction(os.path.join(out, 'sparse', '0'))
    by_name = {im.name: im for im in rec.images.values() if im.has_pose}
    cam = rec.cameras[next(iter(rec.cameras))]
    # Unit rays for the 320 x 180 grid, through the camera's own distortion model.
    u, v = np.meshgrid((np.arange(W) + 0.5) * cam.width / W, (np.arange(H) + 0.5) * cam.height / H)
    xy = cam.cam_from_img(np.stack([u.ravel(), v.ravel()], 1).astype(np.float64))
    rays = np.concatenate([xy, np.ones((len(xy), 1))], 1)

    items, ratios = [], []
    for path in sorted(glob.glob(os.path.join(out, 'depth', '*.npy'))):
        n = os.path.basename(path).replace('.npy', '.jpg')
        im = by_name.get(n)
        if im is None:
            continue
        R, t = pose(im)
        pts = [(p.xy, p.point3D_id) for p in im.points2D if p.has_point3D()]
        if len(pts) < 30:
            continue
        d = np.load(path).astype(np.float32)
        uv = np.array([q[0] for q in pts])
        X = np.array([rec.points3D[q[1]].xyz for q in pts])
        z = (X @ R.T + t)[:, 2]
        iu = np.clip((uv[:, 0] * W / cam.width).astype(int), 0, W - 1)
        iv = np.clip((uv[:, 1] * H / cam.height).astype(int), 0, H - 1)
        dp = d[iv, iu]
        ok = (z > 0) & (dp > 0.1)
        if ok.sum() < 30:
            continue
        r = z[ok] / dp[ok]
        s = np.median(r)
        spread = np.median(np.abs(np.log(r / s)))
        items.append((n, im, R, t, d, s, spread))
        ratios.append(s)
    m_per_unit = 1.0 / np.median(ratios)
    print(f'{len(items)} frames lined up; 1 COLMAP unit = {m_per_unit:.3f} m', flush=True)

    allp, allc = [], []
    for n, im, R, t, d, s, spread in items:
        if spread > max_spread:  # the network and COLMAP disagree on this frame's shape
            continue
        gy, gx = np.gradient(d)
        bad = np.hypot(gx, gy) / np.maximum(d, 1e-3) > edge
        bad = cv2.dilate(bad.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        keep = (~bad.ravel()) & (d.ravel() > 0.2) & (d.ravel() < max_depth)
        zc = d.ravel()[keep] * s  # COLMAP units
        Xc = rays[keep] * zc[:, None]
        Xw = (Xc - t) @ R  # R^T (Xc - t)
        img = cv2.imread(os.path.join(out, 'images', n))
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)[:, :, ::-1].reshape(-1, 3)[keep]
        allp.append(Xw * m_per_unit)
        allc.append(img)
    P = np.concatenate(allp).astype(np.float32)
    C = np.concatenate(allc).astype(np.float32)
    fid = np.concatenate([np.full(len(p), k, np.int32) for k, p in enumerate(allp)])

    key = np.floor(P / voxel).astype(np.int64)
    key -= key.min(0)
    dims = key.max(0) + 1
    lin = (key[:, 0] * dims[1] + key[:, 1]) * dims[2] + key[:, 2]
    uniq, inv, cnt = np.unique(lin, return_inverse=True, return_counts=True)
    # How many different frames saw each voxel.
    pair = np.unique(np.stack([inv, fid], 1), axis=0)
    views = np.bincount(pair[:, 0], minlength=len(uniq))
    sums = np.zeros((len(uniq), 6))
    np.add.at(sums, inv, np.concatenate([P, C], 1))
    mean = sums / cnt[:, None]
    good = views >= min_views
    xyz, rgb = mean[good, :3].astype(np.float32), mean[good, 3:].round().astype(np.uint8)
    print(f'{len(P)} depth points -> {len(uniq)} voxels -> {good.sum()} seen from >= {min_views} frames', flush=True)

    centres = {}
    for im in by_name.values():
        R, t = pose(im)
        centres[im.name] = (-R.T @ t * m_per_unit).tolist()
    np.savez_compressed(os.path.join(out, 'dense.npz'), xyz=xyz, rgb=rgb, m_per_unit=m_per_unit)
    json.dump({'m_per_unit': m_per_unit, 'frames_fused': len(allp), 'points': int(good.sum()),
               'voxel_m': voxel, 'centres_m': centres}, open(os.path.join(out, 'dense.json'), 'w'))
    write_ply(os.path.join(out, 'dense.ply'), xyz, rgb)


def write_ply(path, xyz, rgb):
    v = np.empty(len(xyz), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('red', 'u1'), ('green', 'u1'), ('blue', 'u1')])
    v['x'], v['y'], v['z'] = xyz.T
    v['red'], v['green'], v['blue'] = rgb.T
    with open(path, 'wb') as fh:
        fh.write((f'ply\nformat binary_little_endian 1.0\nelement vertex {len(v)}\n'
                  'property float x\nproperty float y\nproperty float z\n'
                  'property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n').encode())
        fh.write(v.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('cmd', choices=['infer', 'fuse'])
    ap.add_argument('out')
    ap.add_argument('--step', type=int, default=2, help='infer: every Nth moment (both phones)')
    ap.add_argument('--short-side', type=int, default=392, help='infer: network input, multiple of 14')
    ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--max-depth', type=float, default=3.5, help='fuse: drop pixels farther than this, m (network units)')
    ap.add_argument('--voxel', type=float, default=0.01, help='fuse: voxel size, m')
    ap.add_argument('--min-views', type=int, default=1)
    ap.add_argument('--edge', type=float, default=0.06, help='fuse: drop pixels whose relative depth gradient exceeds this')
    ap.add_argument('--max-spread', type=float, default=0.15, help='fuse: drop frames whose depth disagrees with COLMAP by more than this (median |log ratio|)')
    a = ap.parse_args()
    if a.cmd == 'infer':
        infer(a.out, a.step, a.short_side, a.threads)
    else:
        fuse(a.out, a.max_depth, a.voxel, a.min_views, a.edge, a.max_spread)


if __name__ == '__main__':
    main()
