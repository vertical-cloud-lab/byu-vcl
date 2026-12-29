# What the SAAS comparison costs: the SAAS cost model

Made 2026-12-11T06:51:21Z by `python -m twin.opt.saas6 estimate` (`twin/opt/saas6_cost.py`) from `timings.jsonl`. CPU-hours on one CPU of the timing fits' machine; 12 seeds; the GP's cap 600. Everything is simulated.

## A fit's cost

CPU seconds of one NUTS fit at BoTorch's defaults: JAX's compile (the median) plus the chain, a n^p fitted to the fits at n >= 50.

| campaign | d | compile s | p | fitted on n (chain CPU s) | CPU |
|---|---|---|---|---|---|
| flaime_al | 23 | 16.42 | 2.927 | 300 (116.07), 300 (117.8), 400 (184.27), 400 (203.47), 500 (303.97), 500 (332.26), 600 (899.69), 600 (1126.05) | AMD EPYC 7763 64-Core Processor |
| onr_cu | 14 | 17.81 | 2.328 | 300 (88.62), 300 (97.47), 400 (161.24), 400 (172.47), 500 (290.64), 500 (336.46), 600 (446.64), 600 (456.36) | AMD EPYC 7763 64-Core Processor |

## Results a campaign reaches (the GP's n, before its cap of 600)

| lab | campaign | 1 y | 2 y | 3 y | 5 y | 10 y |
|---|---|---|---|---|---|---|
| vertical | flaime_al | 163 (163-163) | 238 (238-238) | 537 (537-537) | 1,950 (1,950-1,950) | 5,924 (5,924-5,924)* |
| vertical | onr_cu | 5 (5-5) | 216 (216-216) | 317 (317-317) | 502 (502-502) | 957 (957-957)* |
| conventional | flaime_al | 86 (82-90) | 196 (196-196) | 296 (293-298) | 500 (494-506) | 1,020 (1,014-1,026)* |
| conventional | onr_cu | 4 (3-4) | 8 (7-8) | 10 (10-11) | 20 (19-20) | 44 (44-45)* |

* vertical: round 6c's GP-BO arm itself (1 run(s) kept in out/twin6/saas/runs/).
* conventional: round 6c's pilot (out/twin6/checks/r6c/pilot_rows.jsonl.xz: the fast arm, five years, seeds 0 and 1, HPC scale 1), until a five-year GP-BO run is kept.

The median of the runs (their range in brackets); \* past the runs' own days, at their last year's rate.

## A full SAASBO arm (both labs, 12 seeds)

`as_is`: fits as the arm's own runs made them (each lab's fits a new result, and each fit's cost against the timing fits', in the calibration below), and the GP kept as it is once its rows pass the cap (`gp.Node.fit`'s rule, the default GP's too). `every_result`: the same, but a fit at every new result. `refresh_past_cap`: `as_is`, and past the cap a fit at n = 600 for further results instead. `low` extrapolates the chain's power law past the largest n timed; `high` grows it as n^3 from there. A run is serial (one fit after another), so the arm's wall time is its longest run's, every run on its own core; on GitHub-hosted runners that run is carried across waves of 5.2 h by round 6's checkpoints.

| scenario | chain past the n timed | horizon | CPU-hours | automated lab | conventional lab | wall time: the longest run (h) | hosted waves |
|---|---|---|---|---|---|---|---|
| as_is | low | 2y | 57 | 48 | 10 | 4.0 | 1 |
| as_is | low | 5y | 566 | 468 | 98 | 39.0 | 8 |
| as_is | low | 10y | 789 | 599 | 190 | 49.9 | 10 |
| as_is | high | 2y | 57 | 48 | 10 | 4.0 | 1 |
| as_is | high | 5y | 566 | 468 | 98 | 39.0 | 8 |
| as_is | high | 10y | 789 | 599 | 190 | 49.9 | 10 |
| every_result | low | 2y | 64 | 48 | 15 | 4.0 | 1 |
| every_result | low | 5y | 655 | 477 | 178 | 39.7 | 8 |
| every_result | low | 10y | 956 | 610 | 346 | 50.8 | 10 |
| every_result | high | 2y | 64 | 48 | 15 | 4.0 | 1 |
| every_result | high | 5y | 655 | 477 | 178 | 39.7 | 8 |
| every_result | high | 10y | 956 | 610 | 346 | 50.8 | 10 |
| refresh_past_cap | low | 2y | 57 | 48 | 10 | 4.0 | 1 |
| refresh_past_cap | low | 5y | 3,044 | 2,946 | 98 | 245.5 | 48 |
| refresh_past_cap | low | 10y | 11,419 | 10,778 | 641 | 898.2 | 173 |
| refresh_past_cap | high | 2y | 57 | 48 | 10 | 4.0 | 1 |
| refresh_past_cap | high | 5y | 3,044 | 2,946 | 98 | 245.5 | 48 |
| refresh_past_cap | high | 10y | 11,419 | 10,778 | 641 | 898.2 | 173 |

## Calibration: the fits as the arm's own runs made them

| lab | fits a new result | a fit's cost against the timing fits' | from |
|---|---|---|---|
| vertical | 0.98 | 0.74x | the kept SAASBO runs' fits: 95 fits for 97 new results, 1,225 CPU s against t_fit's 1,661 s at the same n |
| conventional | 0.53 | 0.80x | the kept SAASBO runs' fits: 59 fits for 112 new results, 845 CPU s against t_fit's 1,060 s at the same n |

## One run, by lab and campaign (`as_is`, `low`)

| horizon | lab | engine CPU-h | acquisitions CPU-h | campaign | results | fits | NUTS CPU-h | run CPU-h |
|---|---|---|---|---|---|---|---|---|
| 2y | vertical | 1.18 | 0.07 | flaime_al | 238 | 230 | 1.39 | 3.96 |
| 2y | vertical | 1.18 | 0.07 | onr_cu | 216 | 209 | 1.32 | 3.96 |
| 2y | conventional | 0.24 | 0.00 | flaime_al | 196 | 102 | 0.54 | 0.79 |
| 2y | conventional | 0.24 | 0.00 | onr_cu | 8 | 3 | 0.01 | 0.79 |
| 5y | vertical | 2.96 | 0.17 | flaime_al | 1,950 | 585 | 24.91 | 39.01 |
| 5y | vertical | 2.96 | 0.17 | onr_cu | 502 | 489 | 10.97 | 39.01 |
| 5y | conventional | 0.60 | 0.00 | flaime_al | 500 | 263 | 7.52 | 8.15 |
| 5y | conventional | 0.60 | 0.00 | onr_cu | 20 | 9 | 0.04 | 8.15 |
| 10y | vertical | 5.92 | 0.34 | flaime_al | 5,924 | 585 | 24.91 | 49.92 |
| 10y | vertical | 5.92 | 0.34 | onr_cu | 957 | 585 | 18.75 | 49.92 |
| 10y | conventional | 1.19 | 0.00 | flaime_al | 1,020 | 316 | 14.56 | 15.84 |
| 10y | conventional | 1.19 | 0.00 | onr_cu | 44 | 22 | 0.09 | 15.84 |

## The engine, outside the NUTS fits

* vertical: 5.83 CPU s a simulated day, from the kept GP-BO run of this lab (1826 days), its CPU less its GP fits'.
* conventional: 1.17 CPU s a simulated day, from the kept SAASBO run of this lab (730 days), its CPU less its NUTS fits'.
* SAASBO's acquisitions: the median saasbo call's CPU seconds and calls a simulated day (408 rows): 0.267 CPU s a call, 1.27 calls a day.

## BOFN-SAAS (`bofn3_saas`), five years (rough)

| lab | CPU-h a run, low | high |
|---|---|---|
| vertical | 74.6 | 74.6 |
| conventional | 4.1 | 4.1 |

the SAAS cost model (twin/opt/saas6_cost.py, rough): tier 1's bofn3 engine by days, and a NUTS fit of each SAAS node output at every new row to the cap of 300 (rows a day from tier 1's bofn3 step counts), t_fit from its campaign's timing fits.

## bench6's groups

| group | two years (CPU s) | its days (CPU s) | high |
|---|---|---|---|
| `r6c_vertical_parallel_gpbo_generous` | 4,363 | 10,913 | 10,913 |
| `r6c_conventional_external_gpbo_generous` | 857 | 2,144 | 4,289 |
| `r6c_vertical_parallel_saasbo_generous` | 14,258 | 140,436 | 143,072 |
| `r6c_conventional_external_saasbo_generous` | 2,839 | 29,342 | 53,460 |
| `r6c_vertical_parallel_saasbo_generous_saas_max_h-0.25` | 14,258 | 140,436 | 143,072 |
| `r6c_vertical_parallel_saasbo_generous_saas_max_h-1.0` | 14,258 | 140,436 | 143,072 |
| `r6c_conventional_external_bofn3_saas_generous` | 5,626 | 14,929 | 14,929 |
| `r6c_vertical_parallel_gpbo_generous_d3652` | 4,363 | 21,826 | 21,826 |
| `r6c_conventional_external_gpbo_generous_d3652` | 857 | 4,289 | 8,577 |
| `r6c_vertical_parallel_saasbo_generous_d3652` | 14,258 | 179,713 | 182,921 |
| `r6c_conventional_external_saasbo_generous_d3652` | 2,839 | 57,036 | 103,813 |
