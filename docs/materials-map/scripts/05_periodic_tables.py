"""Periodic-table heatmaps for the materials map.

Inputs : data/element_production.csv (02), data/element_value.csv (03),
         data/element_share.csv (04), data/catalog_element_availability.csv (08, optional)
Outputs: figures/pt_*.png
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import style as S
from elements import CRITICAL_2025
from ptable import ptable

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
FIG.mkdir(exist_ok=True)

ISO2 = {"Australia": "AU", "Brazil": "BR", "Canada": "CA", "Chile": "CL", "China": "CN", "Congo (Kinshasa)": "CD",
        "India": "IN", "Indonesia": "ID", "Iran": "IR", "Israel": "IL", "Kazakhstan": "KZ", "Mexico": "MX",
        "Peru": "PE", "Russia": "RU", "South Africa": "ZA", "Turkey": "TR", "United States": "US", "Gabon": "GA",
        "Mozambique": "MZ", "Burma": "MM", "Guinea": "GN", "Morocco": "MA", "Japan": "JP", "Korea, Republic of": "KR",
        "Rwanda": "RW", "Argentina": "AR", "Bolivia": "BO", "Philippines": "PH", "Norway": "NO", "Germany": "DE"}
X_A = 0.70 * 1500 / 2370  # carbonate share of aggregates in the carbonate-rich scenario (04_material_flows.py)
EST = DATA / "aggregates_rock_types_estimate.csv"
X_C = float(pd.read_csv(EST).central.iloc[0]) if EST.exists() else X_A / 2
# Rare-gas "concentration" rows mix three gases in one USGS series; not meaningful per gas.
NO_CONCENTRATION = {"Ne", "Kr", "Xe"}


def main() -> None:
    prod = pd.read_csv(DATA / "element_production.csv")
    t = dict(zip(prod.symbol, prod.tonnes))
    low = {s: "*" for s, c in zip(prod.symbol, prod.confidence) if c == "low"}
    ptable(t, title="How many tonnes of each element the world produces a year",
           subtitle="Primary production as a commodity, about 2024: mine, refinery or plant output, counted as the element "
                    "it contains. Grey: no world figure.",
           fmt=S.fmt_tonnes, out=str(FIG / "pt_primary_production.png"), cbar_label="tonnes of element per year (log scale)",
           marks=low,
           footnote="Sources: USGS Mineral Commodity Summaries 2026 for 69 elements; IEA (H), Johnson Matthey (Ru, Rh, Ir), "
                    "World Nuclear Association (U), older estimates for Ar and Ge. * = low confidence: converted with an "
                    "assumed ore grade, or (rare earths) split from total rare-earth oxide by deposit type. "
                    "O, Si (as silica) and the bulk of C and Ca are not commodities in this sense; see the man-made mass map.")

    sh = pd.read_csv(DATA / "element_share.csv")
    s = dict(zip(sh.symbol, sh.flow_share_central))
    rng = {r.symbol: r for r in sh.itertuples()}
    labels = {}
    for sym, v in s.items():
        r = rng[sym]
        if v >= 0.0095 and (r.flow_share_max - r.flow_share_min) / v > 0.25:
            labels[sym] = f"{S.fmt_share(r.flow_share_min)}–{S.fmt_share(r.flow_share_max)}".replace("%–", "–")
    total_gt = sh.flow_central.sum() / 1e9
    ptable(s, title="What the world's man-made materials are made of",
           subtitle=f"Share of the mass of materials produced in a year (about {total_gt:.0f} Gt: concrete, aggregates, bricks, "
                    "metals, wood, paper, plastics...), by element.",
           fmt=S.fmt_share, out=str(FIG / "pt_manmade_mass_share.png"), vmin=1e-9, labels=labels,
           cbar_label="share of man-made mass (log scale)",
           footnote=f"Colour: aggregates {X_C:.0%} limestone and dolomite, the central estimate. Ranges: aggregates "
                    f"in US proportions ({X_A:.0%} carbonate) to all silicate rock; calcium and silicon trade places "
                    "between them. Bulk materials use cited "
                    "oxide or element analyses (compositions.py). Steel, cast iron, Al, Cu, Zn and Pb enter at their own "
                    "production, recycled metal included; other metals at primary production. Elements used only as "
                    "chemicals, fertilisers or fuels are not counted.")

    cc = pd.read_csv(DATA / "class_composition.csv").set_index("symbol")["Engineered materials"]
    flows = pd.read_csv(DATA / "material_flows_resolved.csv")
    eng_gt = flows[~flows.level1.eq("Construction minerals")
                   & ~flows.level2.isin(["Fired clay", "Ceramic tiles"])].mt.sum() / 1e3
    ptable({k: v for k, v in cc.items() if v > 0}, title="What engineered materials are made of",
           subtitle=f"Share of the mass of metals, glass, refractories, polymers, wood, paper and fibres made in a year "
                    f"(about {eng_gt:.1f} Gt; no construction minerals, bricks or tiles), by element.",
           fmt=S.fmt_share, out=str(FIG / "pt_engineered_share.png"), vmin=1e-9,
           cbar_label="share of engineered-material mass (log scale)",
           footnote="The kind of material a parts catalog stocks. Same recipes and production figures as the previous "
                    "map. Recipes cover the main elements only; alloying elements enter at their primary production, "
                    "so steel's Mn, Cr, Ni and Mo appear here.")

    if (DATA / "element_value.csv").exists():
        val = pd.read_csv(DATA / "element_value.csv")
        v = dict(zip(val.symbol, val.value_usd))
        local = {s: "†" for s, l in zip(val.symbol, val.local_price) if l is True or l == "True"}
        ptable(v, title="What each element's yearly production is worth",
               subtitle="Primary production (previous map) x a 2024 price from the same USGS data release. "
                        "Grey: no price or no tonnage.",
               fmt=S.fmt_usd, out=str(FIG / "pt_value.png"), cbar_label="US dollars per year (log scale)", marks=local,
               footnote="Metals are valued as contained metal at exchange or US market prices; ores and industrial "
                        "minerals at US unit values. † = valued at a US unit value for a product that is sold locally "
                        "(lime, gypsum, salt), which overstates the world average. Calcium excludes cement, a processed material. See element_value_chains.csv.")

    conc = {r.symbol: r.top1_share for r in prod.itertuples()
            if pd.notna(r.top1_share) and r.symbol not in NO_CONCENTRATION}
    lab = {r.symbol: f"{ISO2.get(r.top1_country, r.top1_country[:2].upper())} {r.top1_share*100:.0f}%"
           for r in prod.itertuples() if r.symbol in conc}
    ptable(conc, title="How concentrated each element's supply is",
           subtitle="Share of world primary production from the single largest producing country, about 2024.",
           fmt=lambda x: f"{x*100:.0f}%", out=str(FIG / "pt_top_country_share.png"), log=False, vmin=0, vmax=1,
           labels=lab, cbar_label="top country's share of world production",
           marks={k: "◆" for k in CRITICAL_2025},
           footnote="Country shares from USGS MCS 2026 country tables (World Nuclear Association for U). For rare earths "
                    "the share is of total rare-earth oxide. Elements counted through a compound (Al via alumina, Mg via "
                    "magnesite, Ca via cement) take that compound's country split. ◆ = on the 2025 US critical minerals list "
                    "(flag in the USGS MCS 2026 data release).")

    av = DATA / "catalog_element_availability.csv"
    if av.exists():
        a = pd.read_csv(av).fillna({"vendors_pure": ""})
        n = {r.symbol: r.n_vendors for r in a.itertuples() if r.n_vendors > 0}
        labels = {r.symbol: r.vendors_pure for r in a.itertuples() if r.n_vendors > 0}
        labels.update({r.symbol: "compounds" for r in a.itertuples()
                       if r.n_vendors == 0 and r.n_research_vendors_any_form > 0})
        ptable(n, title="Which elements you can buy in pure form",
               subtitle=f"{len(n)} elements are sold as the element itself (foil, wire, rod, powder, targets...) by "
                        f"at least one of three research suppliers; {sum(v == 3 for v in n.values())} by all three.",
               fmt=lambda x: f"{x:.0f}", out=str(FIG / "pt_catalog_availability.png"), log=False, vmin=0, vmax=3,
               labels=labels, ticks=[0, 1, 2, 3], cbar_label="research suppliers listing the pure element (of 3)",
               footnote="AE = American Elements, GF = Goodfellow, KJL = Kurt J. Lesker (deposition materials). "
                        "'compounds': named only in compound listings. Grey: no pure listing (oxides, chlorides and the "
                        "like are not matched to O or Cl).\nCounted from each supplier's XML sitemap, December 2026. "
                        "Listed is not the same as in stock: many American Elements pages are made to order. Method: "
                        "data/catalogs/catalog_notes.md.")

if __name__ == "__main__":
    main()
