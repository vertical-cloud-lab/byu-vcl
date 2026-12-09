# Round 6c's used-equipment market (issue 424's survey, refreshed 2026-12-05)

This is round 6's survey (`out/twin6/market/`, 2026-11-27: 1,220 listings) refreshed on 2026-12-05 for Sterling's
decision 1 on PR 427: "look at many sites and refresh issue 424's listings". Round 6c's twin reads `summary.csv` here
(`twin.round6c.load_market6c`). Round 6 and 6b still read `out/twin6/market/`. Everything downstream is simulated.

| File | What |
|---|---|
| `listings.csv` | 1,922 listings. Round 6's 1,220 (215 of them seen again on 2026-12-05, with the refresh's date, price and condition) and 702 new. |
| `new.csv`, `sources.csv` | Round 6's station rows (new price and lead) and sources, unchanged. |
| `refresh_2026-12-05.csv.xz` | The refresh as collected: 934 rows, before the fold. |
| `sources_refresh.csv` | The 79 sites the refresh tried, how far it got on each, and what it found. |
| `summary.csv`, `summary.json` | `twin.market6.build` on the folded listings: each station's used price, lead, refurbishment and condition shares. |
| `fold.py` | Folds a refresh into round 6's listings (`python -I out/twin6/market6c/fold.py <(xz -dc refresh_2026-12-05.csv.xz) sources_refresh.csv` repeats this one byte for byte). |
| `decisions.py`, `decisions.md`, `decisions.json` | What round 6c's trade-off rule buys used on this market, item by item, against round 6's market. |
| `params.md` | The sourced numbers behind collecting a unit ourselves (truck, fuel, per diem, riggers). |

## How the refresh was done

Six parallel searches on 2026-12-05 (21:35-22:18 UTC), one per group of stations, reading search and item pages and
keeping one row per listing in the survey's raw fields. A listing already in the survey (the same URL) is the same
listing seen again. Prices are as listed (asking, a current bid, or on request); a current bid is a floor, and round
6's rules for which prices count are unchanged (`twin/market6.py`).

* **Read well** (results and item pages): LabX (267 listings, which also reached EquipNet, Federal Equipment, ALT,
  EquipX, E. McGrath and UniGreenScheme inventory), CAE Online (76), HGR (30), Moov (18), HiBid (12), GMI, Conquer,
  Gentech, ECSECO, Hegewald & Peschke, LECO's own refurbished stock, Frank Bacon, Sigma, the UCSD and USU surplus
  stores, and a dozen more with nothing to add.
* **Read in part:** Surplus Record (246 listings from its first pages, then a reCAPTCHA check on most requests),
  Machineseeker (149), eBay (24, from search snippets only), used.forsale, UniGreenScheme, EquipNet directly, Public
  Surplus, Surplex, Troostwijk and BidSpotter.
* **Blocked** (HTTP 403, a challenge page or rate limiting), so not searched: Machinio, Federal Equipment directly,
  GovDeals, GSA Auctions, AllSurplus, Kitmondo, Exapro, DOTmed, Used-Line, Copia, equipt, Bimedis, Surplus Solutions,
  Marshall Scientific (HTTP 429), Utah's state surplus and about ten smaller dealers. GovPlanet and IronPlanet weren't
  tried. A listing from a blocked site came from a search engine's snippet.

Sellers of the new listings: dealers (about 590 of 917 rows seen on 2026-12-05), brokers (109), refurbishers (65),
university surplus (27) and auctions (21).

## What changed

* **Four stations have a used market now**: the Carvera (9 listings), the Instron environmental chamber (13), the EDS
  detector (12) and the nanoindenter (5). The ICP-MS autosampler and the VHX's LIBS head have their first priced
  listings.
* **More listings and more of them in North America** almost everywhere: the machining cell 105 → 217, the EDM 117 →
  161, the furnaces 65 → 119, the floor and robot units' arms 35 → 83, the Zwick 32 → 91, the SEM 18 → 51.
* **Prices moved by station.** The lathe's used price fell from 94 % of new to 52 % (102 listings, many Haas ST-10s at
  $30-75k), the VHX microscope's from 38 % to 20 %, the MiR250's from 55 % to 33 %. The balance rose from 44-50 % to
  64-67 %.
* **The Zwick is bought new now.** The refresh found four priced like-for-like Zwick listings in North America
  (refurbished, three with a warranty, $27.5-37.5k). Round 6's rule prices a station on those when there are at least
  four, so its used price went from $12,950 (any priced listing in North America, mostly other makes' small frames) to
  $33,000, or 96 % of new.
* **Notable listings:** eight Agilent 7850 ICP-MS (five priced, $75-100k against $260k new for the station), eleven
  Haas ST-10 lathes, eleven UR10e arms ($22-34k), 26 FANUC ROBOCUT wire EDMs ($8-103k), fifteen Rigaku MiniFlex and
  fifteen benchtop SEMs, mostly on request.

## What round 6c's rule buys (decisions.md)

15 of the automated lab's 31 items are bought used, against 12 on round 6's market. Four join (the environmental
chamber, the Carvera, the nanoindenter and the EDS detector) and one leaves (the Zwick). Every decision is by freight:
collecting a unit ourselves never scores better, because the drive and the labour cost more than freight and save no
time against a week's freight within North America.
