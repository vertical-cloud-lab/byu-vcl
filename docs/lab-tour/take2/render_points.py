"""Render the fused point cloud: a fly-through along the real walk, an overview
orbit with the ceiling cut away, and a top-down plan with the path drawn on it.

    python take2/render_points.py OUT [--only tour,compare] [--t0 18] [--speed 3]

Everything is rendered on CPU with a numba z-buffer that splats each point as a
small square sized by its distance, then shaded with eye-dome lighting so the
shapes read without normals. "Up" comes from the phones themselves: they were
held level, so their average image-up direction is the room's vertical; the
floor is the densest level 0.6-2.2 m below them (refined to that level's own
normal), and the room is turned so its long axis runs left-right. --only picks
from plan, overview, compare, orbit, tour and ply; each writes OUT/render/<name>
(.png or .mp4; ply writes cloud.ply).
"""
import argparse
import csv
import json
import os
import subprocess

import cv2
import numba
import numpy as np
from scipy.ndimage import gaussian_filter1d

BG = np.array([22, 22, 26], np.uint8)


@numba.njit(cache=True)
def splat(P, C, R, t, f, cx, cy, W, H, rad, maxh, img, zb):
    for i in range(P.shape[0]):
        x = R[0, 0] * P[i, 0] + R[0, 1] * P[i, 1] + R[0, 2] * P[i, 2] + t[0]
        y = R[1, 0] * P[i, 0] + R[1, 1] * P[i, 1] + R[1, 2] * P[i, 2] + t[1]
        z = R[2, 0] * P[i, 0] + R[2, 1] * P[i, 1] + R[2, 2] * P[i, 2] + t[2]
        if z < 0.15:
            continue
        u = f * x / z + cx
        v = f * y / z + cy
        if u < -8 or v < -8 or u > W + 8 or v > H + 8:
            continue
        h = int(f * rad / z)
        if h > maxh:
            h = maxh
        ui = int(u)
        vi = int(v)
        for vv in range(vi - h, vi + h + 1):
            if vv < 0 or vv >= H:
                continue
            for uu in range(ui - h, ui + h + 1):
                if uu < 0 or uu >= W:
                    continue
                if z < zb[vv, uu]:
                    zb[vv, uu] = z
                    img[vv, uu, 0] = C[i, 0]
                    img[vv, uu, 1] = C[i, 1]
                    img[vv, uu, 2] = C[i, 2]


@numba.njit(cache=True)
def splat_ortho(P, C, x0, y0, scale, W, H, h, img, zb):
    # Looking straight down: keep the highest point per pixel.
    for i in range(P.shape[0]):
        u = int((P[i, 0] - x0) * scale)
        v = int((y0 - P[i, 1]) * scale)
        z = -P[i, 2]
        for vv in range(v - h, v + h + 1):
            if vv < 0 or vv >= H:
                continue
            for uu in range(u - h, u + h + 1):
                if uu < 0 or uu >= W:
                    continue
                if z < zb[vv, uu]:
                    zb[vv, uu] = z
                    img[vv, uu, 0] = C[i, 0]
                    img[vv, uu, 1] = C[i, 1]
                    img[vv, uu, 2] = C[i, 2]


def edl(img, zb, strength=0.6):
    """Eye-dome lighting: darken pixels that sit behind their neighbours."""
    ok = np.isfinite(zb)
    lz = np.where(ok, np.log(np.where(ok, zb, 1.0)), 0)
    acc = np.zeros_like(lz)
    for dy, dx in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)):
        n = np.roll(np.roll(lz, dy, 0), dx, 1)
        nok = np.roll(np.roll(ok, dy, 0), dx, 1)
        acc += np.where(nok, np.maximum(0, lz - n), 0.25)
    shade = np.exp(-strength * 30 * acc / 8)
    out = img.astype(np.float32) * shade[..., None]
    out[~ok] = BG
    return out.clip(0, 255).astype(np.uint8)


def look_at(eye, target, up):
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up)
    right /= np.linalg.norm(right)
    down = np.cross(fwd, right)
    R = np.stack([right, down, fwd])  # rows: camera x (right), y (down), z (forward)
    return R, -R @ eye


class Renderer:
    def __init__(self, P, C, W=1280, H=720, hfov=80, rad=0.012):
        self.P, self.C, self.W, self.H = P, C, W, H
        self.f = (W / 2) / np.tan(np.radians(hfov) / 2)
        self.rad = rad

    def __call__(self, eye, target, up=np.array([0, 0, 1.0]), maxh=4):
        R, t = look_at(np.asarray(eye, float), np.asarray(target, float), up)
        return self.pose(R, t, maxh)

    def pose(self, R, t, maxh=4):
        img = np.empty((self.H, self.W, 3), np.uint8)
        img[:] = BG
        zb = np.full((self.H, self.W), np.inf, np.float32)
        splat(self.P, self.C, R, t, self.f, self.W / 2, self.H / 2, self.W, self.H, self.rad, maxh, img, zb)
        return edl(img, zb)


def label(img, text, sub=None):
    cv2.putText(img, text, (24, 44), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    if sub:
        cv2.putText(img, sub, (24, 76), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1, cv2.LINE_AA)
    return img


def encoder(path, W, H, fps):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '23',
                             '-preset', 'medium', '-movflags', '+faststart', path], stdin=subprocess.PIPE)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('out')
    ap.add_argument('--speed', type=float, default=3.0, help='tour: times real speed')
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--title', default='CB154, reconstructed from two phone videos')
    ap.add_argument('--only', default='plan,overview,orbit,tour')
    ap.add_argument('--t0', type=float, default=0, help='tour: start at this time in the walk, s')
    ap.add_argument('--t1', type=float, default=1e9, help='tour: end at this time in the walk, s')
    ap.add_argument('--tour-file', default='tour.mp4', help='tour: output name in OUT/render')
    a = ap.parse_args()
    only = a.only.split(',')
    rdir = os.path.join(a.out, 'render')
    os.makedirs(rdir, exist_ok=True)

    import pycolmap
    d = np.load(os.path.join(a.out, 'dense.npz'))
    P, C = d['xyz'].astype(np.float64), d['rgb']
    m = float(d['m_per_unit'])
    rec = pycolmap.Reconstruction(os.path.join(a.out, 'sparse', '0'))

    # Camera centres and viewing directions per moment, in metres.
    cams = {}
    for im in rec.images.values():
        if not im.has_pose:
            continue
        pz = im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world
        M = pz.matrix()
        R, t = M[:, :3], M[:, 3]
        cams[im.name] = (-R.T @ t * m, R.T @ [0, 0, 1.0], R.T @ [0, -1.0, 0], R, t)
    # Up: the phones' average image-up, then refined to the floor's own normal.
    # The floor is the densest level 0.6-2.2 m below the phones. Taking the lowest
    # points instead fails here: the polished floor mirrors the room, and the depth
    # network puts those reflections below it.
    up = np.mean([v[2] for v in cams.values()], 0)
    up /= np.linalg.norm(up)
    centres = np.array([v[0] for v in cams.values()])
    rng = np.random.default_rng(0)
    for _ in range(3):
        h = P @ up
        ph = np.median(centres @ up)
        hist, edges = np.histogram(h, np.arange(ph - 2.2, ph - 0.6, 0.02))
        fl = edges[np.argmax(hist)] + 0.01
        sel = np.flatnonzero(np.abs(h - fl) < 0.03)
        Q = P[rng.choice(sel, min(len(sel), 200000), replace=False)]
        n = np.linalg.svd(Q - Q.mean(0), full_matrices=False)[2][-1]
        n = n if n @ up > 0 else -n
        if np.degrees(np.arccos(np.clip(n @ up, -1, 1))) < 15:
            up = n
    floor_level = fl
    # Rotate so up is +z, then turn about z so the room's long axis is x.
    z = up
    x = np.cross([0, 1.0, 0] if abs(up[1]) < 0.9 else [1.0, 0, 0], z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    Rw = np.stack([x, y, z])
    P = P @ Rw.T
    P[:, 2] -= floor_level
    keep = (P[:, 2] > -0.05) & (P[:, 2] < 3.2)
    xy = P[keep, :2] - P[keep, :2].mean(0)
    evals, evecs = np.linalg.eigh(np.cov(xy.T))
    ax = evecs[:, -1]
    ang = np.arctan2(ax[1], ax[0])
    Rz = np.array([[np.cos(-ang), -np.sin(-ang), 0], [np.sin(-ang), np.cos(-ang), 0], [0, 0, 1]])
    Rw = Rz @ Rw
    P = d['xyz'].astype(np.float64) @ Rw.T
    floor = floor_level
    P[:, 2] -= floor
    lo, hi = np.percentile(P[keep, :2], 0.2, 0), np.percentile(P[keep, :2], 99.8, 0)
    inside = np.all((P[:, :2] > lo - 0.5) & (P[:, :2] < hi + 0.5), 1) & keep
    P, C = P[inside], C[inside]
    centre = (lo + hi) / 2

    def tw(p):
        q = Rw @ p
        q[2] -= floor
        return q

    # The walk, in time order: midpoint of the two phones where both were solved.
    stems = sorted({n[:5] for n in cams})
    tl, path, look = [], [], []
    times = {}
    with open(os.path.join(a.out, 'frames.csv')) as fh:
        for r in csv.DictReader(fh):
            times[r['stem']] = float(r['t_a_s'])
    for s in stems:
        got = [cams[f'{s}_{k}.jpg'] for k in 'AB' if f'{s}_{k}.jpg' in cams]
        tl.append(times[s])
        path.append(tw(np.mean([g[0] for g in got], 0)))
        look.append(Rw @ np.mean([g[1] for g in got], 0))
    tl, path, look = np.array(tl), np.array(path), np.array(look)
    sp = gaussian_filter1d(path, 2.0, axis=0)
    sl = gaussian_filter1d(look, 3.0, axis=0)
    sl /= np.linalg.norm(sl, axis=1, keepdims=True)
    height = np.percentile(P[:, 2], 99)
    info = {'points': int(len(P)), 'walk_m': float(np.linalg.norm(np.diff(sp, axis=0), axis=1).sum()),
            'extent_m': (hi - lo).round(2).tolist(), 'top_of_points_m': round(float(height), 2),
            'phone_height_m': round(float(np.median(path[:, 2])), 2)}
    if all(f'{s}_A.jpg' in cams and f'{s}_B.jpg' in cams for s in stems[:1]):
        base = [np.linalg.norm(cams[f'{s}_A.jpg'][0] - cams[f'{s}_B.jpg'][0]) for s in stems
                if f'{s}_A.jpg' in cams and f'{s}_B.jpg' in cams]
        info['phone_spacing_m_median'] = round(float(np.median(base)), 3)
    print(json.dumps(info), flush=True)
    json.dump(info, open(os.path.join(rdir, 'render.json'), 'w'), indent=1)

    if 'ply' in only:
        # The levelled cloud (metres, z up, floor at z = 0) on a 3 cm grid, for MeshLab / CloudCompare / Blender.
        key = np.floor(P / 0.03).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        n = len(first)
        xyz = np.zeros((n, 3))
        rgb = np.zeros((n, 3))
        cnt = np.bincount(inv.ravel(), minlength=n)[:, None]
        np.add.at(xyz, inv.ravel(), P)
        np.add.at(rgb, inv.ravel(), C.astype(float))
        xyz, rgb = (xyz / cnt).astype('<f4'), (rgb / cnt).round().astype('u1')
        v = np.empty(n, dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('red', 'u1'), ('green', 'u1'), ('blue', 'u1')])
        v['x'], v['y'], v['z'] = xyz.T
        v['red'], v['green'], v['blue'] = rgb.T
        with open(os.path.join(rdir, 'cloud.ply'), 'wb') as fh:
            fh.write((f'ply\nformat binary_little_endian 1.0\nelement vertex {n}\n'
                      'property float x\nproperty float y\nproperty float z\n'
                      'property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n').encode())
            fh.write(v.tobytes())
        print(f'ply: {n} points', flush=True)

    cut = P[:, 2] < min(2.3, height - 0.2)  # ceiling cut for views from above
    Pc, Cc = np.ascontiguousarray(P[cut]), np.ascontiguousarray(C[cut])

    if 'plan' in only:
        scale = 1100 / max(hi - lo)
        Wp, Hp = int((hi - lo)[0] * scale) + 80, int((hi - lo)[1] * scale) + 80
        img = np.empty((Hp, Wp, 3), np.uint8)
        img[:] = BG
        zb = np.full((Hp, Wp), np.inf, np.float32)
        nf = Pc[:, 2] > 0.06  # leave the floor out, so walls and furniture read
        splat_ortho(np.ascontiguousarray(Pc[nf]), np.ascontiguousarray(Cc[nf]), lo[0] - 40 / scale, hi[1] + 40 / scale, scale, Wp, Hp, 1, img, zb)
        img = np.ascontiguousarray(img)
        pts = np.stack([(sp[:, 0] - lo[0]) * scale + 40, (hi[1] - sp[:, 1]) * scale + 40], 1).astype(np.int32)
        cv2.polylines(img, [pts], False, (255, 200, 60), 2, cv2.LINE_AA)
        cv2.circle(img, tuple(int(v) for v in pts[0]), 7, (80, 220, 120), -1, cv2.LINE_AA)
        cv2.circle(img, tuple(int(v) for v in pts[-1]), 7, (240, 80, 80), -1, cv2.LINE_AA)
        # 1 m scale bar
        y0 = Hp - 22
        cv2.line(img, (40, y0), (40 + int(scale), y0), (255, 255, 255), 3)
        cv2.putText(img, '1 m', (40, y0 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        label(img, 'Top-down, floor and ceiling left out', 'walk: green = start, red = end')
        cv2.imwrite(os.path.join(rdir, 'plan.png'), img[:, :, ::-1])
        print('plan done', flush=True)

    rr = Renderer(Pc, Cc)
    c3 = np.array([centre[0], centre[1], 0.8])
    span = max(hi - lo)
    # Depth points only exist on surfaces the phones faced, so look from the walk's side.
    side = sp[:, :2].mean(0) - np.median(Pc[:, :2], 0)
    side = side / (np.linalg.norm(side) + 1e-9)
    if 'overview' in only:
        eye = c3 + np.array([side[0] * 0.75 * span, side[1] * 0.75 * span, 0.65 * span])
        img = rr(eye, c3)
        label(img, a.title, 'ceiling cut at 2.3 m; colours are the phones\' own')
        cv2.imwrite(os.path.join(rdir, 'overview.png'), img[:, :, ::-1])
        print('overview done', flush=True)

    if 'compare' in only:
        # Real frame beside the cloud rendered from that phone's solved pose.
        cam = rec.cameras[next(iter(rec.cameras))]
        hf = 2 * np.degrees(np.arctan(cam.width / 2 / cam.params[0]))
        rp = Renderer(np.ascontiguousarray(P), np.ascontiguousarray(C), W=640, H=360, hfov=hf, rad=0.01)
        names = [f'{s}_A.jpg' for s in stems if f'{s}_A.jpg' in cams]
        picks = [names[int(k)] for k in np.linspace(0.08, 0.92, 4) * (len(names) - 1)]
        rows = []
        for n in picks:
            Rc, tc = cams[n][3], cams[n][4]
            R2 = Rc @ Rw.T
            t2 = R2 @ np.array([0, 0, floor]) + m * tc
            ren = rp.pose(R2, t2, maxh=3)
            real = cv2.resize(cv2.imread(os.path.join(a.out, 'images', n)), (640, 360))[:, :, ::-1].copy()
            cv2.putText(real, f'phone, t = {times[n[:-6]]:.0f} s', (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2, cv2.LINE_AA)
            cv2.putText(ren, 'point cloud, same pose', (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2, cv2.LINE_AA)
            rows.append(np.hstack([real, ren]))
        cv2.imwrite(os.path.join(rdir, 'compare.png'), np.vstack(rows)[:, :, ::-1])
        print('compare done', flush=True)

    if 'orbit' in only:
        n = a.fps * 12
        enc = encoder(os.path.join(rdir, 'orbit.mp4'), rr.W, rr.H, a.fps)
        for k in range(n):
            th = 2 * np.pi * k / n - np.pi / 2
            eye = c3 + np.array([0.7 * span * np.cos(th), 0.7 * span * np.sin(th), 0.6 * span])
            enc.stdin.write(label(rr(eye, c3), a.title).tobytes())
        enc.stdin.close()
        enc.wait()
        print('orbit done', flush=True)

    if 'tour' in only:
        full = Renderer(np.ascontiguousarray(P), np.ascontiguousarray(C), hfov=75)
        ta, tb = max(tl[0], a.t0), min(tl[-1], a.t1)
        dur = (tb - ta) / a.speed
        n = int(dur * a.fps)
        enc = encoder(os.path.join(rdir, a.tour_file), full.W, full.H, a.fps)
        for k in range(n):
            tt = ta + k / a.fps * a.speed
            pos = np.array([np.interp(tt, tl, sp[:, i]) for i in range(3)])
            dirn = np.array([np.interp(tt, tl, sl[:, i]) for i in range(3)])
            dirn /= np.linalg.norm(dirn)
            dirn[2] = np.clip(dirn[2], -0.55, 0.45)
            dirn /= np.linalg.norm(dirn)
            eye = pos - 0.6 * dirn + np.array([0, 0, 0.25])
            img = full(eye, pos + 1.5 * dirn)
            label(img, a.title, f'following the real walk at {a.speed:g}x, {int(tt) // 60}:{int(tt) % 60:02d} into it')
            enc.stdin.write(img.tobytes())
        enc.stdin.close()
        enc.wait()
        print('tour done', flush=True)


if __name__ == '__main__':
    main()
