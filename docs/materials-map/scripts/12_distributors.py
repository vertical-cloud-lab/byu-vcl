"""Angle: distributors. Who sells materials onward, and how much material goes through them.

Left : the five largest companies by revenue in each of nine distribution segments
       (small multiples; each panel has its own x scale, because a commodity trader's
       turnover is 100 times a plastics distributor's).
Right: the share of each material's output that is sold through distributors rather
       than mill- or producer-direct, from the few sources that publish one.

Inputs : data/distributors.csv, data/distribution_channels.csv (every row sourced and quoted)
Outputs: figures/distributors.png, figures/distribution_channels.png, data/distributors_top5.csv
"""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"

SEGMENT_TITLE = {
    "1": "Metals service centres, North America", "2": "Metals stockholders, Europe and elsewhere",
    "3": "Steel trading houses, Asia", "4": "Commodity traders ¹", "5": "Chemical distributors",
    "6": "Plastics distributors", "7": "Building-materials merchants", "8": "Industrial (MRO) supply",
    "9": "Lab and research materials"}
SHORT = {"Glencore (Marketing segment)": "Glencore, marketing", "Salzgitter AG (Trading business unit)":
         "Salzgitter, trading", "Aperam (Services & Solutions segment)": "Aperam, services",
         "Inabata & Co. (Plastics segment)": "Inabata, plastics", "Mitsui & Co. Plastics": "Mitsui Plastics",
         "Gunvor Group (now trading as Centalion)": "Gunvor", "Klöckner & Co SE (group)": "Klöckner & Co",
         "Nagase & Co., Ltd.": "Nagase", "Xiamen Xiangyu Co. (厦门象屿)": "Xiamen Xiangyu",
         "Xiamen ITG Group Corp. (厦门国贸)": "Xiamen ITG", "Lowe's Companies": "Lowe's",
         "Sinochem Petrochemical Distribution": "Sinochem Petrochemical"}


def short(name: str, year: str) -> str:
    n = SHORT.get(name)
    if n is None:
        n = re.split(r" \(|: ", name)[0]
        n = re.sub(r",? (Inc\.|SE|N\.V\.|plc|Ltd\.|Co\., Ltd\.|Holding Corporation|Corporation|Group|AG)$", "", n)
        n = {"Thermo Fisher Scientific": "Thermo Fisher, research channel",
             "Merck KGaA Life Science": "Merck, lab solutions", "The Home Depot": "Home Depot"}.get(n, n)
    m = re.search(r"(20\d\d)", str(year))
    if m and int(m.group(1)) < 2024:
        n += f" ({m.group(1)})"
    return n


def top5() -> pd.DataFrame:
    d = pd.read_csv(DATA / "distributors.csv")
    d["seg"] = d.segment.str.split(" ").str[0]
    d = d[d.revenue_usd_billion.notna()].sort_values(["seg", "revenue_usd_billion"], ascending=[True, False])
    t = d.groupby("seg").head(5).copy()
    t["label"] = [short(c, y) for c, y in zip(t.company, t.year)]
    cols = ["seg", "segment", "company", "label", "hq_country", "year", "revenue_usd_billion", "source_url"]
    t[cols].to_csv(DATA / "distributors_top5.csv", index=False)
    return t


def plot_top(t: pd.DataFrame) -> None:
    S.setup()
    fig, axes = plt.subplots(3, 3, figsize=(15, 10.5))
    fig.subplots_adjust(left=0.13, right=0.97, top=0.885, bottom=0.075, hspace=0.55, wspace=0.95)
    fig.text(0.015, 0.975, "The largest companies that distribute materials", fontsize=17, fontweight="bold", va="top")
    fig.text(0.015, 0.94, "Revenue, US$ billion, latest year (2024–2026 unless marked). Each panel has its own scale.",
             fontsize=10.5, color=S.INK2, va="top")
    for ax, (seg, g) in zip(axes.flat, t.groupby("seg")):
        g = g.head(5)
        y = range(len(g))
        ax.barh(list(y), g.revenue_usd_billion, height=0.62, color=S.SLOTS[0])
        hi = g.revenue_usd_billion.max()
        for yi, v in zip(y, g.revenue_usd_billion):
            ax.text(v + hi * 0.03, yi, f"{v:,.1f}" if v >= 1 else f"{v:.2f}", va="center", fontsize=8, color=S.INK2)
        ax.set_yticks(list(y), g.label, fontsize=8.5)
        ax.invert_yaxis()
        ax.set_xlim(0, hi * 1.25)
        ax.set_title(f"{seg}. {SEGMENT_TITLE[seg]}", fontsize=10.5, loc="left")
        S.tidy_axes(ax, "x")
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=8)
    fig.text(0.015, 0.012, "¹ Turnover of commodity traders is mostly oil, gas and coal, passed through at thin margins; "
             "it is not comparable with a distributor's sales. Revenue of a segment or channel where the source gives one "
             "(Glencore marketing, Thermo Fisher's research and safety\nchannel). Company filings and results releases, "
             "ICIS Top 100 Chemical Distributors 2026, Metal Center News; converted at IRS yearly average rates. "
             "Sources per row: data/distributors.csv.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "distributors.png")
    plt.close(fig)


def plot_channels() -> pd.DataFrame:
    c = pd.read_csv(DATA / "distribution_channels.csv")
    c = c[c.share_via_distributors_pct.notna()].copy()
    txt = c.share_via_distributors_pct.astype(str)
    c["low"] = txt.str.extract(r"(\d+\.?\d*)")[0].astype(float)
    c["high"] = txt.str.extract(r"-(\d+\.?\d*)")[0].astype(float).fillna(c.low)
    c["bound"] = txt.str.startswith(">")
    year = c.year.astype(str).str.extract(r"(20\d\d)")[0]
    names = {"steel (ordinary/carbon steel products)": "Steel, ordinary, Japan",
             "steel (carbon)": "Carbon steel, US (lower bound)", "steel (specialty, incl. stainless and alloy)":
             "Specialty steel, US (lower bound)",
             "steel (distribution product portfolio: flat, long, quarto plate, tubes)": "Steel, stocked products, EU",
             "steel (all products)": "Steel, all products, EU (industry claim)", "chemicals (all)": "Chemicals, world",
             "specialty chemicals": "Specialty chemicals, world",
             "plastics resin (polyethylene HDPE, LDPE, LLDPE and polypropylene)": "PE and PP resin, US and Canada",
             "aluminium (wrought mill products: sheet, plate, foil, extrusions, wire, tube)": "Wrought aluminium, US",
             "steel (all steel mill products)": "Steel mill shipments, US"}
    c["label"] = [f"{names.get(m, m)}, {y}" for m, y in zip(c.material, year)]
    c = c.sort_values("high", ascending=True)
    S.setup()
    fig, ax = plt.subplots(figsize=(11, 6.2))
    fig.subplots_adjust(left=0.33, right=0.95, top=0.82, bottom=0.17)
    fig.text(0.015, 0.965, "How much material is sold through distributors", fontsize=17, fontweight="bold", va="top")
    fig.text(0.015, 0.905, "Share of output (by mass, or by sales for chemicals) bought by distributors and service "
             "centres rather than direct from the mill or producer.", fontsize=10, color=S.INK2, va="top")
    y = range(len(c))
    ax.barh(list(y), c.low, height=0.6, color=S.SLOTS[0])
    for yi, r in zip(y, c.itertuples()):
        if r.high > r.low:
            ax.barh(yi, r.high - r.low, left=r.low, height=0.6, color=S.BLUE_RAMP[3])
        ax.text(r.high + 1.0, yi, (">" if r.bound else "") + (f"{r.low:g}–{r.high:g}%" if r.high > r.low
                                                              else f"{r.low:g}%"), va="center", fontsize=8.5,
                color=S.INK2)
    ax.set_yticks(list(y), c.label, fontsize=9)
    ax.set_xlim(0, 70)
    ax.set_xticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    S.tidy_axes(ax, "x")
    ax.tick_params(axis="y", length=0)
    fig.text(0.015, 0.015, "Lighter segment: range given by the source. Sources: EUROMETAL (EU, 2023 and 2025), JISF "
             "(Japan), AISI via USGS (US steel), MSCI letter (US, 2017), USITC (aluminium), ACC via Plastics News\n"
             "(resin), BCG (chemicals, low confidence). Definitions differ; see data/distribution_channels.csv.",
             fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "distribution_channels.png")
    plt.close(fig)
    return c


if __name__ == "__main__":
    t = top5()
    plot_top(t)
    c = plot_channels()
    print(t[["seg", "label", "revenue_usd_billion"]].to_string(index=False))
    print(c[["label", "low", "high", "bound"]].to_string(index=False))
