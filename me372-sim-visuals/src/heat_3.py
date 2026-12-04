"""heat-3: evaporative cooling of the CubXL corrosion well under three lids, from cubxl_evap.py's evaporative_cooling
block (vertical-lab/out/cubxl_evap.json, branch claude/twin-round5-20261127, 400fda4). Marangoni numbers and
evaporation rates are the committed values; roll speeds (log of Ma over the onset 80) and vapour dots are illustrative."""
import json
import math
import subprocess
import sys

import numpy as np
from matplotlib.patches import Circle, Rectangle

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403

raw = subprocess.run(["git", "-C", "..", "show", "origin/claude/twin-round5-20261127:vertical-lab/out/cubxl_evap.json"],
                     capture_output=True, text=True, check=True).stdout
ev = json.loads(raw)["evaporative_cooling"]
ONSET = ev["onset_marangoni"]
CASES = [("open", "open well"), ("gap cap", "clearance cap"), ("O-ring", "O-ring cap")]
ma = [ev["cases"][k]["marangoni"] for _, k in CASES]
evap = [ev["cases"][k]["evaporation_uL_h"] for _, k in CASES]
print("Ma", ma, "evap uL/h", evap, "onset", ONSET)

R, WALL, DEPTH, TOPY = 4.0, 1.2, 3.0, 10.0          # bore radius, wall, liquid depth (150 uL / 50 mm2), bore top, mm
CX = [0.0, 13.0, 26.0]
speed = [max(0.0, math.log10(m / ONSET)) for m in ma]
speed = [s / max(speed) for s in speed]
rng = np.random.default_rng(3)


def vel(p, cx):
    """Two counter-rotating cells filling the liquid (x in [cx-R, cx+R], y in [0, DEPTH])."""
    x = (p[:, 0] - (cx - R)) / R                      # 0..2
    y = p[:, 1] / DEPTH
    u = np.pi / DEPTH * np.sin(np.pi * x) * np.cos(np.pi * y)
    v = -np.pi / R * np.cos(np.pi * x) * np.sin(np.pi * y)
    return np.stack([u, v], 1)


tracers = []
for cx in CX:
    n = 70
    tracers.append(np.stack([cx - R + 0.25 + rng.random(n) * (2 * R - 0.5), 0.2 + rng.random(n) * (DEPTH - 0.4)], 1))
vap = [np.zeros((0, 2)) for _ in CX]
acc = [0.0 for _ in CX]
spawn = [1.6 * e / evap[0] for e in evap]          # dots per frame, proportional to the committed evaporation rate

fig = new_fig()
ax = fig.add_axes([0.02, 0.10, 0.60, 0.74])
bx = fig.add_axes([0.72, 0.17, 0.26, 0.62])
n_frames, n_hold = 24 * 9, 48
dt = 0.035
with Clip("clips/heat-3-evaporative-stirring.mp4") as clip:
    for i in range(n_frames + 1):
        ax.clear()
        ax.set_xlim(-6.5, 32.5)
        ax.set_ylim(-6.6, 13.5)
        ax.set_aspect("equal")
        ax.axis("off")
        for j, (cx, (lab, key)) in enumerate(zip(CX, CASES)):
            # walls and floor
            ax.add_patch(Rectangle((cx - R - WALL, -WALL), WALL, TOPY + WALL, color="#b9b9b9"))
            ax.add_patch(Rectangle((cx + R, -WALL), WALL, TOPY + WALL, color="#b9b9b9"))
            ax.add_patch(Rectangle((cx - R, -WALL), 2 * R, WALL, color="#c98a3c"))          # copper floor
            ax.add_patch(Rectangle((cx - R, 0), 2 * R, DEPTH, color="#cfe3f6"))
            # lids
            if key == "clearance cap":
                ax.add_patch(Rectangle((cx - R - WALL - 0.4, TOPY + 0.55), 2 * (R + WALL + 0.4), 0.8, color="#555555"))
                for sx in (-1, 1):
                    ax.add_patch(Rectangle((cx + sx * (R + WALL + 0.4) - (0.5 if sx > 0 else 0.0) * 0 - (0 if sx > 0 else 0.5) + (0 if sx < 0 else 0), TOPY - 1.6), 0.5, 2.15, color="#555555"))
            elif key == "O-ring cap":
                ax.add_patch(Rectangle((cx - R - WALL - 0.4, TOPY), 2 * (R + WALL + 0.4), 0.8, color="#555555"))
                for sx in (-1, 1):
                    ax.add_patch(Circle((cx + sx * (R + 0.35), TOPY - 0.35), 0.38, color="#111111"))
            # tracers in the liquid
            p = tracers[j]
            if speed[j] > 0:
                h = dt * 3.0 * speed[j]
                k1 = vel(p, cx); k2 = vel(p + 0.5 * h * k1, cx); k3 = vel(p + 0.5 * h * k2, cx); k4 = vel(p + h * k3, cx)
                p = p + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
                p[:, 0] = np.clip(p[:, 0], cx - R + 0.1, cx + R - 0.1)
                p[:, 1] = np.clip(p[:, 1], 0.08, DEPTH - 0.08)
                tracers[j] = p
            if speed[j] > 0:
                gx, gy = np.meshgrid(np.linspace(cx - R, cx + R, 120), np.linspace(0, DEPTH, 50))
                psi = np.sin(np.pi * (gx - (cx - R)) / R) * np.sin(np.pi * gy / DEPTH)
                ax.contour(gx, gy, psi, levels=[-0.75, -0.4, -0.1, 0.1, 0.4, 0.75], colors=[BLUE], linewidths=2,
                           alpha=0.45)
            ax.plot(p[:, 0], p[:, 1], "o", ms=7, color=BLUE)
            # vapour dots
            acc[j] += spawn[j]
            nn = int(acc[j]); acc[j] -= nn
            if nn:
                new = np.stack([cx - R + 0.3 + rng.random(nn) * (2 * R - 0.6), np.full(nn, DEPTH + 0.1)], 1)
                vap[j] = np.vstack([vap[j], new])
            v = vap[j]
            if len(v):
                v = v + np.stack([rng.normal(0, 0.10, len(v)), 0.16 + rng.normal(0, 0.05, len(v))], 1)
                if key == "clearance cap":
                    under = (v[:, 1] > TOPY - 0.2) & (np.abs(v[:, 0] - cx) < R + WALL + 0.9)
                    v[under, 1] = np.minimum(v[under, 1], TOPY + 0.35)
                    v[under, 0] += np.sign(v[under, 0] - cx + 1e-6) * 0.22
                    v[:, 0] = np.where(np.abs(v[:, 0] - cx) < R, v[:, 0], v[:, 0])
                    out = np.abs(v[:, 0] - cx) >= R + WALL + 0.9
                    v[out, 1] -= 0.0
                v[:, 0] = np.where((np.abs(v[:, 0] - cx) < R + 0.0) | (v[:, 1] > TOPY), v[:, 0],
                                   np.clip(v[:, 0], cx - R + 0.05, cx + R - 0.05))
                v = v[v[:, 1] < 13.3]
                vap[j] = v
                ax.plot(v[:, 0], v[:, 1], "o", ms=6, color=MUTED, alpha=0.8)
            col = RED if ma[j] > ONSET else BLUE
            ax.text(cx, -2.0, lab, ha="center", va="top", fontsize=FS, fontweight="bold", color=INK)
            ax.text(cx, -4.3, f"Ma {ma[j]:.0f}" if ma[j] >= 10 else f"Ma {ma[j]:.1f}", ha="center", va="top", fontsize=FS, color=col)
        # Marangoni bars, log scale, onset line
        bx.clear()
        g = min(1.0, i / 36.0)
        vals = [10 ** (g * math.log10(max(m, 1.0001))) for m in ma]
        bx.bar(range(3), vals, color=[RED if m > ONSET else BLUE for m in ma], width=0.65)
        bx.set_yscale("log")
        bx.set_ylim(1, 3000)
        bx.set_yticks([1, 10, 100, 1000])
        bx.set_yticklabels(["1", "10", "100", "1000"])
        bx.axhline(ONSET, color=INK, ls="--", lw=3)
        bx.text(2.0, ONSET * 1.3, f"onset\n{ONSET}", ha="center", va="bottom", fontsize=FS, color=INK, linespacing=1.0)
        bx.set_xticks(range(3))
        bx.set_xticklabels(["open", "gap", "O-ring"], fontsize=FS)
        bx.set_ylabel("Marangoni no.")
        clip.frame(fig)
    clip.frame(fig, repeat=n_hold)
