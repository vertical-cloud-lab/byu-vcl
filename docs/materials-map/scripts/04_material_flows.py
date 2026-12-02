"""What the world's man-made materials are made of, element by element.

Two views:
  flow   materials produced in one year (about 2024), from data/material_flows.csv plus
         derived rows for unbound aggregates and asphalt, plus the primary production of
         the other metals (from data/element_production.csv)
  stock  the in-use stock of man-made mass in 2020 (Elhacham et al. 2020, Nature 588:442,
         Extended Data Table 1: concrete 549, aggregates 386, bricks 92, asphalt 65,
         metals 39 and other 23 Gt)

Each material is turned into elements with a recipe from compositions.py. The largest
single uncertainty is what the world's aggregates are made of (carbonate rock or
silicate rock), which decides whether calcium or silicon comes second after oxygen.
So everything is computed twice and reported as a range:
  A  carbonate-rich: US crushed stone (70% limestone and dolomite) and US sand and
     gravel, in US proportions (USGS MCS 2026)
  B  silicate: all aggregates crust-like (CRC crustal abundance)
The central value takes aggregates with the world's carbonate share as estimated from
national statistics, in data/aggregates_rock_types_estimate.csv (the mean of A and B if
that file is missing). Every share is linear in the carbonate share, so the mean of A
and B is the same as aggregates that are 22% carbonate.

Outputs: data/material_flows_resolved.csv, data/element_share.csv, data/class_composition.csv,
         data/aggregate_sensitivity.csv (element shares of the flow for carbonate shares of
         aggregates from 0 to 70%)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import compositions as C
from elements import ELEMENTS

DATA = Path(__file__).resolve().parent.parent / "data"

# --- inputs for the derived rows -------------------------------------------------------
AGGREGATES_TOTAL_MT = 39_000  # GAIN, 2024 (via Indian Cement Review, 2025); UNEP (2019) gives 40-50 Gt
CONCRETE_AGG_SHARE = 1850 / 2300  # mass share of aggregates in concrete (compositions.R["concrete"])
ASPHALT_AGG_SHARE = 0.95  # [BIT] 5% bitumen

# Metals whose own primary production stands in for their flow into man-made materials
# (element_production.csv). Fe, Al and Cu have rows of their own in material_flows.csv;
# Mg and Ti use metal production instead of the ore figures (most Ti ore becomes pigment).
OTHER_METALS = ["Mn", "Cr", "Ni", "Sn", "Mo", "V", "Nb", "Co", "W", "Sb", "Bi", "Cd", "In", "Ga",
                "Ge", "Ta", "Re", "Hg", "Ag", "Au", "Pt", "Pd", "Rh", "Ru", "Ir", "Be"]
# Elements made mainly into materials (batteries, magnets, glass and ceramics, catalysts,
# electronics), counted at their primary production; most of their uses are not dissipative.
# Elements used mainly as fertiliser, fuel, process chemical or gas (N, P, K, S, Cl, Na, F, Br,
# I, H, noble gases, U, Sr, Ba, As) are left out beyond what the material recipes contain.
FUNCTIONAL = ["Li", "B", "Sc", "Y", "Zr", "La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm",
              "Yb", "Lu", "Se", "Te", "C"]
# Zinc and lead use refined metal, which includes metal recovered from scrap, as raw steel and
# aluminium do (lead is mostly recycled batteries: 13.6 Mt refined against 4.6 Mt mined).
ILZSG = "https://www.ilzsg.org/wp-content/uploads/3.PRESS%20RELEASES/ILZSG%20February%202026%20{}.pdf"
METAL_OVERRIDES_MT = {  # symbol: (Mt, year, basis, source, url)
    "Mg": (1.08, 2024, "magnesium metal, smelter production", "USGS MCS 2026", ""),
    "Ti": (0.38, 2024, "titanium sponge production", "USGS MCS 2026", ""),
    "Zn": (13.83, 2025, "refined zinc, primary and secondary", "ILZSG, February 2026", ILZSG.format("Zn")),
    "Pb": (13.63, 2025, "refined lead, primary and secondary", "ILZSG, February 2026", ILZSG.format("Pb"))}

# Elhacham et al. (2020) in-use stock, Gt, 2020; "other" split with Krausmann et al. (2018)
# 2015 stocks (wood 15, plastics 3, glass 3 Gt); the remaining 2 Gt are ASSUMED paper.
STOCK_GT = {"Concrete": 549, "Aggregates": 386, "Bricks": 92, "Asphalt": 65, "Metals": 39,
            "Other: wood": 23 * 15 / 23, "Other: plastics": 23 * 3 / 23, "Other: glass": 23 * 3 / 23,
            "Other: paper": 23 * 2 / 23}


X_A = 0.70 * 1500 / 2370  # scenario A's carbonate share: US crushed stone, 70% carbonate, of all US aggregates
EST = DATA / "aggregates_rock_types_estimate.csv"


def central_carbonate() -> float:
    """The carbonate share of the world's aggregates used for the central value."""
    if EST.exists():
        return float(pd.read_csv(EST).central.iloc[0])
    return X_A / 2


def recipes(scenario: str, carbonate: float | None = None) -> dict[str, dict[str, float]]:
    """Recipe book with the aggregates (and everything made from them) set by scenario.

    "A" and "B" are the two bounds above; any other scenario takes aggregates that are
    `carbonate` (a mass fraction) limestone and dolomite and the rest crust-like rock.
    Scenario A is the same as carbonate = 0.443 (0.70 x 1,500 / 2,370).
    """
    R = dict(C.R)
    if scenario == "B":
        R["aggregates"] = C.R["crust"]
    elif scenario != "A":
        R["aggregates"] = C.mix([(carbonate, C.R["limestone"]), (1 - carbonate, C.R["crust"])])
    R["concrete"] = C.mix([(300, R["cement"]), (150, R["water"]), (1850, R["aggregates"])])
    R["asphalt"] = C.mix([(0.05, R["bitumen"]), (0.95, R["aggregates"])])
    return R


def resolve_flows() -> pd.DataFrame:
    f = pd.read_csv(DATA / "material_flows.csv", dtype={"mt": str})
    f = f[f.mt.ne("PENDING")].reset_index(drop=True)
    f["mt"] = f.mt.astype(float)
    add: list[dict] = []
    concrete = f.loc[f.recipe.eq("concrete"), "mt"].sum()
    asphalt = f.loc[f.recipe.eq("asphalt"), "mt"].sum()
    if not f.recipe.eq("aggregates").any():
        unbound = AGGREGATES_TOTAL_MT - CONCRETE_AGG_SHARE * concrete - ASPHALT_AGG_SHARE * asphalt
        add.append(dict(level1="Construction minerals", level2="Aggregates",
                             material="Unbound aggregates (fill, road base, ballast)", mt=round(unbound), year=2024,
                             recipe="aggregates",
                             basis=f"DERIVED: {AGGREGATES_TOTAL_MT:,} Mt of aggregates (GAIN 2024) minus "
                                   f"{CONCRETE_AGG_SHARE:.1%} of concrete and {ASPHALT_AGG_SHARE:.0%} of asphalt",
                             source="Global Aggregates Information Network, via Indian Cement Review (2025)",
                             source_url="https://indiancementreview.com/2025/05/global-aggregates-production/"))
    el = pd.read_csv(DATA / "element_production.csv").set_index("symbol")
    for sym in OTHER_METALS:
        t = el.loc[sym, "tonnes"]
        if pd.notna(t):
            add.append(dict(level1="Metals", level2="Non-ferrous" if sym not in ("Mn", "Cr", "Ni", "Mo", "V", "Nb", "Co", "W")
                                 else "Alloying elements (mostly into steel)", material=el.loc[sym, "name"],
                                 mt=t / 1e6, year=int(el.loc[sym, "year"]), recipe=sym,
                                 basis="primary production of the element (element_production.csv)",
                                 source="see element_contributions.csv", source_url=""))
    for sym in FUNCTIONAL:
        t = el.loc[sym, "tonnes"]
        if pd.notna(t):
            add.append(dict(level1="Other materials", level2="Functional and specialty elements",
                            material="Natural graphite" if sym == "C" else el.loc[sym, "name"], mt=t / 1e6,
                            year=int(el.loc[sym, "year"]), recipe=sym,
                            basis="primary production of the element (element_production.csv)",
                            source="see element_contributions.csv", source_url=""))
    for sym, (mt, year, basis, source, url) in METAL_OVERRIDES_MT.items():
        add.append(dict(level1="Metals", level2="Non-ferrous", material=el.loc[sym, "name"], mt=mt, year=year,
                        recipe=sym, basis=basis, source=source, source_url=url))
    return pd.concat([f, pd.DataFrame(add)], ignore_index=True)


def element_table(rows: pd.DataFrame, R: dict, weight: str) -> pd.Series:
    out: dict[str, float] = {}
    for r in rows.itertuples():
        for e, x in R.get(r.recipe, {r.recipe: 1.0}).items():
            out[e] = out.get(e, 0.0) + getattr(r, weight) * x
    return pd.Series(out)


def main() -> None:
    flows = resolve_flows()
    flows.to_csv(DATA / "material_flows_resolved.csv", index=False)

    res = {}
    x_c = central_carbonate()
    for sc in ("A", "B", "C"):
        R = recipes(sc, x_c)
        res[f"flow_{sc}"] = element_table(flows, R, "mt") * 1e6  # tonnes
        # stock: the metals and "other" parts take the flow's own mix of those materials
        metals = flows[flows.level1.eq("Metals")]
        plast = flows[flows.level2.eq("Plastics")]
        R["_metals"] = C.norm(element_table(metals, R, "mt").to_dict())
        R["_plastics"] = C.norm(element_table(plast, R, "mt").to_dict())
        key = {"Concrete": "concrete", "Aggregates": "aggregates", "Bricks": "brick", "Asphalt": "asphalt",
               "Metals": "_metals", "Other: wood": "wood", "Other: plastics": "_plastics", "Other: glass": "glass",
               "Other: paper": "paper"}
        st = pd.DataFrame({"recipe": [key[k] for k in STOCK_GT], "gt": list(STOCK_GT.values())})
        res[f"stock_{sc}"] = element_table(st, R, "gt") * 1e9

        if sc == "A":  # what each class is made of (scenario A and B differ only for construction minerals)
            comp = {}
            for (l1,), g in flows.groupby(["level1"]):
                s = element_table(g, R, "mt")
                comp[l1] = s / s.sum()
            RB = recipes("B")
            g = flows[flows.level1.eq("Construction minerals")]
            s = element_table(g, RB, "mt")
            comp["Construction minerals (silicate aggregates)"] = s / s.sum()
            # the kind of material a parts catalog stocks: no construction minerals, bricks or tiles
            g = flows[~flows.level1.eq("Construction minerals") & ~flows.level2.isin(["Fired clay", "Ceramic tiles"])]
            s = element_table(g, R, "mt")
            comp["Engineered materials"] = s / s.sum()
        if sc == "C":  # construction minerals at the central carbonate share (runs after A)
            g = flows[flows.level1.eq("Construction minerals")]
            s = element_table(g, R, "mt")
            comp["Construction minerals (central)"] = s / s.sum()
    pd.DataFrame(comp).fillna(0).rename_axis("symbol").to_csv(DATA / "class_composition.csv")

    t = pd.DataFrame(res).fillna(0.0)
    t = t.rename(columns={"flow_C": "flow_central", "stock_C": "stock_central"})
    for v in ("flow", "stock"):
        for c in ("A", "B", "central"):
            t[f"{v}_share_{c}"] = t[f"{v}_{c}"] / t[f"{v}_{c}"].sum()
        t[f"{v}_share_min"] = t[[f"{v}_share_A", f"{v}_share_B"]].min(axis=1)
        t[f"{v}_share_max"] = t[[f"{v}_share_A", f"{v}_share_B"]].max(axis=1)
    z = {s: (zz, n) for zz, s, n, _ in ELEMENTS}
    t.insert(0, "Z", [z[s][0] for s in t.index])
    t.insert(1, "name", [z[s][1] for s in t.index])
    t = t.rename_axis("symbol").sort_values("flow_central", ascending=False)
    t.to_csv(DATA / "element_share.csv")

    # how the element shares of the flow move with the carbonate share of aggregates
    sweep = {}
    for x in np.round(np.arange(0, 0.701, 0.025), 3):
        s = element_table(flows, recipes("sweep", x), "mt")
        sweep[x] = s / s.sum()
    pd.DataFrame(sweep).T.rename_axis("carbonate_share_of_aggregates").fillna(0)[
        ["O", "Si", "Ca", "C", "Fe", "Al", "Mg", "Na", "K", "H"]].to_csv(DATA / "aggregate_sensitivity.csv")

    tot = flows.mt.sum()
    print(f"flow rows: {len(flows)}; total {tot/1e3:,.1f} Gt/yr")
    print(flows.groupby("level1").mt.sum().sort_values(ascending=False).map(lambda x: f"{x:,.0f} Mt").to_string())
    show = t.head(16)
    print(pd.DataFrame({
        "flow %": (show.flow_share_central * 100).round(2),
        "flow range": [f"{a*100:.1f}-{b*100:.1f}" for a, b in zip(show.flow_share_min, show.flow_share_max)],
        "stock %": (show.stock_share_central * 100).round(2),
        "stock range": [f"{a*100:.1f}-{b*100:.1f}" for a, b in zip(show.stock_share_min, show.stock_share_max)],
    }).to_string())
    print(f"elements present: {(t.flow_central > 0).sum()}")


if __name__ == "__main__":
    main()
