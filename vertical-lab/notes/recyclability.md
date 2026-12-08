# Recyclability of metals and alloys: what limits it, and what research could design for it (issue 545)

Sterling, on [issue 545](https://github.com/vertical-cloud-lab/byu-vcl/issues/545): "Perhaps more important would be
just exploring the idea of recyclability, not necessarily using that in our own research, but to what extent certain
metals are able to be recycled." The question is Ju Li's (MIT). Issue 542 and
[PR #544](https://github.com/vertical-cloud-lab/byu-vcl/pull/544) took the other one, reusing the lab's own scrap, and
found it matters little for a composition search
([`notes/recycling.md` on PR #544's branch](https://github.com/vertical-cloud-lab/byu-vcl/blob/claude/issue-542-20261207-2350/vertical-lab/notes/recycling.md)).
This note is about the alloys: how well each metal is recycled, what limits it, who designs alloys for it, and which of
those directions this lab could take up. It is literature and ideas. It changes no scene, twin or render code, and
leaves PR #544's note as it is.

Every number has a source in [Sources](#sources), keyed by author and year in the text. Each source is marked by kind
([PR] peer-reviewed, [Rep] intergovernmental or NGO report, [Gov] government or national lab, [Ind] industry
association, [Std] standard, [Ven] vendor, [T] trade press, [Th] thesis, [Pre] preprint, [Lab] this lab's own models)
and by how it was read: the full text unless it says "abstract" or "snippet" (a search engine's summary only). Five
searches ran side by side on 2026-12-08; the figures this note leans on were checked against their sources a second
time ([how](#how-this-was-done)).

## In short

- **The base metals are recycled well at end of life; the elements alloyed into them mostly are not.** UNEP's 2011
  table puts aluminum, copper, iron, nickel, titanium, cobalt, niobium, manganese, chromium, zinc and tin above 50 %,
  and vanadium, lithium, scandium, zirconium and every rare earth (cerium and erbium among them) below 1 %
  (UNEP 2011). The EU's 2023 study, which counts old scrap against all supply, gives copper 55 %, aluminum 32 %, nickel
  16 %, and 0-1 % for scandium, lithium, niobium, titanium metal and the rare earths (EU 2023). Graedel's group draws
  the design lesson: critical metals used "in low concentrations in alloys unlikely to be routinely recycled should be
  avoided if possible" (Graedel et al. 2022). Scandium, erbium, lithium and cerium are in the lab's aluminum space.
- **Recycling saves most of the energy.** Recycled aluminum takes 8.3 GJ/t of primary energy against 186 GJ/t for
  primary (IAI, 2019 data). Scrap-based electric-arc steel emits 0.69 t CO2 per tonne against 2.34 t for the blast
  furnace route (worldsteel 2026, 2024 data).
- **What limits it is chemistry more than collection.** Remelting cannot take most alloying elements out.
  - In aluminum, 39 of 45 elements studied stay in the melt, among them Fe, Si, Cu and Mn; only Be, Ca and Mg oxidize
    out and Cd, Hg and Zn evaporate (Nakajima et al. 2010, via Hiraki et al. 2014).
  - In steel, Cu, Sn, Ni, Mo and Co stay (Nakajima et al. 2009). Copper above 0.1 wt % and tin above 0.04 wt % make
    steel crack in hot working (Raabe 2023).
  - So scrap is diluted with primary metal or cascaded into tolerant products: cast aluminum, rebar. The cast-aluminum
    sink is not growing as fast as the scrap, and electric cars make it worse (Modaresi & Müller 2012; Billy & Müller
    2022).
  - Too many grades make it worse: the Aluminum Association's 2018 table lists 486 active wrought aluminum alloys (our
    count of it), and worldsteel counts more than 3,500 steel grades. So do coatings and melt losses: foil keeps
    69.8 % of its mass as metal through remelting, beverage cans 92.6 % (Boin & Bertram 2005).
- **Designing alloys for recyclability is a real, recent field, mostly aluminum and mostly European.**
  - Raabe's group (Max Planck, Düsseldorf) asks for "scrap-compatible and composition-tolerant" alloys (Raabe et al.
    2022).
  - Leoben (Pogatscher's group) designs crossover alloys and high-iron 6xxx: a 6016 variant with 1.4 % Fe and 1.1 % Mn
    reached about 25 % elongation (Trink et al. 2022).
  - MIT (Gaustad, Olivetti, Kirchain, 2007-2010) framed alloy design for recycling as an optimization of "potential
    scrap usage". A 2026 MIT thesis puts that in a Bayesian-optimization loop: 7 % more scrap use for North American
    transport alloys, in simulation (Montanelli 2026).
  - In additive manufacturing, fast solidification holds about ten times the equilibrium iron in solution in laser
    powder-bed fusion (LPBF) aluminum (Takata et al. 2025), and powder atomized from mixed scrap printed at 399 MPa
    yield and 6.8 % elongation with half the powder's carbon footprint (Monti et al. 2025).
- **What we did not find:** a closed-loop experimental campaign with impurity tolerance as an objective, for any alloy;
  any study of how scandium-, erbium- or lithium-bearing AM alloys fit scrap streams; any alloy design aimed at copper
  scrap, or a recycled-content figure for cupronickels or nickel-aluminum bronze.
- **What fits this lab** ([section 3](#3-what-fits-the-vertical-lab)), best first:
  1. scrap tolerance as a second objective for LPBF aluminum: dose iron (and Si, Cu, Zn) into a few compositions, then
     search with tolerance as an objective. The lab's own space caps iron at 0.5 wt %, below what 6061 (0.7) or can
     stock (0.8) allow;
  2. upcycling a known scrap with the atomizer: the search chooses small additions to a fixed scrap charge;
  3. a recyclability score inside the search, in the twin first, with no lab runs;
  4. crossover Al-Mg-Zn(-Cu) alloys for LPBF, which the lab's space already contains;
  5. copper-nickel alloys that tolerate copper scrap's tramp elements, for DED: the weakest fit.

  It does not fit sorting, solid-state recycling, refining chemistry, or steel, titanium and nickel alloys.
- **Ju Li's own recycling work is on battery materials**: direct recycling, relithiation and upcycling of cathodes,
  2022-2025. We found no paper of his on metal scrap or alloy recyclability.

## 1. The state of metal recycling, by metal

### 1.1 How much is recycled, and what it saves

Three measures, which must not be compared directly:

- **End-of-life recycling rate (EOL-RR)** (UNEP 2011): the share of metal in discarded products that is recycled
  *functionally*, as that metal, rather than lost or carried along as an impurity.
- **Recycled content (RC)** (UNEP 2011): scrap, new and old, as a share of the metal going into production.
- **End-of-life recycling input rate (EOL-RIR)** (EU 2023): old scrap as a share of all EU supply. It is much lower
  for metals whose demand is growing, or whose scrap is mostly new scrap. Titanium is above 50 % by UNEP's measure and
  1 % by the EU's, because UNEP's own old-scrap ratio for it is 11 %: most titanium scrap is machining scrap.

| Metal | EOL-RR, UNEP 2011: global bin (its table's values) | RC, UNEP 2011 | EOL-RIR, EU 2023 | United States, USGS 2026 (2025 data) |
|---|---|---|---|---|
| Aluminum | > 50 % (42, 60, 70 %) | 25-50 % (34-36 %) | 32 % | old scrap about 28 % of apparent consumption; 3.6 Mt of scrap, 56 % new and 44 % old |
| Copper | > 50 % (43, 53 %) | 10-25 % (table: 20-37 %) | 55 % | scrap about 30 % of supply; brass and wire-rod mills recover about 80 % of the copper from scrap |
| Iron and steel | > 50 % (70-90 %) | 25-50 % (28-52 %) | 31 % (iron ore) | 80-90 % of scrap recycled over the decade; structural steel 97 %, appliances 78 %, containers 62 % |
| Stainless steel | no rate of its own (see Cr, Ni) | | | worldwide, at least 95 % collected at end of life and 48 % recycled content in 2019; 83 % in the US, 85 % in Europe, 31 % in China (ISSF studies, snippets) |
| Nickel | > 50 % (57, 58-63 %) | 25-50 % (29, 41 %) | 16 % | scrap about 60 % of apparent consumption |
| Titanium | > 50 % (91 %, US only) | 10-25 % (table: 52 %, US only) | 1 % (titanium metal) | scrap figures withheld; 62 kt used in 2019 (50 kt by the titanium industry, 10 kt by steel) |
| Cobalt | > 50 % (68 %) | 25-50 % (32 %) | 22 % | scrap 25 % of consumption |
| Niobium | > 50 % (50, 56 %) | > 50 % (table: 22 %) | 0 % | perhaps up to 20 % of apparent consumption |
| Chromium | > 50 % (87, 93 %) | 10-25 % (18, 20 %) | 21 % | 21 %, in stainless scrap |
| Manganese | > 50 % (53 %) | 25-50 % (37 %) | 9 % | negligible as manganese |
| Zinc | > 50 % (19-60 %) | 10-25 % (18, 27 %) | 34 % | not quantified |
| Tin | > 50 % (75 %) | 10-25 % (22 %) | 31 % | old scrap 22 % of apparent consumption |
| Molybdenum | 25-50 % (30 %) | 25-50 % (33 %) | 30 % | up to 30 % of supply |
| Magnesium | | | 13 % | |
| Zirconium | < 1 % | 1-10 % | 12 % | recycled, not quantified |
| Vanadium | < 1 % | no data | 6 % | catalysts only |
| Lithium | < 1 % | < 1 % | 0 % | battery plants under construction |
| Scandium | < 1 % | no data | 0 % | "None" |
| Rare earths | < 1 % for every one | cerium 1-10 %, erbium < 1 % | 1 % (light and heavy) | small amounts from magnets |
| Silicon metal | | | 0 % | |

Sources: UNEP 2011 (figures 4 and 5 for the bins, tables C1, D1 and F1 for the values), EU 2023 (annex 11), USGS 2026,
stainless from worldstainless pages quoting KIT's study (snippets only).

What recycling saves, per tonne:

| Metal | Primary | Secondary | Source |
|---|---|---|---|
| Aluminum | 186 GJ of primary energy (mine to cast house, global, 2019); 14.8 t CO2e (2023) | 8.3 GJ, 95.5 % less; 0.5-0.6 t CO2e of process emissions, which the IAI says "do not represent the carbon footprint" | IAI 2019/2024 |
| Steel | blast furnace route 2.34 t CO2 per tonne of crude steel | scrap-based electric arc furnace 0.69 t (2024 data); worldsteel credits each tonne of scrap with 1.5 t CO2 avoided | worldsteel 2026; worldsteel 2021 |
| Stainless | | about 4.5 t CO2 saved per tonne of stainless scrap | Raabe 2023 |
| Copper | cathode 3,965 kg CO2e and 46,700 MJ of fossil energy (global, 2019; the data set includes some secondary cathode) | no primary source found for the often-quoted saving | ICA 2023 |
| Titanium | Kroll route 361 MJ/kg, cradle to gate | no verified remelting figure | DOE 2017, citing Norgate |
| Nickel, cobalt, lithium | | recycled about 80 % lower in greenhouse gases | IEA 2024 (snippet) |

What the tables say:

- **The base metals go round.** Iron, aluminum, copper, nickel, chromium and cobalt are valuable, are collected, and
  are recycled at end of life at 50-90 %. Recycled content is lower because demand grows faster than products are
  discarded: Raabe (2023) puts demand above the available scrap "by about two-thirds".
- **The minor alloying elements are lost by dilution.** Scandium, lithium, vanadium, zirconium and the rare earths
  are below 1 % by UNEP's measure. Their atoms are not destroyed: they ride along in the base metal's scrap, where at
  best they are a harmless impurity and at worst a tramp element, or they go to slag. Graedel, Reck and Miatto (2022)
  conclude that "the use of critical metals in low concentrations in alloys unlikely to be routinely recycled should
  be avoided if possible". That describes scandium (0-0.8 wt %), erbium (0-0.5) and lithium (0-2) in the lab's
  aluminum space.
- **The data are old and thin.** UNEP's bins are still the only global table; most of its values are from 2001-2010,
  many are US only, and its own tables disagree with its bins for copper, niobium and titanium. Nobody has re-issued
  it. The EU and USGS figures are newer, but regional and on other definitions.

### 1.2 What limits it

#### Remelting cannot take most alloying elements out

Nakajima's group (Japan's National Institute for Environmental Studies and Tohoku University) computed, element by
element, where each one goes when scrap is remelted: into the slag as an oxide, into the gas, or staying in the metal.

| Base metal | Leaves (slag or gas) | Stays in the melt | Source |
|---|---|---|---|
| Aluminum | Be, Ca and Mg oxidize into the slag; Cd, Hg and Zn evaporate. A chloride flux also takes Ca, Ce, Dy, Ho, La, Li, Mg and Sr | "the other 39 elements, including Cu, Si, Fe, and Mn" | Nakajima et al. 2010, via Hiraki et al. 2014 |
| Iron (steel) | Zn, Pb and Ag to the gas; the rest to the slag | Fe, Cu, Sn, Ni, Co, Mo and W | Nakajima et al. 2009 |
| Copper (converter) | Fe, Cr, Al and Mn to the slag; Zn and Pb out as dust | Cu, the precious metals and Bi | Nakajima et al. 2009 |

- **Aluminum is the hardest to refine.** Changing oxygen pressure, temperature or flux "is quite limited compared to
  that for iron and copper production, owing to aluminum's relatively low melting point and strong affinity for
  oxygen" (Nakajima et al. 2010, abstract). Varying the process does not help much for any base metal, "except for
  lead and tin in copper" (Nakajima et al. 2011, abstract).
- **For the lab's aluminum elements:** remelting can take out Mg, Li, Ce and Zn, and nothing else named. Cu, Si, Fe
  and Mn stay. Cr, Zr, Ti, Ni and Sn are presumably among the 39 that stay; we did not see Sc or Er on either list.
- **The elements remelting removes are the ones the lab loses when it doesn't want to.** PR #544 collected the cases:
  an ultrasonic atomizer took a gold alloy's zinc from 2.42 to 0.90 wt % in one melt (Żrodowski et al. 2021), and
  off-spec Scalmalloy remelted under salt lost most of its magnesium, 4.6 to 0.25-0.95 wt % (Becker & Friedrich 2021).

#### Steel: copper and tin

- **The limit.** Copper causes hot shortness "at such low concentrations as 0.1 wt %", and tin "at concentrations as
  low as 0.04 wt %" (Raabe 2023). Flat products need less than 0.06 wt % Cu (UBA 2025, citing Daehn et al. 2017) or
  less than 0.1 (Daehn et al. 2019, abstract); long products are "usually less than 0.4%" (Raabe 2023); rebar
  tolerates 0.4 (Daehn et al. 2017, snippet).
- **The scrap.** Shredded end-of-life vehicle scrap carries 0.23-0.7 % Cu (UBA 2025). Copper is managed by sending
  scrap to tolerant products and diluting it with ore-based iron, which works "until 2050 assuming perfectly
  coordinated trade and extensive dilution, but this strategy will become increasingly impractical" (Daehn et al.
  2017, abstract).
- **No fix yet.** "Once copper attaches during hammer shredding, no commercial process beyond hand-picking exists to
  extract it" (Daehn et al. 2019, abstract). Dismantling before shredding gets steel scrap below 0.1 % Cu, and modern
  plants below 0.08 % (UBA 2025).

#### Aluminum: iron, silicon, copper and zinc, and a sink that is filling

- **The specifications are tight for wrought alloys** (Aluminum Association 2018, maxima in wt %):

  | Alloy | Use | Fe | Si | Cu | Zn |
  |---|---|---|---|---|---|
  | 6063 | extrusions | 0.35 | 0.20-0.6 | 0.10 | 0.10 |
  | 5182 | can ends, car panels | 0.35 | 0.20 | 0.15 | 0.25 |
  | 5754 | car panels | 0.40 | 0.40 | 0.10 | 0.20 |
  | 6016 | car body sheet | 0.50 | 1.0-1.5 | 0.20 | 0.20 |
  | 7075 | aerospace | 0.50 | 0.40 | 1.2-2.0 | 5.1-6.1 |
  | 6061 | general | 0.7 | 0.40-0.8 | 0.15-0.40 | 0.25 |
  | 3104 | can bodies | 0.8 | 0.6 | 0.05-0.25 | 0.25 |

  Structural die castings made from primary metal hold iron "below 0.15 wt%" (Raabe et al. 2022).
- **Scrap cascades down to castings.** Post-consumer aluminum "is currently recycled using strategies of downgrading and
  dilution, due to difficulties in refining", into "the bottom reservoir of the aluminum downgrading cascade, which is
  formed by secondary castings, mainly used in automotive applications" (Modaresi & Müller 2012, abstract).
  - That paper predicted "a nonrecyclable scrap surplus by around 2018 ± 5 if no additional measures are taken",
    growing to 0.4-2 kg per person a year by 2050.
  - Electric cars use more wrought aluminum and fewer engine castings, "leading to a surplus of mixed alloys and
    castings scrap which can only be mitigated through the introduction of alloy sorting technologies and/or an
    increase in vehicle lifetime" (Billy & Müller 2022, abstract).
  - We found no measurement saying whether the surplus has arrived.
- **Dilution.** PNNL writes that recycling post-consumer aluminum by melting "typically requires" adding "20-30 percent
  newly produced aluminum" (PNNL, a licensing page). Raabe et al. (2022) say even the tolerant 6061 can need
  "significant dilution with primary aluminum" (snippet). We found no source that quantifies it per scrap stream.
- **Melt losses grow with surface area.** In a European model of 2002 scrap, foil kept 69.8 % of its mass as metal,
  beverage cans 92.6 %, building scrap 94.7 %, all scrap 91.5 %; coated packaging is 24.7 % foreign material (Boin &
  Bertram 2005). Machining chips, with more than 1,000 m² of surface a tonne, lose up to 16 % with a flux and 20-25 %
  without, against 3.7-5.4 % for aluminum overall (Duflou et al. 2015). Electric furnaces lose 0.5-3 %, fuel-fired
  ones 5-8 % (Capuzzi & Timelli 2018).
- **Coatings and paints** bring in Cr, Co, Pb and Mg. Titanium from TiO2 pigment stays dissolved below 0.15 wt % and
  forms brittle Al3Ti above it (Capuzzi & Timelli 2018).
- **Mixed sheet.** Sheet scrap "can belong to completely different alloy classes (such as 1xxx, 3xxx, 5xxx, 6xxx, and
  7xxx), which should not be mixed when melting new alloys" (Raabe 2023). Scrap is collected by product, not by
  alloy.

#### Copper

- **Grades of scrap.** The best scrap is melted and cast without refining; lower grades are fire-refined and then
  electrorefined (JRC 2011, snippet). In brass and bronze scrap, the alloying elements "mostly accumulate in the slag
  and flue dust", and iron "increases the electrical resistivity of copper substantially" (Raabe 2023).
- **Lead and lead-free brass don't mix.** Bismuth and silicon from lead-free brasses "can irreversibly concentrate over
  time in the metal stream and are impossible to remove from the melt with economic production", so leaded and
  lead-free scrap must be kept apart (Copper Development Association, snippet). An ISRI leaded-brass grade caps Bi and
  Si below 0.01 % each (snippet).
- **Cupronickels** (the lab's Cu space): C70600 (90-10) allows Pb 0.05, Zn 1.0, Fe 1.0-1.8 and Mn 1.0 wt %; C71500
  (70-30) Fe 0.40-1.0; for welding, Zn 0.50 and Pb, P and S 0.02 each (CDA datasheet). Iron and manganese are
  deliberate additions. The elements scrap must keep low are Pb, S, P and Zn.
- We found no recycled-content figure for cupronickels or nickel-aluminum bronze (NAB), and no NAB impurity limits.

#### Titanium, nickel superalloys and stainless steel

- **Titanium.** Conventional ingot melting takes "roughly 30%" scrap at most, newer routes about 60 % (JRC 2024).
  Airframe scrap is mostly cut up for ferrotitanium, and "only a negligible fraction" is remelted (JRC 2024). Large
  aircraft parts are often more than 90 wt % machined away, and some 1,500 planned airliners will leave about
  220,000 t of "oxygen- and iron-contaminated chips", which "can currently mostly only be downcycled" (Raabe 2023).
  Estimates of the share going to ferrotitanium run from about a quarter to more than half, none of them primary.
- **Nickel superalloys.** Single-crystal alloys cap tramp elements at parts per million: Pb about 1, Se 0.5, Te 0.2,
  Bi 0.2, S 3 (one patent, snippet). We found nothing on how much revert they take.
- **Stainless steel** is the closed loop the others aren't: about 95 % is collected at end of life, 70 % going back
  into stainless and 25 % into carbon steel (KIT study for ISSF, snippet), because Ni, Cr and Mo are worth recovering
  and stay in the melt.

### 1.3 What additive manufacturing changes

- **AM makes its own scrap**: unfused powder, supports, failed builds and spatter. Unfused powder can be reused until
  oxygen ends it, titanium first, then aluminum ([PR #544, section 2.2](https://github.com/vertical-cloud-lab/byu-vcl/blob/claude/issue-542-20261207-2350/vertical-lab/notes/recycling.md#22-reuse-cycles-blends-and-what-limits-them)).
  We found no measured share of powder lost to supports and failed builds. AM is reckoned economic at a buy-to-fly
  ratio near 12:1 (a NATO paper, snippet); the lab's own buy-to-test ratio is about 31-34:1 (PR #544).
- **AM can carry more impurity, because it solidifies fast.**
  - In LPBF aluminum the melt pools held about 1.1 % Fe in solution, against an equilibrium solubility of about 0.1 %.
    Al-2.5Fe-2Mn-1.5Ti reached about 390 MPa with 14-17 % elongation, and Al-2.5Fe-2Cu-2Mn about 450 MPa (Takata et al.
    2025). The alloys were designed around the Fe, Mn, Cu and Ti that aluminum scrap carries, but the powders were
    gas-atomized by a powder maker (Toyo Aluminum), and the paper does not say they were made from scrap.
  - Titanium with 0.34-0.50 % O and 3.17-3.32 % Fe, deposited by DED, reached 1,034-1,194 MPa with 9.0-21.9 %
    elongation; cast, the same kind of alloy had more than 50 % less elongation at similar strength. The feed was
    blended pure titanium, iron and TiO2 powders; off-grade sponge, 5-10 % of all titanium sponge, is the proposed
    source (Song et al. 2023).
  - Conventional fast processes show the same: twin-roll-cast 6063 kept its bendability up to 3 wt % Fe, and
    spray-formed 6061 at 1.4 wt % Fe matched conventional 6061 (Suzuki et al. and Pereira et al., via Raabe et al.
    2022).
- **AM can start from scrap.**
  - Monti et al. (2025) gas-atomized an Al-5Cu-3Ti-1Cr-1Fe alloy from 100 %-recycled 2024 ingot, tested Ti-6Al-4V bars
    and 316L scrap. Printed by LPBF it gave 399 MPa yield, 489 MPa tensile strength and 6.8 % elongation, against 438,
    520 and 4.2 % from virgin metal. The scrap powder's footprint was 15.5 kg CO2/kg against 31.5. The printing step
    itself was 15.2 kg CO2/kg deposited, as much again.
  - Ultrasonic atomizers take small and odd feedstock. AMAZEMET sells the lab's rePowder for "failed printouts, unused
    powder, scrap or waste powder from other processes" (AMAZEMET, vendor). In a rePowder, uncleaned CuAl10Ni5Fe5 (NAB)
    grinding chips gave 77 % powder, and oxygen fell from 0.0727 % to 0.0125 % as the slag floated off (Müller et al.
    2023).
  - Industry runs this at scale for established alloys. 6K Additive makes powder from machining chips and turnings, and
    its commissioned study claims 91 % less energy for nickel than conventional atomization (vendor, snippet).
    Continuum Powders turned 16,182 kg of Siemens Energy's superalloy scrap into powder in five months of 2024 (trade
    press, snippet). A Virginia plant making titanium powder from scrap started in late 2024, aiming at 1,400 t a year
    by 2027 (USGS 2026).
- **AM-only alloys have hardly been looked at as scrap.** Aluminum-cerium is the only family with a scrap-stream
  study: an economic model and lab tests of Ce in aluminum recycling streams (Iyer et al. 2018, abstract). We found
  nothing for scandium alloys (Scalmalloy), A20X, Zr-inoculated 7A77, Al-Fe-Ni or GRCop, after a limited search. A
  part's scandium would stay in the melt and be diluted into whatever stream took it, worth nothing there (our
  inference from section 1.2).
- **Printing, not metal, dominates AM's energy.** For AlSi10Mg, bulk metal is about 189 MJ/kg and atomization adds
  about 8 MJ/kg, while an efficient LPBF build takes about 566 MJ/kg (Faludi et al. 2017, via Monti et al. 2025).

## 2. Research that treats recyclability as a design target

### 2.1 Alloys that tolerate scrap's impurities

- **The framing.** Raabe et al. (2022) want alloys "designed upfront to become scrap-compatible and
  composition-tolerant". Their levers: "fewer alloys" (uni- and crossover alloys), "scrap-tolerant alloys", less use
  of critical elements, and "compositionally lean alloys, which realize properties less through fine-tuning of
  composition than through processing". Raabe, Tasan and Olivetti (2019) and Raabe (2023) make the wider case.
- **Aluminum castings: manganese neutralizes iron.** A Mn:Fe ratio near 0.5 turns needle-shaped β-Al5FeSi into
  compact α-Al(Fe,Mn)Si (Raabe et al. 2022).
  - AlSi10Mg die castings with about 0.55 % Fe and 0.4-0.6 % Mn reached a 150 MPa yield with 13 % elongation (Boesch
    et al., via Raabe et al. 2022).
  - A recycled Al-Si-Mg die-casting alloy with about 0.44 % Fe and Fe:Mn = 2 matched three primary alloys held to
    ≤ 0.2 % Fe: 7.4 % elongation as cast, 9.1 % after T6 (Cinkilic et al. 2022, abstract).
  - Tolerance is element by element: AlMg5Si2Mn takes iron up to 0.25 %, but 0.4 % Cu halves its elongation (Ji et
    al. 2012, via Raabe et al. 2022).
- **Wrought aluminum with iron on purpose.** A 6016 variant with 1.4 % Fe, 1.1 % Mn and its silicon raised to 1.9 %
  carries about 10 vol % of iron-rich phases, yields about 38 MPa higher than 6016, and elongates about 25 %, at lab
  scale with fast solidification (Trink et al. 2022). Industry versions publish little: Novelis's RC5754 has "up to 75
  percent recycled content" (Novelis 2016), and ORNL's RidgeAlloy is cast entirely from post-consumer car-body sheet
  (ORNL 2025), but neither release gives a composition or properties.
- **Aluminum-cerium likes iron.** Iron added to Al-Ce casting alloys raised strength slightly and ductility
  significantly (Moodispaw et al. 2024, abstract). The lab's space holds Ce up to 6 % and iron only to 0.5 %.
- **Titanium:** Ti-O-Fe by AM, above (Song et al. 2023).
- **Steel and copper:** we found no alloy designed to tolerate copper in steel, with numbers, and nothing for copper
  alloys. Raabe (2023) sets the steel target the other way round, cutting copper "below 0.1 wt %".

### 2.2 Fewer, more versatile compositions

- **Crossover alloys** (Leoben) combine 5xxx with 2xxx or 7xxx: age-hardenable magnesium-rich alloys that "do not fit
  into the current alloy classification scheme" and avoid "a multi material mix that diminishes the recyclability of
  the final product" (Stemper et al. 2022, abstract). Al-Mg-Si-Fe alloys (above) are a crossover of 6xxx with the
  iron-rich 8xxx foil alloys (Trink et al. 2022). Raabe et al. (2022) quote 300-550 MPa for a crossover variant of 5182
  with Zn, Cu and Ag, but cite a source that does not seem to contain it; we could not trace the number.
- **Uni-alloys.** In simulation, designing a can "unialloy" for recycling adds 3.2 % more scrap use than designing the
  current alloys (Montanelli 2026). Das, Green and Kaufman (2007) proposed recycle-friendly automotive alloys; we saw
  it cited, not read. A Novelis engineer says uni-alloy designs "reduce complexity in both pre- and post-consumer
  recycling", but car makers' practice slows their adoption (trade press, snippet).
- **The lab's aluminum space contains the crossover region:** Mg up to 5, Zn up to 8 and Cu up to 4 wt %, with
  Mg + Zn + Li ≤ 10 and Cu + Mg ≤ 5.

### 2.3 Design for recycling as an optimization problem

- **Scrap blending under uncertainty.** Gaustad, Li and Kirchain (2007, abstract) showed that a chance-constrained
  batch plan, which uses the statistics of scrap composition, takes more scrap than "window narrowing" at the same risk
  of an off-spec batch.
- **The same model as an alloy-design tool.** Gaustad, Olivetti and Kirchain (2010, abstract) measure an alloy's
  recyclability as its "potential scrap usage": the most scrap a producer could put into it, given the scraps
  available, their compositions and yields, and the alloy's composition window. The model's sensitivities show which
  composition limit to relax for the most extra scrap.
- **2026: Bayesian optimization.** Montanelli's MIT thesis (advised by Olivetti) joins dynamic material-flow analysis,
  economic feedback and batch design "in a Bayesian optimisation framework". Its optimal North American transport
  alloys "achieve a 7% increase in scrap usage, corresponding to 200-400 kt/year"; 2xxx alloys give the best trade-off
  of yield strength against scrap usage. The work is computational (Montanelli 2026, abstract).
- **Footprint per unit of strength.** Jarfors et al. (2020) rank aluminum's alloying elements by strength gained per
  unit of energy or greenhouse gas; manganese comes out best (via Raabe et al. 2022).
- **Machine learning with scrap or sustainability objectives** is newer and mostly preprints:
  - ductile iron designed from 100 % scrap, with up to 73 % higher tensile strength and 8 % lower cost, and 3-6 designs
    tested a round (Yang et al. 2025, preprint);
  - magnesium alloys with cost and CO2 as objectives (Li et al. 2026, preprint, abstract);
  - high-entropy alloys scored by end-of-life recycling rate (a 2024 paper in *Materials & Design*, snippet) or by
    embodied energy, supply risk and cost over 50,000 candidates (a 2026 paper in *J. Mater. Chem. A*, snippet).
- **Nobody, as far as we found, has run a closed-loop experimental campaign with impurity or scrap tolerance as an
  objective**, for aluminum, copper or anything else. Raabe et al. (2022) list machine learning for scrap-tolerant
  aluminum as an open question; their worked example targets hardness. This rests on about ten searches, not a sweep
  of the literature, and preprints move fast.

### 2.4 Sorting, composition measurement and solid-state recycling

- **Sorting by alloy is now industrial for aluminum.**
  - TOMRA's laser-induced breakdown spectroscopy (LIBS) sorter, launched in 2023, splits 5xxx from 6xxx scrap at more
    than 95 % purity and 3-7 t/h; TOMRA says XRF and standard LIBS sorters can't keep up at industrial rates (TOMRA
    2023, vendor).
  - Cameras and deep learning separate cast from wrought scrap at up to 98 % accuracy on a conveyor (Díaz-Romero et
    al. 2021, abstract).
  - Reviews: Gaustad, Olivetti and Kirchain (2012) on sorting and impurity removal, and Brooks et al. (2019).
  - In hand-held use LIBS reads light elements in seconds where XRF takes 30-60 s, and LIBS can detect lithium in
    aerospace aluminum (Recycling Today 2015). The lab's XRF can't see lithium; its ICP-MS can.
- **Solid-state recycling skips the melt, so nothing dissolves.**
  - PNNL's ShAPE extruded billets of shredded "Twitch" scrap, blended with clean pre-consumer 6061, into tubes with
    tensile properties "comparable to AA 6061 yet without homogenizing or adding primary aluminum", saving 85 % of the
    energy and CO2 of extruding primary metal (Taysom et al. 2025, abstract). PNNL says ShAPE tolerates excess iron,
    without giving a limit (PNNL, licensing page).
  - PNNL also blended scrap with Cu, Zn and Mg in the solid state into a designed alloy it calls "200 percent stronger"
    than conventional recycled aluminum (PNNL 2024; Li et al. 2024).
  - Extruding chips directly cuts the environmental impact by a factor of 3-4 against remelting, and spark plasma
    sintering by about 2 (Duflou et al. 2015).

### 2.5 Metrics and their use as objectives

- **Material Circularity Indicator** (Ellen MacArthur Foundation with Granta, 2015, extended in 2019 to biological
  materials). Virgin material V = M(1 − F_R − F_U − F_S), from the product's mass M and its recycled, reused and
  sustainably grown fractions. A Linear Flow Index LFI = (V + W) / (2M + (W_F − W_C)/2), with W the unrecoverable
  waste. Then MCI = max(0, 1 − LFI · F(X)), where X is the product's utility (lifetime and intensity of use against an
  average product), and F(X) = 0.9/X in the usual statement (EMF 2019; the equations are font-encoded in the PDF, so
  these forms are decoded from its text, and F(X) was not read). **It scores a product's flows, not its composition**,
  so it can't tell a scrap-tolerant alloy from an intolerant one unless the recycled fraction F_R is itself computed
  from the composition, which is what "potential scrap usage" does.
- **Criticality.** Graedel et al. (2012) score supply risk, environmental implications and vulnerability. The lists:
  the EU's 2023 list (34 raw materials; Cu and Ni only as "strategic"), the US DOE's 2023 critical materials for
  energy, and USGS's lists of 2022 (50 minerals) and 2025 (60, adding copper, silicon and lead among others).
  **On the 2025 USGS list every element of both of the lab's spaces except iron is critical**, so membership can't rank
  compositions; a graded score can.
- **The lab's own:** FLAIME scores mineral burden (MBS_lin and CMDRI_log) from each element's US net import reliance
  and price (PR #427's `twin/usgs.py`). That is the supply end; nothing scores the end of life.
- **As objectives in design:** potential scrap usage in Bayesian optimization (Montanelli 2026); end-of-life recycling
  rate in high-entropy alloy screening (2024, snippet); strength per unit of footprint (Jarfors et al. 2020).

### 2.6 Who works on it, what is funded, and Ju Li

| Who | What |
|---|---|
| Dierk Raabe, Max Planck Institute for Sustainable Materials (Düsseldorf) | "dirty", scrap-tolerant aluminum; upcycling steel scrap; hydrogen-plasma reduction (Raabe et al. 2022; Raabe 2023) |
| Stefan Pogatscher, Montanuniversität Leoben | crossover alloys; high-iron Al-Mg-Si; the ERC-sized HETEROCIRCAL grant (Stemper et al. 2022; Trink et al. 2022) |
| Elsa Olivetti, Randolph Kirchain, MIT; Gabrielle Gaustad (now Alfred University) | design for recycling as optimization; scrap blending; sorting economics (Gaustad et al. 2007, 2010, 2012; Montanelli 2026) |
| Antoine Allanore, MIT | electrochemical and sulfide separation of metals (NSF 1760025; Stinn & Allanore 2022) |
| Julian Allwood, Jonathan Cullen (Cambridge); Katrin Daehn (now MIT) | copper in steel scrap; material flows (Daehn et al. 2017, 2019) |
| Thomas Graedel, Barbara Reck (Yale) | recycling rates; criticality (UNEP 2011; Graedel et al. 2012, 2022) |
| Daniel Müller (NTNU) | aluminum and its alloying elements in dynamic material-flow models (Modaresi & Müller 2012; Løvik et al. 2014) |
| Kenichi Nakajima and Tetsuya Nagasaka's group (Japan) | refining thermodynamics in remelting (Nakajima et al. 2009, 2010, 2011) |
| PNNL | ShAPE and solid-phase upcycling of aluminum scrap |
| ORNL | RidgeAlloy; aluminum-cerium; AM upcycling of automotive scrap (an invention with no public data) |
| Diran Apelian; WPI and Colorado School of Mines | NSF's Center for Resource Recovery and Recycling (CR3), since 2010 |
| Marat Latypov (Arizona) | an NSF CAREER award on recycled aluminum alloys, 2025-2030 |

Funding, with the amounts each record shows:

- **DOE.** The REMADE Institute (Manufacturing USA, led by RIT) started in 2017 with up to $70 million of federal money
  matched by $70 million (DOE 2017, snippet). Its sixth call gave $9.8 million federal to 14 projects, among them
  $900,000 to Phinix for removing Fe and Mn from molten aluminum scrap (DOE AMMTO 2025). In August 2026 it gave
  $4.8 million to ten projects, four on metals: secondary die-casting alloys, aerospace aluminum scrap into sheet,
  tire cord from high-copper scrap steel, and cast-iron repair (DOE 2026). Ames Laboratory's Critical Materials
  Innovation Hub was renewed in 2023 for up to $30 million a year for five years, after $255 million in its first two
  phases (DOE EERE 2023). AMMTO's critical-materials calls funded Loukus Technologies ($2 million) to make Al-Ce alloys
  from cerium oxide and scrap aluminum chips (DOE, snippet).
- **ARPA-E.** METALS (2013) was about light metals, to "process and recycle" them; ROSIE is ore-to-steel. We found no
  newer program on aluminum or copper scrap.
- **NSF.** CR3 (WPI and Colorado School of Mines), an industry-university center since 2010, in phase III to 2027
  ($250,000 to each site); a $3.0 million Future Manufacturing award on AI at metal recycling plants (2025-2029); the
  CAREER award above ($579,723); an SBIR to Solvus Global on aluminum-scrap upcycling ($992,485). Award numbers are in
  the sources.
- **EU.** HETEROCIRCAL (Leoben, €2.0 million, 2024-2029) on aluminum alloys "that can tolerate high levels of
  impurities"; RecAL (€10.6 million, 2024-2027) on recycling technologies; ROAD-SiM (Leoben, a fellowship) on
  "recycling-friendly by design" alloys.

**Ju Li.** His recycling papers are on lithium-ion batteries: separating electrodes with gas bubbles from water
electrolysis, 99.5 % recovery (Yang et al. 2025, co-corresponding); upcycling spent medium-nickel cathodes in
liquified salts (Yoon et al. 2025, last author); relithiating spent cathode powder (Gao et al. 2025); and a review of
robotic battery disassembly (Meng et al. 2022). The closest to metal scrap is a paper that uses a cell's own aluminum
and copper foil to strip Cu and Fe from its leachate (Yu et al. 2023), and his name on it is the indexer's attribution,
not checked. An index search of his 993 works since 2015 found none on metal scrap (OpenAlex), and his NSF awards
include none on recycling. His work on hydrogen in steels and on molten-salt corrosion is adjacent, not about
recycling. If he has spoken on alloy recyclability, it is not in what we could search.
