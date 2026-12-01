"""Top-down view of one stretch in its own metric frame (before registration), points coloured by time of the
frame that saw them... simply: high band dark, low band light, cameras as a path with time labels.
    python populate/topdown.py OUT name out.png [t0 t1]"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

out, name, png = sys.argv[1:4]
d = os.path.join(out, 'stretch', name)
P = np.load(os.path.join(d, 'points.npz'))
xyz, rgb = P['xyz'].astype(float), P['rgb']
fr = json.load(open(os.path.join(d, 'frame.json')))
fig, ax = plt.subplots(figsize=(11, 11), dpi=100)
lo = (xyz[:, 2] > 0.15) & (xyz[:, 2] < 1.25)
hi = (xyz[:, 2] >= 1.25) & (xyz[:, 2] < 2.6)
ax.scatter(xyz[lo, 0], xyz[lo, 1], s=0.3, c=rgb[lo] / 255, alpha=0.5)
ax.scatter(xyz[hi, 0], xyz[hi, 1], s=0.3, c='k', alpha=0.25)
cams = sorted(fr['cams'].items(), key=lambda kv: kv[1]['time'])
C = np.array([c['C'] for _, c in cams])
T = np.array([c['time'] for _, c in cams])
ax.plot(C[:, 0], C[:, 1], 'r-', lw=0.8)
for k in range(0, len(cams), max(1, len(cams) // 14)):
    ax.text(C[k, 0], C[k, 1], f"{T[k]:.0f}", color='r', fontsize=9)
ax.set_aspect('equal'); ax.grid(alpha=0.4); ax.minorticks_on(); ax.grid(which='minor', alpha=0.12)
plt.tight_layout(); plt.savefig(png); print(png)
