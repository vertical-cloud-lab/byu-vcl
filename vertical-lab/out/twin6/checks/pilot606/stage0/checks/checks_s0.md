# Stage 0's checks (PR 606, 2026-12-31; simulated)

Written by `checks_s0.py`. Four checks, as asked on PR 606: the new noise handling against the old, the speed cut, the pilot's BOFN against standard BO on the new main measure, and (2026-12-31, evening) a full automated year of the two costliest planners. Everything is simulated.

**Updated on 2026-12-31, evening.** The rows faults 2 and 3 had made wrong (24 `random_filtered` runs without the cap, and the automated `bofn7` old-noise run of seed 3) were rerun with the fixes in run 52954273732, so the table pairs the new rows; the old ones are in [`../results/superseded/`](../results/superseded/README.md).

## 1. New against old noise handling

From `../paired_s0.json`: each pair is one lab, planner and seed run twice under stage 0's job script, with the planners' new noise handling (`noise=fixed`) and the pilot's (`noise=pilot`). New minus old, 90 % paired t-intervals. **With 4 to 8 pairs this is a check for faults, not a ranking**; it is how fault 2 was found. Days and dollars to T90 count misses at the horizon and the lab's cap.

| Lab | Planner | Day | Pairs | B: new / old, diff [90 %] | Days to T90, diff [90 %] | $k to T90, diff [90 %] | R, diff [90 %] | Fail share: new / old | What the faults mean for this row |
|---|---|---|---|---|---|---|---|---|---|
| conventional | `bofn7` | 365 | 8 | 0.747 / 0.778, -0.031 [-0.125, +0.063] | -17 [-81, +46] | -21 [-85, +42] | -0.071 [-0.280, +0.137] | 0.49 / 0.56 | fault 3: the old-noise run of seed 2 raised at day 322; its rerun with the fix, from day 315, completes the 8th pair |
| conventional | `gpbo7` | 365 | 8 | 0.790 / 0.779, +0.011 [-0.010, +0.032] | -3 [-20, +15] | -10 [-30, +10] | +0.003 [-0.028, +0.034] | 0.47 / 0.55 | fault 5: CPU high, by 16 % in the one pair measured (the cut's fallback); B and R from BoTorch's path either way |
| conventional | `gpbo7_cal` | 365 | 8 | 0.777 / 0.798, -0.021 [-0.063, +0.020] | +36 [-1, +73] | +50 [+0, +100] | +0.022 [-0.259, +0.304] | 0.52 / 0.44 |  |
| conventional | `gpbo7_ei` | 365 | 8 | 0.753 / 0.651, +0.102 [-0.066, +0.270] | -10 [-25, +6] | -14 [-39, +10] | +0.328 [+0.081, +0.575] | 0.62 / 0.78 |  |
| conventional | `gpbo7_score` | 365 | 8 | 0.574 / 0.530, +0.045 [-0.028, +0.118] | +0 [+0, +0] | +0 [+0, +0] | -0.020 [-0.204, +0.163] | 0.58 / 0.72 | fault 5: CPU high (the cut's fallback); B and R from BoTorch's path either way |
| conventional | `random_filtered` | 365 | 8 | 0.692 / 0.630, +0.062 [-0.139, +0.262] | +0 [+0, +0] | +0 [+0, +0] | +0.057 [-0.245, +0.359] | 0.80 / 0.81 | fault 2, fixed: both variants rerun with the mineral-burden cap (run 52954273732); the uncapped rows are in `../results/superseded/` |
| conventional | `saasbo7` | 365 | 8 | 0.706 / 0.676, +0.030 [+0.011, +0.048] | -18 [-40, +3] | -25 [-50, -0] | +0.058 [-0.017, +0.132] | 0.42 / 0.51 |  |
| automated | `bofn7` | 240 | 4 | 0.782 / 0.793, -0.012 [-0.067, +0.044] | +7 [-14, +29] | +19 [-748, +786] | -0.020 [-0.094, +0.054] | 0.55 / 0.63 | fault 3, fixed: the old-noise run of seed 3, which refit `ys` and `log_el` on a constant crack column for its first 17 decisions, rerun with the fix (run 52954273732); the old row is in `../results/superseded/` |
| automated | `gpbo7` | 365 | 4 | 0.850 / 0.831, +0.019 [+0.011, +0.027] | -25 [-81, +32] | -88 [-384, +207] | +0.031 [-0.021, +0.084] | 0.37 / 0.38 | fault 5: CPU high, by 16 % in the one pair measured (the cut's fallback); B and R from BoTorch's path either way |
| automated | `gpbo7_cal` | 240 | 4 | 0.796 / 0.768, +0.028 [-0.041, +0.097] | +5 [-10, +20] | -145 [-625, +336] | +0.038 [-0.094, +0.169] | 0.48 / 0.58 |  |
| automated | `gpbo7_ei` | 365 | 4 | 0.816 / 0.824, -0.008 [-0.028, +0.011] | -3 [-45, +39] | -35 [-123, +53] | +0.025 [-0.033, +0.084] | 0.42 / 0.60 |  |
| automated | `gpbo7_score` | 365 | 4 | 0.794 / 0.775, +0.018 [-0.052, +0.089] | -20 [-78, +38] | -253 [-674, +167] | +0.033 [-0.125, +0.191] | 0.32 / 0.34 | fault 5: CPU high (the cut's fallback); B and R from BoTorch's path either way |
| automated | `random_filtered` | 365 | 4 | 0.814 / 0.797, +0.017 [-0.030, +0.065] | -27 [-126, +72] | -187 [-591, +217] | +0.010 [-0.066, +0.087] | 0.67 / 0.67 | fault 2, fixed: both variants rerun with the mineral-burden cap (run 52954273732); the uncapped rows are in `../results/superseded/` |

**Reading.** No interval is clearly on the worse side for B or R. `random_filtered`, rerun with the cap, shows no difference beyond the seeds' scatter (B +0.062 [-0.139, +0.262] conventional, +0.017 [-0.030, +0.065] automated, as Sterling found). Calibrated BO (`gpbo7_cal`) in the conventional lab reached T90 later and at a higher cost under the new handling (+36 days [-1, +73], +$50k [+0, +100]; 1 of 8 runs reached T90 against 4 of 8), with B level (-0.021): flagged for stage 2, with 8 pairs not a finding. Standard BO with EI (`gpbo7_ei`) recommended better under the new handling in the conventional lab (R +0.328 [+0.081, +0.575]). The automated lab's differences are small (B within ±0.03 for every planner).

## 2. The speed cut

[`../slow/cutcheck_s0.md`](../slow/cutcheck_s0.md): each pair ran in one job on one CPU model. `gpbo7_cal` to day 240 (the pair's length) 0.44 against 0.77 CPU-h (-43 %), the same tested designs, B and R; `gpbo7` over a year 1.49 against 1.28 (+16 %), because the cut never engaged for it (fault 5, fixed). One pair each. It really saves time for the fully Bayesian planners, at least to day 240, and is worth keeping on; the late days, where most of their CPU falls, were checked in the evening (section 4).

## 3. The pilot on days and dollars to T90 (looked at after the fact; old noise handling)

[`pilot_bofn_t90_s0.md`](pilot_bofn_t90_s0.md): BOFN minus standard BO, automated lab -3 days [-27, +20] and +$36k [-57, +128]; conventional lab +11 days [-7, +29] and +$30k [-6, +65]. No BOFN advantage on the new measure either.

## 4. A full automated year (2026-12-31, evening)

[`../../plan/fullyear_s0.md`](../../plan/fullyear_s0.md): one automated `gpbo7_cal` and one `bofn7`, seed 0, day 0 to 365 with the code stage 2 would run (runs 52954277432 and 52993682767). Both finished the year with no error and inside their memory caps: `gpbo7_cal` in 1.82 CPU-h (the pilot's seed 0: 25.81), `bofn7` in 8.89 (12.54), both reaching T90 (days 282 and 294). The speed cut's saving grows over the late days (`gpbo7_cal`'s days 241 to 365 at 0.06 times the pilot's seed 0), so the cut stays on. These prices replace the extrapolations past day 240 (`../../plan/costs_s0.md`).

