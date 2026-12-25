"""The figure of round 8 item 6 (issue 591): gpbo7's porosity model at 10 % and 5 % refit growth.

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/calib/fig8.py [DIR]          # reads DIR/calib8_por.json, writes DIR/calib8_por.png

Left: the z-scores' sd of each decision's held model, leave-one-out (1 if calibrated). Middle: the same model on the
next 30 days' rows (decisions with at least ``F_MIN`` of them). Right: leave-one-family-out parity on the last day,
10 % growth. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
# the reference palette's first two categorical slots (validated as a pair, light mode), text and grid inks
COL = {"0.1": "#257de0", "0.05": "#f47230"}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
F_MIN = 10                  # decisions whose next 30 days hold at least this many rows (as calib8.report)


def main(argv):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = Path(argv[0]) if argv else HERE
    r = json.loads((out / "calib8_por.json").read_text())
    k = "log_por"
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.3), dpi=130)
    for ax in axs:
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(TEXT2)
        ax.tick_params(colors=TEXT2, labelsize=8)
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    for j, (key, title) in enumerate((("z_sd", "Leave-one-out: sd of z"), ("f_z_sd", "Next 30 days' rows: sd of z"))):
        ax = axs[j]
        ax.axhline(1.0, color=TEXT2, lw=1, ls=(0, (4, 3)))
        for g, R in r["replays"].items():
            S = [x for x in R[k]["series"] if key in x and x["n"] >= 20 and (key == "z_sd" or x["f_n"] >= F_MIN)]
            d = np.array([x["day"] for x in S])
            y = np.array([x[key] for x in S])
            lab = f"{100 * float(g):.0f} % growth ({R[k]['counts']['fit']} refits)"
            ax.plot(d, y, color=COL[g], lw=2, label=lab)
            ax.annotate(f"{100 * float(g):.0f} %", (d[-1], y[-1]), xytext=(4, 7 if g == "0.1" else -7),
                        textcoords="offset points", color=TEXT, fontsize=8, va="center")
        ax.set_title(title, fontsize=10, color=TEXT, loc="left")
        ax.set_xlabel("simulated day (decisions with at least 20 rows)", fontsize=8, color=TEXT2)
        ax.set_ylabel("sd of z (1 = calibrated)", fontsize=8, color=TEXT2)
        ax.legend(frameon=False, fontsize=8, labelcolor=TEXT)
    ax = axs[2]
    last = list(r["replays"]["0.1"][k]["points"])[-1]
    P = r["replays"]["0.1"][k]["points"][last]
    rows = P.get("rows")
    if rows:
        y, mu, sd = map(np.array, (rows["y"], rows["lofo_mu"], rows["lofo_sd"]))
        lo, hi = min(y.min(), mu.min()) - 0.3, max(y.max(), mu.max()) + 0.3
        ax.plot([lo, hi], [lo, hi], color=TEXT2, lw=1, ls=(0, (4, 3)))
        ax.errorbar(y, mu, yerr=sd, fmt="none", ecolor=COL["0.1"], alpha=0.25, lw=0.8)
        ax.scatter(y, mu, s=14, color=COL["0.1"], edgecolor="white", linewidth=0.6, zorder=3)
        m = P["lofo"]
        ax.set_title(f"Leave one family out, day {P['day']:.0f}, 10 % growth", fontsize=10, color=TEXT, loc="left")
        ax.text(0.03, 0.97, f"{m['n']} rows, {m['families']} families\nRMSE {m['rmse']:.2f}, R² {m['r2']:.2f}\n"
                f"z mean {m['z_mean']:+.2f}, sd {m['z_sd']:.2f}", transform=ax.transAxes, va="top", fontsize=8,
                color=TEXT)
        ax.set_xlabel("measured log porosity", fontsize=8, color=TEXT2)
        ax.set_ylabel("predicted from the other families (±1 sd)", fontsize=8, color=TEXT2)
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
    fig.suptitle("gpbo7's porosity model, automated lab, seed 0 (round 7's paired run), replayed at 10 % and 5 % refit "
                 "growth (simulated)", fontsize=10, color=TEXT, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out / "calib8_por.png")
    print(out / "calib8_por.png")


if __name__ == "__main__":
    main(sys.argv[1:])
