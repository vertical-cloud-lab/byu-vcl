# PR 606, five years: CPU and wall time by method, lab and readout (2027-01-01; simulated, **projected**)

Written by `project_y5.py` from stage 0's hosted runs (measured: year 1 and the CPU a day at its end) and the decision profiles in [`../prof/`](../prof/) (measured at 500, 1,500 and, where done, 2,500 and 4,500 rows). Everything past day 365 is projected; `hi` is the high end (faster pace, more decisions, steeper exponents, year 1's high price). One thread on a hosted core. The conventional lab never has more than about 600 rows, so its projections rest on sizes that were measured.

**Components** (loaded machine, CPU s): MAP pruning by points pruned 443: 1.3, 493: 1.6, 1328: 13.6, 1378: 15.9; a candidate on the cut's path, MAP list: 500: 0.00068 (exponent 2.00); ensemble list: 500: 0.00488; the ensemble list's pruning x6.3 a MAP list's at 500 rows (prune606); MAP refit of the four models 500: 95; NUTS (porosity, 128 + 128) 500: 234, 1500: 3606.

| Lab | Method | Rows at 365 / 730 / 1,096 / 1,826 | CPU-h to 365 / 730 / 1,096 / 1,826 (hi) | CPU s a day at 1,826 | Wall to 1,826, hosted (links) | ORC 16 threads | ORC GPU |
|---|---|---|---|---|---|---|---|
| vertical | `random_uniform` | 384 / 1,240 / 2,098 / 3,810 | 0.2 / 0.4 / 0.6 / 1.1 (0 / 1 / 1 / 1) | 2 | 2 h (1), hi 2 h | 1 h (hi 1) | 1 h (hi 1) |
| vertical | `random_filtered` | 384 / 1,240 / 2,098 / 3,810 | 0.7 / 7.4 / 20.6 / 85.3 (1 / 8 / 23 / 101) | 498 | 97 h (19), hi 117 h | 10 h (hi 16) | 5 h (hi 14) |
| vertical | `tiered` | 61 / 197 / 333 / 605 | 0.2 / 0.4 / 0.6 / 1.0 (0 / 0 / 1 / 1) | 2 | 2 h (1), hi 2 h | 1 h (hi 1) | 1 h (hi 1) |
| vertical | `expert` | 137 / 373 / 610 / 1,082 | 0.2 / 0.4 / 0.6 / 1.0 (0 / 0 / 1 / 1) | 2 | 2 h (1), hi 2 h | 1 h (hi 1) | 1 h (hi 1) |
| vertical | `gpbo7` | 428 / 1,546 / 2,667 / 4,903 | 1.5 / 19.6 / 91.2 / 582.4 (2 / 38 / 217 / 1,646) | 4,056 | 663 h (130), hi 1,867 h | 62 h (hi 231) | 25 h (hi 208) |
| vertical | `gpbo7_cal` | 411 / 1,647 / 2,886 / 5,358 | 2.5 / 39.0 / 197.8 / 1,323.9 (5 / 61 / 344 / 2,603) | 9,363 | 1,504 h (295), hi 2,953 h | 140 h (hi 367) | 56 h (hi 331) |
| vertical | `gpbo7_score` | 404 / 1,402 / 2,403 / 4,399 | 0.7 / 8.3 / 34.5 / 205.4 (1 / 10 / 48 / 330) | 1,395 | 235 h (46), hi 377 h | 23 h (hi 47) | 10 h (hi 43) |
| vertical | `gpbo7_ei` | 420 / 1,422 / 2,427 / 4,431 | 0.9 / 9.8 / 40.5 / 239.7 (1 / 15 / 82 / 607) | 1,623 | 275 h (54), hi 688 h | 26 h (hi 86) | 11 h (hi 78) |
| vertical | `saasbo7` | 411 / 1,647 / 2,886 / 5,358 | 6.3 / 84.0 / 399.1 / 2,605.2 (21 / 211 / 1,138 / 8,467) | 18,303 | 2,953 h (579), hi 9,598 h | 276 h (hi 1,195) | 110 h (hi 1,078) |
| vertical | `bofn7` | 483 / 1,831 / 3,183 / 5,879 | 16.9 / 232.2 / 948.4 / 4,847.9 (37 / 365 / 1,767 / 11,037) | 29,430 | 5,498 h (1078), hi 12,510 h | 517 h (hi 1,566) | 207 h (hi 1,413) |
| vertical | `bofn7_noreuse` | 483 / 1,831 / 3,183 / 5,879 | 9.1 / 125.4 / 512.3 / 2,618.2 (37 / 214 / 971 / 5,977) | 15,893 | 2,968 h (582), hi 6,778 h | 280 h (hi 863) | 112 h (hi 780) |
| vertical | `pkgfn3_ga` | 483 / 1,831 / 3,183 / 5,879 | 16.9 / 232.2 / 948.4 / 4,847.9 (74 / 729 / 3,533 / 22,073) | 29,430 | 5,498 h (1078), hi 25,021 h | 517 h (hi 3,130) | 207 h (hi 2,825) |
| conventional | `random_uniform` | 36 / 104 / 172 / 308 | 0.2 / 0.4 / 0.6 / 0.9 (0 / 1 / 1 / 1) | 2 | 2 h (1), hi 2 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `random_filtered` | 36 / 104 / 172 / 308 | 0.4 / 1.4 / 4.8 / 24.7 (0 / 2 / 7 / 38) | 156 | 31 h (6), hi 46 h | 3 h (hi 6) | 2 h (hi 6) |
| conventional | `tiered` | 9 / 17 / 25 / 41 | 0.2 / 0.3 / 0.5 / 0.9 (0 / 0 / 1 / 1) | 2 | 2 h (1), hi 2 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `expert` | 89 / 213 / 337 / 585 | 0.2 / 0.3 / 0.5 / 0.9 (0 / 0 / 1 / 1) | 2 | 2 h (1), hi 2 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `gpbo7` | 55 / 145 / 235 / 415 | 0.3 / 0.7 / 1.2 / 2.7 (1 / 1 / 2 / 4) | 10 | 3 h (1), hi 5 h | 1 h (hi 2) | 1 h (hi 2) |
| conventional | `gpbo7_cal` | 56 / 146 / 238 / 420 | 0.4 / 1.2 / 2.8 / 11.3 (1 / 2 / 4 / 21) | 65 | 15 h (3), hi 26 h | 2 h (hi 4) | 1 h (hi 4) |
| conventional | `gpbo7_score` | 60 / 172 / 285 / 509 | 0.2 / 0.6 / 1.1 / 2.9 (0 / 1 / 1 / 3) | 12 | 4 h (1), hi 4 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `gpbo7_ei` | 58 / 162 / 266 / 474 | 0.3 / 0.7 / 1.1 / 2.6 (0 / 1 / 1 / 3) | 10 | 3 h (1), hi 4 h | 1 h (hi 1) | 1 h (hi 1) |
| conventional | `saasbo7` | 56 / 156 / 257 / 458 | 0.7 / 2.6 / 8.3 / 41.3 (1 / 4 / 17 / 101) | 259 | 51 h (10), hi 117 h | 5 h (hi 15) | 3 h (hi 14) |
| conventional | `bofn7` | 64 / 160 / 257 / 449 | 0.6 / 3.2 / 10.3 / 46.2 (1 / 4 / 17 / 90) | 266 | 56 h (11), hi 102 h | 6 h (hi 14) | 3 h (hi 12) |
| conventional | `bofn7_noreuse` | 58 / 166 / 274 / 490 | 0.4 / 1.9 / 6.2 / 28.7 (0 / 2 / 9 / 50) | 168 | 36 h (7), hi 61 h | 4 h (hi 8) | 2 h (hi 7) |
| conventional | `pkgfn3_ga` | 64 / 160 / 257 / 449 | 0.7 / 3.2 / 10.4 / 46.2 (2 / 8 / 33 / 178) | 266 | 56 h (11), hi 204 h | 6 h (hi 27) | 3 h (hi 24) |

## Wall time to each readout

Wall hours of one run from day 0 to each readout: **hosted** (one core, 4.5-hour links of a chain, 0.6 h a link for restoring and saving), **ORC** (16 threads on a CPU node) and **GPU** (ORC, double precision), as mean (high end). Year 1 on hosted is measured for every method stage 0 ran (its CPU, before this PR's speed cuts, which only lower it); every other cell is projected. ORC assumes 16 threads run the planner's algebra 10x (7x at the high end) faster than one, and a GPU 25x (8x); the timing test in [`../orc/`](../orc/) measures both before any run depends on them. A hosted run past about 300 hours (some 60 links, a chain's length) is not sensible there; those go to ORC.

| Lab | Method | Year 1 (hosted / ORC / GPU) | Year 2 | Year 3 | Year 5 |
|---|---|---|---|---|---|
| vertical | `random_uniform` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 1 (1) / 1 (1) / 1 (1) | 2 (2) / 1 (1) / 1 (1) |
| vertical | `random_filtered` | 1 (1) / 0 (1) / 0 (1) | 10 (10) / 1 (2) / 1 (2) | 26 (31) / 3 (4) / 2 (4) | 97 (117) / 10 (16) / 5 (14) |
| vertical | `tiered` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) |
| vertical | `expert` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) |
| vertical | `gpbo7` | 2 (3) / 1 (2) / 1 (2) | 26 (46) / 3 (7) / 2 (7) | 107 (250) / 11 (32) / 5 (29) | 663 (1,867) / 62 (231) / 25 (208) |
| vertical | `gpbo7_cal` | 3 (10) / 2 (5) / 2 (5) | 46 (71) / 6 (13) / 4 (12) | 224 (393) / 23 (53) / 10 (48) | 1,504 (2,953) / 140 (367) / 56 (331) |
| vertical | `gpbo7_score` | 1 (2) / 0 (1) / 0 (1) | 10 (15) / 2 (2) / 1 (2) | 41 (56) / 4 (8) / 2 (7) | 235 (377) / 23 (47) / 10 (43) |
| vertical | `gpbo7_ei` | 2 (2) / 1 (1) / 1 (1) | 15 (20) / 2 (3) / 1 (3) | 46 (97) / 5 (13) / 3 (12) | 275 (688) / 26 (86) / 11 (78) |
| vertical | `saasbo7` | 10 (26) / 5 (21) / 5 (21) | 97 (240) / 13 (48) / 8 (45) | 454 (1,290) / 46 (176) / 21 (161) | 2,953 (9,598) / 276 (1,195) / 110 (1,078) |
| vertical | `bofn7` | 20 (46) / 13 (37) / 13 (37) | 265 (418) / 36 (83) / 22 (78) | 1,076 (2,004) / 110 (278) / 51 (254) | 5,498 (12,510) / 517 (1,566) / 207 (1,413) |
| vertical | `bofn7_noreuse` | 15 (46) / 7 (37) / 7 (37) | 143 (245) / 19 (62) / 12 (59) | 581 (1,102) / 60 (167) / 28 (154) | 2,968 (6,778) / 280 (863) / 112 (780) |
| vertical | `pkgfn3_ga` | 20 (87) / 13 (74) / 13 (74) | 265 (831) / 36 (165) / 22 (156) | 1,076 (4,009) / 110 (555) / 51 (507) | 5,498 (25,021) / 517 (3,130) / 207 (2,825) |
| conventional | `random_uniform` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) |
| conventional | `random_filtered` | 1 (1) / 0 (0) / 0 (0) | 2 (2) / 0 (1) / 0 (1) | 10 (10) / 1 (2) / 1 (2) | 31 (46) / 3 (6) / 2 (6) |
| conventional | `tiered` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 2 (2) / 1 (1) / 1 (1) |
| conventional | `expert` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 2 (2) / 1 (1) / 1 (1) |
| conventional | `gpbo7` | 1 (1) / 0 (1) / 0 (1) | 1 (2) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) | 3 (5) / 1 (2) / 1 (2) |
| conventional | `gpbo7_cal` | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 0 (1) | 3 (5) / 1 (1) / 1 (1) | 15 (26) / 2 (4) / 1 (4) |
| conventional | `gpbo7_score` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 0 (1) | 4 (4) / 1 (1) / 1 (1) |
| conventional | `gpbo7_ei` | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) | 3 (4) / 1 (1) / 1 (1) |
| conventional | `saasbo7` | 1 (2) / 0 (1) / 0 (1) | 3 (5) / 1 (2) / 1 (2) | 10 (20) / 2 (4) / 1 (3) | 51 (117) / 5 (15) / 3 (14) |
| conventional | `bofn7` | 1 (1) / 0 (1) / 0 (1) | 4 (5) / 1 (1) / 1 (1) | 15 (20) / 2 (3) / 1 (3) | 56 (102) / 6 (14) / 3 (12) |
| conventional | `bofn7_noreuse` | 1 (1) / 0 (0) / 0 (0) | 2 (3) / 1 (1) / 0 (1) | 10 (15) / 1 (2) / 1 (2) | 36 (61) / 4 (8) / 2 (7) |
| conventional | `pkgfn3_ga` | 1 (2) / 0 (2) / 0 (2) | 4 (10) / 1 (3) / 1 (3) | 15 (41) / 2 (6) / 1 (6) | 56 (204) / 6 (27) / 3 (24) |
