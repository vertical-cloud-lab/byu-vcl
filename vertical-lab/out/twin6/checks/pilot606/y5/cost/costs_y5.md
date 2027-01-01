# PR 606, five years: CPU and wall time by method, lab and readout (2027-01-01; simulated, **projected**)

Written by `project_y5.py` from stage 0's hosted runs (measured: year 1 and the CPU a day at its end) and the decision profiles in [`../prof/`](../prof/) (measured at 500, 1,500 and, where done, 2,500 and 4,500 rows). Everything past day 365 is projected; `hi` is the high end (faster pace, more decisions, steeper exponents, year 1's high price). One thread on a hosted core. The conventional lab never has more than about 600 rows, so its projections rest on sizes that were measured.

**Components** (loaded machine, CPU s): MAP pruning by points pruned 443: 1.3, 493: 1.6, 1328: 13.6, 1378: 15.9; a candidate on the cut's path, MAP list: 500: 0.00068 (exponent 2.00); ensemble list: 500: 0.00488; a MAP list's candidates on BoTorch's own path (fast_map=0, every run since 2027-01-01): 14.75x the cut's decision (fits aside) at 430 porosity rows (the campaign's pair, y5/checks/local/cut_gpbo7), growing as the rows to the 1.84 (2.2 at the high end), gpbo7_score x0.25 (0.39); the ensemble list's pruning x6.3 a MAP list's at 500 rows (prune606); MAP refit of the four models 500: 95; NUTS (porosity, 128 + 128) 500: 234, 1500: 3606.

| Lab | Method | Rows at 365 / 730 / 1,096 / 1,826 | CPU-h to 365 / 730 / 1,096 / 1,826 (hi) | CPU s a day at 1,826 | Wall to 1,826, hosted (links) | ORC 16 threads | ORC GPU |
|---|---|---|---|---|---|---|---|
| vertical | `random_uniform` | 384 / 1,240 / 2,098 / 3,810 | 0.2 / 1.9 / 4.0 / 8.2 (0 / 3 / 6 / 13) | 2 | 10 h (2), hi 15 h | 8 h (hi 13) | 8 h (hi 13) |
| vertical | `random_filtered` | 384 / 1,240 / 2,098 / 3,810 | 0.7 / 8.9 / 24.0 / 92.5 (1 / 10 / 28 / 112) | 498 | 107 h (21), hi 128 h | 11 h (hi 17) | 5 h (hi 16) |
| vertical | `tiered` | 61 / 197 / 333 / 605 | 0.2 / 0.4 / 0.6 / 1.6 (0 / 0 / 1 / 2) | 2 | 2 h (1), hi 3 h | 2 h (hi 2) | 2 h (hi 2) |
| vertical | `expert` | 137 / 373 / 610 / 1,082 | 0.2 / 0.4 / 1.0 / 4.2 (0 / 0 / 1 / 7) | 2 | 5 h (1), hi 10 h | 4 h (hi 6) | 4 h (hi 6) |
| vertical | `gpbo7` | 428 / 1,546 / 2,667 / 4,903 | 1.5 / 39.3 / 178.2 / 997.7 (2 / 77 / 460 / 3,359) | 6,362 | 1,132 h (222), hi 3,810 h | 106 h (hi 469) | 42 h (hi 422) |
| vertical | `gpbo7_cal` | 411 / 1,647 / 2,886 / 5,358 | 2.5 / 40.7 / 201.5 / 1,331.7 (5 / 63 / 350 / 2,615) | 9,362 | 1,510 h (296), hi 2,968 h | 141 h (hi 368) | 56 h (hi 332) |
| vertical | `gpbo7_score` | 404 / 1,402 / 2,403 / 4,399 | 0.7 / 10.4 / 41.6 / 219.0 (1 / 17 / 82 / 544) | 1,358 | 250 h (49), hi 617 h | 24 h (hi 77) | 10 h (hi 70) |
| vertical | `gpbo7_ei` | 420 / 1,422 / 2,427 / 4,431 | 0.9 / 11.4 / 44.0 / 247.2 (1 / 18 / 88 / 620) | 1,623 | 280 h (55), hi 704 h | 27 h (hi 88) | 11 h (hi 79) |
| vertical | `saasbo7` | 411 / 1,647 / 2,886 / 5,358 | 6.3 / 85.7 / 402.7 / 2,613.0 (21 / 214 / 1,144 / 8,479) | 18,303 | 2,963 h (581), hi 9,614 h | 277 h (hi 1,196) | 110 h (hi 1,079) |
| vertical | `bofn7` | 483 / 1,831 / 3,183 / 5,879 | 16.9 / 233.9 / 952.2 / 4,856.0 (37 / 367 / 1,773 / 11,050) | 29,429 | 5,508 h (1080), hi 12,526 h | 518 h (hi 1,567) | 207 h (hi 1,414) |
| vertical | `bofn7_noreuse` | 483 / 1,831 / 3,183 / 5,879 | 9.1 / 127.2 / 516.1 / 2,626.3 (37 / 217 / 977 / 5,990) | 15,893 | 2,978 h (584), hi 6,793 h | 280 h (hi 864) | 112 h (hi 782) |
| vertical | `pkgfn3_ga` | 483 / 1,831 / 3,183 / 5,879 | 16.9 / 233.9 / 952.2 / 4,856.0 (74 / 732 / 3,539 / 22,085) | 29,429 | 5,508 h (1080), hi 25,031 h | 518 h (hi 3,132) | 207 h (hi 2,826) |
| conventional | `random_uniform` | 36 / 104 / 172 / 308 | 0.2 / 0.4 / 0.6 / 1.0 (0 / 0 / 1 / 1) | 2 | 2 h (1), hi 2 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `random_filtered` | 36 / 104 / 172 / 308 | 0.4 / 1.4 / 4.8 / 24.7 (0 / 2 / 7 / 38) | 156 | 31 h (6), hi 46 h | 3 h (hi 6) | 2 h (hi 6) |
| conventional | `tiered` | 9 / 17 / 25 / 41 | 0.2 / 0.3 / 0.5 / 0.8 (0 / 0 / 0 / 1) | 2 | 1 h (1), hi 1 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `expert` | 89 / 213 / 337 / 585 | 0.2 / 0.3 / 0.6 / 1.5 (0 / 0 / 1 / 2) | 2 | 2 h (1), hi 2 h | 2 h (hi 2) | 2 h (hi 2) |
| conventional | `gpbo7` | 55 / 145 / 235 / 415 | 0.3 / 1.4 / 4.0 / 17.5 (1 / 2 / 6 / 30) | 99 | 20 h (4), hi 36 h | 3 h (hi 5) | 2 h (hi 5) |
| conventional | `gpbo7_cal` | 56 / 146 / 238 / 420 | 0.4 / 1.1 / 2.8 / 11.5 (1 / 2 / 4 / 21) | 65 | 15 h (3), hi 26 h | 2 h (hi 4) | 2 h (hi 4) |
| conventional | `gpbo7_score` | 60 / 172 / 285 / 509 | 0.2 / 0.7 / 1.8 / 6.7 (0 / 1 / 3 / 13) | 33 | 10 h (2), hi 15 h | 2 h (hi 3) | 1 h (hi 2) |
| conventional | `gpbo7_ei` | 58 / 162 / 266 / 474 | 0.3 / 0.6 / 1.1 / 2.9 (0 / 1 / 1 / 3) | 10 | 4 h (1), hi 4 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `saasbo7` | 56 / 156 / 257 / 458 | 0.7 / 2.6 / 8.3 / 41.5 (1 / 4 / 17 / 102) | 258 | 51 h (10), hi 117 h | 5 h (hi 16) | 3 h (hi 14) |
| conventional | `bofn7` | 64 / 160 / 257 / 449 | 0.6 / 3.2 / 10.3 / 46.4 (1 / 4 / 17 / 90) | 265 | 56 h (11), hi 107 h | 6 h (hi 14) | 3 h (hi 13) |
| conventional | `bofn7_noreuse` | 58 / 166 / 274 / 490 | 0.4 / 1.9 / 6.2 / 29.0 (0 / 2 / 9 / 50) | 168 | 36 h (7), hi 61 h | 4 h (hi 8) | 2 h (hi 7) |
| conventional | `pkgfn3_ga` | 64 / 160 / 257 / 449 | 0.7 / 3.2 / 10.4 / 46.5 (2 / 8 / 33 / 179) | 265 | 56 h (11), hi 204 h | 6 h (hi 27) | 3 h (hi 24) |

## Wall time to each readout

Wall hours of one run from day 0 to each readout: **hosted** (one core, 4.5-hour links of a chain, 0.6 h a link for restoring and saving), **ORC** (16 threads on a CPU node) and **GPU** (ORC, double precision), as mean (high end). Year 1 on hosted is measured for every method stage 0 ran (its CPU, before this PR's speed cuts, which only lower it); every other cell is projected. ORC assumes 16 threads run the planner's algebra 10x (7x at the high end) faster than one, and a GPU 25x (8x); the timing test in [`../orc/`](../orc/) measures both before any run depends on them. A hosted run past about 300 hours (some 60 links, a chain's length) is not sensible there; those go to ORC.

| Lab | Method | Year 1 (hosted / ORC / GPU) | Year 2 | Year 3 | Year 5 |
|---|---|---|---|---|---|
| vertical | `random_uniform` | 1 (1) / 0 (0) / 0 (0) | 2 (4) / 2 (3) / 2 (3) | 5 (10) / 4 (6) / 4 (6) | 10 (15) / 8 (13) / 8 (13) |
| vertical | `random_filtered` | 1 (1) / 0 (1) / 0 (1) | 10 (15) / 2 (2) / 1 (2) | 31 (36) / 3 (5) / 2 (5) | 107 (128) / 11 (17) / 5 (16) |
| vertical | `tiered` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (3) / 2 (2) / 2 (2) |
| vertical | `expert` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 2 (2) / 1 (1) / 1 (1) | 5 (10) / 4 (6) / 4 (6) |
| vertical | `gpbo7` | 2 (3) / 1 (2) / 1 (2) | 46 (92) / 5 (13) / 3 (12) | 204 (525) / 20 (66) / 9 (60) | 1,132 (3,810) / 106 (469) / 42 (422) |
| vertical | `gpbo7_cal` | 3 (10) / 2 (5) / 2 (5) | 51 (76) / 6 (14) / 4 (13) | 230 (398) / 23 (53) / 10 (49) | 1,510 (2,968) / 141 (368) / 56 (332) |
| vertical | `gpbo7_score` | 1 (2) / 0 (1) / 0 (1) | 15 (20) / 2 (3) / 1 (3) | 51 (97) / 5 (13) / 2 (11) | 250 (617) / 24 (77) / 10 (70) |
| vertical | `gpbo7_ei` | 2 (2) / 1 (1) / 1 (1) | 15 (20) / 2 (4) / 1 (3) | 51 (102) / 6 (13) / 3 (12) | 280 (704) / 27 (88) / 11 (79) |
| vertical | `saasbo7` | 10 (26) / 5 (21) / 5 (21) | 102 (245) / 13 (48) / 8 (45) | 459 (1,300) / 46 (177) / 21 (162) | 2,963 (9,614) / 277 (1,196) / 110 (1,079) |
| vertical | `bofn7` | 20 (46) / 13 (37) / 13 (37) | 265 (418) / 36 (83) / 22 (78) | 1,081 (2,009) / 111 (278) / 51 (254) | 5,508 (12,526) / 518 (1,567) / 207 (1,414) |
| vertical | `bofn7_noreuse` | 15 (46) / 7 (37) / 7 (37) | 148 (250) / 20 (62) / 12 (60) | 586 (1,112) / 60 (168) / 28 (155) | 2,978 (6,793) / 280 (864) / 112 (782) |
| vertical | `pkgfn3_ga` | 20 (87) / 13 (74) / 13 (74) | 265 (831) / 36 (166) / 22 (156) | 1,081 (4,014) / 111 (556) / 51 (508) | 5,508 (25,031) / 518 (3,132) / 207 (2,826) |
| conventional | `random_uniform` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) |
| conventional | `random_filtered` | 1 (1) / 0 (0) / 0 (0) | 2 (2) / 0 (1) / 0 (1) | 10 (10) / 1 (2) / 1 (2) | 31 (46) / 3 (6) / 2 (6) |
| conventional | `tiered` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 1 (1) / 1 (1) |
| conventional | `expert` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 2 (2) / 2 (2) |
| conventional | `gpbo7` | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 0 (1) / 0 (1) | 5 (10) / 1 (2) / 1 (2) | 20 (36) / 3 (5) / 2 (5) |
| conventional | `gpbo7_cal` | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 0 (1) | 3 (5) / 1 (1) / 1 (1) | 15 (26) / 2 (4) / 2 (4) |
| conventional | `gpbo7_score` | 1 (1) / 0 (0) / 0 (0) | 1 (2) / 0 (1) / 0 (1) | 2 (3) / 1 (1) / 1 (1) | 10 (15) / 2 (3) / 1 (2) |
| conventional | `gpbo7_ei` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) | 4 (4) / 1 (1) / 1 (1) |
| conventional | `saasbo7` | 1 (2) / 0 (1) / 0 (1) | 3 (5) / 1 (2) / 1 (2) | 10 (20) / 2 (4) / 1 (3) | 51 (117) / 5 (16) / 3 (14) |
| conventional | `bofn7` | 1 (1) / 0 (1) / 0 (1) | 4 (5) / 1 (1) / 1 (1) | 15 (20) / 2 (3) / 1 (3) | 56 (107) / 6 (14) / 3 (13) |
| conventional | `bofn7_noreuse` | 1 (1) / 0 (0) / 0 (0) | 2 (3) / 1 (1) / 0 (1) | 10 (15) / 1 (2) / 1 (2) | 36 (61) / 4 (8) / 2 (7) |
| conventional | `pkgfn3_ga` | 1 (2) / 0 (2) / 0 (2) | 4 (10) / 1 (3) / 1 (3) | 15 (41) / 2 (6) / 1 (6) | 56 (204) / 6 (27) / 3 (24) |

## The lab's own protocol, and exact fits

Every method's lab fits each quantity's GP afresh on all its rows on 51 recommendation days and 6 repeat days in years 2-5 (confirm606), the same protocol whatever plans its tests (the review of 2027-01-01, finding 4: the first projection left these fits out, so stop rule 7 would have halted the methods without a model). Stage 0: 65 s a recommendation day at about 502 rows (hosted core). One such fit, measured here ([`protofit_y5.jsonl`](protofit_y5.jsonl), one thread, fit and posterior, CPU s): exact 300: 4, 550: 8, 1,000: 68, 2,000: 387; with `fit_max=1000` 550: 12, 1,000: 92, 2,000: 61, 4,000: 60. A protocol day is stage 0's scaled by the exact points' power law (0.25 steeper at the high end), on at most 1,000 rows with the cap; a repeat day is half a recommendation day. The columns before this section are the `fit_max=1000` branch, the labeled approximation; **exact** is every fit on all its rows, the planner's and the protocol's (if approx1 finds harm). Protocol CPU-h are included in both.

| Lab | Method | Protocol CPU-h to 1,826, `fit_max=1000` (hi) | Protocol, exact (hi) | All CPU-h to 1,826, `fit_max=1000` (hi) | All, exact (hi) |
|---|---|---|---|---|---|
| vertical | `random_uniform` | 7.3 (11) | 172.6 (507) | 8.2 (13) | 173.5 (508) |
| vertical | `random_filtered` | 7.3 (11) | 172.6 (507) | 92.5 (112) | 415.7 (805) |
| vertical | `tiered` | 0.7 (1) | 0.7 (1) | 1.6 (2) | 1.6 (2) |
| vertical | `expert` | 3.4 (6) | 4.1 (8) | 4.2 (7) | 5.0 (9) |
| vertical | `gpbo7` | 7.8 (13) | 361.3 (1,595) | 997.7 (3,359) | 1,375.9 (4,979) |
| vertical | `gpbo7_cal` | 8.0 (12) | 465.8 (1,409) | 1,331.7 (2,615) | 1,964.3 (4,230) |
| vertical | `gpbo7_score` | 7.6 (12) | 262.6 (756) | 219.0 (544) | 496.0 (1,305) |
| vertical | `gpbo7_ei` | 7.6 (13) | 269.1 (1,660) | 247.2 (620) | 595.5 (2,448) |
| vertical | `saasbo7` | 8.0 (12) | 465.8 (1,409) | 2,613.0 (8,479) | 3,553.9 (10,855) |
| vertical | `bofn7` | 8.3 (13) | 617.7 (1,908) | 4,856.0 (11,050) | 7,064.3 (14,846) |
| vertical | `bofn7_noreuse` | 8.3 (13) | 617.7 (1,908) | 2,626.3 (5,990) | 4,099.1 (8,912) |
| vertical | `pkgfn3_ga` | 8.3 (13) | 617.7 (1,908) | 4,856.0 (22,085) | 7,064.3 (27,782) |
| conventional | `random_uniform` | 0.1 (0) | 0.1 (0) | 1.0 (1) | 1.0 (1) |
| conventional | `random_filtered` | 0.1 (0) | 0.1 (0) | 24.7 (38) | 24.7 (38) |
| conventional | `tiered` | 0.0 (0) | 0.0 (0) | 0.8 (1) | 0.8 (1) |
| conventional | `expert` | 0.7 (1) | 0.7 (1) | 1.5 (2) | 1.5 (2) |
| conventional | `gpbo7` | 0.2 (0) | 0.2 (0) | 17.5 (30) | 17.5 (30) |
| conventional | `gpbo7_cal` | 0.2 (1) | 0.2 (1) | 11.5 (21) | 11.5 (21) |
| conventional | `gpbo7_score` | 0.4 (1) | 0.4 (1) | 6.7 (13) | 6.7 (13) |
| conventional | `gpbo7_ei` | 0.3 (1) | 0.3 (1) | 2.9 (3) | 2.9 (3) |
| conventional | `saasbo7` | 0.3 (1) | 0.3 (1) | 41.5 (102) | 41.5 (102) |
| conventional | `bofn7` | 0.3 (1) | 0.3 (1) | 46.4 (90) | 46.4 (90) |
| conventional | `bofn7_noreuse` | 0.4 (1) | 0.4 (1) | 29.0 (50) | 29.0 (50) |
| conventional | `pkgfn3_ga` | 0.3 (1) | 0.3 (1) | 46.5 (179) | 46.5 (179) |
