# ORC's share of the five-year campaign: core-hours, GPU-hours and calendar time (2027-01-01; simulated, **projected**)

Written by `orc_cost.py` from `../cost/costs_y5.json` (one run's CPU-hours by readout, one thread: measured in year 1, projected past it, with `fit_max=1000` past the gate) and the job list's ORC runs. S(16), the speedup of 16 threads over one, is the draft's assumption (10, high end 7) until ORC's timing test measures it per method. Every number is a projection. Core-hours are cores held times hours; CPU-hours are one thread's.

## Year 5 for every method (288 runs)

| Method | Runs | CPU-h, all runs (hi) | Longest run, wall h at 16 threads (hi) | Core-hours at 1 / 4 / 8 / 16 threads a run (mean) | Core-hours at 16 threads (hi) | GPU-hours if ported (hi) |
|---|---|---|---|---|---|---|
| `gpbo7` | 64 | 37,234 (105,247) | 58 (235) | 37,234 / 41,702 / 47,659 / 59,574 | 240,564 | no port planned |
| `gpbo7_score` | 32 | 6,568 (10,544) | 20 (47) | 6,568 / 7,356 / 8,407 / 10,509 | 24,100 | no port planned |
| `gpbo7_ei` | 32 | 7,663 (19,414) | 24 (87) | 7,663 / 8,582 / 9,809 / 12,261 | 44,374 | no port planned |
| `gpbo7_cal` | 32 | 42,338 (83,245) | 132 (372) | 42,338 / 47,419 / 54,193 / 67,741 | 190,274 | no port planned |
| `saasbo7` | 32 | 83,309 (270,798) | 260 (1,210) | 83,309 / 93,306 / 106,635 / 133,294 | 618,967 | no port planned |
| `bofn7` | 32 | 154,974 (352,913) | 485 (1,577) | 154,974 / 173,570 / 198,366 / 247,958 | 806,658 | 6,199 (44,114) |
| `bofn7_noreuse` | 32 | 83,696 (191,096) | 262 (854) | 83,696 / 93,740 / 107,131 / 133,914 | 436,790 | 3,348 (23,887) |
| `pkgfn3_ga` | 32 | 154,974 (705,799) | 485 (3,153) | 154,974 / 173,570 / 198,366 / 247,958 | 1,613,256 | 6,199 (88,225) |
| **All** | 288 | 570,755 (1,739,055) | | **570,756** / **639,245** / **730,566** / **913,209** | **3,974,983** | |

Calendar time, from the first ORC job to the last run's end, if the campaign holds C cores at once (runs start longest first; mean, and high end in brackets):

| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours (hi) |
|---|---|---|---|---|---|
| 16 threads each | 74 d (324 d) | 37 d (162 d) | 20 d (131 d) | 20 d (131 d) | 913,208 (3,974,982) |
| 8 threads each | 60 d (227 d) | 32 d (184 d) | 32 d (184 d) | 32 d (184 d) | 730,566 (2,782,487) |
| 4 threads each | 57 d (289 d) | 57 d (289 d) | 57 d (289 d) | 57 d (289 d) | 639,246 (2,186,240) |
| mixed: 16 for the network planners and SAASBO, 4 for the rest | 73 d (317 d) | 42 d (166 d) | 22 d (131 d) | 20 d (131 d) | 868,183 (3,750,292) |

## Year 5, the network planners to year 3 (288 runs)

| Method | Runs | CPU-h, all runs (hi) | Longest run, wall h at 16 threads (hi) | Core-hours at 1 / 4 / 8 / 16 threads a run (mean) | Core-hours at 16 threads (hi) | GPU-hours if ported (hi) |
|---|---|---|---|---|---|---|
| `gpbo7` | 64 | 37,234 (105,247) | 58 (235) | 37,234 / 41,702 / 47,659 / 59,574 | 240,564 | no port planned |
| `gpbo7_score` | 32 | 6,568 (10,544) | 20 (47) | 6,568 / 7,356 / 8,407 / 10,509 | 24,100 | no port planned |
| `gpbo7_ei` | 32 | 7,663 (19,414) | 24 (87) | 7,663 / 8,582 / 9,809 / 12,261 | 44,374 | no port planned |
| `gpbo7_cal` | 32 | 42,338 (83,245) | 132 (372) | 42,338 / 47,419 / 54,193 / 67,741 | 190,274 | no port planned |
| `saasbo7` | 32 | 83,309 (270,798) | 260 (1,210) | 83,309 / 93,306 / 106,635 / 133,294 | 618,967 | no port planned |
| `bofn7` | 32 | 30,192 (56,270) | 95 (252) | 30,192 / 33,815 / 38,646 / 48,308 | 128,618 | 1,208 (7,034) |
| `bofn7_noreuse` | 32 | 16,308 (30,903) | 51 (139) | 16,308 / 18,266 / 20,875 / 26,094 | 70,635 | 652 (3,863) |
| `pkgfn3_ga` | 32 | 30,192 (112,527) | 95 (505) | 30,192 / 33,815 / 38,646 / 48,308 | 257,205 | 1,208 (14,066) |
| **All** | 288 | 253,805 (688,947) | | **253,804** / **284,261** / **324,870** / **406,089** | **1,574,737** | |

Calendar time, from the first ORC job to the last run's end, if the campaign holds C cores at once (runs start longest first; mean, and high end in brackets):

| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours (hi) |
|---|---|---|---|---|---|
| 16 threads each | 33 d (128 d) | 17 d (65 d) | 11 d (50 d) | 11 d (50 d) | 406,088 (1,574,736) |
| 8 threads each | 26 d (90 d) | 17 d (71 d) | 17 d (71 d) | 17 d (71 d) | 324,870 (1,102,315) |
| 4 threads each | 30 d (111 d) | 30 d (111 d) | 30 d (111 d) | 30 d (111 d) | 284,261 (866,105) |
| mixed: 16 for the network planners and SAASBO, 4 for the rest | 30 d (112 d) | 15 d (57 d) | 15 d (50 d) | 15 d (50 d) | 361,062 (1,350,046) |

## Year 3 for every method (288 runs)

| Method | Runs | CPU-h, all runs (hi) | Longest run, wall h at 16 threads (hi) | Core-hours at 1 / 4 / 8 / 16 threads a run (mean) | Core-hours at 16 threads (hi) | GPU-hours if ported (hi) |
|---|---|---|---|---|---|---|
| `gpbo7` | 64 | 5,799 (13,832) | 9 (31) | 5,799 / 6,495 / 7,423 / 9,278 | 31,616 | no port planned |
| `gpbo7_score` | 32 | 1,098 (1,526) | 3 (7) | 1,098 / 1,230 / 1,405 / 1,757 | 3,487 | no port planned |
| `gpbo7_ei` | 32 | 1,289 (2,614) | 4 (12) | 1,289 / 1,444 / 1,650 / 2,063 | 5,974 | no port planned |
| `gpbo7_cal` | 32 | 6,305 (10,960) | 20 (49) | 6,305 / 7,061 / 8,070 / 10,088 | 25,052 | no port planned |
| `saasbo7` | 32 | 12,714 (36,269) | 40 (163) | 12,714 / 14,240 / 16,274 / 20,342 | 82,901 | no port planned |
| `bofn7` | 32 | 30,192 (56,270) | 95 (252) | 30,192 / 33,815 / 38,646 / 48,308 | 128,618 | 1,208 (7,034) |
| `bofn7_noreuse` | 32 | 16,308 (30,903) | 51 (139) | 16,308 / 18,266 / 20,875 / 26,094 | 70,635 | 652 (3,863) |
| `pkgfn3_ga` | 32 | 30,192 (112,527) | 95 (505) | 30,192 / 33,815 / 38,646 / 48,308 | 257,205 | 1,208 (14,066) |
| **All** | 288 | 103,898 (264,901) | | **103,897** / **116,366** / **132,989** / **166,238** | **605,488** | |

Calendar time, from the first ORC job to the last run's end, if the campaign holds C cores at once (runs start longest first; mean, and high end in brackets):

| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours (hi) |
|---|---|---|---|---|---|
| 16 threads each | 14 d (49 d) | 7 d (25 d) | 4 d (21 d) | 4 d (21 d) | 166,237 (605,489) |
| 8 threads each | 11 d (35 d) | 6 d (29 d) | 6 d (29 d) | 6 d (29 d) | 132,989 (423,842) |
| 4 threads each | 11 d (46 d) | 11 d (46 d) | 11 d (46 d) | 11 d (46 d) | 116,366 (333,019) |
| mixed: 16 for the network planners and SAASBO, 4 for the rest | 13 d (48 d) | 7 d (26 d) | 4 d (21 d) | 4 d (21 d) | 159,281 (575,731) |

## The check asked for

Year 5 for the eight model-based methods over 30 seeds at 16 threads, from `costs_y5.md`'s ORC column: the sum of its eight mean wall hours (1,841 h) times 16 cores times 30 seeds is **883,872 core-hours**. That confirms the estimate of about 880,000. At the column's high end it is 3,592,368. This file's own model, which leaves out the engine and each link's restore and save, gives 828,960 for the same runs.

The whole ORC share adds the 28 screened `gpbo7` runs and the first wave's 20 runs from the gate on: **913,209 core-hours** at 16 threads (high end 3,974,983). If every run had one thread it would be 570,756 (high end 1,739,056), with runs 10 times longer.

