"""A map of engineered materials, by material and by product form.

Engineered materials are everything in the yearly flow except construction minerals,
bricks and tiles: metals, polymers, wood, paper, fibres, glass and refractories, about
3.9 Gt a year. Area = tonnes, colour = class (as in material_classes.png). Inside each
material, the tiles are its product forms or grades, where a world split exists, from the
same splits as forms.png. Form shares come from other years than the totals they divide
(steel: 2014 shares of hot-rolled products, applied to 2024 raw steel).

Inputs : data/material_flows_resolved.csv, data/forms_figure.csv
Outputs: figures/engineered_map.png, data/engineered_map.csv (every tile, in Mt)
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
COLOR = dict(zip(CLASSES, S.SLOTS[:6]))  # the same colours as material_classes.png
WHITE_INK = {"Metals"}

# material row in material_flows_resolved.csv -> the tile group it belongs to
GROUP = {"Steel (raw steel)": "Steel", "Aluminium (primary)": "Aluminium", "Aluminium (recycled)": "Aluminium",
         "Copper (refined)": "Copper", "Copper (scrap melted directly by fabricators)": "Copper",
         "Cast iron (grey and ductile iron castings)": "Cast iron", "Zinc": "Zinc", "Lead": "Lead",
         "Synthetic fibres (polyester, nylon, acrylic)": "Synthetic fibres", "Natural rubber": "Natural rubber",
         "Paper and paperboard": "Paper and board", "Sawnwood": "Sawnwood", "Wood-based panels": "Wood-based panels",
         "Cotton lint": "Natural and cellulosic fibres",
         "Man-made cellulosic fibres (viscose, lyocell, acetate)": "Natural and cellulosic fibres",
         "Other plant fibres (jute, coir, flax, hemp, sisal...)": "Natural and cellulosic fibres",
         "Glass (container, flat, tableware, fibre)": "Glass", "Refractories (shaped and unshaped)": "Refractories"}
# a group's split into tiles: a bar of forms_figure.csv, or the material rows themselves
FORM_BAR = {"Steel": "Steel, hot-rolled detail (2014)", "Aluminium": "Aluminium semis and castings (2024)",
            "Copper": "Copper semis (2025)", "Glass": "Glass (2014)", "Paper and board": "Paper and board (2024)",
            "Wood-based panels": "Wood-based panels (2024)"}
# splits not in forms_figure.csv, Mt, each from the basis of its row in material_flows.csv
OWN_SPLIT = {"Synthetic fibres": {"Polyester": 77.7, "Polyamide (nylon)": 7.0, "Acrylic": 1.6},  # Textile Exchange 2025
             "Cast iron": {"Grey iron": 43.8, "Ductile iron": 24.8}}  # Soinski and Jakubus 2026, for 2021
SHORT = {"Polypropylene (PP)": "PP", "Polyethylene, low and linear low density": "PE-LD/LLD",
         "Polyvinyl chloride (PVC)": "PVC", "Polyethylene, high and medium density": "PE-HD/MD",
         "Polyethylene terephthalate (PET)": "PET", "Polyurethane (PUR)": "PUR", "Polystyrene and EPS (PS)": "PS",
         "Other thermosets": "Thermosets", "Other thermoplastics": "Other thermoplastics",
         "Recycled, bio-based and other plastics (not split by polymer)": "Recycled and bio-based",
         "Cotton lint": "Cotton", "Man-made cellulosic fibres (viscose, lyocell, acetate)": "Cellulosic",
         "Other plant fibres (jute, coir, flax, hemp, sisal...)": "Jute, flax, hemp...",
         "Manganese": "Mn", "Chromium": "Cr", "Nickel": "Ni"}


def tiles() -> pd.DataFrame:
    f = pd.read_csv(DATA / "material_flows_resolved.csv")
    e = f[~f.level1.eq("Construction minerals") & ~f.level2.isin(["Fired clay", "Ceramic tiles"])].copy()
    e["group"] = e.material.map(GROUP)
    e.loc[e.level2.eq("Plastics"), "group"] = "Plastics"
    alloy = e.level2.str.startswith("Alloying")
    e.loc[alloy, "group"] = "Alloying metals"
    e.loc[e.group.isna() & e.level1.eq("Metals"), "group"] = "Other metals"
    e.loc[e.group.isna() & e.level1.eq("Other materials"), "group"] = "Functional elements"
    forms = pd.read_csv(DATA / "forms_figure.csv")
    rows = []
    for (cls, grp), g in e.groupby(["level1", "group"]):
        total = g.mt.sum()
        if grp in FORM_BAR:
            b = forms[forms.bar.eq(FORM_BAR[grp]) & forms.share_pct.gt(0)]
            split = dict(zip(b.form, b.share_pct / b.share_pct.sum() * total))
            basis = f"forms_figure.csv: {FORM_BAR[grp]}"
        elif grp in OWN_SPLIT:
            split, basis = OWN_SPLIT[grp], "material_flows.csv basis of the row"
        elif grp in ("Plastics", "Natural and cellulosic fibres"):
            split, basis = {SHORT.get(m, m): v for m, v in zip(g.material, g.mt)}, "material rows"
        elif grp == "Alloying metals":
            big = g[g.material.isin(["Manganese", "Chromium", "Nickel"])]
            split = {SHORT[m]: v for m, v in zip(big.material, big.mt)}
            split["Mo, V, Nb, Co, W"] = total - big.mt.sum()
            basis = "material rows (primary production)"
        else:
            split, basis = {grp: total}, "material rows"
        rows += [dict(cls=cls, group=grp, tile=k, mt=v, basis=basis) for k, v in split.items()]
    t = pd.DataFrame(rows)
    t["group_mt"] = t.groupby("group").mt.transform("sum")
    t["share_of_total"] = t.mt / t.mt.sum()
    t = t.sort_values(["group_mt", "mt"], ascending=[False, False])
    t.to_csv(DATA / "engineered_map.csv", index=False)
    return t


def plot(t: pd.DataFrame) -> None:
    S.setup()
    W, H = 15.4, 8.0  # treemap size, inches: data units are inches, so tiles are measured directly
    fig = plt.figure(figsize=(16, 10.2))
    ax = fig.add_axes([0.6 / 16, 1.15 / 10.2, W / 16, H / 10.2])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)  # limits first: fit_text measures tiles in pixels
    ax.axis("off")
    total = t.mt.sum()
    fig.text(0.6 / 16, 0.975, "A map of engineered materials", fontsize=17, fontweight="bold", va="top")
    fig.text(0.6 / 16, 0.938, f"The {total / 1e3:.1f} Gt of metals, polymers, wood, paper, fibres, glass and "
             "refractories made in a year, without construction minerals, bricks or tiles.\nArea = tonnes. Tiles "
             "inside a material are its product forms or grades, where a world split exists.",
             fontsize=10.5, color=S.INK2, va="top")
    groups = t.groupby("group", sort=False).agg(cls=("cls", "first"), mt=("mt", "sum"))
    rects = squarify.squarify(squarify.normalize_sizes(groups.mt.tolist(), W, H), 0, 0, W, H)
    head = 0.27  # inches of header strip above a group's own tiles
    for r, (grp, gr) in zip(rects, groups.iterrows()):
        x, y, w, h = r["x"], r["y"], r["dx"], r["dy"]
        color = COLOR[gr.cls]
        ink = "#ffffff" if gr.cls in WHITE_INK else S.INK
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=color, ec="none"))
        sub = t[t.group.eq(grp)]
        name = "Functional elements (graphite, Zr, B, Li...)" if grp == "Functional elements" else grp
        if len(sub) > 1 and h > 3 * head and w > 1.3:
            mt = S.fmt_tonnes(gr.mt * 1e6)
            for cand in (f"{name}  {mt} · {gr.mt / total:.0%}", f"{name}  {mt}", name):
                if S.fit_text(ax, x + 0.07, y + 0.05, cand, "", w - 0.12, head - 0.04, sizes=(9.5, 8), shorten=False,
                              ha="left", va="top", fontweight="bold", color=ink) is not None:
                    break
            sr = squarify.squarify(squarify.normalize_sizes(sub.mt.tolist(), w, h - head), x, y + head, w, h - head)
            for s_, row in zip(sr, sub.itertuples()):
                ax.add_patch(plt.Rectangle((s_["x"], s_["y"]), s_["dx"], s_["dy"], fc=color, ec=S.SURFACE, lw=1))
                S.fit_text(ax, s_["x"] + 0.05, s_["y"] + 0.04, row.tile, S.fmt_tonnes(row.mt * 1e6),
                           s_["dx"] - 0.08, s_["dy"] - 0.06, sizes=(8, 6.5, 5.6), ha="left", va="top", color=ink)
        else:
            S.fit_text(ax, x + 0.05, y + 0.04, name, S.fmt_tonnes(gr.mt * 1e6), w - 0.08, h - 0.06,
                       sizes=(8.5, 6.5, 5.6), ha="left", va="top", color=ink, fontweight="bold")
        ax.add_patch(plt.Rectangle((x, y), w, h, fc="none", ec=S.SURFACE, lw=3))
    present = [c for c in CLASSES if c in set(groups.cls)]
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLOR[c]) for c in present]
    ax.legend(handles, present, loc="upper left", bbox_to_anchor=(0, -0.008), ncol=len(present), fontsize=9.5)
    fig.text(0.6 / 16, 0.012, "Totals: data/material_flows_resolved.csv, row by row (steel 2024 USGS; aluminium and "
             "copper include recycled metal; plastics Plastics Europe 2024; wood and paper FAOSTAT 2024; glass 2014). "
             "Forms, by data year: worldsteel 2014 hot-rolled detail,\nAL Circle 2024, ICSG 2025, Harder 2014 (glass), "
             "FAOSTAT (paper grades, panels), Textile Exchange 2024 (fibres), Soinski and Jakubus 2021 (cast iron). Unlabelled "
             "tiles and every number: data/engineered_map.csv.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "engineered_map.png")
    plt.close(fig)


if __name__ == "__main__":
    t = tiles()
    plot(t)
    g = t.groupby("group", sort=False).mt.sum()
    print(f"total {t.mt.sum():.0f} Mt")
    print((g / t.mt.sum()).round(3).to_string())
    print(t.nlargest(12, "mt")[["group", "tile", "mt", "share_of_total"]].round(3).to_string(index=False))
