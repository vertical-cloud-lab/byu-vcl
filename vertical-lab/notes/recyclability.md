# Recyclability of metals and alloys: what limits it, and what research could design for it (issue 545)

Sterling, on [issue 545](https://github.com/vertical-cloud-lab/byu-vcl/issues/545): "Perhaps more important would be
just exploring the idea of recyclability, not necessarily using that in our own research, but to what extent certain
metals are able to be recycled." The question is Ju Li's (MIT). Issue 542 and
[PR #544](https://github.com/vertical-cloud-lab/byu-vcl/pull/544) took the other one, reusing the lab's own scrap, and
found it matters little for a composition search
([`notes/recycling.md` on PR #544, at `3a0b37a`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3a0b37a/vertical-lab/notes/recycling.md)).
This note is about the alloys: how well each metal is recycled, what limits it, who designs alloys for it, and which of
those directions this lab could take up. It is literature and ideas. It changes no scene, twin or render code, and
leaves PR #544's note as it is.

Every number has a source in [Sources](#sources), cited by author and year in the text. Each source there is marked
by kind (peer-reviewed, report, government, industry, vendor, trade press, preprint and so on) and by how far it was
read: the full text, unless it says abstract, snippet (a search engine's summary only), record or page. Five searches
ran side by side on 2026-12-08, and the figures this note leans on were checked against their sources a second time
([how](#how-this-was-done)).

## In short

- **The base metals are recycled well at end of life; the elements alloyed into them mostly are not.** UNEP's 2011
  table puts aluminum, copper, iron, nickel, titanium, cobalt, niobium, manganese, chromium, zinc and tin above 50 %,
  and vanadium, lithium, scandium, zirconium and every rare earth (cerium and erbium among them) below 1 %
  (UNEP 2011). The EU's 2023 study, which counts old scrap against all supply, gives copper 55 %, aluminum 32 %, nickel
  16 %, and 0-1 % for scandium, lithium, niobium, titanium metal and the rare earths (EU 2023). Graedel's group draws
  the design lesson: critical metals used "in low concentrations in alloys unlikely to be routinely recycled should be
  avoided if possible" (Graedel et al. 2022). Scandium, erbium, lithium and cerium are in the lab's aluminum space.
- **Recycling saves most of the energy.** Recycled aluminum takes 8.3 GJ/t of primary energy against 186 GJ/t for
  primary (IAI, 2019 data). Scrap-based electric-arc steel emits 0.69 t CO2 per metric ton against 2.34 t for the blast
  furnace route (worldsteel 2026, 2024 data).
- **What limits it is chemistry more than collection.** Remelting cannot take most alloying elements out.
  - In aluminum, of 45 elements studied, only Be, Ca and Mg oxidize out and Cd, Hg and Zn evaporate; the other 39,
    among them Fe, Si, Cu and Mn, are hard to remove (Nakajima's group, as summarized by Hiraki et al. 2014).
  - In steel, Cu, Sn, Ni, Mo and Co stay (Nakajima et al. 2009). Copper above 0.1 wt % and tin above 0.04 wt % make
    steel crack in hot working (Raabe 2023).
  - So scrap is diluted with primary metal or cascaded into tolerant products: cast aluminum, rebar. The cast-aluminum
    sink was projected to grow more slowly than the scrap, and electric cars make that worse (Modaresi & Müller 2012;
    Billy & Müller 2022).
  - Too many grades make it worse: the Aluminum Association's 2018 table lists more than 500 active wrought aluminum
    alloys (our count of it), and worldsteel counts more than 3,500 steel grades. So do coatings and melt losses: foil
    keeps 69.8 % of its mass as metal through remelting, beverage cans 92.6 % (Boin & Bertram 2005).
- **Designing alloys for recyclability is a real, recent field, mostly aluminum and mostly European.**
  - Raabe's group (Max Planck, Düsseldorf) asks for "scrap-compatible and composition-tolerant" alloys (Raabe et al.
    2022).
  - Leoben (Pogatscher's group) designs crossover alloys and high-iron 6xxx: a 6016 variant with 1.4 % Fe and 1.1 % Mn
    reached about 25 % elongation (Trink et al. 2022).
  - MIT (Gaustad, Olivetti, Kirchain, 2007-2010) framed alloy design for recycling as an optimization of "potential
    scrap usage". A 2026 MIT thesis puts that in a Bayesian-optimization loop: 7 % more scrap use for North American
    transport alloys, in simulation (Montanelli 2026).
  - In additive manufacturing, fast solidification holds about ten times the equilibrium iron in solution in laser
    powder-bed fusion (LPBF) aluminum (Takata et al. 2025), and powder atomized from three kinds of scrap printed at
    399 MPa yield and 6.8 % elongation with half the powder's carbon footprint (Monti et al. 2025). Leoben's first
    printed crossover alloy was brittle, under 1 % elongation, and its authors call for alloys co-designed with the
    process (Weidinger et al. 2026).
- **What we did not find:** a closed-loop experimental campaign with impurity tolerance as an objective, for any alloy
  (the nearest, published in October 2026, designs ductile iron from 100 % scrap in a loop with casting, but optimizes
  strength and elongation at the scrap's composition: Yang et al. 2026); any study of how scandium-, erbium- or
  lithium-bearing AM alloys fit scrap streams; any alloy design aimed at copper scrap, or a recycled-content figure for
  cupronickels or nickel-aluminum bronze.
- **What fits this lab** ([section 3](#3-what-fits-the-vertical-lab)), best first:
  1. scrap tolerance as a second objective for LPBF aluminum: dose iron (and Si, Cu, Zn) into a few compositions, then
     search with tolerance as an objective. The lab's own space caps iron at 0.5 wt %, below what 6061 (0.7) or
     can-body stock (0.8) allow;
  2. crossover Al-Mg-Zn(-Cu) alloys made for LPBF, the co-design Leoben asks for, in a region the lab's space
     already contains;
  3. upcycling a known scrap with the atomizer: the search chooses small additions to a fixed scrap charge;
  4. a recyclability score inside the search, in the twin first, with no lab runs;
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
  1 % by the EU's, because UNEP's old-scrap ratio for it is 11 % (a US value): most titanium scrap is new scrap from
  manufacturing.

| Metal | EOL-RR, UNEP 2011: global bin (its table's values) | RC, UNEP 2011 | EOL-RIR, EU 2023 | United States, USGS 2026 (2025 data), unless noted |
|---|---|---|---|---|
| Aluminum | > 50 % (42, 60, 70 %) | 25-50 % (34-36 %) | 32 % | old scrap about 28 % of apparent consumption; 3.6 Mt of scrap, 56 % new and 44 % old |
| Copper | > 50 % (43, 53 %) | 10-25 % (table: 20-37 %) | 55 % | scrap about 30 % of supply; brass and wire-rod mills account for about 80 % of the copper recovered from scrap |
| Iron and steel | > 50 % (52-90 %; UNEP's estimate 70-90 %) | 25-50 % (28-52 %) | 31 % (iron ore) | 80-90 % of scrap recycled over the decade; structural steel 97 %, appliances 78 %, containers 62 % |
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
| Magnesium | (39 %, US only) | (33 %, US only) | 13 % | |
| Zirconium | < 1 % | 1-10 % | 12 % | recycled, not quantified |
| Vanadium | < 1 % | no data | 6 % | mainly catalysts |
| Lithium | < 1 % | < 1 % | 0 % | battery plants under construction |
| Scandium | < 1 % | no data | 0 % | "None" |
| Rare earths | < 1 % for every one | cerium 1-10 %, erbium < 1 % | 1 % (light and heavy) | small amounts from magnets |
| Silicon metal | | | 0 % | |

Sources: UNEP 2011 (figures 4 and 5 for the bins, tables C1, D1 and F1 for the values), EU 2023 (annex 11), USGS 2026,
stainless from worldstainless pages quoting KIT's study (snippets only).

What recycling saves, per metric ton (t):

| Metal | Primary | Secondary | Source |
|---|---|---|---|
| Aluminum | 186 GJ of primary energy (mine to cast house, global, 2019); 14.8 t CO2e (2023) | 8.3 GJ, 95.5 % less; 0.5-0.6 t CO2e of process emissions, which the IAI says "do not represent the carbon footprint" | IAI 2019/2024 |
| Steel | blast furnace route 2.34 t CO2 per metric ton of crude steel | scrap-based electric arc furnace 0.69 t (2024 data); worldsteel credits each metric ton of scrap with 1.5 t CO2 avoided | worldsteel 2026; worldsteel 2021 |
| Stainless | | about 4.5 t CO2 saved per metric ton of stainless scrap | Raabe 2023 |
| Copper | cathode 3,965 kg CO2e and 46,700 MJ of fossil energy (global, 2019; the data set includes some secondary cathode) | no primary source found for the often-quoted saving | ICA 2023 |
| Titanium | Kroll route 361 MJ/kg, cradle to gate | no verified remelting figure | DOE 2017, citing Norgate |
| Nickel, cobalt, lithium | | recycled about 80 % lower in greenhouse gases | IEA 2024 (snippet) |

What the tables say:

- **The base metals go round.** Iron, aluminum, copper, nickel, chromium and cobalt are valuable, are collected, and
  are all above 50 % end-of-life recycling (UNEP's own values for them run from 42 to 93 %). Recycled content is
  lower because demand grows faster than products are discarded: Raabe (2023) puts demand above the available scrap
  "by about two-thirds".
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

Nakajima's group in Japan computed, element by element, where each one goes when scrap is remelted: into the slag as an
oxide, into the gas, or staying in the metal.

| Base metal | Leaves (slag or gas) | Stays in the melt | Source |
|---|---|---|---|
| Aluminum | Be, Ca and Mg oxidize into the slag; Cd, Hg and Zn evaporate. A chloride flux also takes Ca, Ce, Dy, Ho, La, Li, Mg and Sr | hard to remove: "the other 39 elements, including Cu, Si, Fe, and Mn" | Nakajima's group, as summarized by Hiraki et al. 2014 |
| Iron (steel) | Zn, Pb and Ag to the gas; the rest to the slag | Fe, Cu, Sn, Ni, Co, Mo and W | Nakajima et al. 2009 |
| Copper (converter) | Fe, Cr, Al and Mn to the slag; Zn and Pb out as dust | Cu, the precious metals and Bi | Nakajima et al. 2009 |

- **Aluminum is the hardest to refine.** Changing oxygen pressure, temperature or flux "is quite limited compared to
  that for iron and copper production, owing to aluminum's relatively low melting point and strong affinity for
  oxygen" (Nakajima et al. 2010, abstract). For steel and copper, varying the process does not help much, "except
  for lead and tin in copper" (Nakajima et al. 2011, abstract).
- **For the lab's aluminum elements:** remelting can take out Mg and Zn, and with a chloride flux Li and Ce; nothing
  else named. Cu, Si, Fe and Mn are hard to remove. Cr, Zr, Ti, Ni and Sn are presumably among the other 39; we did
  not see Sc or Er on either list.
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

- **The specifications are tight for wrought alloys** (Aluminum Association 2018; wt %, a single number is a maximum):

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
  Bertram 2005). Machining chips have more than 1,000 m² of surface a metric ton (Boin & Bertram 2005), and lose up to
  16 % with a flux and 20-25 % without, against 3.7-5.4 % for aluminum overall (studies cited by Duflou et al.
  2015; the 5.4 % is a forecast). Electric furnaces
  lose 0.5-3 %, fuel-fired ones 5-8 % (Capuzzi & Timelli 2018).
- **Coatings and paints** bring in Cr, Co, Pb and Mg. Titanium from TiO2 pigment stays dissolved below 0.15 wt % and
  forms brittle Al3Ti above it (Capuzzi & Timelli 2018).
- **Mixed sheet.** Sheet scrap "can belong to completely different alloy classes (such as 1xxx, 3xxx, 5xxx, 6xxx, and
  7xxx), which should not be mixed when melting new alloys" (Raabe 2023). Scrap is collected by product, not by
  alloy.

#### Copper

- **Grades of scrap.** The highest-grade scrap is often melted and cast without refining; other high-grade scrap is
  fire-refined, then electrorefined (JRC 2011, snippet). In brass and bronze scrap, the alloying elements "mostly
  accumulate in the slag and flue dust", and iron "increases the electrical resistivity of copper substantially" (Raabe
  2023).
- **Lead and lead-free brass don't mix.** Bismuth and silicon from lead-free brasses "can irreversibly concentrate over
  time in the metal stream and are impossible to remove from the melt with economic production", so leaded and
  lead-free scrap must be kept apart (Copper Development Association, snippet). An ISRI leaded-brass grade caps Bi and
  Si below 0.01 % each (snippet).
- **Cupronickels** (the lab's Cu space): C70600 (90-10) allows Pb 0.05, Zn 1.0, Fe 1.0-1.8 and Mn 1.0 wt %; C71500
  (70-30) Fe 0.40-1.0; for welding, Zn 0.50 and Pb, P and S 0.02 each (CDA datasheet). Iron and manganese are
  deliberate additions. The elements scrap must keep low are Pb, S, P and Zn.
- We found no recycled-content figure for cupronickels or nickel-aluminum bronze (NAB), and no NAB impurity limits.

#### Titanium, nickel superalloys and stainless steel

- **Titanium.** Conventional ingot melting takes "roughly 30%" scrap at most, newer routes 60 % or more (JRC 2024). Of
  airframe scrap "only a negligible fraction" is remelted into titanium (JRC 2024). Large aircraft parts are often more
  than 90 wt % machined away, and more than 1,500 planned airliners will leave about 220,000 t of "oxygen- and
  iron-contaminated chips", which "can currently mostly only be downcycled", into titanium dioxide or as an addition in
  steelmaking (Raabe 2023). Estimates of the share going to ferrotitanium run from about a quarter to more than half,
  all seen only as snippets.
- **Nickel superalloys.** Single-crystal alloys cap tramp elements at parts per million: Pb about 1, Se 0.5, Te 0.2,
  Bi 0.2, S 3 (one patent, snippet). Casters remelt their own revert (scrap castings, gating and the like) as a large
  part of the charge: a Howmet patent's example heats were 60 % and 40 % revert, which carries 2-10 ppm sulfur
  (Irvine et al. 1999), and a 2024 melting study advises raising the refining power above 40 % revert, because revert
  slows nitrogen removal (Zhao et al. 2024, snippet). We found no industry-wide share.
- **Stainless steel** is the closed loop the others aren't: about 95 % is collected at end of life, 70 % going back
  into stainless and 25 % into carbon steel (KIT study for ISSF, snippet). Its nickel, chromium and molybdenum make
  the scrap worth collecting and keeping apart (our reading).

### 1.3 What additive manufacturing changes

- **AM makes its own scrap**: unfused powder, supports, failed builds and spatter. Unfused powder can be reused until
  oxygen (and, for aluminum, hydrogen) ends it ([PR #544, section 2.2](https://github.com/vertical-cloud-lab/byu-vcl/blob/3a0b37a/vertical-lab/notes/recycling.md#22-reuse-cycles-blends-and-what-limits-them)).
  We found no measured share of powder lost to supports and failed builds. A NATO paper judged AM commercially viable
  for parts with a buy-to-fly ratio of about 12:1 (snippet); the lab's own buy-to-test ratio is about 31-34:1
  (PR #544).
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
  - Monti et al. (2025) gas-atomized an Al-5Cu-3Ti-1Cr-1Fe alloy from three scraps, 2024 aluminum, Ti-6Al-4V and 316L
    stainless, chosen to add up to the target composition. Printed by LPBF it gave 399 MPa yield, 489 MPa tensile
    strength and 6.8 % elongation, against 438, 520 and 4.2 % for the same alloy from virgin metal; the scrap version
    carried less iron. The scrap powder's footprint was 15.5 kg CO2/kg against 31.5. The printing step itself was
    15.2 kg CO2/kg deposited, as much again.
  - Ultrasonic atomizers take small and odd feedstock. AMAZEMET sells the lab's rePowder for "failed printouts, unused
    powder, scrap or waste powder from other processes" (AMAZEMET, vendor). In a rePowder, uncleaned CuAl10Ni5Fe5
    (NAB) grinding chips gave 77 % powder, the rest slag, and oxygen fell from 0.0727 % in the chips to 0.0125 %
    (Müller et al. 2023).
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
- **Aluminum castings: manganese neutralizes iron.** A Mn:Fe ratio of about 0.5 or more turns needle-shaped
  β-Al5FeSi into compact α-Al(Fe,Mn)Si (Raabe et al. 2022).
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
  (ORNL 2025), but neither release gives amounts in wt % or properties (ORNL's names the elements).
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
  with Zn, Cu and Ag; the source they cite looked unlikely to hold it, we did not open it, and we could not trace
  the number.
- **Printed as it is, a crossover alloy failed.** A Leoben-led team printed AMAG's commercial CrossAlloy.57 (Mg 4.51, Zn
  3.53, Cu 0.50, Mn 0.39 wt %) by LPBF at Chalmers, some of it with 0.9 wt % Fe blended in. Of 55 parameter sets
  screened, the two chosen reached more than 98.5 % density, but its tensile strength was 180-230 MPa with under 1 %
  elongation, and it broke in a brittle way from solidification defects. Printing evaporated 5-16 % of the magnesium and
  11-23 % of the zinc, more at higher energy input. The authors conclude that "direct transfer of wrought crossover
  chemistries to PBF-LB/M is currently insufficient" and ask for "integrated alloy-process co-design strategies
  accounting for evaporation, crack susceptibility, and grain structure control" (Weidinger et al. 2026).
- **Uni-alloys.** In simulation, designing a can "unialloy" for recycling adds 3.2 % more scrap use than the same design
  method applied to separate can alloys (Montanelli 2026). Das, Green and Kaufman (2007) proposed recycle-friendly
  automotive alloys; we saw it cited, not read. Novelis Europe, interviewed, says uni-alloy designs "reduce complexity
  in both pre- and post-consumer recycling", but car makers' practice slows their adoption (trade press, snippet).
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
  economic feedback and plant batch design in one Bayesian-optimization framework. Its optimal North American transport
  alloys "achieve a 7% increase in scrap usage, corresponding to 200-400 kt/year"; 2xxx alloys give the best trade-off
  of yield strength against scrap usage. The work is computational (Montanelli 2026, abstract).
- **Footprint per unit of strength.** Jarfors et al. (2020) rank aluminum's alloying elements by strength gained per
  unit of energy or greenhouse gas; manganese is among the best (via Raabe et al. 2022).
- **2026: a closed loop on scrap, for ductile iron.** Yang et al. (2026; Raabe's institute with partners in China)
  designed ductile iron made from 100 % scrap, with more than 0.3 wt % impurities, on a production line run with a
  digital twin. A tree search over C, Si, Mn and Cu, five process settings and the pearlite fraction, guided by neural
  networks trained on 330 records with composition, process, microstructure and properties and about 2,400 in-house
  virgin records with composition and properties only, picked five or six alloys a round to cast and test, and each
  round's results went back into training. Of 17 alloys cast, 14 moved past the dataset's Pareto front, by up to 73.2 %
  in elongation or 15.2 % in tensile strength, at 8.1 % lower cost. The other impurities come with the scrap; the
  objective scores strength and elongation, not tolerance to a spread of scrap compositions. The authors name steels,
  aluminum and copper alloys as next targets. (Their 2025 preprint gave the two gains the other way round.)
- **Machine learning with scrap or sustainability objectives**, mostly designed, then tested once:
  - recycled Al-Mg-Fe-Si-Cu-Zn casting alloys, designed by multi-objective Bayesian optimization over Thermo-Calc
    simulations (freezing range, shrinkage, microstructure), then cast: yield strength above 95 MPa and elongation
    like as-cast 319 (Patten 2025, Michigan Tech master's thesis, abstract);
  - recycled aluminum alloys with iron, where four regression models ranked Fe, Y, La and their phases as the most
    influential features and picked 0.10 wt % Sc, confirmed by casting: tensile strength up 4.37 % (Li et al. 2025,
    abstract);
  - magnesium alloys with cost and CO2 as objectives (Li et al. 2026, preprint, abstract);
  - high-entropy alloys scored by end-of-life recycling rate (a 2024 paper in *Materials & Design*, snippet) or by
    embodied energy, supply risk and cost over 50,000 candidates (a 2026 paper in *J. Mater. Chem. A*, snippet).
- **Nobody, as far as we found, has run a closed-loop experimental campaign with impurity or scrap tolerance as an
  objective.** Yang et al. come nearest: their loop runs on scrap, but optimizes properties at the scrap's composition.
  For aluminum, copper and AM we found no closed loop on scrap at all. Raabe et al. (2022) list machine learning for
  scrap-tolerant aluminum as an open question; their worked example targets hardness. A 2024 review of active learning
  for sustainable alloys names scrap-compatible alloys as a use but cites no campaign (Rao et al. 2024). This rests on
  about sixteen searches, not a sweep of the literature, and the nearest work is two months old.

### 2.4 Sorting, composition measurement and solid-state recycling

- **Sorting by alloy is now industrial for aluminum.**
  - TOMRA's laser-induced breakdown spectroscopy (LIBS) sorter, launched in 2023, splits 5xxx from 6xxx scrap at more
    than 95 % purity and 3-7 t/h; TOMRA says XRF and standard LIBS sorters can't keep up at industrial rates (TOMRA
    2023, vendor).
  - Cameras and deep learning separate cast from wrought scrap at up to 98 % accuracy on a conveyor (Díaz-Romero et
    al. 2021, snippet).
  - Reviews: Gaustad, Olivetti and Kirchain (2012) on sorting and impurity removal, and Brooks et al. (2019).
  - In hand-held use LIBS reads light elements in seconds where XRF takes 30-60 s, and LIBS can detect lithium in
    aerospace aluminum (Recycling Today 2015). The lab's XRF can't see lithium; its ICP-MS can.
- **Solid-state recycling skips the melt, so nothing dissolves.**
  - PNNL's ShAPE extruded billets of shredded "Twitch" scrap, blended with clean pre-consumer 6061, into tubes with
    tensile properties "comparable to AA 6061 yet without homogenizing or adding primary aluminum", saving 85 % of the
    energy and CO2 of extruding primary metal (Taysom et al. 2025, abstract). PNNL says ShAPE tolerates excess iron,
    without giving a limit (PNNL, licensing page).
  - PNNL also blended scrap with Cu, Zn and Mg in the solid state into a designed alloy it calls "200 percent stronger"
    (PNNL 2024; Li et al. 2024; we did not capture the comparison).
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
| Stefan Pogatscher, Montanuniversität Leoben | crossover alloys; high-iron Al-Mg-Si; LPBF of a crossover alloy (Stemper et al. 2022; Trink et al. 2022; Weidinger et al. 2026). Leoben also hosts HETEROCIRCAL (the record names the university, not the investigator) |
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
  $900,000 to Phinix for removing Fe and Mn from molten aluminum scrap (DOE AMMTO; announced in 2023). In August 2026 it
  gave $4.8 million to ten projects, among them secondary die-casting alloys, aerospace aluminum scrap into sheet and
  squeeze castings, and tire cord from high-copper scrap steel (DOE 2026). Ames Laboratory's Critical Materials
  Innovation Hub was renewed in 2023 for up to $30 million a year for five years, after $255 million in its first two
  phases (DOE EERE 2023). A DOE critical-materials call (FOA 3105) funded Loukus Technologies ($2 million) to make Al-Ce
  alloys from cerium oxide and scrap aluminum chips (DOE, snippet).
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
electrolysis, 99.5 % recovery (Yang et al. 2025, co-corresponding); upcycling spent medium-nickel cathodes in liquified
salts (Yoon et al. 2025, last author); relithiating spent cathode powder (Gao et al. 2025); and a review of robotic
battery disassembly (Meng et al. 2022). The closest to metal scrap is a paper that uses a cell's own aluminum and copper
foil as reagents, with aluminum pieces taking Cu and Fe ions out of the leachate (Yu et al. 2023), and his name on it is
the indexer's attribution, not checked. An index search of his author record (993 works) over 2015-2026 found none on
metal scrap (OpenAlex), and his NSF awards include none on recycling. His work on hydrogen in steels and on molten-salt
corrosion is adjacent, not about recycling. If he has spoken on alloy recyclability, it is not in what we could search.

## 3. What fits the vertical lab

What the lab does, from its own models (PR #427's twin: `twin/spaces.py`, `notes/twin.md`; PR #544's `waste.py`):

- **Aluminum, LPBF (FLAIME).** Al ≥ 85 wt % with 2-8 of Mn 0-5, Cr 0-3, Zr 0-1, Mg 0-5, Si 0-12, Cu 0-4, Ti 0-0.5,
  **Fe 0-0.5**, Ni 0-0.5, Ce 0-6, Sc 0-0.8, Li 0-2, Er 0-0.5, Zn 0-8 and Sn 0-0.1, with Mg + Zn + Li ≤ 10,
  Cu + Mg ≤ 5 and Sc + Zr ≤ 1.5. Objectives: yield strength, elongation and mineral burden (CMDRI_log, from US net
  import reliance and price), with gates for density (≥ 99.5 %), cracking and MBS_lin.
- **Copper, DED (ONR YIP).** Cu ≥ 65 with Ni 0-30, Al 0-9.5, Fe 0-4.5, Mn 0-4 and small Cr, Si, Nb and Ti:
  cupronickels and nickel-aluminum bronzes. Objectives: yield strength, elongation, the long-term seawater corrosion
  rate, and nickel.
- **Hardware.** The rePowder ultrasonic atomizer, whose induction furnace the lab plans for aluminum and copper only
  ("It's really only copper and aluminum that we'd be doing with the induction", the install call, 43:41; AMAZEMET
  markets the rePowder for "any alloy"); LPBF on an
  Aconity MIDI; DED on an InssTek MX-Lab; tensile testing; SEM/EDS, XRD, XRF, ICP-MS and nanoindentation. Oxygen,
  nitrogen and hydrogen are sent out ($100 for O and N, $158 for H, in PR #544's table).
- **Scale.** `waste.py`'s years run 360 compositions in 667 atomizer runs at "one a day", 4,380 in 6,121 at "ten a
  day" (PR #544). DAL's benchmark prices a composition at $10 of CALPHAD, $1,500 to atomize, $2,500 to print and $200
  to test, about $4,200; the twin gives FLAIME $120,000 a year for materials and services (`notes/twin.md`).

| Rank | Direction | Why it fits | First campaign | Who is ahead |
|---|---|---|---|---|
| 1 | Scrap tolerance as a second objective, LPBF aluminum | uses every step of the loop; the scrap elements are already in the space | 28 compositions: four bases, iron from 0.05 to 1.5 wt % and two scrap loads; then a search | Leoben and Max Planck (cast and wrought); Nagoya (LPBF Al-Fe) |
| 2 | Crossover Al-Mg-Zn(-Cu) alloys made for LPBF | a composition-and-process search, the co-design Leoben asked for in 2026 | 60-100 runs over Zr-refined Al-Mg-Zn-Cu | Leoben, for the alloy class |
| 3 | Upcycling a known scrap with the atomizer | the atomizer takes scrap; the search picks small additions | one 6061 scrap lot, 40-60 runs, additions ≤ 5 wt % | 6K Additive, Continuum (industrial, established alloys); Monti et al. (one alloy) |
| 4 | A recyclability score inside the search | computed from composition; the twin can test it now | no lab runs | MIT (conventional alloys) |
| 5 | Cupronickels that tolerate copper scrap's tramp elements, DED | the ONR space and its seawater test | about 20 compositions doped with Zn, P and S | nobody we found |

### 3.1 Scrap tolerance as a second objective for LPBF aluminum (the best fit)

Why it fits:

- **Every step is already in the loop.** The impurity goes into the charge; ICP-MS reads what reached the powder;
  LPBF's fast solidification is where extra tolerance comes from (Takata et al. 2025, and twin-roll casting and spray
  forming in section 1.3); and the tensile test reads elongation, which iron takes first (section 2.1).
- **Fe, Si, Cu and Zn are already in the space.** Only iron's cap is in the way: 0.5 wt % is below what 6061 (0.7)
  and can-body 3104 (0.8) allow, so the space can't hold the iron of two common wrought alloys at their limits.
- **Nobody has published it**: no closed loop with tolerance as an objective (section 2.3). The nearest, on ductile
  iron, comes from a group that names aluminum next, so the gap may not stay open long.

**Campaign A: a dose-response map, no optimizer.**

- **Four bases.** These are examples, to be fixed with CALPHAD freezing ranges and the twin's crack model before
  anything is atomized:
  1. AlSi10Mg (Si 10, Mg 0.35), LPBF's benchmark aluminum alloy (Weidinger et al. 2026 use it as one);
  2. a high-manganese base without scandium, for example Al-4Mn-1.5Mg-0.8Zr: manganese turns iron's needles into
     compact particles in castings (section 2.1), and Takata's alloys pair iron with it;
  3. Al-Ce-Mg, for example Al-6Ce-3Mg: iron helped cast Al-Ce alloys (Moodispaw et al. 2024);
  4. a crossover base, Al-4.5Mg-3.5Zn-0.5Cu-0.8Zr: the chemistry Leoben printed (section 2.2) plus zirconium against
     hot cracking, the element Martin et al. (2017) used, as nanoparticles, to print 7075 and 6061 without cracks.
     Cu + Mg sits at the space's cap of 5. This base also starts direction 2.
- **Doses.** Iron at 0.05 (the space's floor for an element that is on), 0.3, 0.6, 1.0 and 1.5 wt % on each base: 20
  compositions. Then two scrap loads on each base: S1 = Fe 0.7, Si 0.6, Cu 0.3 and Zn 0.25 wt % (6061's iron and zinc
  limits, mid-range silicon and copper), and S2 = 2 × S1: 8 more. 28 in all. Iron past 0.5, and the scrap loads on the
  crossover base (which push Cu + Mg past 5), run outside FLAIME's space on purpose.
- **Making them.** Iron from an Al-Fe master alloy, which the lab has never bought (the twin prices additions as
  elemental powders). Zinc and magnesium charged with a margin for evaporation, and the loss measured, not assumed:
  zinc fell 11-23 % in printing alone (Weidinger et al. 2026), and from 2.42 to 0.90 wt % in one ultrasonic
  atomization of a gold alloy (Żrodowski et al. 2021).
- **Measured on each:** ICP-MS of the powder (what went in, what evaporated); O and H (sent out); particle size; a
  screening build for density and cracks; tensile yield, strength and elongation, at least three bars; hardness;
  SEM/EDS of the iron-rich phases (size, and plates or compact particles); XRD.
- **Then E8 plates,** once the screening results are in: the four clean bases and their S1 versions, 8 plates.
- **Size.** Screening 28 compositions takes about 31 atomizer runs (`waste.py`'s year has 400 screening runs for
  360 compositions): about four weeks at one a day, two or three days at ten. Each E8 plate needs eight runs of
  powder plus failures, about 8.9 runs (`waste.py`), so the 8 plates add about 71 runs: some 100 runs in all, about
  two months at one a day. At the benchmark's prices the screening alone is about $118,000, a year of FLAIME's
  materials money in the twin; the E8 plates and the O and H analyses come on top. Two bases (AlSi10Mg and the
  crossover) answer the first question for half that.
- **What it shows that others haven't:** how strength and elongation of LPBF alloys from four families fall with iron
  and with a realistic scrap load, in one lab and one process. Takata et al. designed alloys around iron, Monti et al.
  printed one alloy from scrap, and Weidinger et al. blended 0.9 % iron into one. Nobody has measured tolerance across
  families.

**Campaign B: a search with tolerance as an objective.** Iron's cap goes up to 2.5 wt %, where Takata's alloys sit,
and a tolerance objective joins the others. Three ways, cheapest first:

- **Test each candidate once at the scrap load** (S1 added) and optimize its properties there. One powder a candidate;
  it says nothing about the clean alloy.
- **Test each candidate clean and at S1** and optimize both. Twice the cost.
- **Treat the impurity load as an environmental variable.** The lab sets it on purpose in each run; in use it is
  random. Model the properties over composition and impurity load together, and optimize a risk measure over a
  distribution of scrap loads: value at risk or conditional value at risk for one objective (Cakmak et al. 2020), or
  multivariate value at risk for several (Daulton et al. 2022, written for noisy inputs, which is what a scrap's
  impurities are to a composition). Cakmak et al. share two authors with BOFN (Astudillo & Frazier 2021), the method
  behind DAL's benchmark (`bofn-prelim`) and the twin's policies.

100-200 runs: about two to five months at one a day; at ten a day, the wait for builds and tensile results sets the
pace. It would show whether a closed loop finds LPBF aluminum alloys whose properties hold at scrap-level impurity,
and what that costs in clean strength: the experiment section 2.3 found missing.

**Who is ahead, and the limits.**

- Leoben and the Max Planck institute lead on tolerant cast and wrought alloys; HETEROCIRCAL alone is €2.0 million over
  five years. Max Planck and its partners have also run the one closed loop on scrap we found, on a production line
  (Yang et al. 2026). Nagoya has the best LPBF Al-Fe results we found, and MIT leads on the system-level optimization.
  The lab's edge is a closed loop on LPBF aluminum with the impurity load set on purpose, and its speed.
- Tolerance in LPBF does not carry over to casting or rolling, which is where scrap goes. A tolerant LPBF alloy lets
  AM take scrap; it does nothing for aluminum's scrap problem.
- AM is a sliver of aluminum: all aluminum powder, much of it flake for coatings, is about 0.66-0.67 Mt a year (market
  reports, snippet), against 74 Mt of primary aluminum (USGS 2026). The payoff is the method and the data.
- Campaign A doses clean metal: a model of scrap, not scrap. Direction 3 uses the real thing.

### 3.2 Crossover alloys made for LPBF

Why it fits:

- Leoben printed the commercial crossover alloy as it is and got 180-230 MPa with under 1 % elongation. The paper
  ends by asking for "integrated alloy-process co-design strategies accounting for evaporation, crack susceptibility,
  and grain structure control" (Weidinger et al. 2026). A search over composition and process, with ICP-MS on every
  lot, is that.
- The lab's space contains the region, with its joint caps, and zirconium to refine the grains.
- The crossover idea is a recycling idea: one alloy class doing jobs that now need several, so scrap stays in fewer
  streams (Stemper et al. 2022).

First campaign:

- **Space:** Mg 3-5, Zn 2-5, Cu 0-1, Zr 0.4-1.0, Mn 0-0.5 and Fe 0.05-0.5 wt %, under the space's caps (Cu + Mg ≤ 5);
  magnesium and zinc charged high to cover the measured losses.
- **Process:** the space's own LPBF settings (power, speed, hatch, layer, plate temperature) and the aging after
  printing.
- **Objectives:** yield strength and elongation after aging, with density and cracks as gates and the magnesium and
  zinc kept (ICP-MS before and after printing) as a measured output.
- **Runs:** 60-100, after campaign A's crossover points.
- **What it shows:** whether a search makes the class printable. Leoben has the alloy class, a commercial alloy
  (AMAG's CrossAlloy) and a repair use in mind; nobody has run a search on it.
- **The weakness:** crossover's recycling payoff is fewer alloy classes in scrap, which no lab can show. What AM gets is
  a printable member of a recycling-friendly family, and the repair route Leoben wants.

### 3.3 Upcycling a known scrap with the atomizer

Why it fits:

- The rePowder melts small charges in odd shapes, and its maker sells it for scrap (AMAZEMET, vendor). Nickel-aluminum
  bronze grinding chips worked in one (Müller et al. 2023).
- The search's job shrinks from choosing a whole composition to choosing small additions to a fixed scrap charge.

First campaign:

- **One bought scrap lot of one alloy:** 6061 extrusion offcuts, new scrap with no coating and a known specification.
  6061 cracks when printed without grain refinement (Martin et al. 2017).
- **Additions** (ours): Zr 0-1, Mn 0-2, Si 0-3, Mg 0-1, Ce 0-2, Ni 0-0.5 and Cr 0-0.3 wt %, at most 5 wt % in all,
  so the powder is at least 95 % scrap. No scandium, erbium or lithium (our choice, to keep the additions few and
  cheap; scandium oxide is $640/kg, USGS 2026). Zirconium and cerium are lost at end of life too (section 1.1):
  zirconium stays because it keeps 6061 from cracking, and cerium because aluminum-cerium tolerates iron (Moodispaw
  et al. 2024).
- **Measured:** ICP-MS of each scrap lot before charging (lots vary) and of each powder; O and H; powder yield and
  slag; then campaign A's build and tests.
- **Runs:** 10-15 to start, then 30-45 chosen by the search: 40-60 in all.
- **Next:** a post-consumer scrap, where the tramp elements are real: shredded mixed wrought scrap, or decoated
  beverage cans (coated packaging is a quarter foreign material; Boin & Bertram 2005).
- **What it shows:** the best LPBF alloy that is at least 95 % of a given scrap, and what the additions cost. Monti et
  al. (2025) made one alloy, fixed in advance, from three scraps; nobody has searched the additions.
- **Practical limits** (PR #544): cleaning and de-oiling, oxide, lot-to-lot variation, iron carried between alloys in
  the chamber (Żrodowski et al. 2021), and the scrap's own iron and silicon, which set a floor no addition removes.
- **Who is ahead:** industry makes powder from nickel and titanium scrap by the ton, for established alloys (6K
  Additive, Continuum Powders, IperionX).

### 3.4 A recyclability score inside the search, in the twin first

- **What:** an end-of-life objective beside CMDRI_log, computed from composition alone:
  - potential scrap usage (Gaustad, Olivetti & Kirchain 2010): a linear program for the most scrap a charge of the
    alloy could take from a set of scrap streams, given their composition ranges;
  - a dilution penalty (ours): how much primary aluminum it would take to bring the alloy within the limits of the
    stream it would likely end up in, a secondary casting alloy or 6061;
  - perhaps the mass of elements under 1 % end-of-life recycling in UNEP's table (Sc, Er, Li, Ce, Zr), which is lost.
- **In the twin:** run FLAIME's campaigns with and without it, and compare hypervolumes, which the twin already
  computes: which elements it pushes out, and what it costs in strength and elongation.
- **Data:** the Aluminum Association's composition limits (in hand) and scrap-stream compositions (still to find:
  Gaustad's model streams, ISRI's scrap specifications).
- **Cost:** no lab time; a later pull request on PR #427's `twin/`. This issue changes no twin code.
- **What it shows:** what recyclability costs in the lab's own space. MIT did the system-level version for
  conventional alloys (Montanelli 2026); we found nobody who has put it in an AM alloy search. The MCI can't do it,
  having no composition in it (section 2.5).
- **The limit:** the answer depends on which scrap streams and which end-of-life stream one assumes. The twin can
  show how much.

### 3.5 Cupronickels that tolerate copper scrap's tramp elements (DED, the weakest)

- **Why it might fit:** the ONR space is cupronickels and nickel-aluminum bronzes, the atomizer takes copper, and
  cupronickel's tightest limits are its welding grades (Zn 0.50, and P, S and Pb 0.02 wt %; CDA). DED is a kind of
  welding.
- **First campaign:** 90-10 and 70-30 bases (Ni 10, Fe 1.4, Mn 0.5; Ni 30, Fe 0.7, Mn 0.5), doped with Zn 0-1.5, P
  0-0.06 and S 0-0.06 wt % (up to three times the welding limits; ours). Measure cracking in the deposit, tensile
  properties and the campaign's own 30-day seawater immersion. About 20 compositions, slower than LPBF.
- **No lead:** the lab handles fine powder, and lead would bring OSHA's lead standard (29 CFR 1910.1025) with it.
- **Why it is weakest:** copper is already recycled heavily (old scrap is 55 % of the EU's supply; EU 2023), these
  alloys' markets are small, there is no recycled-content figure to improve on, and the element that splits brass
  scrap into separate streams, lead, is one the lab should not handle.

### 3.6 What doesn't fit, and where others are far ahead

- **Sorting.** TOMRA's LIBS sorter runs at 3-7 t/h, and vision sorting is published (Díaz-Romero et al. 2021). It
  needs conveyors and scrap streams. The lab's XRF and ICP-MS check powder.
- **Solid-state recycling.** It needs presses. PNNL's ShAPE is far ahead.
- **Refining.** Taking iron out of molten aluminum (Phinix, funded by REMADE) or copper out of steel scrap (Daehn et
  al.), or separating metals by electrochemistry and sulfide chemistry (Allanore), is process metallurgy, at a scale
  the lab's 158 g to 1.24 kg charges are not.
- **Steel, titanium and nickel alloys.** The lab's atomizer is set up for aluminum and copper. Steel's copper problem is
  about tonnage; titanium's oxygen and iron are being worked on by DED (Song et al. 2023).
- **Material-flow analysis, LCA and policy.** NTNU, MIT, Yale and Cambridge lead. The lab can give them data (its own
  energy and CO2 per kilogram of powder), but not lead.

### 3.7 Should the lab design for recyclability at all?

- **As an objective or a constraint on composition: yes, cheaply.** Direction 4 costs no lab time, and campaign A
  answers a question nobody has measured.
- **As the lab's main line: probably not.** AM aluminum is a sliver of aluminum, so a better AM alloy moves no
  recycling numbers. What the lab can offer is a method (the impurity load as a variable the search sets), data
  (tolerance under LPBF), and a fit with the funders in section 2.6: REMADE's calls on secondary alloys, NSF's
  materials and manufacturing programs.
- **The cheapest step needs no campaign:** leave scandium, erbium and lithium out unless they pay for themselves, as
  Graedel, Reck and Miatto (2022) advise. FLAIME's mineral-burden objective already weighs against scandium through
  its price ($640/kg for the oxide in 2025; USGS 2026); nothing in it sees the end of life.

## Where the evidence is thin

1. **Global recycling rates are old.** UNEP's 2011 table is still the only global one. Most of its values are from
   2001-2010, many are US only, and its tables disagree with its bins for copper, niobium and titanium. The EU and USGS
   figures are newer, but regional and defined differently.
2. **USGS's aluminum share moved with its denominator.** Old scrap was 37 % of apparent consumption in MCS 2025 and
   28 % in MCS 2026, with the same 3.6 Mt of scrap split the same way (56 % new, 44 % old). MCS 2026 raised apparent
   consumption by about 2 Mt in every year (2022: 4,890 kt in MCS 2025, 6,910 kt in MCS 2026). We did not read why.
3. **Copper's energy saving from recycling** has no primary source we could find, and the ICA cathode figure includes
   some secondary metal.
4. **Stainless figures** (95 % collected, 48 % recycled content) are from snippets of worldstainless pages; the
   reports returned 404.
5. **Titanium.** The US withholds its scrap data, and estimates of how much scrap goes to ferrotitanium conflict and
   come from snippets.
6. **The aluminum scrap surplus** was predicted for about 2018 ± 5. We found no measurement saying it arrived.
7. **Dilution is not quantified** per scrap stream. The 20-30 % figure is from a PNNL licensing page.
8. **Industrial scrap-tolerant alloys publish little.** RC5754 and RidgeAlloy give no amounts or properties.
9. **Vendor life-cycle claims** (6K Additive, Continuum, PNNL) use different baselines. Only Monti et al. show their
   inventory.
10. **The closed-loop gap** rests on about sixteen searches. The nearest work (Yang et al. 2026) came out in October
    2026 and was found only in the last pass; its authors name aluminum next.
11. **Abstracts and snippets.** Several sources were read only that far (marked in Sources), among them Nakajima 2010
    and 2011, Daehn 2017 and 2019, Modaresi & Müller 2012, Billy & Müller 2022, Stemper 2022, Montanelli 2026,
    Cinkilic 2022, Moodispaw 2024, Iyer 2018, Martin 2017, Patten 2025, Li et al. 2025 and BOFN (Astudillo & Frazier
    2021).
12. **The MCI's equations** were decoded from font-encoded PDF text; F(X) = 0.9/X was not read.
13. **AM's share of aluminum** has no reliable figure; the powder tonnage is from market reports.
14. **Superalloys.** The tramp limits come from one patent, seen as a snippet; the revert shares from another patent's
    example heats and one melting study, not industry-wide data.
15. **Ju Li.** That he has no metal-scrap work rests on an index search (OpenAlex) and NSF's records; talks and
    unpublished work are not covered. One battery paper's attribution to him is the indexer's.

## How this was done

- **Searches.** 2026-12-08, from 04:11 UTC. Five searches ran side by side (rates; limits; AM; design; people and
  funding), about 280 tool calls in all, each keeping quotes, URLs and how every source was read. Sorting, the
  Bayesian-optimization papers and the LPBF crossover paper were searched directly. A last pass from 05:24 UTC (six
  more searches on the closed-loop gap, two on superalloy revert and cupronickel scrap) found Yang et al. 2026, Patten
  2025, Li et al. 2025 and the revert figures.
- **Second checks.** The figures the note leans on were then checked against their sources again: the EU 2023 annex
  table; the Aluminum Association's composition limits (and our count of more than 500 active wrought registrations);
  worldsteel's 2026 booklet; Takata et al. 2025 and Weidinger et al. 2026 in full text; Monti et al. 2025; Montanelli
  2026; Yang et al. 2026 in full text; the problem settings of Cakmak et al. 2020 and Daulton et al. 2022 in their
  full text; and the install call's statement on what the atomizer melts.
- **PDFs** were read as text with pypdf. None is committed, and neither are the search notes, which quote sources at
  length.
- **No code changed.** Nothing in `twin/`, the scenes or the renders.

## Sources

<!-- sources -->
Kinds: [PR] peer-reviewed, [Conf] peer-reviewed conference, [Rep] intergovernmental or NGO report, [Gov] government or
national lab, [Ind] industry association, [Std] standard, [Ven] vendor, [T] trade press, [Th] thesis, [Pre]
preprint, [Pat] patent, [Lab] this lab's own records. Each entry says how it was read: full text unless it says
abstract, snippet (a search engine's summary only), record (a database entry), page (a web page), or via another
source.

**Recycling rates, energy and CO2**

- `unep2011`: [Rep] Graedel, Allwood, Birat, Reck, Sibley, Sonnemann, Buchert, Hagelüken, *Recycling Rates of Metals: A Status Report*, UNEP International Resource Panel (2011), ISBN 978-92-807-3161-3, https://wedocs.unep.org/20.500.11822/8702; also J. Ind. Ecol. 15(3) (2011), doi:10.1111/j.1530-9290.2011.00342.x: EOL-RR and RC bins (figures 4 and 5) and values (tables C1, D1, F1)
- `eu2023`: [Gov] Grohol & Veeh, *Study on the Critical Raw Materials for the EU 2023: Final Report*, European Commission (2023), doi:10.2873/725585: EOL-RIR (annex 11); the 2023 list (34 raw materials; Cu and Ni strategic only)
- `usgs2026`: [Gov] USGS, *Mineral Commodity Summaries 2026* (2025 data), https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf: each chapter's recycling paragraph; world aluminum smelter production 74 Mt (2025); the Virginia titanium powder plant; scandium oxide price
- `usgs2025`: [Gov] USGS, *Mineral Commodity Summaries 2025* (2024 data): aluminum old scrap 37 % of apparent consumption
- `usgs2020`: [Gov] USGS, *Mineral Commodity Summaries 2020*, titanium chapter: 62,000 t of scrap used in 2019
- `iai`: [Ind] International Aluminium Institute: "Aluminium recycling saves 95% of the energy needed for primary aluminium production" (page, 2019 data); GHG release, December 2024 (2023 data), https://international-aluminium.org: page
- `worldsteel2026`: [Ind] worldsteel, *World Steel in Figures 2026* (2024 data): CO2 and GHG intensity by route
- `worldsteel2021`: [Ind] worldsteel, "Scrap use in the steel industry" fact sheet (May 2021), copy hosted by SAISI, https://www.saisi.org/wp-content/uploads/2024/02/Scrap-Fact-Sheet.pdf: 1.5 t CO2 avoided per metric ton of scrap (the copy carries an editor's note questioning it)
- `worldsteel-grades`: [Ind] worldsteel, "more than 3,500 grades of steel": snippet
- `ica2023`: [Ind] International Copper Association, *Copper Environmental Profile* (May 2023, 2019 data), https://internationalcopper.org/wp-content/uploads/2023/05/ICA-LCI-GlobalSummary-202305-F.pdf
- `doe2017ti`: [Gov] US DOE, *Bandwidth Study on Energy Use ... Lightweight Materials: Titanium* (2017), citing Norgate et al., J. Clean. Prod. 15:838 (2007), doi:10.1016/j.jclepro.2006.06.018: Kroll route 361 MJ/kg
- `iea2024`: [Rep] IEA, *Recycling of Critical Minerals* (2024), executive summary: snippet (iea.org returned 403)
- `issf`: [Ind] worldstainless (ISSF) pages quoting KIT's study for it: collection and recycled content: snippets (the reports returned 404)
- `graedel2022`: [PR] Graedel, Reck, Miatto, Nat. Commun. (2022), doi:10.1038/s41467-021-27829-w: abstract

**What limits recycling**

- `nakajima2009`: [PR] Nakajima, Takeda, Miki, Nagasaka, Mater. Trans. 50(3) (2009), J-STAGE MBW200806: where elements go in steel and copper remelting
- `nakajima2010`: [PR] Nakajima, Takeda, Miki, Matsubae, Nakamura, Nagasaka, Environ. Sci. Technol. 44:5594 (2010), doi:10.1021/es9038769: abstract
- `nakajima2011`: [PR] Nakajima, Takeda, Miki, Matsubae, Nagasaka, Environ. Sci. Technol. 45:4929 (2011), doi:10.1021/es104231n: abstract
- `hiraki2014`: [PR] Hiraki, Miki, Nakajima, Matsubae, Nakamura, Nagasaka, Materials 7:5543 (2014), doi:10.3390/ma7085543: its summary of Nakajima 2010 and the chloride flux
- `raabe2023`: [PR] Raabe, Chem. Rev. 123:2436 (2023), doi:10.1021/acs.chemrev.2c00799 (Europe PMC)
- `raabe2022`: [PR] Raabe, Ponge, Uggowitzer, Roscher, Paolantonio, Liu, ... Pogatscher, Prog. Mater. Sci. 128:100947 (2022), doi:10.1016/j.pmatsci.2022.100947 (TU Wien repository); through it, Boesch et al., Ji et al. (2012), Suzuki et al., Pereira et al. (2018) and Jarfors et al., Sustainability 12:1059 (2020), doi:10.3390/su12031059
- `daehn2017`: [PR] Daehn, Cabrera Serrenho, Allwood, Environ. Sci. Technol. 51:6599 (2017), doi:10.1021/acs.est.7b00997: abstract and one snippet
- `daehn2019`: [PR] Daehn, Cabrera Serrenho, Allwood, Metall. Mater. Trans. B (2019), doi:10.1007/s11663-019-01537-9: abstract
- `uba2025`: [Gov] Sutter et al. (Oeko-Institut), *AutoRess Factsheet 10: Use of recycled steel in automotive manufacturing*, Umweltbundesamt (2025), doi:10.60810/openumwelt-8452
- `modaresi2012`: [PR] Modaresi & Müller, Environ. Sci. Technol. 46:8587 (2012), doi:10.1021/es300648w: abstract
- `lovik2014`: [PR] Løvik, Modaresi, Müller, Environ. Sci. Technol. 48:4257 (2014), doi:10.1021/es405604g: abstract
- `billy2022`: [PR] Billy & Müller, Resour. Conserv. Recycl. 106827 (2022; the volume is 2023), doi:10.1016/j.resconrec.2022.106827: abstract
- `aa2018`: [Std] Aluminum Association, *International Alloy Designations and Chemical Composition Limits for Wrought Aluminum and Wrought Aluminum Alloys* (the "Teal Sheets", August 2018): composition limits; more than 500 active registrations, our count (about 530 in its density table)
- `pnnl-shape`: [Gov] PNNL, "ShAPE-recycled aluminum", https://www.pnnl.gov/available-technologies/shape-recycled-aluminum: page (a licensing page): 20-30 % new aluminum in melt recycling; iron tolerance
- `boin2005`: [PR] Boin & Bertram, JOM 57(8):26 (2005), copy hosted by the International Aluminium Institute: metal yields by scrap type
- `duflou2015`: [PR] Duflou, Tekkaya, Haase, Welo, Vanmeensel, Kellens, Dewulf, Paraskevas, CIRP Annals 64(1) (2015), doi:10.1016/j.cirp.2015.04.051
- `capuzzi2018`: [PR] Capuzzi & Timelli, Metals 8:249 (2018), doi:10.3390/met8040249
- `jrc2011`: [Gov] JRC, *End-of-waste Criteria for Copper and Copper Alloy Scrap* (JRC64207, 2011): snippet
- `cda-brass`: [Ind] Copper Development Association, "Brass Scrap Stream" (A7035): snippet
- `isri`: [Ind] ISRI, "Think tank: lead-free copper alloys": snippet
- `cda-cuni`: [Ind] Copper Development Association, "Wrought Copper Nickels (C70000-C73499)", https://datasheets.copper.org/wrought-copper-nickels.pdf: C70600, C71500 and welding-grade limits
- `jrc2024`: [Gov] Buesa, Piñero, Pedauga, Rueda-Cantuche, Baldassarre, *Can circularity in Titanium metal improve EU strategic autonomy?*, JRC139576 (2024)
- `patent-sx`: [Pat] CA2864507A1, a single-crystal superalloy's tramp limits: snippet
- `irvine1999`: [Pat] Irvine et al. (Howmet Research), US 5,922,148, "Ultra low sulfur superalloy castings and method of making" (1999): claims and examples (Google Patents page)
- `zhao2024`: [PR] Zhao, Gao, Yang, Liu, Li, Zhao, "Effect of Revert Addition on the Nitrogen Removal From Liquid Superalloy During Vacuum Induction Melting Process: Experimental and Simulation Studies", Metall. Mater. Trans. B 55:431-445 (2024, online 2023), doi:10.1007/s11663-023-02968-1: snippet; title and authors from Crossref

**Additive manufacturing**

- `takata2025`: [PR] Takata, Minamihama, Miyawaki, Cheng, Xu, Wang, Kim, Suzuki, Kobashi, Kato, Nat. Commun. 16:11105 (2025), doi:10.1038/s41467-025-67281-8 (Europe PMC)
- `song2023`: [PR] Song et al., Nature 618:63 (2023), doi:10.1038/s41586-023-05952-6 (Europe PMC)
- `monti2025`: [PR] Monti, Gobber, Turani, Papis, Priarone, Actis Grande, Bambach, Sustain. Mater. Technol. 45:e01606 (2025), doi:10.1016/j.susmat.2025.e01606; through it, Faludi, Baumers, Maskery, Hague, J. Ind. Ecol. 21(S1):S144 (2017)
- `weidinger2026`: [PR] Weidinger, Riabov, Samberger, Dumitraschkewitz, Weißensteiner, Schmid, Stemper, Tunes, Nyborg, Pogatscher, Eur. J. Mater. 6(1) (2026), doi:10.1080/26889277.2026.2718638 (Chalmers repository): CrossAlloy.57 by LPBF, Mg and Zn losses, 180-230 MPa and under 1 % elongation
- `martin2017`: [PR] Martin, Yahata, Hundley, Mayer, Schaedler, Pollock, Nature 549:365 (2017), doi:10.1038/nature23894: snippet
- `amazemet`: [Ven] AMAZEMET, "rePOWDER", https://www.amazemet.com/repowder: page
- `6k`: [Ven] 6K Additive's commissioned life-cycle study (Foresight Management, April 2022), as reported by the trade press: snippet
- `continuum`, `iperionx`: [T] trade-press reports on Continuum Powders and IperionX: snippets
- `iyer2018`: [PR] Iyer, Lim, Rios, Sims, Weiss, JOM 70:547 (2018), doi:10.1007/s11837-018-2764-9: abstract
- `nato`: [Gov] NATO RTO-MP-AVT-139: snippet
- `pr544`: [Lab] [PR #544's `notes/recycling.md`, at `3a0b37a`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3a0b37a/vertical-lab/notes/recycling.md); through it, Żrodowski et al., Materials 14:2541 (2021), doi:10.3390/ma14102541; Müller et al., IOP Conf. Ser. Mater. Sci. Eng. 1296:012036 (2023), doi:10.1088/1757-899X/1296/1/012036; Becker & Friedrich, ERZMETALL 74(4):222 (2021); and `waste.py`'s schedules
- `al-powder-market`: [T] market reports putting all aluminum powder at about 0.66-0.67 Mt in 2024: snippets

**Alloy design for recyclability**

- `raabe2019`: [PR] Raabe, Tasan, Olivetti, Nature 575:64 (2019), doi:10.1038/s41586-019-1702-5: cited for its argument; not re-read
- `trink2022`: [PR] Trink, Weissensteiner, Uggowitzer, Strobel, Pogatscher, Scripta Mater. 215:114701 (2022), doi:10.1016/j.scriptamat.2022.114701
- `cinkilic2022`: [PR] Cinkilic et al., Metall. Mater. Trans. A (2022), doi:10.1007/s11661-022-06711-4: abstract
- `novelis2016`: [Ind] Novelis press release on RC5754, 11 February 2016: page
- `ornl2025`: [Gov] ORNL, "New ORNL aluminum alloy to strengthen domestic auto supply chain", 22 September 2025, https://www.ornl.gov/news/new-ornl-aluminum-alloy-strengthen-domestic-auto-supply-chain: page
- `moodispaw2024`: [PR] Moodispaw, Cinkilic, Miao, Luo, Metall. Mater. Trans. A 55(5) (2024), doi:10.1007/s11661-024-07333-8: abstract
- `stemper2022`: [PR] Stemper, Tunes, Tosone, Uggowitzer, Pogatscher, Prog. Mater. Sci. 124:100873 (2022), doi:10.1016/j.pmatsci.2021.100873: abstract
- `das2007`: [PR] Das, Green, Kaufman, JOM 59:47 (2007): seen cited, not read
- `novelis-interview`: [T] S&P Global AutoTechInsight interview with Novelis Europe: snippet
- `gaustad2007`: [PR] Gaustad, Li, Kirchain, Resour. Conserv. Recycl. 52:180 (2007), doi:10.1016/j.resconrec.2007.03.005: abstract
- `gaustad2010`: [PR] Gaustad, Olivetti, Kirchain, J. Ind. Ecol. 14:286 (2010), doi:10.1111/j.1530-9290.2010.00229.x: abstract
- `gaustad2012`: [PR] Gaustad, Olivetti, Kirchain, Resour. Conserv. Recycl. (2012), doi:10.1016/j.resconrec.2011.10.010: title
- `montanelli2026`: [Th] Montanelli, *Data-Driven Design of Recycling-Friendly Aluminium Alloys*, MIT PhD thesis (2026), https://hdl.handle.net/1721.1/165556: abstract
- `yang2026`: [PR] Yang, Peng, Sun, Tao, Zeng, Zhang, Shu, Lu, Raabe, Han, Wei, "From scrap to prime: Designing high-performance alloys from dirty feedstocks with machine learning", Sci. Adv. 12 (2026), doi:10.1126/sciadv.aeg9183, PMC13665996 (Europe PMC); its preprint, Research Square (2025), doi:10.21203/rs.3.rs-7066209/v1, was read first
- `patten2025`: [Th] Patten, *Machine Learning Design and Experimental Production of Recycled Aluminum Alloys with Magnesium and Iron*, MS thesis, Michigan Technological University (2025), doi:10.37099/mtu.dc.etdr/2012: abstract
- `li2025mtc`: [PR] Li, Wang, Xue, Miao, Hou, Meng, Yang, Li, "Design of high strength and ductile recycled Al alloys by machine learning", Mater. Today Commun. 44:111929 (2025), doi:10.1016/j.mtcomm.2025.111929: abstract (Beijing Institute of Technology's record)
- `rao2024`: [PR] Rao, Bajpai, Zhang, "Active learning strategies for the design of sustainable alloys", Phil. Trans. R. Soc. A 382:20230242 (2024), PMC11531902: searched for scrap and recycling
- `li2026`: [Pre] Li et al., arXiv:2610.35946 (2026): abstract
- `hea2024`: [PR] Materials & Design (2024), "Design of novel high entropy alloys based on the end-of-life recycling rate and element lifetime for cryogenic applications": snippet
- `jmca2026`: [PR] J. Mater. Chem. A (2026), "Pareto-optimization of sustainable high-entropy alloys", https://pubs.rsc.org/en/content/articlelanding/2026/ta/d6ta02605b: snippet
- `tomra2023`: [Ven] TOMRA, "TOMRA launches AUTOSORT PULSE with dynamic LIBS technology" (2023): page
- `diazromero2021`: [PR] Díaz-Romero, Sterkens, Van den Eynde, Goedemé, Dewulf, Peeters, Resour. Conserv. Recycl. 172:105685 (2021), doi:10.1016/j.resconrec.2021.105685: snippet
- `brooks2019`: [PR] Brooks, Gaustad, Gesing, Mortvedt, Freire, Waste Manag. 85:519 (2019): record
- `rt2015`: [T] Patterson, "Choose the right tool for the right job", Recycling Today, 2 October 2015, https://www.recyclingtoday.com/article/rt1015-xrf-libs-hand-held-analyzers: page
- `taysom2025`: [PR] Taysom et al., Manuf. Lett. 45:75 (2025), doi:10.1016/j.mfglet.2025.06.209: abstract
- `pnnl2024`: [Gov] PNNL, "Metal Scrap Upcycled into High-Value Alloys with Solid Phase Manufacturing", 12 December 2024: page; the paper, Li X. et al., Nat. Commun. (2024), doi:10.1038/s41467-024-53062-2, not read
- `emf2019`: [Rep] Ellen MacArthur Foundation with Granta Design, *Circularity Indicators: An Approach to Measuring Circularity. Methodology* (2015, adapted 2019): the equations are font-encoded; F(X) not read
- `graedel2012`: [PR] Graedel et al., "Methodology of metal criticality determination", Environ. Sci. Technol. (2012): snippet of the abstract
- `doe2023`, `usgs2022`, `usgs2025-list`: [Gov] the US DOE's 2023 critical materials for energy, and USGS's 2022 (50) and 2025 (60) critical mineral lists: the lists as published
- `cakmak2020`: [Conf] Cakmak, Astudillo, Frazier, Zhou, "Bayesian Optimization of Risk Measures", NeurIPS 33 (2020), arXiv:2007.05554: abstract, and the problem setting in full text (HTML)
- `daulton2022`: [Conf] Daulton, Cakmak, Balandat, Osborne, Zhou, Bakshy, "Robust Multi-Objective Bayesian Optimization Under Input Noise", ICML, PMLR 162:4831 (2022), arXiv:2202.07549: abstract, and the problem setting in full text (HTML)
- `astudillo2021`: [Conf] Astudillo & Frazier, "Bayesian Optimization of Function Networks", NeurIPS 34 (2021), arXiv:2112.15311: abstract

**People and funding**

- `doe-remade2017`: [Gov] DOE, "Energy Department Launches New Manufacturing USA Institute Focused on Recycling and Reusing Materials" (January 2017): snippet
- `doe-remade-rfp6`: [Gov] DOE AMMTO, "Funding Selections: REMADE Institute, REMADE RFP 6", https://www.energy.gov/eere/ammto/funding-selections-remade-institute-remade-rfp-6: page
- `doe-remade2026`: [Gov] DOE, "DOE's REMADE Institute awards $4.8 million to strengthen materials recovery and recycling" (14 August 2026), https://www.energy.gov/cmei/articles/does-remade-institute-awards-48-million-strengthen-materials-recovery-and-recycling: page
- `doe-cmi2023`: [Gov] DOE EERE bulletin on the Critical Materials Innovation Hub, 21 August 2023, https://content.govdelivery.com/accounts/USEERE/bulletins/36b8734: page
- `doe-foa3105`: [Gov] DOE, project selections for FOA 3105 (Loukus Technologies), https://www.energy.gov/hgeo/project-selections-foa-3105-critical-material-innovation-efficiency-and-alternatives-set-3: snippet
- `arpae`: [Gov] ARPA-E program pages for METALS and ROSIE: page descriptions only
- `nsf`: [Gov] NSF award records (https://www.nsf.gov/awardsearch/showAward?AWD_ID=...): CR3 2113498 and 2113788; FMRG 2537030; CAREER 2441813; SBIR 2026106; Allanore 1760025: records
- `cordis`: [Gov] CORDIS records (https://cordis.europa.eu/project/id/...): HETEROCIRCAL 101124514, RecAL 101138747, ROAD-SiM 101062549: records
- `stinn2022`: [PR] Stinn & Allanore, "Selective sulfidation of metal compounds", Nature (2022), doi:10.1038/s41586-021-04321-5: title
- `openalex`: [Gov] OpenAlex author record A5100609041 (Ju Li), 993 works, searched over 2015-2026 for "scrap": record
- `yang2025ns`: [PR] Yang et al., Nat. Sustain. (2025), doi:10.1038/s41893-025-01539-3: abstract
- `yoon2025`: [PR] Yoon et al., Energy Environ. Sci. 18(12) (2025), doi:10.1039/D5EE01086A: abstract
- `gao2025`: [PR] Gao et al., Energy Storage Mater. (2025), doi:10.1016/j.ensm.2025.104269: title
- `meng2022`: [PR] Meng et al., Resour. Conserv. Recycl. (2022), doi:10.1016/j.resconrec.2022.106207: title
- `yu2023`: [PR] Yu et al., PNAS (2023), doi:10.1073/pnas.2217698120: abstract; Ju Li's authorship is the index's, not checked

**This lab**

- `osha`: [Gov] OSHA, lead standard for general industry, 29 CFR 1910.1025: cited, not read
- `pr427`: [Lab] PR #427's twin at `8abda27`: [`twin/spaces.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/8abda27/vertical-lab/twin/spaces.py) (both search spaces), [`notes/twin.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/8abda27/vertical-lab/notes/twin.md) (objectives, gates, benchmark prices, budgets) and `twin/data/usgs_mcs2026.json` (prices and import reliance behind CMDRI_log)
- `install-call`: [Lab] [`rePowder-BYU-Installation-Details.txt`](../../rePowder-BYU-Installation-Details.txt), the atomizer's install call: at 43:31-43:41, induction melting is "really only copper and aluminum"
