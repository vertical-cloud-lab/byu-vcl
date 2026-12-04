"""struct-1: press-fit spring finger (PR 60). Hand-calc cantilever vs CalculiX FEA.

Data: wireless-color-sensor/cad/fea/fit_study_results.json (FEA peak von Mises per bore)
and the finger geometry/material in fea_spring_finger.py (R_OUT 3.0 mm, finger length
H = 6 mm, slit 0.5 mm, PETG E = 2100 MPa, yield 50 MPa, endurance 25 MPa).
Hand calc: cantilever with an imposed tip deflection d, rectangular b x t section,
t = R_OUT - bore/2.  Free tip: sigma = 3 E d t / (2 L^2).  Guided tip: twice that.
"""
import json
import subprocess
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403
from matplotlib.patches import Rectangle  # noqa: E402

rows = json.loads(subprocess.check_output(
    ["git", "show", "origin/copilot/recreate-wireless-color-sensor-tool:"
     "wireless-color-sensor/cad/fea/fit_study_results.json"]))["rows"]
E, L, RO = 2100.0, 6.0, 3.0
YIELD, ENDUR = 50.0, 25.0
d = np.array([r["deflection_mm"] for r in rows])
fea = np.array([r["vmax_mpa"] for r in rows])
t = RO - np.array([r["bore_id"] for r in rows]) / 2
s_free = 3 * E * d * t / (2 * L ** 2)
s_guid = 2 * s_free
ratio = float(np.mean(fea / s_free))
print("mean FEA/free-tip ratio", ratio)

fig = new_fig()
axL = fig.add_axes([0.03, 0.06, 0.33, 0.76])
axR = fig.add_axes([0.50, 0.17, 0.47, 0.64])

# ---- right panel: stress vs tip deflection
axR.set_xlim(0, 0.25)
axR.set_ylim(0, 115)
axR.set_xticks([0, 0.1, 0.2])
axR.set_yticks([0, 50, 100])
axR.set_xlabel("Tip deflection (mm)")
axR.set_ylabel("Peak stress (MPa)")
axR.axhline(YIELD, color=RED, lw=3, ls="--")
axR.axhline(ENDUR, color=ORANGE, lw=3, ls="--")
axR.text(0.004, YIELD + 2, "Yield", color=RED, fontsize=FS, va="bottom")
axR.text(0.004, ENDUR + 2, "Endurance", color=ORANGE, fontsize=FS, va="bottom")
ln_free, = axR.plot([], [], color=BLUE, lw=6)
dots = axR.scatter([], [], s=420, color=INK, zorder=5)
lab_free = axR.text(0.252, s_free[-1], "", color=BLUE, fontsize=FS, va="center")
lab_fea = axR.text(0.2, 108, "", color=INK, fontsize=FS, va="center", ha="right")
lab_ratio = axR.text(0.13, 88, "", color=INK, fontsize=FS_BIG, fontweight="bold")

# ---- left panel: finger side view, hand-calc bending stress
ri0 = 1.7
axL.set_xlim(-0.6, 5.2)
axL.set_ylim(-2.3, 7.6)
axL.set_aspect("equal")
axL.axis("off")
axL.add_patch(Rectangle((ri0, -2.0), RO - ri0 + 1.2, 2.0, color="#bbbbbb"))  # base ring
for k in range(7):
    axL.plot([ri0 + 0.2 * k * 1.15, ri0 + 0.2 * k * 1.15 + 0.35], [-2.0, -2.3], color=INK, lw=2)
nozzle = Rectangle((-0.5, 5.3), 2.2, 2.3, color="#8a8a8a", alpha=0.9)
axL.add_patch(nozzle)
nz_lab = axL.text(0.6, 6.45, "nozzle", ha="center", va="center", fontsize=FS, color="white")
zz = np.linspace(0, L, 40)
ss = np.linspace(-0.5, 0.5, 9)
Z, S = np.meshgrid(zz, ss, indexing="ij")
VIS = 6.0  # visual exaggeration of the deflection
mesh = [None]
cmap = plt.get_cmap("RdBu_r")
smax = s_free[-1]


def draw_finger(dl, tk):
    if mesh[0] is not None:
        mesh[0].remove()
    w = dl * (Z / L) ** 2 * (3 - Z / L) / 2  # free-tip cantilever shape
    X = ri0 + tk / 2 + S * tk + VIS * w
    sig = 3 * E * dl * (L - Z) * (S * tk) / L ** 3
    mesh[0] = axL.pcolormesh(X, Z, sig, cmap=cmap, vmin=-smax, vmax=smax,
                             shading="gouraud")
    nozzle.set_x(-0.5 + VIS * dl)
    nz_lab.set_x(0.6 + VIS * dl)



N = 180
with Clip("clips/struct-1-spring-finger.mp4") as c:
    for i in range(N + 1):
        f = i / N
        dl = d[-1] * f
        k = int(np.searchsorted(d, dl, side="right"))
        tk = np.interp(dl, d, t) if dl >= d[0] else t[0]
        draw_finger(dl, tk)
        ln_free.set_data(np.r_[0, d[:k]], np.r_[0, s_free[:k]])
        dots.set_offsets(np.c_[d[:k], fea[:k]] if k else np.empty((0, 2)))
        if k == len(d):
            lab_fea.set_text("FEA")
            lab_free.set_text("")
        c.frame(fig)
    axR.annotate("", xy=(d[-1] - 0.004, fea[-1] - 4), xytext=(d[-1] - 0.004, s_free[-1] + 3),
                 arrowprops=dict(arrowstyle="<->", lw=4, color=INK))
    lab_ratio.set_text(f"×{ratio:.1f}")
    lab_ratio.set_position((0.224, 66))
    lab_ratio.set_ha("right")
    axR.text(0.10, 1.5, "beam hand calc", color=BLUE, fontsize=FS, va="bottom")
    for j in range(36):
        c.frame(fig)
    c.frame(fig, repeat=60)
