# Stage 0: the noise fixes inside the planners, new against the pilot's version (paired)

Written by `paired_s0.py`. Each row pairs the same lab, planner, seed and horizon run twice under stage 0's job script and part 2's recommendation rule, with the planners' noise handling new (`noise=fixed`: V1 + V2 + V3) and the pilot's (`noise=pilot`). A test for faults, not a verdict on the methods. Differences are new minus old with 90 % paired t-intervals. B: the best new alloy's true utility by the horizon. Days and dollars to T90 (90 % of the seed's oracle; misses count at the horizon and the lab's cap). R: the true utility of part 2's recommendation at the horizon. Fail: the share of tested new alloys whose true utility is 0. Everything is simulated.

176 runs read from `/home/runner/work/byu-vcl/byu-vcl/vertical-lab/out/twin6/checks/pilot606/stage0/results/runs`; 176 finished. Not in this table: 4 runs whose names are not a pair's (`vertical_gpbo7_cal_s0_d240_cf`, `vertical_gpbo7_cal_s0_d240_nf`, `vertical_gpbo7_s0_cf`, `vertical_gpbo7_s0_nf`; the speed cut's check is `cutcheck_s0.md`).

| Lab | Planner | Day | Seeds | B: new / old / diff [90 %] | Days to T90: diff [90 %] | $k to T90: diff [90 %] | R: diff [90 %] | Fail share: new / old | Reached T90: new / old | CPU-h a run: new / old |
|---|---|---|---|---|---|---|---|---|---|---|
| conventional | `bofn7` | 365 | 8 | 0.747 / 0.778 / -0.031 [-0.125, +0.063] | -17 [-81, +46] | -21 [-85, +42] | -0.071 [-0.280, +0.137] | 0.49 / 0.56 | 4 / 3 of 8 | 0.60 / 0.65 |
| conventional | `gpbo7` | 365 | 8 | 0.790 / 0.779 / +0.011 [-0.010, +0.032] | -3 [-20, +15] | -10 [-30, +10] | +0.003 [-0.028, +0.034] | 0.47 / 0.55 | 3 / 2 of 8 | 0.40 / 0.40 |
| conventional | `gpbo7_cal` | 365 | 8 | 0.777 / 0.798 / -0.021 [-0.063, +0.020] | +36 [-1, +73] | +50 [+0, +100] | +0.022 [-0.259, +0.304] | 0.52 / 0.44 | 1 / 4 of 8 | 0.43 / 0.43 |
| conventional | `gpbo7_ei` | 365 | 8 | 0.753 / 0.651 / +0.102 [-0.066, +0.270] | -10 [-25, +6] | -14 [-39, +10] | +0.328 [+0.081, +0.575] | 0.62 / 0.78 | 2 / 1 of 8 | 0.29 / 0.29 |
| conventional | `gpbo7_score` | 365 | 8 | 0.574 / 0.530 / +0.045 [-0.028, +0.118] | +0 [+0, +0] | +0 [+0, +0] | -0.020 [-0.204, +0.163] | 0.58 / 0.72 | 0 / 0 of 8 | 0.24 / 0.24 |
| conventional | `random_filtered` | 365 | 8 | 0.439 / 0.670 / -0.232 [-0.492, +0.029] | -11 [-31, +9] | -14 [-40, +12] | -0.243 [-0.544, +0.058] | 0.90 / 0.78 | 1 / 0 of 8 | 0.24 / 0.24 |
| conventional | `saasbo7` | 365 | 8 | 0.706 / 0.676 / +0.030 [+0.011, +0.048] | -18 [-40, +3] | -25 [-50, -0] | +0.058 [-0.017, +0.132] | 0.42 / 0.51 | 3 / 1 of 8 | 0.68 / 0.66 |
| vertical | `bofn7` | 240 | 4 | 0.782 / 0.796 / -0.014 [-0.067, +0.039] | +7 [-14, +29] | +19 [-748, +786] | -0.034 [-0.089, +0.020] | 0.55 / 0.68 | 1 / 1 of 4 | 0.59 / 0.58 |
| vertical | `gpbo7` | 365 | 4 | 0.850 / 0.831 / +0.019 [+0.011, +0.027] | -25 [-81, +32] | -88 [-384, +207] | +0.031 [-0.021, +0.084] | 0.37 / 0.38 | 4 / 4 of 4 | 1.79 / 1.76 |
| vertical | `gpbo7_cal` | 240 | 4 | 0.796 / 0.768 / +0.028 [-0.041, +0.097] | +5 [-10, +20] | -145 [-625, +336] | +0.038 [-0.094, +0.169] | 0.48 / 0.58 | 2 / 1 of 4 | 0.41 / 0.38 |
| vertical | `gpbo7_ei` | 365 | 4 | 0.816 / 0.824 / -0.008 [-0.028, +0.011] | -3 [-45, +39] | -35 [-123, +53] | +0.025 [-0.033, +0.084] | 0.42 / 0.60 | 3 / 3 of 4 | 0.86 / 0.95 |
| vertical | `gpbo7_score` | 365 | 4 | 0.794 / 0.775 / +0.018 [-0.052, +0.089] | -20 [-78, +38] | -253 [-674, +167] | +0.033 [-0.125, +0.191] | 0.32 / 0.34 | 3 / 1 of 4 | 0.78 / 0.75 |
| vertical | `random_filtered` | 365 | 4 | 0.787 / 0.793 / -0.006 [-0.052, +0.041] | +49 [-45, +144] | +204 [-554, +962] | -0.012 [-0.056, +0.031] | 0.79 / 0.81 | 1 / 2 of 4 | 0.58 / 0.58 |

**Flags** (a reason to look, not a finding):

- `conventional_bofn7_pn_s2`: raised on day 322 of its hosted run (fault 3); rerun with the fix from its day-315 checkpoint (`faults/fault3/runs/`), which this table uses
- conventional `gpbo7_cal` (day 365): new minus old usd +5e+04 [+249, +9.97e+04], on the worse side
- conventional `random_filtered` (day 365): new minus old fail +0.124 [+0.0577, +0.19], on the worse side
