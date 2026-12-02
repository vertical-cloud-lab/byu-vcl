"""Overview: a year of man-made materials, split three ways.

Three pairs of 100% bars, each comparing two splits of the same thing:
  1. by class of material, mass against value (data/value_by_material.csv)
  2. by element, all materials against engineered materials (data/element_share.csv,
     data/class_composition.csv)
  3. metals, world output against metals service centres' listings
     (data/catalog_vs_tonnage.csv)
Panel 1's 51 Gt comes from data/value_by_material.csv, and panel 2's 51 Gt and 3.9 Gt from
data/material_flows_resolved.csv (the same rows). Footnote 3 reads its years and totals from
data/catalog_vs_tonnage.csv and data/material_flows_resolved.csv.
Each panel has its own legend, and segments are labelled in place where the label fits.
Classes keep the colours of material_classes.png, elements those of class_composition.png.

Inputs : the files above
Output : figures/overview.png
"""

from __future__ import annotations

from pathlib import Path

import re

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
CLASSES = ["Construction minerals", "Metals", "Bio-based", "Polymers", "Ceramics and glass", "Other materials"]
CLASS_ORDER = ["Construction minerals", "Ceramics and glass", "Metals", "Polymers", "Bio-based", "Other materials"]
CLASS_COLOR = {k: dict(zip(CLASSES, S.SLOTS[:6]))[k] for k in CLASS_ORDER}  # colours as material_classes.png
CLASS_LABEL = {"Bio-based": "Wood, paper, fibres", "Ceramics and glass": "Bricks, tiles, glass"}
ELS = ["O", "Si", "Ca", "Fe", "Al", "C", "H"]
EL_COLOR = dict(zip(ELS + ["Other"], S.SLOTS[:7] + [S.OTHER]))  # as class_composition.png
METALS = ["Carbon and alloy steel", "Stainless steel", "Aluminium", "Copper and its alloys", "Cast iron", "Other metals"]
METAL_COLOR = dict(zip(METALS, [S.SLOTS[1], S.SLOTS[4], S.SLOTS[0], S.SLOTS[3], S.SLOTS[6], S.OTHER]))
LEGEND = {"O": "Oxygen (O)", "Si": "Silicon (Si)", "Ca": "Calcium (Ca)", "Fe": "Iron (Fe)", "Al": "Aluminium (Al)",
          "C": "Carbon (C)", "H": "Hydrogen (H)", "Other": "Other elements", "Other materials": "Other",
          "Carbon and alloy steel": "Carbon and alloy steel", "Copper and its alloys": "Copper and its alloys"}


def panels() -> list[tuple[str, list[tuple[str, dict[str, float]]], dict[str, str]]]:
    v = pd.read_csv(DATA / "value_by_material.csv")
    c = v.groupby("cls")[["mt", "value_usd_bn"]].sum()
    mass = (c.mt / c.mt.sum()).reindex(CLASS_ORDER).fillna(0)
    value = (c.value_usd_bn / c.value_usd_bn.sum()).reindex(CLASS_ORDER).fillna(0)
    p1 = ("By class of material: mass against value",
          [(f"Mass, {c.mt.sum() / 1e3:.0f} Gt", mass.to_dict()),
           (f"Value, \\${c.value_usd_bn.sum() / 1e3:.1f} trillion", value.to_dict())], CLASS_COLOR)
    es = pd.read_csv(DATA / "element_share.csv").set_index("symbol").flow_share_central
    eng = pd.read_csv(DATA / "class_composition.csv").set_index("symbol")["Engineered materials"]
    flows = pd.read_csv(DATA / "material_flows_resolved.csv")
    eng_gt = flows[~flows.level1.eq("Construction minerals") & ~flows.level2.isin(["Fired clay", "Ceramic tiles"])].mt.sum()

    def split(s: pd.Series) -> dict[str, float]:
        d = {e: float(s.get(e, 0.0)) for e in ELS}
        d["Other"] = max(0.0, 1 - sum(d.values()))
        return d

    p2 = ("By element: all materials against engineered materials",
          [(f"All materials, {flows.mt.sum() / 1e3:.0f} Gt", split(es)),
           (f"Engineered, {eng_gt / 1e3:.1f} Gt ¹", split(eng))], EL_COLOR)
    cv = pd.read_csv(DATA / "catalog_vs_tonnage.csv")
    cv = cv[cv.panel.eq("Metals")].set_index("family")
    p3 = ("Metals: world output against what stockists list",
          [(f"World output, {cv.world_mt.sum() / 1e3:.1f} Gt ³", cv.world_share.reindex(METALS).fillna(0).to_dict()),
           ("Service-centre listings ²", cv.listing_share_mean.reindex(METALS).fillna(0).to_dict())], METAL_COLOR)
    return [p1, p2, p3]


def draw(ax, title: str, bars: list[tuple[str, dict[str, float]]], colors: dict[str, str]) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(1.42, -1.3)  # limits first: fit_text measures segments in pixels; first bar on top
    yx = ax.get_yaxis_transform()
    ax.text(0, -1.12, title, fontsize=11.5, fontweight="bold", va="center", ha="left", color=S.INK, transform=yx)
    keys = [k for k in colors if any(b[1].get(k, 0) > 0 for b in bars)]
    handles = [Patch(facecolor=colors[k], edgecolor="none", label=LEGEND.get(k, CLASS_LABEL.get(k, k))) for k in keys]
    ax.legend(handles=handles, loc="center left", bbox_to_anchor=(0, -0.58), bbox_transform=yx, ncol=len(handles),
              frameon=False, fontsize=9.5, handlelength=1.1, handleheight=1.0, handletextpad=0.5, columnspacing=1.5,
              borderpad=0, borderaxespad=0)
    for i, (label, shares) in enumerate(bars):
        left = 0.0
        for k in keys:
            w = shares.get(k, 0.0)
            if w <= 0:
                continue
            col = colors[k]
            ax.barh(i, w, left=left, height=0.62, color=col, edgecolor=S.SURFACE, linewidth=2)
            ink = S.ink_on(mcolors.to_rgba(col))
            name = CLASS_LABEL.get(k, k)
            pct = f"{w * 100:.0f}%" if w >= 0.095 else f"{w * 100:.1f}%"  # one decimal below 10%, as in the text
            tries = [(f"{name} {pct}", (9, 8)), (pct, (8.5, 7.5)), (f"{w * 100:.0f}%", (8.5, 7.5))] if w >= 0.02 else []
            for txt, sizes in tries:
                if S.fit_text(ax, left + w / 2, i, txt, "", w * 0.94, 0.55, sizes=sizes, shorten=False, ha="center",
                              va="center_baseline", color=ink) is not None:
                    break
            left += w
    ax.set_yticks(range(len(bars)), [b[0] for b in bars], fontsize=9.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xticks([])
    for s_ in ("top", "right", "left", "bottom"):
        ax.spines[s_].set_visible(False)


def main() -> None:
    S.setup()
    ps = panels()
    (_, (m, v), _), (_, (_, (_, eng)), _) = ps[0], ps[1]
    fig, axes = plt.subplots(3, 1, figsize=(13, 8.6))
    fig.subplots_adjust(left=0.19, right=0.985, top=0.855, bottom=0.085, hspace=0.30)
    fig.text(0.015, 0.975, "A year of man-made materials, split three ways", fontsize=17, fontweight="bold", va="top")
    cm, met = "Construction minerals", "Metals"
    fig.text(0.015, 0.928, f"Three comparisons. Construction minerals are {m[1][cm]:.0%} of the mass but "
             f"{v[1][cm]:.0%} of the value; metals are {m[1][met]:.0%} of the mass and {v[1][met]:.0%} of the value. "
             f"Leave out construction\nminerals, bricks and tiles, and what is left is {eng['Fe']:.0%} iron. Stockists "
             "list far more stainless steel, aluminium and copper than their share of world output.",
             fontsize=10.5, color=S.INK2, va="top")
    for ax, (title, bars, colors) in zip(axes, ps):
        draw(ax, title, bars, colors)
    cv = pd.read_csv(DATA / "catalog_vs_tonnage.csv").set_index("family")
    cs_year = re.search(r"worldsteel, (\d{4})", cv.loc["Carbon and alloy steel", "world_basis"]).group(1)
    fl = pd.read_csv(DATA / "material_flows_resolved.csv")
    met = fl[fl.level1.eq("Metals")]
    raw = met[met.material.eq("Steel (raw steel)")].iloc[0]
    alloy = met[met.level2.eq("Alloying elements (mostly into steel)")].mt.sum()
    fig.text(0.015, 0.012, "¹ Everything except construction minerals, bricks and tiles. ² Mean share of listings across five "
             f"North American metals service centres' sitemaps (section 4b). ³ As in section 4b: crude steel (worldsteel, "
             f"{cs_year}) and the other\nmetals' output. Section 3a's metals total, {met.mt.sum() / 1e3:.1f} Gt, uses "
             f"{raw.year} raw steel ({raw.mt:,.0f} Mt) and adds {alloy:.0f} Mt of alloying elements. Element shares at the "
             "central estimate of what aggregates are made of. Value at 2024 prices (section 3b).\nNumbers: "
             "data/value_by_material.csv, data/element_share.csv, data/class_composition.csv, data/catalog_vs_tonnage.csv, "
             "data/material_flows_resolved.csv.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "overview.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
