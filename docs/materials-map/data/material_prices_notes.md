# 2024 first-sale prices per tonne: method notes and caveats

The prices are in `material_prices.csv`, one row per material, all in US dollars per metric ton for 2024.
Compiled 2026-12-02 for issue #497 and used by `scripts/17_value_by_material.py`.

**How the table is used.** `price_key` names the material row of `material_flows_resolved.csv`, or the figure
group, that a price applies to; `priced_as` is the product actually priced. Rows with no `price_key` are for
reference only. Four rows were changed from the research table, and each says so in its `basis`:

- **Manganese and chromium** enter the flow as tonnes of contained metal, so their ferroalloy prices are
  converted to a tonne of metal at typical grades (about 76% Mn in ferromanganese, 65% in silicomanganese,
  50% Cr in charge chrome; the grades are not sourced). The lows are ore prices from USGS, and chromium's
  high is the US ferrochromium price.
- **Glass** weights the container and flat rows 48:42, the 2014 split of world glass in `forms.csv`.
- **Recycled plastic** keeps the scrap price as its central value, but its high is raised to virgin
  polypropylene, since recyclate pellets sell nearer virgin prices than scrap.
- **Magnesium and titanium** were added from the USGS data release: magnesium metal (European free market)
  and titanium sponge. Section 1c's per-kilogram values for those elements blend metal with much cheaper
  minerals.

## How the numbers were made

- **No web search was available** when the table was compiled, so trade press (Fastmarkets, ICIS, ChemAnalyst, PIE, ENR, NRMCA and so on) was not searched. Every number comes from official datasets fetched directly:
  - **World Bank Pink Sheet** (annual and monthly xlsx, updated 3 Jan 2025): 2024 annual averages of LME aluminium, copper, zinc, lead and nickel, SGX/SICOM rubber, and the Cotlook A index. The low and high are the lowest and highest 2024 monthly averages.
  - **UN Comtrade** (public preview API): 2024 exports to the World by every reporter, at HS 6-digit or 4-digit. The unit value is the sum of FOB value divided by the sum of net weight, over reporters that report weight. Unless a row says otherwise, the low and high are named exporters or the value-weighted 25th and 75th percentiles of exporter unit values.
  - **Eurostat PRODCOM** (dataset DS-059358, EU27_2020, 2024): sold-production value divided by quantity, ex-works. Country ranges come from the same dataset. Some EU totals are rounded for confidentiality (PVALBASE/PQNTBASE). For example, ready-mixed concrete is EUR 24 bn ± 3 bn over 550 Mt ± 50 Mt.
  - **FAOSTAT Forestry** (bulk file): 2024 world export value divided by export quantity for paper, sawnwood and panels.
  - **USGS Mineral Commodity Summaries 2026**: US unit values for 2024. Crushed stone ($17.50/t) and sand & gravel ($13.90/t) are marked as estimates. Also used: the US ferrochrome price, the CIF China manganese-ore price and LME nickel.
- **Currency conversion:** EUR to USD at the ECB 2024 average reference rate, 1.08238 USD/EUR (https://data-api.ecb.europa.eu/service/data/EXR/A.USD.EUR.SP00.A?format=csvdata). The 2024 CNY rate (7.195/USD) and INR rate (83.66/USD) were retrieved too, but no figure in the CSV uses them.
- **What "first sale" means here:**
  - Comtrade figures are FOB export unit values. That is close to a producer price for traded commodities (metals, polymers, fibres, pulp and paper, panels).
  - PRODCOM figures are ex-works.
  - USGS figures are f.o.b. pit or plant.
  - None of these figures include VAT.

## Caveats, in order of importance

1. **Local construction products are EU only (US as well for aggregates).** This covers concrete, asphalt and bricks. I found no sourced 2024 price for China, India or other Asian markets. That matters, because most of the mass is made there.
   - Within the EU, ready-mix runs from about EUR 29/t (Italy, Bulgaria, Romania) to EUR 76/t (Sweden). Prices in emerging Asia are probably at or below the low end, and US prices above the EU average: US cement alone was $160/t at the mill in 2024 (USGS).
   - The concrete central is ready-mix only. Precast products are worth about 4.5 times as much per tonne (EU $229/t for structural components, $86/t for blocks), so the right blend depends on the precast share of the 29,900 Mt.
2. **Bricks are the weakest row.** PRODCOM reports clay bricks in m3, so converting to tonnes needs a gross density. I assumed 1.5 t/m3, which is unsourced: solid bricks are about 1.7–2.0 t/m3 and hollow blocks about 0.7–1.0. Comtrade brick data is unusable. Several reporters show exactly $252/t, which means estimated weights, and India's units are inconsistent. Asian kiln bricks, the bulk of the 2,180 Mt, are probably much cheaper per tonne than EU bricks, but I found no source.
3. **Trade unit values overstate domestic prices for heavy or local goods.** Exporters tend to ship premium grades: Italian tiles, decorated bottles, specialty epoxies. Where it mattered I took a median or excluded an outlier, and said so in the row.
   - Tiles exclude India, whose 6.5 kg/m2 is implausible.
   - Jute excludes Tanzania, which is probably sisal coded as jute.
   - Flat glass is the poorest of these: only 38% of HS 7005 export value reports weight, and China reports none.
4. **Steel** is a world export unit value for finished hot-rolled flat and long products ($648/t), dominated by China. US domestic prices were far higher (US export unit value $1,120/t). Crude steel, which is the 1,880 Mt, would sell as semis for somewhat less.
5. **Ferroalloys** are priced per tonne of alloy. If the report's "19 Mt of Mn" and "15 Mt of Cr" mean contained metal rather than alloy tonnage, use the per-tonne-of-metal conversions in the conversion column. The Mn and Cr grades behind them (FeMn about 76% Mn, SiMn about 65% Mn, charge chrome about 50% Cr) are typical values, not sourced.
6. **Polymers:**
   - **Polyurethane.** The central is the world isocyanate (MDI/TDI) unit value, because PU systems are roughly isocyanate plus polyol (polyol is about $2,000/t in EU PRODCOM).
   - **Thermosets.** The average falls sharply if urea- and melamine-formaldehyde resins are counted: EUR 0.50–0.89/kg in EU PRODCOM, against about $3,068/t for the epoxy/phenolic/unsaturated polyester mix.
   - **Recycled plastic.** The row prices traded scrap, not recyclate pellets. Pellets would be higher, but I found no public 2024 figure.
7. **Wood.** Sawnwood and panels are converted from $/m3 at the densities implied by the report's own masses and FAOSTAT 2024 production volumes: 0.575 t/m3 for sawnwood (256 Mt over 445.0 Mm3) and 0.651 t/m3 for panels (256 Mt over 393.4 Mm3). If the report uses different densities, convert again from the $/m3 figures.
8. **Plasterboard per m2.** The EU figure is EUR 2.75/m2 ($2.98/m2). At an assumed 9 kg/m2 (12.5 mm board, not sourced) that is $331/t. The central ($256/t) is the world export unit value per tonne of board.

## Regional rather than world

- **EU-27 only:** ready-mixed concrete, precast concrete, hot-mix asphalt and bricks. The brick high is a world trade figure.
- **US and EU only:** aggregates.

Everything else is either an exchange benchmark (LME, SGX, Cotlook) or a world trade unit value.

## Quick sanity check (report mass × central price; rough)

| Material | Value |
| --- | --- |
| Concrete | 29,900 Mt × $47 ≈ $1.41 trn (EU ready-mix price) |
| Steel | 1,880 Mt × $648 ≈ $1.22 trn |
| Paper | 423 Mt × $925 ≈ $391 bn |
| Aluminium | 115 Mt × $2,419 ≈ $278 bn |
| Copper | 34 Mt × $9,142 ≈ $311 bn |
| Aggregates | 13,000 Mt × $13.3 ≈ $173 bn |
| Asphalt | 2,040 Mt × $84.5 ≈ $172 bn |
| Bricks | 2,180 Mt × $60 ≈ $131 bn (very uncertain) |
| Sawnwood | 256 Mt × $514 ≈ $132 bn |
| Panels | 256 Mt × $658 ≈ $168 bn |

## Files used (fetched 2 Dec 2026)

- World Bank annual: https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Annual.xlsx
- World Bank monthly: https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx
- Comtrade: https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&cmdCode=<HS>&flowCode=X&partnerCode=0&partner2Code=0&customsCode=C00&motCode=0
- PRODCOM: https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-059358?format=JSON&lang=EN&time=2024&reporter=EU27_2020
- FAOSTAT: https://bulks-faostat.fao.org/production/Forestry_E_All_Data_(Normalized).zip
- USGS MCS 2026 chapters: https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-{stone-crushed,sand-gravel,cement,gypsum,manganese,chromium,nickel}.pdf
