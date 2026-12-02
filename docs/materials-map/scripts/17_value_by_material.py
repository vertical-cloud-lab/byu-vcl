"""Mass against value: what each material made in a year is worth.

Each material's yearly tonnage (data/material_flows_resolved.csv) times a 2024 price per
tonne at first sale (data/material_prices.csv, one sourced row per price, with a low and
a high). A price is matched to a material row by name first, then to its figure group.
Elements with no row of their own (precious, minor and functional elements) take the
per-element prices of section 1c (data/element_value.csv); thulium has none. Prices of
local products (concrete, aggregates, asphalt, bricks) vary several-fold between
countries and are EU or US prices here, so the value view is a rough one: see the low
and high columns.

Inputs : data/material_flows_resolved.csv, data/material_prices.csv, data/element_value.csv
Outputs: figures/value_by_material.png, data/value_by_material.csv
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
PRECIOUS = ["Gold", "Silver", "Platinum", "Palladium", "Rhodium", "Ruthenium", "Iridium"]


def group_of(r) -> str | None:
    """The row of the figure that a material row of the flow belongs to."""
    m, l2 = r.material, r.level2
    named = {"concrete": "Concrete", "aggregates": "Aggregates, unbound", "asphalt": "Asphalt",
             "gypsum": "Plasterboard", "brick": "Fired clay bricks", "ceramic_tile": "Ceramic tiles",
             "glass": "Glass", "refractory": "Refractories"}
    if r.recipe in named:
        return named[r.recipe]
    for prefix, g in [("Steel", "Steel"), ("Cast iron", "Cast iron"), ("Aluminium", "Aluminium"),
                      ("Copper", "Copper")]:
        if m.startswith(prefix):
            return g
    if m in ("Zinc", "Lead"):
        return "Zinc and lead"
    if str(l2).startswith("Alloying"):
        return "Alloying metals (Mn, Cr, Ni, Mo...)"
    if m in PRECIOUS:
        return "Precious metals"
    if r.level1 == "Metals":
        return "Other metals"
    if r.level1 == "Other materials":
        return "Functional elements"
    if l2 == "Plastics":
        return "Plastics"
    return {"Synthetic fibres": "Synthetic fibres", "Natural fibres": "Natural and cellulosic fibres"}.get(
        l2, {"Natural rubber": "Natural rubber", "Paper and paperboard": "Paper and board", "Sawnwood": "Sawnwood",
             "Wood-based panels": "Wood-based panels"}.get(m))


def table() -> pd.DataFrame:
    f = pd.read_csv(DATA / "material_flows_resolved.csv")
    f["group"] = [group_of(r) for r in f.itertuples()]
    assert f.group.notna().all(), f[f.group.isna()].material.tolist()
    p = pd.read_csv(DATA / "material_prices.csv")  # price_key, usd_per_t_central, _low, _high, ...
    ev = pd.read_csv(DATA / "element_value.csv").set_index("symbol")
    rows = []
    for r in f.itertuples():
        hit = p[p.price_key.eq(r.material)]
        if len(hit) == 0:
            hit = p[p.price_key.eq(r.group)]
        if len(hit):
            h = hit.iloc[0]
            c, lo, hi = h.usd_per_t_central, h.usd_per_t_low, h.usd_per_t_high
            basis = f"{h.price_key}: {h.basis} ({h.region}, {h.year})"
        elif r.recipe in ev.index and pd.notna(ev.loc[r.recipe, "usd_per_kg_element"]):
            c = lo = hi = 1000 * ev.loc[r.recipe, "usd_per_kg_element"]
            basis = f"element price, section 1c: {ev.loc[r.recipe, 'price_basis']}"
        else:
            c = lo = hi = np.nan
            basis = "no price"
        rows.append(dict(group=r.group, cls=r.level1, material=r.material, mt=r.mt, usd_per_t=c,
                         usd_per_t_low=lo, usd_per_t_high=hi, price_basis=basis))
    t = pd.DataFrame(rows)
    for k, col in [("", "usd_per_t"), ("_low", "usd_per_t_low"), ("_high", "usd_per_t_high")]:
        t[f"value_usd_bn{k}"] = t.mt * 1e6 * t[col] / 1e9
    t.to_csv(DATA / "value_by_material.csv", index=False)
    return t


def plot(t: pd.DataFrame) -> None:
    g = t.groupby("group").agg(mt=("mt", "sum"), v=("value_usd_bn", "sum"), lo=("value_usd_bn_low", "sum"),
                               hi=("value_usd_bn_high", "sum"))
    g["mass_share"] = g.mt / g.mt.sum()
    g["value_share"] = g.v / g.v.sum()
    g = g.sort_values("v", ascending=False)
    S.setup()
    h = 0.34 * len(g) + 2.2
    fig, ax = plt.subplots(figsize=(13, h))
    fig.subplots_adjust(left=0.22, right=0.97, top=1 - 1.45 / h, bottom=1.0 / h)
    fig.text(0.015, 1 - 0.2 / h, TITLE, fontsize=17, fontweight="bold", va="top")
    c = t.groupby("cls")[["mt", "value_usd_bn"]].sum()
    c = c / c.sum()
    cls_txt = "; ".join(f"{k.lower() if k != 'Bio-based' else 'wood, paper and fibres'} {S.fmt_share(c.loc[k, 'mt'])} "
                        f"and {S.fmt_share(c.loc[k, 'value_usd_bn'])}" for k in ["Metals", "Polymers", "Bio-based"])
    fig.text(0.015, 1 - 0.62 / h, f"Materials made in a year: share of the mass ({g.mt.sum() / 1e3:.0f} Gt) against "
             f"share of the value (about \\${g.v.sum() / 1e3:.1f} trillion at 2024 prices, "
             f"\\${g.lo.sum() / 1e3:.1f}–{g.hi.sum() / 1e3:.1f} trillion on low and high prices).\nConstruction "
             f"minerals are {S.fmt_share(c.loc['Construction minerals', 'mt'])} of the mass and "
             f"{S.fmt_share(c.loc['Construction minerals', 'value_usd_bn'])} of the value; {cls_txt}.", fontsize=10.5,
             color=S.INK2, va="top", linespacing=1.4)
    y = np.arange(len(g))
    for k, (col, lab, color) in enumerate([("mass_share", "Share of mass", S.SLOTS[0]),
                                           ("value_share", "Share of value", S.SLOTS[1])]):
        yy = y - 0.19 + 0.38 * k
        ax.barh(yy, g[col], height=0.36, color=color, label=lab)
        for yi, vi, mt, usd in zip(yy, g[col], g.mt, g.v):
            amount = S.fmt_tonnes(mt * 1e6) if col == "mass_share" else f"\\${usd:,.0f}bn"
            ax.text(vi + 0.005, yi, f"{S.fmt_share(vi)} · {amount}", va="center", fontsize=7.8, color=S.INK2)
    ax.set_yticks(y, g.index, fontsize=9.5)
    ax.set_ylim(len(g) - 0.45, -0.55)
    ax.set_xlim(0, 0.7)
    ax.set_xticks([0, 0.2, 0.4, 0.6], ["0%", "20%", "40%", "60%"])
    S.tidy_axes(ax, "x")
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower right", fontsize=9.5, frameon=False)
    fig.text(0.015, 0.012, FOOTNOTE, fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "value_by_material.png")
    plt.close(fig)


TITLE = "By value, metals overtake rock"
FOOTNOTE = ("Tonnage: data/material_flows_resolved.csv. Prices (data/material_prices.csv, each row sourced, with a low and a "
            "high): World Bank Pink Sheet (LME metals, rubber, cotton), UN Comtrade export unit values, China NBS market\n"
            "prices, Eurostat PRODCOM, FAOSTAT and USGS. Concrete, asphalt and bricks take EU prices: most are made in Asia, "
            "where they are probably cheaper. Steel, float glass and polyester take the mean of China's\nhome price and the "
            "world export price; manganese and chromium are priced as ferroalloys. Precious, minor and functional elements "
            "take section 1c's element prices. Numbers: data/value_by_material.csv.")

if __name__ == "__main__":
    t = table()
    plot(t)
    pd.set_option("display.width", 200)
    g = t.groupby("group")[["mt", "value_usd_bn", "value_usd_bn_low", "value_usd_bn_high"]].sum()
    g["mass_share"] = g.mt / g.mt.sum()
    g["value_share"] = g.value_usd_bn / g.value_usd_bn.sum()
    print(g.sort_values("value_usd_bn", ascending=False).round(3).to_string())
    print("no price:", t[t.usd_per_t.isna()].material.tolist())
