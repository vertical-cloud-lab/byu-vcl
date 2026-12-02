"""Angle: mined and raw materials. How much of what is made comes from recycled material.

For each material with a world figure, the share of a year's output made from scrap or
recovered material. The shares are read from rows of data/production.csv and
data/forms.csv, each of which carries its source and a quote; the source_rows column of
the output names them. Steel's share is the Bureau of International Recycling's (BIR)
estimate of recycled steel used each year, checked against BIR's verified country data,
a mass balance (crude steel minus all the pig iron and direct reduced iron made, a lower
bound) and the electric-arc-furnace share.

The tonnage-weighted total for the engineered materials (everything but construction
minerals, bricks and tiles) applies each share to that material's mass in
data/material_flows_resolved.csv. Materials without a usable world figure (wood, cast
iron, cotton and the rest) count as none recycled, which understates the total. It is
written to the output with UNEP's figure for everything the economy uses.

Inputs : data/production.csv, data/forms.csv, data/material_flows_resolved.csv
Outputs: data/recycled_content.csv, figures/recycled_content.png
"""

from __future__ import annotations

import math
import re
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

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
    out = r.iloc[0].copy()
    out["ref"] = f"production.csv: {material} ({year}, {region}" + (f", {value_mt:g} Mt)" if value_mt is not None else ")")
    return out


def frow(material: str, category: str, year: str, region: str = "World") -> pd.Series:
    r = F[F.material.eq(material) & F.category.eq(category) & F.year.eq(year) & F.region.eq(region)]
    assert len(r) == 1, (material, category)
    out = r.iloc[0].copy()
    out["ref"] = f"forms.csv: {material} / {category} ({year}, {region})"
    return out


def mt(r: pd.Series) -> float:
    return float(r.value_Mt) if "value_Mt" in r and pd.notna(r.value_Mt) else float(r.tonnage_Mt)


def table() -> tuple[pd.DataFrame, dict]:
    rows, facts = [], {}

    def add(label, cls, rec, tot, share, year, region, measure, src, flows=None, note=""):
        rows.append(dict(material=label, cls=cls, recycled_mt=rec, total_mt=tot, share=share, year=year, region=region,
                         measure=measure, flows_rows=flows or "", note=note,
                         source_rows=" | ".join(s.ref for s in src),
                         source_url=" | ".join(dict.fromkeys(s.source_url for s in src)),
                         source_quote=" | ".join(dict.fromkeys(s.source_quote for s in src))))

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
    dm = mt(cu) - mt(cr)  # direct melt, derived: total use less refined output
    rec = mt(cs) + dm
    add("Copper", "Metals", rec, mt(cu), rec / mt(cu), "2025", "World",
        "refined copper made from scrap, plus scrap melted directly by fabricators taken as total copper use less refined "
        f"output (about {dm:.1f} Mt, {dm / mt(cu):.0%} of use; derived, not published), as a share of total copper use",
        [cs, cr, cu],
        "Copper (refined); Copper (scrap melted directly by fabricators)")
    br, bc = prow("Recycled steel (steel scrap) used in steelmaking", "2024"), prow("Crude steel (as cited by BIR)", "2024")
    bk = prow("Recycled steel used in steelmaking, BIR's seven key countries and regions", "2024",
              region="BIR key countries and regions")
    kc = float(re.search(r"was ([\d,.]+) Mt", bk.scope_definition).group(1).replace(",", ""))  # their crude steel
    cover = float(re.search(r"around (\d+)% of global steelmaking", bk.source_quote).group(1)) / 100
    st, pi, dri = prow("Crude steel", "2025"), prow("Pig iron", "2025"), prow("Direct reduced iron (DRI)", "2025")
    eaf = frow("Steel", "Electric arc furnace", "2025")
    fl = pd.read_csv(DATA / "material_flows_resolved.csv")
    alloy = fl[fl.level2.eq("Alloying elements (mostly into steel)")].mt.sum()
    lb = (mt(st) - mt(pi) - mt(dri)) / mt(st)
    lb_floor = math.floor(lb * 1000) / 1000  # a lower bound: round down
    rest = (mt(br) - mt(bk)) / (mt(bc) - kc)  # what BIR's world figure implies outside its key countries
    facts.update(steel_bir=mt(br), steel_bir_crude=mt(bc), steel_key=mt(bk), steel_key_crude=kc,
                 steel_key_world=kc / mt(bc), steel_cover=cover, steel_rest=rest, steel_rest_mt=mt(br) - mt(bk),
                 steel_rest_crude=mt(bc) - kc, steel_lb=lb_floor, steel_lb_mt=math.floor(mt(st) - mt(pi) - mt(dri)),
                 steel_crude25=mt(st), pig=mt(pi), dri=mt(dri), alloy=alloy, eaf=float(eaf.share_pct) / 100,
                 steel_year_bir=br.year, steel_year_balance=st.year)
    add("Steel", "Metals", mt(br), mt(bc), mt(br) / mt(bc), "2024", "World",
        f"recycled steel used in steelmaking each year (BIR's rounded estimate, 'some {mt(br):.0f} million tonnes'), "
        "against 2024 crude steel as BIR cites it", [br, bc, bk, st, pi, dri, eaf], "Steel (raw steel)",
        f"Checks: BIR's seven key countries and regions, with {kc:,.1f} Mt of crude steel ({kc / mt(bc):.0%} of the "
        f"world's), used {mt(bk):.1f} Mt ({mt(bk) / kc:.1%}); BIR says its verified data cover around {cover:.0%} of "
        f"world steelmaking. Its world figure implies {mt(br) - mt(bk):.1f} Mt in the other {mt(bc) - kc:.1f} Mt of "
        f"crude steel ({rest:.0%}). A mass balance, crude steel ({mt(st):,.0f} Mt, {st.year}) minus all the pig iron "
        f"({mt(pi):,.0f} Mt) and direct reduced iron ({mt(dri):,.0f} Mt) made, gives at least {lb_floor:.1%}, for "
        f"reasons from general steelmaking practice, not sourced here: steelmaking loses more metal to slag and dust "
        f"than the alloying elements add (about {alloy:.0f} Mt), pig iron and DRI carry carbon, silicon and gangue "
        f"that do not end up in steel, and some pig iron goes to foundries. {float(eaf.share_pct):.1f}% of crude "
        f"steel is made in electric arc furnaces (worldsteel, {eaf.year}).")
    gc, gt = frow("Glass", "Cullet (recycled glass) in batch", "2014"), prow("Glass, all types (container, flat, tableware, other incl. fibres)", "2014")
    gh = prow("Glass recycled (cullet)", "2014")
    gh_pct = re.search(r"only (\d+)% of the total glass", gh.source_quote).group(1)
    add("Glass", "Ceramics and glass", mt(gc), mt(gt), mt(gc) / mt(gt), "2014", "World",
        f"cullet in the glass batch as a share of the glass made (Westbroek et al.'s 2014 flow analysis, whose "
        f"{mt(gt):.0f} Mt is the glass total used here); Harder 2018 puts recycling at {mt(gh):.0f} Mt, {gh_pct}% of "
        "glass produced", [gc, gt, gh], "Glass (container, flat, tableware, fibre)")
    pb = frow("Lead (refined)", "Secondary (recycled) raw materials", "2025")
    pl = prow("Refined lead", "2025")
    add("Lead", "Metals", mt(pb), mt(pl), float(pb.share_pct) / 100, "2025", "World",
        "refined lead produced from secondary (recycled) raw materials", [pb, pl], "Lead")
    zn = frow("Zinc", "Secondary (recycled) share of refined zinc production", "2023")
    add("Zinc", "Metals", np.nan, np.nan, float(zn.share_pct) / 100, "2023", "World",
        "refined zinc produced from secondary material (scrap, EAF dust, galvanizing residues); zinc remelted from "
        "sheet and die castings is not counted", [zn], "Zinc")
    pr, pa_, sf = (frow("Polyester fibre", "Recycled PET (rPET)", "2024"), frow("Polyamide (nylon) fibre", "Recycled polyamide", "2024"),
                   prow("Synthetic fibres, all (polyester, polyamide, PP, acrylic, elastane)", "2024"))
    rp_ = prow("Polyester fibre, recycled (mostly from PET bottles)", "2024")
    bt = frow("Textile fibres (all types), by recycled content",
              "Recycled polyester from PET bottles (share of total fibre production)", "2024")
    rec = mt(rp_) + mt(pa_)
    add("Synthetic fibres", "Polymers", rec, mt(sf), rec / mt(sf), "2024", "World",
        "recycled polyester (mostly from PET bottles) plus recycled polyamide, as a share of all synthetic fibre; "
        "Plastics Europe's total, and so its recyclate, leaves out polyester, polyamide and acrylic fibres",
        [rp_, pr, bt, pa_, sf],
        "Synthetic fibres (polyester, nylon, acrylic)")
    mc, mm = (frow("Man-made cellulosic fibres, by recycled content", "Recycled feedstock (e.g. textile waste pulp)", "2024"),
              prow("Man-made cellulosic fibres (MMCF), all", "2024", 8.4))
    add("Man-made cellulosic fibres", "Bio-based", mt(mc), mt(mm), float(mc.share_pct) / 100, "2024", "World",
        "man-made cellulosic fibres (viscose, lyocell and the like) made from recycled feedstock such as pulp from "
        "textile waste", [mc, mm], "Man-made cellulosic fibres (viscose, lyocell, acetate)")
    pm, pc = prow("Plastics, mechanically recycled (post-consumer)", "2024"), prow("Plastics, chemically recycled (post-consumer)", "2024")
    pt = prow("Plastics (all polymers, Plastics Europe scope)", "2024", 430.9)
    rec = mt(pm) + mt(pc)
    add("Plastics", "Polymers", rec, mt(pt), rec / mt(pt), "2024", "World",
        "post-consumer recyclate, mechanical plus chemical, as a share of plastics production (pre-consumer recyclate "
        "not counted)", [pm, pc, pt], "Plastics (all)")
    ag = prow("Aggregates - production, EU-27+UK+EFTA", "2024", region="EU-27+UK+EFTA")
    toks = ag.source_quote.split()
    rec, manuf = float(toks[-2].replace(",", "")), float(toks[-3].replace(",", ""))  # Recycled, Manufactured columns
    add("Aggregates", "Construction minerals", rec, mt(ag), rec / mt(ag), "2024", "EU-27, UK and EFTA",
        f"recycled aggregates as a share of all aggregates produced (manufactured aggregates, {manuf:.0f} Mt, not "
        "counted); shown only, not in the engineered total", [ag])
    return pd.DataFrame(rows), facts


def tally(t: pd.DataFrame) -> dict:
    """Recycled feedstock in the engineered materials, their total mass, and the mass with a figure, Mt."""
    f = pd.read_csv(DATA / "material_flows_resolved.csv")
    eng = f[~f.level1.eq("Construction minerals") & ~f.level2.isin(["Fired clay", "Ceramic tiles"])]
    mass = {r.material: r.mt for r in eng.itertuples()}
    mass["Plastics (all)"] = eng[eng.level2.eq("Plastics")].mt.sum()
    rec = covered = 0.0
    for r in t[t.flows_rows.ne("")].itertuples():
        m = sum(mass[k] for k in r.flows_rows.split("; "))
        rec += r.share * m
        covered += m
    return dict(rec=rec, eng=eng.mt.sum(), covered=covered, steel=mass["Steel (raw steel)"])


def main() -> None:
    S.setup()
    t, k = table()
    tl = tally(t)
    rec, eng_mt = tl["rec"], tl["eng"]
    none_mt = eng_mt - tl["covered"]
    steel_share = float(t.loc[t.material.eq("Steel"), "share"].iloc[0])
    key_rate = k["steel_key"] / k["steel_key_crude"]
    rec_alt = rec - (steel_share - key_rate) * tl["steel"]  # steel at the key countries' rate instead
    gro = prow("Global material flows 2019: extraction, recycling, total input", "2019")
    gro_rec = float(re.search(r"recycling ([\d.]+) Gt", gro.scope_definition).group(1))
    gro_tot = float(re.search(r"consumption ([\d.]+) Gt", gro.scope_definition).group(1))
    totals = pd.DataFrame([
        dict(material="Engineered materials, tonnage-weighted", cls="Total", recycled_mt=rec, total_mt=eng_mt,
             share=rec / eng_mt, year="about 2024", region="World",
             measure="each share in this table applied to that material's yearly mass in material_flows_resolved.csv, over "
                     "everything but construction minerals, bricks and tiles; materials without a usable world figure "
                     f"({none_mt:.0f} Mt) count as none recycled", flows_rows="",
             note=f"With steel at the rate of BIR's key countries ({key_rate:.1%}) instead of BIR's world estimate, the "
                  f"total is {rec_alt:.0f} Mt ({rec_alt / eng_mt:.1%}).",
             source_rows="this table; material_flows_resolved.csv", source_url="", source_quote=""),
        dict(material="All materials the economy uses (UNEP GRO 2024)", cls="Total", recycled_mt=gro_rec * 1e3,
             total_mt=gro_tot * 1e3, share=gro_rec / gro_tot, year="2019", region="World",
             measure="recycled and recovered resources as a share of all materials consumed, fuels, food and feed included",
             flows_rows="", note="", source_rows=gro.ref, source_url=gro.source_url, source_quote=gro.source_quote)])
    pd.concat([t, totals], ignore_index=True).to_csv(DATA / "recycled_content.csv", index=False)
    print(f"engineered: {rec:.0f} Mt of {eng_mt:.0f} Mt = {rec / eng_mt:.1%}; with steel at {key_rate:.1%}: "
          f"{rec_alt:.0f} Mt = {rec_alt / eng_mt:.1%}; no figure: {none_mt:.0f} Mt")

    t = t.sort_values("share", ascending=True).reset_index(drop=True)
    tops = [("All materials the economy uses, 2019 ²", gro_rec / gro_tot, f"{gro_rec:.1f} of {gro_tot:.1f} Gt"),
            ("Engineered materials ¹", rec / eng_mt, f"{rec / 1e3:.1f} of {eng_mt / 1e3:.1f} Gt")]
    n = len(t)
    fig, ax = plt.subplots(figsize=(13, 8.2))
    fig.subplots_adjust(left=0.24, right=0.97, top=0.815, bottom=0.2)
    fig.text(0.015, 0.967, "About a quarter of engineered material is made from scrap or recovered material",
             fontsize=17, fontweight="bold", va="top")
    sub = ("Share of a year's output made from recycled feedstock, for each material with a figure (latest year; world "
           "unless marked). Across all the material the economy uses, fuels, food and feed included, it is "
           f"{gro_rec / gro_tot:.0%}. Plastics count post-consumer recyclate only; aluminium and zinc include "
           "manufacturing scrap or residues.")
    fig.text(0.015, 0.912, textwrap.fill(sub, 174), fontsize=10.5, color=S.INK2, va="top")
    ax.set_xlim(0, 0.84)
    ax.set_ylim(-0.7, n + 2.4)
    pct = lambda v: f"{v:.1%}" if v < 0.02 else f"{v:.0%}"
    for i, r in t.iterrows():
        ax.barh(i, r.share, height=0.62, color=CLASS_COLOR[r.cls], zorder=3)
        if np.isfinite(r.total_mt):
            fmt = lambda v, tot=r.total_mt: f"{v:.2f}" if v < 1 else (f"{v:.1f}" if tot < 100 else f"{v:,.0f}")
            txt = f"{pct(r.share)} · {fmt(r.recycled_mt)} of {fmt(r.total_mt)} Mt"
        else:
            txt = pct(r.share)
        txt += " ³" if r.material == "Steel" else ""
        ax.text(r.share + 0.008, i, txt, va="center_baseline", fontsize=9.5, color=S.INK, zorder=4)
    for j, (lab, share, amt) in enumerate(tops):
        y = n + 0.7 + j
        ax.barh(y, share, height=0.62, color=TOTAL_COLOR, zorder=3)
        ax.text(share + 0.008, y, f"{share:.0%} · {amt}", va="center_baseline", fontsize=9.5, color=S.INK, zorder=4)
    base = {"Paper and paperboard": "Paper (share of fibre input)"}
    short = {"EU-27, UK and EFTA": "EU, UK, EFTA"}

    def label(r) -> str:
        out = base.get(r.material, r.material)
        if r.region != "World":
            out += f" ({short.get(r.region, r.region)})"
        if int(r.year) < 2024:  # older than most rows: say so
            out += f" ({r.year})"
        return out

    labels = [label(r) for r in t.itertuples()] + [lab for lab, _, _ in tops]
    ax.set_yticks(list(range(n)) + [n + 0.7 + j for j in range(len(tops))], labels, fontsize=10)
    ax.tick_params(axis="y", length=0)
    ax.set_xticks(np.arange(0, 0.71, 0.1), [f"{v:.0%}" for v in np.arange(0, 0.71, 0.1)])
    S.tidy_axes(ax, "x")
    handles = [Patch(facecolor=CLASS_COLOR[c], label=CLASS_LABEL.get(c, c)) for c in CLASS_COLOR if c in set(t.cls)]
    handles.append(Patch(facecolor=TOTAL_COLOR, label="Totals"))
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(handles), frameon=False, fontsize=9.5,
              handlelength=1.1, handletextpad=0.5, columnspacing=1.5, borderaxespad=0.3)
    foot = (f"¹ Shares applied to the {eng_mt / 1e3:.1f} Gt of engineered materials (everything but construction "
            f"minerals, bricks and tiles; section 1a), counting materials without a usable world figure "
            f"({none_mt / 1e3:.1f} Gt: wood, cast iron, cotton and the rest) as none recycled. With steel at the rate of "
            f"BIR's key countries, {rec_alt / eng_mt:.0%}. ² UNEP IRP Global Resources Outlook 2024: recycled and "
            f"recovered resources, {gro_rec:.1f} of the {gro_tot:.1f} Gt consumed. ³ Bureau of International Recycling "
            f"(BIR): some {k['steel_bir']:,.0f} Mt of recycled steel used each year, against {k['steel_bir_crude']:,.0f} Mt "
            f"of crude steel in {k['steel_year_bir']}. Its seven key countries and regions, with "
            f"{k['steel_key_world']:.0%} of world crude steel, used {key_rate:.0%} ({k['steel_key']:,.0f} of "
            f"{k['steel_key_crude']:,.0f} Mt); BIR says its verified data cover around {k['steel_cover']:.0%} of world "
            f"steelmaking. Its world figure implies {k['steel_rest']:.0%} in the rest of the world. A mass balance "
            f"({k['steel_year_balance']} crude steel minus all the pig iron and DRI made; worldsteel) gives at least "
            f"{k['steel_lb']:.1%}. {k['eaf']:.0%} of {k['steel_year_balance']} crude steel was made in electric arc "
            "furnaces. Sources: ILZSG (lead, zinc), FAO (paper), IAI (aluminium), BIR and worldsteel (steel), ICSG "
            "(copper; scrap melted directly is total use less refined output), Westbroek et al. 2021 (glass), Textile "
            "Exchange (fibres), Plastics Europe, Aggregates Europe. Numbers and quotes: data/recycled_content.csv.")
    fig.text(0.015, 0.012, textwrap.fill(foot, 236), fontsize=7.5, color=S.INK2)
    fig.savefig(FIG / "recycled_content.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
