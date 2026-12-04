"""fluids-1: gas trapped in the charge cup's pores, air vs pumped to 1 mbar.

Numbers from vertical-lab/notes/vacuum_press.md (PR 318 branch line, a159e58):
bore 12.70 mm, plug travel 8.03 mm, powder column 46.13 -> 38.10 mm, cavity 6.005 -> 4.987 cm3,
9.61 g AlSi10Mg at 2.67 g/cm3; trapped gas 1013 -> 1755 mbar -> 5.8 bar (air) and 1 -> 1.7 -> 5.8 mbar
(pumped), sealed at 700 C. Ideal gas, no gas leaves through the vent (upper bound), start at 20 C.
"""
import sys

import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

V0, V1, VS = 6.005, 4.987, 9.61 / 2.67   # cavity before/after, solid volume (cm3)
TRAVEL, COL0 = 8.03, 46.13               # plug travel, powder column (mm)
T0, T1 = 293.15, 973.15


def pore(x):  # pore volume vs plug travel x (mm), linear in x
    return V0 + (V1 - V0) * x / TRAVEL - VS


def state(s):  # s in [0, 2]: 0 set, 1 flush, 2 sealed at 700 C
    x = TRAVEL * min(s, 1.0)
    T = T0 + (T1 - T0) * max(s - 1.0, 0.0)
    f = pore(0) / pore(x) * T / T0
    return x, T, f


rng = np.random.default_rng(3)
px, py = rng.uniform(-6.0, 6.0, 900), rng.uniform(0.01, 0.99, 900)

fig = new_fig()
axL = fig.add_axes([0.03, 0.05, 0.30, 0.78])
axR = fig.add_axes([0.48, 0.12, 0.49, 0.68])


def draw(s):
    x, T, f = state(s)
    axL.clear()
    axL.set_xlim(-14, 14); axL.set_ylim(-6, 62); axL.axis("off")
    hot = max(s - 1.0, 0.0)
    wall = (0.55 + 0.4 * hot, 0.55 - 0.15 * hot, 0.55 - 0.35 * hot)
    for x0 in (-11.35, 6.35):
        axL.add_patch(Rectangle((x0, -4), 5, 62, color=wall))
    axL.add_patch(Rectangle((-11.35, -4), 22.7, 4, color=wall))
    top = COL0 - x
    axL.add_patch(Rectangle((-6.35, 0), 12.7, top, color="#dbe9f7"))
    axL.scatter(px, py * top * 0.97, s=36, color="#8a8a8a", lw=0)
    axL.add_patch(Rectangle((-6.35, top), 12.7, 11, color="#3c3c3c"))
    axL.annotate("", xy=(0, top + 11.5), xytext=(0, top + 19),
                 arrowprops=dict(arrowstyle="-|>", lw=6, color=INK, mutation_scale=40))
    label = "set" if s < 0.02 else ("pressing" if s < 1 else ("flush" if s < 1.02 else f"{T - 273.15:.0f} °C"))
    axL.text(0, -5.5, label, ha="center", va="top", fontsize=FS_BIG, color=RED if hot else INK)

    axR.clear()
    axR.set_yscale("log"); axR.set_ylim(0.5, 2e4); axR.set_xlim(-0.6, 1.6)
    axR.set_xticks([0, 1], ["air", "pumped to 1 mbar"])
    axR.set_ylabel("trapped gas, mbar")
    axR.set_yticks([1, 10, 100, 1000, 10000], ["1", "10", "100", "1,000", "10,000"])
    for i, (p0, col) in enumerate(((1013.0, ORANGE), (1.0, BLUE))):
        p = p0 * f
        axR.bar(i, p, width=0.6, color=col)
        txt = f"{p / 1000:.1f} bar" if p >= 3000 else (f"{p:,.0f} mbar" if p >= 100 else f"{p:.1f} mbar")
        axR.text(i, p * 1.35, txt, ha="center", va="bottom", fontsize=FS_BIG, color=col, weight="bold")
    if s >= 1.999:
        axR.text(1.0, 700, "1000× less gas", ha="center", fontsize=FS_BIG, color=GREEN, weight="bold")


with Clip("clips/fluids-1-trapped-gas.mp4") as c:
    draw(0.0); c.frame(fig, repeat=24)
    for k in range(72):
        draw(k / 71); c.frame(fig)
    c.frame(fig, repeat=24)
    for k in range(72):
        draw(1 + k / 71); c.frame(fig)
    c.frame(fig, repeat=60)
print("fluids-1 done")
