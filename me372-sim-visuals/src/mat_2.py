"""mat-2: pressing AlSi10Mg into a charge cup. The plug stops at flush, below the 3.2 t set point.

Data: vertical-lab/out/vacuum_press.json ("stroke": 41 rows from vacuum_press.compaction(), and
"alsi10mg_filled_to_set_line") on branch claude/twin-round5-20261127 (PR 405).
Run from me372-sim-visuals/:  git -C .. show origin/claude/twin-round5-20261127:vertical-lab/out/vacuum_press.json > /tmp/mat_press.json
                               python3 src/mat_2.py /tmp/mat_press.json
"""
import json
import sys

import matplotlib.patches as mp
import numpy as np
import matplotlib

sys.path.insert(0, "src")
from clipkit import BLUE, FS, FS_BIG, INK, MUTED, ORANGE, RED, Clip, new_fig  # noqa: E402

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/mat_press.json"))
rows = d["stroke"]
a = d["alsi10mg_filled_to_set_line"]
x = np.array([r["x_mm"] for r in rows])
rel = np.array([r["rel_density"] for r in rows])
fp = np.array([r["powder_kN"] for r in rows])
ft = np.array([r["total_break_kN"] for r in rows])
travel = x[-1]
top0 = a["fill_top_mm_before"]
set_kN = a["set_point_kN"]
SHANK, HEAD = 20.0, 6.0
cup_top = a["fill_top_mm_after"] + SHANK  # the plug's head lands here: flush

fig = new_fig()
# left: the cup in section
axc = fig.add_axes([0.02, 0.06, 0.30, 0.78])
axc.set_xlim(-24, 24)
axc.set_ylim(-14, 84)
axc.set_aspect("equal")
axc.axis("off")
axc.add_patch(mp.Rectangle((-15, -4), 30, cup_top + 4, color="#c8c8c8"))
axc.add_patch(mp.Rectangle((-8, 0), 16, cup_top, color="white"))
cmap = matplotlib.colormaps["copper_r"]
powder = mp.Rectangle((-8, 0), 16, top0, color=cmap(0.25))
shank = mp.Rectangle((-7.6, top0), 15.2, SHANK, color="#4a4a4a")
head = mp.Rectangle((-14, top0 + SHANK), 28, HEAD, color="#4a4a4a")
for p in (powder, shank, head):
    axc.add_patch(p)
rho_txt = axc.text(0, -9, "", ha="center", va="center", fontsize=FS_BIG, color=INK)
gap_txt = axc.text(0, top0 + SHANK + HEAD + 2, "", ha="center", va="bottom", fontsize=FS, color=RED)

# right: ram force over the stroke
ax = fig.add_axes([0.45, 0.17, 0.52, 0.62])
ax.set_xlim(0, 9.2)
ax.set_ylim(0, 36)
ax.set_xticks([0, 2, 4, 6, 8])
ax.set_yticks([0, 10, 20, 30])
ax.set_xlabel("plug travel (mm)")
ax.set_ylabel("ram force (kN)")
ax.axhline(set_kN, color=MUTED, lw=4, ls="--")
ax.text(0.15, set_kN + 0.8, f"set point {set_kN:.1f} kN", ha="left", va="bottom", fontsize=FS, color=MUTED)
stop = ax.axvline(travel, color=RED, lw=4, alpha=0)
l_p, = ax.plot([], [], color=BLUE)
l_t, = ax.plot([], [], color=ORANGE)
lab_p = ax.text(0, 0, "powder", fontsize=FS, color=BLUE, ha="right", va="top", alpha=0)
lab_t = ax.text(0, 0, "+ plug friction", fontsize=FS, color=ORANGE, ha="right", va="bottom", alpha=0)
dot, = ax.plot([], [], "o", color=ORANGE, ms=22)
end_txt = ax.text(travel - 0.25, ft[-1] + 0.9, "", ha="right", va="bottom", fontsize=FS, color=ORANGE)

N = 192
xs = travel * (0.5 - 0.5 * np.cos(np.pi * np.arange(1, N + 1) / N))


def draw(xi):
    r = float(np.interp(xi, x, rel))
    top = top0 - xi
    powder.set_height(top)
    powder.set_color(cmap(0.25 + 0.45 * (r - rel[0]) / (rel[-1] - rel[0])))
    shank.set_y(top)
    head.set_y(top + SHANK)
    gap_txt.set_y(top + SHANK + HEAD + 2)
    rho_txt.set_text(f"ρ/ρs = {r:.2f}")
    gap = travel - xi
    gap_txt.set_text(f"gap {gap:.1f} mm" if gap > 0.05 else "flush")
    k = x <= xi + 1e-9
    xx = np.append(x[k], xi)
    l_p.set_data(xx, np.append(fp[k], np.interp(xi, x, fp)))
    l_t.set_data(xx, np.append(ft[k], np.interp(xi, x, ft)))


with Clip("clips/mat-2-press-to-flush.mp4") as c:
    draw(0.0)
    c.frame(fig, repeat=24)
    for i, xi in enumerate(xs):
        draw(xi)
        if i == N // 2:
            lab_p.set_position((8.0, float(np.interp(8.0, x, fp)) - 3.5))
            lab_t.set_position((5.2, float(np.interp(5.2, x, ft)) + 1.2))
        if i >= N // 2:
            al = min(1.0, (i - N // 2) / 24)
            lab_p.set_alpha(al)
            lab_t.set_alpha(al)
        c.frame(fig)
    dot.set_data([travel], [ft[-1]])
    end_txt.set_text(f"{ft[-1]:.0f} kN at flush")
    for f in range(24):
        stop.set_alpha((f + 1) / 24)
        c.frame(fig)
    c.frame(fig, repeat=60)
print("rel", rel[0], rel[-1], "F_end", ft[-1], "set", set_kN)
