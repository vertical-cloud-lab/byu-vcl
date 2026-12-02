# World production by material, and product-form splits: notes (#497)

`production.csv` (originally 377 rows) and `forms.csv` (290 rows) were built by a research script (not committed) from the
three earlier tables (bulk inorganic, plastics, wood/bio-based, metals forms) plus new rows in `parts/*.jsonl`. New rows were added with
`scripts/add_rows.py`, which checks each quote against the locally extracted source text where one exists (`_check`).
Exact duplicates are dropped. Rows from different sources for the same material are kept on purpose as cross-checks, so filter by source before summing.

Six rows were added by hand afterwards (2 December 2026), so the table now has 383 rows:

- living biomass (Elhacham et al. 2020), the yardstick for the short answer's comparison of man-made mass with all living biomass, quoted from the paper's abstract as read from PubMed, with the main text's statement that both masses are dry weight;
- three rows from the Bureau of International Recycling's *World Steel Recycling in Figures 2020-2024* for section 2b: recycled steel used each year worldwide (a rounded estimate, about 630 Mt), use in BIR's seven key countries and regions (460.6 Mt in their 1,548.1 Mt of crude steel, 82% of the world's; BIR says the verified data in its statistics cover around 76% of world steelmaking), and the 2024 crude steel total BIR cites (1,882.6 Mt). The two scrap rows are tagged `Iron and steel (intermediate)`, like pig iron and DRI: they are inputs to steel, not additions to it. The PDF's text comes in two columns, so the quotes were read column by column.
- two rows of world population (World Bank indicator SP.POP.TOTL, read from its API: 8,140,897,523 in 2024 and 7,853,863,139 in 2020), for the short answer's tonnes per person. They are tagged `context: comparison (not man-made)` and have no `value_Mt`.

## Class mapping
- `Metals`: steel, pig iron and DRI (tagged `intermediate`, do not add to steel), Al, Cu, Zn, Pb, Ni, Mg, Ti sponge, Si metal, castings.
- `Construction minerals`: aggregates, concrete, asphalt mixture, dimension stone, plus binders (cement, lime, gypsum, gypsum board, bitumen). Bitumen is petroleum-derived and lime goes mostly to steel and chemicals. Both are grouped here by use.
- `Ceramics and glass`: glass by type, ceramic tiles, sanitaryware, refractories, fired-clay bricks (moved here from "construction materials").
- `Polymers`: plastics, synthetic fibres, elastomers (natural rubber too, with a note that it is bio-based), CFRP.
- `Bio-based`: wood (`Wood: …`), paper and pulp, natural fibres, man-made cellulosic fibres, leather, cork, bamboo (gap row).
- `Chemicals`: petrochemicals, inorganic bulk chemicals (soda ash, sulfur, salt, chlor-alkali, sulfuric acid), fertilisers/nitrogen, carbon materials (carbon black, carbon fibre).
- `Fuels`: crude oil, coal and gas (previously `context: fossil fuels`), plus wood fuel, charcoal and pellets. The remaining context rows keep their `context: …` labels. Two classes are new: `context: plastics cumulative and stock` and `context: textile fibres total`.

## Headline world totals (one per material; mass in Mt)
| material | value | year | source |
|---|---|---|---|
| Crude steel | 1,849 (finished steel 1,731; apparent use 1,718) | 2025 | worldsteel WSIF 2026 |
| Aluminium | 73.8 primary + 42.4 recycled = 116.2; semis 113.2 | 2025 | IAI Alucycle (June 2026) |
| Refined copper | 28.7 (5.3 secondary); total use incl. direct-melt scrap 34.6 | 2025 | ICSG Factbook 2026 |
| Refined zinc / lead / primary nickel | 13.83 / 13.63 / 3.81 | 2025 | ILZSG Feb 2026; INSG via SSW |
| Cement / lime / crude gypsum | 3,800 / 420 / 160 | 2025e | USGS MCS 2026 |
| Concrete | 14.0 bn m3 ≈ 32,480 Mt (31,360–33,600) | 2020 | GCCA; density 2.24–2.40 t/m3 from NRMCA |
| Aggregates | 39,000 (2024; 44,000 in 2019); UNEP 40,000–50,000 | 2024 | GAIN via Indian Cement Review (medium) |
| Glass | 150 (container 79, flat 71); no later world total. EU+UK 37.5 (2025), China flat 48.8 (2025) | 2014 | Westbroek et al. 2021 |
| Ceramic tiles / refractories | 14,950 million m2 ≈ 310 Mt (at 20.7 kg/m2) / 37.3 | 2024 / 2019 | ACIMAC-MECS via Ceramic World Review / refractories WORLDFORUM |
| Plastics | 430.9 (Plastics Europe scope); 460 (OECD incl. fibres, 2019) | 2024 | Plastics Europe |
| Paper and paperboard | 423.0 | 2024 | FAOSTAT |
| Sawnwood / wood-based panels | 445 / 393 million m3 ≈ 255.6 / 256.2 Mt | 2024 | FAOSTAT; my density factors |
| Textile fibres | 132 (polyester 77.7, cotton 24.5, MMCF 8.4) | 2024 | Textile Exchange MMR 2025 |
| Rubber | 32.5 demand (natural 15.7 + synthetic 16.8); natural production 15.0 | 2025 | IRSG / ANRPC |
| Bitumen | 120 | 2022 | Eurobitume (medium) |
| Castings | ≈120; in 2021 grey iron 43.8, ductile 24.8, steel 9.1, Al 14.6 | 2023 | Soinski & Jakubus 2026 (Arch. Foundry Eng.), census-based (medium) |
| Plasterboard | about 11,000 million m2 (94.1 Mt gypsum) | 2018–21 | medium |

## Scope differences that matter when comparing
- Production and use differ. Apparent steel use, copper usage, aluminium demand (AL Circle, 101.3 Mt in 2024), synthetic rubber (IRSG consumption) and carbon fibre (demand) all measure use, not output.
- Metal content and gross weight differ. ICSG semis (32.5 Mt) are gross weight including alloying zinc and tin; refined copper is Cu content. IAI recycled aluminium excludes alloying elements. USGS N is nitrogen content, converted here to NH3 (×17.03/14.01).
- Volume-to-mass conversions are flagged in `conversion_note`: wood uses FAO/ITTO/UNECE 2020 factors; concrete uses 2.32 t/m3. Tiles are converted at 20.7 kg/m2 (an ASCER average). Plasterboard and sanitaryware have no mass, so `value_Mt` is empty for them.
- Overlaps, so do not add these together: cement, aggregates and water sit inside concrete; bitumen and aggregates inside asphalt mixture; lime and gypsum partly inside cement; sulfur becomes sulfuric acid; salt feeds chlor-alkali and synthetic soda ash; soda ash feeds glass; castings are part of steel and aluminium; pig iron and DRI become steel; polyester, nylon and acrylic fibres are outside the Plastics Europe total, but PP fibre and elastane are inside it, and the OECD 460 Mt includes all synthetic fibres; Al semis, ingots and production are successive stages.
- Steel product forms: worldsteel's free yearbooks stop at 2017 for the long/flat split and at 2014 for detailed products. China stopped reporting detail in 2015, so those columns collapse. Coated, tinplate and electrical sheet are made from hot-rolled flat, so they are not additive. The only free 2025 product mix is world exports by product (455 Mt, about 26% of output), tagged `Steel (world exports)`.

## Gaps
- No free world cold-rolled steel series. The aluminium semis split comes only from AL Circle (2024 shares of demand, medium). IAI does not publish a free split by form.
- Plastics: no credible global split by conversion process or product form (film, sheet, pipe, profile, moulded). Only end-use sector and feedstock splits are available.
- Bulk chemicals: no free recent world totals for ethylene, propylene, BTX, chlorine, caustic soda or sulfuric acid. Those rows are 2011–2017 (IEA 2018, Essential Chemical Industry). Market-research aggregators were skipped.
- Carbon black: only low-quality market estimates (≈14 Mt, 2024).
- Glass: the only world total is for 2014. There is no world tonnage for container glass, glass wool or glass fibre (only China 7.56 Mt in 2024, and a low-quality 12 Mt world capacity).
- Castings by metal exist only for 2021, and copper, zinc and magnesium castings are missing. Sanitaryware (568 million pieces) and technical ceramics (0.72 Mt) come only from low-quality market research. Paints and coatings have no usable mass total.

## Numbers to treat with care
- Copper first-use and end-use shares were read off a labelled chart (p.46). The text layer was garbled, but the labels are clear.
- AL Circle aluminium shares and the INSG nickel estimate were quoted through a web fetch, not from a saved copy.
- Concrete mass is my conversion of a modelled GCCA volume. GCCA infers it from cement output, so it is not a census.
- Tile tonnage uses one Spanish average tile weight (±25%). The castings total of ≈120 Mt is rounded, and another review cites ≈111 Mt.
- AL Circle's castings share (23%, ≈23 Mt) is far above the census figure for aluminium castings (14.6 Mt, 2021). The likely difference is scope: foundry alloy versus net castings.
- Synthetic rubber is consumption. Carbon fibre has two 2025 demand estimates (0.149 vs 0.225 Mt). Carbon black (≈14 Mt) is low quality. The 2025 fibre total (139 Mt) comes from press coverage of TE 2026.
