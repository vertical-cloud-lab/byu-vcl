"""What each class of material is made of, element by element (mass shares).

One 100% bar per class from data/class_composition.csv (04_material_flows.py), plus the
whole yearly flow and the in-use stock from data/element_share.csv. Seven named
elements and "Other": eight categories, the palette's eight slots in fixed order.

Output: figures/class_composition.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
X_A = 0.70 * 1500 / 2370  # carbonate share of aggregates in the carbonate-rich scenario (04_material_flows.py)
EST = DATA / "aggregates_rock_types_estimate.csv"
X_C = float(pd.read_csv(EST).central.iloc[0]) if EST.exists() else X_A / 2
ELS = ["O", "Si", "Ca", "Fe", "Al", "C", "H"]
CATS = ELS + ["Other"]
COLOR = dict(zip(CATS, S.SLOTS[:7] + [S.OTHER]))
ROWS = [("All man-made mass, in use (2020)", "stock"), ("All materials made in a year", "flow"),
        ("Construction minerals", "Construction minerals (central)"),
        ("Construction minerals, carbonate-rich ¹", "Construction minerals"),
        ("Construction minerals, all silicate ¹", "Construction minerals (silicate aggregates)"),
        ("Ceramics and glass", "Ceramics and glass"), ("Metals", "Metals"), ("Polymers", "Polymers"),
        ("Bio-based (wood, paper, fibres)", "Bio-based"),
        ("Engineered materials ²", "Engineered materials")]


def main() -> None:
    S.setup()
    cc = pd.read_csv(DATA / "class_composition.csv").set_index("symbol")
    es = pd.read_csv(DATA / "element_share.csv").set_index("symbol")
    shares = {}
    for label, key in ROWS:
        if key in ("stock", "flow"):
            col = es[f"{key}_share_central"]
        elif key in cc.columns:
            col = cc[key]
        else:
            continue
        v = {e: float(col.get(e, 0.0)) for e in ELS}
        v["Other"] = max(0.0, 1 - sum(v.values()))
        shares[label] = v
    tab = pd.DataFrame(shares).T[CATS]
    tab.to_csv(DATA / "class_composition_top7.csv")

    fig, ax = plt.subplots(figsize=(13, 7.2))
    fig.subplots_adjust(left=0.24, right=0.98, top=0.81, bottom=0.17)
    fig.text(0.02, 0.965, "What each class of material is made of", fontsize=17, fontweight="bold", va="top")
    lo, hi = 1 - tab.Other.max(), 1 - tab.Other.min()
    fig.text(0.02, 0.905, f"Mass share of each element. These seven elements make up {lo:.0%}–{hi:.0%} of every class.",
             fontsize=10.5, color=S.INK2, va="top")
    y = range(len(tab))
    ax.set_xlim(0, 1)
    ax.set_ylim(len(tab) - 0.5, -0.5)  # limits first: fit_text measures segments in pixels; first row on top
    for i, (lab, row) in enumerate(tab.iterrows()):
        left = 0.0
        for e in CATS:
            w = row[e]
            if w <= 0:
                continue
            ax.barh(i, w, left=left, height=0.66, color=COLOR[e], edgecolor=S.SURFACE, linewidth=2)
            if w >= 0.03:  # labelled only where the label fits inside its segment
                S.fit_text(ax, left + w / 2, i, f"{e} {w*100:.0f}%", "", w * 0.94, 0.6, sizes=(8,), shorten=False, ha="center",
                           va="center", color=S.INK if e in ("Ca", "Fe", "Al", "Other") else "#ffffff")
            left += w
    ax.set_yticks(list(y), tab.index, fontsize=9.5)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(axis="y", length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLOR[e]) for e in CATS]
    ax.legend(handles, CATS, ncol=8, loc="lower left", bbox_to_anchor=(0, 1.01), fontsize=9)
    fig.text(0.02, 0.02, f"Totals and construction minerals: aggregates {X_C:.0%} limestone and dolomite, the central "
             f"estimate (section 1a). ¹ Ends of the range: aggregates in US proportions ({X_A:.0%} carbonate), and all "
             "silicate rock.\nMetals: raw steel, cast iron, aluminium and copper (primary and recycled), refined zinc and "
             "lead, and every other metal's primary production. Polymers: plastics, synthetic fibres, natural rubber.\n"
             "Bio-based: wood (50% C, 42% O, 6% H), paper as cellulose with 10% CaCO3 filler. Recipes and sources: "
             "compositions.py.\n² Everything except construction minerals, bricks and tiles: metals, glass, refractories, "
             "polymers, wood, paper, fibres.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "class_composition.png")
    plt.close(fig)
    print((tab * 100).round(1).to_string())


if __name__ == "__main__":
    main()
