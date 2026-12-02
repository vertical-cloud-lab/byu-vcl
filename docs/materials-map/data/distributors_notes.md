# Distributors thread (byu-vcl#497): notes, 2 Dec 2026

**Files.** `distributors.csv` has 116 company rows in 9 segments: 1 North American service centers (16), 2 European and rest-of-world stockholders (12), 3 Asian steel trading houses (10), 4 commodity traders (6), 5 chemical distributors (24), 6 plastics distributors (20), 7 building materials (8), 8 industrial/MRO supply (9) and 9 lab and research materials (11). 97 rows have revenue and 42 have a volume. `distribution_channels.csv` has 17 rows: 11 channel shares or market sizes and 6 US Census rows.

**Checks.** Every row has a source URL and a verbatim quote under 200 characters. A script found all of them in the saved source text (whitespace-normalised, with `[...]` marking elisions) except one: Goodfellow's filed group accounts are a scanned image, so I typed that quote from the page. Every revenue and volume number also appears in its quote or notes, and the USD conversions were recomputed. Cargill Metals was dropped because cargill.com returns HTTP 403, so there is no quote.

## How to read the columns
- `revenue` is in the unit given in `revenue_currency`. Most rows use "<currency> million". The older segment 3 and 4 rows keep the source's unit: KRW billion, CNY 100 million (亿元), JPY 100 million (億円) or JPY billion, and USD billion.
- `revenue_usd_billion` uses the IRS yearly average rates (units per USD) for the calendar year that holds most of the fiscal year:
  - 2025: EUR 0.886, GBP 0.759, CAD 1.398, CHF 0.831, JPY 149.632, SEK 9.813, NOK 10.392, NZD 1.719.
  - 2024: CNY 7.189, KRW 1,364.153, JPY 151.353.
  - Years ending mid-2026 (Vulcan, Steel & Tube, Stena Stål, Worthington, MSC) use 2025 rates because 2026 isn't published.
- `rank` is within the segment by USD revenue, with exceptions:
  - Segment 5 uses the ICIS Top 100 Chemical Distributors 2026 rank (2025 sales), so Nagase, Helm and Omya sit out of USD order.
  - Rows without revenue have no rank. Segments 1 and 6 mix years (MCN 2024, Nexeo FY2018, Formerra 2021).
- `volume` is tonnage as published, and the units differ:
  - US filers report undefined "tons", by convention short tons (Worthington's include toll processing). Russel reports "imperial tons"; Europe and Asia report metric tonnes.
  - Trading houses' "handled" volume (经营货量) includes ore and coal and can double count. In segments 8 and 9 the column holds product counts.

## Definitional differences
- **Revenue and gross profit.** Distributors keep only part of their revenue as gross profit: Brenntag EUR 3,831.7m on sales of EUR 15,171.5m; IMCD EUR 1,194m on EUR 4,779m. Commodity-trader turnover (Vitol, Trafigura, Glencore Marketing, the Chinese state-owned supply-chain groups) is gross pass-through at thin margins. It double counts along the chain, so don't add it to distributor revenue.
- **Segments, not groups** (see `revenue_currency`): thyssenkrupp Materials Services, Salzgitter Trading, Aperam S&S, Tibnor (SSAB), Kloeckner Americas, GPC Industrial (Motion), Thermo Fisher's research and safety channel, Merck Science & Lab Solutions, Inabata Plastics and DKSH Performance Materials. Misumi is the whole group; its VONA distribution arm is in the notes.
- **Not pure distributors:**
  - Retailers: Home Depot, Lowe's, Kingfisher.
  - Processors: Worthington Steel, Gonvarri.
  - Manufacturers that also distribute: Merck, Misumi, SIMONA, American Elements.
  - Mixed groups: Nagase, Helm, Vinmar, Biesterfeld, Wuchan and Xiamen C&D.
- **Overlaps (count once):**
  - Kloeckner Americas is inside the Klöckner group, and thyssenkrupp Materials NA is inside Materials Services (segments 1 and 2).
  - Biesterfeld appears in segments 5 and 6. Tricon's plastics unit is inside Tricon (segment 5).
  - Entec and Muehlstein are part of Ravago. Home Depot includes SRS and GMS.
  - Olympic Steel merged into Ryerson in Feb 2026; its row is 2024 and Ryerson's is 2025, so they don't double count.
- **Old figures:** Nexeo FY2018, Avient Distribution 2021 (the Formerra name is not in any fetched document), M. Holland 2014, and the Asian trading houses and MCN private service centers 2024.

## Channel shares (`distribution_channels.csv`)
- **Steel, US:** 22.7% of mill net shipments went to service centers and distributors in 2023 (AISI via USGS). MSCI's 2017 estimate is ">30%" of carbon and ">50%" of specialty steel. Imports bypass the mill data, so the share of US steel use is likely higher.
- **Steel, EU:** 53.4% (62 of 116 Mt, EUROMETAL, 2023). EUROMETAL's 2025 headline claim is 60%.
- **Steel, Japan:** dealers took 31.7% of JISF ordinary-steel domestic orders in 2025 (19.4% including exports; specialty steel 8.0%).
- **Aluminium, US:** 16.8% of wrought producers' shipments (USITC, 2015).
- **Chemicals:** 10-12% of all chemical sales and about 17% of specialty chemicals (BCG, about 2017, low quality). Fecc gives Europe 22 Mt and EUR 28bn, but no share.
- **Resin, US and Canada:** 17-19% of PE and PP went through distributors plus resellers in 2015 (ACC via Plastics News); distributors alone took 6.5-10.4%.
- **Census.** US Census AIES 2024, merchant wholesalers excluding manufacturers' sales branches. The share is blank and the $ value is in `notes`:
  - 4235: $213.9bn (of which 42351 metal service centers $199.1bn)
  - 4246: $146.9bn (of which 42461 plastics materials $35.1bn)
  - 4233: $239.7bn (CV 7.9%)
  - 42384: $83.2bn
- `share_via_distributors_pct` holds text for bounds and ranges (">30", ">50", "10-12", "17-19"). Parse with care.

## Main sources
- **Company documents:** SEC 10-Ks (Thermo Fisher, Avantor, Nexeo, Avient), annual reports and results releases, Companies House (Goodfellow), and the Japanese and Chinese disclosure portals.
- **Rankings:** ICIS Top 100 Chemical Distributors 2026, Metal Center News Top 50 (Sept 2025) for private US service centers, and Industrial Distribution Big 50 (2025) as a cross-check.
- **Wayback copies:** MSCI, BCG, Plastics News and USITC block scripts, so they were fetched from the Wayback Machine.

## Gaps
- **No revenue:** McMaster-Carr (aggregator estimates run from $0.5bn to $17bn with no method, so none is used), Samuel, Ravago (8.8 Mt only), Piedmont, Laird, Curbell, Professional Plastics, Entec, Muehlstein, American Elements, ESPI, Kurt J. Lesker, MSE, SAM and Strem.
- **Partial or missing data:**
  - Goodfellow uses the group accounts (£35.2m, including 2025 acquisitions); the UK company alone is £19.5m.
  - thyssenkrupp FY2025/26 is published 8 Dec 2026.
  - Plastics News rankings returned HTTP 403, and the MCN 2026 ranking was unreachable.
  - No recent global steel or chemical distribution share was found. The web-search quota ran out near the end of the session.
