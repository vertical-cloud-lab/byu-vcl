# What the world's man-made materials are made of

A map of the materials people make, from six angles: elements (periodic tables), mined
and raw materials, classes and subclasses, processed stock (the McMaster view),
distributors, and producers. Built for
[issue #497](https://github.com/vertical-cloud-lab/byu-vcl/issues/497). Every number traces
to a source in `data/`, and every figure is rebuilt by a script in `scripts/`.

## The short answer

- **We make about 50 Gt of material a year, and about 1,150 Gt is in use.** That is
  roughly 6 tonnes per person per year, and 140 tonnes per person in use (Elhacham et al.
  2020 put the in-use stock at 1.15 Tt in 2020). Food, feed and fuel are not counted.
- **By mass, man-made material is mostly rock.** Concrete, aggregates and asphalt are
  89% of what is made each year and 87% of what is in use. Metals are about 4%, wood and
  paper 2%, and plastics 1%.
- **So by element it is mostly oxygen.** Oxygen is 45% of all man-made mass, then
  silicon (14–24%), calcium (7–19%), iron (6–8%), aluminium (4–7%) and carbon (2–6%).
  Those six make up 94%, and with magnesium and sodium, 97%. Silicon and calcium swap places depending on whether the world's
  aggregates are mostly silicate rock or limestone. No world statistic records that, so
  both ends are shown.
- **Leave out construction minerals and what is left is mostly iron and carbon.** The
  metals, plastics, glass, wood and paper a parts catalog stocks come to about 3.4 Gt a
  year: 54% iron, 23% carbon, 13% oxygen, 3% hydrogen and 2% aluminium.
- **As commodities, two elements are mined at the gigatonne scale.** Iron is 1.6 Gt a
  year (as iron ore) and calcium 1.9 Gt (mostly in cement). Next come chlorine, nitrogen,
  sodium and hydrogen at 100–170 Mt. Seventy-seven elements have a world production
  figure, running from those two down to iridium at 7 t.
- **The value sits in a few elements.** Iron, gold, aluminium, copper and calcium (as
  lime) are 69% of the roughly $1.5 trillion a year that primary element production is
  worth at 2024 prices.
- **Supply is concentrated, and mostly in China.** China is the largest producer of 41
  of the 65 elements with country data. Fourteen of those are rare earths, which share one
  country split. A single country supplies at least 70% of
  gallium, mercury, niobium (Brazil), silicon metal, bismuth, graphite, tungsten,
  tellurium, cobalt (DR Congo), vanadium, the rare earths and platinum (South Africa).

<!-- ANGLES-4-5-6-SUMMARY -->

## Contents

1. [Periodic tables](#1-periodic-tables)
2. [Mined and raw materials](#2-mined-and-raw-materials)
3. [Classes and subclasses](#3-classes-and-subclasses)
4. [Processed materials and stock supply](#4-processed-materials-and-stock-supply)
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
| O | 45% (44.8–45.5) | 45% (45.1–45.8) |
| Si | 19% (14.1–23.8) | 20% (15.1–24.7) |
| Ca | 13% (6.9–19.2) | 12% (6.3–18.6) |
| Fe | 7.4% (6.5–8.4) | 6.9% (6.0–7.9) |
| Al | 5.9% (4.5–7.3) | 6.4% (5.0–7.8) |
| C | 3.6% (1.6–5.7) | 3.2% (1.2–5.3) |
| Mg | 1.5% | 1.5% |
| Na | 1.4% | 1.5% |
| K | 1.3% | 1.3% |
| H | 0.7% | 0.6% |
| Ti | 0.3% | 0.3% |
| everything else | 0.4% | 0.4% |

The ranges come from two scenarios for aggregates, the sand, gravel and crushed stone
that make up about 80% of concrete and all of unbound fill. The carbonate-rich scenario
uses US crushed stone, which is 70% limestone and dolomite (USGS MCS 2026), in US
proportions. The silicate scenario treats all aggregates as average crustal rock (CRC
Handbook). The truth for the world lies between them. Each material is converted to
elements with a recipe from a cited analysis, listed in
[`scripts/compositions.py`](scripts/compositions.py):

- cement: oxide ranges for Portland cement
- glass: soda-lime glass
- bricks: clay composition
- bitumen: C/H/S analysis
- wood: dry-wood C/O/H
- plastics: the formula of each polymer
- concrete: 300 kg of cement per m³ (GCCA) and a density of 2,300 kg/m³ (NIST)

Metals other than steel, aluminium and copper enter at their own primary production.
So do lithium, boron, the rare earths, zirconium and graphite.

![What each class of material is made of](figures/class_composition.png)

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
price it would top the table on its own. Per-chain detail is in
[`data/element_value_chains.csv`](data/element_value_chains.csv).

### 1d. How concentrated each element's supply is

![Top producing country's share by element](figures/pt_top_country_share.png)

Shares come from the USGS country tables. `◆` marks the elements whose commodity carries
the 2025 US critical-minerals flag in the USGS data release. Herfindahl indices (a lower
and an upper bound, depending on how "other countries" is treated) are in
[`data/usgs_concentration.csv`](data/usgs_concentration.csv) for 90 production series.

<!-- PT-CATALOG -->

## 2. Mined and raw materials

![Raw materials by tonnage](figures/raw_materials.png)

- **Extraction.** The world extracted 95 Gt of raw material in 2020 (UNEP IRP Global
  Resources Outlook 2024), and GRO projects 107 Gt for 2024:
  - non-metallic minerals: 48%
  - biomass: 26%
  - fossil fuels: 16%
  - metal ores: 10%
- **Aggregates are the largest single raw material.** Sand, gravel and crushed stone come
  to about 39 Gt in 2024. That is GAIN's estimate; UNEP gives 40–50 Gt. Next come coal
  (9.1 Gt), oil (4.6 Gt), natural gas (3.1 Gt) and iron ore (2.6 Gt). Every other mined
  mineral is below 0.5 Gt.
- **Only part of extraction becomes material.** Krausmann et al. 2018 estimate that 59%
  of extraction (52 Gt in 2015) is stock-building material. The other 41% goes to energy,
  feed and food.

The ranked list is in [`data/raw_materials.csv`](data/raw_materials.csv). The tidy USGS
release behind it is [`data/usgs_world_totals.csv`](data/usgs_world_totals.csv): 97 world
production series, all converted to tonnes, with the country rows in
[`data/usgs_country_production.csv`](data/usgs_country_production.csv).

## 3. Classes and subclasses

![Material classes by mass](figures/material_classes.png)

<!-- CLASSES-TABLE -->

## 4. Processed materials and stock supply

<!-- FORMS-AND-CATALOGS -->

## 5. Distributors

<!-- DISTRIBUTORS -->

## 6. Suppliers (producers)

<!-- SUPPLIERS -->

## 7. Cross-checks

<!-- CROSSCHECKS -->

## 8. What is missing or weak

<!-- GAPS -->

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
```

Python 3.11 or later, with pandas, numpy, matplotlib and squarify.

<!-- FILES-TABLE -->
