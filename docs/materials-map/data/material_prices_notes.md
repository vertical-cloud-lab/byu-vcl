# 2024 first-sale prices per tonne: method notes and caveats

The prices are in `material_prices.csv`, one row per material (38 research rows), all in US dollars per metric ton for 2024.
Compiled 2026-12-02 for issue #497 and used by `scripts/17_value_by_material.py`.

**How the table is used.** `price_key` names the material row of `material_flows_resolved.csv`, or the figure
group, that a price applies to; `priced_as` is the product actually priced. Rows with no `price_key` are for
reference only. Four rows were changed from the research table, and each says so in its `basis`; two were added:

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

**No web search was available** when the table was compiled, so trade press was not searched (Fastmarkets, ICIS, ChemAnalyst, PIE, ENR, NRMCA and so on). Every number comes from official datasets fetched directly.

- **World Bank Pink Sheet** (annual and monthly xlsx, updated 3 Jan 2025): 2024 annual averages of LME aluminium, copper, zinc, lead and nickel, SGX/SICOM rubber, and the Cotlook A index. The low and high are the lowest and highest 2024 monthly averages.
- **UN Comtrade** (public preview API): 2024 exports to the World by every reporter, at HS 6-digit or 4-digit.
  - The world unit value is the sum of FOB value divided by the sum of net weight, over reporters that report weight.
  - Unless a row says otherwise, the low and high are named exporters or the value-weighted 25th and 75th percentiles of exporter unit values.
- **Eurostat PRODCOM** (DS-059358, EU27_2020, 2024): sold-production value divided by quantity, ex-works.
  - Country ranges come from the same dataset.
  - Some EU totals are rounded for confidentiality. For example, ready-mixed concrete is EUR 24 bn ± 3 bn over 550 Mt ± 50 Mt.
- **China NBS ten-day market prices** (流通领域重要生产资料市场价格). I averaged all 35 releases for 2024; there is none for mid-February, which is normal around the Spring Festival.
  - These are market prices including 13% VAT, so I divide by 1.13. As a check, NBS copper ex-VAT averages $9,233/t against LME $9,142/t.
  - The CNY rate is 7.1948 per USD, from the ECB 2024 averages.
  - 2024 averages, CNY/t: rebar 3,544.5; hot-rolled coil 3,668.6; float glass 1,606.2; P.O 42.5 bulk cement 330.1; LLDPE 8,494.1; PP 7,533.4; PVC 5,562.7; polyester POY 7,486.0; natural rubber SCRWF 14,791.9; corrugating medium 2,706.9; cotton 15,438.7.
  - Release IDs, all under https://www.stats.gov.cn/sj/zxfb/<yyyymm>/<id>.html: t20240113_1946522, t20240123_1946828, t20240202_1947216, t20240207_1947532, t20240321_1948076, t20240321_1948097, t20240325_1948145, t20240403_1948249, t20240412_1948512, t20240423_1948647, t20240506_1948962, t20240514_1950313, t20240524_1952672, t20240603_1954218, t20240613_1954619, t20240624_1955140, t20240703_1955359, t20240712_1955583, t20240723_1955829, t20240802_1955927, t20240813_1955970, t20240823_1956084, t20240903_1956185, t20240913_1956443, t20240923_1956638, t20241008_1956826, t20241013_1956900, t20241023_1957115, t20241101_1957234, t20241112_1957382, t20241122_1957564, t20241203_1957630, t20241213_1957747, t20241223_1957829, t20250103_1958140.
- **FAOSTAT Forestry** (bulk file): 2024 world export value divided by export quantity for paper, sawnwood and panels.
- **USGS Mineral Commodity Summaries 2026**: US unit values for 2024.
  - Crushed stone ($17.50/t) and sand & gravel ($13.90/t) are marked as estimates.
  - Also used: the US ferrochrome price, the CIF China manganese-ore price, LME nickel, and US cement ($160/t, for context).
- **Currency conversion:** EUR to USD at the ECB 2024 average, 1.08238 USD/EUR (https://data-api.ecb.europa.eu/service/data/EXR/A.USD.EUR.SP00.A?format=csvdata).
- **What "first sale" means here:**
  - Comtrade figures are FOB export unit values.
  - PRODCOM figures are ex-works.
  - USGS figures are f.o.b. pit or plant.
  - NBS figures are wholesale market prices, which I put ex-VAT.

## Blending rule for China-dominated products

For three products, China makes roughly half or more of world output and its home price sits well below the world export unit value: steel, float glass and polyester fibre. For these the central is the **unweighted mean of the China domestic price (ex-VAT) and the world export unit value**:

| Product | China domestic | World export unit value | Central |
| --- | --- | --- | --- |
| Steel | $444 | $648 | $546 |
| Float glass | $198 | $580 | $389 |
| Polyester | $921 | $1,335 | $1,128 |

For polymers, where China's share is about 30–40%, the central stays at the world export unit value, and the China price is used as the low (PP $927, PVC $684).

## Caveats, in order of importance

1. **Local construction products are EU only (US as well for aggregates).** This covers concrete, asphalt and bricks. I found no sourced 2024 price for China, India or other Asian markets, which make most of the mass.
   - Within the EU, ready-mix runs from about EUR 29/t (Italy, Bulgaria, Romania) to EUR 76/t (Sweden).
   - Cement prices suggest Chinese concrete is much cheaper. Bulk cement averaged $41/t ex-VAT in China (NBS), against $128/t in the EU (PRODCOM Portland cement, EUR 0.118/kg) and $160/t in the US (USGS). The world average for concrete is therefore probably below the EU central of $47/t. I have no source to put a number on it.
   - The concrete central is ready-mix only. Precast products are worth about 4.5 times as much per tonne (EU $229/t for structural components, $86/t for blocks), so the right blend depends on the precast share of the 29,900 Mt.
2. **Bricks are the weakest row.** PRODCOM reports clay bricks in m3, so converting to tonnes needs a gross density. I assumed 1.5 t/m3, which is unsourced: solid bricks are about 1.7–2.0 t/m3 and hollow blocks about 0.7–1.0. Comtrade brick data is unusable. Several reporters show exactly $252/t, which means estimated weights, and India's units are inconsistent. I found no price for Asian kiln bricks, which are most of the 2,180 Mt.
3. **Trade unit values overstate domestic prices for heavy or local goods.** Exporters tend to ship premium grades: Italian tiles, decorated bottles, specialty epoxies. Where it mattered I took a median or excluded an outlier, and said so in the row.
   - Tiles exclude India, whose 6.5 kg/m2 is implausible.
   - Jute excludes Tanzania, which is probably sisal coded as jute.
   - Flat glass: only 38% of HS 7005 export value reports weight.
4. **Paper.** The central is the FAOSTAT world export unit value ($925/t). Containerboard in China is far cheaper: corrugating medium was $333/t ex-VAT (NBS), against $543/t for traded case materials. With containerboard about 45% of the 423 Mt, the true world average may be nearer $800/t.
5. **Steel.** A US export unit value of $1,120/t shows how far the US sits above the world. Crude steel, which is the 1,880 Mt, would sell as semis for somewhat less than finished products.
6. **Ferroalloys** are priced per tonne of alloy. If the report's "19 Mt of Mn" and "15 Mt of Cr" mean contained metal, use the per-tonne-of-metal conversions in the conversion column. The Mn and Cr grades behind them are typical values, not sourced.
7. **Polymers:**
   - **Polyurethane.** The central is the world isocyanate (MDI/TDI) unit value; polyols are about $2,000/t in EU PRODCOM.
   - **Thermosets.** The average falls sharply if urea- and melamine-formaldehyde resins are included: EUR 0.50–0.89/kg in EU PRODCOM.
   - **Recycled plastic.** The row prices traded scrap ($418/t), not recyclate pellets, which would be higher. I found no public 2024 figure.
8. **Wood.** Sawnwood and panels are converted from $/m3 at the densities implied by the report's masses and FAOSTAT 2024 production volumes: 0.575 t/m3 for sawnwood (256 Mt over 445.0 Mm3) and 0.651 t/m3 for panels (256 Mt over 393.4 Mm3).
9. **Plasterboard per m2.** The EU figure is EUR 2.75/m2 ($2.98/m2), ranging from Poland at EUR 1.69 to Germany at EUR 3.13. At an assumed 9 kg/m2 (12.5 mm board, not sourced) that is $331/t. The central ($256/t) is the world export unit value per tonne of board.

## Regional rather than world

- **EU-27 only:** ready-mixed and precast concrete, hot-mix asphalt and bricks. The brick high is a world trade figure.
- **US and EU only:** aggregates.
- **Blends of China and world:** steel, float glass and polyester (see the blending rule above).

Everything else is either an exchange benchmark (LME, SGX, Cotlook) or a world trade unit value.

## Quick sanity check (report mass × central price; rough)

| Material | Value |
| --- | --- |
| Concrete | 29,900 Mt × $47 ≈ $1.41 trn (EU price; likely an overestimate) |
| Steel | 1,880 Mt × $546 ≈ $1.03 trn |
| Paper | 423 Mt × $925 ≈ $391 bn |
| Copper | 34 Mt × $9,142 ≈ $311 bn |
| Aluminium | 115 Mt × $2,419 ≈ $278 bn |
| Aggregates | 13,000 Mt × $13.3 ≈ $173 bn |
| Asphalt | 2,040 Mt × $84.5 ≈ $172 bn |
| Panels | 256 Mt × $658 ≈ $168 bn |
| Sawnwood | 256 Mt × $514 ≈ $132 bn |
| Bricks | 2,180 Mt × $60 ≈ $131 bn (very uncertain) |

## Files used (fetched 2 Dec 2026)

- World Bank annual: https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Annual.xlsx (monthly: same path, CMO-Historical-Data-Monthly.xlsx)
- Comtrade: https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&cmdCode=<HS>&flowCode=X&partnerCode=0&partner2Code=0&customsCode=C00&motCode=0
- PRODCOM: https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-059358?format=JSON&lang=EN&time=2024&reporter=EU27_2020
- FAOSTAT: https://bulks-faostat.fao.org/production/Forestry_E_All_Data_(Normalized).zip
- USGS MCS 2026 chapters: https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-{stone-crushed,sand-gravel,cement,gypsum,manganese,chromium,nickel}.pdf
- China NBS: the release IDs listed above.
