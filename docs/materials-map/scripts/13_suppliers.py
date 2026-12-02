"""Angle: suppliers. Which companies make the world's materials, and how concentrated each is.

For each material: the largest producer's share of world output (dark bar), and where one
source ranks at least five companies on one basis, the five largest together (light bar).
Shares of lists built from company filings are not added up, because their bases differ
(100% vs equity share, capacity vs output), and joint ventures can be counted twice.

Second figure: for the materials that also have a USGS country table, the largest
producing country's share against the largest company's share.

Input : data/suppliers.csv (one row per company per list, each sourced and quoted),
        data/usgs_concentration.csv (top country per USGS production series)
Output: figures/suppliers.png, data/suppliers_concentration.csv,
        figures/country_vs_company.png, data/country_vs_company.csv
"""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"

# Left out of the figure: the largest producer has no comparable share in the data, so the
# largest share shown would belong to a smaller company (see the README).
SKIP = {"paper and board": "Nine Dragons, the largest, reports sales (about 5% of world output), not production",
        "rare earths": "China Northern holds 70% of China's mining quota; only MP Materials has a world share",
        "niobium": "CBMM, the largest by far, reports gross product weight only, not niobium content",
        "nickel (Class 1)": "shown as all primary nickel instead"}
LABEL = {"crude steel": "Crude steel", "iron ore": "Iron ore", "primary aluminium": "Primary aluminium",
         "copper (mine)": "Copper, mined", "copper (refined)": "Copper, refined", "zinc (mine)": "Zinc, mined",
         "aggregates": "Aggregates ¹", "plastics (all polymers)": "Plastics, all polymers", "PET resin": "PET resin",
         "PVC": "PVC resin", "gypsum wallboard": "Gypsum wallboard", "carbon fibre": "Carbon fibre",
         "titanium dioxide pigment": "Titanium dioxide pigment", "titanium sponge": "Titanium sponge",
         "cement": "Cement", "carbon black": "Carbon black", "sawn softwood lumber": "Softwood lumber",
         "ceramic tiles": "Ceramic tiles", "silver (mine)": "Silver, mined"}


# material in suppliers.csv -> (USGS commodity, series) at the same stage of production
USGS_SERIES = {"cobalt": ("Cobalt", "Mine production"), "palladium": ("Palladium", "Mine production: palladium"),
               "platinum": ("Platinum", "Mine production: platinum"), "lithium": ("Lithium", "Mine production"),
               "cement": ("Cement", "Cement production"), "iron ore": ("Iron Ore", "Mine production: usable ore"),
               "titanium sponge": ("Titanium Sponge Metal", "Titanium sponge metal production"),
               "primary aluminium": ("Aluminum", "Smelter production"), "copper (mine)": ("Copper", "Mine production"),
               "copper (refined)": ("Copper", "Refinery production"), "zinc (mine)": ("Zinc", "Mine production"),
               "crude steel": ("Iron And Steel", "Raw steel"), "silver (mine)": ("Silver", "Mine production"),
               "gold": ("Gold", "Mine production")}
COUNTRY = {"Congo (Kinshasa)": "DR Congo", "United States": "US"}

NAME = {"Aluminum Corporation of China (Chalco)": "Chalco",
        "Shin-Etsu Chemical (Shintech, US subsidiary only)": "Shin-Etsu (Shintech, US only)",
        "LB Group (Lomon Billions)": "LB Group"}


def company(name: str) -> str:
    if name in NAME:
        return NAME[name]
    n = re.split(r" \(|, | /", str(name))[0]
    return re.sub(r" (Inc\.|Ltd\.|Limited|plc|S\.A\.|SA|AG|Corporation|Corp\.|Co\.|Group|Holdings)$", "", n)


def concentration() -> pd.DataFrame:
    s = pd.read_csv(DATA / "suppliers.csv")
    # rows that add two companies together are not one producer
    s = s[s.share_of_world_pct.notna() & ~s.material.isin(SKIP) & ~s.company.str.contains(r" \+ ")].copy()
    s["yr"] = s.year.astype(str).str.extract(r"(20\d\d)")[0].astype(float)
    rows = []
    for mat, g in s.groupby("material"):
        size = g.groupby("basis").company.size()
        best = g.groupby("basis").share_of_world_pct.max()
        basis = sorted(size.index, key=lambda b: (size[b], best[b]))[-1]
        lst = g[g.basis.eq(basis)].sort_values("share_of_world_pct", ascending=False)
        recent = g[g.yr.ge(2023)] if g.yr.ge(2023).any() else g
        cand = pd.concat([lst.head(1), recent.sort_values("share_of_world_pct", ascending=False).head(1)])
        top = cand.sort_values("share_of_world_pct", ascending=False).iloc[0]
        top5 = lst.share_of_world_pct.head(5).sum() if len(lst) >= 5 else np.nan
        label = LABEL.get(mat, mat[0].upper() + mat[1:]) + (" ²" if "capacity" in top.basis.lower() else "")
        rows.append(dict(material=mat, label=label, top1_company=top.company,
                         top1_hq=top.hq_country, top1_share_pct=top.share_of_world_pct, top1_year=top.year,
                         top1_basis=top.basis, top5_share_pct=top5, top5_basis=basis if len(lst) >= 5 else "",
                         top5_year=lst.year.iloc[0] if len(lst) >= 5 else "", top1_source=top.source_url))
    t = pd.DataFrame(rows).sort_values("top1_share_pct", ascending=False)
    t.to_csv(DATA / "suppliers_concentration.csv", index=False)
    return t


def plot(t: pd.DataFrame) -> None:
    S.setup()
    t = t.sort_values("top1_share_pct", ascending=True)
    h = 0.34 * len(t) + 2.4
    fig, ax = plt.subplots(figsize=(13, h))
    fig.subplots_adjust(left=0.22, right=0.97, top=1 - 1.25 / h, bottom=0.95 / h)
    fig.text(0.015, 1 - 0.2 / h, "How much of each material its largest producer makes", fontsize=17,
             fontweight="bold", va="top")
    fig.text(0.015, 1 - 0.62 / h, "Share of world output, latest year (mostly 2024). Light bar: the five largest "
             "together, where one source ranks five on one basis.", fontsize=10.5, color=S.INK2, va="top")
    y = np.arange(len(t))
    ax.barh(y, t.top5_share_pct.fillna(0), height=0.62, color=S.BLUE_RAMP[2], label="Five largest together")
    ax.barh(y, t.top1_share_pct, height=0.62, color=S.SLOTS[0], label="Largest producer")
    for yi, r in zip(y, t.itertuples()):
        end = max(r.top1_share_pct, 0 if np.isnan(r.top5_share_pct) else r.top5_share_pct)
        five = "" if np.isnan(r.top5_share_pct) else f"; five largest {r.top5_share_pct:.0f}%"
        ax.text(end + 0.8, yi, f"{company(r.top1_company)} {r.top1_share_pct:.1f}%{five}", va="center",
                fontsize=8.2, color=S.INK2)
    ax.set_yticks(y, t.label, fontsize=9.5)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    S.tidy_axes(ax, "x")
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower right", fontsize=9.5)
    fig.text(0.015, 0.012, "¹ Only the four SEC filers (CRH, Vulcan, Martin Marietta, Cemex); Heidelberg Materials, Holcim "
             "and Asian producers are missing.  ² Share of capacity, not output.\nCompanies are counted as each source "
             "counts them (100% of subsidiaries or equity share; see the basis column). Sources: worldsteel, Global "
             "Cement, USGS, WNA, Nornickel, Benchmark, S&P,\nSilver Institute, Johnson Matthey, company filings. Every "
             "row: data/suppliers.csv; the numbers plotted: data/suppliers_concentration.csv.",
             fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "suppliers.png")
    plt.close(fig)


def country_vs_company(t: pd.DataFrame) -> pd.DataFrame:
    u = pd.read_csv(DATA / "usgs_concentration.csv")
    u = u[u.year.eq(2024)].set_index(["commodity", "series"])
    rows = []
    for r in t[t.material.isin(USGS_SERIES)].itertuples():
        c = u.loc[USGS_SERIES[r.material]]
        rows.append(dict(material=r.material, label=r.label, top_country=COUNTRY.get(c.top1_country, c.top1_country),
                         country_share_pct=round(100 * c.top1_share, 1), country_year=2024,
                         country_series=" / ".join(USGS_SERIES[r.material]), top_company=company(r.top1_company),
                         company_hq=r.top1_hq, company_share_pct=r.top1_share_pct, company_year=r.top1_year,
                         company_basis=r.top1_basis))
    c = pd.DataFrame(rows).sort_values("country_share_pct", ascending=False)
    c.to_csv(DATA / "country_vs_company.csv", index=False)
    return c


def plot_country_company(c: pd.DataFrame) -> None:
    S.setup()
    c = c.sort_values("country_share_pct", ascending=True)
    h = 0.42 * len(c) + 2.6
    fig, ax = plt.subplots(figsize=(13, h))
    fig.subplots_adjust(left=0.17, right=0.97, top=1 - 1.55 / h, bottom=0.85 / h)
    fig.text(0.015, 1 - 0.2 / h, "Countries dominate supply far more than companies do", fontsize=17,
             fontweight="bold", va="top")
    fig.text(0.015, 1 - 0.62 / h, "Share of world output held by the largest producing country and by the largest "
             "single company, mostly 2024.", fontsize=10.5, color=S.INK2, va="top")
    y = np.arange(len(c))
    ax.hlines(y, c.company_share_pct, c.country_share_pct, color=S.GRID, linewidth=2.5, zorder=1)
    ax.scatter(c.company_share_pct, y, s=70, color=S.SLOTS[1], edgecolor=S.SURFACE, linewidth=1.5, zorder=3,
               label="Largest company")
    ax.scatter(c.country_share_pct, y, s=70, color=S.SLOTS[0], edgecolor=S.SURFACE, linewidth=1.5, zorder=3,
               label="Largest producing country")
    for yi, r in zip(y, c.itertuples()):
        x = max(r.country_share_pct, r.company_share_pct)
        cs = f"{r.company_share_pct:.1f}" if r.company_share_pct < 20 else f"{r.company_share_pct:.0f}"
        ax.text(x + 1.6, yi, f"{r.top_country} {r.country_share_pct:.0f}%  ·  {r.top_company} "
                f"{cs}%", va="center", fontsize=8.5, color=S.INK2)
    ax.set_yticks(y, c.label, fontsize=9.5)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, len(c) - 0.4)
    ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    S.tidy_axes(ax, "x")
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.2, 1 + 0.75 / (h - 2.4)), ncol=2, fontsize=9.5)
    fig.text(0.015, 0.012, "Countries: USGS Mineral Commodity Summaries 2026 data release, 2024. Companies: as in the "
             "previous figure (data/suppliers.csv). ² Company share of capacity, not output.\nA company's share can "
             "span several countries (Glencore, Freeport). Numbers: data/country_vs_company.csv.",
             fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "country_vs_company.png")
    plt.close(fig)


if __name__ == "__main__":
    t = concentration()
    plot(t)
    cc = country_vs_company(t)
    plot_country_company(cc)
    print(cc[["label", "top_country", "country_share_pct", "top_company", "company_share_pct"]].to_string(index=False))
    pd.set_option("display.width", 200)
    print(t[["label", "top1_company", "top1_share_pct", "top1_year", "top5_share_pct"]].to_string(index=False))
