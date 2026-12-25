### Measured: CPU-hours a run, one year (this runner, one thread a run)

| Lab | Planner | Seeds | CPU-h a run | 12 seeds | 16 seeds |
|---|---|---|---|---|---|
| automated lab | random | 0, 1, 2, 3 | 0.21, 0.24, 0.23, 0.24 | 2.8 | 3.7 |
| automated lab | old gpbo | 0, 3 | 0.63, 0.26 | 5.3 | 7.1 |
| automated lab | gpbo7 | 0, 3 | 2.13, 2.75 | 29.3 | 39.1 |
| conventional lab | random | 0, 1, 2 | 0.23, 0.23, 0.22 | 2.7 | 3.6 |
| conventional lab | old gpbo | 0, 1, 2 | 0.22, 0.23, 0.20 | 2.6 | 3.4 |
| conventional lab | gpbo7 | 0, 1 | 0.43, 0.42 | 5.1 | 6.9 |

### Projected: `gpbo7` for five years, and `saasbo7` for one year

| Run | CPU-h, year 1 (searches / engine) | Years 2-5: searches, refits (h) | Five years (h) | `saasbo7`, year 1 (h) |
|---|---|---|---|---|
| automated lab, s0 | 2.13 (1.90 / 0.23) | 151.4, 15.7 | 170.2 | 56.5 |
| automated lab, s3 | 2.75 (2.51 / 0.24) | 108.5, 24.9 | 137.1 | 69.6 |
| conventional lab, s0 | 0.43 (0.21 / 0.23) | 1.5, 0.0 | 2.9 | 2.2 |
| conventional lab, s1 | 0.43 (0.20 / 0.23) | 1.3, 0.0 | 2.7 | 2.1 |

Per campaign (year 1's searches, the fitted growth b of a search's CPU with rows, the last 60 days' mean CPU a search):

| Run | Campaign | Searches | A year, at the last 60 days' rate | b | Late CPU s a search (rows) | Rows at the end |
|---|---|---|---|---|---|---|
| automated lab, s0 | flaime_al | 254 | 584 | 1.07 | 51.2 (305) | 414 |
| automated lab, s0 | onr_cu | 26 | 167 | 0.50 | 7.3 (3) | 3 |
| automated lab, s3 | flaime_al | 277 | 420 | 0.92 | 69.2 (321) | 387 |
| automated lab, s3 | onr_cu | 76 | 292 | 0.00 | 11.0 (43) | 64 |
| conventional lab, s0 | flaime_al | 86 | 170 | 0.00 | 8.1 (38) | 45 |
| conventional lab, s1 | flaime_al | 93 | 158 | 0.00 | 7.4 (30) | 34 |

Inputs of the projection: MAP fit CPU s against rows 100: 0.8, 200: 2.4, 400: 28.5, 800: 216.2 (extended past 800 rows as rows^2.92); NUTS fit CPU s against rows 13: 12, 25: 22, 31: 22, 50: 22, 88: 24, 100: 29, 148: 45, 276: 143, 327: 222 (extended as rows^3); SAAS search time / MAP search time 5.0x at 22 rows, 16.2x at 118 rows.
