"""Find the wall lines of one stretch (top-down, points 1.3-2.5 m up) by sequential RANSAC, and print each line's
direction, offset, support and the distances between near-parallel pairs.   python populate/walls2d.py OUT name [png]"""
import json
import os
import sys

import numpy as np

out, name = sys.argv[1], sys.argv[2]
P = np.load(os.path.join(out, 'stretch', name, 'points.npz'))['xyz'].astype(float)
pts = P[(P[:, 2] > 1.3) & (P[:, 2] < 2.5)][:, :2]
rng = np.random.default_rng(1)
lines, rest = [], pts.copy()
for _ in range(7):
    if len(rest) < 300:
        break
    best = None
    for _ in range(3000):
        a, b = rest[rng.integers(len(rest), size=2)]
        d = b - a
        if np.hypot(*d) < 0.3:
            continue
        n = np.array([-d[1], d[0]]) / np.hypot(*d)
        c = n @ a
        inl = np.abs(rest @ n - c) < 0.04
        if best is None or inl.sum() > best[0]:
            best = (inl.sum(), n, c, inl)
    cnt, n, c, inl = best
    # refine by PCA
    q = rest[inl]
    m = q.mean(0)
    w, V = np.linalg.eigh(np.cov((q - m).T))
    n = V[:, 0]
    c = n @ m
    inl = np.abs(rest @ n - c) < 0.05
    q = rest[inl]
    t = q @ np.array([-n[1], n[0]])
    if inl.sum() < 250:
        break
    lines.append(dict(n=n.tolist(), c=float(c), count=int(inl.sum()), deg=float(np.degrees(np.arctan2(n[1], n[0])) % 180), extent=float(np.percentile(t, 98) - np.percentile(t, 2)),
                      mid=(m).tolist()))
    rest = rest[~inl]
for k, l in enumerate(lines):
    print(f"line {k}: normal {l['deg']:6.1f}°, offset {l['c']:6.2f}, {l['count']:5d} pts, length {l['extent']:.2f} m, centre ({l['mid'][0]:.2f}, {l['mid'][1]:.2f})")
for i in range(len(lines)):
    for j in range(i + 1, len(lines)):
        a, b = lines[i], lines[j]
        dd = abs((a['deg'] - b['deg'] + 90) % 180 - 90)
        if dd < 6:
            na = np.array(a['n'])
            print(f'  parallel {i}-{j} ({dd:.1f}° apart): {abs(na @ np.array(b["mid"]) - a["c"]):.2f} m apart')
        elif abs(dd - 90) < 6:
            print(f'  perpendicular {i}-{j} ({dd:.1f}°)')
json.dump(lines, open(os.path.join(out, 'stretch', name, 'walls2d.json'), 'w'))
