# What the SAAS comparison costs: the SAAS cost model

Made 2026-12-09T04:47:28Z by `python -m twin.opt.saas6 estimate` (`twin/opt/saas6_cost.py`) from `timings.jsonl`. CPU-hours on one CPU of the timing fits' machine; 12 seeds; the GP's cap 600. Everything is simulated.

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

`as_is`: the GP is kept as it is once its rows pass the cap (`gp.Node.fit`'s rule, the default GP's too). `refresh_past_cap`: a fit at n = 600 at every further result instead. `low` extrapolates the chain's power law past the largest n timed; `high` grows it as n^3 from there.

| scenario | chain past the n timed | horizon | CPU-hours | automated lab | conventional lab | longest run (h) |
|---|---|---|---|---|---|---|
| as_is | low | 2y | 286 | 277 | 9 | 23.1 |
| as_is | low | 5y | 524 | 462 | 62 | 38.5 |
| as_is | low | 10y | 725 | 464 | 261 | 38.7 |
| as_is | high | 2y | 531 | 522 | 9 | 43.5 |
| as_is | high | 5y | 931 | 850 | 80 | 70.8 |
| as_is | high | 10y | 1,358 | 852 | 505 | 71.0 |
| refresh_past_cap | low | 2y | 773 | 764 | 9 | 63.7 |
| refresh_past_cap | low | 5y | 2,968 | 2,906 | 62 | 242.2 |
| refresh_past_cap | low | 10y | 6,761 | 6,445 | 316 | 537.1 |
| refresh_past_cap | high | 2y | 1,749 | 1,740 | 9 | 145.0 |
| refresh_past_cap | high | 5y | 6,854 | 6,774 | 80 | 564.5 |
| refresh_past_cap | high | 10y | 15,706 | 15,064 | 642 | 1,255.3 |

## One run, by lab and campaign (`as_is`, `low`)

| horizon | lab | engine CPU-h | acquisitions CPU-h | campaign | results | fits | NUTS CPU-h | run CPU-h |
|---|---|---|---|---|---|---|---|---|
| 2y | vertical | 0.07 | 0.00 | flaime_al | 974 | 598 | 21.63 | 23.09 |
| 2y | vertical | 0.07 | 0.00 | onr_cu | 268 | 266 | 1.39 | 23.09 |
| 2y | conventional | 0.01 | 0.00 | flaime_al | 166 | 164 | 0.73 | 0.75 |
| 2y | conventional | 0.01 | 0.00 | onr_cu | 6 | 4 | 0.00 | 0.75 |
| 5y | vertical | 0.17 | 0.00 | flaime_al | 2,133 | 598 | 21.63 | 38.49 |
| 5y | vertical | 0.17 | 0.00 | onr_cu | 1,016 | 598 | 16.69 | 38.49 |
| 5y | conventional | 0.03 | 0.00 | flaime_al | 367 | 365 | 5.14 | 5.20 |
| 5y | conventional | 0.03 | 0.00 | onr_cu | 22 | 20 | 0.02 | 5.20 |
| 10y | vertical | 0.34 | 0.00 | flaime_al | 3,828 | 598 | 21.63 | 38.66 |
| 10y | vertical | 0.34 | 0.00 | onr_cu | 2,251 | 598 | 16.69 | 38.66 |
| 10y | conventional | 0.07 | 0.00 | flaime_al | 642 | 598 | 21.63 | 21.76 |
| 10y | conventional | 0.07 | 0.00 | onr_cu | 55 | 53 | 0.06 | 21.76 |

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
| `r6c_vertical_parallel_saasbo_generous` | 83,114 | 138,565 | 255,039 |
| `r6c_conventional_external_saasbo_generous` | 2,692 | 18,706 | 24,135 |
| `r6c_vertical_parallel_bofn3_saas_generous` | 101,242 | 205,936 | 218,189 |
| `r6c_conventional_external_bofn3_saas_generous` | 3,376 | 9,001 | 9,001 |
| `r6c_vertical_parallel_gpbo_generous_d3652` | 248 | 1,240 | 2,481 |
| `r6c_conventional_external_gpbo_generous_d3652` | 47 | 237 | 474 |
| `r6c_vertical_parallel_saasbo_generous_d3652` | 83,114 | 139,185 | 255,660 |
| `r6c_conventional_external_saasbo_generous_d3652` | 2,692 | 78,322 | 151,631 |
