# Round 6d's pilot: round 6c with the consumables never run out

Made by `python out/twin6/checks/r6c/pilot.py table` from `pilot.jsonl` (`pilot.py run`), on twin tree `895a2d7`. Two seeds of the heuristic (aluminium) and the funnel (copper), both labs, HPC scale 1. `main` is the grid as it now runs: every round 6c switch on, round 6d's `consum` included (argon, the plates, the crucibles, the hBN nozzles and the BN spray stocked as metal is), generous stock, five years, read at 2, 3 and 5 years. The two-year runs are against its two-year readout. Round 6c's own pilot (before `consum`) is in [`pilot_6c/`](pilot_6c/pilot.md). Everything is simulated.

## 1. What waited: metal and the consumables

Charge-days waited (each charge or screen's wait, summed; several can wait at once) for a metal item and for a consumable, to each readout of `main`; the items short in five years; and the consumables' waits with round 5's reorder rule for them instead (`no-consum`, two years, the same draws).

| Lab | Seed | Campaign | Metal: charge-days at 2 / 3 / 5 y | Consumables: charge-days at 2 / 3 / 5 y | Items short in 5 y | `no-consum`: consumables' charge-days at 2 y (items short) |
|---|---|---|---|---|---|---|
| automated | 0 | Al | 0 / 0 / 0 | 0 / 0 / 0 | none | 8,084 (argon, cc_plate, crucible_coated) |
| automated | 0 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | none | 2,281 (argon, bn_nozzle, bn_spray, cc_plate, crucible_coated) |
| automated | 1 | Al | 0 / 0 / 0 | 0 / 0 / 0 | none | 11,906 (argon, cc_plate, crucible_coated) |
| automated | 1 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | none | 2,824 (argon, bn_nozzle, cc_plate, crucible_coated) |
| conventional | 0 | Al | 0 / 0 / 0 | 0 / 0 / 0 | none | 934 (argon, cc_plate, crucible_coated) |
| conventional | 0 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | none | 64 (argon, crucible_coated) |
| conventional | 1 | Al | 0 / 0 / 0 | 0 / 0 / 0 | none | 633 (argon, crucible_coated) |
| conventional | 1 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | none | 664 (argon, bn_nozzle, cc_plate, crucible_coated) |

## 2. What the stock costs: metal and the consumables

Bought by two years and on the shelf at two years, never waiting (`on2y`, the five-year run's first two years) against round 5's reorder rule with the same draws (`no-stock` for metal, `no-consum` for the consumables, each with the other kind still never waiting); and bought by five years and on the shelf at five (`main`). 'Extra' is the difference in what was bought by two years.

| Lab | Seed | Campaign | Metal: bought / left at 2 y | Reorder rule: bought / left | Extra | Consumables: bought / left at 2 y | Reorder rule: bought / left | Extra | 5 y: metal bought / left | 5 y: consumables bought / left |
|---|---|---|---|---|---|---|---|---|---|---|
| automated | 0 | Al | $372k / $247k | $144k / $13k | $228k | $644k / $315k | $454k / $39k | $191k | $545k / $224k | $1,175k / $373k |
| automated | 0 | Cu | $694k / $379k | $286k / $14k | $408k | $2,206k / $1,179k | $1,326k / $122k | $881k | $1,489k / $422k | $4,719k / $1,191k |
| automated | 1 | Al | $360k / $256k | $163k / $11k | $198k | $631k / $352k | $475k / $99k | $156k | $461k / $291k | $1,058k / $286k |
| automated | 1 | Cu | $867k / $371k | $300k / $17k | $566k | $2,366k / $1,210k | $1,031k / $213k | $1,335k | $1,593k / $357k | $4,892k / $1,146k |
| conventional | 0 | Al | $69k / $46k | $29k / $5k | $40k | $79k / $31k | $49k / $4k | $30k | $105k / $41k | $146k / $34k |
| conventional | 0 | Cu | $48k / $28k | $21k / $2k | $27k | $232k / $136k | $100k / $24k | $132k | $88k / $32k | $357k / $150k |
| conventional | 1 | Al | $71k / $47k | $24k / $5k | $47k | $76k / $26k | $49k / $4k | $27k | $108k / $48k | $138k / $28k |
| conventional | 1 | Cu | $54k / $30k | $24k / $2k | $30k | $229k / $146k | $92k / $14k | $137k | $85k / $26k | $367k / $130k |

## 3. Each consumable over five years (`main`)

The rule (the planning rate a day, the lead's 99th percentile drawn whole and the reorder point, at t = 0), the opening stock (everything ordered at t = 0 and on the shelf then; for the crucibles, the pool in rotation included), what five years used, the orders (the opening ones included) and their money, what is on the shelf at the end, and the lowest stock at any week's end. Every row also carries the stock at each week's end and every order (`pilot_rows.jsonl.xz`, `r6.r6c.consumables`).

| Lab | Seed | Campaign | Item | Rate a day / lead99, d / reorder point | Opening stock (units, $) | Used in 5 y | Orders | Bought in 5 y (opening stock included) | On the shelf at 5 y (units, $) | Lowest week |
|---|---|---|---|---|---|---|---|---|---|---|
| automated | 0 | Al | argon (cylinders) | 6.57 / 43 / 282 | 476 ($43k) | 2,885.4 | 15 | $313k | 359 ($37k) | 222.6 |
| automated | 0 | Al | plates | 3.26 / 228 / 744 | 838 ($293k) | 1,220.2 | 13 | $722k | 797 ($299k) | 634.3 |
| automated | 0 | Al | crucibles | 1.7 / 96 / 163 | 211 ($42k) | 508.4 | 11 | $140k | 164 ($36k) | 147.7 |
| automated | 0 | Cu | argon (cylinders) | 2.21 / 43 / 95 | 159 ($14k) | 1,132.3 | 18 | $126k | 95 ($10k) | 62.1 |
| automated | 0 | Cu | hBN nozzles | 10.7 / 198 / 2,127 | 2,447 ($294k) | 6,325.0 | 20 | $1,098k | 1,935 ($269k) | 1,583.0 |
| automated | 0 | Cu | BN spray (cans) | 0.1 / 46 / 5 | 7 ($0k) | 21.1 | 16 | $2k | 2 ($0k) | 1.1 |
| automated | 0 | Cu | plates | 10.7 / 228 / 2,448 | 2,767 ($969k) | 6,325.0 | 20 | $3,209k | 2,255 ($846k) | 1,787.4 |
| automated | 0 | Cu | crucibles | 2.78 / 96 / 266 | 349 ($70k) | 1,054.2 | 14 | $283k | 299 ($66k) | 198.5 |
| automated | 1 | Al | argon (cylinders) | 6.57 / 43 / 282 | 476 ($43k) | 1,177.3 | 6 | $139k | 289 ($30k) | 277.4 |
| automated | 1 | Al | plates | 3.26 / 228 / 744 | 838 ($293k) | 1,462.4 | 15 | $768k | 662 ($224k) | 627.5 |
| automated | 1 | Al | crucibles | 1.7 / 96 / 163 | 211 ($42k) | 609.3 | 13 | $152k | 165 ($31k) | 135.0 |
| automated | 1 | Cu | argon (cylinders) | 2.21 / 43 / 95 | 159 ($14k) | 1,232.9 | 19 | $132k | 127 ($13k) | 70.4 |
| automated | 1 | Cu | hBN nozzles | 10.7 / 198 / 2,127 | 2,447 ($294k) | 6,887.0 | 22 | $1,182k | 2,027 ($282k) | 1,437.0 |
| automated | 1 | Cu | BN spray (cans) | 0.1 / 46 / 5 | 7 ($0k) | 23.0 | 17 | $2k | 2 ($0k) | 1.1 |
| automated | 1 | Cu | plates | 10.7 / 228 / 2,448 | 2,767 ($969k) | 6,887.0 | 22 | $3,295k | 2,347 ($796k) | 1,770.4 |
| automated | 1 | Cu | crucibles | 2.78 / 96 / 266 | 349 ($70k) | 1,147.8 | 15 | $280k | 290 ($55k) | 211.3 |
| conventional | 0 | Al | argon (cylinders) | 0.35 / 43 / 15 | 23 ($2k) | 74.6 | 18 | $7k | 6 ($1k) | 3.8 |
| conventional | 0 | Al | plates | 0.343 / 228 / 78 | 85 ($30k) | 241.2 | 23 | $115k | 81 ($30k) | 60.7 |
| conventional | 0 | Al | crucibles | 0.143 / 96 / 14 | 16 ($3k) | 100.5 | 24 | $24k | 14 ($3k) | 10.6 |
| conventional | 0 | Cu | argon (cylinders) | 0.35 / 43 / 15 | 24 ($2k) | 70.7 | 10 | $8k | 16 ($2k) | 8.4 |
| conventional | 0 | Cu | hBN nozzles | 1.23 / 198 / 244 | 279 ($34k) | 395.0 | 11 | $82k | 224 ($31k) | 214.4 |
| conventional | 0 | Cu | BN spray (cans) | 0.07 / 46 / 3 | 4 ($0k) | 1.3 | 1 | $0k | 4 ($0k) | 4.0 |
| conventional | 0 | Cu | plates | 1.23 / 228 / 281 | 316 ($111k) | 395.0 | 11 | $248k | 299 ($112k) | 238.2 |
| conventional | 0 | Cu | crucibles | 0.205 / 96 / 20 | 25 ($5k) | 65.8 | 12 | $18k | 23 ($5k) | 16.5 |
| conventional | 1 | Al | argon (cylinders) | 0.35 / 43 / 15 | 23 ($2k) | 73.1 | 18 | $7k | 7 ($1k) | 2.9 |
| conventional | 1 | Al | plates | 0.343 / 228 / 78 | 85 ($30k) | 236.4 | 23 | $109k | 72 ($24k) | 62.3 |
| conventional | 1 | Al | crucibles | 0.143 / 96 / 14 | 16 ($3k) | 98.5 | 24 | $22k | 15 ($3k) | 8.1 |
| conventional | 1 | Cu | argon (cylinders) | 0.35 / 43 / 15 | 24 ($2k) | 75.5 | 10 | $8k | 10 ($1k) | 8.4 |
| conventional | 1 | Cu | hBN nozzles | 1.23 / 198 / 244 | 279 ($34k) | 422.0 | 12 | $88k | 235 ($33k) | 225.4 |
| conventional | 1 | Cu | BN spray (cans) | 0.07 / 46 / 3 | 4 ($0k) | 1.4 | 1 | $0k | 4 ($0k) | 3.9 |
| conventional | 1 | Cu | plates | 1.23 / 228 / 281 | 316 ($111k) | 422.0 | 12 | $253k | 272 ($92k) | 247.2 |
| conventional | 1 | Cu | crucibles | 0.205 / 96 / 20 | 25 ($5k) | 70.3 | 13 | $18k | 18 ($3k) | 18.0 |

## 4. The five-year runs, read at 2, 3 and 5 years

Best new alloy (utility) and new alloys tested by each readout; the decade question's first day within 5, 2 and 1 % of the oracle's best (none: not within five years); the lab's money at five years.

| Lab | Seed | Campaign | Best new at 2 / 3 / 5 y | New alloys at 2 / 3 / 5 y | Day within 5 / 2 / 1 % | Lab's money at 5 y |
|---|---|---|---|---|---|---|
| automated | 0 | Al | 0.653 / 0.653 / 0.657 | 495 / 761 / 1218 | - / - / - | $7,105k |
| automated | 0 | Cu | 0.716 / 0.716 / 0.736 | 288 / 563 / 1129 | 1,167 / - / - | $7,105k |
| automated | 1 | Al | 0.673 / 0.673 / 0.717 | 186 / 273 / 470 | - / - / - | $7,191k |
| automated | 1 | Cu | 0.740 / 0.740 / 0.747 | 327 / 607 / 1179 | 397 / 1,284 / - | $7,191k |
| conventional | 0 | Al | 0.621 / 0.642 / 0.642 | 109 / 167 / 275 | - / - / - | $650k |
| conventional | 0 | Cu | 0.698 / 0.698 / 0.712 | 5 / 8 / 17 | - / - / - | $650k |
| conventional | 1 | Al | 0.673 / 0.673 / 0.673 | 120 / 187 / 295 | - / - / - | $653k |
| conventional | 1 | Cu | 0.551 / 0.622 / 0.622 | 5 / 10 / 17 | - / - / - | $653k |

## 5. A two-year run is the five-year run's first two years

`on2y` (two years) against `main`'s two-year readout: best new alloy, new alloys tested, the money by campaign and category, and (round 6d) each consumable's use, money bought, stock, its value and its waits, and metal's and the consumables' money. They should be equal.

| Lab | Seed | Results and money | Consumables and stock money |
|---|---|---|---|
| automated | 0 | yes | yes (11 checks) |
| automated | 1 | yes | yes (11 checks) |
| conventional | 0 | yes | yes (11 checks) |
| conventional | 1 | yes | yes (11 checks) |

## 6. Each switch off alone, and the plates bought early (two years, the same draws)

Best new alloy and new alloys tested at two years, against `on2y`, and whether the run did exactly what `on2y` did (results, money by category, stock money and waits). `pre60` should: with `consum` on, the plates' and nozzles' opening stock is on the shelf at t = 0 anyway.

| Lab | Seed | Run | Al best / tested | Cu best / tested | Same as `on2y` | CPU s |
|---|---|---|---|---|---|---|
| automated | 0 | on2y | 0.653 / 495 | 0.716 / 288 | - | 100 |
| automated | 0 | no-used | 0.631 / 403 | 0.724 / 287 | no | 112 |
| automated | 0 | no-hetero | 0.645 / 381 | 0.740 / 284 | no | 102 |
| automated | 0 | no-stock | 0.626 / 534 | 0.743 / 272 | no | 100 |
| automated | 0 | no-consum | 0.669 / 485 | 0.723 / 268 | no | 104 |
| automated | 0 | pre60 | 0.653 / 495 | 0.716 / 288 | yes | 100 |
| automated | 0 | r6b | 0.680 / 439 | 0.722 / 235 | - | 92 |
| automated | 1 | on2y | 0.673 / 186 | 0.740 / 327 | - | 102 |
| automated | 1 | no-used | 0.637 / 625 | 0.757 / 329 | no | 119 |
| automated | 1 | no-hetero | 0.711 / 602 | 0.757 / 337 | no | 146 |
| automated | 1 | no-stock | 0.672 / 639 | 0.743 / 304 | no | 189 |
| automated | 1 | no-consum | 0.687 / 685 | 0.729 / 268 | no | 126 |
| automated | 1 | pre60 | 0.673 / 186 | 0.740 / 327 | yes | 130 |
| automated | 1 | r6b | 0.649 / 600 | 0.731 / 276 | - | 111 |
| conventional | 0 | on2y | 0.621 / 109 | 0.698 / 5 | - | 50 |
| conventional | 0 | no-hetero | 0.564 / 97 | 0.698 / 8 | no | 40 |
| conventional | 0 | no-stock | 0.606 / 92 | 0.453 / 6 | no | 33 |
| conventional | 0 | no-consum | 0.619 / 95 | 0.698 / 6 | no | 36 |
| conventional | 0 | pre60 | 0.621 / 109 | 0.698 / 5 | yes | 38 |
| conventional | 0 | r6b | 0.564 / 73 | 0.700 / 7 | - | 33 |
| conventional | 1 | on2y | 0.673 / 120 | 0.551 / 5 | - | 33 |
| conventional | 1 | no-hetero | 0.645 / 57 | 0.551 / 6 | no | 31 |
| conventional | 1 | no-stock | 0.648 / 107 | 0.551 / 6 | no | 28 |
| conventional | 1 | no-consum | 0.630 / 109 | 0.552 / 6 | no | 31 |
| conventional | 1 | pre60 | 0.673 / 120 | 0.551 / 5 | yes | 33 |
| conventional | 1 | r6b | 0.622 / 98 | 0.551 / 5 | - | 26 |

## 7. The crucibles in rotation

With `consum` on, each family's pool is part of the opening stock, on the shelf at t = 0; with it off it arrives after its order's lead (BYU's purchase order and a 21-day median). Runs that waited for a crucible and the hours they waited, two years.

| Lab | Seed | Family | `on2y`: pool in on day / runs waited / hours | `no-consum`: pool in on day / runs waited / hours |
|---|---|---|---|---|
| automated | 0 | Al | 0.0 / 0 / 0 | 42.9 / 0 / 0 |
| automated | 0 | Cu | 0.0 / 0 / 0 | 22.5 / 0 / 0 |
| automated | 1 | Al | 0.0 / 0 / 0 | 31.8 / 0 / 0 |
| automated | 1 | Cu | 0.0 / 0 / 0 | 50.4 / 0 / 0 |
| conventional | 0 | Al | 0.0 / 0 / 0 | 42.9 / 0 / 0 |
| conventional | 0 | Cu | 0.0 / 0 / 0 | 22.5 / 0 / 0 |
| conventional | 1 | Al | 0.0 / 0 / 0 | 31.8 / 0 / 0 |
| conventional | 1 | Cu | 0.0 / 0 / 0 | 50.4 / 0 / 0 |

## 8. What the automated lab bought used (round 6c's trade-off)

* seed 0: bought used carvera, chamber, couplings, edm, eds, furnaces, glovebox, hardness, instron, mastersizer, nanoindenter, polish, sem, xrd, xrf; collected ourselves none; duds sem; saved $1,124k in all
* seed 1: bought used carvera, chamber, couplings, edm, eds, furnaces, glovebox, hardness, instron, mastersizer, nanoindenter, polish, sem, xrd, xrf; collected ourselves none; duds xrd; saved $1,020k in all

## 9. Heteroscedastic noise

* automated, seed 0: readings given the absolute floor {"flaime_al": 27846, "onr_cu": 13667}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 23004, "sessions": 753, "runs": 5197, "gas_lots": 0}, "onr_cu": {"parts": 8298, "sessions": 1050, "runs": 5078, "gas_lots": 0}}
* automated, seed 1: readings given the absolute floor {"flaime_al": 9073, "onr_cu": 14947}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 6849, "sessions": 722, "runs": 2191, "gas_lots": 0}, "onr_cu": {"parts": 9056, "sessions": 1102, "runs": 5520, "gas_lots": 0}}
* conventional, seed 0: readings given the absolute floor {"flaime_al": 5565, "onr_cu": 357}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 4590, "sessions": 717, "runs": 1048, "gas_lots": 0}, "onr_cu": {"parts": 192, "sessions": 229, "runs": 312, "gas_lots": 0}}
* conventional, seed 1: readings given the absolute floor {"flaime_al": 5590, "onr_cu": 360}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 4599, "sessions": 722, "runs": 1042, "gas_lots": 0}, "onr_cu": {"parts": 191, "sessions": 228, "runs": 319, "gas_lots": 0}}

## 10. CPU

The pilot's own CPU seconds. Some of its runs shared this 4-vCPU runner (two cores, two threads each) with a third process (round 6d's identity check while the automated lab's five-year runs went, then the diagnosis in `../r6d/al_fails.md` during seed 1's two-year runs), which puts two runs on one core and raises their CPU seconds. [`../r6d/retime.md`](../r6d/retime.md) times the two-year runs again with nothing else running; its factors are the ones `pilot_summary.json` keeps.

* automated: two years with round 6d 101 CPU s, without `consum` 115, round 6b 102 (ratio to round 6b 1.00); five years 552 (5.45 times two years)
* conventional: two years with round 6d 41 CPU s, without `consum` 34, round 6b 30 (ratio to round 6b 1.39); five years 93 (2.25 times two years)
* timed again alone (`../r6d/retime.md`): round 6d's two-year runs took automated 1.01 times round 6b's CPU and 0.90 times the same runs without `consum`; conventional 1.24 times round 6b's CPU and 1.05 times the same runs without `consum`

## In one line

* `pre60` did exactly what `on2y` did in 4 of 4 lab-seed pairs: with the consumables' opening stock on the shelf at t = 0, buying plates and nozzles 60 days earlier changes nothing.
* automated Al (medians of the seeds): never waiting for metal bought $213k more by two years than round 5's rule ($240k more of it on the shelf); for the consumables $173k more ($265k more on the shelf); consumables bought in five years $1,117k, $329k of it still on the shelf at the end
* automated Cu (medians of the seeds): never waiting for metal bought $487k more by two years than round 5's rule ($360k more of it on the shelf); for the consumables $1,108k more ($1,027k more on the shelf); consumables bought in five years $4,805k, $1,169k of it still on the shelf at the end
* conventional Al (medians of the seeds): never waiting for metal bought $43k more by two years than round 5's rule ($42k more of it on the shelf); for the consumables $29k more ($24k more on the shelf); consumables bought in five years $142k, $31k of it still on the shelf at the end
* conventional Cu (medians of the seeds): never waiting for metal bought $29k more by two years than round 5's rule ($27k more of it on the shelf); for the consumables $134k more ($122k more on the shelf); consumables bought in five years $362k, $140k of it still on the shelf at the end

## 11. Seed 1's aluminium in the automated lab

With every switch on, seed 1's aluminium tested 186 new alloys in two years (round 6c's same seed: 685; with `consum` on and any one other switch off: 602-639). From about day 150 most of its atomizer runs failed as cold melts: the heuristic chose zirconium-bearing alloys and set the melt by the open database's liquidus, which is below theirs, so its lots seldom reached the 30 g a print takes. 
