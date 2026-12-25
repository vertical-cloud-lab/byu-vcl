| Lab | Campaign | Planner | Seeds (crashed) | Best true utility | New alloys tested | Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Repeat lots | T1 / T2 hits (own seed's targets) | T1 hits (round 6's) | CPU-h a run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | old gpbo | 1 (0) | 0.665 | 162.0 | 1.92 | 2.92 | 0.15 | 0.00 | 0 / 0 | 1 | 0.63 |
| automated lab | flaime_al | gpbo7 | 1 (0) | 0.823 | 414.0 | 0.25 | 1.26 | 0.52 | 0.00 | 1 / 1 | 1 | 2.13 |
| automated lab | flaime_al | random | 4 (0) | 0.579 ± 0.155 | 67.0 ± 16.7 | 6.91 ± 0.34 | 7.91 ± 0.34 | 0.10 ± 0.00 | 0.00 ± 0.00 | 0 / 0 | 3 | 0.23 |
| automated lab | onr_cu | old gpbo | 1 (0) | 0.000 | 10.0 | 1.50 | 6.30 | 0.10 | 0.37 | 0 / 0 | 0 | 0.63 |
| automated lab | onr_cu | gpbo7 | 1 (0) | 0.000 | 1.0 | 7.00 | 38.00 | 0.24 | 0.21 | 0 / 0 | 0 | 2.13 |
| automated lab | onr_cu | random | 4 (0) | 0.000 ± 0.000 | 24.0 ± 17.4 | 0.85 ± 0.49 | 4.29 ± 2.41 | 0.10 ± 0.01 | 0.20 ± 0.05 | 0 / 0 | 0 | 0.23 |
| conventional lab | flaime_al | gpbo7 | 2 (0) | 0.751 ± 0.041 | 39.0 ± 8.5 | 1.52 ± 0.55 | 2.70 ± 0.55 | 0.16 ± 0.00 | 0.00 ± 0.00 | 1 / 0 | 2 | 0.43 |
| conventional lab | flaime_al | random | 1 (0) | 0.738 | 11.0 | 8.09 | 9.18 | 0.12 | 0.00 | 0 / 0 | 1 | 0.23 |
| conventional lab | onr_cu | gpbo7 | 2 (0) | 0.000 ± 0.000 | 0.5 ± 0.7 | 7.00 | 20.00 | 0.09 ± 0.01 | 0.00 ± 0.00 | 0 / 0 | 0 | 0.43 |
| conventional lab | onr_cu | random | 1 (0) | 0.000 | 2.0 | 4.50 | 8.50 | 0.14 | 0.00 | 0 / 0 | 0 | 0.23 |

Designs started with any setting within 5 % of a bound, designs in flight at the end, and CPU-h per seed:

| Lab | Campaign | Planner | Any setting at a bound | In flight at the end | CPU-h per seed |
|---|---|---|---|---|---|
| automated lab | flaime_al | old gpbo | 0.75 | 0.0 | 0.63 |
| automated lab | flaime_al | gpbo7 | 0.97 | 7.0 | 2.13 |
| automated lab | flaime_al | random | 0.57 ± 0.02 | 0.0 ± 0.0 | 0.21, 0.24, 0.23, 0.24 |
| automated lab | onr_cu | old gpbo | 0.47 | 14.0 | 0.63 |
| automated lab | onr_cu | gpbo7 | 0.73 | 20.0 | 2.13 |
| automated lab | onr_cu | random | 0.45 ± 0.04 | 19.0 ± 7.3 | 0.21, 0.24, 0.23, 0.24 |
| conventional lab | flaime_al | gpbo7 | 0.67 ± 0.01 | 6.5 ± 2.1 | 0.43, 0.42 |
| conventional lab | flaime_al | random | 0.68 | 1.0 | 0.23 |
| conventional lab | onr_cu | gpbo7 | 0.40 ± 0.07 | 11.0 ± 0.0 | 0.43, 0.42 |
| conventional lab | onr_cu | random | 0.47 | 6.0 | 0.23 |

The new planners' searches (decision logs; one record a search) and model updates (per quantity, summed over seeds; `same`: no new rows):

| Lab | Campaign | Planner | Searches a run | Per simulated day (run / last 60 days) | Median s a search | Picks with a setting at a bound | Updates |
|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | gpbo7 | 254 | 1.19 / 1.60 | 18.3 | 0.99 | same 567, cond 514, fit 189 |
| automated lab | onr_cu | gpbo7 | 26 | 0.46 / 0.43 | 9.0 | 0.88 | same 123, fit 29, cond 4 |
| conventional lab | flaime_al | gpbo7 | 90 | 0.44 / 0.45 | 8.9 | 0.82 | same 615, cond 154, fit 126 |

Runs stopped for time (not crashed; out of the means above), with the planner's own measured best on the day they stopped (its noisy readings, not the true utility):

| Run | Campaign | Day | Measured best | Searches | Alloys tested |
|---|---|---|---|---|---|
| vertical_gpbo7_s1 | flaime_al | 290.6 | 0.955 | 196 | 272 |
| vertical_gpbo7_s2 | flaime_al | 300.1 | 0.936 | 196 | 217 |

Paired differences in best true utility (same lab, campaign and seed):

| Lab | Campaign | Comparison | Seeds | Mean difference | Wins / losses | Per seed |
|---|---|---|---|---|---|---|
| automated lab | flaime_al | gpbo7 − random | 1 | +0.303 | 1 / 0 | +0.303 |
| automated lab | flaime_al | gpbo7 − old gpbo | 1 | +0.158 | 1 / 0 | +0.158 |
| automated lab | flaime_al | old gpbo − random | 1 | +0.145 | 1 / 0 | +0.145 |
| automated lab | onr_cu | gpbo7 − random | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | gpbo7 − old gpbo | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | old gpbo − random | 1 | +0.000 | 0 / 0 | +0.000 |
| conventional lab | flaime_al | gpbo7 − random | 1 | +0.042 | 1 / 0 | +0.042 |
| conventional lab | onr_cu | gpbo7 − random | 1 | +0.000 | 0 / 0 | +0.000 |

No run's best true utility is above its seed's oracle (18 run-campaigns checked).

Aluminum's failed designs by the step that ended them (sum over seeds):

| Lab | Planner | atomize | powder | print: density | print: cracks | print: both | other |
|---|---|---|---|---|---|---|---|
| automated lab | old gpbo | 33 | 162 | 77 | 9 | 30 | 0 |
| automated lab | gpbo7 | 15 | 23 | 55 | 3 | 6 | 0 |
| automated lab | random | 113 | 993 | 449 | 92 | 200 | 0 |
| conventional lab | gpbo7 | 20 | 37 | 34 | 12 | 11 | 0 |
| conventional lab | random | 10 | 58 | 9 | 3 | 9 | 0 |
