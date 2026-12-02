"""Approximate market value of each element's annual production, 2024.

value = world production of the commodity chain (data/element_contributions.csv)
        x a 2024 unit price read from the same USGS data release.

The prices are the ones USGS prints in each chapter's US salient statistics: exchange
prices for traded metals (LME, COMEX), and US unit values for bulk minerals. US unit
values overstate the world average for commodities that are sold locally (cement,
lime, salt), so those rows are marked `local_price`. Cement is not valued (see build()).

Outputs: data/element_value.csv
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from elements import ELEMENTS, frac

DATA = Path(__file__).resolve().parent.parent / "data"
RAW = DATA / "raw" / "usgs" / "MCS2026_Commodities_Data.csv"

USD_PER_T = {  # multiply a price in this unit to get dollars per metric tonne
    "dollars per metric ton": 1.0,
    "dollars per ton": 1.0,
    "dollars per kilogram": 1e3,
    "dollars per pound": 2204.62,
    "cents per pound": 22.0462,
    "dollars per troy ounce": 32150.7,
    "dollars per short ton": 1.10231,
    "dollars per dry metric ton unit": 100.0,  # 1 mtu = 10 kg of the oxide
}


def load_prices() -> pd.DataFrame:
    df = pd.read_csv(RAW, encoding="cp1252", low_memory=False)
    p = df[(df["Statistics"] == "Price") & (df["Year"].astype(str) == "2024")].copy()
    p["Unit"] = p["Unit"].astype(str).str.strip()
    return p


def price(p: pd.DataFrame, commodity: str, contains: str = "") -> float:
    """2024 price in dollars per tonne of whatever the series prices."""
    m = p[(p["Commodity"] == commodity) & p["Statistics_detail"].str.contains(contains, regex=False)]
    if len(m) != 1:
        raise SystemExit(f"price lookup for {commodity!r} / {contains!r} matched {len(m)} rows")
    raw = str(m["Value"].iloc[0])
    nums = [float(x.replace(",", "")) for x in re.findall(r"[\d,]*\.?\d+", raw)]
    return float(np.mean(nums)) * USD_PER_T[m["Unit"].iloc[0]]


def build(p: pd.DataFrame) -> dict[tuple[str, str], tuple[float, str, bool]]:
    """(symbol, commodity) -> (dollars per tonne of the chain's REPORTED quantity, price basis, local?)."""
    P: dict[tuple[str, str], tuple[float, str, bool]] = {}

    def add(sym, com, usd_per_t, basis, local=False):
        P[(sym, com)] = (usd_per_t, basis, local)

    # traded metals, priced as metal on contained metal
    add("Cu", "Copper", price(p, "Copper", "London Metal Exchange"), "LME grade A cash")
    add("Zn", "Zinc", price(p, "Zinc", "London Metal Exchange"), "LME cash")
    add("Pb", "Lead", price(p, "Lead", "North American"), "North American average")
    add("Ni", "Nickel", price(p, "Nickel", "Dollars per metric ton"), "LME cash")
    add("Sn", "Tin", price(p, "Tin", "London Metal Exchange"), "LME cash")
    add("Co", "Cobalt", price(p, "Cobalt", "London Metal Exchange"), "LME cash")
    add("Au", "Gold", price(p, "Gold"), "gold price")
    add("Ag", "Silver", price(p, "Silver"), "bullion")
    add("Pt", "Platinum", price(p, "Platinum"), "platinum price")
    add("Pd", "Palladium", price(p, "Palladium"), "palladium price")
    add("Rh", "", price(p, "Rhodium"), "rhodium price")
    add("Ir", "", price(p, "Iridium"), "iridium price")
    add("Ru", "", price(p, "Ruthenium"), "ruthenium price")
    add("Mo", "Molybdenum", price(p, "Molybdenum"), "molybdenum, contained")
    add("Sb", "Antimony", price(p, "Antimony"), "antimony metal")
    add("Bi", "Bismuth", price(p, "Bismuth"), "bismuth metal")
    add("Cd", "Cadmium", price(p, "Cadmium"), "cadmium metal")
    add("In", "Indium", price(p, "Indium", "U.S. warehouse"), "indium, US warehouse")
    add("Ga", "Gallium", price(p, "Gallium"), "import unit value")
    add("Ge", "", price(p, "Germanium", "Germanium metal"), "germanium metal")
    add("Se", "Selenium", price(p, "Selenium", "United States"), "selenium, US")
    add("Te", "Tellurium", price(p, "Tellurium", "United States"), "tellurium, US")
    add("Re", "Rhenium", price(p, "Rhenium", "Metal"), "rhenium metal")
    add("Hg", "Mercury", price(p, "Mercury"), "import unit value")
    add("Tl", "", price(p, "Thallium"), "thallium metal")
    add("Be", "Beryllium", price(p, "Beryllium"), "Be contained in beryllium-copper master alloy")
    add("As", "Arsenic", price(p, "Arsenic"), "arsenic metal price, per unit of the As in As2O3")
    add("Mg", "Magnesium Metal", price(p, "Magnesium Metal", "European"), "magnesium metal, European free market")
    add("Si", "Silicon", price(p, "Silicon", "Silicon metal"), "silicon metal, per unit Si")
    # second silicon chain (ferrosilicon) is priced separately below by series
    add("Al", "Alumina", price(p, "Aluminum"), "aluminium ingot price, per unit of the Al in alumina")
    add("Li", "Lithium", price(p, "Lithium") / frac("Li2CO3", "Li"), "battery-grade lithium carbonate, per unit Li")
    add("V", "Vanadium", price(p, "Vanadium") / frac("V2O5", "V"), "vanadium pentoxide, per unit V")
    add("Ta", "Tantalum", price(p, "Tantalum") / frac("Ta2O5", "Ta"), "tantalite, per unit Ta")
    add("W", "Tungsten", price(p, "Tungsten") / frac("WO3", "W"), "concentrate, per unit W")
    add("Nb", "Niobium (Columbium)", price(p, "Niobium (Columbium)") / 0.65, "ferroniobium unit value, ASSUMED 65% Nb")
    add("Mn", "Manganese", price(p, "Manganese") * 100.0, "ore, per metric ton unit of Mn (1 mtu = 10 kg)")
    # ores and minerals, priced on gross weight
    add("Fe", "Iron Ore", price(p, "Iron Ore") / (1600 / 2600), "iron ore unit value on usable ore (62% Fe implied by the world totals)")
    add("Cr", "Chromium", price(p, "Chromium", "Chromite ore"), "chromite ore, gross weight")
    add("Ti", "Titanium Mineral Concentrates", price(p, "Titanium Mineral Concentrates", "Ilmenite, average unit value") / 0.50,
        "ilmenite unit value, ASSUMED 50% TiO2")
    add("Zr", "Zirconium", price(p, "Zirconium And Hafnium", "Premium grade"), "zircon, gross weight")
    add("C", "Graphite (Natural)", price(p, "Graphite (Natural)", "Flake"), "flake graphite, import unit value")
    add("F", "Fluorspar", price(p, "Fluorspar", "Aci"), "acid-grade fluorspar, import unit value")
    add("Ba", "Barite", price(p, "Barite"), "ground barite")
    add("Sr", "Strontium", price(p, "Strontium"), "celestite, import unit value")
    add("Br", "Bromine", price(p, "Bromine"), "import unit value")
    add("I", "Iodine", price(p, "Iodine"), "crude iodine, import unit value")
    add("K", "Potash", price(p, "Potash", "MOP"), "muriate of potash, per unit K2O")
    add("P", "Phosphate Rock", price(p, "Phosphate Rock"), "phosphate rock, f.o.b. mine")
    add("S", "Sulfur", price(p, "Sulfur"), "elemental sulfur, f.o.b.")
    add("N", "Nitrogen (Fixed)—Ammonia", price(p, "Nitrogen (Fixed)—Ammonia") / frac("NH3", "N"), "ammonia, Gulf Coast, per unit N")
    add("B", "Boron", price(p, "Boron"), "combined borate imports, gross weight")
    add("Sc", "", price(p, "Scandium", "Scandium oxide") / frac("Sc2O3", "Sc"), "scandium oxide, per unit Sc")
    add("Y", "", price(p, "Yttrium", "Y2O3") / frac("Y2O3", "Y"), "yttrium oxide, per unit Y")
    # sold locally: US unit values overstate the world average
    # Cement is left out on purpose: it is a processed material, not a calcium commodity, and at the
    # US mill value (the only price USGS gives) its 3.9 Gt would make calcium look like the most
    # valuable element in the table. Calcium is valued through lime and gypsum only.
    add("Ca", "Lime", price(p, "Lime", "Quicklime"), "US quicklime value at plant", True)
    add("Ca", "Gypsum", price(p, "Gypsum", "Crude"), "US crude gypsum, f.o.b. mine", True)
    # rare earth oxides, per unit metal
    for sym, com, oxide in [("La", "Lanthanum", "La2O3"), ("Ce", "Cerium", "CeO2"), ("Pr", "Praseodymium", "Pr6O11"),
                            ("Nd", "Neodymium", "Nd2O3"), ("Sm", "Samarium", "Sm2O3"), ("Eu", "Europium", "Eu2O3"),
                            ("Gd", "Gadolinium", "Gd2O3"), ("Tb", "Terbium", "Tb4O7"), ("Dy", "Dysprosium", "Dy2O3"),
                            ("Ho", "Holmium", "Ho2O3"), ("Er", "Erbium", "Er2O3"), ("Yb", "Ytterbium", "Yb2O3"),
                            ("Lu", "Lutetium", "Lu2O3")]:
        add(sym, "Rare Earths", price(p, com) / frac(oxide, sym), f"{com.lower()} oxide, per unit metal")
    return P


def main() -> None:
    p = load_prices()
    P = build(p)
    # Salt and soda ash need a custom pick, so they are added here rather than in build().
    # salt: four product types are priced; rock salt is used as the representative world price
    salt = p[p["Commodity"] == "Salt"]
    rock = salt[salt["Statistics_detail"].str.contains("ock salt", regex=False)]
    rock_price = float(str(rock["Value"].iloc[0]).replace(",", "")) if len(rock) == 1 else np.nan
    if np.isnan(rock_price):  # fall back: second-lowest of the four listed values
        vals = sorted(float(str(v).replace(",", "")) for v in salt["Value"])
        rock_price = vals[1]
    P[("Na", "Salt")] = (rock_price * frac("NaCl", "Na"), "US rock salt unit value, split with Cl by mass", True)
    P[("Cl", "Salt")] = (rock_price * frac("NaCl", "Cl"), "US rock salt unit value, split with Na by mass", True)
    soda = p[(p["Commodity"] == "Soda Ash") & (p["Unit"] == "dollars per metric ton")]
    P[("Na", "Soda Ash")] = (float(str(soda["Value"].iloc[0]).replace(",", "")), "US natural soda ash, f.o.b.", True)
    fesi = price(p, "Silicon", "Ferrosilicon, 75% silicon")

    c = pd.read_csv(DATA / "element_contributions.csv").fillna({"commodity": "", "series": ""})
    rows = []
    for r in c.itertuples():
        key = (r.symbol, r.commodity)
        if key not in P:
            continue
        usd_t, basis, local = P[key]
        if r.symbol == "Si" and r.series == "Ferrosilicon":
            usd_t, basis = fesi, "ferrosilicon 75%, per unit Si"
        # prices quoted per unit of contained element apply to element tonnes;
        # prices quoted on gross weight apply to the reported tonnes
        gross = r.symbol in {"Fe", "Cr", "Zr", "C", "F", "Ba", "Sr", "P", "B", "Ca", "K", "Ti"} or r.commodity in {"Salt", "Soda Ash"}
        if r.symbol in {"Na", "Cl"} and r.commodity == "Salt":
            qty = r.reported_tonnes  # price already split by mass fraction
        elif gross:
            qty = r.reported_tonnes
        else:
            qty = r.element_tonnes
        if pd.isna(qty) or pd.isna(usd_t):
            continue
        rows.append(dict(symbol=r.symbol, commodity=r.commodity or "(external figure)", series=r.series, quantity_t=qty,
                         quantity_is="reported commodity" if gross else "contained element",
                         usd_per_t=usd_t, value_usd=qty * usd_t, price_basis=basis, local_price=local,
                         element_t=r.element_tonnes))
    v = pd.DataFrame(rows)
    v.drop(columns="element_t").to_csv(DATA / "element_value_chains.csv", index=False)
    el = v.groupby("symbol").agg(value_usd=("value_usd", "sum"), valued_tonnes=("element_t", "sum"),
                                 local_price=("local_price", "any"),
                                 price_basis=("price_basis", lambda s: "; ".join(dict.fromkeys(s)))).reset_index()
    prod = pd.read_csv(DATA / "element_production.csv")[["Z", "symbol", "name", "tonnes"]]
    el = prod.merge(el, on="symbol", how="left")
    # Price per kg over the element that was valued. For calcium (lime and gypsum, not cement) and
    # magnesium (metal, not magnesite) that is less than the element's whole production.
    el["usd_per_kg_element"] = el["value_usd"] / el["valued_tonnes"] / 1e3
    el.to_csv(DATA / "element_value.csv", index=False)
    top = el.dropna(subset=["value_usd"]).sort_values("value_usd", ascending=False)
    print(f"elements valued: {len(top)}; total ${top.value_usd.sum()/1e12:.2f} trillion")
    print(top.head(15).assign(bn=lambda d: (d.value_usd / 1e9).round(1))[["symbol", "bn", "local_price"]].to_string(index=False))


if __name__ == "__main__":
    main()
