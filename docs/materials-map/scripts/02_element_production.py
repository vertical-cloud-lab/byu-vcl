"""Tonnes of each element contained in the world's tracked mineral commodities, 2024.

Each element is counted once, at the first commodity stage for which a world total
exists (usually mine production, element content). The chains and the conversion
factors are listed in CHAINS below; every factor is either stoichiometric (computed
from the formula) or an assumed grade, and assumed grades are named as such.

Not counted here: construction aggregates, fossil fuels and biomass. USGS reports no
world total for aggregates, and fuels are burned rather than made into materials. They
appear in the bulk-material tables instead (04_materials_composition.py).

Inputs : data/usgs_world_totals.csv, data/usgs_country_production.csv,
         data/usgs_concentration.csv  (from 01_usgs_tidy.py)
Outputs: data/element_contributions.csv  one row per (element, commodity chain)
         data/element_production.csv     one row per element
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from elements import ELEMENTS, NO_CONCENTRATION, frac

DATA = Path(__file__).resolve().parent.parent / "data"
MCS = "USGS Mineral Commodity Summaries 2026, doi:10.3133/mcs2026"

# --- chains read straight from USGS world totals ---------------------------------
# (element, commodity, series, factor, basis, confidence, principal)
#   factor     tonnes of element per tonne of the reported quantity
#   confidence high   = USGS reports element content
#              medium = stoichiometric conversion of a reported compound
#              low    = needs an assumed grade or purity
#   principal  True for the chain used for country-concentration statistics
C = []


def chain(el, commodity, series, factor, basis, conf, principal=True):
    C.append(dict(symbol=el, commodity=commodity, series=series, factor=factor, basis=basis,
                  confidence=conf, principal=principal))


# gases
chain("He", "Helium", "Helium Production", 1.0, "helium gas, volume at 15 C and 101.325 kPa converted to mass", "high")
chain("Ne", "Neon", "Rare gases production, (million liters)", 1.0, "neon gas, litres converted at 15 C and 101.325 kPa", "medium")
chain("Kr", "Krypton", "Rare gases production, (million liters)", 1.0, "krypton gas, litres converted at 15 C and 101.325 kPa", "medium")
chain("Xe", "Xenon", "Rare gases production, (million liters)", 1.0, "xenon gas, litres converted at 15 C and 101.325 kPa", "medium")
# element content reported directly
for el, com, ser, note in [
    ("Li", "Lithium", "Mine production", "Li content; excludes US (withheld)"),
    ("Be", "Beryllium", "Mine production", "Be content"),
    ("N", "Nitrogen (Fixed)—Ammonia", "Plant production", "N content of ammonia"),
    ("S", "Sulfur", "Production, all forms", "S content, all forms (mostly recovered from oil and gas)"),
    ("V", "Vanadium", "Mine production", "V content"),
    ("Mn", "Manganese", "Mine production", "Mn content of ore"),
    ("Fe", "Iron Ore", "Mine production: iron content", "Fe content of usable iron ore"),
    ("Co", "Cobalt", "Mine production", "Co content"),
    ("Ni", "Nickel", "Mine production", "Ni content"),
    ("Cu", "Copper", "Mine production", "Cu content of mine output (refined output incl. scrap is higher)"),
    ("Zn", "Zinc", "Mine production", "Zn content of concentrates"),
    ("Ga", "Gallium", "Primary production", "primary (low-purity) gallium"),
    ("Se", "Selenium", "Refinery production", "refined Se"),
    ("Br", "Bromine", "Production", "Br content; excludes US (withheld)"),
    ("Nb", "Niobium (Columbium)", "Mine production", "Nb content"),
    ("Mo", "Molybdenum", "Mine production", "Mo content"),
    ("Pd", "Palladium", "Mine production: palladium", "Pd content of mine production"),
    ("Ag", "Silver", "Mine production", "Ag content"),
    ("Cd", "Cadmium", "Refinery production", "refined Cd"),
    ("In", "Indium", "Refinery production", "refined In"),
    ("Sn", "Tin", "Mine production", "Sn content"),
    ("Sb", "Antimony", "Mine production", "Sb content"),
    ("Te", "Tellurium", "Refinery production", "refined Te"),
    ("I", "Iodine", "Mine production", "elemental I; excludes US (withheld)"),
    ("Ta", "Tantalum", "Mine production", "Ta content"),
    ("W", "Tungsten", "Mine production", "W content"),
    ("Re", "Rhenium", "Mine production", "Re recovered with Cu and Mo"),
    ("Pt", "Platinum", "Mine production: platinum", "Pt content of mine production"),
    ("Au", "Gold", "Mine production", "Au content"),
    ("Hg", "Mercury", "Mine production", "Hg content; excludes US and artisanal by-product"),
    ("Pb", "Lead", "Mine production", "Pb content of mine output (refined output incl. scrap is higher)"),
    ("Bi", "Bismuth", "Refinery production", "refined Bi"),
]:
    chain(el, com, ser, 1.0, note, "high")
chain("Si", "Silicon", "Silicon metal", 1.0, "Si content of silicon metal; excludes US", "high")
chain("Si", "Silicon", "Ferrosilicon", 1.0, "Si content of ferrosilicon; excludes US", "high", principal=False)
chain("C", "Graphite (Natural)", "Mine production", 1.0, "natural graphite concentrate counted as carbon (85-98% C)", "medium")
chain("Mg", "Magnesium Compounds", "Mine production", frac("MgCO3", "Mg"), "magnesite gross weight x Mg in MgCO3; excludes US, seawater and brine magnesia", "medium")
chain("Mg", "Magnesium Metal", "Smelter production", 1.0, "primary magnesium metal (mostly from dolomite)", "high", principal=False)
# stoichiometric conversions of reported compounds
chain("Al", "Alumina", "Alumina, refinery production", frac("Al2O3", "Al"), "alumina x Al in Al2O3 (covers metal and chemical alumina)", "medium")
chain("K", "Potash", "Mine production", frac("K2O", "K"), "K2O equivalent x K in K2O", "medium")
chain("Ti", "Titanium Mineral Concentrates", "Mine production: ilmenite and rutile", frac("TiO2", "Ti"), "TiO2 content of ilmenite and rutile x Ti in TiO2", "medium")
chain("As", "Arsenic", "Production (arsenic trioxide, gross weight)", frac("As2O3", "As"), "As2O3 x As in As2O3", "medium")
chain("Na", "Salt", "Mine production", frac("NaCl", "Na"), "salt counted as pure NaCl x Na in NaCl", "medium")
chain("Na", "Soda Ash", "Mine production: natural", frac("Na2CO3", "Na"), "natural soda ash x Na in Na2CO3 (synthetic soda ash is made from salt and not added)", "medium", principal=False)
chain("Cl", "Salt", "Mine production", frac("NaCl", "Cl"), "salt counted as pure NaCl x Cl in NaCl", "medium")
# conversions that need an assumed grade
chain("F", "Fluorspar", "Mine production", 0.90 * frac("CaF2", "F"), "fluorspar gross weight, ASSUMED 90% CaF2 on average (acid grade >97%, metallurgical grade 60-85%), x F in CaF2", "low")
chain("P", "Phosphate Rock", "Mine production", 0.30 * frac("P2O5", "P"), "marketable phosphate rock, ASSUMED 30% P2O5, x P in P2O5", "low")
chain("Cr", "Chromium", "Mine production", 0.44 * frac("Cr2O3", "Cr"), "chromite ore gross weight, ASSUMED 44% Cr2O3 (marketable ores run about 40-50%), x Cr in Cr2O3", "low")
chain("Sr", "Strontium", "Mine production", 0.90 * frac("SrSO4", "Sr"), "celestite gross weight, ASSUMED 90% SrSO4, x Sr in SrSO4", "low")
chain("Zr", "Zirconium", "Zirconium mineral concentrates, mine production (thousand metric tons, gross weight)", 0.98 * frac("ZrSiO4", "Zr"), "zircon concentrate gross weight, ASSUMED 98% zircon, x Zr in ZrSiO4 (Hf not separated)", "low")
chain("Ba", "Barite", "Mine production", 0.90 * frac("BaSO4", "Ba"), "barite gross weight, ASSUMED 90% BaSO4, x Ba in BaSO4; excludes US", "low")
# calcium: the tracked commodities that are mostly calcium compounds
chain("Ca", "Cement", "Cement production", 0.55 * frac("CaO", "Ca"), "cement, ASSUMED 55% CaO as produced (clinker is about 65% CaO; world cement is about 72% clinker plus limestone, slag, gypsum), x Ca in CaO", "low")
chain("Ca", "Lime", "Production", 0.90 * frac("CaO", "Ca"), "lime, ASSUMED 90% CaO equivalent (includes hydrated and dolomitic lime), x Ca in CaO", "low", principal=False)
chain("Ca", "Gypsum", "Mine production", frac("CaSO4(H2O)2", "Ca"), "gypsum counted as CaSO4.2H2O x Ca", "medium", principal=False)
chain("Ca", "Phosphate Rock", "Mine production", 0.30 * frac("P2O5", "P") * (5 * 40.078) / (3 * 30.974), "Ca accompanying P in fluorapatite Ca5(PO4)3F, same 30% P2O5 assumption", "low", principal=False)
chain("Ca", "Fluorspar", "Mine production", 0.90 * frac("CaF2", "Ca"), "Ca in fluorspar, same 90% CaF2 assumption", "low", principal=False)

# --- figures USGS gives only in text, or that come from elsewhere ------------------
# (symbol, tonnes, year, basis, confidence, source)
EXTERNAL = [
    ("H", 100e6, 2024, "hydrogen gas produced, nearly all from natural gas and coal (rounded from 'almost 100 Mt')", "medium",
     "IEA Global Hydrogen Review 2025, https://www.iea.org/reports/global-hydrogen-review-2025"),
    ("Ar", 0.7e6, 2001, "argon separated from air; an old estimate, 'about 700,000 tonnes ... every year'", "low",
     "Emsley 2001 as quoted at https://en.wikipedia.org/wiki/Argon"),
    ("Sc", 80 * frac("Sc2O3", "Sc"), 2025, "about 80 t of scandium oxide x Sc in Sc2O3", "medium", MCS + " (Scandium chapter text)"),
    ("Y", 12_500 * frac("Y2O3", "Y"), 2025, "10,000-15,000 t Y2O3 (midpoint) x Y in Y2O3", "low", MCS + " (Yttrium chapter)"),
    ("Ge", 140.0, 2020, "refinery production, about 140 t in 2020 (a 2023 estimate is about 243 t); USGS no longer gives a world total", "low",
     "USGS figures as tabulated at https://en.wikipedia.org/wiki/Germanium"),
    ("Ru", 28.7, 2023, "primary supply (producer sales)", "medium", "Johnson Matthey PGM market report, May 2024, https://matthey.com/documents/161599/509428/PGM-Market-Report-24.pdf"),
    ("Rh", 21.8, 2023, "primary supply (producer sales)", "medium", "Johnson Matthey PGM market report, May 2024, https://matthey.com/documents/161599/509428/PGM-Market-Report-24.pdf"),
    ("Ir", 7.0, 2023, "primary supply (producer sales)", "medium", "Johnson Matthey PGM market report, May 2024, https://matthey.com/documents/161599/509428/PGM-Market-Report-24.pdf"),
    ("Tl", 10.0, 2023, "about 10,000 kg, latest year with data", "low", MCS + " (Thallium chapter text)"),
    ("U", 60_213.0, 2024, "uranium from mines, tonnes U", "high",
     "World Nuclear Association, World Uranium Mining Production (updated 23 Oct 2026), https://world-nuclear.org/information-library/nuclear-fuel-cycle/mining-of-uranium/world-uranium-mining-production"),
]

# Where the tonnage series has no country rows, the country split of a close series is used:
# ilmenite is about 95% of ilmenite plus rutile.
CONC_SERIES = {"Ti": ("Titanium Mineral Concentrates", "Mine production: ilmenite")}

# Elements with no figure, and why (shown as blank cells)
NO_DATA = {
    "O": "oxygen is not tracked as a commodity; it is the largest element in materials by mass (see the composition tables)",
    "Rb": "no rubidium production reported worldwide in 2025 (USGS)",
    "Cs": "no official production data (USGS)",
    "Hf": "by-product of nuclear-grade zirconium; no public world total",
    "Os": "no public world total (of the order of 1 t per year)",
    "Th": "by-product of monazite processing; no world production data (USGS)",
    "Tc": "no stable isotope", "Pm": "no stable isotope",
}

# --- boron: USGS lists each country in a different form and gives no world total ----
BORON_B2O3 = {  # ASSUMED B2O3 mass fraction of each reported form
    "Production—refined borates": 0.48,          # borax pentahydrate is 47.8% B2O3
    "Production—ulexite": 0.34,                  # ulexite is 43% B2O3 when pure; concentrates lower
    "Production—crude borates": 0.25,
    "Production—crude ore": 0.25,
    "Production—datolite ore": 0.10,
    "Production—compounds": 0.50,
    "Production—boric oxide equivalent": 1.00,
}

# --- rare earths: split the REO total by deposit type --------------------------------
# Percent of total REO in each source, USGS Minerals Yearbook 2008, Rare Earths, table 2.
# "trace" is entered as 0.
REE_DIST = {
    "bastnasite_mountain_pass": dict(La=33.20, Ce=49.10, Pr=4.34, Nd=12.00, Sm=0.8, Eu=0.1, Gd=0.2, Y=0.10),
    "bastnasite_bayan_obo": dict(La=23.00, Ce=50.00, Pr=6.20, Nd=18.50, Sm=0.8, Eu=0.2, Gd=0.7, Tb=0.1, Dy=0.1),
    "monazite_mount_weld": dict(La=26.00, Ce=51.00, Pr=4.00, Nd=15.00, Sm=1.80, Eu=0.4, Gd=1.00, Tb=0.1, Dy=0.2, Ho=0.1, Er=0.2, Yb=0.1),
    "monazite_brazil": dict(La=24.00, Ce=47.00, Pr=4.50, Nd=18.50, Sm=3.00, Eu=0.1, Gd=1.00, Tb=0.1, Dy=0.4, Er=0.1, Yb=0.02, Y=1.40),
    "laterite_xunwu": dict(La=43.4, Ce=2.40, Pr=9.00, Nd=31.70, Sm=3.90, Eu=0.5, Gd=3.00, Yb=0.3, Lu=0.1, Y=8.00),
    "laterite_longnan": dict(La=1.82, Ce=0.4, Pr=0.7, Nd=3.00, Sm=2.80, Eu=0.10, Gd=6.90, Tb=1.30, Dy=6.70, Ho=1.60, Er=4.90,
                             Tm=0.7, Yb=2.50, Lu=0.4, Y=65.00),
}
# ASSUMED deposit type by country. China's ion-adsorption tonnage is its 2023 mine quota for
# ion-adsorption clays (19,150 t; USGS MCS 2024), carried over to 2024.
CHINA_ION_ADSORPTION_T = 19_150.0
REE_COUNTRY_TYPE = {"United States": "bastnasite_mountain_pass", "Australia": "monazite_mount_weld", "Burma": "ion_adsorption",
                    "Laos": "ion_adsorption"}
REE_DEFAULT_TYPE = "monazite_brazil"
OXIDE = dict(La="La2O3", Ce="CeO2", Pr="Pr6O11", Nd="Nd2O3", Sm="Sm2O3", Eu="Eu2O3", Gd="Gd2O3", Tb="Tb4O7", Dy="Dy2O3",
             Ho="Ho2O3", Er="Er2O3", Tm="Tm2O3", Yb="Yb2O3", Lu="Lu2O3", Y="Y2O3")


def ree_split(country: pd.DataFrame) -> dict[str, float]:
    """Tonnes of each rare-earth element (as metal) in 2024 mine production."""
    ion = {el: (REE_DIST["laterite_xunwu"].get(el, 0) + REE_DIST["laterite_longnan"].get(el, 0)) / 2 for el in OXIDE}
    r = country[(country.commodity == "Rare Earths") & (country.year == 2024)]
    out = {el: 0.0 for el in OXIDE}
    for _, row in r.iterrows():
        t = row["tonnes"]
        if not t or np.isnan(t):
            continue
        if row["country"] == "China":
            parts = [(CHINA_ION_ADSORPTION_T, ion), (t - CHINA_ION_ADSORPTION_T, REE_DIST["bastnasite_bayan_obo"])]
        else:
            kind = REE_COUNTRY_TYPE.get(row["country"], REE_DEFAULT_TYPE)
            parts = [(t, ion if kind == "ion_adsorption" else REE_DIST[kind])]
        for tonnes, dist in parts:
            norm = sum(dist.values())
            for el in OXIDE:
                out[el] += tonnes * dist.get(el, 0.0) / norm * frac(OXIDE[el], el)
    return out


def main() -> None:
    totals = pd.read_csv(DATA / "usgs_world_totals.csv")
    country = pd.read_csv(DATA / "usgs_country_production.csv")
    conc = pd.read_csv(DATA / "usgs_concentration.csv")
    conc = conc[conc.year == 2024]

    rows = []
    for c in C:
        m = totals[(totals.commodity == c["commodity"]) & (totals.series == c["series"])]
        if len(m) != 1 or pd.isna(m.world_tonnes_2024.iloc[0]):
            raise SystemExit(f"no unique 2024 world total for {c['commodity']} / {c['series']} ({len(m)} rows)")
        q = float(m.world_tonnes_2024.iloc[0])
        rows.append({**c, "year": 2024, "reported_tonnes": q, "element_tonnes": q * c["factor"], "source": MCS})

    # boron
    b = country[(country.chapter == "BORON") & (country.year == 2024)].dropna(subset=["tonnes"])
    b_t = sum(r.tonnes * BORON_B2O3[r.variant] for r in b.itertuples()) * frac("B2O3", "B")
    rows.append(dict(symbol="B", commodity="Boron", series="Production—All forms", factor=np.nan, year=2024,
                     reported_tonnes=float(b.tonnes.sum()), element_tonnes=b_t, confidence="low", principal=True, source=MCS,
                     basis="sum over countries of each reported borate form x an ASSUMED B2O3 content x B in B2O3; "
                           "a lower bound, since the US (a leading producer) is withheld"))
    # rare earths
    ree = ree_split(country)
    for el, t in ree.items():
        if el == "Y":
            continue  # USGS gives yttrium directly
        rows.append(dict(symbol=el, commodity="Rare Earths", series="Mine production", factor=np.nan, year=2024,
                         reported_tonnes=380_000.0, element_tonnes=t, confidence="low", principal=True, source=MCS + "; USGS Minerals Yearbook 2008 table 2",
                         basis="MODELLED: each country's REO output split by the element distribution of its main deposit type, then oxide to metal"))
    for sym, t, yr, basis, conf, src in EXTERNAL:
        rows.append(dict(symbol=sym, commodity="", series="", factor=np.nan, year=yr, reported_tonnes=np.nan,
                         element_tonnes=t, confidence=conf, principal=True, source=src, basis=basis))

    contrib = pd.DataFrame(rows)[["symbol", "commodity", "series", "year", "reported_tonnes", "factor", "element_tonnes",
                                  "basis", "confidence", "principal", "source"]]
    contrib.to_csv(DATA / "element_contributions.csv", index=False)

    order = {"high": 0, "medium": 1, "low": 2}
    out = []
    for z, sym, name, _w in ELEMENTS:
        g = contrib[contrib.symbol == sym]
        rec = dict(Z=z, symbol=sym, name=name, tonnes=np.nan, year="", confidence="", basis="", chains=0,
                   principal_commodity="", top1_country="", top1_share=np.nan, top3_share_sum=np.nan, hhi_min=np.nan, hhi_max=np.nan,
                   note=NO_DATA.get(sym, ""))
        if len(g):
            g = g.sort_values("element_tonnes", ascending=False)
            p = g[g.principal].iloc[0]
            rec.update(tonnes=g.element_tonnes.sum(), year=int(p.year), chains=len(g),
                       confidence=max(g.confidence, key=order.get),
                       basis=" + ".join(f"{r.commodity or 'external'}: {r.basis}" for r in g.itertuples()),
                       principal_commodity=p.commodity)
            com, ser = CONC_SERIES.get(sym, (p.commodity, p.series))
            cc = conc[(conc.commodity == com) & (conc.series == ser)]
            if len(cc) == 1:
                cc = cc.iloc[0]
                rec.update(top1_country=cc.top1_country, top1_share=cc.top1_share, top3_share_sum=cc.top3_share_sum,
                           hhi_min=cc.hhi_min, hhi_max=cc.hhi_max)
        out.append(rec)
    el = pd.DataFrame(out)
    # uranium concentration from the World Nuclear Association country table (2024, tonnes U)
    u = {"Kazakhstan": 23270, "Canada": 14309, "Namibia": 7333, "Australia": 4598, "Uzbekistan": 4000, "Russia": 2738,
         "China": 1600, "Niger": 962, "India": 500, "Ukraine": 288, "United States": 260, "South Africa": 200}
    us = pd.Series(u) / 60213
    el.loc[el.symbol == "U", ["principal_commodity", "top1_country", "top1_share", "top3_share_sum", "hhi_min", "hhi_max"]] = [
        "Uranium (WNA)", us.idxmax(), round(us.max(), 4), round(us.nlargest(3).sum(), 4), round((us**2).sum(), 4),
        round((us**2).sum() + (1 - us.sum()) ** 2, 4)]
    # USGS names only the United States for Ne, Kr and Xe and lumps every other producer into 'Other countries',
    # so the largest producer is unknown (elements.NO_CONCENTRATION)
    el.loc[el.symbol.isin(NO_CONCENTRATION), ["top1_country", "top1_share", "top3_share_sum", "hhi_min", "hhi_max"]] = [
        "", np.nan, np.nan, np.nan, np.nan]
    el.to_csv(DATA / "element_production.csv", index=False)

    have = el.dropna(subset=["tonnes"]).sort_values("tonnes", ascending=False)
    print(f"elements with a figure: {len(have)} of 118")
    print(have.head(12)[["symbol", "tonnes", "confidence"]].to_string(index=False))
    print("...")
    print(have.tail(8)[["symbol", "tonnes", "confidence"]].to_string(index=False))


if __name__ == "__main__":
    main()
