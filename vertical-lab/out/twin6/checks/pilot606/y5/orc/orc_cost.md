# ORC's share of the five-year campaign: core-hours, GPU-hours and calendar time (2027-01-01; simulated, **projected**)

Written by `orc_cost.py` from `../cost/costs_y5.json` (one run's CPU-hours by readout, one thread: measured in year 1, projected past it, with `fit_max=1000` past the gate) and the job list's ORC runs. S(16), the speedup of 16 threads over one, is the draft's assumption (10, high end 7) until ORC's timing test measures it per method. Every number is a projection. Core-hours are cores held times hours; CPU-hours are one thread's.

## Year 5 for every method (288 runs)

| Method | Runs | CPU-h, all runs (hi) | Longest run, wall h at 16 threads (hi) | Core-hours at 1 / 4 / 8 / 16 threads a run (mean) | Core-hours at 16 threads (hi) | GPU-hours if ported (hi) |
|---|---|---|---|---|---|---|
| `gpbo7` | 64 | 63,776 (214,844) | 100 (480) | 63,776 / 71,430 / 81,634 / 102,042 | 491,073 | no port planned |
| `gpbo7_score` | 32 | 7,000 (17,413) | 22 (78) | 7,000 / 7,840 / 8,961 / 11,201 | 39,801 | no port planned |
| `gpbo7_ei` | 32 | 7,901 (19,812) | 25 (88) | 7,901 / 8,849 / 10,113 / 12,642 | 45,285 | no port planned |
| `gpbo7_cal` | 32 | 42,587 (83,637) | 133 (374) | 42,587 / 47,698 / 54,512 / 68,140 | 191,169 | no port planned |
| `saasbo7` | 32 | 83,558 (271,189) | 261 (1,211) | 83,558 / 93,585 / 106,954 / 133,693 | 619,862 | no port planned |
| `bofn7` | 32 | 155,233 (353,320) | 486 (1,578) | 155,233 / 173,861 / 198,698 / 248,372 | 807,590 | 6,209 (44,165) |
| `bofn7_noreuse` | 32 | 83,955 (191,503) | 263 (856) | 83,955 / 94,030 / 107,463 / 134,329 | 437,722 | 3,358 (23,938) |
| `pkgfn3_ga` | 32 | 155,233 (706,207) | 486 (3,155) | 155,233 / 173,861 / 198,698 / 248,372 | 1,614,188 | 6,209 (88,276) |
| **All** | 288 | 599,244 (1,857,926) | | **599,243** / **671,154** / **767,033** / **958,791** | **4,246,690** | |

Calendar time, from the first ORC job to the last run's end, if the campaign holds C cores at once (runs start longest first; mean, and high end in brackets):

| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours (hi) |
|---|---|---|---|---|---|
| 16 threads each | 78 d (346 d) | 40 d (174 d) | 20 d (132 d) | 20 d (132 d) | 958,791 (4,246,689) |
| 8 threads each | 63 d (244 d) | 32 d (184 d) | 32 d (184 d) | 32 d (184 d) | 767,033 (2,972,682) |
| 4 threads each | 57 d (289 d) | 57 d (289 d) | 57 d (289 d) | 57 d (289 d) | 671,153 (2,335,679) |
| mixed: 16 for the network planners and SAASBO, 4 for the rest | 77 d (326 d) | 42 d (167 d) | 22 d (132 d) | 20 d (132 d) | 900,583 (3,901,391) |

## Year 5, the network planners to year 3 (288 runs)

| Method | Runs | CPU-h, all runs (hi) | Longest run, wall h at 16 threads (hi) | Core-hours at 1 / 4 / 8 / 16 threads a run (mean) | Core-hours at 16 threads (hi) | GPU-hours if ported (hi) |
|---|---|---|---|---|---|---|
| `gpbo7` | 64 | 63,776 (214,844) | 100 (480) | 63,776 / 71,430 / 81,634 / 102,042 | 491,073 | no port planned |
| `gpbo7_score` | 32 | 7,000 (17,413) | 22 (78) | 7,000 / 7,840 / 8,961 / 11,201 | 39,801 | no port planned |
| `gpbo7_ei` | 32 | 7,901 (19,812) | 25 (88) | 7,901 / 8,849 / 10,113 / 12,642 | 45,285 | no port planned |
| `gpbo7_cal` | 32 | 42,587 (83,637) | 133 (374) | 42,587 / 47,698 / 54,512 / 68,140 | 191,169 | no port planned |
| `saasbo7` | 32 | 83,558 (271,189) | 261 (1,211) | 83,558 / 93,585 / 106,954 / 133,693 | 619,862 | no port planned |
| `bofn7` | 32 | 30,312 (56,457) | 95 (253) | 30,312 / 33,949 / 38,799 / 48,499 | 129,044 | 1,212 (7,057) |
| `bofn7_noreuse` | 32 | 16,428 (31,090) | 52 (140) | 16,428 / 18,399 / 21,028 / 26,284 | 71,062 | 657 (3,886) |
| `pkgfn3_ga` | 32 | 30,312 (112,714) | 95 (506) | 30,312 / 33,949 / 38,799 / 48,499 | 257,632 | 1,212 (14,089) |
| **All** | 288 | 281,875 (807,156) | | **281,874** / **315,699** / **360,800** / **451,000** | **1,844,928** | |

Calendar time, from the first ORC job to the last run's end, if the campaign holds C cores at once (runs start longest first; mean, and high end in brackets):

| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours (hi) |
|---|---|---|---|---|---|
| 16 threads each | 37 d (150 d) | 19 d (75 d) | 11 d (50 d) | 11 d (50 d) | 450,999 (1,844,928) |
| 8 threads each | 30 d (105 d) | 17 d (71 d) | 17 d (71 d) | 17 d (71 d) | 360,799 (1,291,449) |
| 4 threads each | 30 d (111 d) | 30 d (111 d) | 30 d (111 d) | 30 d (111 d) | 315,700 (1,014,710) |
| mixed: 16 for the network planners and SAASBO, 4 for the rest | 33 d (125 d) | 17 d (65 d) | 16 d (50 d) | 16 d (50 d) | 392,792 (1,499,630) |

## Year 3 for every method (288 runs)

| Method | Runs | CPU-h, all runs (hi) | Longest run, wall h at 16 threads (hi) | Core-hours at 1 / 4 / 8 / 16 threads a run (mean) | Core-hours at 16 threads (hi) | GPU-hours if ported (hi) |
|---|---|---|---|---|---|---|
| `gpbo7` | 64 | 11,332 (29,317) | 18 (66) | 11,332 / 12,692 / 14,505 / 18,132 | 67,009 | no port planned |
| `gpbo7_score` | 32 | 1,324 (2,607) | 4 (12) | 1,324 / 1,483 / 1,695 / 2,118 | 5,959 | no port planned |
| `gpbo7_ei` | 32 | 1,402 (2,796) | 4 (12) | 1,402 / 1,570 / 1,794 / 2,242 | 6,392 | no port planned |
| `gpbo7_cal` | 32 | 6,420 (11,141) | 20 (50) | 6,420 / 7,191 / 8,218 / 10,273 | 25,466 | no port planned |
| `saasbo7` | 32 | 12,829 (36,450) | 40 (163) | 12,829 / 14,369 / 16,422 / 20,527 | 83,315 | no port planned |
| `bofn7` | 32 | 30,312 (56,457) | 95 (253) | 30,312 / 33,949 / 38,799 / 48,499 | 129,044 | 1,212 (7,057) |
| `bofn7_noreuse` | 32 | 16,428 (31,090) | 52 (140) | 16,428 / 18,399 / 21,028 / 26,284 | 71,062 | 657 (3,886) |
| `pkgfn3_ga` | 32 | 30,312 (112,714) | 95 (506) | 30,312 / 33,949 / 38,799 / 48,499 | 257,632 | 1,212 (14,089) |
| **All** | 288 | 110,359 (282,572) | | **110,359** / **123,602** / **141,260** / **176,574** | **645,879** | |

Calendar time, from the first ORC job to the last run's end, if the campaign holds C cores at once (runs start longest first; mean, and high end in brackets):

| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours (hi) |
|---|---|---|---|---|---|
| 16 threads each | 14 d (53 d) | 7 d (26 d) | 4 d (21 d) | 4 d (21 d) | 176,574 (645,879) |
| 8 threads each | 12 d (37 d) | 6 d (30 d) | 6 d (30 d) | 6 d (30 d) | 141,259 (452,115) |
| 4 threads each | 11 d (46 d) | 11 d (46 d) | 11 d (46 d) | 11 d (46 d) | 123,602 (355,233) |
| mixed: 16 for the network planners and SAASBO, 4 for the rest | 14 d (50 d) | 8 d (27 d) | 4 d (21 d) | 4 d (21 d) | 166,744 (598,707) |

## The check asked for

Year 5 for the eight model-based methods over 30 seeds at 16 threads, from `costs_y5.md`'s ORC column: the sum of its eight mean wall hours (1,891 h) times 16 cores times 30 seeds is **907,680 core-hours**. That confirms the estimate of about 880,000. At the column's high end it is 3,725,904. This file's own model, which leaves out the engine and each link's restore and save, gives 851,856 for the same runs.

The whole ORC share adds the 28 screened `gpbo7` runs and the first wave's 20 runs from the gate on: **958,791 core-hours** at 16 threads (high end 4,246,690). If every run had one thread it would be 599,243 (high end 1,857,925), with runs 10 times longer.

## If approx1 finds harm: every fit exact

The same runs with every fit on all its rows, the planner's and the lab's own protocol's (`costs_y5.json`'s `cpu_h_exact`): **1,411,507 core-hours** at 16 threads (high end 5,872,551). At 1,024 cores, 16 threads a run: 58 days (239 at the high end); at 2,048: 29 (165). The methods without a model grow too, since the protocol's fits are exact: the automated lab's `random_uniform` 173 CPU-h (508), `random_filtered` 416 CPU-h (805), `tiered` 2 CPU-h (2), `expert` 5 CPU-h (9) to day 1,826, which is past a hosted chain's sensible length for the larger ones.

