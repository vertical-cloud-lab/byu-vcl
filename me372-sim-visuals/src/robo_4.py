"""Digital twin, round 2: days to reach the state of the art, stocking feedstock up
front vs. ordering metal as it goes (the lab's practice today).

Medians of 12 simulated years, from vertical-lab/notes/twin_round2.md (table at
line ~377) and docs/digital-twin-findings.md on PR 405's branch (357d149):
heuristic 37 vs 107 days, BOFN 123 vs 189 days.
"""
import sys

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

ROWS = [("Heuristic", 37, 107), ("BOFN", 123, 189)]
fig = new_fig()
ax = fig.add_axes([0.2, 0.16, 0.68, 0.64])
NF, DMAX = 192, 200
ys = {("Heuristic", 0): 3.0, ("Heuristic", 1): 2.3, ("BOFN", 0): 1.0, ("BOFN", 1): 0.3}

with Clip("clips/robo-4-twin-stock-up-front.mp4") as c:
    for f in range(NF):
        day = DMAX * min(1.0, f / (NF - 24))
        ax.clear()
        for name, stock, order in ROWS:
            for k, (v, col) in enumerate([(stock, BLUE), (order, RED)]):
                y = ys[(name, k)]
                ax.barh(y, min(day, v), height=0.55, color=col)
                if day >= v:
                    ax.text(v + 3, y, f"{v} d", va="center", fontsize=FS, color=col, fontweight="bold")
            ax.text(-6, (ys[(name, 0)] + ys[(name, 1)]) / 2, name, ha="right", va="center",
                    fontsize=FS_BIG, fontweight="bold")
        ax.text(DMAX, 3.75, "stock up front", ha="right", color=BLUE, fontsize=FS)
        ax.text(DMAX, 3.35 + 0.0, "", fontsize=FS)
        ax.text(DMAX, -0.45, "order as needed", ha="right", va="top", color=RED, fontsize=FS)
        ax.axvline(day, color=MUTED, lw=2, ls=":")
        ax.set_xlim(0, DMAX)
        ax.set_ylim(-1.0, 4.1)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_xticks([0, 50, 100, 150, 200])
        ax.set_xlabel("days to the state of the art (median of 12 years)")
        c.frame(fig)
    c.frame(fig, repeat=48)
print("done")
