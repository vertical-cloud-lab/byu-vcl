"""Orthographic pictures of the registered reconstruction, with a metric grid, for reading off where things are.

    python populate/ortho.py OUT plan  out.png [--x0 0 --x1 7.9 --y0 0 --y1 9.6] [--z0 0 --z1 3] [--res 0.01]
    python populate/ortho.py OUT elev  out.png --axis x --at 7.86 --depth 0.8 [--x0 .. --x1 ..] [--z0 0 --z1 2.6]

`plan` looks down (top-most point wins inside the z range); `elev` looks at a wall: --axis x means the wall
x = --at, seen from inside the room (points within --depth of it). Grid: 0.1 m ticks, 0.5 m lines, labels in m.
Reads every OUT/stretch/*/points.npz with a plan.json (or the stretches named with --only).
"""
import argparse
import glob
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load(out, only=None):
    xyz, rgb, tag = [], [], []
    for d in sorted(glob.glob(os.path.join(out, 'stretch', '*'))):
        name = os.path.basename(d)
        if only and name not in only:
            continue
        pj = os.path.join(d, 'plan.json')
        if not os.path.exists(pj):
            continue
        T = json.load(open(pj))
        P = np.load(os.path.join(d, 'points.npz'))
        A, b, s = np.array(T['A']), np.array(T['b']), T['scale']
        p = P['xyz'].astype(np.float64)
        q = np.concatenate([p[:, :2] @ A.T + b, p[:, 2:3] * s], 1)
        xyz.append(q); rgb.append(P['rgb']); tag += [name] * len(q)
    return np.concatenate(xyz), np.concatenate(rgb), np.array(tag)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('mode', choices=['plan', 'elev']); ap.add_argument('png')
    ap.add_argument('--x0', type=float, default=-0.3); ap.add_argument('--x1', type=float, default=8.2)
    ap.add_argument('--y0', type=float, default=-0.3); ap.add_argument('--y1', type=float, default=9.9)
    ap.add_argument('--z0', type=float, default=-0.05); ap.add_argument('--z1', type=float, default=3.0)
    ap.add_argument('--res', type=float, default=0.01)
    ap.add_argument('--axis', default='x'); ap.add_argument('--at', type=float, default=0); ap.add_argument('--depth', type=float, default=1.0)
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--dot', type=int, default=2)
    a = ap.parse_args()
    xyz, rgb, _ = load(a.out, a.only)
    if a.mode == 'plan':
        m = (xyz[:, 2] >= a.z0) & (xyz[:, 2] <= a.z1) & (xyz[:, 0] >= a.x0) & (xyz[:, 0] <= a.x1) & (xyz[:, 1] >= a.y0) & (xyz[:, 1] <= a.y1)
        u, v, key = xyz[m, 0], xyz[m, 1], xyz[m, 2]          # higher z drawn last (on top)
        ua, ub, va, vb = a.x0, a.x1, a.y0, a.y1
    else:
        if a.axis == 'x':   # wall x = at; look from inside (toward +x if at is large): horizontal = y
            dpt = np.abs(xyz[:, 0] - a.at)
            m = (dpt <= a.depth) & (xyz[:, 1] >= a.y0) & (xyz[:, 1] <= a.y1)
            u = xyz[m, 1] if a.at > 4 else -xyz[m, 1]
            ua, ub = (a.y0, a.y1) if a.at > 4 else (-a.y1, -a.y0)
        else:               # wall y = at
            dpt = np.abs(xyz[:, 1] - a.at)
            m = (dpt <= a.depth) & (xyz[:, 0] >= a.x0) & (xyz[:, 0] <= a.x1)
            u = -xyz[m, 0] if a.at > 4 else xyz[m, 0]
            ua, ub = (-a.x1, -a.x0) if a.at > 4 else (a.x0, a.x1)
        m2 = m & (xyz[:, 2] >= a.z0) & (xyz[:, 2] <= a.z1)
        u = u[(xyz[m, 2] >= a.z0) & (xyz[m, 2] <= a.z1)]
        v = -xyz[m2, 2]
        key = -dpt[m2]                                        # nearest to the viewer drawn last
        va, vb = -a.z1, -a.z0
        m = m2
    col = rgb[m]
    Wp, Hp = int((ub - ua) / a.res), int((vb - va) / a.res)
    img = np.full((Hp, Wp, 3), 245, np.uint8)
    order = np.argsort(key)
    iu = ((u[order] - ua) / a.res).astype(int); iv = ((v[order] - va) / a.res).astype(int)
    for du in range(a.dot):
        for dv in range(a.dot):
            ok = (iu + du >= 0) & (iu + du < Wp) & (iv + dv >= 0) & (iv + dv < Hp)
            img[iv[ok] + dv, iu[ok] + du] = col[order][ok]
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
    for g in np.arange(np.ceil(ua * 10) / 10, ub, 0.1):
        X = (g - ua) / a.res
        major = abs(g * 2 - round(g * 2)) < 1e-6
        d.line([(X, 0), (X, Hp)], fill=(220, 0, 160) if major else (120, 200, 230), width=1)
        if major: d.text((X + 2, 2), f'{abs(g):.1f}', fill=(200, 0, 140), font=f)
    for g in np.arange(np.ceil(va * 10) / 10, vb, 0.1):
        Y = (g - va) / a.res
        major = abs(g * 2 - round(g * 2)) < 1e-6
        d.line([(0, Y), (Wp, Y)], fill=(220, 0, 160) if major else (120, 200, 230), width=1)
        if major: d.text((2, Y + 2), f'{abs(g):.1f}', fill=(200, 0, 140), font=f)
    im.save(a.png)
    print(a.png, im.size)


if __name__ == '__main__':
    main()
