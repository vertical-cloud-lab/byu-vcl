"""heat-1: vacuum drying of a machined Al cup + plug (PR 373). Replays machining_sim.py drying()'s lumped energy
budget (vertical-lab/machining_sim.py, branch claude/twin-round5-20261127, cb509fb) as IPA-left-vs-time curves.
Constants copied verbatim from DRY, PART_G, CP and ipa_t_eq()."""
import math
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

DRY = dict(T_wall=318.15, p_ch_mbar=7.0, emissivity=0.10, area_m2=0.0061, pump_down_s=180.0,
           contact_w_per_k=(0.01, 0.05), bore_ml=6.0, film_ml=0.2)
PART_G_AL = 32.08 + 3.17
CP_AL = 0.90


def ipa_t_eq(p_mbar):
    return 1505.52 / (8.00308 - math.log10(p_mbar * 0.750062)) - 211.6 + 273.15


T_eq = ipa_t_eq(DRY["p_ch_mbar"])
C = PART_G_AL * CP_AL                               # J/K
sens = C * (DRY["T_wall"] - T_eq)                   # J
rad = 5.67e-8 * DRY["emissivity"] * DRY["area_m2"] * (DRY["T_wall"] ** 4 - T_eq ** 4)
pd = DRY["pump_down_s"] / 60.0


def ipa_curve(ml, g, t_min):
    """g of IPA left: the part's heat goes first, spread over the pump-down, then q = rad + g dT (drying()'s budget)."""
    m0 = ml * 0.786
    latent = m0 * 756.0
    first = min(sens, latent)
    q = rad + g * (DRY["T_wall"] - T_eq)
    e = np.where(t_min <= pd, first * t_min / pd, first + (t_min - pd) * 60.0 * q)
    m = np.clip(m0 - e / 756.0, 0.0, None)
    t_dry = pd + max(0.0, latent - sens) / q / 60.0        # drying(): pump-down + rest / q
    return m, t_dry


full = DRY["bore_ml"] + DRY["film_ml"]
cases = [("film only", DRY["film_ml"], 0.05, GREEN), ("full bore, good contact", full, 0.05, ORANGE),
         ("full bore, poor contact", full, 0.01, RED)]
TMAX = 60.0
fig = new_fig()
ax = fig.add_axes([0.085, 0.15, 0.56, 0.66])
bx = fig.add_axes([0.73, 0.15, 0.25, 0.66])
n_sweep, n_hold = 24 * 8, 48
tt = np.linspace(0, TMAX, 600)
curves = [(lab, *ipa_curve(ml, g, tt), col) for lab, ml, g, col in cases]
energies = [("part", sens / 1e3, BLUE), ("film", DRY["film_ml"] * 0.786 * 756 / 1e3, GREEN),
            ("bore", full * 0.786 * 756 / 1e3, ORANGE)]
print("T_eq C", T_eq - 273.15, "sens J", sens, "rad W", rad, [(c[0], c[3]) for c in curves])

with Clip("clips/heat-1-vacuum-drying.mp4") as clip:
    for i in range(n_sweep + 1):
        f = i / n_sweep
        t_now = TMAX * min(1.0, f * 1.05)
        ax.clear()
        ax.set_xlim(0, TMAX)
        ax.set_ylim(0, 5.3)
        ax.set_xlabel("minutes in the dryer")
        ax.set_ylabel("IPA left (g)")
        ax.set_xticks([0, 10, 20, 30, 40, 50, 60])
        ax.set_yticks([0, 1, 2, 3, 4, 5])
        ax.axvline(10, color=MUTED, ls="--", lw=3)
        ax.text(10.8, 5.0, "10 min budget", color=MUTED, fontsize=FS, va="center")
        k = tt <= t_now
        ax.fill_between(tt[k], curves[1][1][k], curves[2][1][k], color=ORANGE, alpha=0.18, lw=0)
        for lab, m, t_dry, col in curves:
            ax.plot(tt[k], m[k], color=col, lw=6)
            if t_now >= t_dry:
                ax.plot([t_dry], [0.0], "o", ms=22, color=col, clip_on=False, zorder=5)
                x, y, ha = {GREEN: (0.6, 0.35, "left"), ORANGE: (17.0, 0.35, "left"), RED: (50.0, 1.45, "center")}[col]
                ax.text(x, y, f"{t_dry:.0f} min", color=col, fontsize=FS, ha=ha, fontweight="bold")
        # energy budget bars (kJ), grow during the first second
        bx.clear()
        g = min(1.0, i / 24.0)
        names = [e[0] for e in energies]
        vals = [e[1] * g for e in energies]
        bx.bar(range(3), vals, color=[e[2] for e in energies], width=0.7)
        for j, e in enumerate(energies):
            if g >= 1.0:
                bx.text(j, e[1] + 0.12, f"{e[1]:.1f}", ha="center", fontsize=FS, fontweight="bold", color=e[2])
        bx.set_xticks(range(3))
        bx.set_xticklabels(names)
        bx.set_ylim(0, 4.3)
        bx.set_yticks([0, 1, 2, 3, 4])
        bx.set_ylabel("heat (kJ)")
        clip.frame(fig)
    clip.frame(fig, repeat=n_hold)
