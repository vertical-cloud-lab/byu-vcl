# Stage 0's checks (PR 606, 2026-12-31; simulated)

Written by `checks_s0.py`. Three checks, as asked on PR 606: the new noise handling against the old, the speed cut, and the pilot's BOFN against standard BO on the new main measure. Everything is simulated.

## 1. New against old noise handling

From `../paired_s0.json`: each pair is one lab, planner and seed run twice under stage 0's job script, with the planners' new noise handling (`noise=fixed`) and the pilot's (`noise=pilot`). New minus old, 90 % paired t-intervals. **With 4 to 8 pairs this is a check for faults, not a ranking**; it is how fault 2 was found. Days and dollars to T90 count misses at the horizon and the lab's cap.

| Lab | Planner | Day | Pairs | B: new / old, diff [90 %] | Days to T90, diff [90 %] | $k to T90, diff [90 %] | R, diff [90 %] | Fail share: new / old | What the faults mean for this row |
|---|---|---|---|---|---|---|---|---|---|
| conventional | `bofn7` | 365 | 8 | 0.747 / 0.778, -0.031 [-0.125, +0.063] | -17 [-81, +46] | -21 [-85, +42] | -0.071 [-0.280, +0.137] | 0.49 / 0.56 | fault 3: the old-noise run of seed 2 raised at day 322; its rerun with the fix, from day 315, completes the 8th pair |
| conventional | `gpbo7` | 365 | 8 | 0.790 / 0.779, +0.011 [-0.010, +0.032] | -3 [-20, +15] | -10 [-30, +10] | +0.003 [-0.028, +0.034] | 0.47 / 0.55 | fault 5: CPU high, by 16 % in the one pair measured (the cut's fallback); B and R from BoTorch's path either way |
| conventional | `gpbo7_cal` | 365 | 8 | 0.777 / 0.798, -0.021 [-0.063, +0.020] | +36 [-1, +73] | +50 [+0, +100] | +0.022 [-0.259, +0.304] | 0.52 / 0.44 |  |
| conventional | `gpbo7_ei` | 365 | 8 | 0.753 / 0.651, +0.102 [-0.066, +0.270] | -10 [-25, +6] | -14 [-39, +10] | +0.328 [+0.081, +0.575] | 0.62 / 0.78 |  |
| conventional | `gpbo7_score` | 365 | 8 | 0.574 / 0.530, +0.045 [-0.028, +0.118] | +0 [+0, +0] | +0 [+0, +0] | -0.020 [-0.204, +0.163] | 0.58 / 0.72 | fault 5: CPU high (the cut's fallback); B and R from BoTorch's path either way |
| conventional | `random_filtered` | 365 | 8 | 0.439 / 0.670, -0.232 [-0.492, +0.029] | -11 [-31, +9] | -14 [-40, +12] | -0.243 [-0.544, +0.058] | 0.90 / 0.78 | **fault 2**: both variants drew from a region without the mineral-burden cap; fixed, so these rows no longer describe the arm |
| conventional | `saasbo7` | 365 | 8 | 0.706 / 0.676, +0.030 [+0.011, +0.048] | -18 [-40, +3] | -25 [-50, -0] | +0.058 [-0.017, +0.132] | 0.42 / 0.51 |  |
| automated | `bofn7` | 240 | 4 | 0.782 / 0.796, -0.014 [-0.067, +0.039] | +7 [-14, +29] | +19 [-748, +786] | -0.034 [-0.089, +0.020] | 0.55 / 0.68 | fault 3: the old-noise run of seed 3 refit `ys` and `log_el` on a constant crack column for its first 17 decisions; the fix changes it, so that pair no longer describes the arm |
| automated | `gpbo7` | 365 | 4 | 0.850 / 0.831, +0.019 [+0.011, +0.027] | -25 [-81, +32] | -88 [-384, +207] | +0.031 [-0.021, +0.084] | 0.37 / 0.38 | fault 5: CPU high, by 16 % in the one pair measured (the cut's fallback); B and R from BoTorch's path either way |
| automated | `gpbo7_cal` | 240 | 4 | 0.796 / 0.768, +0.028 [-0.041, +0.097] | +5 [-10, +20] | -145 [-625, +336] | +0.038 [-0.094, +0.169] | 0.48 / 0.58 |  |
| automated | `gpbo7_ei` | 365 | 4 | 0.816 / 0.824, -0.008 [-0.028, +0.011] | -3 [-45, +39] | -35 [-123, +53] | +0.025 [-0.033, +0.084] | 0.42 / 0.60 |  |
| automated | `gpbo7_score` | 365 | 4 | 0.794 / 0.775, +0.018 [-0.052, +0.089] | -20 [-78, +38] | -253 [-674, +167] | +0.033 [-0.125, +0.191] | 0.32 / 0.34 | fault 5: CPU high (the cut's fallback); B and R from BoTorch's path either way |
| automated | `random_filtered` | 365 | 4 | 0.787 / 0.793, -0.006 [-0.052, +0.041] | +49 [-45, +144] | +204 [-554, +962] | -0.012 [-0.056, +0.031] | 0.79 / 0.81 | **fault 2**: both variants drew from a region without the mineral-burden cap; fixed, so these rows no longer describe the arm |

**Reading.** Apart from `random_filtered` in the conventional lab (fault 2), no interval is clearly on the worse side for B or R. Calibrated BO (`gpbo7_cal`) in the conventional lab reached T90 later and at a higher cost under the new handling (+36 days [-1, +73], +$50k [+0, +100]; 1 of 8 runs reached T90 against 4 of 8), with B level (-0.021): flagged for stage 2, with 8 pairs not a finding. Standard BO with EI (`gpbo7_ei`) recommended better under the new handling in the conventional lab (R +0.328 [+0.081, +0.575]). The automated lab's differences are small (B within ±0.03 for every planner).

## 2. The speed cut

[`../slow/cutcheck_s0.md`](../slow/cutcheck_s0.md): each pair ran in one job on one CPU model. `gpbo7_cal` to day 240 (the pair's length) 0.44 against 0.77 CPU-h (-43 %), the same tested designs, B and R; `gpbo7` over a year 1.49 against 1.28 (+16 %), because the cut never engaged for it (fault 5, fixed). One pair each. It really saves time for the fully Bayesian planners, at least to day 240, and is worth keeping on; the late days, where most of their CPU falls, are still to be checked.

## 3. The pilot on days and dollars to T90 (looked at after the fact; old noise handling)

[`pilot_bofn_t90_s0.md`](pilot_bofn_t90_s0.md): BOFN minus standard BO, automated lab -3 days [-27, +20] and +$36k [-57, +128]; conventional lab +11 days [-7, +29] and +$30k [-6, +65]. No BOFN advantage on the new measure either.

