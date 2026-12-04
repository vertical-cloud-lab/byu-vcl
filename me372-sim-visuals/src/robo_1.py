"""MiR250 + UR10e pulling the atomizer latch: when does the base tip?

Numbers from vertical-lab/notes/alloy_atomize.md (round 9 stability table) and
out/alloy_atomize_stability.json on PR 405's branch (4bb91b1):
tips at 466 N without the plate, 829 N with the 131 kg plate; latch pull 100 N
expected, 200 N stiff; force at the tab 1,331 mm up, 664 mm out; CoG 442 mm
(171.5 kg) without, 389 mm (302.8 kg) with the plate.
"""
import sys

import numpy as np
from matplotlib.patches import Circle, FancyArrow, Rectangle
from matplotlib.transforms import Affine2D

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

TIP = {"none": 466.0, "plate": 829.0}
COG = {"none": 442.0, "plate": 389.0}
F_MAX, N_RAMP = 900.0, 216

fig = new_fig()
axs = [fig.add_axes([0.01, 0.2, 0.48, 0.64]), fig.add_axes([0.51, 0.2, 0.48, 0.64])]
gax = fig.add_axes([0.07, 0.08, 0.88, 0.07])


def draw_unit(ax, key, F):
    ax.clear()
    ax.set_xlim(-750, 1450)
    ax.set_ylim(-300, 1650)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([-750, 1450], [0, 0], color=INK, lw=4)
    tip = TIP[key]
    theta = 0.0 if F < tip else min(7.0, (F - tip) / 25.0)
    tr = Affine2D().rotate_deg_around(400, 0, -theta) + ax.transData
    parts = [Rectangle((-400, 40), 800, 290, fc="#c9ccd1", ec=INK, lw=3),
             Rectangle((-250, 370 if key == "plate" else 330), 500, 600, fc="#e8e8e8", ec=INK, lw=3),
             Circle((-280, 40), 40, fc=INK), Circle((280, 40), 40, fc=INK)]
    if key == "plate":
        parts.append(Rectangle((-380, 330), 760, 40, fc="#4a4a4a", ec="#f2c200", lw=4))
    for p in parts:
        p.set_transform(tr)
        ax.add_patch(p)
    top = 970 if key == "plate" else 930
    arm = np.array([[0, top], [120, top + 90], [420, 1520], [664, 1331]])
    pts = tr.transform(arm)
    pts = ax.transData.inverted().transform(pts)
    ax.plot(pts[:, 0], pts[:, 1], color=BLUE, lw=16, solid_capstyle="round")
    ax.plot(pts[:, 0], pts[:, 1], "o", color=INK, ms=14)
    cog = ax.transData.inverted().transform(tr.transform([[0, COG[key]]]))[0]
    ax.add_patch(Circle(cog, 45, fc="white", ec=INK, lw=4, zorder=5))
    ax.plot([cog[0] - 45, cog[0] + 45], [cog[1], cog[1]], color=INK, lw=3, zorder=6)
    ax.plot([cog[0], cog[0]], [cog[1] - 45, cog[1] + 45], color=INK, lw=3, zorder=6)
    L = 0.6 * F
    if L > 5:
        ax.add_patch(FancyArrow(pts[-1, 0], pts[-1, 1], L, 0, width=28, head_width=90,
                                head_length=min(110, L), length_includes_head=True,
                                color=RED if F >= tip else ORANGE, zorder=7))
    label = "No plate" if key == "none" else "Plate"
    ax.text(-700, -50, label, fontsize=FS_BIG, fontweight="bold", va="top")
    if F >= tip:
        ax.text(1420, -50, f"tips at {tip:.0f} N", fontsize=FS_BIG, color=RED, va="top", ha="right")


def draw_gauge(F):
    gax.clear()
    gax.set_xlim(0, F_MAX)
    gax.set_ylim(0, 1)
    gax.axvspan(100, 200, color=GREEN, alpha=0.35)
    gax.barh(0.5, F, height=0.7, color=MUTED)
    for x, c in [(466, RED), (829, RED)]:
        gax.axvline(x, color=c, lw=5)
    gax.set_yticks([])
    gax.set_xticks([0, 100, 200, 466, 829])
    gax.spines["left"].set_visible(False)
    gax.set_xlabel("")
    if F > 150:
        gax.text(F - 8, 0.5, f"{F:.0f} N", ha="right", va="center", color="white", fontsize=FS,
                 fontweight="bold")
    gax.text(150, 1.25, "latch", ha="center", va="bottom", color=GREEN, fontsize=FS, clip_on=False)


with Clip("clips/robo-1-mir-tipping.mp4") as c:
    for k in range(N_RAMP):
        F = F_MAX * (k / (N_RAMP - 1)) ** 1.0
        for ax, key in zip(axs, ["none", "plate"]):
            draw_unit(ax, key, F)
        draw_gauge(F)
        c.frame(fig, repeat=1)
    c.frame(fig, repeat=60)
print("done")
