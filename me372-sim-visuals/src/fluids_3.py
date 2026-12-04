"""fluids-3: the atomizer's gas wash: 3 x (pump to 0.4 mbar, back-fill 5N Ar), target O2 < 50 ppm.

Recipe from vertical-lab/notes/alloy_atomize.md (2fb8f8b): "3 cycles, pump to 4 x 10^-1 mbar, back-fill with
5N Ar, O2 under 50 ppm". Hand calc: perfect mixing, no leaks or outgassing, back-fill to 1013 mbar,
air 20.95 % O2 (209,500 ppm), 5N argon's 10 ppm of impurities all counted as O2 (upper bound).
Time axis is schematic (no pump curve in the repo): pump-down drawn log-linear, fill linear in pressure.
"""
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

PH, PL, X0, XAR, TARGET = 1013.0, 0.4, 209500.0, 10.0, 50.0
TP, TF = 1.0, 0.35  # schematic durations of pump-down and fill


def trace(n=1200):
    t, p, x = [0.0], [PH], [X0]
    xo = X0
    for _ in range(3):
        t0 = t[-1]
        for s in np.linspace(0, 1, n // 6)[1:]:   # pump-down: composition unchanged
            t.append(t0 + s * TP); p.append(PH * (PL / PH) ** s); x.append(xo)
        t0 = t[-1]
        for s in np.linspace(0, 1, n // 6)[1:]:   # back-fill with argon: dilution
            P = PL + (PH - PL) * s
            t.append(t0 + s * TF); p.append(P); x.append(xo * PL / P + XAR * (1 - PL / P))
        xo = x[-1]
    return np.array(t), np.array(p), np.array(x)


T, P, X = trace()
ends = [i for i in range(1, len(T)) if P[i] >= PH - 1e-9 and P[i - 1] < PH]

fig = new_fig()
a1 = fig.add_axes([0.16, 0.50, 0.80, 0.31])
a2 = fig.add_axes([0.16, 0.08, 0.80, 0.36])


def draw(tn):
    m = T <= tn
    a1.clear(); a2.clear()
    for a in (a1, a2):
        a.set_xlim(0, T[-1] * 1.01); a.set_xticks([])
    a1.set_yscale("log"); a1.set_ylim(0.15, 4000)
    a1.set_yticks([0.4, 1013], ["0.4", "1013"]); a1.set_ylabel("mbar")
    a1.plot(T[m], P[m], color=BLUE, lw=6)
    a2.set_yscale("log"); a2.set_ylim(3, 2e6)
    a2.set_yticks([10, 1000, 100000], ["10", "1,000", "100,000"]); a2.set_ylabel("O₂, ppm")
    a2.axhline(TARGET, color=GREEN, ls="--", lw=4)
    a2.text(0.03, TARGET * 1.5, "50 ppm target", ha="left", va="bottom", fontsize=FS, color=GREEN)
    a2.plot(T[m], X[m], color=RED, lw=6)
    a2.text(0.03, X0 * 2.2, "air 209,500", fontsize=FS, color=RED, va="bottom")
    for k, i in enumerate(ends):
        if tn >= T[i] and k < 2:
            v = X[i]
            a2.text(T[i] - 0.02, v * (2.3 if k else 1.9), f"{v:.0f}", ha="right", va="bottom",
                    fontsize=FS_BIG, color=RED, weight="bold")
        if tn >= T[i]:
            a1.text(T[i] - 0.65, 2200, f"cycle {k + 1}", ha="center", fontsize=FS, color=MUTED)
    a2.plot([T[m][-1]], [X[m][-1]], "o", ms=22, color=RED)
    a1.plot([T[m][-1]], [P[m][-1]], "o", ms=22, color=BLUE)


with Clip("clips/fluids-3-gas-wash.mp4") as c:
    for k in range(200):
        draw(T[-1] * k / 199); c.frame(fig)
    c.frame(fig, repeat=56)
print("fluids-3 done:", [round(X[i], 2) for i in ends])
