"""mat-3: the worst-case iron budget of a 43 g Al-10Si charge, for three grades of cup metal.

Numbers: vertical-lab/notes/machining_material.md ("Iron budget, worst case" and the Fe table) on branch
claude/twin-round5-20261127 (PR 405, from PR 373). Charge = 75 % cup + 8.3 % Si (grade 553) + 16.7 % AlSi10Mg
powder (EN AC-43000), each at its spec maximum Fe; 4N cups at a typical 18 ppm Fe.
Run from me372-sim-visuals/:  python3 src/mat_3.py
"""
import sys

import matplotlib.patches as mp
import numpy as np

sys.path.insert(0, "src")
from clipkit import BLUE, FS, FS_BIG, GREEN, INK, MUTED, ORANGE, RED, Clip, new_fig  # noqa: E402

SHARE = {"cup": 0.75, "Si": 0.083, "AlSi10Mg": 0.167}      # mass fractions of the charge
FE_SI, FE_POWDER = 0.50, 0.55                               # wt % Fe max: Si grade 553, EN AC-43000
CUPS = [("1050A", 0.40), ("99.7 %", 0.20), ("4N", 0.0018)]  # wt % Fe in the cup metal
INGOT, CASTING = 0.40, 0.55                                 # C360.2 ingot, C360.0 casting
COL = {"cup": BLUE, "Si": GREEN, "AlSi10Mg": ORANGE}

fig = new_fig()
ax = fig.add_axes([0.11, 0.17, 0.87, 0.62])
ax.set_xlim(-0.6, 3.6)
ax.set_ylim(0, 0.66)
ax.set_yticks([0, 0.2, 0.4, 0.6])
ax.set_yticklabels(["0", "0.2", "0.4", "0.6"])
ax.set_ylabel("Fe in the melt (wt %)")
ax.set_xticks([0, 1, 2])
ax.set_xticklabels([f"{n} cups" for n, _ in CUPS])
ax.spines["bottom"].set_bounds(-0.5, 2.5)
for y, lab in ((INGOT, f"ingot limit {INGOT:.2f}"), (CASTING, f"casting limit {CASTING:.2f}")):
    ax.axhline(y, color=MUTED, lw=4, ls="--")
    ax.text(3.55, y + 0.008, lab, ha="right", va="bottom", fontsize=FS, color=MUTED)
handles = [mp.Patch(color=COL[k], label=k) for k in ("AlSi10Mg", "Si", "cup")]
ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=FS, handlelength=1.2)

segs = []
for i, (name, fe_cup) in enumerate(CUPS):
    parts = [("cup", SHARE["cup"] * fe_cup), ("Si", SHARE["Si"] * FE_SI), ("AlSi10Mg", SHARE["AlSi10Mg"] * FE_POWDER)]
    base = 0.0
    rects = []
    for k, h in parts:
        r = mp.Rectangle((i - 0.25, base), 0.5, 0.0, color=COL[k])
        ax.add_patch(r)
        rects.append((r, h))
        base += h
    tot = ax.text(i, base + 0.012, f"{base:.2f} %", ha="center", va="bottom", fontsize=FS_BIG,
                  color=RED if base > INGOT else INK, alpha=0)
    segs.append((rects, tot, base))


def ease(t):
    return 0.5 - 0.5 * np.cos(np.pi * min(max(t, 0.0), 1.0))


with Clip("clips/mat-3-iron-budget.mp4") as c:
    c.frame(fig, repeat=18)
    for rects, tot, total in segs:
        for r, h in rects:
            nf = max(6, int(round(30 * h / 0.30)))
            nf = min(nf, 24)
            y0 = r.get_y()
            for f in range(nf):
                r.set_height(h * ease((f + 1) / nf))
                c.frame(fig)
            # the next segment starts on top of this one
            idx = [x[0] for x in rects].index(r)
            if idx + 1 < len(rects):
                rects[idx + 1][0].set_y(y0 + h)
        for f in range(12):
            tot.set_alpha((f + 1) / 12)
            c.frame(fig)
        c.frame(fig, repeat=12)
    c.frame(fig, repeat=60)
print([(n, round(t, 4)) for (n, _), (_, _, t) in zip(CUPS, segs)])
