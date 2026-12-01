"""Round 18 (#303, PR #318): #484's side-panel floor, measured, as a plan: out/service_panels.png.

`python3 point_of_use_batch.py panels` measures, along each side of each Shuttle, the stretches with clear floor 800 mm,
914 mm (36 in) and 1 m deep (out/service_panels.json). This draws them on the floor round the two Shuttles: the clear
stretches 800 mm and 1 m deep in green, what blocks the rest hatched in red and named, the machines and the Class D
posts as they stand. Kardex publishes no clearance for its swinging side panel, so the plan shows what the floor can
give wherever Kardex puts it (notes/round18.md, safety/README.md's Kardex question 2).

    python3 point_of_use_batch.py panels && python3 service_panels_plan.py
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

INK, INK2, SURF = "#191919", "#666666", "#ffffff"
GOOD, CRIT = "#0aac23", "#dc3c3d"          # status steps (the dataviz reference palette): clear, blocked
MACH, MACH_E = "#d9d9d9", "#8c8c8c"


def main() -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    import safety as S
    import safety_render as SR
    pf = json.loads((OUT / "service_panels.json").read_text())
    fl = SR.floor()["machines"]
    fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
    fig.patch.set_facecolor(SURF)
    ax.set_facecolor(SURF)
    x0, x1, y0, y1 = -3300.0, 9300.0, -2600.0, 2300.0
    # the machines round the Shuttles
    for key, lab in (("vlm", "Shuttle 1"), ("vlm2", "Shuttle 2"), ("sieve_cell", "sieving cell"),
                     ("repowder", "rePowder"), ("aconity", "Aconity MIDI"), ("packaging", "packaging")):
        a, b, c, d = fl[key]
        a_, b_ = max(a, x0), min(b, x1)
        ax.add_patch(Rectangle((a_, c), b_ - a_, d - c, facecolor=MACH, edgecolor=MACH_E, lw=1.0, zorder=2))
        ax.text((a_ + b_) / 2, (c + d) / 2 if key.startswith("vlm") else c + 140, lab, ha="center",
                va="center" if key.startswith("vlm") else "bottom", fontsize=13 if key.startswith("vlm") else 10,
                color=INK, zorder=6)
    # the aisle's north edge
    ax.axhline(-2400.0, color=INK2, lw=1.0, ls=(0, (6, 4)), zorder=1)
    ax.text(x0 + 100, -2470, "aisle (MiR250 lanes)", fontsize=9, color=INK2, va="top")
    # the strips along each side
    for side, res in pf.items():
        if side == "Shuttle 2, west (the gap)":
            continue                                  # the same 800 mm gap as Shuttle 1's east side
        xs = res["skin_x"]
        sgn = -1 if ("west" in side) else 1
        for depth, alpha in (("1000", 0.22), ("800", 0.55)):
            r = res.get(depth)
            if not r:
                continue
            d_ = float(depth)
            xa = xs if sgn > 0 else xs - d_
            if "gap" in side and d_ > 800:
                continue
            for ya, yb in r["clear"]:
                ax.add_patch(Rectangle((xa, ya), d_, yb - ya, facecolor=GOOD, alpha=alpha, edgecolor="none", zorder=3))
        # the blocked stretches at 800 mm: the side's length less the clear runs
        r8 = res["800"]
        ys = [(-1562.0, -1562.0)] + [tuple(c) for c in r8["clear"]] + [(1562.0, 1562.0)]
        xa = xs if sgn > 0 else xs - 800.0
        for (pa, pb), (qa, qb) in zip(ys[:-1], ys[1:]):
            if qa - pb > 30:
                ax.add_patch(Rectangle((xa, pb), 800.0, qa - pb, facecolor="none", edgecolor=CRIT, hatch="///", lw=1.2,
                                       zorder=4))
    # Class D posts (#379) with the batch's kit boards on them, near the Shuttles
    for st, kind, x, y, face, _ in S.PLACES:
        if kind == "b570" and x0 < x < x1 and y0 < y < y1:
            ax.add_patch(Rectangle((x - 110, y - 110), 220, 220, facecolor=CRIT, edgecolor=INK, lw=0.8, zorder=5))
            ax.text(x, y - 160, "B570 + kits", ha="center", va="top", fontsize=8.5, color=INK, zorder=6,
                    bbox=dict(boxstyle="round,pad=0.15", fc=SURF, ec="none"))
    # labels: what each side gives
    def lab(x, y, s, ha="center"):
        ax.text(x, y, s, ha=ha, va="center", fontsize=10.5, color=INK, zorder=7,
                bbox=dict(boxstyle="round,pad=0.3", fc=SURF, ec=INK2, lw=0.6))
    w1 = pf["Shuttle 1, west"]
    e2 = pf["Shuttle 2, east"]
    gp = pf["Shuttle 1, east (the gap)"]
    lab(-2350, 1100, f"Shuttle 1, west side:\nthe back {w1['1000']['clear_mm'] / 1000:.2f} m clear 1 m deep\n"
                     "(sieving cell over the front 0.62 m,\n20 mm off the skin)")
    lab(1815, 1950, f"the 800 mm gap:\n{gp['800']['clear_mm'] / 1000:.2f} m clear")
    lab(6900, 1150, f"Shuttle 2, east side:\nthe back {e2['800']['clear_mm'] / 1000:.2f} m clear 800 mm deep,\n"
                    f"{e2['1000']['clear_mm'] / 1000:.2f} m of it 1 m deep\n(the Aconity, 669 mm off the skin,\n"
                    "over the front 1.23 m)")
    # legend, in words
    from matplotlib.patches import Patch
    hs = [Patch(facecolor=GOOD, alpha=0.55, label="clear floor, 800 mm deep"),
          Patch(facecolor=GOOD, alpha=0.22, label="clear floor, 1 m deep"),
          Patch(facecolor="none", edgecolor=CRIT, hatch="///", label="blocked at 800 mm"),
          Patch(facecolor=MACH, edgecolor=MACH_E, label="machine")]
    ax.legend(handles=hs, loc="lower right", fontsize=10, frameon=True, framealpha=1.0, edgecolor=INK2)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("#484: the floor at each Shuttle's side, where a swinging service panel would open (measured, round 18)",
                 fontsize=15, color=INK, loc="left", pad=12)
    fig.text(0.012, 0.015, "Kardex publishes no clearance: its order sheet makes the swinging side a choice and has a "
             "\"no lateral access\" box. The front of each outer side is taken; the back is clear. "
             "point_of_use_batch.py panels, out/service_panels.json", fontsize=9.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    path = OUT / "service_panels.png"
    fig.savefig(path, facecolor=SURF)
    plt.close(fig)
    return path


if __name__ == "__main__":
    print("->", main())
