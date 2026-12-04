"""mat-1: the SEM count of powder c3k0n5 (Al 4047), by number and then by volume.

Data: vertical-lab/out/alloy_powder_data.json ("sem_count", 972 particles measured on two SEM images,
made by vertical-lab/r8_powder_data.py) on branch claude/twin-round5-20261127 (PR 405).
Run from me372-sim-visuals/:  git -C .. show origin/claude/twin-round5-20261127:vertical-lab/out/alloy_powder_data.json > /tmp/mat_powder.json
                               python3 src/mat_1.py /tmp/mat_powder.json
"""
import json
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import BLUE, FS, FS_BIG, INK, MUTED, ORANGE, Clip, new_fig  # noqa: E402

src = sys.argv[1] if len(sys.argv) > 1 else "/tmp/mat_powder.json"
s = json.load(open(src))["sem_count"]
d = np.array(s["d_um"])
n = len(d)
v = d ** 3
edges = np.arange(10, 291, 10.0)
centers = 0.5 * (edges[1:] + edges[:-1])
num_pct = np.histogram(d, edges)[0] / n * 100
vol_pct = np.histogram(d, edges, weights=v)[0] / v.sum() * 100
rng = np.random.default_rng(372)
order = rng.permutation(n)

fig = new_fig()
ax = fig.add_axes([0.10, 0.17, 0.86, 0.62])
ax.set_xlim(0, 290)
ymax = max(num_pct.max(), vol_pct.max()) * 1.5
ax.set_ylim(0, ymax)
ax.set_xlabel("particle diameter (µm)")
ax.set_ylabel("share per 10 µm (%)")
ax.set_yticks([0, 5, 10, 15])
ax.axvspan(20, 63, color="#d9d9d9", zorder=0)
ax.text(41.5, ymax * 0.97, "sieve", ha="center", va="top", fontsize=FS, color=MUTED, zorder=5)
band = ax.text(41.5, ymax * 0.84, "", ha="center", va="top", fontsize=FS_BIG, color=INK, zorder=5)
bars = ax.bar(centers, np.zeros_like(centers), width=9.0, color=BLUE, zorder=2)
count_txt = ax.text(285, ymax * 0.97, "", ha="right", va="top", fontsize=FS_BIG, color=INK)
mk_n = ax.axvline(s["Dn50"], color=BLUE, lw=5, ls="--", alpha=0)
mk_v = ax.axvline(s["Dv50"], ymax=0.80, color=ORANGE, lw=5, ls="--", alpha=0)
lab_n = ax.text(s["Dn50"] + 3, ymax * 0.90, f"Dn50 {s['Dn50']:.0f} µm", ha="left", va="center",
                fontsize=FS, color=BLUE, alpha=0)
lab_v = ax.text(s["Dv50"] + 3, ymax * 0.72, f"Dv50 {s['Dv50']:.0f} µm", ha="left", va="center",
                fontsize=FS, color=ORANGE, alpha=0)


def blend(a, b, t):
    ca = np.array([int(a[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    cb = np.array([int(b[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return tuple(ca + (cb - ca) * t)


with Clip("clips/mat-1-psd-number-vs-volume.mp4") as c:
    # count the particles in (4.5 s)
    for f in range(108):
        k = int(round(n * (f + 1) / 108))
        h = np.histogram(d[order[:k]], edges)[0] / n * 100
        for b, hh in zip(bars, h):
            b.set_height(hh)
        count_txt.set_text(f"{k} particles")
        c.frame(fig)
    band.set_text(f"{100 * s['number_frac_cut']:.0f} %")
    for f in range(24):  # Dn50 marker fades in
        a = (f + 1) / 24
        mk_n.set_alpha(a)
        lab_n.set_alpha(a)
        c.frame(fig)
    c.frame(fig, repeat=24)
    # weight by volume (2.5 s)
    for f in range(60):
        t = 0.5 - 0.5 * np.cos(np.pi * (f + 1) / 60)
        for b, hn, hv in zip(bars, num_pct, vol_pct):
            b.set_height(hn + (hv - hn) * t)
            b.set_color(blend(BLUE, ORANGE, t))
        if t > 0.5:
            band.set_text(f"{100 * s['volume_frac_cut']:.0f} %")
            count_txt.set_text("by volume")
        c.frame(fig)
    for f in range(24):
        a = (f + 1) / 24
        mk_v.set_alpha(a)
        lab_v.set_alpha(a)
        c.frame(fig)
    c.frame(fig, repeat=60)
print("Dn50", s["Dn50"], "Dv50", s["Dv50"], "ratio", s["Dv50"] / s["Dn50"])
