"""heat-2: Newtonian cooling of atomized Al droplets in argon, from twin/instruments/micro.py droplet_cooling()
(branch claude/twin-round5-20261127, 357d149): dT/dt = 6 h (T - 25) / (rho c d), h = Nu k_Ar / d, Nu = 4, k_Ar = 0.03,
rho c = 2.4e6 J/m3K for Al, T0 = 660 + 150 C superheat. Animated to the liquidus (superheat shed), latent heat ignored."""
import math
import sys

import numpy as np
from matplotlib.patches import Circle

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403
import matplotlib.cm as cm  # noqa: E402

RHO_C, NU, K_AR, T_LIQ, SUPERHEAT, T_GAS = 2.4e6, 4.0, 0.03, 660.0, 150.0, 25.0
T0 = T_LIQ + SUPERHEAT
D_UM = [25.0, 50.0, 100.0]
COLS = [RED, ORANGE, PURPLE]


def tau_s(d_um):
    d = d_um * 1e-6
    h = NU * K_AR / d
    return RHO_C * d / (6 * h)


taus = [tau_s(d) for d in D_UM]
t_liq = [t * math.log((T0 - T_GAS) / (T_LIQ - T_GAS)) for t in taus]
rates = [(T0 - T_GAS) / t for t in taus]          # = droplet_cooling("Al", d), K/s
K_AL_LIQ = 90.0                                   # W/m K, liquid Al near the melting point (handbook, assumed)
biot = NU * K_AR / (6 * K_AL_LIQ)                 # h (d/6) / k, independent of d when Nu is fixed
print("t_liq ms", [round(t * 1e3, 3) for t in t_liq], "rates", [f"{r:.3g}" for r in rates], "Bi", biot)


def T_at(t, tau):
    return T_GAS + (T0 - T_GAS) * np.exp(-t / tau)


TMAX_MS = 8.0
fig = new_fig()
dx = fig.add_axes([0.02, 0.17, 0.42, 0.64])
ax = fig.add_axes([0.55, 0.17, 0.42, 0.64])
import matplotlib; cmap = matplotlib.colormaps["inferno"]
xs = [-115.0, -30.0, 100.0]
n_anim, n_hold = 24 * 8, 48
tt = np.linspace(0, TMAX_MS, 800)

with Clip("clips/heat-2-droplet-cooling.mp4") as clip:
    for i in range(n_anim + 1):
        t_ms = TMAX_MS * min(1.0, i / n_anim * 1.04)
        dx.clear()
        dx.set_xlim(-160, 160)
        dx.set_ylim(-150, 70)
        dx.set_aspect("equal")
        dx.axis("off")
        for x, d, tau, tl, col in zip(xs, D_UM, taus, t_liq, COLS):
            T = T_at(t_ms * 1e-3, tau)
            frozen = t_ms * 1e-3 >= tl
            face = "#9db0c4" if frozen else cmap(0.30 + 0.65 * (T - T_LIQ) / SUPERHEAT)
            dx.add_patch(Circle((x, 0), d / 2, facecolor=face, edgecolor=col, lw=6))
            dx.text(x, -62, f"{d:.0f} µm", ha="center", va="top", fontsize=FS, color=col, fontweight="bold")
            if frozen:
                dx.text(x, -105, f"{tl * 1e3:.1f} ms", ha="center", va="top", fontsize=FS, color=col)
        ax.clear()
        ax.set_xlim(0, TMAX_MS)
        ax.set_ylim(640, 830)
        ax.set_xlabel("time in flight (ms)")
        ax.set_ylabel("droplet T (°C)")
        ax.set_xticks([0, 2, 4, 6, 8])
        ax.set_yticks([660, 710, 760, 810])
        ax.axhline(T_LIQ, color=MUTED, ls="--", lw=3)
        ax.text(TMAX_MS, T_LIQ - 4, "liquidus", color=MUTED, ha="right", va="top", fontsize=FS)
        for d, tau, tl, col in zip(D_UM, taus, t_liq, COLS):
            k = tt <= min(t_ms, tl * 1e3)
            ax.plot(tt[k], T_at(tt[k] * 1e-3, tau), color=col, lw=6)
            if t_ms * 1e-3 >= tl:
                ax.plot([tl * 1e3], [T_LIQ], "o", ms=22, color=col, zorder=5, clip_on=False)
        ax.text(TMAX_MS, 822, f"Bi = {biot * 1e4:.0f}×10⁻⁴", ha="right", va="top", fontsize=FS, color=INK)
        clip.frame(fig)
    clip.frame(fig, repeat=n_hold)
