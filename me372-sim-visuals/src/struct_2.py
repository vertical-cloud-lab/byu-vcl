"""struct-2: OT-2 lid-camera mount posts (PR 234). First bending mode, beam theory vs FEA.

Data: ot2-overhead-camera/lid-mount/fea/results.json
  analytic.bulk.f1_cantilever_Hz (292.9), runs.bulk_c_modal.frequencies_Hz[0] (291.3)
  analytic.printed.f1_cantilever_solid_top_Hz (216.1), runs.printed_c_modal (220.0)
Mode shape drawn from the clamped-free Euler-Bernoulli solution (beta1 L = 1.8751).
"""
import json
import math
import subprocess
import sys

import numpy as np

sys.path.insert(0, "src")
from clipkit import *  # noqa: E402,F403
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

R = json.loads(subprocess.check_output(
    ["git", "show", "origin/claude/ot2-lid-camera-mount-20260925:"
     "ot2-overhead-camera/lid-mount/fea/results.json"]))
an, runs = R["analytic"], R["runs"]
vals = {
    "Solid PLA": (an["bulk"]["f1_cantilever_Hz"], runs["bulk_c_modal"]["frequencies_Hz"][0]),
    "As printed": (an["printed"]["f1_cantilever_solid_top_Hz"], runs["printed_c_modal"]["frequencies_Hz"][0]),
}
print(vals)
L, Z0, PW = R["inputs"]["post_length_mm"], 6.0, 10.0

b1 = 1.8751040687
sg = (math.cosh(b1) + math.cos(b1)) / (math.sinh(b1) + math.sin(b1))


def phi(x):
    return (np.cosh(b1 * x) - np.cos(b1 * x) - sg * (np.sinh(b1 * x) - np.sin(b1 * x))) / 2.0


fig = new_fig()
axL = fig.add_axes([0.02, 0.05, 0.42, 0.77])
axR = fig.add_axes([0.56, 0.12, 0.42, 0.66])

axL.set_xlim(-95, 95)
axL.set_ylim(-14, 140)
axL.set_aspect("equal")
axL.axis("off")
axL.add_patch(Rectangle((-75, 0), 150, Z0, color="#9a9a9a"))
for k in range(16):
    x = -75 + 10 * k
    axL.plot([x, x - 6], [0, -8], color=INK, lw=2)
zz = np.linspace(0, 1, 60)
posts = []
for x0 in (-47.0, 47.0):
    p = Polygon(np.zeros((120, 2)), closed=True, color=BLUE)
    axL.add_patch(p)
    posts.append((x0, p))
hz = axL.text(0, 122, "", ha="center", fontsize=FS_BIG, fontweight="bold", color=INK)


def draw_posts(a):
    w = a * phi(zz)
    z = Z0 + zz * L
    for x0, p in posts:
        left = np.c_[x0 - PW / 2 + w, z]
        right = np.c_[x0 + PW / 2 + w, z][::-1]
        p.set_xy(np.r_[left, right])


# right panel: grouped bars
cats = list(vals)
xs = np.arange(len(cats))
bw = 0.36
axR.set_xlim(-0.6, len(cats) - 0.4)
axR.set_ylim(0, 340)
axR.set_xticks(xs)
axR.set_xticklabels(cats)
axR.set_yticks([0, 100, 200, 300])
axR.set_ylabel("First mode (Hz)")
bars_b = axR.bar(xs - bw / 2 - 0.01, [0, 0], bw, color=BLUE)
bars_f = axR.bar(xs + bw / 2 + 0.01, [0, 0], bw, color="#555555")
labs = []
for j in range(len(cats)):
    labs.append(axR.text(xs[j] - bw / 2 - 0.01, 0, "", ha="center", va="bottom", fontsize=FS, color=BLUE))
    labs.append(axR.text(xs[j] + bw / 2 + 0.01, 0, "", ha="center", va="bottom", fontsize=FS, color="#555555"))
leg_b = axR.text(xs[0] - bw / 2 - 0.01, 12, "", ha="center", va="bottom", fontsize=FS, color="white", rotation=90)
leg_f = axR.text(xs[0] + bw / 2 + 0.01, 12, "", ha="center", va="bottom", fontsize=FS, color="white", rotation=90)

N = 264
f_fea = vals["Solid PLA"][1]
with Clip("clips/struct-2-post-modes.mp4") as c:
    for i in range(N):
        tsec = i / FPS
        draw_posts(13.0 * math.sin(2 * math.pi * 0.9 * tsec))
        if i >= 24:
            hz.set_text(f"{f_fea:.0f} Hz")
        g = min(1.0, max(0.0, (i - 48) / 96))
        g = 1 - (1 - g) ** 3
        for j, cat in enumerate(cats):
            hb, hf = vals[cat]
            bars_b[j].set_height(hb * g)
            bars_f[j].set_height(hf * g)
            if g >= 1:
                labs[2 * j].set_text(f"{hb:.0f}")
                labs[2 * j].set_y(hb + 4)
                labs[2 * j + 1].set_text(f"{hf:.0f}")
                labs[2 * j + 1].set_y(hf + 4)
        if g >= 1:
            leg_b.set_text("beam")
            leg_f.set_text("FEA")
        c.frame(fig)
