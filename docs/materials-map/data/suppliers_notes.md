# Suppliers (#497): largest producing companies of each material

`suppliers.csv` has 360 rows covering 42 materials, one row per company per list, in the requested columns. A research script (not committed) merged it from per-material tables.
- **Sources:** every row has a source URL and a verbatim quote under 200 characters, checked by script against text extracted from the downloaded file, except values read off a chart or table image (flagged in `notes`).
- **Source quality:** 210 rows high, 140 medium, 10 low.

## #1 company per material
Shares are of world output on the row's own basis, my calculation unless marked "as stated".
- **Crude steel, 2024:** China Baowu 130.1 Mt, 6.9% of 1,884.6 Mt; top 10 hold 27.6% (worldsteel, World Steel in Figures 2025).
- **Cement capacity, 2025:** CNBM 530 Mt/yr, 11.6% of 4,587 Mt/yr; top 10 hold 41.7% (Global Cement Top 100 2026).
- **Aggregates, 2024 (SEC filers only, not a global ranking):** CRH 293 Mt = 0.8%, Vulcan 0.5%, Martin Marietta 0.4%, Cemex 0.3% of 39.0 Gt (GAIN estimate). Heidelberg Materials, Holcim and Asian producers are missing.
- **Primary aluminium, 2024:** Chalco 7.61 Mt, 10.5% of 72.8 Mt (USGS). #2 Hongqiao's 5.84 Mt is sales, so it has no share.
- **Plastics:** Sinopec had 5.4% of world polymer output in 2021 (Wood Mackenzie via AFP, as stated); its own 2024 synthetic-resin output, 20.1 Mt, is 4.7% of Plastics Europe's 430.9 Mt. PVC: Shintech (Shin-Etsu) 3.64 Mt/yr, 5.5%. PET: Indorama about 6.0 Mt/yr, 17.0% of bottle-grade capacity in 2022.
- **Paper and board:** Nine Dragons 21.5 Mt of sales (fiscal year to June 2025), about 5% of FAO's 423 Mt; share column blank because sales are not production.
- **Copper, 2024:** mine, Freeport 1.91 Mt, 8.3% of 23.0 Mt; refined, Jiangxi Copper 2.29 Mt, 8.3% of 27.6 Mt (USGS).
- **Iron ore, 2024:** Vale 302 Mt of own production, 11.6% of 2,600 Mt (USGS).
- **Other metals:** nickel, Tsingshan 19% of primary nickel (Nornickel estimate, as stated); zinc, Glencore 7.6% of 2024 mine output; cobalt, CMOC 44.9% (2024); lithium, SQM 17% (2025, Benchmark, as stated); gold, Newmont 5.8%; uranium, Kazatomprom 20.7%.
- **Rare earths:** China Northern holds 69.9% of China's 2024 mining quota (a quota, so no share); MP Materials 12.0%.
- **Everything else** (flat and container glass, wood products, synthetic rubber, tyres, chemicals, gases, carbon black and fibre, gypsum board, tiles, bricks, glass fibre, polysilicon, potash, silver, platinum, palladium, niobium, titanium sponge): #1 companies are in the CSV.

## Main sources
- **Industry lists:** worldsteel WSIF 2025, Global Cement Top 100 2026, Global Gypsum Top 50 (2023), Tire Business Global Tire Report 2025 (via ERJ), IISRP synthetic rubber data (via ERJ), Ceramic World Review/MECS, Holzkurier/FEA, C&EN Global Top 50 2025 (via an Adsale reproduction), Silver Institute/Metals Focus, Johnson Matthey PGM 2026, Cobalt Institute/Benchmark, IGF/IISD commodity profiles (S&P, Benchmark), WNA, Bernreuter, CompositesWorld, SMM.
- **Company filings:** SEC 10-K/8-K/20-F, HKEX, cninfo/SZSE, ASX, JSE and annual reports, for aluminium, iron ore, copper, zinc, gold, paper, glass, PVC, PET, gases, carbon black, potash, PGMs, niobium and titanium sponge.
- **World totals:** USGS MCS 2026, worldsteel, Global Cement Directory, FAO (paper, panels), Plastics Europe Fast Facts 2025, WGC (gold), Silver Institute, JM, WNA, Nornickel (nickel), PCBL (carbon black), Kronos (TiO2).

## Definitions that differ (read `basis` before comparing rows)
- **What is counted:** capacity for cement, gypsum board, panels, PVC, PET, polyolefins, synthetic rubber, titanium sponge, polysilicon, carbon black, carbon fibre, flat glass (Xinyi) and TiO2. Revenue in mixed currencies, so no shares, for container glass, tyres, chemicals and gases. Production and sales are mixed within paper, glass fibre, aluminium (Hongqiao) and iron ore (Fortescue and Hancock count shipments).
- **100% basis vs equity share:** copper, iron ore, aluminium, gold and cobalt lists mix the two. JV output can be counted twice: Escondida is in BHP at 100% and Rio Tinto at 30%; PGM refiners include concentrate bought from other miners; synthetic-rubber JV capacity is counted for each partner. worldsteel counts subsidiaries over 50% owned at 100%, stakes of 30-50% pro rata, and drops stakes under 30%.
- **Fiscal years:** `year` is the year the fiscal year ends (BHP, Fortescue, Hancock, Vedanta, NMDC, Nine Dragons, Aurubis, Air Products, Nippon Sanso, Northern Star).
- **Units:** product tonnes vs contained metal for niobium (ferroniobium gross weight vs Nb content), potash (KCl vs K2O), lithium (LCE), rare earths (REO) and gold (gold-equivalent ounces for Kinross and Gold Fields). Iron ore is mostly wet tonnes. Short tons and pounds were converted to tonnes, each flagged.
- **`share_of_world_pct`:** filled only when the company value and the world total share basis and unit. Where the source itself gives shares (nickel, lithium, S&P's attributable cobalt, Kronos's TiO2 capacity view, plastics 2021), the value or share is the source's.
- **Third-party world totals:** nickel (Nornickel), cobalt (Benchmark), carbon black (PCBL), carbon fibre (my sum of a consultant's chart), PVC (a 2020 GlobalData forecast for 2024). The cement world total probably understates Chinese capacity, which inflates the Chinese firms' shares.
- **Ranks** run within a material and basis. Lists built from company filings rank only the companies sourced; unlisted Chinese firms are the usual omission.
- **`hq_country` and `state_owned`** are mostly my classification from general knowledge, flagged in each row's notes.

## Gaps
- **Plastics:** no company tonnages for polyethylene or polypropylene alone (GlobalData, ICIS and S&P are paywalled; offshore-technology returned 403). The polyolefins list is a low-quality community ranking (ppPLUS, 2026). No 2024 PVC capacities for Formosa, INEOS or Orbia.
- **Aluminium and iron ore:** Shandong Xinfa, East Hope and SPIC publish no aluminium output and may rank 3-6. Iron ore is missing Metalloinvest, LKAB and the Chinese state miners (ArcelorMittal's 42.4 Mt was added from its 20-F).
- **Paper and glass:** paper is missing APP, Oji and Nippon Paper. Flat glass is missing AGC, Saint-Gobain, Taiwan Glass and Sisecam, with no usable world total. Container glass is revenue only, with no world total and no Chinese makers.
- **Metals:** refined copper outside China is missing; no nickel tonnages for Tsingshan or Delong; zinc is missing Lundin and South32; no refined-cobalt ranking; the lithium list is for 2025, not 2024.
- **Chemicals and wood:** carbon black is missing Cabot and Tokai Carbon; no world market size for industrial gases. Lumber is 2023 and panels exclude plywood; tiles cover the top 5 only and bricks one company.
- **Aggregates** (the largest material by tonnage): only CRH, Vulcan and Martin Marietta (SEC 10-Ks) and Cemex (20-F). Heidelberg Materials and Holcim tonnages could not be fetched once the search budget ran out. US filers' tons are assumed to be short tons and converted.
- **Not covered:** ready-mixed concrete, ammonia and urea, soda ash, chlor-alkali, methanol, ethylene, polyester fibre, manganese, chromium, silicon metal, magnesium, tin, lead and molybdenum.
- **Search:** the session's web-search budget ran out near the end, so these gaps were not searched again.
- **Steel year:** worldsteel's site now shows a 2025 company ranking ("Top Producers 2025/2024"); 2024 was used to match the request and the other materials. Its live table is served from extranet.worldsteel.org, whose robots.txt disallows crawling, so the 2024 list was taken from the WSIF 2025 PDF.

## Numbers to treat with care
- **Global Cement table** prints "Taiwan Cement" twice; rank 6 (110 Mt/yr) is probably mislabelled.
- **Paper and flat glass:** Smurfit Westrock's 19.9 is in "tons" its 10-K does not define; Lee & Man's 7.14 Mt was read from a chart; Kibing's 5.44 Mt assumes 50 kg per weight box.
- **Plastics:** all polyolefin values, and Yisheng's 5.9 Mt of PET capacity (from a Chinese aggregator).
- **C&EN ranks 4-15** were read from a low-resolution image of the table.
- **Cobalt:** the Cobalt Institute report gives CMOC's share as both 31% and 41%; 44.9% is CMOC's 114 kt over 254 kt.
- **Rare earths:** the quota split comes from broker notes.
- **Conversions:** Freeport's copper is converted from pounds; Aurubis is my sum of two segments; the carbon black world totals are read from a chart in PCBL's report.
