### Measured: CPU-hours a run, one year (this runner, one thread a run)

The run's own CPU: engine, HPC stream (64x) and planner. The recommendation hook (item 4) is timed apart.

| Lab | Planner | Seeds | CPU-h a run | Mean | 12 seeds | 16 seeds | Hook, CPU-h a run |
|---|---|---|---|---|---|---|---|
| automated lab | gpbo7 | 0, 2, 3 | 1.98, 1.54, 1.99 | 1.84 | 22.0 | 29.4 | 0.02, 0.02, 0.02 |
| automated lab | old gpbo | 0, 1, 2, 3 | 0.23, 0.26, 0.22, 0.25 | 0.24 | 2.9 | 3.9 | 0.01, 0.02, 0.01, 0.02 |
| automated lab | filtered random | 0, 1, 2, 3 | 0.54, 0.63, 0.51, 0.51 | 0.55 | 6.5 | 8.7 | 0.02, 0.04, 0.02, 0.03 |
| automated lab | random | 0, 1, 2, 3 | 0.24, 0.25, 0.24, 0.24 | 0.24 | 2.9 | 3.8 | 0.01, 0.02, 0.01, 0.02 |
| conventional lab | gpbo7 | 0, 1 | 0.40, 0.40 | 0.40 | 4.8 | 6.4 | 0.01, 0.01 |
| conventional lab | old gpbo | 0, 1 | 0.19, 0.16 | 0.18 | 2.1 | 2.8 | 0.00, 0.01 |
| conventional lab | filtered random | 0, 1 | 0.27, 0.28 | 0.27 | 3.3 | 4.4 | 0.01, 0.01 |
| conventional lab | random | 0, 1 | 0.20, 0.19 | 0.20 | 2.4 | 3.2 | 0.01, 0.01 |

### Projected: three and five years, 12 and 16 seeds (CPU-hours)

From the measured year (above), by the rules in `cost8.py`'s docstring. `gpbo7`, warm: the same with its later picks warm-started (`bo7._BO7.WARM_GENS = 25`; a search's GA CPU x 0.66, from `warm/warm8.md`).

| Lab | Planner | Seeds | 3 years, a seed | 12 seeds | 16 seeds | 5 years, a seed | 12 seeds | 16 seeds |
|---|---|---|---|---|---|---|---|---|
| automated lab | gpbo7 | 0, 2, 3 | 36.4 | 437 | 583 | 107.4 | 1289 | 1718 |
| automated lab | gpbo7, warm | 0, 2, 3 | 25.6 | 307 | 410 | 76.7 | 920 | 1227 |
| automated lab | old gpbo | 0, 1, 2, 3 | 0.8 | 9 | 12 | 1.3 | 16 | 21 |
| automated lab | filtered random | 0, 1, 2, 3 | 2.6 | 31 | 41 | 5.8 | 69 | 92 |
| automated lab | random | 0, 1, 2, 3 | 0.7 | 9 | 12 | 1.2 | 14 | 19 |
| conventional lab | gpbo7 | 0, 1 | 1.7 | 20 | 27 | 3.3 | 39 | 52 |
| conventional lab | gpbo7, warm | 0, 1 | 1.4 | 16 | 22 | 2.6 | 31 | 41 |
| conventional lab | old gpbo | 0, 1 | 0.6 | 7 | 10 | 1.0 | 12 | 16 |
| conventional lab | filtered random | 0, 1 | 1.1 | 13 | 17 | 2.1 | 26 | 34 |
| conventional lab | random | 0, 1 | 0.6 | 7 | 10 | 1.0 | 12 | 16 |

`gpbo7`, year 1 and its searches (from its decision logs):

| Run | CPU-h, year 1 (searches / rest) | Campaign | Searches | A year, at the last 60 days' rate | b | Late CPU s a search (rows) | Rows at the end |
|---|---|---|---|---|---|---|---|
| automated lab, s0 | 1.98 (1.73 / 0.25) | flaime_al | 265 | 548 | 0.89 | 47.4 (295) | 384 |
| automated lab, s0 | 1.98 (1.73 / 0.25) | onr_cu | 38 | 231 | 0.50 | 5.0 (3) | 6 |
| automated lab, s2 | 1.54 (1.31 / 0.23) | flaime_al | 241 | 523 | 1.10 | 37.6 (271) | 363 |
| automated lab, s2 | 1.54 (1.31 / 0.23) | onr_cu | 12 | 73 | 0.50 | 5.8 (6) | 12 |
| automated lab, s3 | 1.99 (1.74 / 0.25) | flaime_al | 264 | 481 | 0.83 | 39.5 (330) | 400 |
| automated lab, s3 | 1.99 (1.74 / 0.25) | onr_cu | 70 | 256 | 0.00 | 7.4 (49) | 67 |
| conventional lab, s0 | 0.40 (0.16 / 0.23) | flaime_al | 120 | 189 | 0.39 | 5.6 (55) | 62 |
| conventional lab, s1 | 0.40 (0.17 / 0.23) | flaime_al | 112 | 158 | 0.41 | 5.2 (51) | 60 |
| conventional lab, s1 | 0.40 (0.17 / 0.23) | onr_cu | 15 | 49 | 0.50 | 4.0 (3) | 3 |
