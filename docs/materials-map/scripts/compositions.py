"""Elemental mass fractions of the main classes of man-made material.

Each recipe is built from a cited oxide or element analysis, a chemical formula, or a
mix of other recipes, and is normalised to 1. Where a recipe needs a choice that the
source does not make (a midpoint of a range, a split the source leaves open), the
choice is written next to it as ASSUMED. These recipes decide the large elements
(O, Si, Ca, Al, Fe, C, H, Na, K, Mg); they are not meant to resolve trace elements.

Sources
  [NIST]  NIST X-ray mass attenuation tables, Table 2, "Concrete, Ordinary",
          https://physics.nist.gov/PhysRefData/XrayMassCoef/tab2.html (used as a cross-check)
  [CRC]   Crustal abundance, CRC Handbook of Chemistry and Physics, 97th ed., sec. 14,
          as tabulated at https://en.wikipedia.org/wiki/Abundance_of_elements_in_Earth%27s_crust
  [USGS-CS] USGS Mineral Commodity Summaries 2026, Stone (Crushed): of US crushed stone in
          2025 "about 70% was limestone and dolomite; 14%, granite; 6%, traprock; 6%,
          miscellaneous stone; and 3%, sandstone and quartzite"
  [USGS-SG] USGS MCS 2026: US 2025 crushed stone 1,500 Mt, construction sand and gravel 870 Mt
  [PC]    Portland cement oxide ranges (CaO 61-67, SiO2 19-23, Al2O3 2.5-6, Fe2O3 0-6,
          SO3 1.5-4.5 %), https://en.wikipedia.org/wiki/Portland_cement
  [GCCA]  GCCA Concrete Future roadmap (2021): 14.0 billion m3 of concrete and 4.2 Gt of
          cement in 2020, i.e. 300 kg of cement per m3
  [SLG]   Soda-lime glass, container and flat compositions; soda-lime is "about 90% of
          manufactured glass", https://en.wikipedia.org/wiki/Soda%E2%80%93lime_glass
  [BRICK] Clay for bricks: silica 50-60 %, alumina 20-30 %, lime 2-5 %, iron oxide <= 7 %,
          magnesia < 1 %, https://en.wikipedia.org/wiki/Brick
  [BIT]   Bitumen "typically contains, elementally 80% by weight of carbon; 10% hydrogen; up
          to 6% sulfur"; asphalt concrete is typically "composed of 5% bitumen",
          https://en.wikipedia.org/wiki/Bitumen
  [WOOD]  Dry wood is about "50% carbon, 42% oxygen, 6% hydrogen, 1% nitrogen, and 1% other
          elements", https://en.wikipedia.org/wiki/Wood
  [CI]    Grey cast iron: 2.5-4.0% carbon and 1-3% silicon, https://en.wikipedia.org/wiki/Gray_iron
  [TE]    Textile Exchange, Materials Market Report 2025, p. 11: 2024 synthetic fibres are
          polyester 77.7, polyamide 7.0, polypropylene 3.2, acrylic 1.6 and elastane 1.5 Mt
"""

from __future__ import annotations

from elements import mass_fractions

Comp = dict[str, float]


def norm(c: Comp) -> Comp:
    t = sum(c.values())
    return {k: v / t for k, v in c.items() if v > 0}


def from_oxides(wt: dict[str, float]) -> Comp:
    """Oxide (or any formula) weight percents -> element mass fractions."""
    out: Comp = {}
    for formula, w in norm(wt).items():
        for el, f in mass_fractions(formula).items():
            out[el] = out.get(el, 0.0) + w * f
    return out


def mix(parts: list[tuple[float, Comp]]) -> Comp:
    out: Comp = {}
    for w, c in parts:
        for el, f in c.items():
            out[el] = out.get(el, 0.0) + w * f
    return norm(out)


def formula(f: str) -> Comp:
    return mass_fractions(f)


R: dict[str, Comp] = {}

# --- rock, aggregates, construction materials ----------------------------------------
R["crust"] = norm({"O": 46.1, "Si": 28.2, "Al": 8.23, "Fe": 5.63, "Ca": 4.15, "Na": 2.36, "Mg": 2.33,
                   "K": 2.09, "Ti": 0.565, "H": 0.14, "P": 0.105, "Mn": 0.095, "F": 0.0585, "Ba": 0.0425,
                   "S": 0.035, "C": 0.02})  # [CRC]
R["limestone"] = formula("CaCO3")  # dolomite, CaMg(CO3)2, is lumped in with limestone: ASSUMED all calcite
R["crushed_stone"] = mix([(0.70, R["limestone"]), (0.30, R["crust"])])  # [USGS-CS]
R["sand_gravel"] = R["crust"]  # ASSUMED crust-like; real construction sand is richer in quartz (Si, O)
# scenario A's aggregates (44% carbonate), US shares applied to the world [USGS-SG]. The 70% counts the
# crushed stone that goes to cement and lime too, so it is a high bound; 04_material_flows.py sets the
# central value from data/aggregates_rock_types.csv instead
R["aggregates"] = mix([(1500, R["crushed_stone"]), (870, R["sand_gravel"])])
R["cement"] = from_oxides({"CaO": 64, "SiO2": 21, "Al2O3": 4.25, "Fe2O3": 3, "SO3": 3,  # [PC] midpoints
                           "MgO": 2, "K2O": 0.8, "Na2O": 0.3})  # ASSUMED minor oxides (EN 197-1 caps MgO at 5%)
R["water"] = formula("H2O")
# 1 m3 of concrete: 2,300 kg [NIST density], 300 kg cement [GCCA], ASSUMED water/cement 0.5
R["concrete"] = mix([(300, R["cement"]), (150, R["water"]), (1850, R["aggregates"])])
R["bitumen"] = norm({"C": 84, "H": 10, "S": 4, "O": 1, "N": 1})  # [BIT] 80/10/<=6; ASSUMED split of the rest
R["asphalt"] = mix([(0.05, R["bitumen"]), (0.95, R["aggregates"])])  # [BIT]
R["brick"] = from_oxides({"SiO2": 55, "Al2O3": 25, "CaO": 3.5, "Fe2O3": 5, "MgO": 0.5})  # [BRICK] midpoints
R["ceramic_tile"] = R["brick"]  # ASSUMED: same clay-based recipe
R["gypsum"] = formula("CaSO6H4")  # gypsum, CaSO4.2H2O
# ASSUMED: half alumina-silicate (fireclay, high-alumina), half magnesia-based; China makes
# two-thirds of the world's refractories and no world split by type was found.
R["refractory"] = mix([(0.5, from_oxides({"Al2O3": 60, "SiO2": 37, "Fe2O3": 1.5, "TiO2": 1.5})),
                       (0.5, from_oxides({"MgO": 92, "CaO": 2.5, "SiO2": 2.5, "Fe2O3": 1.5, "Al2O3": 1.5}))])
R["glass"] = mix([(0.5, from_oxides({"SiO2": 74, "Na2O": 13, "CaO": 10.5, "MgO": 0.2, "Al2O3": 1.3, "K2O": 0.3,
                                      "Fe2O3": 0.04, "TiO2": 0.01, "SO3": 0.2})),  # [SLG] container
                  (0.5, from_oxides({"SiO2": 73, "Na2O": 14, "CaO": 9, "MgO": 4, "Al2O3": 0.15, "K2O": 0.03,
                                      "Fe2O3": 0.1, "TiO2": 0.02}))])  # [SLG] flat; all glass ASSUMED soda-lime

# --- metals -----------------------------------------------------------------------------
# Steel's alloying elements (Mn, Cr, Ni, Mo, V, Nb...) are NOT put in this recipe: they enter the
# flow table as their own primary production, so that they come from data rather than a guess.
R["steel"] = norm({"Fe": 99.5, "C": 0.2, "Si": 0.3})  # ASSUMED typical plain carbon steel, before alloying
R["cast_iron"] = norm({"Fe": 93.7, "C": 3.4, "Si": 2.2, "Mn": 0.6, "S": 0.1})  # [CI] midpoints; ASSUMED Mn and S
for el in ["Al", "Cu", "Zn", "Pb", "Sn", "Mg", "Ti", "Mn", "Cr", "Ni", "Mo", "V", "Nb", "Co", "W",
           "Au", "Ag", "Pt", "Pd", "Rh", "Ru", "Ir", "Sb", "Bi", "Cd", "In", "Ta", "Li", "Be", "Hg", "Ga", "Ge", "Re"]:
    R[el] = {el: 1.0}  # a metal counted as its element (alloying ignored)

# --- polymers and bio-based materials ------------------------------------------------------
R["PE"] = formula("C2H4")
R["PP"] = formula("C3H6")
R["PVC"] = formula("C2H3Cl")
R["PET"] = formula("C10H8O4")
R["PS"] = formula("C8H8")
R["PUR"] = mix([(0.85, formula("C3H6O")), (0.15, formula("C15H10N2O2"))])  # ASSUMED polyether polyol + MDI
R["thermoset_other"] = norm({"H": 5.7444, "C": 77.4589, "O": 16.7968})  # NIST Bakelite, standing in for all
R["thermoplastic_other"] = formula("C6H11NO")  # ASSUMED nylon 6 stands in for ABS, PA, PC, PMMA...
R["rubber"] = formula("C5H8")  # polyisoprene (natural rubber)
# fibres outside Plastics Europe's scope (it already counts PP fibre and elastane) [TE]
R["synthetic_fibre"] = mix([(77.7, R["PET"]), (7.0, R["thermoplastic_other"]), (1.6, formula("C3H3N"))])
R["cellulose"] = formula("C6H10O5")
R["wood"] = norm({"C": 50, "O": 42, "H": 6, "N": 1, "Ca": 0.4, "K": 0.3, "Mg": 0.1, "Na": 0.1, "Fe": 0.05,
                  "Mn": 0.05})  # [WOOD]; ASSUMED split of the 1% "other" over the six elements it names
R["paper"] = mix([(0.9, R["cellulose"]), (0.1, R["limestone"])])  # ASSUMED 10% mineral filler, as CaCO3


if __name__ == "__main__":
    for k in ["concrete", "aggregates", "cement", "brick", "glass", "asphalt", "wood", "PUR"]:
        top = sorted(R[k].items(), key=lambda kv: -kv[1])[:6]
        print(f"{k:12s}", "  ".join(f"{e} {f*100:5.1f}" for e, f in top))
    nist = {"H": .0221, "C": .002484, "O": .57493, "Na": .015208, "Mg": .001266, "Al": .019953, "Si": .304627,
            "K": .010045, "Ca": .042951, "Fe": .006435}
    print("NIST ordinary concrete", "  ".join(f"{e} {f*100:5.1f}" for e, f in sorted(nist.items(), key=lambda kv: -kv[1])[:6]))
    for k, c in R.items():
        assert abs(sum(c.values()) - 1) < 1e-9, k
    print("ok")
