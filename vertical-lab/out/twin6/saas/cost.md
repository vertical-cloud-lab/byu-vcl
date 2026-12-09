# What the SAAS comparison costs: the SAAS cost model

Made 2026-12-09T04:58:54Z by `python -m twin.opt.saas6 estimate` (`twin/opt/saas6_cost.py`) from `timings.jsonl`. CPU-hours on one CPU of the timing fits' machine; 12 seeds; the GP's cap 600. Everything is simulated.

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

`as_is`: the GP is kept as it is once its rows pass the cap (`gp.Node.fit`'s rule, the default GP's too). `refresh_past_cap`: a fit at n = 600 at every further result instead. `low` extrapolates the chain's power law past the largest n timed; `high` grows it as n^3 from there. A run is serial (one fit after another), so the arm's wall time is its longest run's, every run on its own core; on GitHub-hosted runners that run is carried across waves of 5.2 h by round 6's checkpoints.

| scenario | chain past the n timed | horizon | CPU-hours | automated lab | conventional lab | wall time: the longest run (h) | hosted waves |
|---|---|---|---|---|---|---|---|
| as_is | low | 2y | 286 | 277 | 9 | 23.1 | 5 |
| as_is | low | 5y | 524 | 462 | 62 | 38.5 | 8 |
| as_is | low | 10y | 725 | 464 | 261 | 38.7 | 8 |
| as_is | high | 2y | 531 | 522 | 9 | 43.5 | 9 |
| as_is | high | 5y | 930 | 850 | 80 | 70.8 | 14 |
| as_is | high | 10y | 1,358 | 852 | 505 | 71.0 | 14 |
| refresh_past_cap | low | 2y | 773 | 764 | 9 | 63.7 | 13 |
| refresh_past_cap | low | 5y | 2,968 | 2,906 | 62 | 242.2 | 47 |
| refresh_past_cap | low | 10y | 6,761 | 6,445 | 316 | 537.1 | 104 |
| refresh_past_cap | high | 2y | 1,749 | 1,740 | 9 | 145.0 | 28 |
| refresh_past_cap | high | 5y | 6,854 | 6,774 | 80 | 564.5 | 109 |
| refresh_past_cap | high | 10y | 15,706 | 15,064 | 642 | 1,255.3 | 242 |

## One run, by lab and campaign (`as_is`, `low`)

| horizon | lab | engine CPU-h | acquisitions CPU-h | campaign | results | fits | NUTS CPU-h | run CPU-h |
|---|---|---|---|---|---|---|---|---|
| 2y | vertical | 0.07 | 0.00 | flaime_al | 974 | 597 | 21.62 | 23.08 |
| 2y | vertical | 0.07 | 0.00 | onr_cu | 268 | 265 | 1.39 | 23.08 |
| 2y | conventional | 0.01 | 0.00 | flaime_al | 166 | 163 | 0.73 | 0.74 |
| 2y | conventional | 0.01 | 0.00 | onr_cu | 6 | 3 | 0.00 | 0.74 |
| 5y | vertical | 0.17 | 0.00 | flaime_al | 2,133 | 597 | 21.62 | 38.49 |
| 5y | vertical | 0.17 | 0.00 | onr_cu | 1,016 | 597 | 16.69 | 38.49 |
| 5y | conventional | 0.03 | 0.00 | flaime_al | 367 | 364 | 5.14 | 5.19 |
| 5y | conventional | 0.03 | 0.00 | onr_cu | 22 | 19 | 0.02 | 5.19 |
| 10y | vertical | 0.34 | 0.00 | flaime_al | 3,828 | 597 | 21.62 | 38.66 |
| 10y | vertical | 0.34 | 0.00 | onr_cu | 2,251 | 597 | 16.69 | 38.66 |
| 10y | conventional | 0.07 | 0.00 | flaime_al | 642 | 597 | 21.62 | 21.75 |
| 10y | conventional | 0.07 | 0.00 | onr_cu | 55 | 52 | 0.06 | 21.75 |

## The engine, outside the NUTS fits

* vertical: 0.34 CPU s a simulated day, from round 6c's pilot (the fast arm, five years).
* conventional: 0.06 CPU s a simulated day, from round 6c's pilot (the fast arm, five years).
* SAASBO's acquisitions: no acquisition rows yet: taken as 0.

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
| `r6c_conventional_external_gpbo_generous` | 47 | 119 | 237 |
| `r6c_vertical_parallel_saasbo_generous` | 83,101 | 138,553 | 255,027 |
| `r6c_conventional_external_saasbo_generous` | 2,680 | 18,694 | 24,123 |
| `r6c_vertical_parallel_bofn3_saas_generous` | 101,242 | 205,936 | 218,189 |
| `r6c_conventional_external_bofn3_saas_generous` | 3,376 | 9,001 | 9,001 |
| `r6c_vertical_parallel_gpbo_generous_d3652` | 248 | 1,240 | 2,481 |
| `r6c_conventional_external_gpbo_generous_d3652` | 47 | 237 | 474 |
| `r6c_vertical_parallel_saasbo_generous_d3652` | 83,101 | 139,173 | 255,647 |
| `r6c_conventional_external_saasbo_generous_d3652` | 2,680 | 78,309 | 151,619 |
