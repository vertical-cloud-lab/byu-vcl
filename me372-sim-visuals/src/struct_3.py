"""struct-3: lid-camera post root (PR 234). Beam bending stress vs FEA up the post: Kt at the root.

Data: ot2-overhead-camera/lid-mount/fea/results.json, run bulk_b_lateral_x (10 N lateral,
2.5 N per post at the top face, bottom face of the base fixed):
  szz_tension_face_z16_per_post_MPa, szz_tension_face_z56_per_post_MPa (10 and 50 mm above root),
  max_von_mises_2mm_above_root_MPa, max_szz_tension_in_posts_MPa (at z = 6.22, the root corner).
Hand calc: sigma(z) = F (z_top - z) c / I with F = 2.5 N, c = 5 mm, I = section.all.I.
"""
import json
import subprocess
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403
from matplotlib.patches import Circle, Rectangle  # noqa: E402

R = json.loads(subprocess.check_output(
    ["git", "show", "origin/claude/ot2-lid-camera-mount-20260925:"
     "ot2-overhead-camera/lid-mount/fea/results.json"]))
run = R["runs"]["bulk_b_lateral_x"]
F = R["analytic"]["bulk"]["F_lateral_per_post_N"]
I = R["section"]["all"]["I"]
c = R["section"]["c"]
Z0 = 6.0
ZT = R["inputs"]["z_post_top"]


def hand(z):
    return F * (ZT - z) * c / I


fea_pts = [
    (Z0 + 50, float(np.mean(run["szz_tension_face_z56_per_post_MPa"]))),
    (Z0 + 10, float(np.mean(run["szz_tension_face_z16_per_post_MPa"]))),
    (Z0 + 2, run["max_von_mises_2mm_above_root_MPa"]),
]
root = (run["max_szz_tension_in_posts_at"]["xyz"][2], run["max_szz_tension_in_posts_MPa"])
kt = root[1] / hand(Z0)
print("hand root", hand(Z0), "fea root", root, "Kt", kt, [(z, s, s / hand(z)) for z, s in fea_pts])

fig = new_fig()
axL = fig.add_axes([0.03, 0.12, 0.27, 0.70])
axR = fig.add_axes([0.45, 0.12, 0.52, 0.70])
for ax in (axL, axR):
    ax.set_ylim(-6, 110)

# left: one post, hand-calc stress colour, exaggerated deflection
axL.set_xlim(-38, 38)
axL.axis("off")
axL.add_patch(Rectangle((-38, 0), 76, Z0, color="#9a9a9a"))
for k in range(9):
    x = -36 + 9 * k
    axL.plot([x, x - 5], [0, -5], color=INK, lw=2)
zz = np.linspace(Z0, ZT, 50)
ss = np.linspace(-c, c, 9)
Zg, Sg = np.meshgrid(zz, ss, indexing="ij")
L = ZT - Z0
VIS = 50.0
SMAX = 3.3
cmap = plt.get_cmap("RdBu_r")
mesh = [None]
arrow = [None]
hot = Circle((-c, Z0), 0.0, color=RED, alpha=0.0, zorder=6)
axL.add_patch(hot)


def draw_post(g):
    if mesh[0] is not None:
        mesh[0].remove()
    xi = (Zg - Z0) / L
    w = g * 0.28 * VIS * xi ** 2 * (3 - xi) / 2
    sig = -g * F * (ZT - Zg) * Sg / I  # tension on the -x face for a +x tip load
    mesh[0] = axL.pcolormesh(Sg + w, Zg, sig, cmap=cmap, vmin=-SMAX, vmax=SMAX, shading="gouraud")
    if arrow[0] is not None:
        arrow[0].remove()
    tipx = c + g * 0.28 * VIS
    arrow[0] = axL.annotate("", xy=(tipx + 1, ZT - 3), xytext=(tipx + 22, ZT - 3),
                            arrowprops=dict(arrowstyle="<|-", lw=5, color=INK, mutation_scale=40)) if g > 0.05 else None
    if arrow[0] is not None:
        arrow[0].arrow_patch.set_arrowstyle("-|>", head_length=1.2, head_width=0.8)
        arrow[0].remove()
        arrow[0] = axL.annotate("", xy=(tipx + 22, ZT - 3), xytext=(tipx + 1, ZT - 3),
                                arrowprops=dict(arrowstyle="-|>", lw=5, color=INK, mutation_scale=40))


# right: stress vs height
axR.set_xlim(0, 3.7)
axR.set_xticks([0, 1, 2, 3])
axR.set_yticks([0, 50, 100])
axR.set_xlabel("Bending stress (MPa)")
axR.set_ylabel("Height (mm)")
axR.axhline(Z0, color="#9a9a9a", lw=3)
ln, = axR.plot([], [], color=BLUE, lw=6)
dots = axR.scatter([], [], s=480, color=INK, zorder=5)
rdot = axR.scatter([], [], s=700, color=RED, zorder=6)
lab_hand = axR.text(1.05, 62, "", color=BLUE, fontsize=FS)
lab_fea = axR.text(0.82, 22, "", color=INK, fontsize=FS)
lab_kt = axR.text(root[1] - 0.05, 18, "", color=RED, fontsize=FS_BIG, fontweight="bold", ha="right")

T1, T2, T3, T4, HOLD = 48, 120, 168, 192, 72
with Clip("clips/struct-3-post-root-kt.mp4") as clip:
    for i in range(T4 + HOLD):
        g = min(1.0, i / T1)
        g = 1 - (1 - g) ** 2
        draw_post(g)
        if i >= T1:
            f = min(1.0, (i - T1) / (T2 - T1))
            zs = np.linspace(ZT, ZT - f * (ZT - Z0), 60)
            ln.set_data(hand(zs), zs)
            if f >= 1:
                lab_hand.set_text("beam hand calc")
        if i >= T2:
            k = min(3, 1 + (i - T2) // 16)
            dots.set_offsets(np.array([[s, z] for z, s in fea_pts[:k]]))
            if k == 3:
                lab_fea.set_text("FEA")
        if i >= T3:
            rdot.set_offsets(np.array([[root[1], root[0]]]))
            p = min(1.0, (i - T3) / 12)
            hot.set_radius(3.5 + 1.5 * np.sin(np.pi * p))
            hot.set_alpha(0.85)
            lab_kt.set_text(f"Kt ≈ {kt:.1f}")
        clip.frame(fig)
