"""How much the element answer rides on what the world's aggregates are made of.

Aggregates (crushed stone, sand and gravel, bound or not) are most of the mass made in a
year, and nobody reports their rock type for the world. This plots the element shares of
the yearly flow against the carbonate share of aggregates (limestone and dolomite, the
rest modelled as average crust), with everything else held fixed, from the sweep in
04_material_flows.py. It marks the two scenarios the report brackets with and the
evidence-based estimate for the world, if data/aggregates_rock_types_estimate.csv exists.

Inputs : data/aggregate_sensitivity.csv, data/aggregates_rock_types_estimate.csv (optional)
Output : figures/aggregate_sensitivity.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
NAMES = {"O": "Oxygen", "Si": "Silicon", "Ca": "Calcium", "Fe": "Iron", "Al": "Aluminium", "C": "Carbon"}
COLOR = dict(zip(NAMES, S.SLOTS[:6]))  # the same element colours as class_composition.png
SCEN_A = 0.70 * 1500 / 2370  # US crushed stone 70% carbonate, by tonnage share of US aggregates


def estimate() -> tuple[float, float, float, str] | None:
    p = DATA / "aggregates_rock_types_estimate.csv"
    if not p.exists():
        return None
    e = pd.read_csv(p).iloc[0]
    return float(e.central), float(e.low), float(e.high), str(e.label)


def crossing(d: pd.DataFrame, a: str, b: str) -> float:
    """The carbonate share at which element b's share passes element a's (linear in x)."""
    x = d.index.to_numpy()
    diff = d[b].to_numpy() - d[a].to_numpy()
    k = int(np.argmax(diff > 0))
    return float(x[k - 1] - diff[k - 1] * (x[k] - x[k - 1]) / (diff[k] - diff[k - 1]))


def main() -> None:
    S.setup()
    d = pd.read_csv(DATA / "aggregate_sensitivity.csv").set_index("carbonate_share_of_aggregates")
    est = estimate()
    xc = crossing(d, "Si", "Ca")
    fig, ax = plt.subplots(figsize=(13, 6.6))
    fig.subplots_adjust(left=0.07, right=0.86, top=0.80, bottom=0.17)
    fig.text(0.015, 0.965, "What the world's aggregates are made of decides silicon against calcium", fontsize=17,
             fontweight="bold", va="top")
    fig.text(0.015, 0.905, "Element shares of all the materials made in a year, as the share of limestone and "
             "dolomite in the world's crushed stone, sand and gravel varies.\nEverything else is held fixed.",
             fontsize=10.5, color=S.INK2, va="top")
    ax.set_xlim(0, 0.70)
    ax.set_ylim(0, 0.50)
    if est is not None:
        c, lo, hi, lab = est
        ax.axvspan(lo, hi, color=S.OTHER, alpha=0.28, lw=0, zorder=0)
        ax.axvline(c, color=S.INK, lw=1.2, zorder=1)
        ax.text(c, 0.335, f"{lab}\n{c:.0%} ({lo:.0%}–{hi:.0%})", ha="center", va="top", fontsize=9, color=S.INK,
                bbox=dict(fc=S.SURFACE, ec="none", pad=1.5), zorder=5)
    for x, lab in [(0.0, "Scenario B:\nall silicate rock"), (SCEN_A, "Scenario A:\nUS mix")]:
        ax.axvline(x, color=S.INK2, lw=1, ls=(0, (3, 3)), zorder=1)
        ax.text(x + 0.006, 0.395, lab, ha="left", va="top", fontsize=8.5, color=S.INK2)
    ends = []
    for e, name in NAMES.items():
        ax.plot(d.index, d[e], color=COLOR[e], lw=2, zorder=3, label=name, solid_capstyle="round")
        ends.append([float(d[e].iloc[-1]), f"{name} {d[e].iloc[-1]:.0%}", COLOR[e]])
    # end labels, nudged apart where lines end close together
    ends.sort(key=lambda r: r[0])
    gap = 0.021
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + gap)
    for (yl, txt, col), e in zip(ends, sorted(NAMES, key=lambda k: d[k].iloc[-1])):
        ax.annotate(txt, xy=(0.70, d[e].iloc[-1]), xytext=(0.712, yl), textcoords="data", va="center", fontsize=9.5,
                    color=S.INK, annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=col, lw=1, shrinkA=0, shrinkB=2))
    yc = float(np.interp(xc, d.index, d.Si))
    ax.plot([xc], [yc], "o", ms=8, mfc=S.SURFACE, mec=S.INK, mew=1.5, zorder=4)
    ax.annotate(f"Calcium passes silicon\nat {xc:.0%} carbonate", xy=(xc, yc), xytext=(xc - 0.012, yc + 0.075),
                fontsize=9, color=S.INK, va="bottom", arrowprops=dict(arrowstyle="-", color=S.INK2, lw=1))
    ax.set_xticks(np.arange(0, 0.71, 0.1), [f"{v:.0%}" for v in np.arange(0, 0.71, 0.1)])
    ax.set_yticks(np.arange(0, 0.51, 0.1), [f"{v:.0%}" for v in np.arange(0, 0.51, 0.1)])
    ax.set_xlabel("Limestone and dolomite, share of the world's aggregates (by mass)")
    ax.set_ylabel("Share of man-made mass made in a year")
    S.tidy_axes(ax, "y")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=6, fontsize=9.5, frameon=False)
    fig.text(0.015, 0.012, "Carbonate rock modelled as calcite, dolomite included; silicate rock as average crust "
             "(CRC), so the rock share of Fe and Al is at the high end, since real sand is richer in quartz.\nScenario A: "
             "US crushed stone (70% carbonate) and US sand and gravel in US proportions (USGS MCS 2026), 44% carbonate "
             "in all. Mg, Na, K and H each stay under 2%.\nNumbers: data/aggregate_sensitivity.csv "
             "(04_material_flows.py).", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "aggregate_sensitivity.png")
    plt.close(fig)
    print(f"Ca passes Si at {xc:.3f}")


if __name__ == "__main__":
    main()
