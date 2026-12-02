"""A map of the elements: world production against price per kilogram.

Each element at its primary production (02_element_production.py) and its 2024 price per
kilogram of contained element (03_element_value.py). The diagonals are lines of equal
yearly value, so an element's distance along them is what its production is worth.
Calcium and magnesium are placed at the part of their production that is valued (lime and
gypsum; magnesium metal), so that tonnage times price is still their value.

Input : data/element_value.csv
Output: figures/element_price_volume.png, data/element_price_volume.csv
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
# label offsets (points) where two symbols would collide
OFFSET = {"Pt": (-15, 3), "V": (4, -11), "Ce": (4, -11), "Co": (4, -11), "P": (-11, 3), "Sc": (-14, 3),
          "Sr": (4, 4), "Sb": (5, 3)}


def main() -> None:
    v = pd.read_csv(DATA / "element_value.csv")
    v = v[v.tonnes.gt(0) & v.usd_per_kg_element.gt(0)].copy()
    v["local_price"] = v.local_price.astype(str).eq("True")
    v[["Z", "symbol", "name", "tonnes", "valued_tonnes", "usd_per_kg_element", "value_usd", "local_price",
       "price_basis"]].to_csv(DATA / "element_price_volume.csv", index=False)
    part = v[v.valued_tonnes.lt(v.tonnes * 0.999)].set_index("symbol")  # valued on part of their production
    v["tonnes"] = v.valued_tonnes  # plot where tonnage x price = value

    S.setup()
    fig, ax = plt.subplots(figsize=(13, 9))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.86, bottom=0.13)
    fig.text(0.015, 0.97, "A map of the elements: how much is made, and what a kilogram costs", fontsize=17,
             fontweight="bold", va="top")
    fig.text(0.015, 0.925, f"{len(v)} elements: world primary production against the 2024 price per kg of contained "
             "element. Diagonals: equal value of a year's production.", fontsize=10.5, color=S.INK2, va="top")
    xlo, xhi, ylo, yhi = 1, 1e10, 1e-2, 1e6
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(ylo, yhi)  # limits first, so the diagonals' on-screen angle can be measured
    xs = np.logspace(0, 10, 50)
    (x0, y0), (x1, y1) = ax.transData.transform([(1e2, 1e3), (1e3, 1e2)])
    angle = np.degrees(np.arctan2(y1 - y0, x1 - x0))
    for val in [1e8, 1e9, 1e10, 1e11]:
        ys = val / (xs * 1000)
        ax.plot(xs, ys, color=S.GRID, linewidth=1.2, zorder=0)
        # label each diagonal just inside where it enters the plot (top edge, or left edge)
        xt = max(val / (yhi * 1000), xlo) * 1.6
        ax.text(xt, val / (xt * 1000) * 1.15, f"${val/1e9:g}bn a year" if val >= 1e9 else f"${val/1e6:g}m a year",
                fontsize=8, color=S.INK2, rotation=angle, rotation_mode="anchor", va="bottom")
    solid = v[~v.local_price]
    ax.scatter(solid.tonnes, solid.usd_per_kg_element, s=46, color=S.SLOTS[0], edgecolor=S.SURFACE, linewidth=1,
               zorder=3, label="Price per kg of the element")
    loc = v[v.local_price]
    ax.scatter(loc.tonnes, loc.usd_per_kg_element, s=46, facecolor=S.SURFACE, edgecolor=S.SLOTS[0], linewidth=1.5,
               zorder=3, label="US unit value of a product sold locally (overstates the world price)")
    for r in v.itertuples():
        ax.annotate(r.symbol, (r.tonnes, r.usd_per_kg_element), xytext=OFFSET.get(r.symbol, (4, 3)),
                    textcoords="offset points", fontsize=8.5, color=S.INK)
    ax.set_xticks([1, 1e2, 1e4, 1e6, 1e8, 1e10], ["1 t", "100 t", "10 kt", "1 Mt", "100 Mt", "10 Gt"])
    ax.set_yticks([1e-2, 1, 1e2, 1e4, 1e6], ["$0.01", "$1", "$100", "$10,000", "$1,000,000"])
    ax.set_xlabel("World primary production, tonnes a year (log scale)")
    ax.set_ylabel("Price per kg of contained element, 2024 (log scale)")
    S.tidy_axes(ax, "")
    ax.legend(loc="lower left", fontsize=9)
    fig.text(0.015, 0.015, "Production and prices: USGS Mineral Commodity Summaries 2026 data release, plus Johnson "
             "Matthey for Ru, Rh and Ir production; conversions in element_contributions.csv and "
             "element_value_chains.csv.\nElements without a price in the release (H, U, the noble gases and others) "
             "are left out. Calcium and magnesium sit at the part of production that is valued: the calcium in lime and "
             f"gypsum ({part.loc['Ca', 'valued_tonnes'] / 1e9:.2f} of {part.loc['Ca', 'tonnes'] / 1e9:.1f} Gt; cement is not "
             f"valued) and\nmagnesium metal ({part.loc['Mg', 'valued_tonnes'] / 1e6:.1f} of "
             f"{part.loc['Mg', 'tonnes'] / 1e6:.1f} Mt; magnesite is not valued).", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "element_price_volume.png")
    plt.close(fig)
    fit = np.polyfit(np.log10(v.tonnes), np.log10(v.usd_per_kg_element), 1)
    print(f"{len(v)} elements; log-log slope {fit[0]:.2f}; median value ${v.value_usd.median()/1e9:.1f}bn; "
          f"between $1bn and $100bn: {v.value_usd.between(1e9, 1e11).sum()}")


if __name__ == "__main__":
    main()
