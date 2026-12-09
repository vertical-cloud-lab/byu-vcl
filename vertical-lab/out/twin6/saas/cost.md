# What the SAAS comparison costs: the SAAS cost model

Made 2026-12-09T07:35:39Z by `python -m twin.opt.saas6 estimate` (`twin/opt/saas6_cost.py`) from `timings.jsonl`. CPU-hours on one CPU of the timing fits' machine; 12 seeds; the GP's cap 600. Everything is simulated.

## A fit's cost

CPU seconds of one NUTS fit at BoTorch's defaults: JAX's compile (the median) plus the chain, a n^p fitted to the fits at n >= 50.

| campaign | d | compile s | p | fitted on n (chain CPU s) | CPU |
|---|---|---|---|---|---|
| flaime_al | 23 | 8.25 | 2.154 | 25 (1.67), 50 (1.75), 100 (8.61), 200 (34.75) | Intel(R) Xeon(R) 6975P-C |
| onr_cu | 14 | 3.92 | 2.327 | 25 (0.87), 50 (1.04), 100 (4.46), 200 (26.15) | Intel(R) Xeon(R) 6975P-C |

## Results a campaign reaches (the GP's n, before its cap of 600)

| lab | campaign | 1 y | 2 y | 3 y | 5 y | 10 y |
|---|---|---|---|---|---|---|
| vertical | flaime_al | 163 (163-163) | 238 (238-238) | 537 (537-537) | 1,950 (1,950-1,950) | 5,924 (5,924-5,924)* |
| vertical | onr_cu | 5 (5-5) | 216 (216-216) | 317 (317-317) | 502 (502-502) | 957 (957-957)* |
| conventional | flaime_al | 78 (73-84) | 166 (163-168) | 247 (243-251) | 367 (327-407) | 642 (522-762)* |
| conventional | onr_cu | 2 (1-2) | 6 (6-7) | 12 (11-13) | 22 (21-24) | 55 (54-56)* |

* vertical: round 6c's GP-BO arm itself (1 run(s) kept in out/twin6/saas/runs/).
* conventional: round 6c's pilot (out/twin6/checks/r6c/pilot_rows.jsonl.xz: the fast arm, five years, seeds 0 and 1, HPC scale 1), until a five-year GP-BO run is kept.

The median of the runs (their range in brackets); \* past the runs' own days, at their last year's rate.

## A full SAASBO arm (both labs, 12 seeds)

`as_is`: fits as the arm's own runs made them (each lab's fits a new result, and each fit's cost against the timing fits', in the calibration below), and the GP kept as it is once its rows pass the cap (`gp.Node.fit`'s rule, the default GP's too). `every_result`: the same, but a fit at every new result. `refresh_past_cap`: `as_is`, and past the cap a fit at n = 600 for further results instead. `low` extrapolates the chain's power law past the largest n timed; `high` grows it as n^3 from there. A run is serial (one fit after another), so the arm's wall time is its longest run's, every run on its own core; on GitHub-hosted runners that run is carried across waves of 5.2 h by round 6's checkpoints.

| scenario | chain past the n timed | horizon | CPU-hours | automated lab | conventional lab | wall time: the longest run (h) | hosted waves |
|---|---|---|---|---|---|---|---|
| as_is | low | 2y | 57 | 48 | 8 | 4.0 | 1 |
| as_is | low | 5y | 515 | 468 | 47 | 39.0 | 8 |
| as_is | low | 10y | 788 | 607 | 181 | 50.6 | 10 |
| as_is | high | 2y | 58 | 49 | 8 | 4.1 | 1 |
| as_is | high | 5y | 878 | 819 | 58 | 68.2 | 14 |
| as_is | high | 10y | 1,394 | 1,056 | 338 | 88.0 | 17 |
| every_result | low | 2y | 63 | 49 | 14 | 4.1 | 1 |
| every_result | low | 5y | 559 | 477 | 82 | 39.8 | 8 |
| every_result | low | 10y | 947 | 618 | 329 | 51.5 | 10 |
| every_result | high | 2y | 63 | 50 | 14 | 4.2 | 1 |
| every_result | high | 5y | 939 | 835 | 104 | 69.6 | 14 |
| every_result | high | 10y | 1,701 | 1,076 | 625 | 89.7 | 18 |
| refresh_past_cap | low | 2y | 57 | 48 | 8 | 4.0 | 1 |
| refresh_past_cap | low | 5y | 2,548 | 2,501 | 47 | 208.4 | 41 |
| refresh_past_cap | low | 10y | 9,283 | 9,067 | 216 | 755.6 | 146 |
| refresh_past_cap | high | 2y | 58 | 49 | 8 | 4.1 | 1 |
| refresh_past_cap | high | 5y | 5,960 | 5,902 | 58 | 491.8 | 95 |
| refresh_past_cap | high | 10y | 22,451 | 22,026 | 426 | 1,835.5 | 353 |

## Calibration: the fits as the arm's own runs made them

| lab | fits a new result | a fit's cost against the timing fits' | from |
|---|---|---|---|
| vertical | 0.98 | 1.18x | the kept SAASBO runs' fits: 95 fits for 97 new results, 1,225 CPU s against t_fit's 1,041 s at the same n |
| conventional | 0.53 | 1.21x | the kept SAASBO runs' fits: 59 fits for 112 new results, 845 CPU s against t_fit's 695 s at the same n |

## One run, by lab and campaign (`as_is`, `low`)

| horizon | lab | engine CPU-h | acquisitions CPU-h | campaign | results | fits | NUTS CPU-h | run CPU-h |
|---|---|---|---|---|---|---|---|---|
| 2y | vertical | 1.18 | 0.07 | flaime_al | 238 | 230 | 1.90 | 4.04 |
| 2y | vertical | 1.18 | 0.07 | onr_cu | 216 | 209 | 0.89 | 4.04 |
| 2y | conventional | 0.24 | 0.00 | flaime_al | 166 | 86 | 0.47 | 0.71 |
| 2y | conventional | 0.24 | 0.00 | onr_cu | 6 | 2 | 0.00 | 0.71 |
| 5y | vertical | 2.96 | 0.17 | flaime_al | 1,950 | 585 | 25.01 | 39.02 |
| 5y | vertical | 2.96 | 0.17 | onr_cu | 502 | 489 | 10.88 | 39.02 |
| 5y | conventional | 0.60 | 0.00 | flaime_al | 367 | 193 | 3.30 | 3.90 |
| 5y | conventional | 0.60 | 0.00 | onr_cu | 22 | 10 | 0.01 | 3.90 |
| 10y | vertical | 5.92 | 0.34 | flaime_al | 5,924 | 585 | 25.01 | 50.57 |
| 10y | vertical | 5.92 | 0.34 | onr_cu | 957 | 585 | 19.30 | 50.57 |
| 10y | conventional | 1.19 | 0.00 | flaime_al | 642 | 316 | 13.87 | 15.10 |
| 10y | conventional | 1.19 | 0.00 | onr_cu | 55 | 28 | 0.04 | 15.10 |

## The engine, outside the NUTS fits

* vertical: 5.83 CPU s a simulated day, from the kept GP-BO run of this lab (1826 days), its CPU less its GP fits'.
* conventional: 1.17 CPU s a simulated day, from the kept SAASBO run of this lab (730 days), its CPU less its NUTS fits'.
* SAASBO's acquisitions: the median saasbo call's CPU seconds and calls a simulated day (408 rows): 0.267 CPU s a call, 1.27 calls a day.

## BOFN-SAAS (`bofn3_saas`), five years (rough)

| lab | CPU-h a run, low | high |
|---|---|---|
| vertical | 57.2 | 60.6 |
| conventional | 2.5 | 2.5 |

the SAAS cost model (twin/opt/saas6_cost.py, rough): tier 1's bofn3 engine by days, and a NUTS fit of each SAAS node output at every new row to the cap of 300 (rows a day from tier 1's bofn3 step counts), t_fit from its campaign's timing fits.

## bench6's groups

| group | two years (CPU s) | its days (CPU s) | high |
|---|---|---|---|
| `r6c_vertical_parallel_gpbo_generous` | 4,363 | 10,913 | 10,913 |
| `r6c_conventional_external_gpbo_generous` | 857 | 2,144 | 4,289 |
| `r6c_vertical_parallel_saasbo_generous` | 14,538 | 140,470 | 250,482 |
| `r6c_conventional_external_saasbo_generous` | 2,545 | 14,057 | 31,190 |
| `r6c_vertical_parallel_bofn3_saas_generous` | 101,242 | 205,936 | 218,189 |
| `r6c_conventional_external_bofn3_saas_generous` | 3,376 | 9,001 | 9,001 |
| `r6c_vertical_parallel_gpbo_generous_d3652` | 4,363 | 21,826 | 21,826 |
| `r6c_conventional_external_gpbo_generous_d3652` | 857 | 4,289 | 8,577 |
| `r6c_vertical_parallel_saasbo_generous_d3652` | 14,538 | 182,049 | 322,744 |
| `r6c_conventional_external_saasbo_generous_d3652` | 2,545 | 54,356 | 187,461 |
