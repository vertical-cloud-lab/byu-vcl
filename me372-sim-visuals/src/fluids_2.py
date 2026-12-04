"""fluids-2: argon over-pressure, not the melt's own head, pushes Al through the 0.7 mm nozzle.

From vertical-lab/notes/alloy_atomize.md (2fb8f8b): 200 mbar Ar over-pressure, melt head ~7 mbar,
nozzle 0.7 mm for Al alloys, melt density 2.37 g/cm3 (assumed there), charge 172.3 g.
Hand calc: Laplace hold-back 2*gamma/r with gamma = 0.87 N/m (textbook liquid Al, assumed here),
Bernoulli exit speed v = sqrt(2*dP_net/rho), discharge coefficient 1.
"""
import sys

import numpy as np
from matplotlib.patches import Circle, Ellipse, Rectangle

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

RHO, GAMMA, R = 2370.0, 0.87, 0.35e-3
HEAD = 7.0                              # mbar
CAP = 2 * GAMMA / R / 100.0             # mbar, ~49.7
PMAX = 200.0
THRESH = CAP - HEAD


def vel(p):
    net = (p + HEAD - CAP) * 100.0
    return np.sqrt(np.clip(2 * net / RHO, 0, None))


VMAX = float(vel(PMAX))
MDOT = RHO * VMAX * np.pi * R ** 2 * 1e3  # g/s

fig = new_fig()
axL = fig.add_axes([0.02, 0.04, 0.30, 0.79])
axR = fig.add_axes([0.45, 0.15, 0.52, 0.64])
pp = np.linspace(0, PMAX, 400)
drops = []


def draw(p, dt):
    v = float(vel(p))
    axL.clear(); axL.set_xlim(-10, 10); axL.set_ylim(-34, 14); axL.axis("off")
    axL.add_patch(Rectangle((-8, 0), 16, 9, color=ORANGE))
    axL.add_patch(Rectangle((-9.5, -2.5), 8.6, 2.5, color="#777777"))
    axL.add_patch(Rectangle((0.9, -2.5), 8.6, 2.5, color="#777777"))
    axL.add_patch(Rectangle((-9.5, -2.5), 1.5, 13.5, color="#777777"))
    axL.add_patch(Rectangle((8.0, -2.5), 1.5, 13.5, color="#777777"))
    for xa in (-5, 0, 5):
        axL.annotate("", xy=(xa, 9.3), xytext=(xa, 13.5),
                     arrowprops=dict(arrowstyle="-|>", lw=5, color=BLUE, mutation_scale=34,
                                     alpha=0.25 + 0.75 * p / PMAX))
    axL.add_patch(Rectangle((-0.9, -2.5), 1.8, 2.6, color=ORANGE))
    axL.text(0, -33, f"Ar +{p:.0f} mbar", ha="center", va="bottom", fontsize=FS_BIG, color=BLUE, weight="bold")
    if v <= 0:
        depth = 0.2 + 1.6 * max(p + HEAD, 0) / CAP
        axL.add_patch(Ellipse((0, -2.5), 1.8, 2 * depth, color=ORANGE))
        drops.clear()
    else:
        axL.add_patch(Rectangle((-0.45, -6.5), 0.9, 4.2, color=ORANGE))
        speed = 4.0 * v  # drawing units per second
        for d in drops:
            d[0] -= speed * dt
        drops[:] = [d for d in drops if d[0] > -28]
        if not drops or drops[-1][0] < -6 - 4.0:
            drops.append([-7.0])
        axL.scatter([0] * len(drops), [d[0] for d in drops], s=900, color=ORANGE, lw=0)
    axR.clear()
    axR.set_xlim(0, PMAX * 1.02); axR.set_ylim(0, 4.4)
    axR.set_xlabel("argon over-pressure, mbar"); axR.set_ylabel("melt speed, m/s")
    axR.set_xticks([0, 50, 100, 150, 200]); axR.set_yticks([0, 1, 2, 3, 4])
    axR.axvline(THRESH, color=MUTED, ls="--", lw=3)
    axR.text(THRESH + 3, 4.0, f"flows above {THRESH:.0f} mbar", fontsize=FS, color=MUTED, va="center")
    m = pp <= p
    axR.plot(pp[m], vel(pp[m]), color=ORANGE, lw=7)
    axR.plot([p], [v], "o", ms=26, color=ORANGE, mec=INK, mew=3)
    if p >= PMAX - 1e-6:
        axR.text(PMAX - 4, VMAX - 0.55, f"{VMAX:.1f} m/s\n{MDOT:.1f} g/s", ha="right", va="top",
                 fontsize=FS_BIG, color=INK, weight="bold")


with Clip("clips/fluids-2-argon-pour.mp4") as c:
    dt = 1 / FPS
    for k in range(24):
        draw(0.0, dt); c.frame(fig)
    for k in range(168):
        draw(PMAX * k / 167, dt); c.frame(fig)
    for k in range(60):
        draw(PMAX, dt); c.frame(fig)
print(f"fluids-2 done: cap {CAP:.1f} mbar, thresh {THRESH:.1f}, v {VMAX:.2f} m/s, mdot {MDOT:.2f} g/s, "
      f"pour {172.3 / MDOT:.0f} s, head h {HEAD * 100 / (RHO * 9.81) * 1000:.0f} mm")
