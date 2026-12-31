"""Draw the plan view from layout.json: python make_plan.py -> plan_round<N>.png"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc

L = json.load(open("layout.json"))
R = L["room"]
fig, ax = plt.subplots(figsize=(10, 8), dpi=110)
ax.add_patch(Rectangle((0, 0), R["width"], R["depth"], fill=False, lw=3))
# grid: columns A.. every 1.2 m, rows 1.. every 1.2 m
cols = "ABCDEFG"
for i in range(8):
    ax.axvline(i * 1.2, color="0.9", lw=0.6, zorder=0)
    if i < 7:
        ax.text(i * 1.2 + 0.6, R["depth"] + 0.15, cols[i], ha="center", fontsize=9, color="0.4")
for j in range(6):
    ax.axhline(j * 1.2, color="0.9", lw=0.6, zorder=0)
    ax.text(-0.25, j * 1.2 + 0.6, str(j + 1), va="center", fontsize=9, color="0.4")
d = R["door"]
ax.plot([d["x0"], d["x1"]], [0, 0], color="white", lw=4)
ax.add_patch(Arc((d["hinge_x"], 0), 2 * d["leaf"], 2 * d["leaf"], theta1=0, theta2=90, ls="--"))
ax.text((d["x0"] + d["x1"]) / 2, -0.25, "door", ha="center", fontsize=8)
w = R["window"]
ax.plot([w["x0"], w["x1"]], [R["depth"], R["depth"]], color="deepskyblue", lw=5)
s = R["sink"]
ax.add_patch(Rectangle((s["x"], s["y"]), s["w"], s["d"], color="lightblue"))
ax.text(s["x"] + 0.3, s["y"] + 0.4, "sink /\neyewash", ha="center", va="center", fontsize=7)
ax.plot(*R["duct_riser"], "ks", ms=10)
ax.text(R["duct_riser"][0] - 0.1, R["duct_riser"][1] - 0.25, "duct riser", ha="right", fontsize=7)
ax.plot(*R["argon_penetration"], "g^", ms=10)
ax.text(R["argon_penetration"][0], 0.15, "Ar", ha="center", fontsize=7, color="g")
for p in R["receptacles_208v"]:
    ax.plot(*p, "r*", ms=10)

def zone_rect(it):
    z = it.get("zone", 0)
    x, y, ww, dd = it["x"], it["y"], it["w"], it["d"]
    return {"N": (x, y + dd, ww, z), "S": (x, y - z, ww, z), "E": (x + ww, y, z, dd), "W": (x - z, y, z, dd)}[it["front"]]

for it in L["items"]:
    if it.get("zone", 0) > 0 and "on" not in it:
        zx, zy, zw, zd = zone_rect(it)
        ax.add_patch(Rectangle((zx, zy), zw, zd, fill=False, hatch="///", ec="0.6", lw=0.5))
    ax.add_patch(Rectangle((it["x"], it["y"]), it["w"], it["d"], fc="#ffe0b2" if "on" in it else "#cfd8dc",
                           ec="k", ls="--" if it.get("placeholder") else "-"))
    ax.text(it["x"] + it["w"] / 2, it["y"] + it["d"] / 2, it["num"], ha="center", va="center", fontsize=10, weight="bold")
legend = "\n".join(f'{it["num"]}: {it["name"]}' for it in L["items"])
ax.text(R["width"] + 0.4, R["depth"], legend, va="top", fontsize=8, family="monospace")
ax.set_xlim(-0.6, R["width"] + 3.2); ax.set_ylim(-0.6, R["depth"] + 0.5); ax.set_aspect("equal")
ax.set_title(f'Room 214, round {L["round"]} (plan view; hatched = operator zones; dashed = placeholder size)')
ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
fig.tight_layout()
fig.savefig(f'plan_round{L["round"]}.png')
print("wrote", f'plan_round{L["round"]}.png')
