"""Tidy the USGS Mineral Commodity Summaries 2026 data release.

Input  : data/raw/usgs/MCS2026_Commodities_Data.csv
         (U.S. Geological Survey, 2026, doi:10.5066/P1WKQ63T, public domain)
Outputs: data/usgs_world_totals.csv        one row per world production series
         data/usgs_country_production.csv  country rows behind those series
         data/usgs_concentration.csv       top-country share and HHI per series

Every value is converted to metric tonnes of whatever the series measures.
What it measures (gross ore weight, contained metal, oxide equivalent) differs
by commodity and is recorded separately in data/usgs_basis.csv.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
RAW = DATA / "raw" / "usgs" / "MCS2026_Commodities_Data.csv"

# Tonnes per unit of the "Unit" column. Gas volumes are converted with the
# density of the gas at 15 degrees C and 101.325 kPa, the USGS helium basis.
T_PER_UNIT = {
    "metric tons": 1.0,
    "thousand metric tons": 1e3,
    "thousand metric dry tons": 1e3,
    "million metric tons": 1e6,
    "kilograms": 1e-3,
    "million carats": 0.2,  # 1 carat = 0.2 g
    "thousands of carats": 2e-4,
}
GAS_KG_PER_M3 = {  # ideal gas at 15 C, 101.325 kPa: M / 23.645 L/mol
    "Helium": 4.0026 / 23.645,
    "Neon": 20.180 / 23.645,
    "Krypton": 83.798 / 23.645,
    "Xenon": 131.293 / 23.645,
}

MISSING = {"W", "XX", "NA", "nan", ""}


def parse_value(raw: object) -> tuple[float, str]:
    """Return (number, flag). Flags: '' ok, 'zero', 'withheld', 'range', 'lt_half'."""
    s = str(raw).strip()
    if s in MISSING:
        return np.nan, "withheld" if s == "W" else "missing"
    if s in {"—", "-", "–"}:
        return 0.0, "zero"
    if s == "s":  # USGS: less than half a unit
        return 0.0, "lt_half"
    m = re.fullmatch(r"([\d,\.]+)\s*[-–]\s*([\d,\.]+)", s)
    if m:
        lo, hi = (float(x.replace(",", "")) for x in m.groups())
        return (lo + hi) / 2, "range"
    try:
        return float(s.replace(",", "")), ""
    except ValueError:
        return np.nan, "unparsed"


def to_tonnes(value: float, unit: str, commodity: str) -> float:
    unit = unit.strip()
    if unit in T_PER_UNIT:
        return value * T_PER_UNIT[unit]
    if unit == "million cubic meters":  # helium
        return value * 1e6 * GAS_KG_PER_M3[commodity] / 1e3
    if unit == "million liters":  # neon, krypton, xenon
        return value * 1e6 * 1e-3 * GAS_KG_PER_M3[commodity] / 1e3
    return np.nan


# Some country rows carry a qualifier in the series name ("Mine production: crude").
# They belong to the commodity's main table, so they are folded back into it and the
# qualifier is kept in the `variant` column. Listed per chapter because other chapters
# (clays, iron ore, silicon, soda ash) use the same syntax for genuinely separate series.
FOLD_VARIANTS = {
    "BORON": "Production—All forms",
    "DIATOMITE": "Mine production",
    "FELDSPAR AND NEPHELINE SYENITE": "Mine production",
    "IRON OXIDE PIGMENTS": "Mine production",
    "KYANITE AND RELATED MINERALS": "Mine production",
    "LIME": "Production",
    "MERCURY": "Mine production",
    "SELENIUM": "Refinery production",
    "TALC AND PYROPHYLLITE": "Mine production",
    "TELLURIUM": "Refinery production",
}


def base_detail(detail: str) -> str:
    """'Mine production: rounded' and 'Mine production' are the same series."""
    d = re.sub(r"[:,]\s*rounded\s*$", "", detail.strip(), flags=re.I)
    d = re.sub(r"\s+", " ", d)
    # "Mine production: Ilmenite" and "...: ilmenite" differ only by case
    return re.sub(r"(: )([A-Z])(?=[a-z])", lambda m: m.group(1) + m.group(2).lower(), d)


def main() -> None:
    df = pd.read_csv(RAW, encoding="cp1252", low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    df["Unit"] = df["Unit"].astype(str).str.strip()
    w = df[df["Section"].str.startswith("World") & (df["Statistics"] == "Production")].copy()
    w["Year"] = w["Year"].astype(str)
    w = w[w["Year"].isin(["2024", "2025"])]
    w["variant"] = w["Statistics_detail"].map(base_detail)
    w["series"] = [FOLD_VARIANTS.get(ch, v) for ch, v in zip(w["MCS chapter"], w["variant"])]
    parsed = w["Value"].map(parse_value)
    w["value"] = [p[0] for p in parsed]
    w["flag"] = [p[1] for p in parsed]
    w["tonnes"] = [to_tonnes(v, u, c) for v, u, c in zip(w["value"], w["Unit"], w["Commodity"])]
    w["Country"] = w["Country"].str.replace("\x92", "'").str.strip()

    key = ["MCS chapter", "Commodity", "series", "Unit"]
    is_total = w["Country"].eq("World total")

    # --- world totals -------------------------------------------------------
    rows = []
    for k, g in w.groupby(key, sort=True):
        rec = dict(zip(["chapter", "commodity", "series", "unit"], k))
        for yr in ("2024", "2025"):
            gy = g[g["Year"] == yr]
            tot = gy[gy["Country"] == "World total"]
            listed = gy[~gy["Country"].isin(["World total"])]
            rec[f"world_total_{yr}"] = tot["value"].iloc[0] if len(tot) else np.nan
            rec[f"world_tonnes_{yr}"] = tot["tonnes"].iloc[0] if len(tot) else np.nan
            rec[f"sum_listed_tonnes_{yr}"] = listed["tonnes"].sum(min_count=1)
            rec[f"n_withheld_{yr}"] = int((listed["flag"] == "withheld").sum())
        tot24 = g[(g["Year"] == "2024") & (g["Country"] == "World total")]
        rec["world_total_note"] = tot24["Notes"].iloc[0] if len(tot24) and isinstance(tot24["Notes"].iloc[0], str) else ""
        rec["n_countries_listed"] = g.loc[~g["Country"].isin(["World total", "Other countries"]), "Country"].nunique()
        rows.append(rec)
    totals = pd.DataFrame(rows)
    totals.to_csv(DATA / "usgs_world_totals.csv", index=False)

    # --- country rows -------------------------------------------------------
    c = w[~is_total].rename(columns={"MCS chapter": "chapter", "Commodity": "commodity", "Country": "country",
                                      "Year": "year", "Unit": "unit", "Value": "value_raw"})
    c = c[["chapter", "commodity", "series", "variant", "country", "year", "value_raw", "value", "flag", "unit", "tonnes"]]
    c.to_csv(DATA / "usgs_country_production.csv", index=False)

    # --- concentration ------------------------------------------------------
    conc = []
    for (chapter, commodity, series, unit), g in w.groupby(key, sort=True):
        for yr in ("2024", "2025"):
            gy = g[g["Year"] == yr]
            listed = gy[~gy["Country"].isin(["World total", "Other countries"])].dropna(subset=["tonnes"])
            other = gy[gy["Country"] == "Other countries"]["tonnes"].sum()
            tot = gy[gy["Country"] == "World total"]["tonnes"]
            denom = tot.iloc[0] if len(tot) and pd.notna(tot.iloc[0]) and tot.iloc[0] > 0 else listed["tonnes"].sum() + other
            if not denom or np.isnan(denom) or listed.empty:
                continue
            s = (listed.groupby("Country")["tonnes"].sum() / denom).sort_values(ascending=False)
            other_share = max(0.0, 1.0 - s.sum())
            hhi_min = float((s**2).sum())  # "other" treated as many tiny producers
            hhi_max = hhi_min + other_share**2  # "other" treated as one producer
            top = s.head(3)
            conc.append({
                "chapter": chapter, "commodity": commodity, "series": series, "year": yr,
                "denominator": "world total" if len(tot) and pd.notna(tot.iloc[0]) and tot.iloc[0] > 0 else "sum of listed rows",
                "top1_country": top.index[0], "top1_share": round(float(top.iloc[0]), 4),
                "top2_country": top.index[1] if len(top) > 1 else "", "top2_share": round(float(top.iloc[1]), 4) if len(top) > 1 else np.nan,
                "top3_country": top.index[2] if len(top) > 2 else "", "top3_share": round(float(top.iloc[2]), 4) if len(top) > 2 else np.nan,
                "top3_share_sum": round(float(top.sum()), 4),
                "other_or_unlisted_share": round(other_share, 4),
                "hhi_min": round(hhi_min, 4), "hhi_max": round(hhi_max, 4),
                "n_countries_listed": int((s > 0).sum()),
            })
    pd.DataFrame(conc).to_csv(DATA / "usgs_concentration.csv", index=False)

    print(f"world series: {len(totals)}  with a 2024 world total: {totals['world_tonnes_2024'].notna().sum()}")
    print(f"country rows: {len(c)}  concentration rows: {len(conc)}")


if __name__ == "__main__":
    main()
