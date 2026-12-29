# P3 without the engine tests: the benchmark before and after

**Every number here is simulated.** Before: the benchmark as reported at byu-vcl `394e5fa` ([`before-394e5fa/`](before-394e5fa/)). After: the current benchmark ([`runs/runs.jsonl`](runs/runs.jsonl)), in which P3-fuelnozzle's 96 campaigns were rerun at `b88bf82` with thread 3 at DAL `0270678` (PR 590). There P3-T09, the engine tests, is gone, and P3-T10 depends on the component and material rows (DAL PR 629, `market/synthesis/CONSISTENCY.md`, C10). The checks are those of `394e5fa`, on the round 6 engine, over 1,826 days with no stopping rule, heteroscedastic noise and common random numbers across arms. The other five parts' 480 campaigns are carried over unchanged: thread 3's rows for them are the same at both commits as far as the twin reads them (P6-M01 is reworded). The parts are valued with thread 1 at DAL `1fa0c42` after and `8d87766` before; only P2's value of a month differs, $162,506 → $148,339 (C11), and no campaign reads it.

The rerun ran on another kind of CPU than `394e5fa`, so P3 was also run on the old matrix on the same runner (the control, [`runs/p3_control_a92010e.jsonl`](runs/p3_control_a92010e.jsonl), at `7e6c2d8`). The control against the after is the engine row alone; the control against the before is the machine. See the [README](README.md#the-p3-rerun-without-the-engine-tests). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate.

## Days to G4 and G5 on P3: before, control and after

**G4 (part qualified)**

| P3-fuelnozzle, G4 | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| before: `394e5fa` (Xeon 6975P-C), thread 3 at `a92010e` | **1,265** (964-not reached; 17/24) | **not reached** (1,000-not reached; 11/24) | **1,259** (1,074-not reached; 17/24) | **not reached** (not reached; 0/24) |
| control: this runner (EPYC 7763), thread 3 at `a92010e` | **1,226** (943-not reached; 16/24) | **not reached** (1,000-not reached; 11/24) | **1,259** (1,074-not reached; 17/24) | **not reached** (not reached; 0/24) |
| after: this runner, thread 3 at `0270678` | **1,168** (744-1,427; 20/24) | **1,185** (833-not reached; 17/24) | **1,190** (963-not reached; 17/24) | **not reached** (not reached; 0/24) |
| change, after minus before | -97 (17/24 → 20/24) | now reached (11/24 → 17/24) | -68 (17/24 → 17/24) | both not reached (0/24 → 0/24) |
| the engine row: after minus control | -58 (16/24 → 20/24) | now reached (11/24 → 17/24) | -68 (17/24 → 17/24) | both not reached (0/24 → 0/24) |
| the machine: control minus before | -39 (17/24 → 16/24) | both not reached (11/24 → 11/24) | +0 (17/24 → 17/24) | both not reached (0/24 → 0/24) |

**G5 (approved for flight or service)**

| P3-fuelnozzle, G5 | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| before: `394e5fa` (Xeon 6975P-C), thread 3 at `a92010e` | **1,365** (1,048-not reached; 17/24) | **not reached** (1,089-not reached; 11/24) | **1,327** (1,172-not reached; 17/24) | **not reached** (not reached; 0/24) |
| control: this runner (EPYC 7763), thread 3 at `a92010e` | **1,333** (1,038-not reached; 16/24) | **not reached** (1,089-not reached; 11/24) | **1,327** (1,172-not reached; 16/24) | **not reached** (not reached; 0/24) |
| after: this runner, thread 3 at `0270678` | **1,251** (840-1,551; 20/24) | **1,287** (936-not reached; 17/24) | **1,279** (1,039-not reached; 17/24) | **not reached** (not reached; 0/24) |
| change, after minus before | -114 (17/24 → 20/24) | now reached (11/24 → 17/24) | -48 (17/24 → 17/24) | both not reached (0/24 → 0/24) |
| the engine row: after minus control | -82 (16/24 → 20/24) | now reached (11/24 → 17/24) | -48 (16/24 → 17/24) | both not reached (0/24 → 0/24) |
| the machine: control minus before | -32 (17/24 → 16/24) | both not reached (11/24 → 11/24) | +0 (17/24 → 16/24) | both not reached (0/24 → 0/24) |

## Where the change acts

### The machine: the old matrix on this runner against `394e5fa`

Both read thread 3 at `a92010e`; only the CPU differs. The twin's pin asks for AVX-512 kernels (`twin/repro.py`); this runner has none, so numpy, OpenBLAS and torch choose their own, and a sum can differ in its last bit. A near-tie in an optimizer's ranking can then go the other way, and the search takes another path from that day on. The conventional lab's rules and the truth use Python's `math`, so they cannot move.

| Arm | campaigns | identical to `394e5fa` | the same up to the first G3 verdict, parted after it | parted before the first G3 verdict | day the search first parts, median (range) |
|---|---|---|---|---|---|
| pKGFN (vertical lab) | 24 | 0 | 2 | 22 | 561 (433-1,671) |
| BOFN (vertical lab) | 24 | 19 | 2 | 3 | 407 (368-591) |
| standard GP (vertical lab) | 24 | 23 | 0 | 1 | 202 (202-202) |
| conventional lab | 24 | 24 | 0 | 0 | - |

### The engine row: the new matrix against the old, both on this runner

P3-T09 took 120-365 days and $2M-$20M at thread 3's low and high; at the seeds' paces, 121-317 days (median 171). It sat between a program's design values (G3) and its qualification (G4). A program's gate events are all booked when it starts, and G4's and G5's come after G3's, so on one machine every P3 campaign should repeat the control up to its first G3 verdict, pass or fail. A program whose G4 verdict is the same should then reach G4 and G5 exactly that many days sooner. The verdict need not be the same: the twin draws the qualification unit's scatter from the measurement stream that discovery's coupons and bars also use (`truth.qualification`), so a G4 that comes sooner takes another draw, as a different unit would. And a program whose design values fail at G3 stops there, but the G4 and G5 events booked for it still fire, now on other days, and in the vertical lab every event wakes the policy; so a campaign can also part from the control after a failed G3 (the record keeps no day for a failed G3, so its program's G2 stands in). Each campaign, by what happened at its first G3 verdict and its first G4:

| Campaign | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab | all |
|---|---|---|---|---|---|
| identical | 0 | 4 | 3 | 24 | 31 |
| first G4 passed in both | 10 | 9 | 11 | 0 | 30 |
| first G4 failed in both | 5 | 2 | 1 | 0 | 8 |
| first G4 verdict redrawn: pass → fail | 4 | 2 | 5 | 0 | 11 |
| first G4 verdict redrawn: fail → pass | 4 | 6 | 2 | 0 | 12 |
| first G4 now inside the horizon (pass) | 0 | 1 | 1 | 0 | 2 |
| first G4 now inside the horizon (fail) | 0 | 0 | 1 | 0 | 1 |
| parted after a failed G3 | 1 | 0 | 0 | 0 | 1 |
| total | 24 | 24 | 24 | 24 | 96 |

**Timing.** 0 of 96 campaigns differ from the control before their first G3 verdict. In the 30 whose first program passed G4 in both, G4 came exactly the row's duration sooner in 30, and G5 in 29 of the 29 that reached G5 in both (to 0.02 day; the records keep two decimals). In 1 more, G5 had fallen past the horizon with the row and now comes inside it:

| Arm | campaigns | days sooner at G4, median (range) | at G5 |
|---|---|---|---|
| pKGFN (vertical lab) | 10 | 175 (133-317) | 175 (133-317) |
| BOFN (vertical lab) | 9 | 139 (121-282) | 139 (121-282) |
| standard GP (vertical lab) | 11 | 160 (121-317) | 149 (121-236) |
| conventional lab | 0 | - | - |

**Verdicts.** Every G4 verdict reached within the five years, all programs counted (a program whose G3 fails gets none):

| Arm | before: pass / fail | control: pass / fail | after: pass / fail | programs whose G4 fell past the horizon: before, control, after |
|---|---|---|---|---|
| pKGFN (vertical lab) | 17 / 8 | 16 / 11 | 20 / 12 | 4, 3, 0 |
| BOFN (vertical lab) | 11 / 11 | 11 / 10 | 17 / 5 | 3, 4, 1 |
| standard GP (vertical lab) | 17 / 3 | 17 / 3 | 17 / 8 | 4, 4, 3 |
| conventional lab | 0 / 0 | 0 / 0 | 0 / 0 | 0, 0, 0 |

**Against DAL PR 629's estimate (C10).** C10 kept `394e5fa`'s verdicts and took the row's duration off each campaign that reached G4, which is exact where a campaign's first program qualified and otherwise an upper bound on its days, since a campaign whose earlier program failed would also start its next candidate sooner. The same estimate from the control, and the rerun, which draws the verdicts again:

| G4, median seed (seeds reaching it) | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| before (`394e5fa`) | 1,265 (17/24) | not reached (11/24) | 1,259 (17/24) | not reached (0/24) |
| C10's estimate: before less the row | 1,100 (17/24) | not reached (11/24) | 1,122 (17/24) | not reached (0/24) |
| control (this runner, `a92010e`) | 1,226 (16/24) | not reached (11/24) | 1,259 (17/24) | not reached (0/24) |
| control less the row, verdicts kept | 1,053 (16/24) | not reached (11/24) | 1,122 (17/24) | not reached (0/24) |
| after (this runner, `0270678`) | 1,168 (20/24) | 1,185 (17/24) | 1,190 (17/24) | not reached (0/24) |

| G5, median seed (seeds reaching it) | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| before (`394e5fa`) | 1,365 (17/24) | not reached (11/24) | 1,327 (17/24) | not reached (0/24) |
| C10's estimate: before less the row | 1,185 (17/24) | not reached (11/24) | 1,190 (17/24) | not reached (0/24) |
| control (this runner, `a92010e`) | 1,333 (16/24) | not reached (11/24) | 1,327 (16/24) | not reached (0/24) |
| control less the row, verdicts kept | 1,121 (16/24) | not reached (11/24) | 1,190 (16/24) | not reached (0/24) |
| after (this runner, `0270678`) | 1,251 (20/24) | 1,287 (17/24) | 1,279 (17/24) | not reached (0/24) |

<details><summary>Campaign by campaign</summary>

Days to G4 and G5 in the control → after, the engine row's duration at the seed's pace, each program's G4 verdict in order (p pass, f fail, h past the horizon), and the class above. The last column compares the control with `394e5fa`.

| Arm | Seed | pace | row's days | G4 | G5 | verdicts, control → after | the engine row | the machine |
|---|---|---|---|---|---|---|---|---|
| pKGFN | 0 | 0.705 | 263 | not reached → not reached | not reached → not reached | f → f | first G4 failed in both | differs before its first G3 |
| pKGFN | 1 | 0.273 | 163 | 861 → 698 | 942 → 779 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 2 | 0.122 | 137 | 956 → 819 | 1,025 → 887 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 3 | 0.874 | 317 | 1,226 → 909 | 1,383 → 1,066 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 4 | 0.607 | 236 | 1,454 → not reached | 1,571 → not reached | p → ff | first G4 verdict redrawn: pass → fail | differs before its first G3 |
| pKGFN | 5 | 0.627 | 241 | 1,225 → 984 | 1,344 → 1,103 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 6 | 0.069 | 130 | not reached → 1,406 | not reached → 1,470 | ff → fp | first G4 failed in both | differs before its first G3 |
| pKGFN | 7 | 0.398 | 187 | 1,027 → 840 | 1,120 → 933 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 8 | 0.307 | 169 | not reached → not reached | not reached → not reached | f → ff | parted after a failed G3 | differs before its first G3 |
| pKGFN | 9 | 0.857 | 311 | not reached → 1,391 | not reached → 1,545 | f → p | first G4 verdict redrawn: fail → pass | differs before its first G3 |
| pKGFN | 10 | 0.569 | 226 | 938 → 712 | 1,050 → 824 | p → p | first G4 passed in both | first G4 passed in both |
| pKGFN | 11 | 0.449 | 198 | 944 → 746 | 1,042 → 845 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 12 | 0.330 | 173 | 802 → 1,281 | 888 → 1,367 | p → fp | first G4 verdict redrawn: pass → fail | first G4 verdict redrawn: fail → pass |
| pKGFN | 13 | 0.135 | 139 | 862 → 723 | 932 → 792 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 14 | 0.769 | 282 | not reached → 1,513 | not reached → 1,653 | fh → fp | first G4 failed in both | differs before its first G3 |
| pKGFN | 15 | 0.094 | 133 | 868 → 735 | 935 → 801 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 16 | 0.411 | 189 | not reached → 1,212 | not reached → 1,306 | fh → p | first G4 verdict redrawn: fail → pass | differs before its first G3 |
| pKGFN | 17 | 0.273 | 163 | 878 → 715 | 959 → 796 | p → p | first G4 passed in both | differs before its first G3 |
| pKGFN | 18 | 0.009 | 121 | 1,151 → 1,337 | 1,211 → 1,398 | p → fp | first G4 verdict redrawn: pass → fail | differs before its first G3 |
| pKGFN | 19 | 0.068 | 129 | 1,256 → 616 | 1,321 → 680 | fp → p | first G4 verdict redrawn: fail → pass | differs before its first G3 |
| pKGFN | 20 | 0.030 | 124 | 1,200 → 1,392 | 1,262 → 1,454 | p → fp | first G4 verdict redrawn: pass → fail | differs before its first G3 |
| pKGFN | 21 | 0.257 | 160 | not reached → 1,490 | not reached → 1,570 | fh → fp | first G4 failed in both | differs before its first G3 |
| pKGFN | 22 | 0.395 | 186 | not reached → not reached | not reached → not reached | f → f | first G4 failed in both | differs before its first G3 |
| pKGFN | 23 | 0.169 | 145 | 1,709 → 1,124 | 1,782 → 1,196 | fp → p | first G4 verdict redrawn: fail → pass | differs before its first G3 |
| BOFN | 0 | 0.705 | 263 | not reached → not reached | not reached → not reached | f → ff | first G4 failed in both | identical |
| BOFN | 1 | 0.273 | 163 | 1,567 → not reached | 1,648 → not reached | p → f | first G4 verdict redrawn: pass → fail | identical |
| BOFN | 2 | 0.122 | 137 | 810 → 673 | 879 → 741 | p → p | first G4 passed in both | identical |
| BOFN | 3 | 0.874 | 317 | not reached → 1,070 | not reached → 1,227 | f → p | first G4 verdict redrawn: fail → pass | identical |
| BOFN | 4 | 0.607 | 236 | 1,068 → 833 | 1,185 → 949 | p → p | first G4 passed in both | identical |
| BOFN | 5 | 0.627 | 241 | not reached → not reached | not reached → not reached | - → - | identical | differs before its first G3 |
| BOFN | 6 | 0.069 | 130 | not reached → not reached | not reached → not reached | h → h | identical | differs before its first G3 |
| BOFN | 7 | 0.398 | 187 | not reached → 1,660 | not reached → 1,753 | f → fp | first G4 failed in both | first G4 failed in both |
| BOFN | 8 | 0.307 | 169 | 667 → 499 | 752 → 583 | p → p | first G4 passed in both | differs before its first G3 |
| BOFN | 9 | 0.857 | 311 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| BOFN | 10 | 0.569 | 226 | 1,086 → 860 | 1,198 → 972 | p → p | first G4 passed in both | identical |
| BOFN | 11 | 0.449 | 198 | 1,014 → not reached | 1,112 → not reached | p → f | first G4 verdict redrawn: pass → fail | first G4 passed in both |
| BOFN | 12 | 0.330 | 173 | not reached → 1,347 | not reached → 1,433 | f → p | first G4 verdict redrawn: fail → pass | identical |
| BOFN | 13 | 0.135 | 139 | 799 → 660 | 869 → 729 | p → p | first G4 passed in both | identical |
| BOFN | 14 | 0.769 | 282 | 1,632 → 1,349 | 1,771 → 1,489 | p → p | first G4 passed in both | identical |
| BOFN | 15 | 0.094 | 133 | not reached → 890 | not reached → 956 | ff → p | first G4 verdict redrawn: fail → pass | identical |
| BOFN | 16 | 0.411 | 189 | not reached → 1,253 | not reached → 1,347 | fh → p | first G4 verdict redrawn: fail → pass | identical |
| BOFN | 17 | 0.273 | 163 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| BOFN | 18 | 0.009 | 121 | 658 → 536 | 718 → 597 | p → p | first G4 passed in both | identical |
| BOFN | 19 | 0.068 | 129 | 721 → 592 | 786 → 656 | p → p | first G4 passed in both | identical |
| BOFN | 20 | 0.030 | 124 | 957 → 833 | 1,019 → 895 | p → p | first G4 passed in both | identical |
| BOFN | 21 | 0.257 | 160 | not reached → 1,054 | not reached → 1,133 | ff → p | first G4 verdict redrawn: fail → pass | identical |
| BOFN | 22 | 0.395 | 186 | not reached → 1,116 | not reached → 1,209 | fh → p | first G4 verdict redrawn: fail → pass | identical |
| BOFN | 23 | 0.169 | 145 | not reached → 1,750 | not reached → 1,822 | h → p | first G4 now inside the horizon (pass) | identical |
| standard GP | 0 | 0.705 | 263 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| standard GP | 1 | 0.273 | 163 | not reached → 1,481 | not reached → 1,562 | f → p | first G4 verdict redrawn: fail → pass | identical |
| standard GP | 2 | 0.122 | 137 | 885 → 748 | 954 → 816 | p → p | first G4 passed in both | identical |
| standard GP | 3 | 0.874 | 317 | 1,673 → 1,356 | not reached → 1,513 | p → p | first G4 passed in both | differs before its first G3 |
| standard GP | 4 | 0.607 | 236 | 1,065 → 830 | 1,182 → 946 | p → p | first G4 passed in both | identical |
| standard GP | 5 | 0.627 | 241 | not reached → 1,250 | not reached → 1,369 | fh → fp | first G4 failed in both | identical |
| standard GP | 6 | 0.069 | 130 | 1,077 → 1,225 | 1,141 → 1,290 | p → fp | first G4 verdict redrawn: pass → fail | identical |
| standard GP | 7 | 0.398 | 187 | 1,199 → not reached | 1,292 → not reached | p → fh | first G4 verdict redrawn: pass → fail | identical |
| standard GP | 8 | 0.307 | 169 | 1,527 → not reached | 1,611 → not reached | p → f | first G4 verdict redrawn: pass → fail | identical |
| standard GP | 9 | 0.857 | 311 | not reached → not reached | not reached → not reached | h → h | identical | identical |
| standard GP | 10 | 0.569 | 226 | 1,381 → 1,155 | 1,493 → 1,267 | p → p | first G4 passed in both | identical |
| standard GP | 11 | 0.449 | 198 | 1,643 → 875 | 1,741 → 974 | fp → p | first G4 verdict redrawn: fail → pass | identical |
| standard GP | 12 | 0.330 | 173 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| standard GP | 13 | 0.135 | 139 | 1,271 → not reached | 1,341 → not reached | p → ffh | first G4 verdict redrawn: pass → fail | identical |
| standard GP | 14 | 0.769 | 282 | not reached → not reached | not reached → not reached | h → f | first G4 now inside the horizon (fail) | identical |
| standard GP | 15 | 0.094 | 133 | 1,246 → 1,113 | 1,313 → 1,179 | p → p | first G4 passed in both | identical |
| standard GP | 16 | 0.411 | 189 | not reached → 1,647 | not reached → 1,741 | h → p | first G4 now inside the horizon (pass) | identical |
| standard GP | 17 | 0.273 | 163 | 1,134 → 971 | 1,215 → 1,052 | p → p | first G4 passed in both | identical |
| standard GP | 18 | 0.009 | 121 | 579 → 457 | 639 → 518 | p → p | first G4 passed in both | identical |
| standard GP | 19 | 0.068 | 129 | 1,225 → 1,096 | 1,290 → 1,160 | p → p | first G4 passed in both | identical |
| standard GP | 20 | 0.030 | 124 | 1,063 → 939 | 1,125 → 1,001 | p → p | first G4 passed in both | identical |
| standard GP | 21 | 0.257 | 160 | 1,189 → 1,029 | 1,268 → 1,109 | p → p | first G4 passed in both | identical |
| standard GP | 22 | 0.395 | 186 | 997 → 811 | 1,090 → 904 | p → p | first G4 passed in both | identical |
| standard GP | 23 | 0.169 | 145 | 827 → 1,072 | 900 → 1,144 | p → fp | first G4 verdict redrawn: pass → fail | identical |
| conventional lab | 0 | 0.705 | 263 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 1 | 0.273 | 163 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 2 | 0.122 | 137 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 3 | 0.874 | 317 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 4 | 0.607 | 236 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 5 | 0.627 | 241 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 6 | 0.069 | 130 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 7 | 0.398 | 187 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 8 | 0.307 | 169 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 9 | 0.857 | 311 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 10 | 0.569 | 226 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 11 | 0.449 | 198 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 12 | 0.330 | 173 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 13 | 0.135 | 139 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 14 | 0.769 | 282 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 15 | 0.094 | 133 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 16 | 0.411 | 189 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 17 | 0.273 | 163 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 18 | 0.009 | 121 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 19 | 0.068 | 129 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 20 | 0.030 | 124 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 21 | 0.257 | 160 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 22 | 0.395 | 186 | not reached → not reached | not reached → not reached | - → - | identical | identical |
| conventional lab | 23 | 0.169 | 145 | not reached → not reached | not reached → not reached | - → - | identical | identical |

</details>

## pKGFN against the other optimizers on P3, seed by seed

The arms share each seed's random numbers, so two arms are best compared seed by seed. A cell is the median over the seeds of pKGFN's days minus the other arm's (negative: pKGFN sooner) in bold, then a 90 % bootstrap interval for that median (4,000 resamples of the seeds) and the seeds in which pKGFN was sooner. A seed that misses the gate counts at the horizon (day 1,826), so a difference involving a miss is a bound. Before is `394e5fa`; the second table sets the control (before) against the after, both on this runner.

**G4 (part qualified), `394e5fa` → after**

| Part | pKGFN - BOFN, before | pKGFN - BOFN, after | pKGFN - standard GP, before | pKGFN - standard GP, after |
|---|---|---|---|---|
| P3-fuelnozzle | **-35** (-439 to +12; sooner in 12/24) | **-54** (-291 to +104; sooner in 13/24) | **+0** (-237 to +106; sooner in 11/24) | **-261** (-435 to +26; sooner in 14/24) |

**G4 (part qualified), control → after**

| Part | pKGFN - BOFN, before | pKGFN - BOFN, after | pKGFN - standard GP, before | pKGFN - standard GP, after |
|---|---|---|---|---|
| P3-fuelnozzle | **+0** (-132 to +32; sooner in 10/24) | **-54** (-291 to +104; sooner in 13/24) | **+0** (-276 to +104; sooner in 10/24) | **-261** (-435 to +26; sooner in 14/24) |

**G5 (approved for flight or service), `394e5fa` → after**

| Part | pKGFN - BOFN, before | pKGFN - BOFN, after | pKGFN - standard GP, before | pKGFN - standard GP, after |
|---|---|---|---|---|
| P3-fuelnozzle | **-35** (-309 to +12; sooner in 12/24) | **-54** (-221 to +104; sooner in 13/24) | **+0** (-230 to +106; sooner in 11/24) | **-214** (-407 to +26; sooner in 14/24) |

**G5 (approved for flight or service), control → after**

| Part | pKGFN - BOFN, before | pKGFN - BOFN, after | pKGFN - standard GP, before | pKGFN - standard GP, after |
|---|---|---|---|---|
| P3-fuelnozzle | **+0** (-109 to +27; sooner in 10/24) | **-54** (-221 to +104; sooner in 13/24) | **+0** (-276 to +104; sooner in 10/24) | **-214** (-407 to +26; sooner in 14/24) |

## Across arms, and the value of the speed-up

### Benchmark across arms: the median part at every gate (before: 394e5fa, P2 at $162,506 a month)

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 119 (6/6) | 264 (6/6) | 371 (6/6) | 389 (6/6) | 479 (6/6) | 520 (6/6) | 564 (6/6) | 766 (6/6) |
| BOFN (vertical lab) | 137 (6/6) | 264 (6/6) | 354 (6/6) | 375 (6/6) | 442 (6/6) | 473 (6/6) | 523 (5/6) | 736 (5/6) |
| standard GP (vertical lab) | 143 (6/6) | 273 (6/6) | 369 (6/6) | 389 (6/6) | 495 (6/6) | 529 (6/6) | 576 (6/6) | 779 (6/6) |
| conventional lab | 184 (6/6) | 395 (5/6) | 517 (5/6) | 666 (5/6) | 746 (5/6) | 864 (4/6) | 1,109 (4/6) | 1,435 (4/6) |

### What the speed is worth (before: 394e5fa, P2 at $162,506 a month)

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 136/144 | 131/144 | 1.33x (n=4) | 1.29x (n=4) | >= $27.5M | >= $26.6M | $1,046k | $542k |
| BOFN (vertical lab) | 127/144 | 123/144 | 1.37x (n=4) | 1.34x (n=4) | >= $19.3M | >= $20.2M | $843k | $465k |
| standard GP (vertical lab) | 134/144 | 130/144 | 1.27x (n=4) | 1.25x (n=4) | >= $25.6M | >= $25.7M | $1,008k | $483k |
| conventional lab | 86/144 | 81/144 | - | - | - | - | $366k | $257k |


### Benchmark across arms: the median part at every gate (after: P3 rerun, P2 at $148,339 a month)

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 119 (6/6) | 264 (6/6) | 371 (6/6) | 389 (6/6) | 479 (6/6) | 520 (6/6) | 564 (6/6) | 766 (6/6) |
| BOFN (vertical lab) | 137 (6/6) | 264 (6/6) | 354 (6/6) | 375 (6/6) | 442 (6/6) | 473 (6/6) | 523 (6/6) | 736 (6/6) |
| standard GP (vertical lab) | 143 (6/6) | 273 (6/6) | 369 (6/6) | 389 (6/6) | 495 (6/6) | 529 (6/6) | 576 (6/6) | 779 (6/6) |
| conventional lab | 184 (6/6) | 395 (5/6) | 517 (5/6) | 666 (5/6) | 746 (5/6) | 864 (4/6) | 1,109 (4/6) | 1,435 (4/6) |

### What the speed is worth (after: P3 rerun, P2 at $148,339 a month)

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 139/144 | 134/144 | 1.33x (n=4) | 1.29x (n=4) | >= $28.8M | >= $28.2M | $1,046k | $542k |
| BOFN (vertical lab) | 133/144 | 129/144 | 1.37x (n=4) | 1.34x (n=4) | >= $28.2M | >= $27.7M | $843k | $465k |
| standard GP (vertical lab) | 134/144 | 130/144 | 1.27x (n=4) | 1.25x (n=4) | >= $26.5M | >= $26.3M | $1,008k | $483k |
| conventional lab | 86/144 | 81/144 | - | - | - | - | $366k | $257k |


### What moved the value of reaching a gate sooner

The change in the value of reaching the gate sooner than the conventional lab (after minus before), part by part. P2's comes from its value of a month alone, since its days did not move; P3's is split into the machine's share (control minus before) and the engine row's (after minus control). A total marked >= is a lower bound, because the conventional lab's median seed misses the horizon on at least one part.

| Arm | Gate | before | P2: value of a month | P3: the machine | P3: the engine row | the other four parts | after |
|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | G4 | >= $27.5M | -$50k | +$550k | +$817k | 0 | >= $28.8M |
| pKGFN (vertical lab) | G5 | >= $26.6M | -$58k | +$452k | +$1.2M | 0 | >= $28.2M |
| BOFN (vertical lab) | G4 | >= $19.3M | -$83k | 0 | +$9.0M | 0 | >= $28.2M |
| BOFN (vertical lab) | G5 | >= $20.2M | -$100k | 0 | +$7.6M | 0 | >= $27.7M |
| standard GP (vertical lab) | G4 | >= $25.6M | -$57k | 0 | +$963k | 0 | >= $26.5M |
| standard GP (vertical lab) | G5 | >= $25.7M | -$70k | 0 | +$677k | 0 | >= $26.3M |

## Which campaigns the rerun carried over

The other five parts' campaigns are the same lines in both files.

A campaign counts as reproduced when its gate days, counts and spend are identical in both files.

| Part | What changed | Campaigns in both | Identical | Arms with any difference |
|---|---|---|---|---|
| P1-injector | not rerun | 96 | 96 | - |
| P2-tank | not rerun | 96 | 96 | - |
| P4-pylonbracket | not rerun | 96 | 96 | - |
| P5-kickbracket | not rerun | 96 | 96 | - |
| P6-horn | not rerun | 96 | 96 | - |

## Every gate of P3, median seed: before → control → after

D3 and G1-G5 come from the one program that got furthest, so a redrawn G4 verdict moves D3-G3 too: a campaign whose first program now fails reports its second program's first article and design values.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | design values failed (median) |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 208 → 208 → 208 (24 → 24 → 24) | 335 → 335 → 335 (24 → 24 → 24) | 623 → 662 → 844 (24 → 24 → 24) | 668 → 699 → 877 (24 → 24 → 24) | 850 → 853 → 1,037 (24 → 24 → 24) | 881 → 884 → 1,069 (24 → 24 → 24) | 1,265 → 1,226 → 1,168 (17 → 16 → 20) | 1,365 → 1,333 → 1,251 (17 → 16 → 20) | 0 → 0 → 0 |
| BOFN (vertical lab) | 197 → 197 → 197 (24 → 24 → 24) | 380 → 380 → 380 (24 → 24 → 24) | 711 → 711 → 711 (24 → 24 → 24) | 756 → 756 → 756 (24 → 24 → 24) | 918 → 918 → 918 (23 → 24 → 24) | 953 → 953 → 953 (21 → 21 → 21) | not reached → not reached → 1,185 (11 → 11 → 17) | not reached → not reached → 1,287 (11 → 11 → 17) | 0 → 0 → 0 |
| standard GP (vertical lab) | 202 → 202 → 202 (24 → 24 → 24) | 457 → 457 → 457 (24 → 24 → 24) | 760 → 802 → 837 (24 → 24 → 24) | 792 → 841 → 880 (24 → 24 → 24) | 993 → 1,000 → 1,011 (24 → 24 → 24) | 1,030 → 1,030 → 1,038 (22 → 22 → 22) | 1,259 → 1,259 → 1,190 (17 → 17 → 17) | 1,327 → 1,327 → 1,279 (17 → 16 → 17) | 1 → 1 → 1 |
| conventional lab | 204 → 204 → 204 (24 → 24 → 24) | not reached → not reached → not reached (10 → 10 → 10) | not reached → not reached → not reached (4 → 4 → 4) | not reached → not reached → not reached (2 → 2 → 2) | not reached → not reached → not reached (1 → 1 → 1) | not reached → not reached → not reached (0 → 0 → 0) | not reached → not reached → not reached (0 → 0 → 0) | not reached → not reached → not reached (0 → 0 → 0) | 0 → 0 → 0 |

