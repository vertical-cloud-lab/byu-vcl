#!/usr/bin/env python3
"""Recycling across the whole alloy workflow (issue 542; child of #303, PR #318).

Ju Li (MIT) suggested treating recycling as part of the workflow, not an afterthought. This file is the arithmetic
behind notes/recycling.md:

1. **Every material stream from charge to tested part**, with its mass a run, a composition, a twin campaign and a
   year: the atomizer's split (on-size powder, fines, oversize and splats, skulls, failed runs), the printer's
   (unfused powder, sieve oversize, spatter and condensate, supports, failed builds, build plates), the cuts and tests
   (EDM offcuts and wire, tested specimens, sections), the cups' machining chips, and the consumables (crucibles with
   their BN coat, argon, sieve meshes, pump oil).
2. **Each stream's route** (back into the printer, back into the atomizer's charge, out to the supplier or a recycler,
   hazardous waste, or kept) and **what that route needs**: a chemistry check and its limits, how many cycles, what
   limits it, cleaning and handling, segregation, and a record.
3. **What in-loop reuse changes for a composition search**, which makes many small lots of distinct compositions: by
   how much it helps less than in production, with the twin's lot statistics (PR #427's event logs) and the
   sensitivity of the twin's revert switch (twin/revert.py, a proposal for PR #427).
4. **The floor**: what each route needs, where it goes, and what it costs.

Masses come from three places, and each number says which: the twin (PR #427 at 8abda27: twin/instruments/
atomize_yield.py's partition, twin/campaign.py's builds and deposits, twin/instruments/reuse.py's returns), waste.py's
rates (out/waste_model.json: the finale's year at one alloy a day and PR #332's R11 at ten), and machining.py (the
cups' chips). Literature is in SOURCES, tagged [PR] peer reviewed, [Conf], [Std], [Gov], [V] vendor, [T] trade press;
"ours" marks a number nobody has measured.

    python3 recycling.py            # out/recycling_model.json and out/recycling_flow.png
    python3 recycling.py table      # the streams, printed
    python3 recycling.py markdown   # the notes' tables
    python3 recycling.py notes      # ... written into notes/recycling.md between their markers
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
RDIR = OUT / "recycling"
TWIN_SHA = "8abda27"            # PR #427's head (claude/twin-round6) when this was written

# ===================================================================================================== sources
SOURCES = {
    "twin_yield": "PR #427 at 8abda27, twin/instruments/atomize_yield.py: a good run's rest (charge x (1 - usable)) is "
                  "the heel (2.5 cm3 of melt in the 225 cm3 crucible, plus a dross skin of 1.0 % of the charge for Al "
                  "and 0.5 % for Cu, at most 0.6 of the rest), then 30 % oversize, 35 % splat, 10 % filter fines and "
                  "25 % unaccounted; a failed run leaves its charge as a skull (70 %) and a blob (30 %)",
    "twin_builds": "PR #427 at 8abda27, twin/campaign.py: a 55 mm screening kit spreads about 30 g and fuses 12 g; "
                   "a 170 mm E8 plate 440 g and 70 g; DED: preplaced 20 g, a small blown-powder deposit 450 g, a "
                   "large one 1,000 g in the vertical lab (2,000 g at Mines)",
    "twin_reuse": "PR #427 at 8abda27, twin/instruments/reuse.py: unfused LPBF powder comes back sieved at 85-95 %; a "
                  "45 um AlSi10Mg powder gains about 50 ppm O a build, half again over ten builds and double over "
                  "about twenty; DED overspray: 65 % swept back, sieved to the cut",
    "twin_lots": "out/recycling/twin_lots.json: PR #427's committed event logs (out/twin6/events, round 6, 730 days, "
                 "16 seeds an arm): runs, lots and compositions per campaign",
    "waste": "waste.py (out/waste_model.json): the finale's year (667 runs, 360 alloys atomized) and PR #332's R11 "
             "(6,121 runs, 4,380 atomized); amounts per unit of work, most assumed",
    "machining": "machining.py (out/machining.json): a cup and plug from 94 mm of 20 mm bar: 79.5 g Al or 263 g Cu "
                 "for 35.2 or 116.8 g of parts, 44 % yield; 4 pairs a run; half the runs Al (assumed)",
    "rePowder": "[V] AMAZEMET rePowder (amazemet.com/repowder): 'failed printouts, unused powder, scrap or waste "
                "powder from other processes' turned back into powder, 'up to 80 %' usable, from 'any feedstock "
                "form, even in small quantities'",
    "zrodowski2021": "[PR] Zrodowski et al., Materials 14:2541 (2021), doi:10.3390/ma14102541: ultrasonic "
                     "atomization of scrap-like feedstock (a 304 bolt, jewelry); Zn in a gold alloy 2.42 -> 0.90 "
                     "wt %, Mn evaporated; Fe carried over between alloys; composition 'sensitive to thorough "
                     "cleaning of the chamber'",
    "muller2023": "[Conf] Muller et al., IOP Conf. Ser. MSE 1296:012036 (2023), doi:10.1088/1757-899X/1296/1/012036:"
                  " uncleaned CuAl10Ni5Fe5 grinding chips in a rePowder (graphite crucible, 1,300 C, 40 kHz): 77 % "
                  "powder, the rest slag; O 0.0727 % in the chips, 0.0125 % in the powder",
    "ciftcli2025": "[Conf] Ciftcli ... Zrodowski, J. Jpn. Soc. Powder Powder Metall. 72 Suppl. S729 (2025), "
                   "doi:10.2497/jjspm.15E-SIS13-03: Ti chips plasma-melted then atomized at 40 kHz, about 220 ppm O "
                   "picked up, under 600 ppm in all",
    "samuel2024": "[PR] Samuel, Mullis, Borman, Chem. Eng. Sci. 295:120205 (2024), doi:10.1016/j.ces.2024.120205: "
                  "gas atomization's 38-75 um yield is about 35 %, 'the remainder ... generally being remelted in a "
                  "subsequent batch'",
    "kazi2025": "[PR, abstract] Kazi et al., Metall. Res. Technol. 122:606 (2025), doi:10.1051/metal/2025082: SSAB "
                "remelts its coarse fraction; over 40+ batches with 0-30 % recycled powder Si was lost and N rose, O "
                "and C stable",
    "gaspar2022": "[PR] Gaspar et al., Arch. Foundry Eng. 22(1):69 (2022), doi:10.24425/afe.2022.140219: die-cast "
                  "returns 20-75 % of the poured mass; more returns changed the chemistry, lowered properties and "
                  "raised porosity; 70:30 primary to returns recommended",
    "puga2009": "[PR] Puga et al., J. Mater. Process. Technol. 209:5195 (2009), doi:10.1016/j.jmatprotec.2009.03.007:"
                " loose Al swarf 0.25 kg/dm3; under 60 % recovered in a static crucible (the melt 'cannot break the "
                "aluminium oxide envelope'), about 85 % with induction stirring, about 90 % optimized",
    "palimaka2020": "[PR] Palimaka, Arch. Foundry Eng. 20(4):91 (2020), doi:10.24425/afe.2020.133353: Al chips "
                    "compacted at 170-720 MPa (to 1.63 g/cm3): 57 % recovered at 170 MPa, 88 % at 500 MPa; at the "
                    "lowest pressure the metal did not coalesce",
    "en13920": "[Std] EN 13920 via Capuzzi & Timelli, Metals 8:249 (2018), doi:10.3390/met8040249: single-alloy "
               "turnings at least 90 % metal yield (average 95.3 %), mixed turnings 84 %",
    "becker2021": "[PR] Becker & Friedrich, ERZMETALL 74(4):222 (2021): off-spec Scalmalloy powder remelted in salt, "
                  "over 85 % metal yield, Mg 4.6 -> 0.25-0.95 wt %",
    "smalcerz2021": "[PR] Smalcerz et al., Materials 14:6641 (2021), doi:10.3390/ma14216641: Al-6.3Zn in a vacuum "
                    "induction furnace lost about 18 % of its Zn at 1,000 Pa and about 80 % at 10 Pa",
    "raza2021": "[PR] Raza, Fiegl et al., Mater. Des. 198:109358 (2021), doi:10.1016/j.matdes.2020.109358: one "
                "550 kg AlSi10Mg loop (nitrogen, 100 um sieve, continuous top-up) over 30 months: O 0.052 -> 0.123 "
                "wt % (mostly in year 1), H 79 -> 128 ppm, D50 65 -> 64 um; the oxide grew from 4 to 38 nm, spatter's "
                "to 125 nm",
    "fiegl2021": "[PR] Fiegl, Franke, Raza et al., Mater. Des. 212:110176 (2021), doi:10.1016/j.matdes.2021.110176: "
                 "parts from Raza 2021's loop at the virgin powder's settings: porosity under 1 -> about 3 %, UTS "
                 "335 -> 285 MPa, YS 222 -> 191 MPa, elongation 3.3 -> 2.9 %; liquid Al dissolves about 20 times "
                 "the H of solid Al. Its Table 2 gives the loop's powder O and H as in Raza 2021 (0.052 -> 0.123 %, "
                 "79 -> 128 ppm, read here from the PDF); the parts' own O (0.060 -> 0.070 %) and H (about 20 ppm "
                 "either way) barely moved. The authors put the larger gas pores down to the reused powder's thicker "
                 "oxide layer (pore nuclei, more laser energy taken up) and the strength loss mostly to oxide "
                 "inclusions, not the pores",
    "drying": "[PR] Weingarten et al., J. Mater. Process. Technol. 221:112 (2015), doi:10.1016/j.jmatprotec.2015."
              "02.013, and Li et al., Addit. Manuf. 10:10 (2016), doi:10.1016/j.addma.2016.01.003 (both via Fiegl "
              "2021): drying AlSi10Mg powder cut part porosity, 0.5 -> 0.2-0.4 % and 3 -> 1 %",
    "smolina2022": "[PR] Smolina et al., Materials 15:5019 (2022), doi:10.3390/ma15145019: AlSi7Mg0.6, 5 cycles, no "
                   "top-up, 75 um double sieve: PSD, flow, UTS (390-400 MPa) and porosity unchanged; O not measured",
    "weiss2022": "[PR, abstract] Weiss et al., JOM 74:1188 (2022), doi:10.1007/s11837-021-05080-4: AlSi10Mg, 10 jobs "
                 "without refresh; properties held",
    "cordova2020": "[PR] Cordova, Bor et al., Addit. Manuf. 36:101625 (2020), doi:10.1016/j.addma.2020.101625: "
                   "Scalmalloy, 4 cycles then 40 % virgin: porosity 0.06 -> 0.15 %, UTS 565 -> 537 MPa",
    "heiden2019": "[PR] Heiden et al., Addit. Manuf. 25:84 (2019), doi:10.1016/j.addma.2018.10.019: 316L, 30 reuses, "
                  "75 um sieve: O 0.067 -> about 0.09 wt % (inside F3184), D90 33 -> 59 um, ferrite 0.3 -> 6.8 %; "
                  "density 98.7 -> 97.7 %, UTS about 595 -> 584 MPa",
    "delacroix2022": "[PR, abstract] Delacroix et al., Addit. Manuf. 50:102553 (2022), doi:10.1016/j.addma.2021."
                     "102553: 316L, 15 reuses, no top-up: O 0.047 -> 0.067 wt %; tensile unchanged",
    "douglas2022": "[PR] Douglas et al., Adv. Eng. Mater. 24:2200596 (2022), doi:10.1002/adem.202200596: a review of "
                   "316L reuse; N shows no trend; one 5-reuse study without sieving lost UTS 665 -> 500 MPa",
    "terrassa2018": "[PR] Terrassa, Haley, MacDonald, Schoenung, Powder Technol. 338:819 (2018), doi:10.1016/j.powtec."
                    "2018.07.065: 316L (not copper) in blown-powder DED, 10 cycles, no virgin: O 0.018 -> 0.027 wt %, "
                    "density above 99.7 %, compressive YS 474 -> 426 MPa",
    "nasa_grcop2022": "[Gov] Barnes, Boothe, Schrader et al., NASA MSFC MPFR-22-008 (2022), ntrs.nasa.gov/citations/"
                      "20220008611: GRCop-42 LPBF, 12 builds topped up to 45-50 % virgin: most batches would not "
                      "flow from build 3; O varied up to 0.041 wt % with no trend; tensile and LCF flat",
    "speidel2022": "[PR, abstract] Speidel et al., Addit. Manuf. 52:102711 (2022), doi:10.1016/j.addma.2022.102711: "
                   "a 5-20 min acid etch strips spent Cu powder's oxide",
    "kiani2024": "[PR] Kiani et al., Powders 3:28 (2024), doi:10.3390/powders3010003: AlSi10Mg in DED, 5 cycles, no "
                 "virgin: d50 from under 80 to over 100 um; UTS 329 -> 303 MPa after the first reuse, then steady",
    "huang2025": "[PR] Huang et al., Metals 15:181 (2025), doi:10.3390/met15020181: three strategies, single batch "
                 "(nothing added), refresh (virgin at a set ratio) and top-up (virgin for what was used)",
    "das2020": "[Gov] Das, Weaver, Moylan, Donmez, NIST AMS 100-38 (2020), doi:10.6028/NIST.AMS.100-38: topping up "
               "at a fixed ratio always leaves a small, heavily degraded fraction in the mix",
    "lutter2018": "[PR, abstract] Lutter-Gunther et al., Prod. Eng. 12:377 (2018), doi:10.1007/s11740-018-0790-7: "
                  "about 35 reuse cycles attainable (range 1-117), a consumption model checked on three machines",
    "msfc3717": "[Std] NASA MSFC-SPEC-3717 (2017): powder at its reuse limit must still meet the virgin spec; sieve "
                "and blend after every cycle; once any part of a blend reaches the limit the blend leaves production; "
                "starting limits for Ti and Al 500 h, 30 days or 10 builds (non-reactive 1,000 h, 60 days, 30 builds); "
                "one alloy per machine",
    "nasa6030": "[Std] NASA-STD-6030 (2021), read here from the PDF: [AMR-39] (p. 84) requires a reuse protocol; "
                 "item d, feedstock at the reuse limit still meets the original specification; item f, a blend whose "
                 "reused portion reaches the limit leaves part production; item i, virgin feedstock or other "
                 "additions may not be added to bring a reused feedstock back into specification",
    "nasa6033": "[Std] NASA-STD-6033 (2021, revalidated 2026-01-07), read here from the PDF: [EFCR-5] a powder "
                 "machine is dedicated to a single material, tailored for machines built for simple changes; "
                 "[EFCR-6] one feedstock lot at a time in a machine of 0.05 m3 or less; documented, verified "
                 "cleaning before a new lot or material (4.3.3.3); blending 'does not constitute a recertification' "
                 "([EFCR-9])",
    "ams7031": "[Std] SAE AMS7031 (2022): powder prepared for reuse to it is meant to conform to its originating "
                "virgin specification (the scope on SAE's page; the standard itself is paywalled)",
    "iso52907": "[Std] ISO/ASTM 52907:2019 (confirmed 2025): methods for traceability, sampling, PSD, chemistry, "
                "density, flow, contamination and storage, with requirements for used metallic powders",
    "f3456": "[Std] ASTM F3456-22: a notation for describing a powder's life; excludes specifications, recycling "
             "strategy and blending",
    "f3184": "[Std] ASTM F3184-16 (316L by PBF): O and N at most 0.10 wt % each (via Douglas 2022)",
    "al_o_vendor": "[V] GKN's AlSi10Mg powder O <= 0.10 wt %; Renishaw's AlSi10Mg-0403 O and N < 0.20 wt %; no "
                   "standard found sets O or H for Al powder (Rezaei et al., Appl. Sci. 16:6822 (2026): virgin "
                   "AlSi10Mg about 0.05 wt % O, long-reused 0.06-0.12)",
    "grcop_vendor": "[V] 3D Systems' GRCop-42 data sheet, citing NASA: O < 500 ppm, target < 250 ppm",
    "msesupplies2026": "[V] MSE Supplies (Tucson, AZ), list prices in Dec 2026: O, N or H $157.95 each a sample; "
                       "ICP-OES full scan $472.95; minimum order $250",
    "brandao2017": "[PR] Brandao et al., Materials 10:522 (2017), doi:10.3390/ma10050522: W particles left from an "
                   "earlier build in Ti64 parts (0.03-0.04 vol %), missed by ICP-OES (< 0.005 wt %); elongation 2.9 % "
                   "against over 10 %",
    "santecchia2019": "[PR] Santecchia et al., Materials 12:2342 (2019), doi:10.3390/ma12152342: SEM/EDS quantified "
                      "0.5-2.5 wt % cross-contamination in AM powders; the foreign particles start cracks",
    "tucker2025": "[PR] Tucker, Deillon, Forner, Bambach, Prog. Addit. Manuf. 10:809 (2025), doi:10.1007/s40964-024-"
                  "00674-1: CuCr1Zr particles in 316L crack it from 1 particle-% (liquid-metal embrittlement); 1 wt % "
                  "Cu proposed as a limit",
    "alexopoulos2026": "[PR] Alexopoulos et al., Materials 19:3367 (2026), doi:10.3390/ma19163367: 0.5-5 wt % "
                       "CuCr1Zr in AlSi10Mg cut upright UTS from about 420 to 300 MPa, with brittle fracture; leftover "
                       "powder survived the machine maker's cleaning",
    "maurer2024": "[PR] Maurer, Jacob, Bahre, Powders 3:154 (2024), doi:10.3390/powders3020010: argon-shielded 75 um "
                  "sieving of AlSi10Mg condensate: 57 % passed (95 % for virgin powder); parts 99.7 % dense",
    "bohm2020": "[PR] Bohm, Werz, Weihe, Metals 10:1222 (2020), doi:10.3390/met10091222: powder and plate are "
                "generally the same alloy; AlSi10Mg on Al99.8 is diluted over the first 500-1,500 um",
    "materialise2024": "[V] Materialise blog (27 Feb 2024): a build plate about $1,000; resurfacing $150-300 a time; "
                       "'most companies have to replace plates after resurfacing them 30 times'",
    "kintek": "[V] crucible makers' FAQs (KINTEK): one crucible per metal, never switched between Al and Cu; 20-60 "
              "heats for clay-graphite",
    "nfpa484": "[Std, draft] NFPA 484 (now NFPA 660, 2025, chapter 22), its AM chapter in the 2022 first draft: "
               "sieves bonded and grounded, containers bonded before transfer, no compressed air, Class II Group E "
               "vacuums, natural-fiber brushes; confirm the printer and dust collector hold no other alloy's residue "
               "('iron oxide with Al is a thermite risk')",
    "cfr279": "[Std] 40 CFR 279: used oil, containers labeled 'Used Oil', in good condition (279.22)",
    "epa14888": "[Gov] EPA RO 14888: 'non-agglomerated ... powders would not meet the definition of scrap metal'",
    "testmetals2026": "[V] Test Metals (Aurora, CO), schedule from 1 Jan 2026: spark-OES or XRF chemistry $85 an Al or "
                      "Cu alloy, +$45 to melt down chips or powder; O $70, N $70, O+N $100 (ASTM E1019/E1447); H "
                      "subcontracted",
    "umontana2025": "[V] University of Montana, from 1 Oct 2025: ICP-MS $43.75-50 a sample (external), nitric "
                    "microwave digestion $26",
    "meltvalue2026": "[T] MeltValue, US yard ranges on 7 Dec 2026 ($/lb): No. 1 copper 4.24-4.74, yellow brass "
                     "2.79-3.46, clean Al extrusion 0.82-1.07, Al turnings 0.13-0.32",
    "usgs2026": "[Gov] USGS Mineral Commodity Summaries 2026, 2025 averages: Al ingot 180 c/lb, Cu cathode 490 c/lb",
    "briquetter": "[V] RUF's smallest briquetter (RAP) 20-100 kg/h, WEIMA's compact presses from 40 kg/h, no list "
                  "prices; marketplace hydraulic units $18,600-25,000",
    "ames_psd": "[Gov] Ames Laboratory, Powder Synthesis and Development, FAQ (ameslab.gov, read 8 Dec 2026): the "
                "experimental-scale gas atomizer's charge is 2-2.5 kg of Al (4-5 kg of Ni), the pilot scale's 10-12 kg "
                "(20-25 kg); a custom alloy is priced for the whole batch even if one size cut is wanted, and the "
                "charge 'will not result in an equal amount of powder in your desired size range'",
    "nist_ua2025": "[Gov] NIST, Ultrasonic Atomizer (nist.gov, created 28 Aug 2025): a lab-scale system that 'requires "
                   "less than a kilogram of feedstock' against conventional large-scale gas atomization, to support "
                   "alloy development for AM",
    "amazemet2025": "[T] 3D Printing Industry, 22 Jul 2025: AMAZEMET's atomization service 'starting at just 50 grams'; "
                    "conventional gas or plasma atomization 'typically require feedstock quantities in the tens of "
                    "kilograms'",
    "gisario2019": "[PR] Gisario, Kazarian, Martina, Mehrpouya, J. Manuf. Syst. 53:124 (2019), "
                   "doi:10.1016/j.jmsy.2019.08.005 (read in the authors' preprint): the buy-to-fly ratio (raw material "
                   "bought over the finished part's mass) of conventionally made aircraft components is 12:1-25:1",
    "sargioti2026": "[PR] Sargioti, Karaxi, Azar, Koumoulos, Appl. Sci. 16:1360 (2026), doi:10.3390/app16031360: one "
                    "aerospace bracket, 7.3:1 by CNC machining and 1.2:1 by LPBF",
}

# ===================================================================================================== the twin's numbers
FAM = {"Al": "flaime_al", "Cu": "onr_cu"}
CHARGE_G = {"Al": 158.12, "Cu": 1239.75}       # the twin's default charges (225 cm3 crucible: Al cups, Cu rod)
USABLE = 0.91                                   # the truth's usable fraction of a good run (atomize_yield)
P_FAIL = 0.08                                   # a run's chance of failing (ours: the twin's fails run 5-10 %)
HEEL_CM3, RHO_LIQ, DROSS = 2.5, {"Al": 2.37, "Cu": 7.9}, {"Al": 0.010, "Cu": 0.005}
PARTITION = dict(oversize=0.30, splat=0.35, filter=0.10, unaccounted=0.25)
CUT = {"Al": (20.0, 63.0), "Cu": (45.0, 150.0)}
PSD = {"Al": (55.0, 1.6), "Cu": (70.0, 1.6)}    # d50 (um) and gsd assumed for the cut shares (ours)
RECOVER = dict(heel=0.85, oversize=0.95, splat=0.90, drip=0.95, coarse=0.97, pan=0.90)   # twin/revert.py
CAP = 0.5                                       # at most half a charge is revert (twin/revert.py; Gaspar 2022: 70:30)
PRINT = dict(screen=(30.0, 12.0), e8=(440.0, 70.0))       # spread, fused (g)
DED = dict(preplaced=20.0, blown_small=450.0, blown_large=1000.0)
DED_CATCH = 0.6                                  # catchment (twin/campaign.py's default)
LPBF_BACK = 0.88                                 # sieved unfused powder back to the lot (twin/campaign.py fallback)


def _lognorm_between(lo, hi, d50, gsd) -> float:
    s = math.log(gsd)
    cdf = lambda d: 0.5 * (1 + math.erf((math.log(d) - math.log(d50)) / (s * math.sqrt(2))))   # noqa: E731
    return cdf(hi) - cdf(lo)


def run_split(fam: str, charge: float | None = None) -> dict:
    """Where one good run's charge goes (g), at the twin's expected values, and a failed run's."""
    ch = CHARGE_G[fam] if charge is None else charge
    usable = USABLE * ch
    rest = ch - usable
    heel = min(HEEL_CM3 * RHO_LIQ[fam] + DROSS[fam] * ch, 0.6 * rest)
    left = rest - heel
    lo, hi = CUT[fam]
    d50, gsd = PSD[fam]
    cut = _lognorm_between(lo, hi, d50, gsd)
    pan = _lognorm_between(0.1, lo, d50, gsd)
    coarse = 1 - cut - pan
    good = dict(charge=ch, cut=usable * cut, coarse=usable * coarse, pan=usable * pan, heel=heel,
                oversize=left * PARTITION["oversize"], splat=left * PARTITION["splat"],
                filter=left * PARTITION["filter"], unaccounted=left * PARTITION["unaccounted"])
    failed = dict(charge=ch, skull=0.7 * ch, blob=0.3 * ch)
    solid = sum(RECOVER[k] * good[k] for k in ("heel", "oversize", "splat"))
    return dict(good={k: round(v, 2) for k, v in good.items()}, failed=failed,
                solid_back_g=round(solid, 2), solid_back_frac=round(solid / ch, 4),
                coarse_back_frac=round(RECOVER["coarse"] * good["coarse"] / ch, 4),
                drip_back_frac=RECOVER["drip"], cut_frac=round(cut, 3), coarse_frac=round(coarse, 3),
                pan_frac=round(pan, 3))


# ===================================================================================================== in-loop model
def inloop_share(rho: float, n: int, cap: float = CAP, p_fail: float = 0.0, rho_fail: float = 0.95,
                 reps: int = 3000, seed: int = 542) -> float:
    """The share of a composition's charges that revert replaces when it is run n times (n good runs; a failed run,
    with chance p_fail, is redone). Each good run puts rho x charge in the composition's pool, a failed one rho_fail
    (its skull and blob); every charge takes up to cap x charge from the pool. Monte Carlo with its own seed for small
    n; past 12 runs the share grows as (n - 1) / n of the long-run share."""
    import numpy as np
    if n <= 0:
        return 0.0
    if n > 12:
        return _long_run(rho, cap, p_fail, rho_fail, seed) * (n - 1) / n
    rng = np.random.default_rng(seed)
    taken = charges = 0.0
    for _ in range(reps):
        pool = 0.0
        good = 0
        while good < n:
            t = min(cap, pool)
            taken += t
            pool -= t
            charges += 1.0
            if rng.random() < p_fail:
                pool += rho_fail
            else:
                pool += rho
                good += 1
    return taken / charges


_LONG: dict = {}


def _long_run(rho, cap, p_fail, rho_fail, seed) -> float:
    """The share a composition run many times reaches (production): 400 runs, 60 repetitions."""
    key = (rho, cap, p_fail, rho_fail, seed)
    if key not in _LONG:
        _LONG[key] = _mc_long(rho, cap, p_fail, rho_fail, seed)
    return _LONG[key]


def _mc_long(rho, cap, p_fail, rho_fail, seed, n=400, reps=60) -> float:
    import numpy as np
    rng = np.random.default_rng(seed)
    taken = charges = 0.0
    for _ in range(reps):
        pool, good = 0.0, 0
        while good < n:
            t = min(cap, pool)
            taken += t
            pool -= t
            charges += 1.0
            if rng.random() < p_fail:
                pool += rho_fail
            else:
                pool += rho
                good += 1
    return taken / charges * n / (n - 1)


def runs_per_composition(dist: dict) -> list[tuple[int, int]]:
    return sorted((int(k), int(v)) for k, v in dist.items())


def campaign_share(dist: dict, rho: float, cap: float = CAP, p_fail: float = P_FAIL) -> float:
    """The campaign's revert share: each composition's in-loop share, weighted by its runs."""
    tot, w = 0.0, 0.0
    for n, count in runs_per_composition(dist):
        tot += inloop_share(rho, n, cap, p_fail) * n * count
        w += n * count
    return tot / w if w else 0.0


def twin_lots() -> dict | None:
    p = RDIR / "twin_lots.json"
    return json.loads(p.read_text()) if p.exists() else None


def inloop(lots: dict | None) -> dict:
    """In-loop revert in production (one composition, many runs) against the twin's composition searches and waste.py's
    two schedules."""
    out = {}
    for fam in ("Al", "Cu"):
        sp = run_split(fam)
        kinds = dict(solid=sp["solid_back_frac"], coarse=sp["solid_back_frac"] + sp["coarse_back_frac"])
        row = {}
        for kind, rho in kinds.items():
            prod = inloop_share(rho, 200, p_fail=P_FAIL)
            r = dict(rho=round(rho, 4), production=round(prod, 4), arms={})
            if lots:
                for arm, camps in lots["arms"].items():
                    c = camps.get(FAM[fam])
                    if not c or not c.get("runs"):
                        continue
                    s = campaign_share(c["runs_per_composition"], rho)
                    r["arms"][arm] = dict(share=round(s, 4), of_production=round(s / prod, 3) if prod else None,
                                          runs=c["runs"], compositions=c["compositions"],
                                          runs_with_earlier=c["share_with_earlier"])
            row[kind] = r
        out[fam] = row
    # waste.py's two schedules: compositions and runs a year
    try:
        import waste as W
        us = W.units()
        for name, u in us.items():
            share_with_earlier = 1 - u["compositions"] / u["runs"]
            out.setdefault("schedules", {})[name] = dict(runs=round(u["runs"], 1),
                                                          compositions=round(u["compositions"], 1),
                                                          share_with_earlier=round(share_with_earlier, 3))
    except Exception as e:                                   # pragma: no cover
        out["schedules_error"] = repr(e)
    return out


# ===================================================================================================== the streams
# Routes, in the figure's order. "Reuse" routes stay in the lab; "out" routes leave it.
ROUTES = {
    "printer": "back into the printer, the same lot",
    "charge": "back into the atomizer, the same composition",
    "base": "back into a charge as base metal, the same family",
    "supplier": "back to the supplier",
    "recycler": "to a scrap recycler, by family",
    "vendor": "back to the vendor",
    "ehs": "hazardous waste (BYU Risk Management)",
    "trash": "ordinary trash, if Risk Management agrees",
    "keep": "kept: product, record or undecided",
}
REUSE = ("printer", "charge", "base")


def St(key, stage, name, now, proposed, per_twin, basis, needs, waste_keys=(), alt=(), ours=True, thin=""):
    """A stream. per_twin: {fam: (grams, per)} with per one of run, good_run, failed_run, screen_build, e8_build,
    ded_small, ded_large, composition, year; waste_keys: waste.py streams whose year it is."""
    return dict(key=key, stage=stage, name=name, route_now=now, route=proposed, alt=list(alt), per_twin=per_twin,
                basis=basis, needs=needs, waste_keys=list(waste_keys), ours=ours, thin=thin)


def _split_g():
    return {f: run_split(f) for f in ("Al", "Cu")}


def streams() -> list:
    sp = _split_g()
    A, C = sp["Al"]["good"], sp["Cu"]["good"]
    chips = json.loads((OUT / "machining.json").read_text())["bar"] if (OUT / "machining.json").exists() else \
        {"Al": {"chips_g": 44.3, "parts_g": 35.2}, "Cu": {"chips_g": 146.6, "parts_g": 116.8}}
    icp = ("in-house ICP-MS of the lot (the twin books it on byu_icpms: 0.1 h); acceptance: every element within the "
           "tolerance a virgin lot of the design must meet")
    onh = ("O and N by inert-gas fusion (ASTM E1019/E1447; Test Metals $100 O+N), H for Al (MSE Supplies "
           "$158 a sample)")
    return [
        # -------------------------------------------------------------------- charge preparation
        St("chips", "charge", "Machining chips from the cups and plugs (56 % of the bar)", "not booked (round 21)",
           "supplier", {"Al": (CHARGE_G["Al"] * chips["Al"]["chips_g"] / chips["Al"]["parts_g"], "run"),
                        "Cu": (4 * chips["Cu"]["chips_g"], "run")},
           "machining.py: 44.3 g Al or 146.6 g Cu of chips a 35.2 or 116.8 g pair (44 % yield). Al: the twin's 158 g "
           "charge is cups, 1.26 g of chips a gram; Cu: the twin charges rod, so only machining.py's four pairs a run "
           "are cut (1.56 kg a run if the whole charge were cups). In waste.py's years every charge's new metal (the "
           "charge less its revert) is cut from bar",
           dict(check="none to send out; to reuse as base metal: ICP-MS for Fe, W, Co (tool and conveyor wear) and "
                      "O on the first lots",
                limits="send out: clean and single-metal (EN 13920: single-alloy turnings >= 90 % metal yield); "
                       "reuse: the bar's own certificate (4N-5N Al, C10100 Cu), O no higher than the bar's + 100 ppm "
                       "(ours)",
                cycles="once: they are the bar's metal",
                limit_by="oxide per gram (Puga 2009: loose swarf melts badly; Palimaka 2020: pressed at 500 MPa, "
                         "88 % recovered); a puck at 1.6 g/cm3 fills the crucible 1.7 times faster than solid",
                clean="alcohol MQL only (machining.md), so they need no de-oiling; kept dry, lidded, per metal",
                safety="sharp: chip hook and gloves (safety/sharps-broken-glass.md); Al fines from chips are "
                       "combustible: never blown with air",
                mixups="one bin per metal already (machining.md); a bar lot per bin fill",
                record="bin: metal, bar heat and lot, kg, dates"),
           waste_keys=("chips_al", "chips_cu"), alt=("base", "recycler")),
        # -------------------------------------------------------------------- atomizer
        St("cut", "atomizer", "On-size powder (the printer's cut)", "printer", "printer",
           {"Al": (A["cut"], "good_run"), "Cu": (C["cut"], "good_run")},
           f"the twin's usable {USABLE:.0%} of a good run in the cut (Al 20-63 um, Cu 45-150 um) at an assumed PSD",
           dict(check="the lot's powder QC as now (PSD, SEM, ICP-MS)", limits="the lot's", cycles="", limit_by="",
                clean="", safety="NFPA 484/660 (grounded jars, no compressed air)", mixups="one jar per lot",
                record="lot: design, runs, mass, QC files"), ours=False),
        St("coarse", "atomizer", "Coarse powder above the cut (Al 63-250 um, Cu 150-250 um)", "keep", "keep",
           {"Al": (A["coarse"], "good_run"), "Cu": (C["coarse"], "good_run")},
           "the usable powder above the cut, at an assumed PSD (waste.py's surplus: 74 % of a 300 g charge for Al)",
           dict(check=f"{icp}; {onh}",
                limits="as a virgin charge of the design; O no more than the virgin lot's + 300 ppm (ours)",
                cycles="one remelt (ours): each remelt takes the volatile elements again (Mg, Zn: Smalcerz 2021; Mn: "
                       "Zrodowski 2021)",
                limit_by="powder's oxide (more surface per gram than any solid revert) and the cap",
                clean="none; it is sieved and dry",
                safety="combustible powder: moved in a grounded, lidded jar; never compressed",
                mixups="one composition's own jar, never pooled by family",
                record="jar: design, parent lot and runs, cut, mass"),
           waste_keys=("surplus",), alt=("charge", "ehs")),
        St("pan", "atomizer", "Fines under the cut (Al < 20 um, Cu < 45 um)", "not decided", "keep",
           {"Al": (A["pan"], "good_run"), "Cu": (C["pan"], "good_run")},
           "the usable powder below the cut, at an assumed PSD",
           dict(check="", limits="", cycles="", limit_by="Al < 20 um is the lab's most reactive dust: EHS. Cu < 45 "
                "um is LPBF's own cut (15-45 um): kept with its lot, or remelted",
                clean="", safety="NFPA 484/660; Al fines never remelted here (twin/revert.py: off by default)",
                mixups="", record=""),
           alt=("ehs", "charge")),
        St("heel", "atomizer", "Skull and heel left in the crucible", "recycler", "charge",
           {"Al": (A["heel"], "good_run"), "Cu": (C["heel"], "good_run")},
           "the twin: 2.5 cm3 of melt plus a dross skin (1.0 % Al, 0.5 % Cu of the charge)",
           dict(check=icp, limits="as a virgin charge of the design",
                cycles="every run of the composition (it is the composition)",
                limit_by="BN flakes and dross: inclusions that can block the nozzle",
                clean="within a lot, none: it stays in the crucible for the next run (a crucible lasts 6-12 "
                      "runs); after the lot, dross and BN off with a hand scraper or file in the sieve cell's "
                      "downdraft enclosure (no powered grinder: it makes fine Al dust), 0.1 h a run (twin/revert.py's "
                      "clean_h), never between runs (section 3.2)",
                safety="solid; cut edges", mixups="the composition's own revert jar",
                record="revert jar: design, the runs it came from, kinds, grams, O added"),
           alt=("recycler",)),
        St("oversize", "atomizer", "Oversize and splats (> 250 um, flakes, bowl metal)", "recycler", "charge",
           {"Al": (A["oversize"] + A["splat"], "good_run"), "Cu": (C["oversize"] + C["splat"], "good_run")},
           "the twin's 30 % oversize and 35 % splat of a good run's rest after the heel",
           dict(check=icp, limits="as a virgin charge of the design", cycles="as the heel",
                limit_by="thin flakes carry the most oxide of the solid kinds",
                clean="after the lot: lifted off the plate and bowl, sieved off the powder at 250 um",
                safety="solid",
                mixups="the composition's own revert jar", record="as the heel"),
           waste_keys=("splats_in", "splats"), alt=("recycler",)),
        St("drip", "atomizer", "A failed run's metal (skull and blob)", "recycler", "charge",
           {"Al": (CHARGE_G["Al"], "failed_run"), "Cu": (CHARGE_G["Cu"], "failed_run")},
           "the twin: a failed run leaves its whole charge, 70 % skull and 30 % blob (waste.py: 90 % back solid)",
           dict(check=icp, limits="as a virgin charge of the design",
                cycles="the redo takes up to half its charge from it", limit_by="the cap",
                clean="the skull stays in the crucible for the redo; the blob, as the splats", safety="solid",
                mixups="the composition's own revert jar",
                record="as the heel"),
           waste_keys=("drips_in", "drips"), alt=("recycler",)),
        St("filter", "atomizer", "Filter fines and what is vacuumed", "ehs", "ehs",
           {"Al": (A["filter"], "good_run"), "Cu": (C["filter"], "good_run")},
           "the twin's 10 % filter share of a good run's rest; waste.py adds the vacuumed spills",
           dict(check="", limits="", cycles="", limit_by="oxidized, mixed with filter media",
                clean="", safety="filters under sand in a grounded can (notes/waste.md)", mixups="a vacuum per "
                "family", record=""), waste_keys=("fines_vac",), ours=False),
        # -------------------------------------------------------------------- printer (LPBF, Al) and DED (Cu)
        St("unfused", "printer", "Unfused powder from screening builds", "EHS (waste.py); reused in the twin",
           "printer",
           {"Al": (PRINT["screen"][0] - PRINT["screen"][1], "screen_build")},
           "the twin: 30 g spread, 12 g fused; back 85-95 % after sieving (reuse.py); the twin already does this",
           dict(check="the lot's PSD and O at each return (the twin's reuse state); ICP-MS only if the lot changes",
                limits="O (and H for Al) no more than the lot's first measurement + 0.07 wt % (ours, from Raza "
                       "2021's 30-month rise); vendors cap Al powder at 0.10-0.20 wt % O (no standard does); "
                       "D90 under the cut's top", cycles="MSFC-SPEC-3717's start for Al: 10 builds, 30 days or "
                       "500 h, whichever first; 5-10 sieved cycles left Al powders and parts unchanged (Smolina 2022)",
                limit_by="oxygen and hydrogen (Raza 2021: O 0.052 -> 0.123 wt %, H 79 -> 128 ppm in 30 months; "
                         "reuse.py: about 50 ppm O a build), oxidized spatter and satellites; the PSD barely moves",
                clean="sieved at the cut's top (63 um Al) in the sieve cell, under a lid; tumbled into the lot's jar",
                safety="NFPA 484/660: sieve bonded and grounded, containers bonded before a transfer",
                mixups="only into its own lot; the printer and its collector emptied between alloys",
                record="lot: reuse cycles, grams back, O and PSD after each"),
           waste_keys=("lpbf_screen", "lpbf_screen_in"), alt=("ehs",), ours=False),
        St("unfused_e8", "printer", "Unfused powder from E8 plates", "kept (waste.py); reused in the twin",
           "printer",
           {"Al": (PRINT["e8"][0] - PRINT["e8"][1], "e8_build")}, "the twin: 440 g spread, 70 g fused",
           dict(check="as above", limits="as above", cycles="as above", limit_by="as above", clean="as above",
                safety="as above", mixups="as above", record="as above"), waste_keys=("lpbf_full",), ours=False),
        St("sieve_over", "printer", "Sieve oversize: spatter, agglomerates, sintered bits", "ehs", "ehs",
           {"Al": (0.3 * 0.9 * PRINT["screen"][1] / 3, "screen_build")},
           "reuse.py: the tracks' halo, 0.3 g a g fused, 90 % caught as oversize (a third of it here, ours)",
           dict(check="", limits="", cycles="", limit_by="oxidized spatter (Raza 2021: up to 125 nm)",
                clean="", safety="combustible", mixups="", record=""), alt=("charge",)),
        St("condensate", "printer", "Condensate and filter fines from the printer", "ehs", "ehs",
           {"Al": (0.5, "screen_build")}, "ours: about half a gram a screening build into the MIDI's filter",
           dict(check="", limits="", cycles="", limit_by="",
                clean="", safety="NFPA 484 draft: condensate 'has a documented history of spontaneous chemical "
                "reactions when disturbed'; filter changes in flame-resistant clothing", mixups="", record="")),
        St("supports_failed", "printer", "Supports, failed builds' parts", "recycler", "recycler",
           {"Al": (4.0, "screen_build")}, "ours: a few grams of supports and failed cubes a screening build",
           dict(check="", limits="", cycles="", limit_by="unique composition, few grams; LPBF parts are porous",
                clean="depowdered", safety="", mixups="scrap by family", record=""), alt=("charge",)),
        St("plates", "printer", "Build plates", "recycler", "recycler",
           {"Al": (1000.0 / 30, "screen_build")},
           "Materialise 2024: about 30 resurfacings a plate; plates are the family's base or a standard alloy "
           "(Bohm 2020: the first 0.5-1.5 mm of a build is diluted by the plate)",
           dict(check="", limits="", cycles="about 30 resurfacings (one vendor's figure)",
                limit_by="thickness lost to each skim", clean="EDM off, skimmed", safety="",
                mixups="a plate per family; never an Al plate for a Cu build", record="plate: family, cycles")),
        St("overspray", "printer", "DED overspray (Cu)", "reused in the twin", "printer",
           {"Cu": (DED["blown_small"] * (1 - DED_CATCH) * 0.65, "ded_small")},
           "the twin: catchment 0.6; 65 % of the overspray swept up and sieved back (reuse.py)",
           dict(check="PSD and O at each return", limits="none published for these Cu alloys; GRCop-42's "
                "O < 500 ppm (a vendor's) as a guide; O no more than the lot's first measurement + a margin",
                cycles="no reuse study for CuCrZr, Cu-Ni, bronze or NAB; GRCop-42 stopped flowing from its third "
                       "build (NASA 2022)",
                limit_by="coarsening and agglomerates (Kiani 2024: d50 80 -> 100 um in 5 DED cycles), oxidized "
                         "shells (Terrassa 2018, 316L, via reuse.py)",
                clean="swept, sieved to 45-150 um", safety="Cu powder: much less ignitable, kept apart from Al",
                mixups="only into its own lot", record="as the LPBF lots"), ours=False),
        # -------------------------------------------------------------------- cutting and testing
        St("edm_wire", "post", "EDM wire (brass)", "recycler", "recycler", {},
           "waste.py: a 15.9 kg spool every 120 h of EDM work",
           dict(check="", limits="", cycles="", limit_by="it is brass, not the alloy", clean="chopped, dry",
                safety="", mixups="its own bin, away from aluminum", record=""), waste_keys=("edm_wire",),
           ours=False),
        St("specimens", "post", "Tested specimens, sections, offcuts", "recycler", "recycler", {},
           "waste.py: 40 g an alloy tested", dict(check="", limits="", cycles="",
                                                  limit_by="recast layer with Cu and Zn from the wire (about 14 um on Al); "
                                                           "mounts and etchant on the sections",
                                                  clean="", safety="", mixups="scrap by family after the record period",
                                                  record="specimen: design, lot, build"),
           waste_keys=("specimens",)),
        # -------------------------------------------------------------------- consumables
        St("crucibles", "consumables", "Graphite crucibles with their BN coat", "trash", "trash", {},
           "waste.py: a crucible every 15 runs", dict(check="", limits="", cycles="15 runs (upkeep.py)",
                                                      limit_by="BN wear and graphite erosion",
                                                      clean="", safety="", mixups="one per family (KINTEK: never switched "
                                                      "between Al and Cu)", record="crucible: family, runs"),
           waste_keys=("crucibles",)),
        St("argon", "consumables", "Argon", "vendor", "vendor", {}, "cylinders back to the gas supplier",
           dict(check="", limits="", cycles="", limit_by="no small-scale recovery worth it (only patents)",
                clean="", safety="O2 monitoring", mixups="", record=""), ours=False),
        St("meshes", "consumables", "Sieve meshes", "trash", "trash", {}, "no lifetime data found",
           dict(check="", limits="", cycles="", limit_by="", clean="", safety="",
                mixups="a mesh set per family (vendors: 'a dedicated system per alloy')", record=""), ours=False),
        St("pump_oil", "consumables", "Vacuum pump oil", "recycler", "recycler", {},
           "waste.py: 6 L a rePowder a year", dict(check="", limits="", cycles="", limit_by="", clean="",
                                                  safety="", mixups="", record="'Used Oil' container (40 CFR 279.22)"),
           waste_keys=("pump_oil",), ours=False),
    ]


# ===================================================================================================== masses
TWIN_ARMS = ("r6_vertical_bofn3_reorder", "r6_vertical_pkgfn3_reorder", "r6_vertical_fast_reorder",
             "r6_conventional_bofn3_reorder", "r6_conventional_fast_reorder")


def twin_counts(lots: dict, arm: str, fam: str) -> dict:
    c = lots["arms"][arm][FAM[fam]]
    runs = c["runs"]
    return dict(days=c["days"], runs=runs, run=runs, good_run=runs * (1 - P_FAIL), failed_run=runs * P_FAIL,
                compositions=c["compositions"], composition=c["compositions"], screen_build=c.get("prints") or 0.0,
                e8_build=0.0, ded_small=c["ded"].get("blown_small", 0.0), ded_large=c["ded"].get("blown_large", 0.0),
                share_with_earlier=c["share_with_earlier"])


def masses(lots: dict | None) -> dict:
    """Each stream's mass: a run (or the unit it is booked by), a twin campaign (two years, round 6's event logs), and
    a year in waste.py's two schedules."""
    try:
        import waste as W
        wa = {r["key"]: r for r in W.amounts()["streams"]}
    except Exception:                                        # pragma: no cover
        wa = {}
    out = []
    for s in streams():
        row = dict(key=s["key"], stage=s["stage"], name=s["name"], route=s["route"], route_now=s["route_now"],
                   per_twin={f: dict(g=round(g, 2), per=per) for f, (g, per) in s["per_twin"].items()},
                   twin_campaign={}, year={})
        if lots:
            for arm in TWIN_ARMS:
                for f, (g, per) in s["per_twin"].items():
                    if arm not in lots["arms"] or FAM[f] not in lots["arms"][arm]:
                        continue
                    n = twin_counts(lots, arm, f).get(per, 0.0)
                    row["twin_campaign"].setdefault(arm, {})[f] = round(g * n / 1000, 2)       # kg in 730 days
        for name in ("one_a_day", "ten_a_day"):
            kg = sum(wa[k][name]["kg_year"] for k in s["waste_keys"] if k in wa)
            row["year"][name] = round(kg, 1) if s["waste_keys"] else None
        out.append(row)
    return out


# ===================================================================================================== money and time
PRICES = {   # USD/kg; the low and high ends with their source
    "al_base": ((40.0, 406.0), "the twin's Al rod $40/kg (PR #427 supply.py) to 4N rod $406/kg (machining.json)"),
    "cu_base": ((42.0, 90.0), "C10100 bar about $42/kg (machining.md) to the twin's $90/kg (supply.py)"),
    "al_scrap_turnings": ((0.29, 0.71), "MeltValue, 7 Dec 2026: Al turnings $0.13-0.32/lb"),
    "al_scrap_clean": ((1.81, 2.36), "MeltValue: clean Al extrusion $0.82-1.07/lb"),
    "cu_scrap_no1": ((9.35, 10.45), "MeltValue: No. 1 copper $4.24-4.74/lb"),
    "brass_scrap": ((6.15, 7.63), "MeltValue: yellow brass $2.79-3.46/lb"),
}


def money(m: list, inl: dict) -> dict:
    """What recycling is worth a year, at one a day and at ten: the metal not bought, and the scrap sold. Ranges."""
    by = {r["key"]: r for r in m}
    out = {}
    for name in ("one_a_day", "ten_a_day"):
        import waste as W
        wa = {r["key"]: r for r in W.amounts()["streams"]}
        revert_kg = wa["splats_in"][name]["kg_year"] + wa["drips_in"][name]["kg_year"]
        reuse_lpbf = wa["lpbf_screen_in"][name]["kg_year"]
        chips_al, chips_cu = wa["chips_al"][name]["kg_year"], wa["chips_cu"][name]["kg_year"]
        out_al = wa["splats"][name]["kg_year"] + wa["drips"][name]["kg_year"]
        # revert replaces half Al and half Cu charges' metal; base-metal prices bound it (additions add to it)
        al_lo, al_hi = PRICES["al_base"][0]
        cu_lo, cu_hi = PRICES["cu_base"][0]
        mix_lo, mix_hi = 0.5 * (al_lo + cu_lo), 0.5 * (al_hi + cu_hi)
        out[name] = dict(
            revert_kg=round(revert_kg, 1), revert_usd=[round(revert_kg * mix_lo), round(revert_kg * mix_hi)],
            lpbf_reuse_kg=round(reuse_lpbf, 1),
            chips_al_kg=round(chips_al, 1), chips_cu_kg=round(chips_cu, 1),
            chips_al_as_scrap_usd=[round(chips_al * x) for x in PRICES["al_scrap_turnings"][0]],
            chips_al_as_base_usd=[round(chips_al * x) for x in PRICES["al_base"][0]],
            chips_cu_as_scrap_usd=[round(chips_cu * x) for x in PRICES["cu_scrap_no1"][0]],
            chips_cu_as_base_usd=[round(chips_cu * x) for x in PRICES["cu_base"][0]],
            last_runs_scrap_kg=round(out_al, 1),
            brass_kg=round(wa["edm_wire"][name]["kg_year"], 1),
            brass_usd=[round(wa["edm_wire"][name]["kg_year"] * x) for x in PRICES["brass_scrap"][0]])
    out["prices"] = {k: dict(usd_per_kg=v[0], source=v[1]) for k, v in PRICES.items()}
    out["checks"] = dict(
        icp="in-house ICP-MS (booked 0.1 h a lot in the twin's QC); outside: $43.75-50 a sample plus $26 digestion "
            "(University of Montana, external)",
        onh="O+N $100, chemistry $85 + $45 to melt chips or powder (Test Metals, 2026); H $158 (MSE Supplies, 2026)",
        per_lot_usd=[100, 260])
    out["time"] = dict(clean_h_per_run=0.1, icp_h_per_lot=0.1, sieve_h_per_run_coarse=0.75,
                       note="twin/revert.py's parameters (ours); a person's time, not the atomizer's")
    return out


# ===================================================================================================== item 5: two numbers
FUSED_G = dict(screen=12.0, e8=70.0)   # a tested part's alloy: 12 g fused a screening build, 70 g an E8 plate (twin)
PUCK_RECOVERY = 0.88                   # Palimaka 2020: Al chips pressed at 500 MPa, 88 % recovered as metal


def metrics() -> dict:
    """Item 5's two numbers for waste.py's two years (notes/recycling.md section 6):

    * **A, new metal per composition tested** (kg): the metal bought, over the compositions that reached a tested
      part. Two bases: the charges' new metal (what the twin buys) and the bar the cups are cut from (machining.py:
      the cups are 44 % of it; the rest is chips).
    * **B, the share of that metal in a tested part**: the alloy fused into the tested builds (12 g a screening build,
      70 g an E8 plate, the twin's figures) over the metal bought. Its inverse is the lab's buy-to-test ratio, the
      counterpart of a production part's buy-to-fly.

    Three cases: the lab until issue 542 (nothing back into a charge), the loop as designed (the revert goes into the
    same composition's next charge, which also saves the bar for the cups it replaces), and the chips pressed back in
    as base metal (the optional pilot, at Palimaka's 88 %). The bar is the charges' new metal over machining.py's 44 %
    yield. Both numbers are modeled from waste.py's rates."""
    import waste as W
    us = W.units()
    wa = {r["key"]: r for r in W.amounts()["streams"]}
    mj = json.loads((OUT / "machining.json").read_text())["bar"]
    yld = mj["Al"]["parts_g"] / mj["Al"]["bar_g"]
    out = dict(fused_g=FUSED_G, bar_yield=round(yld, 4), puck_recovery=PUCK_RECOVERY)
    for name in ("one_a_day", "ten_a_day"):
        u = us[name]
        charge, tested = u["charge_kg"], u["tested"]
        parts = (tested * FUSED_G["screen"] + u["full_builds"] * FUSED_G["e8"]) / 1000.0
        revert = wa["splats_in"][name]["kg_year"] + wa["drips_in"][name]["kg_year"]
        cases = {}
        for case, ch, b in (("before", charge, charge / yld), ("loop", charge - revert, (charge - revert) / yld),
                            ("chips", charge - revert, (charge - revert) / (yld + (1 - yld) * PUCK_RECOVERY))):
            cases[case] = dict(charge_kg=round(ch, 1), bar_kg=round(b, 1),
                               a_charge_kg=round(ch / tested, 3), a_bar_kg=round(b / tested, 3),
                               b_charge=round(parts / ch, 4), b_bar=round(parts / b, 4),
                               buy_to_test_charge=round(ch / parts, 1), buy_to_test_bar=round(b / parts, 1))
        out[name] = dict(tested=round(tested, 1), compositions=round(u["compositions"], 1),
                         tested_parts_kg=round(parts, 2), revert_kg=round(revert, 1), cases=cases)
    out["published"] = dict(
        a=[("Ames Lab's smallest gas atomizer, one charge", "2-2.5 kg of Al (pilot scale 10-12 kg)", "ames_psd"),
           ("conventional gas or plasma atomization", "tens of kilograms", "amazemet2025"),
           ("NIST's lab ultrasonic atomizer", "under 1 kg", "nist_ua2025"),
           ("an atomization service for R&D", "from 50 g", "amazemet2025")],
        b=[("aircraft components made conventionally", "12:1-25:1 (4-8 % in the part)", "gisario2019"),
           ("one bracket, CNC", "7.3:1 (14 %)", "sargioti2026"),
           ("the same bracket, LPBF", "1.2:1 (83 %)", "sargioti2026")])
    return out


# ===================================================================================================== the floor
FLOOR = [
    dict(what="A revert jar per composition with an open lot (skull, splats, oversize, drips)",
         where="the jar store (trays N and O), beside the composition's powder lot; the arm moves it like any jar",
         cost="none: the lab's own jars (a 250 mL jar holds a failed Cu charge, about 140 cm3)",
         why="a bin at the atomizer would gather many compositions' metal in one place; the jar store already "
             "tracks each jar"),
    dict(what="Cleaning the revert after a lot: dross and BN off the skull, splats lifted",
         where="the sieve cell's downdraft enclosure, by hand (scraper, file, natural-fiber brush); within a lot the "
               "heel and a failed run's skull stay in the crucible, so no one stands between runs",
         cost="about $100 of hand tools (ours)",
         why="no powered grinder: it would make fine Al dust; a person between runs costs the lot a day-shift "
             "wait in the twin (notes/recycling.md section 3.2)"),
    dict(what="Unfused LPBF powder back into its lot",
         where="the sieve cell, as now (63 um for Al), then the arm tumbles the lot's jar",
         cost="none", why="the twin already reuses it; this only stops discarding the screening leftovers"),
    dict(what="Scrap by family: each composition's last revert, specimens, failed parts, plates",
         where="a jar per family in the jar store until about a kilogram, then a lidded box per family at the dock",
         cost="about $50 (ours)", why="sold by family through BYU Physical Facilities (notes/waste.md)"),
    dict(what="Chips back to the supplier",
         where="the machining cell's two lidded chip bins (one per metal, already drawn)",
         cost="none; the quote asks for take-back (machining.md item 5)",
         why="about 8 L of chips a day at ten a day: a 150 L bin fills in two to three weeks"),
    dict(what="Optional pilot: chip pucks as base metal",
         where="a 20 t shop press with a 20 mm die (Palimaka 2020: 500 MPa is 157 kN), on the machining cell's open "
               "floor; not placed until the pilot is agreed",
         cost="about $1,000-3,000 (ours)", why="4N-5N Al chips are worth $141-406/kg as base metal and $0.3-0.7 as "
                                               "turnings"),
    dict(what="Not recommended: a chip briquetter",
         where="none", cost="$18,600-25,000 (marketplace units)",
         why="the smallest are rated 20-100 kg/h; the lab makes 1.7 kg of Al and 5.8 kg of Cu chips a day at ten a "
             "day"),
]


# ===================================================================================================== outputs
def model() -> dict:
    lots = twin_lots()
    m = masses(lots)
    inl = inloop(lots)
    return dict(what="Recycling across the whole alloy workflow (issue 542): every stream from charge to tested part, "
                     "its mass a run, a twin campaign (PR #427's round 6 event logs, 730 days) and a year (waste.py), "
                     "its route and what that route needs; in-loop reuse in a composition search against production; "
                     "money, time and the floor. Modeled, not weighed.",
                twin_sha=TWIN_SHA, run_split={f: run_split(f) for f in ("Al", "Cu")},
                assumptions=dict(usable=USABLE, p_fail=P_FAIL, cap=CAP, psd=PSD, recover=RECOVER, charge_g=CHARGE_G),
                routes=ROUTES, streams=streams(), masses=m, inloop=inl, money=money(m, inl), metrics=metrics(), floor=FLOOR,
                sources=SOURCES)


def _g(v):
    if v is None:
        return ""
    if v >= 1000:
        return f"{v / 1000:,.2f} kg"
    if v >= 10:
        return f"{v:,.0f} g"
    return f"{v:.1f} g"


def _kg(v):
    if v is None:
        return ""
    if v >= 1000:
        return f"{v / 1000:,.1f} t"
    if v >= 10:
        return f"{v:,.0f} kg"
    return f"{v:.1f} kg"


PER_WORDS = {"run": "a run", "good_run": "a good run", "failed_run": "a failed run", "screen_build": "a screening build",
             "e8_build": "an E8 plate", "ded_small": "a small DED deposit", "ded_large": "a large DED deposit"}


def markdown(res: dict | None = None) -> str:
    res = res or model()
    arm = "r6_vertical_bofn3_reorder"
    L = ["<!-- streams -->",
         "| Stage | Stream | Al, twin | Cu, twin | Twin campaign, 2 years (vertical, BOFN-3): Al | Cu | A year at one a "
         "day | at ten | Route until now | Route proposed |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for s, mm in zip(res["streams"], res["masses"]):
        pt = s["per_twin"]
        al = f"{_g(pt['Al'][0])} {PER_WORDS[pt['Al'][1]]}" if "Al" in pt else ""
        cu = f"{_g(pt['Cu'][0])} {PER_WORDS[pt['Cu'][1]]}" if "Cu" in pt else ""
        tc = mm["twin_campaign"].get(arm, {})
        y = mm["year"]
        L.append(f"| {s['stage']} | {s['name']} | {al} | {cu} | {_kg(tc.get('Al'))} | {_kg(tc.get('Cu'))} | "
                 f"{_kg(y['one_a_day'])} | {_kg(y['ten_a_day'])} | {s['route_now']} | **{ROUTES[s['route']]}** |")
    L += ["<!-- /streams -->", "", "<!-- needs -->",
          "| Stream | Check | Accept if | Cycles, and what limits them | Cleaning, handling, safety | Kept apart by | "
          "The record |", "|---|---|---|---|---|---|---|"]
    for s in res["streams"]:
        n = s["needs"]
        if s["route"] not in REUSE and not s["alt"] or not (n.get("check") or n.get("limits")):
            continue
        cyc = "; ".join(x for x in (n.get("cycles"), n.get("limit_by")) if x)
        cl = "; ".join(x for x in (n.get("clean"), n.get("safety")) if x)
        L.append(f"| {s['name']} | {n.get('check', '')} | {n.get('limits', '')} | {cyc} | {cl} | "
                 f"{n.get('mixups', '')} | {n.get('record', '')} |")
    L += ["<!-- /needs -->", "", "<!-- inloop -->",
          "| Family, what goes back | Back a run (share of the charge) | Production: one composition, many runs | "
          "Vertical, BOFN-3 and pKGFN-3 | Vertical, fast | Conventional, BOFN-3 | Conventional, fast |",
          "|---|---|---|---|---|---|---|"]
    for fam in ("Al", "Cu"):
        for kind, v in res["inloop"][fam].items():
            a = v["arms"]

            def cell(k):
                x = a.get(k)
                return f"{x['share']:.1%} ({x['of_production']:.0%})" if x else ""
            what = "solid revert" if kind == "solid" else "solid revert and the coarse cut"
            L.append(f"| {fam}, {what} | {v['rho']:.1%} | {v['production']:.1%} | {cell('r6_vertical_bofn3_reorder')}"
                     f" | {cell('r6_vertical_fast_reorder')} | {cell('r6_conventional_bofn3_reorder')} | "
                     f"{cell('r6_conventional_fast_reorder')} |")
    L += ["<!-- /inloop -->", "", "<!-- money -->",
          "| A year | One a day | Ten a day |", "|---|---|---|"]
    mo = res["money"]

    def rng(v):
        return f"${v[0]:,}-{v[1]:,}"
    rows = [("Revert back into charges (kg)", "revert_kg", None), ("... worth, as base metal and additions (low)", "revert_usd", rng),
            ("Unfused screening powder back into lots (kg)", "lpbf_reuse_kg", None),
            ("Al chips (kg)", "chips_al_kg", None), ("... sold as turnings", "chips_al_as_scrap_usd", rng),
            ("... worth as base metal ($40-406/kg)", "chips_al_as_base_usd", rng), ("Cu chips (kg)", "chips_cu_kg", None),
            ("... sold as No. 1 copper", "chips_cu_as_scrap_usd", rng),
            ("... worth as C10100 base metal ($42-90/kg)", "chips_cu_as_base_usd", rng),
            ("Last runs' revert, sent out as scrap (kg)", "last_runs_scrap_kg", None),
            ("Brass EDM wire (kg)", "brass_kg", None), ("... sold", "brass_usd", rng)]
    for label, k, f in rows:
        a, b = mo["one_a_day"][k], mo["ten_a_day"][k]
        L.append(f"| {label} | {f(a) if f else f'{a:,.0f}'} | {f(b) if f else f'{b:,.0f}'} |")
    L += ["<!-- /money -->", "", "<!-- metrics -->"]
    L += metrics_md(res["metrics"])
    L += ["<!-- /metrics -->", "", "<!-- floor -->", "| What | Where | Cost | Why |", "|---|---|---|---|"]
    for f in res["floor"]:
        L.append(f"| {f['what']} | {f['where']} | {f['cost']} | {f['why']} |")
    L.append("<!-- /floor -->")
    return "\n".join(L)


def metrics_md(mt: dict) -> list:
    """Item 5's table for waste.py's two years: A (kg) and B (share, and buy-to-test), charges' basis with the bar's in
    parentheses."""
    L = ["| A year | Until issue 542 | The loop as designed | ... and the chips pressed back in (pilot) |",
         "|---|---|---|---|"]
    for name, words in (("one_a_day", "one a day"), ("ten_a_day", "ten a day")):
        c = mt[name]["cases"]
        L.append(f"| **A**, new metal a composition tested, {words} | " + " | ".join(
            f"{c[k]['a_charge_kg']:.2f} kg ({c[k]['a_bar_kg']:.2f} kg)" for k in ("before", "loop", "chips")) + " |")
    for name, words in (("one_a_day", "one a day"), ("ten_a_day", "ten a day")):
        c = mt[name]["cases"]
        L.append(f"| **B**, its share in a tested part, {words} | " + " | ".join(
            f"{c[k]['b_charge']:.1%} ({c[k]['b_bar']:.1%}); {c[k]['buy_to_test_charge']:.0f}:1 "
            f"({c[k]['buy_to_test_bar']:.0f}:1)" for k in ("before", "loop", "chips")) + " |")
    return L


def _blocks(md: str) -> dict:
    """The markdown's marked blocks: {name: text between <!-- name --> and <!-- /name -->}."""
    out = {}
    for name in ("streams", "needs", "inloop", "money", "metrics", "floor"):
        a = md.index(f"<!-- {name} -->") + len(f"<!-- {name} -->")
        b = md.index(f"<!-- /{name} -->")
        out[name] = md[a:b].strip("\n")
    return out


SENS_FILES = (("twin_sens_fix.json", ""),)    # the final patch's 12 runs: section 3.2's tables
SENS_FIRST = (("twin_sens.json", ""),)       # the first grid, on the patch before the fix (section 5), folded away
REV_WORDS = {"off": "off", "solid": "solid", "coarse": "+ coarse cut"}


def _rev_name(v) -> str:
    """A run's revert option in words: off, solid, + coarse cut, or a dict's label (solid, no person between runs)."""
    if isinstance(v, dict):
        return {"solid-noclean": "solid, no person between runs", "solid-clean0": "solid, no person between runs"}.get(
            v.get("label"), v.get("label") or "custom")
    return REV_WORDS.get(str(v), str(v))


def sens_md(files=SENS_FILES) -> str:
    """The revert switch's two-year runs (recycling_twin.py sens), one table a campaign; '' if none are there."""
    rows = []
    for name, tag in files:
        f = OUT / "recycling" / name
        if f.exists():
            rows += [dict(r, tag=tag) for r in json.loads(f.read_text())["rows"]]
    if not rows:
        return ""
    order = {"off": 0, "solid": 1, "+ coarse cut": 2, "solid, no person between runs": 3}
    rows.sort(key=lambda r: (r["lab"] != "vertical", r["seed"], r["tag"], order.get(_rev_name(r["revert"]), 9)))
    L = []
    for camp, fam in (("flaime_al", "Al"), ("onr_cu", "Cu")):
        L += [f"**{fam}**", "",
              "| Lab, seed | Revert | Runs | Compositions | New metal a composition | Revert share | Saved | Left in "
              "pools at the end | Gap between a lot's runs, median | Failed runs (by revert) | Runs on compositions "
              "whose open-database liquidus is 70 K+ low | Best new | New alloys | Builds |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            c = r["campaigns"][camp]
            off = _rev_name(r["revert"]) == "off"
            g = c["bought_per_composition_g"]
            new_metal = f"{g / 1000:.2f} kg" if g >= 1000 else f"{g:,.0f} g"
            share = "" if off else f"{c['revert_share']:.1%}"
            saved = "" if off else f"${c['usd_saved']:,.0f}"
            left = "" if off else f"{c['stranded_kg']:,.0f} kg"
            failed = f"{c['atomizer_failed']:,}" + ("" if off else f" ({c['failed_by_revert']})")
            cold = c.get("runs_open_liquidus_70K_low")
            cold = "" if cold is None else f"{cold:,}"
            rev = _rev_name(r["revert"]) + r["tag"]
            gap = (c.get("gap_between_runs_h") or {}).get("median")
            gap = "" if gap is None else f"{gap:.1f} h"
            L.append(f"| {r['lab']}, {r['seed']} | {rev} | {c['runs']:,} | {c['compositions']:,} | {new_metal} | "
                     f"{share} | {saved} | {left} | {gap} | {failed} | {cold} | {c['best_new']:.3f} | "
                     f"{c['n_new_alloys']:,} | {c['n_builds']:,} |")
        L.append("")
    return "\n".join(L).rstrip("\n")


def published_md(mt: dict | None = None) -> str:
    """Item 5's published comparisons."""
    mt = mt or metrics()
    L = ["| Number | What | Figure | Source |", "|---|---|---|---|"]
    for k, label in (("a", "A: metal per composition"), ("b", "B: buy-to-fly (the share in the part)")):
        for what, fig, src in mt["published"][k]:
            L.append(f"| {label} | {what} | {fig} | `{src}` |")
    return "\n".join(L)


def twin_metrics_md() -> str:
    """Item 5's two numbers in the twin: the runs on the final patch (twin_sens_fix.json), per lab and revert setting,
    the seeds' range (one value when they agree to the digits shown). A is on the charges' basis; the bar's is A over
    machining.py's yield. '' if the runs aren't there."""
    f = RDIR / "twin_sens_fix.json"
    if not f.exists():
        return ""
    groups = {}
    for r in json.loads(f.read_text())["rows"]:
        if all((r["campaigns"][c].get("metal") or {}) for c in r["campaigns"]):
            groups.setdefault((r["lab"], _rev_name(r["revert"])), []).append(r)
    order = {"off": 0, "solid": 1, "+ coarse cut": 2, "solid, no person between runs": 3}

    def rng(v, fmt):
        lo, hi = fmt(min(v)), fmt(max(v))
        return lo if lo == hi else f"{lo}-{hi}"
    L = ["| Lab | Revert | Seeds | Al: A | Al: B (buy-to-test) | Al: revert share | Cu: A | Cu: B (buy-to-test) | "
         "Cu: revert share |", "|---|---|---|---|---|---|---|---|---|"]
    for (lab, rev), rs in sorted(groups.items(), key=lambda kv: (kv[0][0] != "vertical", order.get(kv[0][1], 9))):
        cells = []
        for camp in ("flaime_al", "onr_cu"):
            ms = [r["campaigns"][camp]["metal"] for r in rs]
            a = [m["new_kg_per_tested"] for m in ms if m["new_kg_per_tested"]]
            b = [m["to_tested_parts"] for m in ms if m["to_tested_parts"]]
            sh = [r["campaigns"][camp]["revert_share"] for r in rs]
            cells += [rng(a, lambda x: f"{x:.2f}") + " kg" if a else "",
                      (rng(b, lambda x: f"{100 * x:.1f}") + " % (" + rng([1 / x for x in b], lambda x: f"{x:.0f}")
                       + ":1)") if b else "",
                      "" if rev == "off" else rng(sh, lambda x: f"{100 * x:.1f}") + " %"]
        L.append(f"| {lab} | {rev} | {len(rs)} | " + " | ".join(cells) + " |")
    return "\n".join(L)


def sources_md() -> str:
    return "\n".join(f"- `{k}`: {v}" for k, v in SOURCES.items())


def notes(path: Path | None = None) -> Path:
    """Write the tables (and the sources) into notes/recycling.md between their markers."""
    path = path or HERE / "notes" / "recycling.md"
    text = path.read_text()
    blocks = _blocks(markdown())
    blocks["sources"] = sources_md()
    if "<!-- sens -->" in text:
        blocks["sens"] = sens_md()
    if "<!-- sens_first -->" in text:
        blocks["sens_first"] = sens_md(SENS_FIRST)
    if "<!-- published -->" in text:
        blocks["published"] = published_md()
    if "<!-- twinmetrics -->" in text:
        blocks["twinmetrics"] = twin_metrics_md()
    for name, body in blocks.items():
        a = text.index(f"<!-- {name} -->") + len(f"<!-- {name} -->")
        b = text.index(f"<!-- /{name} -->")
        text = text[:a] + "\n" + body + "\n" + text[b:]
    path.write_text(text)
    return path


def table(res: dict | None = None) -> str:
    res = res or model()
    out = [f"{'stream':58s} {'Al/unit':>12s} {'Cu/unit':>12s} {'1/day':>9s} {'10/day':>9s}  route"]
    for s, mm in zip(res["streams"], res["masses"]):
        pt = s["per_twin"]
        out.append(f"{s['name'][:58]:58s} {_g(pt['Al'][0]) if 'Al' in pt else '':>12s} "
                   f"{_g(pt['Cu'][0]) if 'Cu' in pt else '':>12s} {_kg(mm['year']['one_a_day']):>9s} "
                   f"{_kg(mm['year']['ten_a_day']):>9s}  {s['route_now']} -> {s['route']}")
    return "\n".join(out)


# ===================================================================================================== the flow diagram
INK, INK2, INK3, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e1", "#fcfcfb"
COL = dict(product="#8a8984", reuse="#2a78d6", out="#6250d6", ehs="#eb6834", kept="#b5b3ab")   # waste.py's slots


def flows() -> list:
    """The year's main flows, kg: (from, to, label, one a day, ten a day, kind). waste.py's streams and units; the
    cups and plugs are the charges' new metal (the charge less the revert it takes), cut from bar at machining.py's
    44 % yield, so the bar, the machining cell and the charge each balance."""
    import waste as W
    res = W.amounts()
    us = res["units"]
    wa = {r["key"]: r for r in res["streams"]}

    def y(*keys):
        return [round(sum(wa[k][n]["kg_year"] for k in keys), 1) for n in ("one_a_day", "ten_a_day")]
    parts = [round(us[n]["new_charge_kg"], 1) for n in ("one_a_day", "ten_a_day")]   # the charges' new metal
    chips = y("chips_al", "chips_cu")
    bar = [round(a + b, 1) for a, b in zip(parts, chips)]
    charge = [round(us[n]["charge_kg"], 1) for n in ("one_a_day", "ten_a_day")]
    good_share = 1 - 1 / W.RUN_FAIL_EVERY
    usable = [round(c * good_share * W.USABLE, 1) for c in charge]
    printed = [round((us[n]["screening_builds"] * W.SCREEN_G + us[n]["full_builds"] * W.FULL_G) / 1000, 1)
               for n in ("one_a_day", "ten_a_day")]
    return [
        ("bar", "mach", "bar", bar, "product"),
        ("mach", "out", "chips", chips, "out"),
        ("mach", "charge", "cups and plugs: new metal", parts, "product"),
        ("charge", "atom", "charges", charge, "product"),
        ("atom", "charge", "revert: splats, skulls, drips", y("splats_in", "drips_in"), "reuse"),
        ("atom", "sieve", "powder", usable, "product"),
        ("atom", "out", "each alloy's last revert", y("splats", "drips"), "out"),
        ("atom", "ehs", "vacuumed fines", y("fines_vac"), "ehs"),
        ("sieve", "kept", "coarse cut", y("surplus"), "kept"),
        ("sieve", "printer", "the cut, printed", printed, "product"),
        ("printer", "printer", "into the next build", y("lpbf_screen_in"), "reuse"),
        ("printer", "ehs", "leftovers of last builds", y("lpbf_screen"), "ehs"),
        ("printer", "kept", "full plates' leftovers", y("lpbf_full"), "kept"),
        ("printer", "test", "parts and plates", y("specimens"), "product"),
        ("test", "out", "specimens, sections", y("specimens"), "out"),
        ("wire", "out", "brass EDM wire", y("edm_wire"), "out"),
    ]


def figure(path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
    from matplotlib.lines import Line2D

    path = path or OUT / "recycling_flow.png"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK})
    W_, H_ = 14.0, 9.0
    fig = plt.figure(figsize=(W_, H_), dpi=150, facecolor=SURF)
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.86])
    ax.set_xlim(-1, 141)
    ax.set_ylim(0, 80)
    ax.axis("off")
    N = {   # node: (x, y, label)
        "bar": (10, 56, "Bar stock\n4N-5N Al, C10100 Cu"),
        "mach": (32, 56, "Machining cell\ncups and plugs"),
        "charge": (54, 56, "Charge\n(with the additions)"),
        "atom": (76, 56, "Atomizer\n(rePowder)"),
        "sieve": (98, 56, "Sieve cell\nlots by cut"),
        "printer": (122, 56, "Printer\n(LPBF; DED for Cu)"),
        "wire": (10, 30, "EDM wire\n(brass)"),
        "ehs": (88, 30, "Hazardous waste\n(BYU Risk Management)"),
        "kept": (98, 73, "Kept until the lab decides\n(the jar store)"),
        "test": (122, 30, "Cut, test,\nsection"),
        "out": (72, 7, "Sent out: back to the supplier, or to scrap recyclers by family"),
    }
    bw, bh = 17.0, 8.0
    for k, (x, y, lab) in N.items():
        ec = {"out": COL["out"], "ehs": COL["ehs"], "kept": COL["kept"]}.get(k, INK3)
        w = 118.0 if k == "out" else (21.0 if k == "kept" else bw)
        h = 5.0 if k == "out" else bh
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    facecolor=SURF, edgecolor=ec, linewidth=1.6, zorder=3))
        ax.text(x, y, lab, ha="center", va="center", fontsize=9.5, color=INK, zorder=4, linespacing=1.3,
                fontweight="bold" if k in ("atom", "charge", "out") else "normal")
    F = flows()
    mx = max(f[3][0] for f in F)

    def lw(v):
        return 1.2 + 7.0 * (v / mx) ** 0.5

    top, low, outy = 51.6, 34.4, 9.9      # the first row's bottom, the second row's top, the out box's top
    geo = {   # (start, end, arc, label center)
        ("bar", "mach"): ((18.9, 56), (23.1, 56), 0.0, (21, 63.6)),
        ("mach", "out"): ((32, top), (32, outy), 0.0, (38.5, 30)),
        ("mach", "charge"): ((40.9, 56), (45.1, 56), 0.0, (43, 63.6)),
        ("charge", "atom"): ((62.9, 57.5), (67.1, 57.5), 0.0, (65, 63.6)),
        ("atom", "charge"): ((70, top), (58, top), -0.9, (57.5, 42.6)),
        ("atom", "sieve"): ((84.9, 56), (89.1, 56), 0.0, (87, 63.6)),
        ("atom", "out"): ((72, top), (56, outy), 0.0, (54.5, 26)),
        ("atom", "ehs"): ((80, top), (85, low), 0.0, (89.5, 44.5)),
        ("sieve", "kept"): ((98, 60.4), (98, 68.6), 0.0, (80.5, 71.5)),
        ("sieve", "printer"): ((106.9, 56), (113.1, 56), 0.0, (110, 63.6)),
        ("printer", "printer"): ((130.9, 58.5), (130.9, 53.5), -1.7, (133.0, 48.6)),
        ("printer", "ehs"): ((116, top), (94, low), 0.0, (113.0, 41.2)),
        ("printer", "kept"): ((117, 60.4), (108.5, 68.6), 0.0, (119.5, 66.8)),
        ("printer", "test"): ((124, top), (124, low), 0.0, (132.5, 39.5)),
        ("test", "out"): ((122, 25.6), (122, outy), 0.0, (130.5, 18.5)),
        ("wire", "out"): ((12, 25.6), (22, outy), 0.0, (8.5, 17)),
    }
    for a, b, lab, (v1, v10), kind in F:
        (x0, y0), (x1, y1), rad, (lx, ly) = geo[(a, b)]
        col = COL[kind]
        arr = FancyArrowPatch((x0, y0), (x1, y1), connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                              mutation_scale=12 + lw(v1), linewidth=lw(v1), color=col, zorder=2,
                              linestyle="--" if kind == "kept" else "-", shrinkA=0, shrinkB=0, alpha=0.9)
        ax.add_patch(arr)
        txt = f"{lab}\n{_kg(v1)}  ({_kg(v10)})"
        ax.text(lx, ly, txt, ha="center", va="center", fontsize=8.3, color=INK2, zorder=5, linespacing=1.25,
                bbox=dict(boxstyle="round,pad=0.2", facecolor=SURF, edgecolor="none", alpha=0.92))
    fig.text(0.012, 0.975, "Recycling across the alloy workflow: where the metal goes in a year", fontsize=14,
             fontweight="bold", va="top", color=INK)
    fig.text(0.012, 0.935, "kg a year at one fully tested alloy a day (the finale's year), with ten a day (PR #332's "
             "R11) in parentheses. Modeled, not weighed: waste.py's rates and machining.py's bar.\nIn-loop reuse "
             "(blue) needs a next run or build of the same composition; a composition search's lots are short, so "
             "most of each alloy's\nlast scraps still go out. The chips are the biggest stream, and they never "
             "enter the loop as drawn: they go back to the supplier.", fontsize=9.2, va="top", color=INK2,
             linespacing=1.4)
    # categorical order blue, orange, violet (validate_palette.js passes it; blue and violet are never adjacent, and
    # every arrow is labeled, reuse arrows loop back, and every sent-out arrow ends in the one box at the bottom)
    handles = [Line2D([], [], color=COL["product"], lw=3, label="the route's own metal"),
               Line2D([], [], color=COL["reuse"], lw=3, label="reused in the loop"),
               Line2D([], [], color=COL["ehs"], lw=3, label="hazardous waste"),
               Line2D([], [], color=COL["out"], lw=3, label="sent out: supplier, recyclers"),
               Line2D([], [], color=COL["kept"], lw=3, ls="--", label="kept until the lab decides")]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.995, 0.985), ncol=1, frameon=False,
               fontsize=8.6)
    fig.text(0.012, 0.012, "recycling.py; notes/recycling.md. Line width grows with the one-a-day mass.",
             fontsize=8.2, color=INK3, va="bottom")
    fig.savefig(path, dpi=150, facecolor=SURF)
    plt.close(fig)
    return path


def main(argv: list[str]) -> None:
    if argv[:1] == ["table"]:
        print(table())
        return
    if argv[:1] == ["markdown"]:
        print(markdown())
        return
    if argv[:1] == ["notes"]:
        print(notes())
        return
    res = model()
    res["flows"] = [dict(src=a, dst=b, what=lab, kg_year_one_a_day=v[0], kg_year_ten_a_day=v[1], kind=k)
                    for a, b, lab, v, k in flows()]
    OUT.mkdir(exist_ok=True)
    (OUT / "recycling_model.json").write_text(json.dumps(res, indent=1) + "\n")
    print(table(res))
    print(figure())


if __name__ == "__main__":
    main(sys.argv[1:])
