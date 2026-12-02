"""Angle: mined and raw materials. How much of what is made comes from recycled material.

For each material with a world figure, the share of a year's output made from scrap or
recovered material. Every number is read from rows already in data/production.csv and
data/forms.csv, each of which carries its source and a quote. Steel has no world scrap
statistic, so its share is a lower bound from a mass balance: crude steel minus all the
pig iron and direct reduced iron made (worldsteel). The tonnage-weighted total for the
engineered materials (everything but construction minerals, bricks and tiles) applies
these shares to the masses in data/material_flows_resolved.csv and counts every material
without a world figure as none recycled, so it is a lower bound too.

Inputs : data/production.csv, data/forms.csv, data/material_flows_resolved.csv
Outputs: data/recycled_content.csv, figures/recycled_content.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Rectangle

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
P = pd.read_csv(DATA / "production.csv", dtype=str)
F = pd.read_csv(DATA / "forms.csv", dtype=str)
CLASS_COLOR = dict(zip(["Construction minerals", "Metals", "Bio-based", "Polymers", "Ceramics and glass"], S.SLOTS[:5]))
CLASS_LABEL = {"Bio-based": "Wood, paper, fibres", "Ceramics and glass": "Glass"}
TOTAL_COLOR = S.INK2


def prow(material: str, year: str, value_mt: float | None = None, region: str = "World") -> pd.Series:
    r = P[P.material.eq(material) & P.year.eq(year) & P.region.eq(region)]
    if value_mt is not None:
        r = r[np.isclose(r.value_Mt.astype(float), value_mt)]
    assert len(r), (material, year)
    return r.iloc[0]


def frow(material: str, category: str, year: str) -> pd.Series:
    r = F[F.material.eq(material) & F.category.eq(category) & F.year.eq(year)]
    assert len(r) == 1, (material, category)
    return r.iloc[0]


def mt(r: pd.Series) -> float:
    return float(r.value_Mt)


def table() -> pd.DataFrame:
    rows = []

    def add(label, cls, rec, tot, share, year, region, measure, src, flows=None, note=""):
        rows.append(dict(material=label, cls=cls, recycled_mt=rec, total_mt=tot, share=share, year=year, region=region,
                         measure=measure, flows_rows=flows or "", note=note,
                         source_url=" | ".join(dict.fromkeys(s.source_url for s in src)),
                         source_quote=" | ".join(s.source_quote for s in src)))

    rp, fp = prow("Recovered paper (consumption)", "2024"), prow("Total fibre furnish (pulp for paper plus recovered paper)", "2024", 431)
    add("Paper and paperboard", "Bio-based", mt(rp), mt(fp), mt(rp) / mt(fp), "2024", "World",
        "recovered paper as a share of all fibre used to make paper (pulp plus recovered paper)", [rp, fp],
        "Paper and paperboard")
    ra, ta = prow("Recycled (secondary) aluminium", "2025"), prow("Aluminium, total production (primary + recycled)", "2025")
    add("Aluminium", "Metals", mt(ra), mt(ta), mt(ra) / mt(ta), "2025", "World",
        "aluminium recycled from new and old scrap, as a share of primary plus recycled production", [ra, ta],
        "Aluminium (primary); Aluminium (recycled)")
    cs, cr, cu = (prow("Refined copper, secondary (from scrap)", "2025"), prow("Refined copper (primary + secondary)", "2025"),
                  prow("Copper, total usage (refined + direct-melt scrap)", "2025"))
    rec = mt(cs) + mt(cu) - mt(cr)
    add("Copper", "Metals", rec, mt(cu), rec / mt(cu), "2025", "World",
        "refined copper made from scrap plus scrap melted directly by fabricators (total usage minus refined copper), "
        "as a share of total copper usage", [cs, cr, cu], "Copper (refined); Copper (scrap melted directly by fabricators)")
    st, pi, dri = prow("Crude steel", "2025"), prow("Pig iron", "2025"), prow("Direct reduced iron (DRI)", "2025")
    eaf = frow("Steel", "Electric arc furnace", "2025")
    rec = mt(st) - mt(pi) - mt(dri)
    add("Steel", "Metals", rec, mt(st), rec / mt(st), "2025", "World",
        "LOWER BOUND by mass balance: crude steel minus all the pig iron and direct reduced iron made. Steelmaking loses "
        "more metal to slag and dust than the alloying elements add (about 38 Mt), and some pig iron goes to foundries, "
        "so scrap use is higher", [st, pi, dri], "Steel (raw steel)",
        f"{float(eaf.share_pct):.1f}% of crude steel is made in electric arc furnaces, which run mostly on scrap "
        f"(source: {eaf.source_url}; quote: {eaf.source_quote})")
    gl = prow("Glass recycled (cullet)", "2014")
    add("Glass", "Ceramics and glass", mt(gl), mt(gl) / 0.21, 0.21, "2014", "World",
        "cullet recycled per year as a share of glass produced (the source's own share; the total is implied by it)",
        [gl], "Glass (container, flat, tableware, fibre)")
    zn = frow("Zinc", "Secondary (recycled) share of refined zinc production", "2023")
    add("Zinc", "Metals", np.nan, np.nan, float(zn.share_pct) / 100, "2023", "World",
        "refined zinc produced from secondary material (scrap, EAF dust, galvanizing residues)", [zn], "Zinc")
    pr, pt = prow("Polyester fibre, recycled (mostly from PET bottles)", "2024"), prow("Polyester fibre (PET), all", "2024")
    add("Polyester fibre", "Polymers", mt(pr), mt(pt), mt(pr) / mt(pt), "2024", "World",
        "recycled polyester as a share of all polyester fibre (not in the total, in case its recycled PET is also in "
        "plastics' recyclate)", [pr, pt])
    pm, pc = prow("Plastics, mechanically recycled (post-consumer)", "2024"), prow("Plastics, chemically recycled (post-consumer)", "2024")
    pa = prow("Plastics (all polymers, Plastics Europe scope)", "2024", 430.9)
    rec = mt(pm) + mt(pc)
    add("Plastics", "Polymers", rec, mt(pa), rec / mt(pa), "2024", "World",
        "post-consumer recyclate, mechanical plus chemical, as a share of plastics production", [pm, pc, pa], "Plastics (all)")
    ag = prow("Aggregates - production, EU-27+UK+EFTA", "2024", region="EU-27+UK+EFTA")
    rec = float(ag.source_quote.split()[-2].replace(",", ""))  # the Recycled column, before the total
    add("Aggregates", "Construction minerals", rec, mt(ag), rec / mt(ag), "2024", "EU-27, UK and EFTA",
        "recycled aggregates as a share of all aggregates produced (manufactured aggregates, 55 Mt, not counted)", [ag])
    return pd.DataFrame(rows)


def tally(t: pd.DataFrame) -> tuple[float, float, float, float]:
    """Recycled feedstock in the engineered materials, Mt, at the lower-bound and the electric-furnace steel share."""
    f = pd.read_csv(DATA / "material_flows_resolved.csv")
    eng = f[~f.level1.eq("Construction minerals") & ~f.level2.isin(["Fired clay", "Ceramic tiles"])]
    mass = {r.material: r.mt for r in eng.itertuples()}
    mass["Plastics (all)"] = eng[eng.level2.eq("Plastics")].mt.sum()
    low = 0.0
    for r in t[t.flows_rows.ne("")].itertuples():
        low += r.share * sum(mass[k] for k in r.flows_rows.split("; "))
    s = t.set_index("material").loc["Steel"]
    eaf = float(s.note.split("%")[0]) / 100
    high = low + (eaf - s.share) * mass["Steel (raw steel)"]
    return low, high, eng.mt.sum(), eaf


def main() -> None:
    S.setup()
    t = table()
    low, high, eng_mt, eaf = tally(t)
    gro = prow("Global material flows 2019: extraction, recycling, total input", "2019")
    gro_rec, gro_tot = 9.5, 105.7  # Gt, GRO 2024 p. 25 (in the row's scope and notes)
    assert "recycling 9.5 Gt" in gro.scope_definition and "105.7" in gro.source_quote
    t.to_csv(DATA / "recycled_content.csv", index=False)
    print(f"engineered: {low:.0f}-{high:.0f} Mt of {eng_mt:.0f} Mt = {low / eng_mt:.1%}-{high / eng_mt:.1%}")

    t = t.sort_values("share", ascending=True).reset_index(drop=True)
    tops = [("All materials the economy uses, 2019 ²", gro_rec / gro_tot, f"{gro_rec:.1f} of {gro_tot:.1f} Gt"),
            ("Engineered materials, at least ¹", low / eng_mt, f"{low / 1e3:.1f} of {eng_mt / 1e3:.1f} Gt")]
    n = len(t)
    fig, ax = plt.subplots(figsize=(13, 7.6))
    fig.subplots_adjust(left=0.24, right=0.97, top=0.80, bottom=0.17)
    fig.text(0.015, 0.965, "At least a fifth of engineered material is made from scrap or recovered material",
             fontsize=17, fontweight="bold", va="top")
    fig.text(0.015, 0.905, "Share of a year's output made from recycled feedstock, for each material with a figure "
             "(latest year; world unless marked). Across all the material the\neconomy uses, fuels, food and feed "
             f"included, the share is {gro_rec / gro_tot:.0%}.", fontsize=10.5, color=S.INK2, va="top")
    ax.set_xlim(0, 0.80)
    ax.set_ylim(-0.7, n + 2.4)
    for i, r in t.iterrows():
        col = CLASS_COLOR[r.cls]
        if r.material == "Steel":  # the electric-arc-furnace share, as an outline behind the lower bound
            ax.add_patch(Rectangle((0, i - 0.31), eaf, 0.62, fill=False, ec=col, lw=1.5, ls=(0, (3, 2)), zorder=2))
        ax.barh(i, r.share, height=0.62, color=col, zorder=3)
        amt = (f" · {r.recycled_mt:,.0f} of {r.total_mt:,.0f} Mt" if np.isfinite(r.total_mt) and r.material != "Glass"
               else f" · {r.recycled_mt:,.0f} Mt" if np.isfinite(r.recycled_mt) else "")
        txt = f"{r.share:.0%}{amt}"
        x = r.share
        if r.material == "Steel":
            txt = f"at least {r.share:.0%}{amt}; {eaf:.0%} is made in electric arc furnaces ³"
            x = eaf
        ax.text(x + 0.008, i, txt, va="center_baseline", fontsize=9.5, color=S.INK, zorder=4)
    for j, (lab, share, amt) in enumerate(tops):
        y = n + 0.7 + j
        ax.barh(y, share, height=0.62, color=TOTAL_COLOR, zorder=3)
        ax.text(share + 0.008, y, f"{share:.0%} · {amt}", va="center_baseline", fontsize=9.5, color=S.INK, zorder=4)
    yl = {"Paper and paperboard": "Paper (share of fibre input)", "Glass": "Glass (2014)", "Zinc": "Zinc (2023)",
          "Aggregates": "Aggregates (Europe only)"}
    labels = [yl.get(m, m) for m in t.material] + [lab for lab, _, _ in tops]
    ax.set_yticks(list(range(n)) + [n + 0.7 + j for j in range(len(tops))], labels, fontsize=10)
    ax.tick_params(axis="y", length=0)
    ax.set_xticks(np.arange(0, 0.61, 0.1), [f"{v:.0%}" for v in np.arange(0, 0.61, 0.1)])
    S.tidy_axes(ax, "x")
    handles = [Patch(facecolor=CLASS_COLOR[c], label=CLASS_LABEL.get(c, c)) for c in CLASS_COLOR if c in set(t.cls)]
    handles.append(Patch(facecolor=TOTAL_COLOR, label="Totals"))
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(handles), frameon=False, fontsize=9.5,
              handlelength=1.1, handletextpad=0.5, columnspacing=1.5, borderaxespad=0.3)
    fig.text(0.015, 0.012,
             f"¹ Shares applied to the {eng_mt / 1e3:.1f} Gt of engineered materials (everything but construction minerals, "
             "bricks and tiles; section 1a), counting every material without a world figure (wood, cast iron, lead, fibres "
             f"and the rest) as none\nrecycled. With steel at its electric-furnace share instead, {high / eng_mt:.0%}. "
             "² UNEP IRP Global Resources Outlook 2024: recycled and recovered resources, 9.5 of the 105.7 Gt consumed. "
             "³ Crude steel (1,849 Mt in 2025) minus all\nthe pig iron (1,271 Mt) and direct reduced iron (153 Mt) made, "
             "worldsteel; a lower bound, since steelmaking loses more metal than alloying adds. The outline is the electric-"
             "arc-furnace share. Sources, by row: FAO, IAI, ICSG (refined\nfrom scrap plus scrap melted directly), Harder 2018 "
             "via Westbroek et al. 2021, ILZSG, Textile Exchange, Plastics Europe (post-consumer recyclate), Aggregates "
             "Europe. Numbers and quotes: data/recycled_content.csv.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "recycled_content.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
