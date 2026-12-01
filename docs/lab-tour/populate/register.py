"""Register each stretch of the walk to the floor plan: a 2-D similarity (turn, shift, scale near 1) that puts
the stretch's wall-height points onto CB154's walls.

    python populate/register.py OUT start enclosure corner ... [--prior name=x,y,deg,radius]

The stretch frames from fuse_stretch.py are metric (depth network) and levelled, so only the turn about
vertical, the shift and a small scale correction are left. Points 1.25-2.5 m above the floor are nearly all
walls, the enclosure's sheet-steel faces, the whiteboard and the wall shelves. For every turn (1° steps)
the best shift comes from an FFT cross-correlation of those points with a map that is 1 on the plan's walls
and falls off over ~8 cm; the best few are then refined with scale. Writes OUT/stretch/<name>/plan.json.
"""
import argparse
import json
import os

import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve

from plan import W, L, walls

RES = 0.02


def raster(segs, lo, shape):
    m = np.zeros(shape, bool)
    for p, q in segs:
        n = int(np.linalg.norm(np.subtract(q, p)) / (RES / 3)) + 2
        for s in np.linspace(0, 1, n):
            x, y = np.add(p, np.multiply(s, np.subtract(q, p)))
            i, j = int((x - lo[0]) / RES), int((y - lo[1]) / RES)
            if 0 <= i < shape[0] and 0 <= j < shape[1]:
                m[i, j] = True
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('names', nargs='+')
    ap.add_argument('--zlo', type=float, default=1.25)
    ap.add_argument('--zhi', type=float, default=2.5)
    ap.add_argument('--smin', type=float, default=0.85)
    ap.add_argument('--smax', type=float, default=1.15)
    ap.add_argument('--prior', action='append', default=[], help='name=x,y,deg,radius: keep solutions whose centroid is within radius m of (x,y) and turn within deg of ... (deg<0: any)')
    a = ap.parse_args()
    priors = {}
    for p in a.prior:
        k, v = p.split('=')
        priors[k] = [float(t) for t in v.split(',')]
    lo = np.array([-1.0, -1.0])
    shape = (int((W + 2) / RES), int((L + 2) / RES))
    wm = raster(walls(), lo, shape)
    dist = ndimage.distance_transform_edt(~wm) * RES
    attract = np.exp(-(dist / 0.08) ** 2)
    attract[dist > 0.4] = -0.15        # points far from any wall cost a little
    for name in a.names:
        d = os.path.join(a.out, 'stretch', name)
        P = np.load(os.path.join(d, 'points.npz'))
        xyz = P['xyz'].astype(np.float64)
        band = xyz[(xyz[:, 2] > a.zlo) & (xyz[:, 2] < a.zhi)][:, :2] * [1, -1]   # mirror: stretch y-up -> plan y-down
        c0 = band.mean(0)
        best = []
        for s in np.arange(a.smin, a.smax + 1e-9, 0.025):
            for deg in np.arange(0, 360, 1.0):
                th = np.radians(deg)
                Rm = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
                q = (band - c0) @ Rm.T * s
                qlo = q.min(0)
                ij = np.floor((q - qlo) / RES).astype(int)
                img = np.zeros(ij.max(0) + 1)
                np.add.at(img, (ij[:, 0], ij[:, 1]), 1.0)
                cc = fftconvolve(attract, img[::-1, ::-1], mode='valid')
                k = np.unravel_index(np.argmax(cc), cc.shape)
                shift = lo + np.array(k) * RES - qlo          # plan = q + shift
                cen = shift                                   # where c0 lands
                if name in priors:
                    px, py, pdeg, prad = priors[name]
                    if np.hypot(cen[0] - px, cen[1] - py) > prad:
                        # search again inside the prior radius only
                        ii = np.arange(cc.shape[0]); jj = np.arange(cc.shape[1])
                        cx = lo[0] + ii * RES - qlo[0]; cy = lo[1] + jj * RES - qlo[1]
                        mask = (cx[:, None] - px) ** 2 + (cy[None, :] - py) ** 2 <= prad ** 2
                        if not mask.any():
                            continue
                        cc2 = np.where(mask, cc, -np.inf)
                        k = np.unravel_index(np.argmax(cc2), cc2.shape)
                        shift = lo + np.array(k) * RES - qlo
                    if pdeg >= 0:
                        dd = (deg - pdeg + 180) % 360 - 180
                        if abs(dd) > 25:
                            continue
                best.append((float(cc[k]) / len(band), s, deg, shift.tolist()))
        best.sort(key=lambda b: -b[0])
        sc, s, deg, shift = best[0]
        th = np.radians(deg)
        Rm = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        # 2x2 linear part from stretch (x, y) to plan (x, y): s * R @ diag(1, -1); offset so that c0 -> shift
        A = s * Rm @ np.diag([1, -1])
        b = np.array(shift) - s * Rm @ c0
        out = dict(score=sc, scale=s, deg=deg, A=A.tolist(), b=b.tolist(),
                   runner_up=[dict(score=x[0], scale=x[1], deg=x[2]) for x in best[1:40:8]])
        json.dump(out, open(os.path.join(d, 'plan.json'), 'w'), indent=1)
        print(f'{name}: score {sc:.3f} scale {s:.3f} turn {deg:.0f}° | next: ' +
              ', '.join(f'{x[0]:.3f}@{x[2]:.0f}°/{x[1]:.3f}' for x in best[1:6]), flush=True)


if __name__ == '__main__':
    main()
