# What the world's man-made materials are made of

A map of the materials people make, from six angles: elements (periodic tables), mined
and raw materials, classes and subclasses, processed stock (the McMaster view),
distributors, and producers. Built for
[issue #497](https://github.com/vertical-cloud-lab/byu-vcl/issues/497). Every number traces
to a source in `data/`, and every figure is rebuilt by a script in `scripts/`.

## The short answer

- **We make about 51 Gt of material a year, and about 1,150 Gt is in use.** That is
  about 6 tonnes per person per year, and nearly 150 tonnes per person in use, for a world
  population of about 8.1 billion in 2024 and 7.9 billion in 2020 (World Bank). Food, feed and fuel
  are not counted. The categories in Elhacham et al. 2020 add up to 1,154 Gt in use in
  2020 (dry mass), about as much as all living biomass (1.1 Tt, also dry mass). Doubling
  roughly every 20 years, man-made mass passed it around 2020 (±6 years).
- **By mass, man-made material is mostly rock.** Construction minerals (concrete,
  aggregates and asphalt, with a little plasterboard) are 88% of what is made each year
  and 87% of what is in use. Bricks, tiles and glass add 5–8%. Of each year's output,
  metals are about 4%, wood and paper 2%, and plastics 1%.
- **So by element it is 45% oxygen.** Then come silicon at 17%, calcium at 15%, iron at
  7.1%, aluminium at 5.5% and carbon at 4.5%, by mass of what is made each year. Those
  six make up 94%, and with magnesium and sodium, 97%. What is in use is much
  the same (oxygen 46%, silicon 18%, calcium 14%).
  - Silicon against calcium hangs on how much of the world's sand, gravel and crushed
    stone is limestone or dolomite, which no world statistic records.
  - The five countries whose split could be found, 9% of world tonnage, average 31%. With
    assumed mixes for the rest, China's above all, the world comes to about 29% (17–42%).
  - Across that range, silicon is 15–20% and calcium 12–18%. Between the bounding
    scenarios of section 1a (all silicate rock, and a high bound of 44% carbonate from US
    averages), they span 14–24% and 7–19%.
  - Every element's share, with its production, value and largest producer, is in
    [`data/element_facts.csv`](data/element_facts.csv).
- **Leave out construction minerals, bricks and tiles, and what is left is mostly iron
  and carbon.** The metals, plastics, glass, wood, paper and fibres, the kind of material
  a parts catalog stocks, come to about 3.9 Gt a year: 50% iron, 22% carbon, 15% oxygen,
  3% aluminium and 3% hydrogen. They are 7.5% of the mass and two-thirds of the value.
- **About a quarter of that engineered material is made from scrap or recovered
  material** (26%, or 24% with steel at the rate the recycling industry reports for its
  seven key countries and regions), against 9% of everything the economy uses.
  Recovered paper is 56% of the fibre in paper. Lead is 67% recycled, aluminium 36%,
  steel 30–33%, copper 32% and plastics 10%.
- **As commodities, two elements are mined at the gigatonne scale.** Iron is 1.6 Gt a
  year (as iron ore) and calcium 1.9 Gt (mostly in cement). Next come chlorine, nitrogen,
  sodium and hydrogen at 100–170 Mt. Seventy-seven elements have a world production
  figure, running from those two down to iridium at 7 t.
- **The value sits in a few elements.** Iron, gold, aluminium, copper and calcium (as
  lime) are 69% of the roughly $1.5 trillion a year that primary element production is
  worth at 2024 prices.
- **By value, metals overtake rock.** The materials made in a year are worth about $6.0
  trillion at 2024 prices. Construction minerals are 88% of the mass and 30% of the
  value; metals are 4% of the mass and 38% of the value. Concrete and steel lead, at
  $1.0–1.4 trillion each.
- **Supply is concentrated, and mostly in China.** China is the largest producer of 41
  of the 65 elements with country data. Fourteen of those are rare earths, which share one
  country split. A single country supplies at least 70% of
  gallium, mercury, niobium (Brazil), silicon metal, bismuth, graphite, tungsten,
  tellurium, cobalt (DR Congo), vanadium, the rare earths and platinum (South Africa). China's 69.7% of indium falls
  just short.

- **Processed, steel leaves the mill about half as long products and half as flat.**
  Long means bar, rod, rebar and sections; flat means coil, sheet and plate. Copper is
  mostly drawn into wire (63%). Aluminium becomes extrusions (34%), sheet and foil (32%)
  and castings (23%). Steel sheet and coil alone, about 440 Mt a year, weighs about as
  much as all the world's plastics.
- **Stock sellers list a very different mix from what the world makes.**
  - Carbon and alloy steel is 85% of the metal made, but 46% of a metals service
    centre's listings. Aluminium, stainless steel and copper alloys are 10% of the
    tonnage and half the listings.
  - Engineering plastics (nylon, acetal, acrylic, PTFE and the like) are 7% of the plastic
    made, but 64% of a plastics distributor's listings. Polypropylene is a fifth of all
    plastic and 2% of the listings.
- **Seventy elements can be bought in pure form** from at least one of three research
  suppliers, and fifty from all three.

- **A large part of the metal goes through distributors.** That is 53% of stocked steel
  products in the EU, 32% of ordinary steel in Japan, and 23% of US mill shipments. The
  largest distributors are Reliance among metals service centres ($14.3bn), Brenntag in
  chemicals ($17.1bn), and Würth ($23.4bn) and Grainger ($17.9bn) in industrial supply.
- **No company makes much of the bulk materials.** The largest steelmaker, China Baowu,
  makes 7% of the world's steel, and the largest cement maker, CNBM, has 12% of the
  world's capacity. The largest single producers are in cobalt and the platinum-group
  metals: CMOC mines 45% of the world's cobalt and Nornickel refines 40% of its palladium. Countries are far more
  concentrated than companies: China makes 54% of the world's steel, through many firms.

![A year of man-made materials, split three ways: by class, mass against value; by element, all materials against engineered materials; and metals, world output against what stockists list](figures/overview.png)

## Contents

1. [Periodic tables](#1-periodic-tables)
   - [1a. What man-made materials are made of, by element](#1a-what-man-made-materials-are-made-of-by-element)
   - [1b. How much of each element is produced as a commodity](#1b-how-much-of-each-element-is-produced-as-a-commodity)
   - [1c. What each element's production is worth](#1c-what-each-elements-production-is-worth)
   - [1d. How concentrated each element's supply is](#1d-how-concentrated-each-elements-supply-is)
   - [1e. Which elements you can buy in pure form](#1e-which-elements-you-can-buy-in-pure-form)
2. [Mined and raw materials](#2-mined-and-raw-materials)
   - [2a. What is extracted](#2a-what-is-extracted)
   - [2b. How much is made from recycled material](#2b-how-much-is-made-from-recycled-material)
3. [Classes and subclasses](#3-classes-and-subclasses)
   - [3a. By mass](#3a-by-mass)
   - [3b. By value](#3b-by-value)
4. [Processed materials and stock supply](#4-processed-materials-and-stock-supply)
   - [4a. The forms materials are made into](#4a-the-forms-materials-are-made-into)
   - [4b. What stock sellers list (the McMaster view)](#4b-what-stock-sellers-list-the-mcmaster-view)
5. [Distributors](#5-distributors)
6. [Suppliers (producers)](#6-suppliers-producers)
7. [Cross-checks](#7-cross-checks)
8. [What is missing or weak](#8-what-is-missing-or-weak)
9. [Files and how to rebuild](#9-files-and-how-to-rebuild)

## Scope and definitions

- **Man-made materials** means materials made to be used: construction materials,
  metals, glass and ceramics, polymers, and wood, paper and fibres. Food, animal feed
  and burned fuels are left out, as are fertilisers and process chemicals, which are
  used up rather than built into things.
- **Two views.** *Flow* is what is produced in a year, about 2024 (each row keeps its
  own year). *Stock* is what is in use, in 2020, from Elhacham et al. 2020 (*Nature*
  588:442), whose categories come from Krausmann et al. 2018.
- **Mass**, unless a figure says otherwise. Values are US dollars at 2024 prices.
- **Confidence** is marked where a number rests on an assumption, such as an ore grade
  or a split that no source gives. Assumptions are written as `ASSUMED` in the scripts.

## 1. Periodic tables

### 1a. What man-made materials are made of, by element

![Share of man-made mass by element](figures/pt_manmade_mass_share.png)

| Element | Share of the yearly flow | Share of the in-use stock |
| --- | --- | --- |
| O | 45% (44.6–45.3) | 46% (45.1–45.8) |
| Si | 17% (14.2–23.6) | 18% (15.1–24.7) |
| Ca | 15% (6.9–19.0) | 14% (6.3–18.6) |
| Fe | 7.1% (6.5–8.4) | 6.5% (5.9–7.8) |
| Al | 5.5% (4.6–7.4) | 6.0% (5.0–7.8) |
| C | 4.5% (1.8–5.9) | 3.9% (1.2–5.3) |
| Mg | 1.4% | 1.4% |
| Na | 1.3% | 1.3% |
| K | 1.2% | 1.2% |
| H | 0.7% | 0.6% |
| Ti | 0.3% | 0.3% |
| everything else | 0.6% | 0.5% |

The ranges come from two bounding scenarios for aggregates, the sand, gravel and crushed
stone that make up about 80% of concrete and all of unbound fill:

- **Carbonate-rich, 44% carbonate rock.** Crushed stone at the US average of 70%
  limestone and dolomite (USGS MCS 2026), mixed with sand and gravel in US proportions.
  That 70% includes stone quarried for cement and lime, so this is a high bound: US
  construction aggregates alone are about 36% carbonate.
- **Silicate, no carbonate.** All aggregates as average crustal rock (CRC Handbook).

The central values take the world's aggregates as 29% carbonate rock: national
statistics where they exist and assumed mixes elsewhere, weighted by tonnage
([`data/aggregates_rock_types.csv`](data/aggregates_rock_types.csv)):

- Five countries' splits by rock type could be found, 9% of world tonnage between them. The US
  is 36% carbonate, Britain 41%, France 32%, Germany 22% and Japan 9%: 31% together.
- China, with 39% of world tonnage, has no split that could be found. Its mix is assumed
  from its geology and the countries above: 46% carbonate, with a range of 26–63%. That
  assumption alone supplies 18 of the 29 points. India (15% of tonnage) is assumed
  mostly granite, gneiss and basalt, at 5%.
- Putting every row at its own low or high gives a world range of 17–42%. China alone
  moves the world between 21% and 36%.

The working, and where to look for China's numbers, are in
[`data/aggregates_rock_types_notes.md`](data/aggregates_rock_types_notes.md).

![How the element shares move with the carbonate share of aggregates](figures/aggregate_sensitivity.png)

Between the two ends, every share moves in a straight line. Calcium passes silicon once
about a third (34%) of the world's aggregates is limestone or dolomite. That is inside the
estimate's range, so which of the two comes second after oxygen is not settled. Oxygen
hardly moves, because carbonate rock and silicate rock are both just under half oxygen
(48% and 46%). The numbers are in
[`data/aggregate_sensitivity.csv`](data/aggregate_sensitivity.csv).

Each material is converted to elements with a recipe from a cited analysis, listed in
[`scripts/compositions.py`](scripts/compositions.py):

- cement: oxide ranges for Portland cement
- glass: soda-lime glass
- bricks: clay composition
- bitumen: C/H/S analysis
- wood: dry-wood C/O/H
- plastics: the formula of each polymer
- concrete: 300 kg of cement per m³ (GCCA) and a density of 2,300 kg/m³ (NIST)
- gypsum: CaSO4·2H2O
- cast iron: 3.4% carbon and 2.2% silicon
- refractories: half alumina-silicate, half magnesia (assumed; no world split was found)

Steel, cast iron, aluminium, copper, zinc and lead enter at their own production,
including metal made from scrap, as raw steel already does. Other metals enter at their
primary production, and so do lithium, boron, the rare earths, zirconium and graphite.

![What each class of material is made of](figures/class_composition.png)

Take away construction minerals, bricks and tiles, and what is left is the kind of
material a parts catalog stocks: metals, glass, refractories, polymers, wood, paper and
fibres. That comes to about 3.9 Gt a year. It is half iron, 22% carbon and 15% oxygen.
After those come aluminium (3.2%), hydrogen (2.8%) and silicon (1.6%), then copper,
chlorine (from PVC), calcium, manganese, sodium, chromium, magnesium, zinc and lead, at
0.3–0.9% each.

![What engineered materials are made of](figures/pt_engineered_share.png)

![Where each element sits, by class of material](figures/element_classes.png)

Turned the other way, most of each major element sits in rock:

- Over 90% of the oxygen, silicon, calcium, magnesium and sodium in man-made materials is
  in construction minerals (concrete, aggregates, asphalt and plasterboard).
- So is 83% of the aluminium and 45% of the iron, as oxides in rock and cement rather
  than as metal. The 115 Mt of aluminium metal made each year is about 4% of the
  aluminium in man-made materials.
- Carbon is split between rock (limestone in aggregates and bitumen in asphalt, 63%), wood
  and paper (19%) and polymers (17%). Chlorine is all in PVC.

The rock share of iron, aluminium and manganese is at the high end, because the silicate
part of aggregates is modelled as average crust, and real sand is richer in quartz. The
numbers are in [`data/element_classes.csv`](data/element_classes.csv).

### 1b. How much of each element is produced as a commodity

![Primary production by element](figures/pt_primary_production.png)

This is the commodity view: mine, refinery or plant output, counted as contained
element. It is not the same as 1a. Oxygen and silicon (as silica) are not commodities,
and most calcium and carbon in materials arrive as limestone, sand and fuel rather than
as a traded element. Seventy-seven elements have a figure. Each conversion is in
[`data/element_contributions.csv`](data/element_contributions.csv), with what was
counted, the factor, and the confidence. Elements marked `*` need an assumed ore grade.
For the rare earths, total rare-earth oxide is split by the element distribution of each
country's main deposit type.

### 1c. What each element's production is worth

![Value of primary production by element](figures/pt_value.png)

Production times a 2024 price from the same USGS data release: about $1.5 trillion a
year across 69 elements. Metals are priced as contained metal. Bulk minerals take a US
unit value, which overstates the world average for products sold locally (marked `†`).
Cement is not valued as calcium, because it is a processed material, and at the US
price it would top the table on its own. Magnesite, 6.1 of magnesium's 7.2 Mt, has no
price here either, so calcium's and magnesium's prices per kg are over the part that is
valued. Per-chain detail is in
[`data/element_value_chains.csv`](data/element_value_chains.csv). Section 3b values the
materials made from the elements instead, which comes to about $6.0 trillion a year.

![A map of the elements: production against price](figures/element_price_volume.png)

Plotted against price, the elements fall along a band: the more of an element is made,
the cheaper a kilogram of it (a slope of about −0.6 on log-log axes). Just over half of
the 69 elements with a price (36) are worth between $1bn and $100bn a year, and the
median is $2.1bn.

- Furthest above the band are gold, rhodium, palladium, platinum, silver and iridium,
  then copper and aluminium.
- Furthest below it are lanthanum, samarium, ytterbium and europium, rare earths mined
  along with the valuable ones whether or not they are wanted. So are mercury and
  cadmium, by-products whose uses are shrinking.

The numbers are in [`data/element_price_volume.csv`](data/element_price_volume.csv).

### 1d. How concentrated each element's supply is

![Top producing country's share by element](figures/pt_top_country_share.png)

Shares come from the USGS country tables. `◆` marks the elements whose commodity carries
the 2025 US critical-minerals flag in the USGS data release. Herfindahl indices (a lower
and an upper bound, depending on how "other countries" is treated) are in
[`data/usgs_concentration.csv`](data/usgs_concentration.csv) for 90 production series.

### 1e. Which elements you can buy in pure form

![Elements sold in pure form](figures/pt_catalog_availability.png)

This map counts three research suppliers' catalogs (American Elements, Goodfellow and
Kurt J. Lesker), read from their XML sitemaps:

- 70 elements are sold as the element itself (foil, wire, rod, powder, sputtering
  targets) by at least one of them, and 50 by all three.
- None of the three sells the gases (hydrogen, nitrogen, oxygen, fluorine, chlorine and
  the noble gases), bromine, phosphorus, technetium, promethium, or anything heavier than
  bismuth except thorium as the pure element. Seven of those (H, N, O, F, P, Xe, U) are
  named in compound listings. Compounds are matched by element name only, so an oxide
  or chloride is not counted toward O or Cl.

The metals service centres in section 4 list six base metals between them in their
sitemaps: iron (as steel and cast iron), aluminium, copper, nickel, zinc and lead.
Counts per element are in
[`data/catalog_element_availability.csv`](data/catalog_element_availability.csv), and
next to every other per-element number in
[`data/element_facts.csv`](data/element_facts.csv).

## 2. Mined and raw materials

### 2a. What is extracted

![Raw materials by tonnage](figures/raw_materials.png)

- **Extraction.** The world extracted 95 Gt of raw material in 2020 (UNEP IRP Global
  Resources Outlook 2024), and GRO projects 107 Gt for 2024:
  - non-metallic minerals: 48%
  - biomass: 26%
  - fossil fuels: 16%
  - metal ores: 10%
- **Aggregates are the largest single raw material.** Sand, gravel and crushed stone come
  to about 39 Gt in 2024. That is GAIN's estimate; UNEP gives 40–50 Gt. Roughly 29% of it
  is limestone or dolomite, by the estimate in section 1a. Next come coal
  (9.1 Gt), oil (4.6 Gt), natural gas (3.1 Gt), iron ore (2.6 Gt), wood fuel (1.1 Gt) and
  industrial roundwood (1.0 Gt). Every other raw material with a world figure here is below
  0.5 Gt. Common clay and cement limestone have none.
- **Only part of extraction becomes material.** Krausmann et al. 2018 estimate that 59%
  of extraction (52 Gt in 2015) is stock-building material. The other 41% goes mostly to
  energy, feed and food.

The ranked list is in [`data/raw_materials.csv`](data/raw_materials.csv). The tidy USGS
release behind it is [`data/usgs_world_totals.csv`](data/usgs_world_totals.csv): 97 world
production series, all converted to tonnes, with the country rows in
[`data/usgs_country_production.csv`](data/usgs_country_production.csv).

### 2b. How much is made from recycled material

![Share of each material made from scrap or recovered material](figures/recycled_content.png)

- **About a quarter of the engineered materials are made from scrap or recovered
  material.** Each material's recycled share, applied to its tonnage, gives about 1.0 Gt
  of the 3.9 Gt (26%). Steel is 0.63 Gt of that and paper 0.24 Gt. With steel at 30%
  instead (see steel, below), the total is 0.94 Gt (24%). Materials without
  a usable world figure, 0.7 Gt in all, count as none recycled: wood above all (0.51 Gt),
  then cast iron, alloying metals and refractories.
- **The shares are not all measured the same way.** Plastics count post-consumer
  recyclate only. Aluminium's figure includes scrap from manufacturing, and zinc's
  residues from galvanizing; the other sources don't say which scrap they count.
- **Across everything the economy uses, the share is 9%.** UNEP's Global Resources
  Outlook 2024 puts recycled and recovered resources at 9.5 of the 105.7 Gt consumed in
  2019, a total that includes fuels, food and feed.
- **Material by material:**
  - Lead: 67% of refined lead is made from recycled material (9.2 of 13.6 Mt; ILZSG,
    2025).
  - Paper: 56% of the fibre that goes into it is recovered paper (243 of 431 Mt; FAO,
    2024).
  - Aluminium: 36% (42 of 116 Mt; IAI, 2025).
  - Steel: 33% by the estimate of the Bureau of International Recycling (BIR), or 30% at
    the rate of its key countries. From its own and worldsteel's calculations, BIR puts
    the recycled steel used in steelmaking at some 630 Mt a year, against 1,883 Mt of
    crude steel in 2024 (worldsteel's figure as BIR cites it; worldsteel's figure in
    section 7 is 1,884.6 Mt). Two checks:
    - BIR's seven key countries and regions, which made 1,548 Mt of crude steel (82% of
      the world's), used 461 Mt of recycled steel (30%). BIR says the verified data in
      its statistics cover around 76% of world steelmaking. To reach 630 Mt, the rest of
      the world would have to use 169.4 Mt in its 334.5 Mt of crude steel (51%), so BIR's
      world figure may be high.
    - A mass balance gives at least 22.9%. Of the 1,849 Mt of crude steel made in 2025,
      all the pig iron (1,271 Mt) and direct reduced iron (153 Mt) made could account for
      1,424 Mt, which leaves at least 424 Mt to scrap. It is a lower bound for three
      reasons, from general steelmaking practice rather than the sources here.
      Steelmaking loses more metal to slag and dust than the 38 Mt of alloying elements
      add. Pig iron and DRI carry carbon, silicon and gangue that do not end up in steel.
      And some pig iron goes to foundries. Separately, worldsteel reports that 30% of
      crude steel is made in electric arc furnaces.
  - Copper: 32%. That is 5.3 Mt refined from scrap plus about 5.9 Mt of scrap melted
    directly by fabricators (total use less refined output), of 34.6 Mt used (ICSG, 2025).
  - Glass: 19%, or 28 Mt of cullet in the 150 Mt of glass made in 2014 (Westbroek et al.
    2021's flow analysis). Harder 2018, which they cite, gives 27 Mt, 21% of glass made.
  - Zinc: 13% of refined zinc (ILZSG, 2023).
  - Synthetic fibres: 10%, or 9.4 of 91.0 Mt: 9.3 Mt of recycled polyester, mostly from
    PET bottles, and 0.1 Mt of recycled polyamide (Textile Exchange, 2024). Plastics
    Europe's total leaves out polyester, polyamide and acrylic fibres, so none of this is
    also counted under plastics.
  - Man-made cellulosic fibres (viscose, lyocell and the like): 1.1% from recycled
    feedstock such as pulp from textile waste (Textile Exchange, 2024).
  - Plastics: 10% post-consumer recyclate, nearly all of it mechanically recycled (41 of
    431 Mt; Plastics Europe, 2024).
  - Aggregates: 9% recycled in the EU, the UK and EFTA (256 of 2,916 Mt; Aggregates
    Europe, 2024). No world figure was found. Aggregates are construction minerals, so
    they are shown but not in the engineered total.
- **So most of what is made is new material.** Roughly three-quarters of the engineered
  material made each year comes from newly mined, extracted or harvested raw material.

Every share is in [`data/recycled_content.csv`](data/recycled_content.csv), with the rows
of `data/production.csv` and `data/forms.csv` it comes from (the `source_rows` column) and
their quotes. Its last two rows are the totals: the engineered materials, and UNEP's
figure for everything the economy uses.

## 3. Classes and subclasses

### 3a. By mass

![Material classes by mass](figures/material_classes.png)

| Class | Made in a year (Mt) | Share | In use, 2020 (Gt) | Share | Largest subclasses, Mt a year |
| --- | ---: | ---: | ---: | ---: | --- |
| Construction minerals | 45,046 | 87.6% | 1,000 | 86.7% | concrete 29,900; unbound aggregates 13,012; asphalt 2,040; plasterboard gypsum 94 |
| Ceramics and glass | 2,677 | 5.2% | 95 | 8.2% | fired clay bricks 2,180; ceramic tiles 310; glass 150; refractories 37 |
| Metals | 2,165 | 4.2% | 39 | 3.4% | steel 1,880; aluminium 115 (73 primary, 42 recycled); cast iron 69; copper 34; zinc 14; lead 14; manganese, chromium and other alloying elements 38 |
| Bio-based | 975 | 1.9% | 17 | 1.5% | paper and board 423; sawnwood 256; wood-based panels 256; cotton 25; cellulosic fibres 8; other plant fibres 7 |
| Polymers | 532 | 1.0% | 3 | 0.3% | plastics 431 (polyethylene 112, polypropylene 82, PVC 55, PET 27, PUR 23, PS 22, others and recycled 110); synthetic fibres 86; natural rubber 15 |
| Other materials | 3 | <0.1% | | | lithium, boron, rare earths, zirconium, graphite and other functional elements |

Every row of the yearly flow is in
[`data/material_flows.csv`](data/material_flows.csv), with its year, its source and the
recipe used to turn it into elements. Rows are from 2014 to 2025; the year each one
describes is in the file. [`data/material_flows_resolved.csv`](data/material_flows_resolved.csv)
adds the derived rows (unbound aggregates, the smaller metals and the functional
elements). The in-use stock comes from Elhacham et al. 2020, whose own classes are
coarser. Its "other" (23 Gt) is split here into wood 15, plastics 3 and glass 3 Gt with
Krausmann et al. 2018, and paper 2 Gt as the remainder (an assumption).

Left out on purpose, to avoid counting the same mass twice:

- cement, sand and water, which are inside concrete
- bitumen, which is inside asphalt
- pig iron and direct-reduced iron, which become steel
- castings of steel and aluminium, which are part of steel and aluminium output
- synthetic rubber (16.8 Mt), assumed to be inside Plastics Europe's total (its scope note
  doesn't mention elastomers)
- lime (420 Mt), which mostly goes into steelmaking and chemicals
- textile fibres that Plastics Europe already counts (polypropylene fibre and elastane)

### 3b. By value

At 2024 prices, the materials made in a year are worth about $6.0 trillion ($4.4–9.4
trillion on low and high prices), or $116 a tonne on average. By value the mix turns
over:

![By value, metals overtake rock](figures/value_by_material.png)

- Construction minerals are 88% of the mass but 30% of the value. Metals are 4% of the
  mass and 38% of the value. Polymers, and wood, paper and fibres, are 1–2% of the mass
  and 12–13% of the value each.
- The 3.9 Gt of engineered materials (everything but construction minerals, bricks and
  tiles) are 7.5% of the mass and two-thirds of the value. They average about $1,000 a
  tonne, against $43 for the rest.
- Concrete ($1.4 trillion) and steel ($1.0 trillion) lead, though by mass steel comes
  only fifth, after concrete, unbound aggregates, bricks and asphalt. Concrete takes an
  EU price ($47 a tonne, ready-mixed), and most concrete is made in Asia. In China,
  cement sells for about a third of the EU price ($41 against $128 a tonne), so the
  world's concrete is probably worth less. At a third of the EU price it would be worth
  about $0.47 trillion, under half as much as steel.
- Next come plastics ($585bn), paper and board ($391bn), copper ($306bn), the precious
  metals ($292bn) and aluminium ($279bn). Gold alone, 3,300 t a year, is worth $252bn,
  and the 29,000 t of gold, silver and platinum metals are worth more than the 115 Mt of
  aluminium.
- Unbound aggregates are a quarter of the mass and under 3% of the value, at about $13 a
  tonne.

Thirty-nine of the 84 materials take a first-sale price per tonne, with its source, a
low and a high, from the 40 rows of
[`data/material_prices.csv`](data/material_prices.csv). Another 44, mostly precious,
minor and specialty metals worth $363bn (6% of the total), take the element prices of
section 1c, with no range; gold's $252bn is one of them. Thulium has no price. The
sources:

- LME metals, rubber and cotton: World Bank Pink Sheet averages for 2024.
- Steel, polymers, fibres, glass, tiles, plasterboard, refractories, castings and
  ferroalloys: world export unit values from UN Comtrade. For steel, float glass and polyester fibre, which
  China makes half or more of, the central is the mean of that and China's home price
  (National Bureau of Statistics, net of VAT).
- Concrete, asphalt and bricks: Eurostat PRODCOM, EU only. Aggregates: USGS and PRODCOM.
  Wood and paper: FAOSTAT. Magnesium and titanium: USGS.

The weakest rows are bricks, whose price per m³ needs an assumed density, and the local
products priced in Europe ([`data/material_prices_notes.md`](data/material_prices_notes.md)).
This is not the same as the $1.5 trillion of section 1c, which values the elements as
mined commodities, before they are made into materials. The numbers are in
[`data/value_by_material.csv`](data/value_by_material.csv).

## 4. Processed materials and stock supply

### 4a. The forms materials are made into

![What forms materials are made into](figures/forms.png)

- **Steel.** In 2017, long products (bar, rod, rebar and sections) were 49% of hot-rolled
  output and flat products (coil, sheet and plate) 47%. The more detailed 2014 split of
  hot-rolled products puts sheet and coil at 23%, rebar 17%, plate 16% and wire rod 12%,
  and leaves 12.5% not itemised. Coated sheet (121 Mt) and welded tube (91 Mt) are made from
  those products, so they are not added on top. worldsteel's free yearbooks stop there,
  and China stopped reporting the detail in 2015.
- **Aluminium, 2024 demand.** Extrusions 34%, flat-rolled products including foil 32%,
  castings 23%, wire and cable 8%. This split comes from trade press (AL Circle); the
  International Aluminium Institute doesn't publish one for free.
- **Copper, 2025 first use.** Wire 63%, tube 12%, sheet and strip 11%, rod and bar 9%,
  foil 5% (ICSG).
- **Glass, 2014.** Containers 48%, flat glass 42%, fibre and other 6%, tableware 5%. These
  are the shares Westbroek et al. 2021 cite from Harder. They add up to 101%, so the figure
  scales them to 100%. The same paper's flow analysis has 79 Mt of container glass and
  71 Mt of flat glass, together its whole 150 Mt.
- **Plastics.** No credible world split by product form (film, sheet, pipe, profile,
  moulding) was found, only splits by polymer and by end use.

The figure's numbers are in [`data/forms_figure.csv`](data/forms_figure.csv). All 290
rows behind it are in [`data/forms.csv`](data/forms.csv), including end-use splits and the
source quote for each number. World and regional production figures, 383 sourced rows
from bulk chemicals to carbon fibre, are in [`data/production.csv`](data/production.csv).

![A map of engineered materials, by material and form](figures/engineered_map.png)

Weighted by tonnage, the forms make one map of the 3.9 Gt of engineered material made in a
year:

- Half of it is steel. Hot-rolled sheet and coil alone (436 Mt) is about as heavy as all
  plastics (431 Mt) or all paper and board (423 Mt).
- Rebar is 8% of all engineered material and plate 7.5%.
- Outside steel, the largest single tiles are sawnwood (256 Mt), containerboard (192 Mt)
  and polypropylene (82 Mt).

Form shares come from other years than the totals they divide: steel's are 2014 shares of
hot-rolled products applied to 2024 raw steel, and 12.5% of that hot-rolled output is not
itemised. Every tile is in [`data/engineered_map.csv`](data/engineered_map.csv).

### 4b. What stock sellers list (the McMaster view)

![What stock sellers list against what the world makes](figures/catalog_vs_tonnage.png)

**Method.** This is a census of the catalogs of companies that sell stock material.

- Every product URL in each seller's published XML sitemap is sorted by material family
  and form, using keyword rules that can be read in
  [`scripts/catalog_census/classify.py`](scripts/catalog_census/classify.py).
- Robots.txt was read first, and nothing it disallows was fetched. No product pages
  were crawled.
- Each seller is counted at the URL level closest to "one product". Its listings are
  turned into shares, and the shares are averaged, so a seller with 17,000 SKU pages
  counts no more than one with 100 category pages.
- Listings measure variety on offer, not sales or tonnes.

**What the census shows.**

- **Metals service centres** (Alro, Industrial Metal Supply, Metal Supermarkets, Metals
  Depot, Ryerson) list far more aluminium, stainless steel and copper alloys than their
  share of tonnage.
  - Carbon and alloy steel is 85% of the metal made, and 46% of their listings (35–80%
    by seller).
  - Aluminium is 5.5% of the tonnage and 22% of the listings; stainless steel 3.1% and
    17%; copper and its alloys 1.6% and 11%.
  - Cast iron, 3.3% of the tonnage, is almost absent: most of it is sold as castings made
    to order, not as stock.
- **Plastics distributors** (Boedeker, Professional Plastics, Interstate, Alro, Plastics
  International, Emco) are mostly engineering plastics.
  - Nylon, acetal, acrylic, PTFE, polycarbonate, PEEK and the like are 64% of listings,
    against 7% of world plastic. The figure shows 8%, because it leaves out the 10% of
    plastic that is recycled or bio-based, which Plastics Europe does not split by
    polymer.
  - Polyethylene, mostly UHMW and HDPE, is 16%. Polypropylene is 2%, PVC 6%, and
    polystyrene and polyurethane under 1% each.
  - Commodity plastics are sold by the tonne, as pellets, to converters. Distributors sell
    machinable sheet, rod and tube.
- **McMaster-Carr** was not crawled or counted. Its robots.txt bars 13 AI crawlers,
  ClaudeBot among them, from the whole site, and this census was run by an AI agent.
  Three public landing pages (raw materials, metals and plastics) were each read once, as
  a cross-check, for the product counts they display. They were fetched with Claude Code's
  web-fetch tool, whose user agent, Claude-User, the file doesn't name, so its rules for
  all other agents apply, and those allow these pages. That is the
  green bar in the figure: steel 33%, stainless steel 28%, aluminium 23%, copper alloys
  11%. The tilt is the same as the service centres'. McMaster shows 48,513 metal products
  and 23,172 plastic products.
- **Raw material is a small part of a general industrial catalog.** At MSC Industrial,
  142 of 6,520 category nodes (2.2%) are raw materials.

**Forms at the sellers.** Shares of listings, averaged over sellers:

| Form | Metals service centres | Plastics distributors | Goodfellow (research) |
| --- | ---: | ---: | ---: |
| sheet and plate | 26% | 51% | 5% |
| bar | 22% | 12% | 1% |
| rod | 11% | 19% | 14% |
| tube and pipe | 19% | 13% | 5% |
| angle, channel, beam | 13% | 3% | |
| mesh and grating | 8% | 1% | 1% |
| wire | 1% | | 13% |
| foil | <1% | 1% | 36% |
| powder | | | 24% |

Service centres sell structural shapes. Goodfellow, the only research supplier whose forms
could be counted, lists mostly foil, powder, rod and wire.

![Metal forms: world output against stockists' listings](figures/metal_forms_vs_listings.png)

Set against world output, the service centres' forms lean the same way as their metals:

- Sheet, plate, coil and foil are 39% of the steel, aluminium, copper and cast iron
  made, and 26% of the listings.
- Tube and pipe are 7% of the tonnage and 19% of the listings. Sections and extrusions
  are 9% and 13%.
- Castings, 5% of the tonnage, are not listed at all, since they are made to order.
- Bar, rod and wire are close (39% and 34%), but most of that tonnage is rebar and wire
  rod, which go to fabricators and wire drawers.

The world split combines worldsteel's hot-rolled products (2017, with sections and welded
tube from its 2014 detail), AL Circle for aluminium (2024) and ICSG for copper (2025).
Data:

- [`data/catalog_vs_tonnage.csv`](data/catalog_vs_tonnage.csv)
- [`data/catalog_forms.csv`](data/catalog_forms.csv)
- [`data/metal_forms_vs_listings.csv`](data/metal_forms_vs_listings.csv)
- the raw counts by seller, family and form in [`data/catalogs/`](data/catalogs/)

[`data/catalogs/catalog_notes.md`](data/catalogs/catalog_notes.md) lists every seller
looked at, including those skipped for robots.txt or bot walls, and the known failure
modes.

## 5. Distributors

![The largest companies that distribute materials](figures/distributors.png)

Between the producers and the people who use materials sit several kinds of
distributor. [`data/distributors.csv`](data/distributors.csv) has 116 companies in nine
segments. Each has its revenue, its tonnage where it publishes one, what it sells, and a
quote from its filing or results release.

- **Metals service centres** buy from mills, cut and process, and sell in small lots.
  - Reliance ($14.3bn in 2025, 6.4 million tons) is the largest in North America, three
    times the size of Ryerson ($4.6bn).
  - In Europe, thyssenkrupp Materials Services ($12.9bn) and Klöckner ($7.2bn) lead.
  - Reliance's sales are 53% carbon steel, 17% aluminium and 13% stainless steel. That is
    close to the catalog census in section 4 and far from world tonnage.
- **Asian steel trading houses** are much larger. Xiamen C&D and Wuchan Zhongda each
  handled 70–75 Mt of steel in 2024, about 4% of world output each (their "handled"
  volumes can double count).
- **Commodity traders** (Vitol, Trafigura and Glencore's marketing arm) turn over
  $220–343bn, mostly oil, gas and coal, at thin margins. Glencore's marketing arm sold
  126 Mt of metals and minerals in 2025, not counting coal. Trafigura traded 104 Mt, coal
  included.
- **Chemical distributors.** Brenntag ($17.1bn), Tricon ($14.0bn) and Univar ($11.5bn)
  lead. Brenntag keeps a quarter of its sales as gross profit (€3.8bn on €15.2bn).
- **Plastics distributors** are smaller: Vinmar about $4bn, and Inabata's plastics segment
  $2.7bn.
- **Industrial (MRO) supply.** Würth ($23.4bn) and Grainger ($17.9bn) lead. McMaster-Carr
  is private and publishes no revenue. Outside estimates run from $0.5bn to $17bn with no
  stated method, so none is used.
- **Lab and research supply.** Thermo Fisher's research and safety channel ($7.4bn),
  Avantor/VWR ($6.6bn) and Merck's lab business ($5.1bn) lead. Specialist makers of
  research materials are tiny by comparison: Goodfellow's group turnover was £35m.

![How much material is sold through distributors](figures/distribution_channels.png)

**How much material goes through distributors.** Only a few sources publish a share:

- Steel:
  - EU: 53% of stocked steel products (EUROMETAL, 2023).
  - Japan: 32% of ordinary-steel orders (JISF, 2025).
  - US: 23% of mill shipments (AISI via USGS, 2023). The MSCI estimate is more than 30%
    of carbon steel and more than 50% of specialty steel, since imports bypass the mill
    data.
- Wrought aluminium, US: 17% (USITC, 2015).
- Polyethylene and polypropylene resin, US and Canada: 17–19% (ACC via Plastics News,
  2015).
- Chemicals: 10–12% of sales, and 17% of specialty chemicals (BCG, about 2017; low
  confidence).

In dollars, US merchant wholesalers sold $199bn through metal service centres in 2024
(US Census AIES). They also sold $240bn of lumber and construction materials, $147bn of
chemicals (of which $35bn plastics materials) and $83bn of industrial supplies.

Revenue is not comparable across segments. A trader's turnover is gross pass-through, a
distributor's includes the material it resells, and a retailer like Home Depot sells far
more than materials. Overlaps and old figures are listed in
[`data/distributors_notes.md`](data/distributors_notes.md).

## 6. Suppliers (producers)

![How much of each material its largest producer makes](figures/suppliers.png)

[`data/suppliers.csv`](data/suppliers.csv) lists the largest producers of 42 materials,
360 company rows in all. Each row has the company's tonnage or capacity, the world total
on the same basis where one exists, its share, and a quote from the source. The figure
shows 26 of the 42. The other 16 have no share on a comparable basis:

- four lists rank companies by revenue: chemicals, industrial gases, tyres and container
  glass
- eight give tonnage or capacity but no world total on the same basis: polysilicon,
  potash, synthetic rubber, flat glass, glass fibre, wood-based panels, polyolefins and
  bricks
- paper, rare earths and niobium, for the reasons at the end of this section
- Class 1 nickel is shown as all primary nickel instead

What the figure shows:

- **Bulk materials are spread across many companies.**
  - China Baowu made 130 Mt of steel in 2024, 6.9% of the world's; the ten largest
    steelmakers made 28%.
  - CNBM and Anhui Conch have 12% and 9% of the world's cement capacity.
  - The largest aggregates producer that reports a tonnage, CRH, quarries under 1% of the
    world's aggregates.
- **Plastics are nearly as spread out.** Sinopec made 5.4% of the world's polymers in 2021
  (Wood Mackenzie), ExxonMobil 5.0% and LyondellBasell 4.5%. In polyethylene and
  polypropylene capacity, Sinopec (30 Mt a year) and PetroChina (22 Mt) lead, by a
  low-quality community ranking; no better company tonnages were found.
- **Base metals are more concentrated:**
  - Vale mines 11.6% of the world's iron ore.
  - Chalco makes 10.5% of its primary aluminium.
  - Freeport mines 8.3% of its copper, and Jiangxi Copper refines 8.3%.
- **Of the materials with a comparable share, cobalt and the platinum-group metals have
  the largest single producers.** CMOC mines 45% of
  the world's cobalt, Nornickel refines 40% of its palladium and Anglo American Platinum
  (now Valterra) 32% of its platinum.
- **Uranium, carbon fibre, nickel and lithium are concentrated too.** Kazatomprom mines
  21% of the world's uranium, Toray has 20% of its carbon-fibre capacity, Tsingshan makes
  19% of its primary nickel and SQM mines 17% of its lithium, and Indorama has 17% of
  bottle-grade PET resin capacity. Gold and silver are not:
  Newmont mines 5.8% of the world's gold and Fresnillo 6.6% of its silver.
- **Some building products are oligopolies.** Knauf has 25% of the world's gypsum
  wallboard capacity, and the five largest makers 75%.
- **Revenue-only lists** cover chemicals (BASF $70.6bn, then Sinopec and Dow), industrial
  gases (Linde $33bn, Air Liquide), tyres (Michelin, Bridgestone) and container glass.

Company concentration is not country concentration (section 1d). China is the largest
producer of 41 elements, often through many companies that each have a small share.

![The largest producing country against the largest company](figures/country_vs_company.png)

Fourteen materials have both a company list and a USGS country table. For 13 of them the
largest producing country holds 1.7 to 8 times the share of the largest company:

- China makes 54% of the world's steel, but its largest steelmaker, Baowu, makes 7%. The
  same holds for its aluminium (60% against Chalco's 10.5%), cement and refined copper.
- Where mining is concentrated, so are companies: the DR Congo mines 75% of the world's
  cobalt, and CMOC 45%.
- Palladium is the exception. Russia's 41% is almost all Nornickel's 40%.

Bases differ from row to row (capacity or output; 100% of subsidiaries or equity share;
fiscal or calendar year), and joint ventures can appear under two owners. See
[`data/suppliers_notes.md`](data/suppliers_notes.md) before comparing rows. The numbers
in the two figures are in
[`data/suppliers_concentration.csv`](data/suppliers_concentration.csv) and
[`data/country_vs_company.csv`](data/country_vs_company.csv).

Left out of the figure:

- Paper: Nine Dragons, the largest, reports 21.5 Mt of sales (about 5% of world output),
  not production.
- Rare earths: China Northern holds 70% of China's mining quota, but only MP Materials
  has a world share.
- Niobium: CBMM, by far the largest, reports only the gross weight of its ferroniobium
  and other products (99,460 t in 2022), not their niobium content, so it has no
  comparable share.

## 7. Cross-checks

Independent figures that the numbers above can be checked against:

| What | This map | Check | Agreement |
| --- | --- | --- | --- |
| Material made in a year | 51 Gt (about 2024) | 52 Gt of stock-building material extracted in 2015 (Krausmann et al. 2018) | close; Elhacham et al.'s 30 Gt a year is net growth of the stock, after waste |
| Crude steel | 1,880 Mt (USGS, 2024) | 1,884.6 Mt (worldsteel, 2024) | 0.2% |
| Primary aluminium | 72.8 Mt (USGS, 2024) | 73.8 Mt (IAI, 2025) | 1.4%, a year apart |
| Iron | 1.6 Gt in iron ore (2024) | pig iron 1,271 Mt and DRI 153 Mt (2025), about 1.33 Gt of iron | ore is about 20% higher; it also goes to stocks, losses and other uses |
| Plastics and fibres | 431 + 86 = 517 Mt (2024) | 460 Mt including fibres (OECD, 2019) | consistent with growth since 2019 |
| Concrete | 29.9 Gt, from 2024 cement | 32.5 Gt in 2020 (GCCA's 14.0 billion m³, converted here at 2.32 t/m³, the midpoint of NRMCA's range) | cement fell from 4.2 to 3.9 Gt |
| Aggregates bound in concrete | 24 Gt | 25.9–29.6 Gt in 2012 (UNEP) | close |
| Concrete's composition | O 47–48%, Si 14–24%, Ca 9–22% | NIST "ordinary concrete": O 57.5%, Si 30.5%, Ca 4.3% | NIST's mix is nearly all quartz sand, which has more silicon than the crustal rock of the silicate scenario |
| Metals service centres' mix | listings: carbon and alloy steel 46%, aluminium 22%, stainless steel 17% | Reliance's 2025 sales: carbon steel 53%, aluminium 17%, stainless steel 13% | same tilt away from tonnage |
| McMaster-Carr | service centres' listings (above) | McMaster's metals page: steel 33%, stainless 28%, aluminium 23% | same tilt |

## 8. What is missing or weak

- **What the world's aggregates are made of.** No world statistic says how much is
  limestone and how much is silicate rock. National statistics cover 9% of world tonnage,
  and China's 39% is assumed. Across the estimate's own range, 17–42% carbonate, silicon
  is 15–20% of all man-made mass and calcium 12–18%, so the range spans 34% carbonate,
  where calcium passes silicon. The bounding scenarios, all silicate rock and 44%
  carbonate, give silicon 14–24% and calcium 7–19%. China's split of aggregates by rock
  type would remove most of the uncertainty in section 1a.
- **Old or thin world totals:**
  - Glass: 2014 is the latest world total.
  - Refractories: a 2019 forecast.
  - Ceramic tiles: m² converted at one Spanish average weight (±25%).
  - Concrete: modelled from cement, not counted.
- **Recycled content.** Steel's 33% rests on the Bureau of International Recycling's
  rounded estimate of 630 Mt a year, which implies about half scrap outside its seven key
  countries and regions, against 30% inside them. The glass share is from 2014, and
  recycled aggregates are shown for Europe only. Materials with no usable world figure,
  0.7 Gt in all and mostly wood (0.51 Gt), count as none recycled. The shares also
  differ in what they count (section 2b).
- **Product forms:**
  - Plastics: no world split by form (film, sheet, pipe, profile) was found.
  - Steel: forms stop in 2017 (long and flat) and 2014 (detail), and there is no
    cold-rolled series.
  - Aluminium: forms come from trade press.
- **Distribution shares** are few and old: chemicals and resin 2015–2017, US aluminium
  2015. There is no world figure for steel.
- **Producers:**
  - Aggregates cover only the four SEC filers.
  - Polyethylene and polypropylene have only a low-quality community capacity list.
  - Some large producers publish nothing: Chinese aluminium smelters (Xinfa, East Hope,
    SPIC), APP and Oji (paper). CBMM (niobium) gives gross product weight only.
- **Catalogs:**
  - Listings are not sales.
  - The sellers counted are mostly American.
  - McMaster-Carr and several others could not be counted because of robots.txt or bot
    walls.
  - Sitemaps can lag the live catalog.
- **Assumptions in the recipes,** each marked `ASSUMED` in
  [`scripts/compositions.py`](scripts/compositions.py). Examples: average crust standing
  in for silicate rock, all glass treated as soda-lime, the refractory mix, and Bakelite
  standing in for all other thermosets. They decide the large elements, not the trace
  ones.
- **Left out by definition:** food, feed and fuel; fertilisers and process chemicals;
  paints, coatings and adhesives (no usable world tonnage); synthetic rubber (assumed
  inside the plastics total).
- **Value.** Section 1c uses US prices for bulk minerals sold locally, marked `†`, and
  leaves out cement. Section 3b prices concrete, asphalt and bricks in the EU, though most
  are made in Asia, and converts brick prices from m³ with an assumed density. Steel is
  priced as hot-rolled products, which crude steel is not yet.

## 9. Files and how to rebuild

```bash
cd docs/materials-map/scripts
python 01_usgs_tidy.py          # USGS MCS 2026 release -> tonnes, country shares
python 02_element_production.py # tonnes per element, with each conversion recorded
python 03_element_value.py      # value per element at 2024 prices
python 04_material_flows.py     # yearly flow and in-use stock, element by element
python 05_periodic_tables.py    # the periodic-table maps
python 06_raw_materials.py      # raw-materials ranking
python 07_material_classes.py   # classes and subclasses
python 08_class_composition.py  # element shares within each class
python 10_forms.py              # product forms
python 11_catalogs.py           # stock sellers' listings against tonnage, metals and forms; element availability
python 09_element_facts.py      # one table with every per-element number (after 11, whose counts it includes)
python 05_periodic_tables.py    # again, to draw the availability map from 11's output
python 12_distributors.py       # distributors and channel shares
python 13_suppliers.py          # largest producers, and largest country against largest company
python 14_price_volume.py       # production against price, per element
python 15_engineered_map.py     # engineered materials by material and form
python 16_element_classes.py    # the class of material that holds each element
python 17_value_by_material.py  # mass against value, material by material
python 18_aggregate_sensitivity.py # element shares against the carbonate share of aggregates
python 19_overview.py           # the summary figure at the top of this report
python 20_recycled_content.py   # share of each material made from recycled feedstock
```

The research tables in `data/` (production, forms, distributors, suppliers, and the
catalog counts) were gathered from the web, and each row carries its source URL and a
quote. The scripts above only read them. The catalog counts can be rebuilt from saved
sitemaps with [`scripts/catalog_census/`](scripts/catalog_census/). The sitemaps
themselves are not committed.

Python 3.11 or later, with pandas, numpy, matplotlib and squarify. The catalog census scripts in `scripts/catalog_census/` also need requests, beautifulsoup4 and lxml.

| File | What it holds |
| --- | --- |
| [`data/usgs_world_totals.csv`](data/usgs_world_totals.csv), [`usgs_country_production.csv`](data/usgs_country_production.csv), [`usgs_concentration.csv`](data/usgs_concentration.csv) | USGS Mineral Commodity Summaries 2026 data release, tidied to tonnes |
| [`data/element_production.csv`](data/element_production.csv), [`element_contributions.csv`](data/element_contributions.csv) | primary production per element, and each conversion behind it |
| [`data/element_value.csv`](data/element_value.csv), [`element_value_chains.csv`](data/element_value_chains.csv) | value of each element's production at 2024 prices |
| [`data/material_flows.csv`](data/material_flows.csv), [`material_flows_resolved.csv`](data/material_flows_resolved.csv) | the yearly flow, one row per material, with source and recipe |
| [`data/aggregates_rock_types.csv`](data/aggregates_rock_types.csv), [`aggregates_rock_types_estimate.csv`](data/aggregates_rock_types_estimate.csv) | the carbonate share of aggregates in 14 country and regional rows, each sourced or marked assumed; the weighted world estimate |
| [`data/element_share.csv`](data/element_share.csv), [`class_composition.csv`](data/class_composition.csv), [`element_classes.csv`](data/element_classes.csv), [`aggregate_sensitivity.csv`](data/aggregate_sensitivity.csv) | element shares of the flow and the stock (both bounding scenarios and the central estimate), of each class (in `class_composition.csv`, the plain `Construction minerals` column is the carbonate-rich scenario), and each element's split across classes; the flow's shares for carbonate shares of aggregates from 0 to 70% |
| [`data/element_facts.csv`](data/element_facts.csv) | every per-element number side by side (118 rows): shares of the yearly flow, the in-use stock and the engineered materials, primary production, value (with the tonnage that is valued), largest producer, catalog counts |
| [`data/raw_materials.csv`](data/raw_materials.csv), [`material_classes.csv`](data/material_classes.csv) | the raw-materials ranking and the class totals |
| [`data/material_prices.csv`](data/material_prices.csv), [`value_by_material.csv`](data/value_by_material.csv) | 2024 first-sale prices per tonne, 40 sourced rows with a low and a high; each material's tonnage, price and value |
| [`data/recycled_content.csv`](data/recycled_content.csv) | the share of each material made from recycled feedstock, with the production and forms rows it draws on, and the two totals |
| [`data/production.csv`](data/production.csv) | world and regional production figures, 383 sourced rows |
| [`data/forms.csv`](data/forms.csv), [`forms_figure.csv`](data/forms_figure.csv), [`engineered_map.csv`](data/engineered_map.csv) | product-form and end-use splits, 290 sourced rows; the engineered-materials map, tile by tile |
| [`data/catalogs/`](data/catalogs/), [`catalog_vs_tonnage.csv`](data/catalog_vs_tonnage.csv), [`catalog_forms.csv`](data/catalog_forms.csv), [`metal_forms_vs_listings.csv`](data/metal_forms_vs_listings.csv), [`catalog_element_availability.csv`](data/catalog_element_availability.csv) | the catalog census and what is derived from it |
| [`data/distributors.csv`](data/distributors.csv), [`distribution_channels.csv`](data/distribution_channels.csv) | 116 distributors in 9 segments; channel shares |
| [`data/suppliers.csv`](data/suppliers.csv), [`suppliers_concentration.csv`](data/suppliers_concentration.csv), [`country_vs_company.csv`](data/country_vs_company.csv) | 360 producer rows for 42 materials; the largest producer's share; the largest country against the largest company |
| `data/*_notes.md` | method, definitions and known problems for each research table |
