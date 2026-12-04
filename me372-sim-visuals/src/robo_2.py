"""Chordal (polygonal) action of the multi-doser's #35 chain on 9, 16 and 32 tooth sprockets.

P = 9.525 mm (#35), N = 32 (vertical-lab/multidoser/chain-carousel-v5/params.py on
PR 405's branch, 4bb91b1). Pitch radius R = P / (2 sin(pi/N)); the top run rides
up and down by R (1 - cos(pi/N)) per tooth: 0.23 mm at 32T, as kinematics.py states.
"""
import math
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

P = 9.525
TEETH = [(9, RED), (16, ORANGE), (32, BLUE)]
S_MAX, NF = 3.0, 216  # chain travel in pitches, frames


def radius(n):
    return P / (2 * math.sin(math.pi / n))


def drop(n, s):
    """Chain top-run drop below R (mm) after s pitches of travel."""
    a = 2 * math.pi / n
    phi = np.mod(s * a + a / 2, a) - a / 2
    return radius(n) * (1 - np.cos(phi))


fig = new_fig()
sax = [fig.add_axes([0.0, 0.58 - 0.24 * k, 0.38, 0.24]) for k in range(3)]
pax = fig.add_axes([0.47, 0.14, 0.37, 0.66])
ss = np.linspace(0, S_MAX, 600)

with Clip("clips/robo-2-chordal-action.mp4") as c:
    for f in range(NF):
        s = S_MAX * f / (NF - 1)
        for ax, (n, col) in zip(sax, TEETH):
            ax.clear()
            ax.set_aspect("equal")
            ax.axis("off")
            R = radius(n)
            ax.set_xlim(-125, 150)
            ax.set_ylim(-52, 56)
            th = np.pi / 2 - (s * 2 * np.pi / n) + np.arange(n) * 2 * np.pi / n
            xs, ys = R * np.cos(th), R * np.sin(th)
            ax.fill(xs, ys, fc="#eeeeee", ec=INK, lw=2.5)
            ax.plot(xs, ys, "o", color=col, ms=6)
            h = R - float(drop(n, s))
            top = int(np.argmax(ys))
            ax.plot([xs[top], 150], [h, h], color=col, lw=6)
            ax.text(-122, 0, f"{n}T", fontsize=FS, va="center", ha="left", fontweight="bold", color=col)
        pax.clear()
        for n, col in TEETH:
            m = ss <= s
            pax.plot(ss[m], drop(n, ss[m]), color=col, lw=5)
            if s > 0.02:
                pax.plot([s], [drop(n, s)], "o", color=col, ms=16)
            rise = radius(n) * (1 - math.cos(math.pi / n))
            pax.text(S_MAX + 0.05, rise, f"{rise:.2f} mm", color=col, fontsize=FS, va="center",
                     fontweight="bold" if n == 32 else "normal")
        pax.set_xlim(0, S_MAX)
        pax.set_ylim(0.9, -0.05)
        pax.set_xticks([0, 1, 2, 3])
        pax.set_yticks([0, 0.25, 0.5, 0.75])
        pax.set_xlabel("chain travel (pitches)")
        pax.set_ylabel("chain drop (mm)")
        c.frame(fig)
    c.frame(fig, repeat=60)
print("done")
