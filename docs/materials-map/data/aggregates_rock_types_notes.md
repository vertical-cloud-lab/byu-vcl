# Carbonate share of the world's construction aggregates: notes

Companion to `aggregates_rock_types.csv`, compiled 2026-12-02 for issue #497. `scripts/04_material_flows.py` reads the table and uses the weighted world share as the central value of section 1a.

## Result

- **Central estimate: 29% carbonate (limestone + dolomite) by mass of world aggregates. Range 17-42%.**
  The range sets every row to its low, then to its high, at once, so it is a deliberately wide,
  fully correlated bracket.
- **Coverage is thin.** Real rock-type data cover 3.4 Gt (US, UK/GB, France, Germany, Japan),
  **8.7% of the 39.0 Gt world total**. The tonnage-weighted mean of those five rows is 31%.
- **China decides the answer.** It is 39% of world tonnage and contributes 18 of the 29 points.
  With China alone at its low (26%) or high (63%), the world is 21% or 36%. No primary source on
  China's rock mix could be reached (see "What could not be found").

## Method

1. Tonnage per country: GAIN's world total (39.0 bnt in 2024) and its China (39%) and India
   (5.9 bnt) shares; Aggregates Europe (UEPG) 2024 country table for Europe; USGS MCS 2026
   for the US; METI estimates via the Japan Crushed Stone Association (JCSA) for Japan.
2. Rock type of crushed stone, from national primary sources where they exist: USGS Minerals
   Yearbook 2023 tables, the Aggregate Minerals Survey for Great Britain 2023, the UNICEM/UNPG
   monthly survey (France, 2025), the BGR *Deutschland - Rohstoffsituation 2024* report, and the
   Limestone Association of Japan.
3. Implied carbonate share of all aggregates = carbonate crushed rock / (sand and gravel +
   marine + crushed rock). Sand and gravel are counted as 0% carbonate (see caveats).
4. World share = sum(weight x share) / sum(weight). Weights are tonnes of aggregate. For Europe
   these are UEPG 2024 totals including recycled aggregate, on the assumption that recycled
   aggregate has the same rock mix as primary. Rest of world = 39.0 Gt minus all listed rows.

## Weighted calculation, step by step

| Row | Weight (Gt) | Share of world | Carbonate share low / central / high (%) | Contribution to central (pts) | Basis |
|---|---:|---:|---|---:|---|
| United States | 1.950 | 5.0% | 35 / 36 / 38 | 1.80 | SOURCED |
| United Kingdom (Great Britain survey) | 0.267 | 0.7% | 38 / 41 / 42 | 0.28 | SOURCED |
| France | 0.306 | 0.8% | 30 / 32 / 33 | 0.25 | SOURCED |
| Germany | 0.511 | 1.3% | 20 / 22 / 23 | 0.29 | SOURCED |
| Japan | 0.365 | 0.9% | 8.5 / 9 / 10 | 0.08 | SOURCED |
| China | 15.210 | 39.0% | 26 / 46 / 63 | 17.94 | Total SOURCED; split and rock type ASSUMED |
| India | 5.900 | 15.1% | 1 / 5 / 13 | 0.76 | Total SOURCED; split and rock type ASSUMED |
| Spain | 0.163 | 0.4% | 37.6 / 47.9 / 58.1 | 0.20 | Tonnage SOURCED (UEPG); rock type ASSUMED |
| Italy | 0.161 | 0.4% | 29.4 / 41.1 / 49.9 | 0.17 | Tonnage SOURCED (UEPG); rock type ASSUMED |
| Poland | 0.275 | 0.7% | 6.4 / 11.2 / 16.0 | 0.08 | Tonnage SOURCED (UEPG); rock type ASSUMED |
| Russia | 0.760 | 1.9% | 2.0 / 6.0 / 10.0 | 0.12 | Tonnage SOURCED (UEPG); rock type ASSUMED |
| Turkey | 0.320 | 0.8% | 62.0 / 76.3 / 85.9 | 0.63 | Tonnage SOURCED (UEPG); rock type ASSUMED |
| Rest of Europe (UEPG 42-country total minus the countries above) | 1.463 | 3.8% | 10 / 20 / 30 | 0.75 | Tonnage SOURCED (UEPG); rock type ASSUMED |
| Rest of world (39.0 Gt minus all rows above) | 11.349 | 29.1% | 10 / 20 / 35 | 5.82 | Tonnage by difference; rock type ASSUMED |
| **World** | **39.00** | 100% | **17.0 / 29.2 / 42.1** | **29.2** | |

Contribution = weight x central share / 39.0 Gt. The points add up to the 29.2% central value.

## Key sourced numbers

- **US**: crushed stone 1,500 Mt in 2025, "about 70% was limestone and dolomite", but "72% ...
  construction aggregate ... 17% for cement manufacturing; 6% for lime manufacturing"; sand and
  gravel 870 Mt (USGS MCS 2026). From MYB 2023 Tables 9-10 (my arithmetic): limestone + dolomite
  are 67.7% of crushed stone with a reported construction use (314.6 of 464.5 Mt) and 63.3% of the
  915 Mt reported with no use. So US *construction* aggregates are about **36% carbonate**
  (0.65 x 1,080 / 1,950), not the 44% of the report's scenario A. That 44% counts the 23% of US
  crushed stone that is cement and lime feed as aggregate.
- **Great Britain 2023**: England and Wales crushed rock aggregate is 73% limestone/dolomite, 19%
  igneous, 8% sandstone. Scotland is 91% igneous, 6% sandstone, 3% limestone. Crushed rock is
  109.7 Mt of 164.9 Mt primary. That gives 61.8% of crushed rock and **41% of primary** aggregate.
- **France 2025**: alluvial sand and gravel 97.3 Mt, *granulats calcaires* 85.1 Mt, *granulats
  éruptifs* 86.0 Mt, 268.5 Mt in all excluding recycled. Carbonate is 49.7% of crushed rock and
  **32% of all aggregate**.
- **Germany 2024 (BGR)**: crushed natural stone 167 Mt, of which 81.8 Mt carbonate ("Anteil an
  Kalk- und Dolomitsteinen ... 49 %"); sand and gravel 211 Mt; 378 Mt in all. That is **22%**.
  BGR's recount puts crushed stone 23 Mt below the 190 Mt that MIRO and UEPG report.
- **Japan FY2017**: 365 Mt supply (crushed 261, gravel/sand 90, other 14). Limestone shipped
  for concrete aggregate and roads was 30.4 + 3.5 = 33.9 Mt, about **9%**.

## Assumptions (all marked ASSUMED in the CSV)

- **China**: machine-made (crushed) share 83% (75-90%). Limestone + dolomite 55% (35-70%) of
  crushed rock, bracketed by the measured analogues: France and Germany 49%, GB 62%, US 63-68%.
  Reasons: carbonate terrain dominates the high-demand south and southwest; large integrated
  cement-aggregate producers quarry limestone; granite, tuff and basalt dominate the southeast
  coast and northeast. Implied 46% (26-63%).
- **India**: crushed 75%, carbonate 7% (2-15%) of crushed rock. Granite, gneiss and quartzite
  of the peninsular shield, plus Deccan basalt, dominate; limestone goes mainly to cement.
  Implied 5% (1-13%).
- **Spain 70%, Italy 70%, Turkey 80%, Poland 35%, Russia 15% of crushed rock** (ranges in the
  CSV), from regional geology. Tonnage is UEPG 2024.
- **Rest of Europe 20% (10-30%)**: the Nordic countries, Netherlands, Denmark, Switzerland,
  Ukraine and Belarus are near 0%; Greece, Croatia, Slovenia, Ireland and Belgium are
  carbonate-rich.
- **Rest of world 20% (10-35%)**: the Middle East, North Africa, Thailand, northern Vietnam and
  Mexico are carbonate-rich; Brazil, Indonesia, Korea, Australia and the African shield are
  silicate-rich. This 11.3 Gt block is 29% of world tonnage and contributes about 6 points.

## Caveats

- Shares are rock-type masses, not carbonate-mineral contents. Commercial limestone is typically
  about 85-98% carbonate minerals (not measured here), which pushes the mineral share down a few
  percent. Sand and gravel are not carbonate-free, though: glacial gravels in the US Midwest,
  Germany, Poland and Russia contain limestone clasts, Mediterranean alluvium and Gulf sands
  can be calcareous, and Israel's 62 Mt is listed as sand and gravel but is quarried rock. These
  errors partly cancel; neither was quantified.
- Years differ: 2023-2025, and FY2017 for Japan's total. Tonnage definitions differ too: GAIN's
  US 6% matches all 2.37 Gt of crushed stone plus sand and gravel, cement feed included, so the
  39 Gt world total may carry about 0.4 Gt of non-aggregate limestone. Here the US row counts
  aggregate only and the remainder falls into rest of world.
- UEPG notes its table is "still based for some smaller countries on best estimates".

## What could not be found

- No source on China's rock mix or its split between natural sand and gravel and crushed
  (machine-made) aggregate could be reached. The China Aggregates Association site
  (www.zgss.org.cn) timed out, and the Ministry of Natural Resources site (www.mnr.gov.cn)
  did not resolve from the machine that compiled this. Web search was not available when the
  table was compiled, so every source came from direct fetches of known primary sites.
- India's rock mix was not found. Spain (ANEFA, MITECO), Poland (PGI) and BGR's own site
  (blocked by a cookie wall; its report was read from the copy MIRO hosts) yielded no rock split
  either, apart from Germany.
- Where to look next: CAA annual reports (中国砂石协会 年度报告, 机制砂石 原料 岩性 构成), MNR's
  中国矿产资源报告 (建筑石料用灰岩 production), provincial 砂石 plans, IGME Panorama Minero
  (áridos by rock), PGI Bilans (kamienie łamane by rock), Russian щебень by rock type, and
  Turkey's AGÜB.
