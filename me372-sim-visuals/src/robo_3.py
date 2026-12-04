"""Arm collision audit before and after the joint-space planner.

Frames in collision, from the audit table in vertical-lab/notes/arm_collisions.md
on PR 405's branch (4bb91b1): straight joint lines (ARM_NO_PLAN=1) vs. the planner
(IK branch choice, then RRT-Connect).
"""
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

ROWS = [("Round 2 workflow", 130, 1140, 0, 1140),
        ("Warehouse", 216, 1138, 0, 1120),
        ("Round 4, chapter 3", 717, 1310, 227, 1310),
        ("Round 4, chapter 4", 331, 1466, 77, 1466)]
fig = new_fig()
ax = fig.add_axes([0.36, 0.14, 0.52, 0.68])
y = np.arange(len(ROWS))[::-1]
before = np.array([100 * b / nb for _, b, nb, _, _ in ROWS])
after = np.array([100 * a / na for _, _, _, a, na in ROWS])


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


with Clip("clips/robo-3-collision-audit.mp4") as c:
    for f in range(240):
        t = f / 24
        g = ease(t / 2.0)               # 0-2 s: grow to "before"
        h = ease((t - 3.0) / 2.5)       # 3-5.5 s: drop to "after"
        ax.clear()
        cur = before * g + (after - before) * h
        ax.barh(y, before * g, height=0.62, color="white", ec=RED, lw=4, hatch="//")
        ax.barh(y, cur, height=0.62, color=RED if h < 1 else BLUE, alpha=0.9)
        for yi, (name, b, nb, a, na), cv, bv in zip(y, ROWS, cur, before):
            ax.text(-1.5, yi, name, ha="right", va="center", fontsize=FS)
            if g > 0.98:
                txt = f"{b}" if h < 0.05 else f"{b} → {a}"
                ax.text(bv + 1.2, yi, txt, va="center", fontsize=FS,
                        color=RED if h < 0.05 else BLUE, fontweight="bold")
        ax.set_xlim(0, 62)
        ax.set_ylim(-0.6, len(ROWS) - 0.4)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_xticks([0, 20, 40, 60])
        ax.set_xlabel("frames with a collision (%)")
        c.frame(fig)
    c.frame(fig, repeat=48)
print("done")
