"""Angle: processed materials and stock supply (the McMaster view).

What the companies that sell stock material list, set against what the world makes.
Listings are counted from each seller's published XML sitemap (data/catalogs/, built by
scripts/catalog_census/). They count catalog entries, not sales or tonnes, so a share
of listings says how much variety a seller carries, not how much it ships.

Each seller is weighted equally: its listings are turned into shares first, and the
shares are averaged. Every seller is counted at one URL level, the one that is closest
to "one product" on its site (METAL_UNITS, PLASTIC_UNITS).

Inputs : data/catalogs/catalog_material_form_counts.csv, catalog_element_counts.csv,
         catalog_mcmaster_crosscheck.csv
Outputs: data/catalog_vs_tonnage.csv, data/catalog_forms.csv,
         data/catalog_element_availability.csv, figures/catalog_vs_tonnage.png,
         data/metal_forms_vs_listings.csv, figures/metal_forms_vs_listings.png
         (the last two also read data/forms.csv, the world split of each metal by form)
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style as S

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG = ROOT / "data", ROOT / "figures"
CAT = DATA / "catalogs"

# seller -> the unit_of_count prefix that is used for it
METAL_UNITS = {"Alro (metals)": "grade page", "Industrial Metal Supply": "category page",
               "Metal Supermarkets": "product page", "Metals Depot": "category page",
               "Ryerson (online store)": "category page"}
PLASTIC_UNITS = {"Boedeker Plastics": "SKU page", "Professional Plastics": "SKU page",
                 "Interstate Advanced Materials": "product page", "Alro (plastics)": "grade page",
                 "Plastics International": "material grade page", "Emco Industrial Plastics": "site page"}

METAL_GROUP = {"carbon steel": "Carbon and alloy steel", "alloy steel": "Carbon and alloy steel",
               "tool steel": "Carbon and alloy steel", "stainless steel": "Stainless steel",
               "aluminium": "Aluminium", "copper": "Copper and its alloys", "brass": "Copper and its alloys",
               "bronze": "Copper and its alloys",
               "copper / brass / bronze (Ryerson groups them)": "Copper and its alloys",
               "copper / brass (IMS groups them)": "Copper and its alloys", "cast iron": "Cast iron"}
# any other metal family -> "Other metals"; non-metal families are left out
MCMASTER_GROUP = {"Steel": "Carbon and alloy steel", "Stainless Steel": "Stainless steel", "Aluminum": "Aluminium",
                  "Copper": "Copper and its alloys", "Brass": "Copper and its alloys",
                  "Bronze": "Copper and its alloys", "Fillers": None}

# World tonnage, Mt. Sources: data/production.csv rows of the same name.
WORLD_METALS = {
    "Carbon and alloy steel": (1849 - 64.2, "crude steel 1,849 Mt (worldsteel, 2025) minus stainless"),
    "Stainless steel": (64.2, "stainless melt-shop production (worldstainless, 2025)"),
    "Aluminium": (116.2, "primary 73.8 + recycled 42.4 Mt (IAI, 2025)"),
    "Cast iron": (68.6, "grey 43.8 + ductile 24.8 Mt of castings (Soinski and Jakubus 2026, for 2021)"),
    "Copper and its alloys": (34.6, "refined copper plus direct-melt scrap (ICSG, 2025)"),
    "Other metals": (13.83 + 13.63 + 3.81 * 0.33 + 1.08 + 0.38 + 0.29,
                     "refined zinc 13.8 and lead 13.6 (ILZSG 2025); the 33% of nickel not used in stainless "
                     "(Nickel Institute); magnesium, titanium sponge and tin (USGS 2024)"),
}

PLASTIC_GROUP = {
    "HDPE": "Polyethylene (incl. UHMW)", "LDPE": "Polyethylene (incl. UHMW)", "UHMW-PE": "Polyethylene (incl. UHMW)",
    "polyethylene (unspecified)": "Polyethylene (incl. UHMW)", "polypropylene": "Polypropylene",
    "PVC / CPVC": "PVC", "PET / polyester (incl. PETG, PBT)": "PET and other polyesters",
    "polystyrene": "Polystyrene", "polyurethane": "Polyurethane",
    "phenolic / epoxy laminate (G10, FR4, GPO)": "Thermosets (laminates)",
    **{f: "Engineering and high-performance" for f in [
        "nylon (polyamide)", "acrylic (PMMA)", "acetal (POM)", "PTFE", "polycarbonate",
        "other fluoropolymer (PVDF/FEP/PFA/ETFE/ECTFE/PCTFE)", "PEEK", "ABS", "PEI (Ultem)", "PPO (Noryl)",
        "PAI (Torlon)", "polyimide", "polysulfones (PSU/PES/PPSU)", "PPS", "PBI", "PMP (TPX)",
        "PVC/acrylic alloy (Kydex, Boltaron)", "cellulosics"]},
}
# Plastics Europe, Plastics - the Fast Facts 2025: % of 430.9 Mt in 2024. The 10.2% that is
# recycled or bio-based is not split by polymer and is left out (shares renormalised).
WORLD_PLASTICS = {"Polyethylene (incl. UHMW)": 13.9 + 12.1, "Polypropylene": 19.0, "PVC": 12.8,
                  "Thermosets (laminates)": 8.3, "Engineering and high-performance": 7.1,
                  "PET and other polyesters": 6.2, "Polyurethane": 5.3, "Polystyrene": 5.1}

RESEARCH = {"American Elements": "AE", "Goodfellow": "GF", "Kurt J. Lesker": "KJL"}

# Forms, world against listings. A listing form maps to one world form; mesh and grating is
# made from wire and sheet, so it has no tonnage of its own.
FORM_ORDER = ["Sheet, plate, coil and foil", "Bar, rod and wire", "Tube and pipe", "Sections and extrusions",
              "Castings", "Mesh and grating"]
LISTING_FORM = {"sheet/plate": FORM_ORDER[0], "foil": FORM_ORDER[0], "bar": FORM_ORDER[1], "rod": FORM_ORDER[1],
                "wire": FORM_ORDER[1], "tube/pipe": FORM_ORDER[2], "angle/channel/beam": FORM_ORDER[3],
                "mesh": FORM_ORDER[5]}


def seller_shares(c: pd.DataFrame, units: dict[str, str], group: dict[str, str | None], default: str | None
                  ) -> pd.DataFrame:
    """Share of each group in each seller's classified listings (rows: group, cols: seller)."""
    out = {}
    for vendor, unit in units.items():
        g = c[(c.vendor == vendor) & c.unit_of_count.str.startswith(unit)]
        fam = g.material_family.map(lambda f: group.get(f, default))
        s = g.groupby(fam).n_listings.sum()
        out[vendor] = s / s.sum()
    return pd.DataFrame(out).fillna(0.0)


def metals(c: pd.DataFrame) -> pd.DataFrame:
    m = c[c.material_class.eq("metal")]
    sh = seller_shares(m, METAL_UNITS, METAL_GROUP, "Other metals")
    mc = pd.read_csv(CAT / "catalog_mcmaster_crosscheck.csv")
    mc = mc[mc.section.eq("Metals by material")]
    grp = mc.item.map(lambda i: MCMASTER_GROUP.get(i, "Other metals"))
    mcs = mc.groupby(grp).displayed_product_count.sum()
    mcs = mcs / mcs.sum()
    world = pd.Series({k: v for k, (v, _) in WORLD_METALS.items()})
    return pd.DataFrame({"panel": "Metals", "world_mt": world, "world_share": world / world.sum(),
                         "listing_share_mean": sh.mean(axis=1), "listing_share_min": sh.min(axis=1),
                         "listing_share_max": sh.max(axis=1), "mcmaster_share": mcs, "n_sellers": sh.shape[1],
                         "world_basis": pd.Series({k: b for k, (_, b) in WORLD_METALS.items()})}).fillna(
        {"mcmaster_share": 0.0})


def plastics(c: pd.DataFrame) -> pd.DataFrame:
    p = c[c.material_family.isin(PLASTIC_GROUP)]
    sh = seller_shares(p, PLASTIC_UNITS, PLASTIC_GROUP, None)
    world = pd.Series(WORLD_PLASTICS)
    return pd.DataFrame({"panel": "Plastics", "world_mt": world / 100 * 430.9, "world_share": world / world.sum(),
                         "listing_share_mean": sh.mean(axis=1), "listing_share_min": sh.min(axis=1),
                         "listing_share_max": sh.max(axis=1), "mcmaster_share": np.nan, "n_sellers": sh.shape[1],
                         "world_basis": "Plastics Europe, Fast Facts 2025 (2024 shares; recycled and bio-based "
                                        "plastics, 10.2%, not split by polymer and left out)"})


def seller_form_shares(c: pd.DataFrame, units: dict[str, str], cls: list[str]) -> pd.DataFrame:
    """Share of each form in each seller's listings whose form is known (rows: form, cols: seller)."""
    shares = {}
    for vendor, unit in units.items():
        g = c[(c.vendor == vendor) & c.unit_of_count.str.startswith(unit) & c.material_class.isin(cls)
              & ~c.form.isin(["unknown", "not in URL", "other"])]
        s = g.groupby("form").n_listings.sum()
        if s.sum() > 0:
            shares[vendor] = s / s.sum()
    return pd.DataFrame(shares).fillna(0.0)


def forms(c: pd.DataFrame) -> pd.DataFrame:
    """Share of listings by form, averaged over the sellers of each type."""
    rows = []
    for kind, units, cls in [("Metals stockists", METAL_UNITS, ["metal"]),
                             ("Plastics distributors", PLASTIC_UNITS, ["polymer"])]:
        d = seller_form_shares(c, units, cls)
        rows += [dict(seller_type=kind, form=f, share_mean=d.loc[f].mean(), share_min=d.loc[f].min(),
                      share_max=d.loc[f].max(), n_sellers=d.shape[1]) for f in d.index]
    g = c[(c.vendor == "Goodfellow") & c.unit_of_count.str.startswith("product page")
          & ~c.form.isin(["unknown", "not in URL", "other"])]
    s = g.groupby("form").n_listings.sum()
    rows += [dict(seller_type="Research supplier (Goodfellow)", form=f, share_mean=v / s.sum(), share_min=np.nan,
                  share_max=np.nan, n_sellers=1) for f, v in s.items()]
    return pd.DataFrame(rows).sort_values(["seller_type", "share_mean"], ascending=[True, False])


def metal_forms(c: pd.DataFrame) -> pd.DataFrame:
    """World output of steel, aluminium, copper and cast iron by form, against stockists' listings.

    Steel: worldsteel's 2017 split of hot-rolled products (long, flat, seamless tube). Sections
    take their 2014 share of long products, and welded tube (2014) moves from flat to tube,
    because it is made from flat products. Aluminium: AL Circle, 2024 demand. Copper: ICSG,
    2025 first use. Cast iron is all castings. Other metals (1.5% of the metal tonnage) have no
    world split by form and are left out.
    """
    f = pd.read_csv(DATA / "forms.csv", dtype={"year": str})
    f = f[f.split_type.eq("product_form") & f.region.eq("World")]

    def sh(material: str, year: str, *cats: str) -> float:
        return sum(float(f[(f.material == material) & (f.year == year) & (f.category == k)].share_pct.iloc[0])
                   for k in cats) / 100

    steel = WORLD_METALS["Carbon and alloy steel"][0] + WORLD_METALS["Stainless steel"][0]
    al, cu, ci = (WORLD_METALS[k][0] for k in ("Aluminium", "Copper and its alloys", "Cast iron"))
    long_, flat, seamless = (sh("Steel", "2017", k) for k in
                             ("Hot rolled long products", "Hot rolled flat products", "Seamless tubes (hot rolled)"))
    long14 = sh("Steel", "2014", "Concrete reinforcing bars (rebar)", "Wire rod", "Hot rolled bars other than rebar",
                "Light sections (<80 mm)", "Heavy sections (>=80 mm)", "Railway track material")
    sections = long_ * sh("Steel", "2014", "Light sections (<80 mm)", "Heavy sections (>=80 mm)") / long14
    welded = sh("Steel", "2014", "Welded tubes")
    world = pd.Series({
        FORM_ORDER[0]: steel * (flat - welded) + al * sh("Aluminium", "2024", "Flat-rolled products incl. foil")
        + cu * sh("Copper", "2025", "Plate, sheet and strip", "Foil"),
        FORM_ORDER[1]: steel * (long_ - sections) + al * sh("Aluminium", "2024", "Wire and cable")
        + cu * sh("Copper", "2025", "Wire", "Rods, bars and sections"),
        FORM_ORDER[2]: steel * (seamless + welded) + cu * sh("Copper", "2025", "Tube"),
        FORM_ORDER[3]: steel * sections + al * sh("Aluminium", "2024", "Extrusions"),
        FORM_ORDER[4]: al * sh("Aluminium", "2024", "Castings") + ci,
        FORM_ORDER[5]: 0.0})
    total = steel + al + cu + ci  # what the splits leave unassigned (about 1%) stays in the total
    d = seller_form_shares(c, METAL_UNITS, ["metal"])
    g = d.groupby(d.index.map(LISTING_FORM)).sum().reindex(FORM_ORDER).fillna(0.0)
    out = pd.DataFrame({"world_mt": world, "world_share": world / total, "listing_share_mean": g.mean(axis=1),
                        "listing_share_min": g.min(axis=1), "listing_share_max": g.max(axis=1),
                        "n_sellers": g.shape[1]}).rename_axis("form")
    out.loc["Not assigned to a form", ["world_mt", "world_share"]] = [total - world.sum(), 1 - world.sum() / total]
    return out


def plot_forms(t: pd.DataFrame) -> None:
    S.setup()
    t = t.drop("Not assigned to a form")
    fig, ax = plt.subplots(figsize=(11, 6.2))
    fig.subplots_adjust(left=0.25, right=0.95, top=0.76, bottom=0.17)
    fig.text(0.015, 0.97, "Metal forms: stockists list more tube and shapes, and no castings", fontsize=17,
             fontweight="bold", va="top")
    fig.text(0.015, 0.905, "Steel, aluminium, copper and cast iron by product form: share of world output by mass, "
             "against share of\nthe listings of five North American metals service centres. Line: range across the sellers.",
             fontsize=10.5, color=S.INK2, va="top")
    y = np.arange(len(t))
    for k, (col, lab, color) in enumerate([("world_share", "World output, by mass", S.SLOTS[0]),
                                           ("listing_share_mean", "Service centres' listings (mean of sellers)",
                                            S.SLOTS[1])]):
        yy = y - 0.2 + 0.4 * k
        v = t[col].to_numpy()
        ax.barh(yy, v, height=0.37, color=color, label=lab)
        end = np.maximum(v, t.listing_share_max.to_numpy()) if col == "listing_share_mean" else v
        for form, yi, vi, xi in zip(t.index, yy, v, end):
            txt = f"{vi:.0%}" if vi >= 0.01 else ("<1%" if vi > 0 else "none")
            if col == "world_share" and form == FORM_ORDER[5]:
                txt = "no tonnage of its own (made from wire and sheet)"
            ax.text(xi + 0.008, yi, txt, va="center", fontsize=8, color=S.INK2)
        if col == "listing_share_mean":
            ax.hlines(yy, t.listing_share_min, t.listing_share_max, color=S.INK, linewidth=1.0)
    ax.set_yticks(y, t.index, fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.6)
    ax.set_xticks([0, 0.2, 0.4, 0.6], ["0%", "20%", "40%", "60%"])
    S.tidy_axes(ax, "x")
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.31, 1.13), ncol=2, fontsize=9.5)
    fig.text(0.015, 0.015, "World: steel, worldsteel hot-rolled products 2017 (sections and welded tube from its 2014 "
             "detail); aluminium, AL Circle 2024; copper, ICSG 2025; cast iron, all castings.\nBar, rod and wire "
             "includes rebar and wire rod, 29% of steel, which go to fabricators and wire drawers rather than stockists."
             "\nListings: forms named in each seller's sitemap URLs, December 2026. Numbers: "
             "data/metal_forms_vs_listings.csv.", fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "metal_forms_vs_listings.png")
    plt.close(fig)


def availability() -> pd.DataFrame:
    e = pd.read_csv(CAT / "catalog_element_counts.csv")
    r = e[e.vendor.isin(RESEARCH) & e.as_pure_element.eq(True) & e.n_listings.gt(0)]
    pure = r.groupby("symbol").vendor.agg(lambda v: " ".join(sorted(RESEARCH[x] for x in v)))
    research_any = e[e.vendor_type.str.startswith("research") & e.n_listings.gt(0)].groupby("symbol").vendor.nunique()
    stock = e[e.vendor_type.str.startswith("metals") & e.n_listings.gt(0)].groupby("symbol").vendor.nunique()
    out = pd.DataFrame({"symbol": e.symbol.drop_duplicates()}).set_index("symbol")
    out["n_vendors"] = pure.str.split().str.len().reindex(out.index).fillna(0).astype(int)
    out["vendors_pure"] = pure.reindex(out.index).fillna("")
    out["n_research_vendors_any_form"] = research_any.reindex(out.index).fillna(0).astype(int)
    out["n_metal_stockists"] = stock.reindex(out.index).fillna(0).astype(int)
    return out.reset_index()


def plot(t: pd.DataFrame) -> None:
    S.setup()
    series = [("world_share", "World production, by mass", S.SLOTS[0]),
              ("listing_share_mean", "Stock sellers' listings (mean of sellers)", S.SLOTS[1]),
              ("mcmaster_share", "McMaster-Carr metals page, products", S.SLOTS[2])]
    fig, axes = plt.subplots(1, 2, figsize=(15, 7.4), gridspec_kw=dict(wspace=0.55))
    fig.subplots_adjust(left=0.15, right=0.97, top=0.80, bottom=0.14)
    fig.text(0.015, 0.97, "What stock sellers list is not what the world makes", fontsize=17, fontweight="bold",
             va="top")
    fig.text(0.015, 0.915, "Share of world production by mass, against share of the listings in stock sellers' "
             "online catalogs. Lines: range across sellers.", fontsize=10.5, color=S.INK2, va="top")
    for ax, (panel, g) in zip(axes, t.groupby("panel", sort=False)):
        g = g.sort_values("world_share", ascending=False)
        cols = [s for s in series if g[s[0]].notna().any()]
        h = 0.8 / len(cols)
        y = np.arange(len(g))
        for k, (col, lab, color) in enumerate(cols):
            yy = y - 0.4 + h * (k + 0.5)
            v = g[col].to_numpy()
            ax.barh(yy, v, height=h * 0.92, color=color, label=lab)
            # labels sit past the bar, or past the range line where there is one
            end = np.maximum(v, g.listing_share_max.to_numpy()) if col == "listing_share_mean" else v
            for yi, vi, xi in zip(yy, v, end):
                ax.text(xi + 0.012, yi, f"{vi:.0%}" if vi >= 0.01 else ("<1%" if vi > 0 else "0"), va="center",
                        fontsize=7.5, color=S.INK2)
            if col == "listing_share_mean":
                ax.hlines(yy, g.listing_share_min, g.listing_share_max, color=S.INK, linewidth=1.0)
        ax.set_yticks(y, g.index, fontsize=9.5)
        ax.invert_yaxis()
        ax.set_xlim(0, 1.0)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
        S.tidy_axes(ax, "x")
        ax.tick_params(axis="y", length=0)
        n = int(g.n_sellers.iloc[0])
        ax.set_title(f"{panel}: {n} {'North American metals service centres' if panel == 'Metals' else 'plastics distributors'}",
                     fontsize=12, loc="left")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in series]
    fig.legend(handles, [s[1] for s in series], loc="upper left", bbox_to_anchor=(0.015, 0.875), ncol=3,
               fontsize=9.5)
    fig.text(0.015, 0.015, "Listings: product or category URLs in each seller's XML sitemap (section 4b), December 2026 "
             "(data/catalogs/). Metals: Alro, Industrial Metal Supply, Metal Supermarkets, Metals Depot, Ryerson. "
             "Plastics: Boedeker, Professional Plastics,\nInterstate, Alro, Plastics International, Emco. McMaster-Carr: "
             "product counts shown on its public metals page, read once. World: worldsteel, worldstainless, IAI, ICSG, "
             "ILZSG (2025), castings 2021;\nPlastics Europe 2024 (recycled and bio-based plastics, 10% of the total, "
             "are not split by polymer and are left out). Sources for each row: data/catalog_vs_tonnage.csv.",
             fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "catalog_vs_tonnage.png")
    plt.close(fig)


def main() -> None:
    c = pd.read_csv(CAT / "catalog_material_form_counts.csv")
    t = pd.concat([metals(c), plastics(c)]).rename_axis("family")
    t.to_csv(DATA / "catalog_vs_tonnage.csv")
    plot(t)
    forms(c).to_csv(DATA / "catalog_forms.csv", index=False)
    mf = metal_forms(c)
    mf.to_csv(DATA / "metal_forms_vs_listings.csv")
    plot_forms(mf)
    a = availability()
    a.to_csv(DATA / "catalog_element_availability.csv", index=False)
    pd.set_option("display.width", 200)
    print((t.drop(columns=["world_basis"]).round(3)).to_string())
    print(mf.round(3).to_string())
    print(f"pure element from >=1 research supplier: {(a.n_vendors >= 1).sum()}, all three: {(a.n_vendors == 3).sum()}, "
          f"any form incl. compounds: {(a.n_research_vendors_any_form >= 1).sum()}, "
          f"at metals stockists: {(a.n_metal_stockists >= 1).sum()}")


if __name__ == "__main__":
    main()
