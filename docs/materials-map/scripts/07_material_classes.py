"""Angle: classes and subclasses of material, by tonnage.

Left : two tall segmented bars, one per view, segments = material class
       - made in a year (data/material_flows_resolved.csv, about 2024)
       - in use, the 2020 stock (Elhacham et al. 2020, Extended Data Table 1)
Right: a treemap of the yearly flow without concrete, aggregates and asphalt, whose
       size would flatten everything else, coloured by class.

Colours follow the raw-materials figure where the meaning carries over: construction
minerals = non-metallic minerals (slot 1), metals = metal ores (slot 2), bio-based =
biomass (slot 3), polymers = fossil fuels, their feedstock (slot 4).

Outputs: data/material_classes.csv, figures/material_classes.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import squarify

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
CLASSES = ["Construction minerals", "Metals", "Bio-based", "Polymers", "Ceramics and glass", "Other materials"]
COLOR = dict(zip(CLASSES, S.SLOTS[:6]))
# Elhacham et al. 2020 stock categories (Gt, 2020) mapped onto the classes; "other" (23 Gt)
# split as in 04_material_flows.py
STOCK = {"Construction minerals": 549 + 386 + 65, "Ceramics and glass": 92 + 3, "Metals": 39,
         "Bio-based": 15 + 2, "Polymers": 3}
BIG = {"Concrete", "Aggregates", "Asphalt"}
LABEL_MIN = 0.07  # a segment shorter than this (share of the bar) is listed under the bars instead
SHORT = {"Polyethylene, low and linear low density": "PE-LD/LLD", "Polyethylene, high and medium density": "PE-HD/MD",
         "Polyvinyl chloride (PVC)": "PVC", "Polypropylene (PP)": "PP", "Polyethylene terephthalate (PET)": "PET",
         "Polyurethane (PUR)": "PUR", "Polystyrene and EPS (PS)": "PS", "Other thermosets": "Thermosets",
         "Other thermoplastics": "Other thermoplastics",
         "Recycled, bio-based and other plastics (not split by polymer)": "Recycled and bio-based plastics",
         "Steel (raw steel)": "Steel", "Aluminium (primary)": "Aluminium, primary", "Copper (refined)": "Copper, refined",
         "Cast iron (grey and ductile iron castings)": "Cast iron", "Aluminium (recycled)": "Aluminium, recycled",
         "Copper (scrap melted directly by fabricators)": "Copper, direct-melt scrap",
         "Synthetic fibres (polyester, nylon, acrylic)": "Synthetic fibres", "Glass (container, flat, tableware, fibre)":
         "Glass", "Ceramic tiles (wall and floor)": "Ceramic tiles", "Refractories (shaped and unshaped)": "Refractories",
         "Gypsum plasterboard (gypsum content)": "Plasterboard (gypsum)",
         "Man-made cellulosic fibres (viscose, lyocell, acetate)": "Cellulosic fibres",
         "Other plant fibres (jute, coir, flax, hemp, sisal...)": "Other plant fibres"}


def main() -> None:
    S.setup()
    f = pd.read_csv(DATA / "material_flows_resolved.csv")
    by = f.groupby("level1").mt.sum().reindex(CLASSES).fillna(0)
    tab = pd.DataFrame({"flow_mt": by, "flow_share": by / by.sum(),
                        "stock_gt": pd.Series(STOCK).reindex(CLASSES).fillna(0)})
    tab["stock_share"] = tab.stock_gt / tab.stock_gt.sum()
    tab.rename_axis("class").to_csv(DATA / "material_classes.csv")

    fig = plt.figure(figsize=(15, 9))
    fig.text(0.02, 0.975, "Classes of man-made material, by mass", fontsize=17, fontweight="bold", va="top")
    fig.text(0.02, 0.94, "Left: what is made in a year, and what is in use. Right: the yearly flow without concrete, "
             "aggregates and asphalt (area = tonnes).", fontsize=10.5, color=S.INK2, va="top")

    ax = fig.add_axes([0.05, 0.17, 0.27, 0.71])
    for i, (col, tot, lab) in enumerate([("flow_share", by.sum() / 1e3, f"Made in a year\n≈{by.sum()/1e3:.0f} Gt, about 2024"),
                                          ("stock_share", tab.stock_gt.sum(), f"In use\n≈{tab.stock_gt.sum():,.0f} Gt, 2020")]):
        b = 0.0
        for c in CLASSES:
            v = tab.loc[c, col]
            if v <= 0:
                continue
            ax.bar(i, v, bottom=b, width=0.62, color=COLOR[c], edgecolor=S.SURFACE, linewidth=2)
            if v > LABEL_MIN:
                ax.text(i, b + v / 2, f"{c.replace(' ', chr(10), 1)}\n{v:.0%}", ha="center", va="center", fontsize=8.5,
                        color="#ffffff" if c in ("Construction minerals", "Metals") else S.INK)
            b += v
        ax.text(i, 1.015, lab, ha="center", va="bottom", fontsize=9.5)
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(0, 1.12)
    ax.set_xticks([])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    for s_ in ("top", "right", "bottom"):
        ax.spines[s_].set_visible(False)
    small = [f"{c} {tab.loc[c, 'flow_share']:.1%} / {tab.loc[c, 'stock_share']:.1%}" for c in CLASSES
             if 0 < min(tab.loc[c, 'flow_share'], tab.loc[c, 'stock_share']) <= LABEL_MIN]
    ax.text(-0.45, -0.02, "Too small to label (yearly / in use):\n" + "\n".join(small), ha="left", va="top",
            fontsize=8, color=S.INK2, transform=ax.get_xaxis_transform())

    ax2 = fig.add_axes([0.36, 0.12, 0.62, 0.76])
    t = f[~f.level2.isin(BIG)].copy()
    # fold the long tail of small metals and specialty elements into one tile per class
    small_rows = t.mt < 15
    tail = (t[small_rows].groupby("level1", as_index=False).mt.sum()
            .assign(material=lambda d: d.level1.map({"Metals": "All other metals", "Other materials":
                                                      "Li, B, rare earths, Zr, graphite..."}).fillna("Other")))
    t = pd.concat([t[~small_rows][["level1", "material", "mt"]], tail[["level1", "material", "mt"]]])
    t["k"] = t.level1.map({c: i for i, c in enumerate(CLASSES)})
    t = t.sort_values(["k", "mt"], ascending=[True, False])
    rects = squarify.squarify(squarify.normalize_sizes(t.mt.tolist(), 100, 100), 0, 0, 100, 100)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(100, 0)  # limits first: fit_text measures tiles in pixels
    for r, row in zip(rects, t.itertuples()):
        ax2.add_patch(plt.Rectangle((r["x"], r["y"]), r["dx"], r["dy"], fc=COLOR[row.level1], ec=S.SURFACE, lw=2))
        S.fit_text(ax2, r["x"] + 0.8, r["y"] + 1.0, SHORT.get(row.material, row.material),
                   S.fmt_tonnes(row.mt * 1e6), r["dx"] - 1.2, r["dy"] - 1.4, sizes=(8, 6.5, 5.6), va="top", ha="left",
                   color="#ffffff" if row.level1 in ("Construction minerals", "Metals") else S.INK)
    ax2.axis("off")
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLOR[c]) for c in CLASSES if c in set(t.level1)]
    ax2.legend(handles, [c for c in CLASSES if c in set(t.level1)], loc="upper left", bbox_to_anchor=(0, -0.01),
               ncol=6, fontsize=9)
    fig.text(0.02, 0.012, "Sources: material_flows_resolved.csv (USGS, GCCA, GAIN, Olsson et al. 2025, Plastics Europe, "
             "FAOSTAT and others, row by row); stock from Elhacham et al. 2020, Nature 588:442.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "material_classes.png")
    plt.close(fig)
    print(tab.round(3).to_string())


if __name__ == "__main__":
    main()
