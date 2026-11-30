"""Fuse one piece of the walk into a smooth, coloured surface mesh (TSDF), on CPU.

    python take2/mesh.py OUT --piece 0 --name corner --t0 134 --t1 158

This replaces depth.py's `fuse` step for the tour. That step merged loose 1 cm points, which render grainy
and full of holes. Here the depth maps are averaged into one surface:

1. **Fit.** For each frame, log(COLMAP depth / network depth) is fitted over the frame's COLMAP points with
   a plane in the image: a scale plus a left-right and an up-down tilt, fitted robustly. One scale per
   frame, as before, leaves each map slightly tilted against its neighbours. Frames that still disagree
   with COLMAP (median |log ratio| > --max-spread after the fit) are dropped.
2. **Up and floor.** Up is the direction most nearly perpendicular to every phone's left-right axis, since
   the phones were held level. The floor under each frame is the lowest strong level among that frame's
   own points, checked against its neighbours in time. The polished floor mirrors the room, and the
   network puts those reflections below it, so every pixel that lands under the floor is put back onto it.
   That makes the floor solid instead of a hole.
3. **Fuse.** Depth edges are dropped and the maps are undistorted to a pinhole camera. Then they are
   averaged into a truncated signed-distance grid (--voxel cells, a --trunc band, near views weighted more),
   and marching cubes pulls the surface out. Small loose fragments are removed.

A long model can bend or change scale along the walk, so fuse one stretch of it at a time with --t0/--t1:
metres are fitted per stretch. Writes OUT/pieces/<name>/mesh.ply (metres, z up, floor at z = 0) and
frame.json, which holds every camera's pose in that frame.
"""
import argparse
import glob
import json
import os
import time

import cv2
import numba
import numpy as np


def pose(img):
    p = img.cam_from_world() if callable(img.cam_from_world) else img.cam_from_world
    m = p.matrix()
    return m[:, :3].copy(), m[:, 3].copy()


def fit_tilt(uv_n, logr, iters=4):
    """Robust fit of logr ~ a + b u + c v; returns (a, b, c, residual spread)."""
    A = np.concatenate([np.ones((len(uv_n), 1)), uv_n], 1)
    w = np.ones(len(logr))
    coef = np.array([np.median(logr), 0.0, 0.0])
    for _ in range(iters):
        sw = np.sqrt(w)
        coef = np.linalg.lstsq(A * sw[:, None], logr * sw, rcond=None)[0]
        res = logr - A @ coef
        scale = 1.4826 * np.median(np.abs(res)) + 1e-6
        w = 1.0 / np.maximum(1.0, np.abs(res) / (1.5 * scale))  # Huber weights
    coef[1:] = np.clip(coef[1:], -0.35, 0.35)
    res = logr - A @ coef
    return coef, float(np.median(np.abs(res)))


@numba.njit(parallel=True, cache=True)
def integrate(tsdf, wgt, col, cw, origin, vox, lo, hi, depth, rgb, f, cx, cy, R, t, trunc, max_depth, carve):
    """Project every cell of the frustum's box into one depth map and update its running averages.

    Free space is only carved up to `carve` truncation bands in front of the surface, at half weight: the
    depth maps disagree by more than a band at a few metres, and carving all the way to the camera would
    let one bad map punch holes in surfaces the others agree on."""
    H, W = depth.shape
    for ix in numba.prange(lo[0], hi[0]):
        x = origin[0] + (ix + 0.5) * vox
        for iy in range(lo[1], hi[1]):
            y = origin[1] + (iy + 0.5) * vox
            for iz in range(lo[2], hi[2]):
                z = origin[2] + (iz + 0.5) * vox
                zc = R[2, 0] * x + R[2, 1] * y + R[2, 2] * z + t[2]
                if zc < 0.1 or zc > max_depth + trunc:
                    continue
                xc = R[0, 0] * x + R[0, 1] * y + R[0, 2] * z + t[0]
                yc = R[1, 0] * x + R[1, 1] * y + R[1, 2] * z + t[1]
                ui = int(f * xc / zc + cx + 0.5)
                vi = int(f * yc / zc + cy + 0.5)
                if ui < 0 or vi < 0 or ui >= W or vi >= H:
                    continue
                d = depth[vi, ui]
                if d <= 0:
                    continue
                sdf = d - zc
                if sdf < -trunc or sdf > carve * trunc:
                    continue
                v = sdf / trunc
                w = 1.0 / (1.0 + 0.25 * d * d)  # trust near views more
                if v > 1.0:
                    v = 1.0
                    w *= 0.5
                w0 = wgt[ix, iy, iz]
                tsdf[ix, iy, iz] = (tsdf[ix, iy, iz] * w0 + v * w) / (w0 + w)
                wgt[ix, iy, iz] = w0 + w
                if sdf < trunc:
                    wc = w * w
                    c0 = cw[ix, iy, iz]
                    for k in range(3):
                        col[ix, iy, iz, k] = (col[ix, iy, iz, k] * c0 + rgb[vi, ui, k] * wc) / (c0 + wc)
                    cw[ix, iy, iz] = c0 + wc


def local_floor(heights_by_frame, lo=-1.9, hi=-0.8):
    """Floor height below each camera: the lowest strong level among that frame's points, smoothed in time."""
    from scipy.ndimage import median_filter
    out = np.full(len(heights_by_frame), np.nan)
    bins = np.arange(lo, hi + 0.02, 0.02)
    for k, h in enumerate(heights_by_frame):
        hist = np.convolve(np.histogram(h, bins)[0], [1, 2, 1], 'same')
        if hist.max() < 150:
            continue
        peaks = [i for i in range(1, len(hist) - 1) if hist[i] >= hist[i - 1] and hist[i] >= hist[i + 1]
                 and hist[i] >= 0.4 * hist.max()]
        if peaks:
            out[k] = bins[peaks[0]] + 0.01
    ok = np.isfinite(out)
    if ok.sum() == 0:
        return np.full(len(out), -1.3)
    # A frame that doesn't see the floor picks a bench top instead. Reject estimates far from the running
    # median of their neighbours (~30 s), then fill and smooth.
    idx = np.arange(len(out))
    for half, tol in ((30, 0.15), (10, 0.08)):
        med = np.array([np.nanmedian(out[max(0, k - half):k + half + 1]) if np.isfinite(out[max(0, k - half):k + half + 1]).any()
                        else np.nan for k in idx])
        out = np.where(np.abs(out - med) <= tol, out, np.nan)
        if not np.isfinite(out).any():
            out = med
    ok = np.isfinite(out)
    out = np.interp(idx, idx[ok], out[ok])
    return median_filter(out, size=11, mode='nearest')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('out')
    ap.add_argument('--piece', default='0', help='OUT/sparse/<piece>')
    ap.add_argument('--name', default=None, help='output OUT/pieces/<name> (default: the piece number)')
    ap.add_argument('--voxel', type=float, default=0.02, help='TSDF cell, m')
    ap.add_argument('--trunc', type=float, default=0.12, help='TSDF truncation band, m')
    ap.add_argument('--max-depth', type=float, default=5.0, help='ignore depth beyond this, m')
    ap.add_argument('--edge', type=float, default=0.04, help='drop pixels whose relative depth gradient exceeds this')
    ap.add_argument('--max-spread', type=float, default=0.18)
    ap.add_argument('--t0', type=float, default=-1, help='only frames at or after this time in the walk, s')
    ap.add_argument('--t1', type=float, default=1e9, help='only frames before this time in the walk, s')
    ap.add_argument('--carve', type=float, default=1e6, help='carve free space only this many bands in front of a surface (default: all the way)')
    ap.add_argument('--min-weight', type=float, default=0.3, help='keep surface only where cells have this much weight')
    ap.add_argument('--min-fragment', type=int, default=3000, help='drop connected pieces with fewer triangles')
    a = ap.parse_args()

    import csv

    import open3d as o3d
    import pycolmap

    t_start = time.time()
    rec = pycolmap.Reconstruction(os.path.join(a.out, 'sparse', a.piece))
    cam = rec.cameras[next(iter(rec.cameras))]
    times = {}
    with open(os.path.join(a.out, 'frames.csv')) as fh:
        for r in csv.DictReader(fh):
            times[r['stem']] = float(r['t_a_s'])
    by_name = {im.name: im for im in rec.images.values() if im.has_pose}

    # Depth maps are on the phones' own (distorted) image grid, at DW x DH.
    first = sorted(glob.glob(os.path.join(a.out, 'depth', '*.npy')))[0]
    DH, DW = np.load(first).shape
    sx = cam.width / DW
    # Pinhole target grid for the TSDF: the same size, focal length scaled.
    f = cam.params[0] / sx
    cxp, cyp = DW / 2 - 0.5, DH / 2 - 0.5
    ii, jj = np.meshgrid(np.arange(DW, dtype=np.float64), np.arange(DH, dtype=np.float64))
    rays = np.stack([(ii - cxp) / f, (jj - cyp) / f, np.ones_like(ii)], -1)  # z = 1, per pinhole pixel
    dist = cam.img_from_cam(rays.reshape(-1, 3))  # where each pinhole ray lands in the real (distorted) image
    map_d = (dist / sx - 0.5).astype(np.float32).reshape(DH, DW, 2)  # into the depth grid
    map_c = (dist - 0.5).astype(np.float32).reshape(DH, DW, 2)  # into the full-size image

    # 1. Per-frame fit against COLMAP.
    items, scales = [], []
    for path in sorted(glob.glob(os.path.join(a.out, 'depth', '*.npy'))):
        n = os.path.basename(path).replace('.npy', '.jpg')
        im = by_name.get(n)
        if im is None or not (a.t0 <= times[n[:5]] < a.t1):
            continue
        R, t = pose(im)
        pts = [(p.xy, p.point3D_id) for p in im.points2D if p.has_point3D()]
        if len(pts) < 40:
            continue
        d = np.load(path).astype(np.float32)
        uv = np.array([q[0] for q in pts])
        X = np.array([rec.points3D[q[1]].xyz for q in pts])
        z = (X @ R.T + t)[:, 2]
        iu = np.clip((uv[:, 0] / sx).astype(int), 0, DW - 1)
        iv = np.clip((uv[:, 1] / sx).astype(int), 0, DH - 1)
        dp = d[iv, iu]
        ok = (z > 0) & (dp > 0.1)
        if ok.sum() < 40:
            continue
        uvn = np.stack([uv[ok, 0] / cam.width * 2 - 1, uv[ok, 1] / cam.height * 2 - 1], 1)
        coef, spread = fit_tilt(uvn, np.log(z[ok] / dp[ok]))
        items.append(dict(name=n, R=R, t=t, coef=coef, spread=spread, path=path))
        scales.append(coef[0])
    m_per_unit = float(np.exp(-np.median(scales)))
    kept = [it for it in items if it['spread'] <= a.max_spread]
    print(f'{len(items)} depth frames in piece {a.piece}, {len(kept)} kept; 1 COLMAP unit = {m_per_unit:.3f} m', flush=True)

    # Corrected depth (metres) on the distorted grid.
    gu, gv = np.meshgrid((np.arange(DW) + 0.5) / DW * 2 - 1, (np.arange(DH) + 0.5) / DH * 2 - 1)

    def corrected(it):
        d = np.load(it['path']).astype(np.float32)
        c = it['coef']
        d = d * np.exp(c[0] + c[1] * gu + c[2] * gv).astype(np.float32) * m_per_unit
        gy, gx = np.gradient(d)
        bad = np.hypot(gx, gy) / np.maximum(d, 1e-3) > a.edge
        bad = cv2.dilate(bad.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        d[bad] = 0
        return d

    # 2. Up: the phones were held level, so up is the direction most nearly perpendicular to every phone's
    #    left-right axis (unlike the mean image-up, this doesn't lean with how far they were tilted down).
    rights = np.array([it['R'].T @ [1.0, 0, 0] for it in kept])
    ups = np.array([it['R'].T @ [0, -1.0, 0] for it in kept])
    up = np.linalg.eigh(rights.T @ rights)[1][:, 0]
    up = up if up @ ups.mean(0) > 0 else -up
    centres = np.array([-it['R'].T @ it['t'] * m_per_unit for it in kept])
    # The floor below each frame, from that frame's own points (the model can bend slightly over a long walk).
    rng = np.random.default_rng(0)
    hts, sample = [], []
    for it, C in zip(kept, centres):
        dd = cv2.remap(corrected(it), map_d[..., 0], map_d[..., 1], cv2.INTER_NEAREST)
        sel = (rng.random(dd.shape) < 0.05) & (dd > 0.2) & (dd < a.max_depth)
        X = (rays[sel] * dd[sel][:, None] - it['t'] * m_per_unit) @ it['R']
        hts.append((X - C) @ up)
        sample.append(X[::4])
    floor_rel = local_floor(hts)  # per kept frame, relative to its camera
    floor_abs = centres @ up + floor_rel
    fl = float(np.median(floor_abs))
    print(f'phones {-np.median(floor_rel):.2f} m above the floor (5-95%: {-np.percentile(floor_rel, 95):.2f}-'
          f'{-np.percentile(floor_rel, 5):.2f}); floor level spread {np.percentile(floor_abs, 95) - np.percentile(floor_abs, 5):.2f} m', flush=True)

    # World frame for this piece: z up, the median floor at 0, x along the walk's main direction.
    zax = up
    walk = centres - centres.mean(0)
    walk -= np.outer(walk @ zax, zax)
    xax = np.linalg.eigh(walk.T @ walk)[1][:, -1]
    xax -= (xax @ zax) * zax
    xax /= np.linalg.norm(xax)
    yax = np.cross(zax, xax)
    Rw = np.stack([xax, yax, zax])
    tw = np.array([0, 0, -fl])  # metres in the COLMAP frame -> this piece's frame: Rw @ p + tw

    # 3. TSDF on a dense grid around the points.
    S = np.concatenate(sample) @ Rw.T + tw
    lo_w = np.percentile(S, 0.5, 0) - 0.3
    hi_w = np.percentile(S, 99.5, 0) + 0.3
    lo_w[2] = max(lo_w[2], -0.1)
    dims = np.ceil((hi_w - lo_w) / a.voxel).astype(int)
    print(f'grid {dims.tolist()} = {np.prod(dims) / 1e6:.0f} M cells of {a.voxel * 100:g} cm', flush=True)
    tsdf = np.ones(dims, np.float32)
    wgt = np.zeros(dims, np.float32)
    colg = np.zeros((*dims, 3), np.float32)
    cwg = np.zeros(dims, np.float32)
    corners = np.array([[x, y, 1.0] for x in (-cxp / f, (DW - cxp) / f) for y in (-cyp / f, (DH - cyp) / f)])
    floor_c = 0
    for k, it in enumerate(kept):
        R, t = it['R'], it['t']
        Rc = R @ Rw.T
        tc = t * m_per_unit - Rc @ tw
        C = -Rc.T @ tc
        dd = cv2.remap(corrected(it), map_d[..., 0], map_d[..., 1], cv2.INTER_NEAREST)
        # Put anything below this frame's floor back onto it (the polished floor mirrors the room).
        flz = floor_abs[k] - fl
        rw = rays @ Rc
        hz = C[2] + dd * rw[..., 2]
        under = (rw[..., 2] < -0.02) & (dd > 0) & (hz < flz)
        dd[under] = ((flz - C[2]) / rw[..., 2])[under]
        floor_c += int(under.sum())
        dd[(dd > a.max_depth) | (dd < 0.15)] = 0
        img = cv2.imread(os.path.join(a.out, 'images', it['name']))
        rgb = cv2.remap(img, map_c[..., 0], map_c[..., 1], cv2.INTER_LINEAR)[:, :, ::-1].astype(np.float32)
        # The frustum's box, clipped to the grid.
        pts = np.concatenate([C[None], (corners * a.max_depth) @ Rc + C])
        lo_i = np.clip(np.floor((pts.min(0) - lo_w) / a.voxel).astype(np.int64), 0, dims)
        hi_i = np.clip(np.ceil((pts.max(0) - lo_w) / a.voxel).astype(np.int64) + 1, 0, dims)
        integrate(tsdf, wgt, colg, cwg, lo_w, a.voxel, lo_i, hi_i, dd.astype(np.float32), rgb, f, cxp, cyp,
                  Rc, tc, a.trunc, a.max_depth, a.carve)
        if k % 50 == 0:
            print(f'  {k + 1}/{len(kept)} {it["name"]} {time.time() - t_start:.0f} s', flush=True)

    from skimage.measure import marching_cubes
    mask = wgt > a.min_weight
    verts, faces, _, _ = marching_cubes(tsdf, 0.0, spacing=(a.voxel,) * 3, mask=mask, gradient_direction='ascent')
    idx = np.clip((verts / a.voxel).round().astype(int), 0, dims - 1)
    vcol = colg[idx[:, 0], idx[:, 1], idx[:, 2]] / 255.0
    verts = verts + lo_w + 0.5 * a.voxel
    mesh = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(verts.astype(np.float64)),
                                     o3d.utility.Vector3iVector(faces.astype(np.int32)))
    mesh.vertex_colors = o3d.utility.Vector3dVector(vcol.clip(0, 1).astype(np.float64))
    nt0 = len(mesh.triangles)
    cl, cnt, _ = mesh.cluster_connected_triangles()
    cl, cnt = np.asarray(cl), np.asarray(cnt)
    mesh.remove_triangles_by_mask(cnt[cl] < a.min_fragment)
    mesh.remove_unreferenced_vertices()
    print(f'mesh: {nt0} triangles, {len(mesh.triangles)} after dropping fragments; '
          f'{floor_c / max(1, len(kept)):.0f} px per frame put back on the floor; {time.time() - t_start:.0f} s', flush=True)

    dst = os.path.join(a.out, 'pieces', a.name or a.piece)
    os.makedirs(dst, exist_ok=True)
    o3d.io.write_triangle_mesh(os.path.join(dst, 'mesh.ply'), mesh)
    cams = {}
    for im in by_name.values():
        R, t = pose(im)
        Rc = R @ Rw.T
        tc = t * m_per_unit - Rc @ tw
        cams[im.name] = dict(R=Rc.tolist(), t=tc.tolist(), C=(-Rc.T @ tc).tolist(), time=times[im.name[:5]])
    json.dump(dict(piece=a.piece, m_per_unit=m_per_unit, Rw=Rw.tolist(), tw=tw.tolist(), voxel=a.voxel,
                   trunc=a.trunc, frames_fused=len(kept), triangles=len(mesh.triangles),
                   floor_by_time=sorted((times[it['name'][:5]], float(v - fl)) for it, v in zip(kept, floor_abs)),
                   camera=dict(width=cam.width, height=cam.height, params=list(map(float, cam.params)),
                               model=str(cam.model)), cams=cams),
              open(os.path.join(dst, 'frame.json'), 'w'))


if __name__ == '__main__':
    main()
