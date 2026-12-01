"""Draw each registered stretch's points over the plan's walls (top-down), one colour per stretch.
    python populate/check_reg.py OUT out.png [names...]"""
import glob
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from plan import W, L, walls

out, png, names = sys.argv[1], sys.argv[2], sys.argv[3:]
fig, ax = plt.subplots(figsize=(10, 12), dpi=110)
for p, q in walls():
    ax.plot([p[0], q[0]], [p[1], q[1]], 'k-', lw=2.5)
cols = plt.cm.tab10.colors
dirs = [os.path.join(out, 'stretch', n) for n in names] if names else sorted(glob.glob(os.path.join(out, 'stretch', '*')))
for k, d in enumerate(dirs):
    if not os.path.exists(os.path.join(d, 'plan.json')):
        continue
    T = json.load(open(os.path.join(d, 'plan.json')))
    P = np.load(os.path.join(d, 'points.npz'))['xyz'].astype(float)
    A, b = np.array(T['A']), np.array(T['b'])
    q = P[:, :2] @ A.T + b
    hi = (P[:, 2] > 1.25) & (P[:, 2] < 2.5)
    lo = (P[:, 2] > 0.1) & (P[:, 2] < 1.25)
    ax.scatter(q[lo, 0], q[lo, 1], s=0.2, color=cols[k % 10], alpha=0.08)
    ax.scatter(q[hi, 0], q[hi, 1], s=0.4, color=cols[k % 10], alpha=0.5, label=f"{os.path.basename(d)} s={T['scale']:.3f} {T['deg']:.0f}°")
    fr = json.load(open(os.path.join(d, 'frame.json')))
    C = np.array([c['C'] for c in fr['cams'].values()])
    cq = C[:, :2] @ A.T + b
    ax.plot(cq[:, 0], cq[:, 1], '-', color=cols[k % 10], lw=1)
ax.set_xlim(-0.8, W + 0.8); ax.set_ylim(L + 0.8, -0.8); ax.set_aspect('equal'); ax.grid(alpha=0.3)
ax.legend(loc='lower left', markerscale=10, fontsize=8)
plt.tight_layout(); plt.savefig(png)
print(png)
