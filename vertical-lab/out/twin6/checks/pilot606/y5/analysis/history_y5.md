# What the twin's runs so far say about years 2 to 5 (generated; simulated)

Written by [`history_y5.py`](history_y5.py) from the pilot's 120 one-year runs and the older five-year grid in `out/twin6/runs/`. Read only; no twin was run. Everything is simulated.

## 1. The pilot's year 1, in quarters (all methods pooled; old noise handling)

| Lab | Campaign | Runs | Tests of new alloys per quarter (mean) | In the year: mean [range] | Direct spend at day 0 / 91 / 182 / 273 / 365, $k (mean) | Largest by day 365, $k (run) | Spend rate in the last quarter, $k a year: mean / largest | Model runs with a first model decision by day 365 | First decision: median [range], day |
|---|---|---|---|---|---|---|---|---|---|
| automated | flaime_al | 56 | 0.9 / 9.5 / 125.1 / 232.2 | 367.7 [40, 649] | 467 / 474 / 498 / 698 / 938 | 1,317 (`vertical_random_filtered_s4`) | 951 / 2,040 | 40 of 40 | 119 [67, 209] |
| automated | onr_cu | 56 | 0.0 / 0.2 / 3.1 / 30.3 | 33.5 [0, 78] | 1,341 / 1,342 / 1,344 / 1,354 / 1,448 | 1,534 (`vertical_gpbo7_ei_s4`) | 376 / 714 | 35 of 40 | 271 [226, 362] |
| conventional | flaime_al | 64 | 0.9 / 9.4 / 15.2 / 18.7 | 44.2 [9, 81] | 83 / 103 / 136 / 174 / 219 | 267 (`conventional_bofn7_s3`) | 178 / 240 | 48 of 48 | 108 [61, 239] |
| conventional | onr_cu | 64 | 0.0 / 0.0 / 0.8 / 0.7 | 1.5 [0, 4] | 91 / 98 / 128 / 148 / 164 | 211 (`conventional_gpbo7_score_s2`) | 64 / 205 | 16 of 48 | 292 [257, 365] |

Model runs: every method but the two random searches. A first model decision is the planner's `decisions` counter leaving 0 (`NAME.mem.jsonl.xz`).

Stage 0's year-1 runs with the new noise handling, first model decision by campaign (day):

- `vertical_bofn7_s0`: flaime_al 141, onr_cu 353
- `vertical_expert_s0`: no `decisions` counter (not a model-based planner)
- `vertical_gpbo7_cal_s0`: flaime_al 141, onr_cu 360
- `vertical_gpbo7_ei_s0`: flaime_al 141, onr_cu 357
- `vertical_gpbo7_ei_s1`: flaime_al 103, onr_cu 310
- `vertical_gpbo7_ei_s2`: flaime_al 107, onr_cu 355
- `vertical_gpbo7_ei_s3`: flaime_al 141, onr_cu 271
- `vertical_gpbo7_s0`: flaime_al 141, onr_cu 341
- `vertical_gpbo7_s1`: flaime_al 103, onr_cu 296
- `vertical_gpbo7_s2`: flaime_al 107, onr_cu 316
- `vertical_gpbo7_s3`: flaime_al 141, onr_cu 265
- `vertical_gpbo7_score_s0`: flaime_al 141, onr_cu 354
- `vertical_gpbo7_score_s1`: flaime_al 103, onr_cu 233
- `vertical_gpbo7_score_s2`: flaime_al 107, onr_cu 355
- `vertical_gpbo7_score_s3`: flaime_al 141, onr_cu 269
- `vertical_random_filtered_s0`: no `decisions` counter (not a model-based planner)
- `vertical_random_filtered_s1`: no `decisions` counter (not a model-based planner)
- `vertical_random_filtered_s2`: no `decisions` counter (not a model-based planner)
- `vertical_random_filtered_s3`: no `decisions` counter (not a model-based planner)
- `vertical_tiered_s0`: no `decisions` counter (not a model-based planner)

## 2. The older five-year grid, year by year (older engine and planners)

Means over seeds. Years run from day 0 to 365, 365 to 730, 730 to 1,096, 1,096 to 1,461 and 1,461 to 1,826. Direct spend is the campaign's ledger (stock, consumables, partners and services; the scale-up stages are a line of their own, outside it): first what was spent on day 0 (the opening stock), then each year after it. The largest cumulative spend includes day 0. Tests: tests of new alloys (a repeat counts). Lab: the lab's own capital, facility and labour in each year, outside the benchmark's dollars.

| Set | Lab | Planner | Runs | Aluminum: tests, years 1–5 | Aluminum: direct spend, $k, day 0; years 1–5 | Largest cumulative by day 730 / 1,096 / 1,826, $k | Aluminum: best at each year's end | Within 5 % / 2 % of the best known by year 5 | Copper: tests, years 1–5 | Copper: direct spend, $k, day 0; years 1–5 | Copper: best at each year's end | Lab: facility + labour, $k a year (years 1–5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arms | conventional | `bofn3` | 16 | 11 / 16 / 16 / 15 / 17 | 80; 83 / 70 / 74 / 78 / 80 | 270 / 356 / 559 | 0.671 / 0.787 / 0.804 / 0.813 / 0.818 | 10 / 2 of 16 | 1 / 2 / 1 / 1 / 1 | 91; 71 / 64 / 69 / 43 / 63 | 0.372 / 0.671 / 0.676 / 0.679 / 0.681 | 113 / 113 / 115 / 115 / 114 |
| arms | conventional | `fast` | 16 | 74 / 103 / 104 / 104 / 103 | 80; 163 / 198 / 200 / 206 / 211 | 460 / 671 / 1,094 | 0.754 / 0.761 / 0.766 / 0.769 / 0.774 | 2 / 0 of 16 | 2 / 4 / 5 / 5 / 4 | 91; 67 / 68 / 74 / 70 / 67 | 0.597 / 0.664 / 0.669 / 0.677 / 0.706 | 127 / 130 / 130 / 130 / 131 |
| arms | conventional | `pkgfn3` | 16 | 12 / 22 / 21 / 17 / 14 | 80; 82 / 81 / 82 / 74 / 71 | 289 / 398 / 558 | 0.616 / 0.796 / 0.810 / 0.819 / 0.822 | 7 / 3 of 16 | 1 / 2 / 1 / 1 / 1 | 91; 76 / 52 / 77 / 59 / 56 | 0.504 / 0.637 / 0.682 / 0.684 / 0.688 | 113 / 115 / 116 / 114 / 113 |
| arms | automated | `fast` | 16 | 344 / 581 / 561 / 573 / 559 | 455; 367 / 402 / 404 / 452 / 441 | 1,557 / 1,991 / 2,875 | 0.757 / 0.772 / 0.776 / 0.783 / 0.786 | 3 / 0 of 16 | 43 / 277 / 283 / 280 / 279 | 1,000; 593 / 1,183 / 1,303 / 1,207 / 1,312 | 0.706 / 0.733 / 0.746 / 0.747 / 0.750 | 805 / 679 / 677 / 678 / 677 |
| decade | conventional | `bofn3` | 12 | 11 / 15 / 16 / 16 / 18 | 80; 82 / 70 / 73 / 80 / 80 | 270 / 352 / 546 | 0.634 / 0.788 / 0.808 / 0.817 / 0.824 | 9 / 2 of 12 | 1 / 2 / 1 / 1 / 1 | 92; 71 / 76 / 54 / 49 / 57 | 0.355 / 0.681 / 0.685 / 0.688 / 0.688 | 113 / 113 / 114 / 115 / 114 |
| decade | conventional | `fast` | 12 | 73 / 104 / 104 / 103 / 104 | 80; 162 / 198 / 200 / 204 / 213 | 460 / 671 / 1,094 | 0.750 / 0.757 / 0.763 / 0.766 / 0.773 | 1 / 0 of 12 | 2 / 4 / 5 / 5 / 4 | 92; 71 / 68 / 74 / 67 / 67 | 0.575 / 0.659 / 0.664 / 0.670 / 0.709 | 127 / 130 / 131 / 130 / 131 |
| decade | conventional | `pkgfn3` | 12 | 12 / 21 / 19 / 18 / 15 | 80; 82 / 80 / 78 / 78 / 73 | 307 / 370 / 558 | 0.572 / 0.800 / 0.811 / 0.818 / 0.823 | 6 / 2 of 12 | 1 / 2 / 1 / 1 / 0 | 92; 76 / 40 / 66 / 62 / 60 | 0.515 / 0.688 / 0.691 / 0.692 / 0.692 | 112 / 114 / 115 / 114 / 113 |
| decade | automated | `fast` | 12 | 366 / 579 / 563 / 574 / 566 | 456; 403 / 382 / 403 / 450 / 439 | 1,557 / 1,991 / 2,875 | 0.749 / 0.769 / 0.774 / 0.782 / 0.787 | 3 / 0 of 12 | 38 / 274 / 284 / 282 / 279 | 1,001; 564 / 1,184 / 1,310 / 1,183 / 1,317 | 0.706 / 0.730 / 0.746 / 0.746 / 0.750 | 806 / 678 / 677 / 677 / 677 |
| g_arms | conventional | `bofn3` | 16 | 28 / 48 / 47 / 47 / 46 | 80; 120 / 157 / 168 / 173 / 178 | 436 / 624 / 1,040 | 0.783 / 0.819 / 0.827 / 0.837 / 0.838 | 12 / 8 of 16 | 1 / 2 / 2 / 1 / 2 | 91; 62 / 64 / 83 / 57 / 55 | 0.475 / 0.550 / 0.643 / 0.647 / 0.685 | 121 / 128 / 130 / 129 / 129 |
| g_arms | conventional | `expert` | 16 | 86 / 98 / 46 / 11 / 2 | 80; 169 / 188 / 87 / 22 / 3 | 457 / 668 / 925 | 0.670 / 0.746 / 0.761 / 0.761 / 0.762 | 1 / 0 of 16 | 1 / 6 / 5 / 6 / 5 | 91; 68 / 74 / 66 / 55 / 46 | 0.201 / 0.547 / 0.560 / 0.587 / 0.602 | 127 / 128 / 97 / 76 / 70 |
| g_arms | conventional | `pkgfn3` | 15 | 25 / 48 / 40 / 41 / 43 | 79; 116 / 150 / 150 / 150 / 170 | 397 / 588 / 1,025 | 0.787 / 0.809 / 0.822 / 0.825 / 0.827 | 12 / 1 of 15 | 2 / 3 / 2 / 1 / 1 | 92; 58 / 65 / 69 / 45 / 83 | 0.492 / 0.652 / 0.657 / 0.667 / 0.671 | 120 / 128 / 126 / 126 / 127 |
| g_arms | automated | `expert` | 16 | 128 / 118 / 12 / 0 / 0 | 463; 118 / 90 / 9 / 2 / 2 | 714 / 849 / 849 | 0.688 / 0.757 / 0.757 / 0.757 / 0.757 | 1 / 0 of 16 | 35 / 78 / 4 / 0 / 0 | 1,333; 110 / 199 / 13 / 7 / 5 | 0.561 / 0.673 / 0.673 / 0.673 / 0.673 | 768 / 575 / 553 / 551 / 551 |
| saas | conventional | `gpbo` | 16 | 26 / 44 / 40 / 34 / 36 | 80; 107 / 150 / 158 / 158 / 155 | 411 / 585 / 966 | 0.420 / 0.550 / 0.657 / 0.669 / 0.690 | 0 / 0 of 16 | 1 / 3 / 4 / 5 / 5 | 91; 72 / 66 / 26 / 38 / 36 | 0.067 / 0.313 / 0.463 / 0.594 / 0.651 | 119 / 123 / 118 / 118 / 117 |

### How the paired spread changed with the horizon (aluminum; a guide, older planners)

Root mean square over the pairs of the sd over seeds of the paired difference. W5 and W2: within 5 % and 2 % of the grid's best known alloy (0.8554), about PR 606's T91 and T94 on the pilot's seeds. Misses score the horizon and the lab's cap at it (below). The conventional pairs are the three planners of each set and `expert` against `fast`; the automated pair is `expert` against `fast`; lab against lab is each heuristic in the two labs.

| Pairs | Day | Pairs (seeds) | Cap, $k (automated / conventional) | B | Days to W5 | Days to W2 | Dollars to W5, $k | Dollars to W2, $k | Reached W5 (0/1) |
|---|---|---|---|---|---|---|---|---|---|
| conventional | 365 | 7 (16, 15, 15, 16, 16, 16, 16) | 1,200 / 300 | 0.178 | 56 | 30 | 52 | 26 | 0.36 |
| conventional | 730 | 7 (16, 15, 15, 16, 16, 16, 16) | 1,600 / 500 | 0.048 | 178 | 101 | 139 | 82 | 0.48 |
| conventional | 1096 | 7 (16, 15, 15, 16, 16, 16, 16) | 2,000 / 700 | 0.037 | 301 | 208 | 219 | 162 | 0.49 |
| conventional | 1826 | 7 (16, 15, 15, 16, 16, 16, 16) | 2,900 / 1,100 | 0.031 | 567 | 478 | 373 | 345 | 0.50 |
| automated | 365 | 1 (16) | 1,200 / 300 | 0.078 | 0 | 0 | 0 | 0 | 0.00 |
| automated | 730 | 1 (16) | 1,600 / 500 | 0.051 | 126 | 0 | 338 | 0 | 0.44 |
| automated | 1096 | 1 (16) | 2,000 / 700 | 0.047 | 288 | 0 | 507 | 0 | 0.44 |
| automated | 1826 | 1 (16) | 2,900 / 1,100 | 0.039 | 612 | 0 | 907 | 0 | 0.50 |
| lab against lab | 365 | 2 (16, 16) | 1,200 / 300 | 0.068 | 0 | 0 | 0 | 0 | 0.00 |
| lab against lab | 730 | 2 (16, 16) | 1,600 / 500 | 0.039 | 85 | 0 | 230 | 0 | 0.30 |
| lab against lab | 1096 | 2 (16, 16) | 2,000 / 700 | 0.028 | 201 | 0 | 442 | 0 | 0.35 |
| lab against lab | 1826 | 2 (16, 16) | 2,900 / 1,100 | 0.031 | 445 | 0 | 803 | 0 | 0.41 |

