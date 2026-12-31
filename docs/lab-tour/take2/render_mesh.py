"""Render mesh.py's pieces: a fly-through along the real walk, orbits, and real-vs-model stills.

    python take2/render_mesh.py OUT --plan take2/plan.json            # OUT/render/tour.mp4
    python take2/render_mesh.py OUT --compare corner:139,corner:147   # OUT/render/compare.jpg

Rendering is a small numba rasterizer on the CPU, one frame per core: z-buffered triangles, colours straight
from the mesh with no lighting added, so they are the phones' own. (Mesa's software GPU, through Open3D,
took about 1 s a frame; this takes about 0.3 s.) Wherever the mesh has nothing, the frame is filled from
its surroundings (push-pull), so no pixel is left empty. Those fills are smooth smudges, not detail.

plan.json is a list of shots, played in order with a short cross-fade between them:
  {"piece": "corner", "kind": "walk", "t0": 134, "t1": 158, "speed": 2, "title": "..."}
      follows the phones (their smoothed midpoint, 0.45 m behind and 0.2 m above, looking where they looked)
  {"piece": "corner", "kind": "orbit", "t0": 134, "t1": 158, "seconds": 8, "title": "...", "sub": "..."}
      an arc of +-40 degrees around the spot the phones looked at most, on their side of it
"""
import argparse
import json
import os
import subprocess
import time

import cv2
import numba
import numpy as np
from scipy.ndimage import gaussian_filter1d

BG = (0.09, 0.09, 0.1)


def fill_holes(img, valid):
    """Push-pull: fill pixels where valid is False from a pyramid of the valid ones."""
    I = img.astype(np.float32) * valid[..., None]
    Wt = valid.astype(np.float32)
    pyr = [(I, Wt)]
    while min(I.shape[:2]) > 8:
        h, w = I.shape[0] // 2, I.shape[1] // 2
        I = cv2.resize(I, (w, h), interpolation=cv2.INTER_AREA)
        Wt = cv2.resize(Wt, (w, h), interpolation=cv2.INTER_AREA)
        pyr.append((I, Wt))
    I, Wt = pyr[-1]
    out = I / np.maximum(Wt, 1e-6)[..., None]
    if (Wt <= 0).any():
        out[Wt <= 0] = (I.reshape(-1, 3).sum(0) / max(Wt.sum(), 1e-6))
    for I, Wt in reversed(pyr[:-1]):
        up = cv2.resize(out, (I.shape[1], I.shape[0]), interpolation=cv2.INTER_LINEAR)
        cur = I / np.maximum(Wt, 1e-6)[..., None]
        a = np.clip(Wt * 1.0, 0, 1)[..., None]
        out = a * cur + (1 - a) * up
    res = img.astype(np.float32).copy()
    res[~valid] = out[~valid]
    return res.clip(0, 255).astype(np.uint8)


def look_at(eye, target, up=(0, 0, 1.0)):
    eye, target, up = (np.asarray(v, float) for v in (eye, target, up))
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up)
    right /= np.linalg.norm(right)
    down = np.cross(fwd, right)
    R = np.stack([right, down, fwd])
    return R, -R @ eye


@numba.njit(cache=True, fastmath=True)
def raster(V, F, Cv, R, t, f, cx, cy, img, zbuf, near):
    """Z-buffered triangles with perspective-correct colour, both sides drawn, one CPU core."""
    H, W = zbuf.shape
    n = V.shape[0]
    xs = np.empty(n, np.float32)
    ys = np.empty(n, np.float32)
    zs = np.empty(n, np.float32)
    for i in range(n):
        x = R[0, 0] * V[i, 0] + R[0, 1] * V[i, 1] + R[0, 2] * V[i, 2] + t[0]
        y = R[1, 0] * V[i, 0] + R[1, 1] * V[i, 1] + R[1, 2] * V[i, 2] + t[1]
        z = R[2, 0] * V[i, 0] + R[2, 1] * V[i, 1] + R[2, 2] * V[i, 2] + t[2]
        zs[i] = z
        if z > near:
            xs[i] = f * x / z + cx
            ys[i] = f * y / z + cy
    for k in range(F.shape[0]):
        a, b, c = F[k, 0], F[k, 1], F[k, 2]
        za, zb, zc = zs[a], zs[b], zs[c]
        if za <= near or zb <= near or zc <= near:
            continue
        x0, y0, x1, y1, x2, y2 = xs[a], ys[a], xs[b], ys[b], xs[c], ys[c]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if area == 0:
            continue
        minx = max(int(min(x0, x1, x2)), 0)
        maxx = min(int(max(x0, x1, x2)) + 1, W - 1)
        miny = max(int(min(y0, y1, y2)), 0)
        maxy = min(int(max(y0, y1, y2)) + 1, H - 1)
        if minx > maxx or miny > maxy:
            continue
        inv = 1.0 / area
        ia, ib, ic = 1.0 / za, 1.0 / zb, 1.0 / zc
        for py in range(miny, maxy + 1):
            sy = py + 0.5
            for px in range(minx, maxx + 1):
                sx = px + 0.5
                w0 = ((x1 - sx) * (y2 - sy) - (x2 - sx) * (y1 - sy)) * inv
                w1 = ((x2 - sx) * (y0 - sy) - (x0 - sx) * (y2 - sy)) * inv
                w2 = 1.0 - w0 - w1
                if w0 < 0 or w1 < 0 or w2 < 0:
                    continue
                iz = w0 * ia + w1 * ib + w2 * ic
                z = 1.0 / iz
                if z < zbuf[py, px]:
                    zbuf[py, px] = z
                    for ch in range(3):
                        img[py, px, ch] = (w0 * Cv[a, ch] * ia + w1 * Cv[b, ch] * ib + w2 * Cv[c, ch] * ic) * z


class Scene:
    """CPU renderer for one piece's mesh at a time (a numba rasterizer: Mesa's software GPU took ~1 s a frame)."""

    def __init__(self, W, H, hfov):
        self.W, self.H = W, H
        self.f = (W / 2) / np.tan(np.radians(hfov) / 2)
        self.piece = None

    def load(self, mesh_path, piece, ceiling=2.3):
        if piece == self.piece:
            return
        import open3d as o3d
        mesh = o3d.io.read_triangle_mesh(mesh_path)
        self.V = np.asarray(mesh.vertices, np.float32)
        self.F = np.asarray(mesh.triangles, np.int32)
        self.C = (np.asarray(mesh.vertex_colors) * 255).astype(np.float32)
        self.Fcut = np.ascontiguousarray(self.F[~(self.V[self.F][:, :, 2] > ceiling).any(1)])
        self.mode = 'full'
        self.piece = piece

    def show(self, which):
        self.mode = which

    def render(self, R, t, f=None, fill=True):
        f = self.f if f is None else f
        img = np.zeros((self.H, self.W, 3), np.float32)
        zbuf = np.full((self.H, self.W), np.inf, np.float32)
        F = self.F if self.mode == 'full' else self.Fcut
        raster(self.V, F, self.C, np.asarray(R, np.float32), np.asarray(t, np.float32), np.float32(f),
               np.float32(self.W / 2), np.float32(self.H / 2), img, zbuf, np.float32(0.05))
        valid = np.isfinite(zbuf)
        img = img.clip(0, 255).astype(np.uint8)
        if not fill:
            return img, valid
        return fill_holes(img, valid), float(1 - valid.mean())


def walk_path(frame, t0, t1, sigma_s=1.2):
    """Midpoint of the two phones per moment, with their mean viewing direction, smoothed.

    A few frames in a long model are placed metres off; a moment is dropped if its two phones solve more
    than 1.2 m apart, or if it sits more than 0.6 m from the median of the moments around it."""
    cams = frame['cams']
    by_stem = {}
    for n, c in cams.items():
        by_stem.setdefault(n[:5], []).append(c)
    rows = []
    for s, cs in sorted(by_stem.items()):
        tt = cs[0]['time']
        if not (t0 - 3 <= tt <= t1 + 3):
            continue
        if len(cs) == 2 and np.linalg.norm(np.subtract(cs[0]['C'], cs[1]['C'])) > 1.2:
            continue
        C = np.mean([c['C'] for c in cs], 0)
        d = np.mean([np.asarray(c['R']).T @ [0, 0, 1.0] for c in cs], 0)
        rows.append((tt, *C, *d))
    rows = np.array(rows)
    for _ in range(2):
        med = np.array([np.median(rows[max(0, k - 6):k + 7, 1:4], 0) for k in range(len(rows))])
        rows = rows[np.linalg.norm(rows[:, 1:4] - med, axis=1) < 0.6]
    tl = rows[:, 0]
    step = np.median(np.diff(tl))
    P = gaussian_filter1d(rows[:, 1:4], sigma_s / step, axis=0, mode='nearest')
    D = gaussian_filter1d(rows[:, 4:7], 1.5 * sigma_s / step, axis=0, mode='nearest')
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    return tl, P, D


def label(img, text, sub=None):
    img = np.ascontiguousarray(img)
    for (txt, y, s, th, col) in ((text, 44, 0.9, 2, (255, 255, 255)), (sub, 76, 0.6, 1, (215, 215, 215))):
        if not txt:
            continue
        cv2.putText(img, txt, (24, y), cv2.FONT_HERSHEY_SIMPLEX, s, (0, 0, 0), th + 3, cv2.LINE_AA)
        cv2.putText(img, txt, (24, y), cv2.FONT_HERSHEY_SIMPLEX, s, col, th, cv2.LINE_AA)
    return img


def encoder(path, W, H, fps):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                             '-preset', 'medium', '-movflags', '+faststart', path], stdin=subprocess.PIPE)


def compare(a, sc):
    """Each real frame beside the mesh rendered from that phone's solved pose (same focal length)."""
    rows = []
    for item in a.compare.split(','):
        pc, tt = item.split(':')
        fr = json.load(open(os.path.join(a.out, 'pieces', pc, 'frame.json')))
        sc.load(os.path.join(a.out, 'pieces', pc, 'mesh.ply'), pc)
        sc.show('full')
        names = sorted(n for n in fr['cams'] if n.endswith('_A.jpg'))
        n = min(names, key=lambda q: abs(fr['cams'][q]['time'] - float(tt)))
        c = fr['cams'][n]
        fcam = fr['camera']['params'][0] * sc.W / fr['camera']['width']
        img, valid = sc.render(np.asarray(c['R']), np.asarray(c['t']), f=fcam, fill=False)
        filled = fill_holes(img, valid)
        real = cv2.resize(cv2.imread(os.path.join(a.out, 'images', n)), (sc.W, sc.H))[:, :, ::-1]
        real = cv2.resize(real, (640, 360), interpolation=cv2.INTER_AREA).copy()
        ren = cv2.resize(filled, (640, 360), interpolation=cv2.INTER_AREA).copy()
        tt = c['time']
        for im, txt in ((real, f'phone, {int(tt) // 60}:{int(tt) % 60:02d}'), (ren, 'mesh, same pose')):
            cv2.putText(im, txt, (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4, cv2.LINE_AA)
            cv2.putText(im, txt, (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2, cv2.LINE_AA)
        rows.append(np.hstack([real, ren]))
    out = os.path.join(a.out, 'render', 'compare.jpg')
    cv2.imwrite(out, np.vstack(rows)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('compare ->', out)


def shot_jobs(a, plan):
    """Every frame of the tour as a camera pose, so the frames can be rendered in parallel."""
    jobs = []
    for k, shot in enumerate(plan):
        pc = str(shot['piece'])
        fr = json.load(open(os.path.join(a.out, 'pieces', pc, 'frame.json')))
        base = dict(shot=k, piece=pc, ceiling=shot.get('ceiling', 2.3), title=shot.get('title', ''))
        if shot['kind'] == 'walk':
            tl, P, D = walk_path(fr, shot['t0'], shot['t1'])
            ta, tb = max(tl[0], shot['t0']), min(tl[-1], shot['t1'])
            speed = shot.get('speed', 3)
            n = int((tb - ta) / speed * a.fps)
            back, rise = shot.get('back', a.back), shot.get('raise', a.raise_)
            for i in range(0, n, a.every):
                tt = ta + i / a.fps * speed
                pos = np.array([np.interp(tt, tl, P[:, j]) for j in range(3)])
                d = np.array([np.interp(tt, tl, D[:, j]) for j in range(3)])
                d /= np.linalg.norm(d)
                d[2] = np.clip(d[2], -0.6, 0.35)
                d /= np.linalg.norm(d)
                flat = d * [1, 1, 0]
                flat /= max(np.linalg.norm(flat), 1e-6)
                eye = pos - back * flat + [0, 0, rise]
                R, t = look_at(eye, pos + 1.5 * d)
                sub = shot.get('sub', f'following the real walk at {speed:g}x, {int(tt) // 60}:{int(tt) % 60:02d} into it')
                jobs.append(dict(base, mode='full', R=R, t=t, sub=sub))
        elif shot['kind'] == 'orbit':
            # An arc on the side the phones were on, around the spot they looked at most, so the camera
            # stays inside the room and faces surfaces that were filmed.
            tl, P, D = walk_path(fr, shot['t0'], shot['t1'])
            sel = (tl >= shot['t0']) & (tl <= shot['t1'])
            look = P[sel] + 1.5 * D[sel]
            c = np.asarray(shot['centre'], float) if 'centre' in shot else np.r_[np.median(look[:, :2], 0), shot.get('target_z', 0.9)]
            away = np.median(P[sel, :2], 0) - c[:2]
            r = shot.get('radius', float(np.linalg.norm(away)) * 1.15)
            base_th = np.arctan2(away[1], away[0])
            n = int(shot.get('seconds', 8) * a.fps)
            a0, a1 = np.radians(shot.get('from_deg', -40)), np.radians(shot.get('to_deg', 40))
            for i in range(0, n, a.every):
                w = 0.5 - 0.5 * np.cos(np.pi * i / max(n - 1, 1))  # ease in and out
                th = base_th + a0 + (a1 - a0) * w
                eye = np.r_[c[:2] + r * np.array([np.cos(th), np.sin(th)]), shot.get('height', 1.9)]
                R, t = look_at(eye, c)
                jobs.append(dict(base, mode='cut' if shot.get('cut', True) else 'full', R=R, t=t, sub=shot.get('sub')))
    return jobs


_SC, _OUT = None, None


def _init(W, H, hfov, out):
    global _SC, _OUT
    _SC, _OUT = Scene(W, H, hfov), out


def _render(job):
    _SC.load(os.path.join(_OUT, 'pieces', job['piece'], 'mesh.ply'), job['piece'], ceiling=job['ceiling'])
    _SC.show(job['mode'])
    img, empty = _SC.render(job['R'], job['t'])
    return label(img, job['title'], job['sub']), empty


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('out')
    ap.add_argument('--plan', default=None)
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--width', type=int, default=1280)
    ap.add_argument('--height', type=int, default=720)
    ap.add_argument('--hfov', type=float, default=72)
    ap.add_argument('--back', type=float, default=0.45, help='walk: camera this far behind the phones, m')
    ap.add_argument('--raise', dest='raise_', type=float, default=0.2, help='walk: and this far above them, m')
    ap.add_argument('--fade', type=float, default=0.6, help='cross-fade between shots, s')
    ap.add_argument('--name', default='tour.mp4')
    ap.add_argument('--every', type=int, default=1, help='render every Nth frame only (quick previews)')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--compare', default='', help='instead of the tour: real frames beside the mesh from the same pose, '
                    'as piece:time,piece:time,... (time in the walk, s)')
    a = ap.parse_args()
    rdir = os.path.join(a.out, 'render')
    os.makedirs(rdir, exist_ok=True)
    if a.compare:
        compare(a, Scene(a.width, a.height, a.hfov))
        return
    plan = json.load(open(a.plan))
    jobs = shot_jobs(a, plan)
    print(f'{len(jobs)} frames to render', flush=True)
    import multiprocessing as mp
    enc = encoder(os.path.join(rdir, a.name), a.width, a.height, a.fps)
    nf = int(a.fade * a.fps / a.every)
    t_start = time.time()
    stats, prev_tail, cur_shot, since, count = [], None, None, 0, 0
    last = mid = None
    with mp.get_context('fork').Pool(a.workers, _init, (a.width, a.height, a.hfov, a.out)) as pool:
        for k, (img, empty) in enumerate(pool.imap(_render, jobs, chunksize=6)):
            job = jobs[k]
            if job['shot'] != cur_shot:
                if k > 0:
                    prev_tail = last.astype(np.float32)
                    cv2.imwrite(os.path.join(rdir, f'shot_{cur_shot}.jpg'), mid[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
                cur_shot, since = job['shot'], 0
                count = sum(1 for j in jobs if j['shot'] == cur_shot)
            if prev_tail is not None and since < nf:
                w = (since + 1) / (nf + 1)
                out_img = (prev_tail * (1 - w) + img.astype(np.float32) * w).astype(np.uint8)
            else:
                out_img = img
            if since == count // 2:
                mid = img
            enc.stdin.write(np.ascontiguousarray(out_img).tobytes())
            last = img
            since += 1
            stats.append(empty)
            if k % 100 == 0:
                print(f'  {k}/{len(jobs)} frames, {time.time() - t_start:.0f} s', flush=True)
    cv2.imwrite(os.path.join(rdir, f'shot_{cur_shot}.jpg'), mid[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    enc.stdin.close()
    enc.wait()
    per_shot = {}
    for j, e in zip(jobs, stats):
        per_shot.setdefault(j['shot'], []).append(e)
    info = dict(frames=len(stats), seconds=round(len(stats) / a.fps * a.every, 1),
                empty_before_fill_pct=round(float(np.mean(stats)) * 100, 1),
                empty_before_fill_pct_by_shot={k: round(float(np.mean(v)) * 100, 1) for k, v in per_shot.items()})
    print(json.dumps(info), f'{time.time() - t_start:.0f} s', flush=True)
    json.dump(info, open(os.path.join(rdir, a.name.replace('.mp4', '.json')), 'w'), indent=1)


if __name__ == '__main__':
    main()
