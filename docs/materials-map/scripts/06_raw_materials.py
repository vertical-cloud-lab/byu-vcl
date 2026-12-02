"""Angle: mined and raw materials. What the world extracts, by tonnage, about 2024.

Panel A: UNEP IRP Global Resources Outlook 2024, extraction by category in 2020.
Panel B: individual raw materials on a gross-weight basis (as mined or harvested),
         from USGS MCS 2026 (minerals), the Energy Institute Statistical Review 2026
         (fuels), FAOSTAT (wood) and GAIN (aggregates). Metals other than iron ore and
         bauxite are reported by USGS only as contained metal, so they are in the
         periodic-table maps instead of here.

Outputs: data/raw_materials.csv, figures/raw_materials.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"

GRO = "https://wedocs.unep.org/bitstreams/d196c011-a90e-4fe3-b249-e3204a2ded4a/download"
EI = "https://assets.kpmg.com/content/dam/kpmgsites/au/pdf/2026/statistical-review-of-world-energy.pdf"
GAIN = "https://indiancementreview.com/2025/05/global-aggregates-production/"
FAO = "https://bulks-faostat.fao.org/production/Forestry_E_All_Data_(Normalized).zip"
CATS = ["Non-metallic minerals", "Metal ores", "Biomass", "Fossil fuels"]
COLOR = dict(zip(CATS, S.SLOTS[:4]))

# UNEP GRO 2024, p. 27-28: 2020 extraction, billion tonnes
UNEP_2020 = {"Non-metallic minerals": 45.3, "Biomass": 24.8, "Fossil fuels": 15.4, "Metal ores": 9.6}

# (material, category, Mt, year, basis, source, url)
EXTRA = [
    ("Sand, gravel and crushed stone (aggregates)", "Non-metallic minerals", 39_000, 2024,
     "GAIN estimate; UNEP (2019) gives 40-50 Gt", "Global Aggregates Information Network, via Indian Cement Review (2025)", GAIN),
    ("Coal", "Fossil fuels", 9057.0, 2024, "commercial solid fuels", "Energy Institute Statistical Review 2026", EI),
    ("Crude oil and NGLs", "Fossil fuels", 4555.2, 2024, "incl. condensate, NGLs and oil sands", "Energy Institute Statistical Review 2026", EI),
    ("Natural gas", "Fossil fuels", 4143.2 * 0.75, 2024, "4,143 billion m3 x ASSUMED 0.75 kg/m3", "Energy Institute Statistical Review 2026", EI),
    ("Wood fuel", "Biomass", 1143.6, 2024, "1.95 billion m3 converted with FAO factors", "FAOSTAT Forestry", FAO),
    ("Industrial roundwood", "Biomass", 997.5, 2024, "1.96 billion m3 converted with FAO factors", "FAOSTAT Forestry", FAO),
]
# USGS MCS 2026 world series, gross weight: (label, commodity, series, category)
USGS = [
    ("Iron ore (usable ore)", "Iron Ore", "Mine production: usable ore", "Metal ores"),
    ("Industrial sand and gravel", "Sand And Gravel (Industrial)", "Mine production", "Non-metallic minerals"),
    ("Bauxite", "Bauxite", "Bauxite, mine production", "Metal ores"),
    ("Salt", "Salt", "Mine production", "Non-metallic minerals"),
    ("Phosphate rock", "Phosphate Rock", "Mine production", "Non-metallic minerals"),
    ("Gypsum", "Gypsum", "Mine production", "Non-metallic minerals"),
    ("Sulfur (mostly recovered from oil and gas)", "Sulfur", "Production, all forms", "Non-metallic minerals"),
    ("Chromite", "Chromium", "Mine production", "Metal ores"),
    ("Kaolin", "Clays", "Mine production: kaolin", "Non-metallic minerals"),
    ("Potash (K2O equivalent)", "Potash", "Mine production", "Non-metallic minerals"),
    ("Feldspar and nepheline syenite", "Feldspar And Nepheline Syenite", "Mine production", "Non-metallic minerals"),
    ("Magnesite", "Magnesium Compounds", "Mine production", "Non-metallic minerals"),
    ("Pumice", "Pumice And Pumicite", "Mine production", "Non-metallic minerals"),
    ("Bentonite", "Clays", "Mine production: bentonite", "Non-metallic minerals"),
    ("Soda ash, natural (trona)", "Soda Ash", "Mine production: natural", "Non-metallic minerals"),
    ("Fluorspar", "Fluorspar", "Mine production", "Non-metallic minerals"),
    ("Ilmenite and rutile", "Titanium Mineral Concentrates", "Mine production: ilmenite and rutile", "Metal ores"),
    ("Barite", "Barite", "Mine production", "Non-metallic minerals"),
    ("Talc and pyrophyllite", "Talc And Pyrophyllite", "Mine production", "Non-metallic minerals"),
    ("Perlite", "Perlite", "Production", "Non-metallic minerals"),
    ("Fuller's earth", "Clays", "Mine production: fuller’s earth", "Non-metallic minerals"),
    ("Diatomite", "Diatomite", "Mine production", "Non-metallic minerals"),
    ("Natural graphite", "Graphite (Natural)", "Mine production", "Non-metallic minerals"),
    ("Zircon concentrate", "Zirconium",
     "Zirconium mineral concentrates, mine production (thousand metric tons, gross weight)", "Metal ores"),
    ("Zeolites", "Zeolites (Natural)", "Mine production", "Non-metallic minerals"),
    ("Asbestos", "Asbestos", "Mine production", "Non-metallic minerals"),
    ("Wollastonite", "Wollastonite", "Mine production", "Non-metallic minerals"),
    ("Garnet (industrial)", "Garnet (Industrial)", "Mine production", "Non-metallic minerals"),
]


def build() -> pd.DataFrame:
    tot = pd.read_csv(DATA / "usgs_world_totals.csv")
    rows = [dict(material=m, category=c, mt=v, year=y, basis=b, source=s, source_url=u) for m, c, v, y, b, s, u in EXTRA]
    for label, com, ser, cat in USGS:
        r = tot[(tot.commodity == com) & (tot.series == ser)]
        if len(r) != 1 or pd.isna(r.world_tonnes_2024.iloc[0]):
            raise SystemExit(f"missing USGS series {com} / {ser}")
        rows.append(dict(material=label, category=cat, mt=r.world_tonnes_2024.iloc[0] / 1e6, year=2024,
                         basis="gross weight", source="USGS Mineral Commodity Summaries 2026",
                         source_url="https://doi.org/10.3133/mcs2026"))
    d = pd.DataFrame(rows).sort_values("mt", ascending=False).reset_index(drop=True)
    d.to_csv(DATA / "raw_materials.csv", index=False)
    return d


def plot(d: pd.DataFrame) -> None:
    S.setup()
    fig = plt.figure(figsize=(13, 11))
    fig.text(0.03, 0.975, "What the world digs up and harvests", fontsize=17, fontweight="bold", va="top")
    fig.text(0.03, 0.948, "Raw materials by mass. Left: all extraction in 2020 by category. Right: individual raw "
             "materials, about 2024, as mined or harvested (gross weight, log scale).", fontsize=10.5, color=S.INK2, va="top")

    # Panel A: tall segmented bar
    ax = fig.add_axes([0.06, 0.08, 0.12, 0.80])
    bottom = 0.0
    total = sum(UNEP_2020.values())
    for cat in CATS:
        v = UNEP_2020[cat]
        ax.bar(0, v, bottom=bottom, width=0.8, color=COLOR[cat], edgecolor=S.SURFACE, linewidth=2)
        ax.text(0, bottom + v / 2, f"{cat.replace(' ', chr(10), 1) if len(cat) > 12 else cat}\n{v:.1f} Gt\n{v/total:.0%}", ha="center", va="center", fontsize=8.5,
                color="#ffffff" if cat != "Biomass" else S.INK)
        bottom += v
    ax.set_xlim(-0.5, 0.5)
    ax.set_ylim(0, total * 1.02)
    ax.set_xticks([])
    ax.set_ylabel("billion tonnes, 2020")
    for s_ in ("top", "right", "bottom"):
        ax.spines[s_].set_visible(False)
    ax.set_title(f"{total:.1f} Gt in 2020", fontsize=10, loc="center")
    ax.text(0, -0.03, "UNEP IRP Global\nResources Outlook 2024", transform=ax.get_xaxis_transform(), ha="center",
            va="top", fontsize=7.5, color=S.INK2)

    # Panel B: ranked bars, log scale
    ax2 = fig.add_axes([0.43, 0.08, 0.50, 0.84])
    y = np.arange(len(d))
    ax2.barh(y, d.mt, color=[COLOR[c] for c in d.category], height=0.72, edgecolor=S.SURFACE, linewidth=1)
    ax2.set_yticks(y, d.material, fontsize=8.5)
    ax2.invert_yaxis()
    ax2.set_xscale("log")
    ax2.set_xlim(0.3, 2e5)
    for yi, v in zip(y, d.mt):
        ax2.text(v * 1.15, yi, S.fmt_tonnes(v * 1e6), va="center", fontsize=7.5, color=S.INK2)
    ax2.set_xlabel("million tonnes per year (log scale)")
    ticks = [1, 10, 100, 1000, 10000, 100000]
    ax2.set_xticks(ticks, ["1", "10", "100", "1,000", "10,000", "100,000"])
    S.tidy_axes(ax2, "x")
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLOR[c]) for c in CATS]
    ax2.legend(handles, CATS, loc="lower right", fontsize=9)
    fig.text(0.03, 0.012, "Sources: UNEP IRP GRO 2024; GAIN 2025 (aggregates); Energy Institute Statistical Review 2026 "
             "(fuels; gas converted at an assumed 0.75 kg/m3);\nFAOSTAT (wood, converted from m3 with FAO factors); "
             "USGS MCS 2026 (minerals). Metal ores other than iron and bauxite: see the element maps (contained metal).",
             fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "raw_materials.png")
    plt.close(fig)


if __name__ == "__main__":
    d = build()
    plot(d)
    print(d[["material", "category", "mt"]].head(12).to_string(index=False))
