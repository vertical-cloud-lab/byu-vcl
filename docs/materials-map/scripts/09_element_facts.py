"""One row per element: every per-element number in the map, side by side.

This is the table view behind all the periodic-table figures: for each element, its share
of the yearly flow, of the in-use stock and of the engineered materials (everything but
construction minerals, bricks and tiles), its primary production, value and largest
producing country, and the catalog counts. Run it after 11_catalogs.py, which writes the
catalog counts.

Inputs : data/element_production.csv, data/element_value.csv, data/element_share.csv,
         data/class_composition.csv, data/catalog_element_availability.csv
Output : data/element_facts.csv
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from elements import CRITICAL_2025, NO_CONCENTRATION

DATA = Path(__file__).resolve().parent.parent / "data"


def main() -> None:
    p = pd.read_csv(DATA / "element_production.csv")
    out = p[["Z", "symbol", "name", "tonnes", "year", "confidence", "principal_commodity", "top1_country", "top1_share",
             "top3_share_sum", "hhi_min", "hhi_max", "note"]].rename(columns={
        "tonnes": "primary_production_t", "year": "production_year", "confidence": "production_confidence"})
    v = pd.read_csv(DATA / "element_value.csv")[["symbol", "value_usd", "valued_tonnes", "usd_per_kg_element", "local_price"]]
    s = pd.read_csv(DATA / "element_share.csv")[["symbol", "flow_central", "flow_share_central", "flow_share_min",
                                                 "flow_share_max", "stock_central", "stock_share_central",
                                                 "stock_share_min", "stock_share_max"]].rename(columns={
        "flow_central": "manmade_flow_t", "stock_central": "manmade_stock_t"})
    # USGS names only the United States for Ne, Kr and Xe and lumps every other producer into 'Other countries',
    # so the largest producer is unknown (as in the maps)
    out.loc[out.symbol.isin(NO_CONCENTRATION), ["top1_country", "top1_share", "top3_share_sum", "hhi_min", "hhi_max"]] = None
    out = out.merge(v, on="symbol", how="left").merge(s, on="symbol", how="left")
    eng = pd.read_csv(DATA / "class_composition.csv").set_index("symbol")["Engineered materials"]
    out["engineered_share"] = out.symbol.map(eng)  # share of the engineered materials' mass; blank if not modelled
    out["critical_mineral_us_2025"] = out.symbol.isin(CRITICAL_2025)
    av = DATA / "catalog_element_availability.csv"
    assert av.exists(), "run 11_catalogs.py first: it writes the catalog counts"
    a = pd.read_csv(av)
    keep = [c for c in a.columns if c != "name"]
    out = out.merge(a[keep], on="symbol", how="left")
    out.to_csv(DATA / "element_facts.csv", index=False)
    print(f"{len(out)} elements, {out.primary_production_t.notna().sum()} with production, "
          f"{out.manmade_flow_t.gt(0).sum()} in the man-made mass model")


if __name__ == "__main__":
    main()
