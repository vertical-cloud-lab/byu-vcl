# What the SAAS comparison costs: the SAAS cost model

Made 2026-12-09T05:45:58Z by `python -m twin.opt.saas6 estimate` (`twin/opt/saas6_cost.py`) from `timings.jsonl`. CPU-hours on one CPU of the timing fits' machine; 12 seeds; the GP's cap 600. Everything is simulated.

## A fit's cost

CPU seconds of one NUTS fit at BoTorch's defaults: JAX's compile (the median) plus the chain, a n^p fitted to the fits at n >= 50.

| campaign | d | compile s | p | fitted on n (chain CPU s) | CPU |
|---|---|---|---|---|---|
| flaime_al | 23 | 8.25 | 2.154 | 25 (1.67), 50 (1.75), 100 (8.61), 200 (34.75) | Intel(R) Xeon(R) 6975P-C |
| onr_cu | 14 | 3.92 | 2.327 | 25 (0.87), 50 (1.04), 100 (4.46), 200 (26.15) | Intel(R) Xeon(R) 6975P-C |

## Results a campaign reaches (the GP's n, before its cap of 600)

| lab | campaign | 1 y | 2 y | 3 y | 5 y | 10 y |
|---|---|---|---|---|---|---|
| vertical | flaime_al | 372 (313-431) | 974 (831-1,118) | 1,455 (1,405-1,505) | 2,133 (1,969-2,297) | 3,828 (3,134-4,522)* |
| vertical | onr_cu | 26 (3-50) | 268 (268-268) | 506 (496-515) | 1,016 (1,011-1,022) | 2,251 (2,221-2,282)* |
| conventional | flaime_al | 78 (73-84) | 166 (163-168) | 247 (243-251) | 367 (327-407) | 642 (522-762)* |
| conventional | onr_cu | 2 (1-2) | 6 (6-7) | 12 (11-13) | 22 (21-24) | 55 (54-56)* |

* vertical: round 6c's pilot (out/twin6/checks/r6c/pilot_rows.jsonl.xz: the fast arm, five years, seeds 0 and 1, HPC scale 1), until a five-year GP-BO run is kept.
* conventional: round 6c's pilot (out/twin6/checks/r6c/pilot_rows.jsonl.xz: the fast arm, five years, seeds 0 and 1, HPC scale 1), until a five-year GP-BO run is kept.

The median of the runs (their range in brackets); \* past the runs' own days, at their last year's rate.

## A full SAASBO arm (both labs, 12 seeds)

`as_is`: fits as the arm's own run made them (0.53 a new result, each 1.21x the timing fits' cost: the kept SAASBO runs' fits: 59 fits for 112 new results, 845 CPU s against t_fit's 695 s at the same n), and the GP kept as it is once its rows pass the cap (`gp.Node.fit`'s rule, the default GP's too). `every_result`: the same, but a fit at every new result. `refresh_past_cap`: `as_is`, and past the cap a fit at n = 600 for further results instead. `low` extrapolates the chain's power law past the largest n timed; `high` grows it as n^3 from there. A run is serial (one fit after another), so the arm's wall time is its longest run's, every run on its own core; on GitHub-hosted runners that run is carried across waves of 5.2 h by round 6's checkpoints.

| scenario | chain past the n timed | horizon | CPU-hours | automated lab | conventional lab | wall time: the longest run (h) | hosted waves |
|---|---|---|---|---|---|---|---|
| as_is | low | 2y | 187 | 178 | 8 | 14.8 | 3 |
| as_is | low | 5y | 344 | 297 | 47 | 24.8 | 5 |
| as_is | low | 10y | 481 | 300 | 181 | 25.0 | 5 |
| as_is | high | 2y | 344 | 335 | 8 | 27.9 | 6 |
| as_is | high | 5y | 605 | 546 | 58 | 45.5 | 9 |
| as_is | high | 10y | 886 | 549 | 338 | 45.7 | 9 |
| every_result | low | 2y | 349 | 335 | 14 | 27.9 | 6 |
| every_result | low | 5y | 641 | 559 | 82 | 46.6 | 9 |
| every_result | low | 10y | 890 | 561 | 329 | 46.8 | 9 |
| every_result | high | 2y | 646 | 632 | 14 | 52.7 | 11 |
| every_result | high | 5y | 1,132 | 1,028 | 104 | 85.7 | 17 |
| every_result | high | 10y | 1,656 | 1,031 | 625 | 85.9 | 17 |
| refresh_past_cap | low | 2y | 499 | 490 | 8 | 40.9 | 8 |
| refresh_past_cap | low | 5y | 1,912 | 1,865 | 47 | 155.4 | 30 |
| refresh_past_cap | low | 10y | 4,352 | 4,136 | 216 | 344.6 | 67 |
| refresh_past_cap | high | 2y | 1,125 | 1,116 | 8 | 93.0 | 18 |
| refresh_past_cap | high | 5y | 4,404 | 4,345 | 58 | 362.1 | 70 |
| refresh_past_cap | high | 10y | 10,088 | 9,662 | 426 | 805.2 | 155 |

## One run, by lab and campaign (`as_is`, `low`)

| horizon | lab | engine CPU-h | acquisitions CPU-h | campaign | results | fits | NUTS CPU-h | run CPU-h |
|---|---|---|---|---|---|---|---|---|
| 2y | vertical | 0.07 | 0.01 | flaime_al | 974 | 316 | 13.87 | 14.84 |
| 2y | vertical | 0.07 | 0.01 | onr_cu | 268 | 140 | 0.89 | 14.84 |
| 2y | conventional | 0.24 | 0.00 | flaime_al | 166 | 86 | 0.47 | 0.71 |
| 2y | conventional | 0.24 | 0.00 | onr_cu | 6 | 2 | 0.00 | 0.71 |
| 5y | vertical | 0.17 | 0.03 | flaime_al | 2,133 | 316 | 13.87 | 24.77 |
| 5y | vertical | 0.17 | 0.03 | onr_cu | 1,016 | 316 | 10.70 | 24.77 |
| 5y | conventional | 0.60 | 0.00 | flaime_al | 367 | 193 | 3.30 | 3.90 |
| 5y | conventional | 0.60 | 0.00 | onr_cu | 22 | 10 | 0.01 | 3.90 |
| 10y | vertical | 0.34 | 0.06 | flaime_al | 3,828 | 316 | 13.87 | 24.97 |
| 10y | vertical | 0.34 | 0.06 | onr_cu | 2,251 | 316 | 10.70 | 24.97 |
| 10y | conventional | 1.19 | 0.00 | flaime_al | 642 | 316 | 13.87 | 15.10 |
| 10y | conventional | 1.19 | 0.00 | onr_cu | 55 | 28 | 0.04 | 15.10 |

## The engine, outside the NUTS fits

* vertical: 0.34 CPU s a simulated day, from round 6c's pilot (the fast arm, five years).
* conventional: 1.17 CPU s a simulated day, from the kept SAASBO run of this lab (730 days), its CPU less its NUTS fits'.
* SAASBO's acquisitions: the median saasbo call's CPU seconds and calls a simulated day (179 rows): 0.165 CPU s a call, 0.33 calls a day.

## BOFN-SAAS (`bofn3_saas`), five years (rough)

| lab | CPU-h a run, low | high |
|---|---|---|
| vertical | 57.2 | 60.6 |
| conventional | 2.5 | 2.5 |

the SAAS cost model (twin/opt/saas6_cost.py, rough): tier 1's bofn3 engine by days, and a NUTS fit of each SAAS node output at every new row to the cap of 300 (rows a day from tier 1's bofn3 step counts), t_fit from its campaign's timing fits.

## bench6's groups

| group | two years (CPU s) | its days (CPU s) | high |
|---|---|---|---|
| `r6c_vertical_parallel_gpbo_generous` | 248 | 620 | 1,240 |
| `r6c_conventional_external_gpbo_generous` | 857 | 2,144 | 4,289 |
| `r6c_vertical_parallel_saasbo_generous` | 53,422 | 89,176 | 308,552 |
| `r6c_conventional_external_saasbo_generous` | 2,545 | 14,057 | 31,190 |
| `r6c_vertical_parallel_bofn3_saas_generous` | 101,242 | 205,936 | 218,189 |
| `r6c_conventional_external_bofn3_saas_generous` | 3,376 | 9,001 | 9,001 |
| `r6c_vertical_parallel_gpbo_generous_d3652` | 248 | 1,240 | 2,481 |
| `r6c_conventional_external_gpbo_generous_d3652` | 857 | 4,289 | 8,577 |
| `r6c_vertical_parallel_saasbo_generous_d3652` | 53,422 | 89,896 | 309,272 |
| `r6c_conventional_external_saasbo_generous_d3652` | 2,545 | 54,356 | 187,461 |
