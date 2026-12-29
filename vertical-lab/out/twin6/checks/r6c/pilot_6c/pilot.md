# Round 6c's pilot

Made by `python out/twin6/checks/r6c/pilot.py table` from `pilot.jsonl` (`pilot.py run`). Two seeds of the heuristic (aluminium) and the funnel (copper), both labs, HPC scale 1. `main` is round 6c as the grid runs it (every switch on, generous metal stock, five years), read at 2, 3 and 5 years; the two-year runs are against its two-year readout. Everything is simulated.

## 1. Metal waited for

Charge-days waited (each charge or screen's wait, summed: several can wait at once) for a metal item, to each readout (`main`); for anything else, to two years (`on2y`, the same run's first two years) and to five (`main`); and for anything at all in round 6b's two-year run (`r6b`, the reorder rule, its own draws).

| Lab | Seed | Campaign | Metal: charge-days at 2 / 3 / 5 y | Other: charge-days at 2 / 5 y (stockouts at 5 y) | Items short | r6b: charge-days (stockouts) |
|---|---|---|---|---|---|---|
| automated | 0 | Al | 0 / 0 / 0 | 8,084 / 15,223 (1198) | argon, cc_plate, crucible_coated | 6,697 (807) |
| automated | 0 | Cu | 0 / 0 / 0 | 2,281 / 5,542 (422) | argon, bn_nozzle, bn_spray, cc_plate, crucible_coated | 2,270 (224) |
| automated | 1 | Al | 0 / 0 / 0 | 11,906 / 18,220 (1631) | argon, cc_plate, crucible_coated | 10,468 (872) |
| automated | 1 | Cu | 0 / 0 / 0 | 2,824 / 6,198 (478) | argon, bn_nozzle, bn_spray, cc_plate, crucible_coated | 4,278 (326) |
| conventional | 0 | Al | 0 / 0 / 0 | 934 / 1,034 (67) | argon, cc_plate, crucible_coated | 774 (60) |
| conventional | 0 | Cu | 0 / 0 / 0 | 64 / 195 (18) | argon, crucible_coated | 378 (22) |
| conventional | 1 | Al | 0 / 0 / 0 | 633 / 2,208 (128) | argon, crucible_coated | 1,397 (80) |
| conventional | 1 | Cu | 0 / 0 / 0 | 664 / 888 (31) | argon, bn_nozzle, cc_plate, crucible_coated | 347 (19) |

## 2. What the metal stock costs

Stock bought to two and five years and left on the shelf at the end, generous (`main`; `on2y` at two years) against the reorder rule with the same draws (`no-stock`, two years) and round 6b's reorder rule (`r6b`, its own draws).

| Lab | Seed | Campaign | Generous: bought by 2 y / left at 2 y | Reorder (same draws): bought / left | Extra bought by 2 y | Generous: bought by 5 y / left at 5 y | r6b: bought / left |
|---|---|---|---|---|---|---|---|
| automated | 0 | Al | $823k / $286k | $622k / $95k | $201k | $1,612k / $279k | $543k / $101k |
| automated | 0 | Cu | $1,986k / $383k | $1,272k / $290k | $714k | $4,880k / $611k | $1,290k / $191k |
| automated | 1 | Al | $881k / $355k | $632k / $105k | $249k | $1,591k / $362k | $558k / $89k |
| automated | 1 | Cu | $1,642k / $422k | $1,275k / $264k | $367k | $4,561k / $378k | $1,485k / $209k |
| conventional | 0 | Al | $117k / $50k | $71k / $11k | $46k | $231k / $48k | $67k / $11k |
| conventional | 0 | Cu | $151k / $40k | $142k / $18k | $9k | $331k / $30k | $149k / $56k |
| conventional | 1 | Al | $136k / $51k | $72k / $11k | $63k | $230k / $55k | $73k / $11k |
| conventional | 1 | Cu | $140k / $32k | $119k / $24k | $21k | $319k / $36k | $113k / $25k |

## 3. The five-year runs, read at 2, 3 and 5 years

Best new alloy (utility) and new alloys tested by each readout; the decade question's first day within 5, 2 and 1 % of the oracle's best (none: not within five years).

| Lab | Seed | Campaign | Best new at 2 / 3 / 5 y | New alloys at 2 / 3 / 5 y | Day within 5 / 2 / 1 % | Lab's money at 5 y |
|---|---|---|---|---|---|---|
| automated | 0 | Al | 0.669 / 0.669 / 0.669 | 485 / 781 / 1217 | - / - / - | $7,112k |
| automated | 0 | Cu | 0.723 / 0.723 / 0.729 | 268 / 496 / 1011 | 709 / - / - | $7,112k |
| automated | 1 | Al | 0.687 / 0.687 / 0.687 | 685 / 900 / 1197 | - / - / - | $7,223k |
| automated | 1 | Cu | 0.729 / 0.732 / 0.732 | 268 / 515 / 1022 | 387 / - / - | $7,223k |
| conventional | 0 | Al | 0.619 / 0.638 / 0.647 | 95 / 145 / 199 | - / - / - | $631k |
| conventional | 0 | Cu | 0.698 / 0.698 / 0.716 | 6 / 11 / 21 | - / - / - | $631k |
| conventional | 1 | Al | 0.630 / 0.630 / 0.665 | 109 / 159 / 254 | - / - / - | $621k |
| conventional | 1 | Cu | 0.552 / 0.552 / 0.666 | 6 / 12 / 24 | - / - / - | $621k |

## 4. A two-year run is the five-year run's first two years

`on2y` (two years) against `main`'s two-year readout: best new alloy, new alloys tested, and the money by campaign and category. Round 6c draws ten years for every run, so they should be equal.

| Lab | Seed | Equal |
|---|---|---|
| automated | 0 | yes |
| automated | 1 | yes |
| conventional | 0 | yes |
| conventional | 1 | yes |

## 5. Each switch off alone, and the plates bought early (two years, the same draws)

Best new alloy and new alloys tested at two years, against `on2y`; CPU seconds.

| Lab | Seed | Run | Al best / tested | Cu best / tested | CPU s |
|---|---|---|---|---|---|
| automated | 0 | on2y | 0.669 / 485 | 0.723 / 268 | 135 |
| automated | 0 | no-used | 0.560 / 437 | 0.723 / 267 | 163 |
| automated | 0 | no-hetero | 0.636 / 425 | 0.715 / 276 | 149 |
| automated | 0 | no-stock | 0.645 / 610 | 0.732 / 222 | 170 |
| automated | 0 | pre60 | 0.655 / 347 | 0.715 / 286 | 144 |
| automated | 0 | r6b | 0.680 / 439 | 0.722 / 235 | 123 |
| automated | 1 | on2y | 0.687 / 685 | 0.729 / 268 | 177 |
| automated | 1 | no-used | 0.701 / 740 | 0.737 / 293 | 165 |
| automated | 1 | no-hetero | 0.728 / 682 | 0.722 / 237 | 165 |
| automated | 1 | no-stock | 0.702 / 743 | 0.719 / 254 | 181 |
| automated | 1 | pre60 | 0.709 / 598 | 0.722 / 279 | 162 |
| automated | 1 | r6b | 0.649 / 600 | 0.731 / 276 | 170 |
| conventional | 0 | on2y | 0.619 / 95 | 0.698 / 6 | 44 |
| conventional | 0 | no-hetero | 0.647 / 104 | 0.700 / 6 | 45 |
| conventional | 0 | no-stock | 0.564 / 97 | 0.554 / 6 | 39 |
| conventional | 0 | pre60 | 0.569 / 100 | 0.701 / 8 | 44 |
| conventional | 0 | r6b | 0.564 / 73 | 0.700 / 7 | 38 |
| conventional | 1 | on2y | 0.630 / 109 | 0.552 / 6 | 45 |
| conventional | 1 | no-hetero | 0.631 / 113 | 0.550 / 9 | 45 |
| conventional | 1 | no-stock | 0.505 / 80 | 0.527 / 6 | 38 |
| conventional | 1 | pre60 | 0.616 / 116 | 0.550 / 5 | 45 |
| conventional | 1 | r6b | 0.622 / 98 | 0.551 / 5 | 38 |

## 6. What the automated lab bought used (round 6c's trade-off)

* seed 0: bought used carvera, chamber, couplings, edm, eds, furnaces, glovebox, hardness, instron, mastersizer, nanoindenter, polish, sem, xrd, xrf; collected ourselves none; duds sem; saved $1,124k in all; days bought {"carvera": -3.5, "chamber": 1.3, "couplings": 2.2, "edm": 73.9, "eds": -10.5, "furnaces": -3.5, "glovebox": 4.6, "hardness": -3.2, "instron": 45.0, "mastersizer": -10.5, "nanoindenter": 11.4, "polish": -3.5, "sem": -47.2, "xrd": 39.4, "xrf": -10.5}
* seed 1: bought used carvera, chamber, couplings, edm, eds, furnaces, glovebox, hardness, instron, mastersizer, nanoindenter, polish, sem, xrd, xrf; collected ourselves none; duds xrd; saved $1,020k in all; days bought {"carvera": -3.5, "chamber": 37.1, "couplings": 0.0, "edm": 0.4, "eds": -4.7, "furnaces": -3.5, "glovebox": -6.8, "hardness": -3.5, "instron": 57.1, "mastersizer": -10.5, "nanoindenter": -8.8, "polish": -0.8, "sem": -10.5, "xrd": -67.8, "xrf": -9.1}

## 7. Heteroscedastic noise

* automated, seed 0: readings given the absolute floor {"flaime_al": 31768, "onr_cu": 12005}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 26406, "sessions": 708, "runs": 5991, "gas_lots": 0}, "onr_cu": {"parts": 7256, "sessions": 1002, "runs": 4475, "gas_lots": 0}}
* automated, seed 1: readings given the absolute floor {"flaime_al": 24118, "onr_cu": 12246}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 19521, "sessions": 692, "runs": 4755, "gas_lots": 0}, "onr_cu": {"parts": 7443, "sessions": 1022, "runs": 4534, "gas_lots": 0}}
* conventional, seed 0: readings given the absolute floor {"flaime_al": 4011, "onr_cu": 353}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 3240, "sessions": 615, "runs": 798, "gas_lots": 0}, "onr_cu": {"parts": 174, "sessions": 240, "runs": 317, "gas_lots": 0}}
* conventional, seed 1: readings given the absolute floor {"flaime_al": 5085, "onr_cu": 394}; round 6b's counts (parts, sessions, runs, gas lots) {"flaime_al": {"parts": 4194, "sessions": 663, "runs": 955, "gas_lots": 0}, "onr_cu": {"parts": 207, "sessions": 253, "runs": 313, "gas_lots": 0}}

## 8. CPU

* automated: two years with round 6c 156 CPU s, round 6b 146 (ratio 1.07); five years 620 (3.98 times two years)
* conventional: two years with round 6c 44 CPU s, round 6b 38 (ratio 1.17); five years 119 (2.68 times two years)

## Extra stock, in one line

* automated Al: generous stock bought $225k more by two years than the reorder rule with the same draws (median of the seeds), $221k more of it still on the shelf
* automated Cu: generous stock bought $541k more by two years than the reorder rule with the same draws (median of the seeds), $126k more of it still on the shelf
* conventional Al: generous stock bought $55k more by two years than the reorder rule with the same draws (median of the seeds), $40k more of it still on the shelf
* conventional Cu: generous stock bought $15k more by two years than the reorder rule with the same draws (median of the seeds), $15k more of it still on the shelf
