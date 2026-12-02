"""Where each element sits: the class of material that holds its man-made mass.

The transpose of class_composition.png. For each element, its mass in the yearly flow is
split by class of material (class mass x the element's share of that class), in the mean
of the two aggregate scenarios (04_material_flows.py), which differ only in construction
minerals.

Inputs : data/class_composition.csv, data/material_classes.csv, data/element_share.csv
Outputs: figures/element_classes.png, data/element_classes.csv
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
CLASSES = ["Construction minerals", "Metals", "Bio-based", "Polymers", "Ceramics and glass", "Other materials"]
COLOR = dict(zip(CLASSES, S.SLOTS[:6]))  # the same colours as material_classes.png
ORDER = ["Construction minerals", "Ceramics and glass", "Metals", "Polymers", "Bio-based", "Other materials"]
WHITE_INK = {"Construction minerals", "Metals", "Other materials"}
# elements split across classes, plus copper and chlorine as single-class examples; the rest
# of the top 20 sit almost wholly in one class (named in the footnote)
SHOW = ["O", "Si", "Ca", "Fe", "Al", "C", "Mg", "Na", "H", "Mn", "N", "Cu", "Cl"]


def table() -> pd.DataFrame:
    cc = pd.read_csv(DATA / "class_composition.csv").set_index("symbol")
    mass = pd.read_csv(DATA / "material_classes.csv").set_index("class").flow_mt
    es = pd.read_csv(DATA / "element_share.csv").set_index("symbol")
    a = cc[CLASSES].mul(mass.reindex(CLASSES), axis=1)  # Mt of each element in each class, scenario A
    b = a.copy()
    b["Construction minerals"] = cc["Construction minerals (silicate aggregates)"] * mass["Construction minerals"]
    m = (a + b) / 2
    out = m.div(m.sum(axis=1), axis=0).reindex(SHOW)[ORDER]
    out.insert(0, "flow_mt_central", m.sum(axis=1).reindex(SHOW))
    out.insert(1, "name", es.name.reindex(SHOW))
    out.to_csv(DATA / "element_classes.csv")
    return out


def plot(t: pd.DataFrame) -> None:
    S.setup()
    h = 0.36 * len(t) + 2.3
    fig, ax = plt.subplots(figsize=(13, h))
    fig.subplots_adjust(left=0.17, right=0.97, top=1 - 1.45 / h, bottom=0.75 / h)
    fig.text(0.015, 1 - 0.2 / h, "Where each element sits", fontsize=17, fontweight="bold", va="top")
    fig.text(0.015, 1 - 0.6 / h, "Share of each element's mass in the materials made in a year, by class of material "
             "(mean of the two aggregate scenarios).", fontsize=10.5, color=S.INK2, va="top")
    y = np.arange(len(t))
    left = np.zeros(len(t))
    for c in ORDER:
        v = t[c].to_numpy()
        visible = t[c].max() >= 0.005  # a class too small to see in any bar stays out of the legend
        ax.barh(y, v, left=left, height=0.66, color=COLOR[c], edgecolor=S.SURFACE, linewidth=1.5,
                label=c if visible else None)
        for yi, vi, li in zip(y, v, left):
            if vi >= 0.06:
                ax.text(li + vi / 2, yi, f"{vi:.0%}", ha="center", va="center", fontsize=8,
                        color="#ffffff" if c in WHITE_INK else S.INK)
        left += v
    ax.set_yticks(y, [f"{n} ({S.fmt_tonnes(mt * 1e6)})" for n, mt in zip(t.name, t.flow_mt_central)], fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=6, fontsize=9, frameon=False)
    fig.text(0.015, 0.01, "Element mass in the yearly flow in brackets. Not shown: K, Ti and S are almost all in "
             "construction minerals; Cr, Zn, Pb and Ni all in metals. The silicate part of aggregates is modelled as "
             "average crust,\nso the rock share of Fe, Al and Mn is at the high end: real sand is richer in quartz. "
             "Class compositions: data/class_composition.csv (recipes in compositions.py). Numbers: "
             "data/element_classes.csv.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "element_classes.png")
    plt.close(fig)


if __name__ == "__main__":
    t = table()
    plot(t)
    pd.set_option("display.width", 200)
    print(t.round(3).to_string())
