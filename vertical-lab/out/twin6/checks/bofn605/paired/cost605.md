### CPU-hours a run (this runner, one thread a run)

| Run | Ended on day | CPU-h measured (engine / decisions) | One year | Three years | Five years |
|---|---|---|---|---|---|
| conventional_bofn7_s0 | 365 | 1.11 (0.29 / 0.82) | 1.11 | 3.4 | 5.8 |
| conventional_bofn7_s1 | 365 | 1.22 (0.29 / 0.93) | 1.22 | 5.9 | 9.8 |
| conventional_gpbo7_s0 | 365 | 0.60 (0.30 / 0.30) | 0.60 | 1.8 | 3.0 |
| conventional_gpbo7_s1 | 365 | 0.55 (0.29 / 0.26) | 0.55 | 11.6 | 18.6 |
| conventional_random_uniform_s0 | 365 | 0.28 (0.28 / 0.00) | 0.28 | 0.8 | 1.4 |
| conventional_random_uniform_s1 | 365 | 0.30 (0.30 / 0.00) | 0.30 | 0.9 | 1.5 |
| vertical_bofn7_s1 | 256 | 2.20 (0.23 / 1.97) | 4.38 | 23.9 | 54.1 |
| vertical_gpbo7_s0 | 365 | 1.31 (0.16 / 1.14) | 1.31 | 37.0 | 114.2 |
| vertical_gpbo7_s1 | 293 | 1.60 (0.38 / 1.22) | 2.61 | 20.0 | 52.2 |
| vertical_random_uniform_s0 | 365 | 0.25 (0.25 / 0.00) | 0.25 | 0.8 | 1.3 |
| vertical_random_uniform_s1 | 365 | 0.27 (0.27 / 0.00) | 0.27 | 0.8 | 1.4 |

### The full rerun: CPU-hours per lab (mean run times seeds)

| Lab | Planner | Runs behind it | Year 1 a run | 1 y, 12 seeds | 1 y, 16 seeds | 3 y, 12 | 3 y, 16 | 5 y, 12 | 5 y, 16 |
|---|---|---|---|---|---|---|---|---|---|
| automated lab | bofn7 | 1 (1 stopped, carried on) | 4.38 | 53 | 70 | 287 | 382 | 649 | 866 |
| automated lab | gpbo7 | 2 (1 stopped, carried on) | 1.96 | 24 | 31 | 342 | 456 | 998 | 1331 |
| automated lab | random | 2 | 0.26 | 3 | 4 | 9 | 13 | 16 | 21 |
| conventional lab | bofn7 | 2 | 1.16 | 14 | 19 | 56 | 74 | 94 | 125 |
| conventional lab | gpbo7 | 2 | 0.58 | 7 | 9 | 81 | 107 | 130 | 173 |
| conventional lab | random | 2 | 0.29 | 3 | 5 | 10 | 14 | 17 | 23 |

Both labs together:

| Planner | 1 y, 12 seeds | 1 y, 16 seeds | 3 y, 12 | 3 y, 16 | 5 y, 12 | 5 y, 16 |
|---|---|---|---|---|---|---|
| bofn7 | 67 | 89 | 342 | 456 | 743 | 991 |
| gpbo7 | 30 | 41 | 422 | 563 | 1128 | 1504 |
| random | 7 | 9 | 20 | 26 | 33 | 44 |

Per campaign: decisions, the pace of the last 60 days, the growth b of a search's CPU with rows, the full refit time against rows (the larger of the run's own fit log and round 7's MAP benchmark), rows at the end:

| Run | Campaign | Decisions (days) | A year at the late pace | b | Late search CPU s (rows) | Refit s at 100 / 400 rows | Rows at the end |
|---|---|---|---|---|---|---|---|
| conventional_bofn7_s0 | flaime_al | 137 (110–364) | 219 | 0.00 | 13.7 (91) | 2.9 / 28.5 | 100 |
| conventional_bofn7_s1 | flaime_al | 137 (110–365) | 189 | 0.00 | 18.4 (92) | 3.1 / 28.5 | 102 |
| conventional_bofn7_s1 | onr_cu | 6 (334–359) | 88 | 0.50 | 4.8 (36) | 51.3 / 51.3 | 36 |
| conventional_gpbo7_s0 | flaime_al | 99 (131–362) | 170 | 0.00 | 5.8 (63) | 6.3 / 28.5 | 70 |
| conventional_gpbo7_s1 | flaime_al | 91 (166–364) | 182 | 0.00 | 5.0 (58) | 695.5 / 695.5 | 68 |
| conventional_gpbo7_s1 | onr_cu | 1 (362–362) | 365 | 0.50 | 5.1 (40) | 0.8 / 28.5 | 40 |
| vertical_bofn7_s1 | flaime_al | 179 (122–255) | 706 | 0.09 | 32.2 (187) | 2.4 / 28.5 | 296 |
| vertical_gpbo7_s0 | flaime_al | 248 (141–365) | 517 | 1.13 | 36.7 (303) | 0.8 / 28.5 | 381 |
| vertical_gpbo7_s0 | onr_cu | 7 (358–364) | 426 | 0.50 | 9.0 (261) | 0.8 / 28.5 | 273 |
| vertical_gpbo7_s1 | flaime_al | 210 (161–292) | 633 | 0.39 | 20.2 (330) | 7.5 / 28.5 | 439 |

Method: (``acqopt591/round7/cost7.py``), with the refit cost measured in the run itself rather than taken from a separate benchmark, and a run stopped before day 365 carried on to day 365 first: * a decision's CPU is its wall time times the run's CPU / wall (the runs shared the machine), split into its model updates (``fit_s``) and its search (the rest); * a run that stopped at day D < 365 (``run605.py``'s deadline): decisions from D to 365 at the rate of its last 60 days, each at the last 60 days' mean search CPU grown as rows^b, rows growing in proportion to time; refits as below; the engine's own CPU (the run's CPU less its decisions) times 365 / D; * years 2-5: decisions at year 1's last-60-day rate; rows grow in proportion to time (five times year 1's by year 5); a search's CPU grows as rows^b, b fitted log-log on the run's own searches (rows >= 30, at least 0); every model (``gpbo7``: one per measured quantity; ``bofn7``: one per node) is refit at every 10 % more rows, at the larger of two fit times against rows: a log-log line through the run's own full refits (``fit_log``, which reach only year 1's rows) and round 7's MAP fit benchmark (``acqopt591/round7/fitcost/fitcost.json``, 25-800 rows, past 800 extended with its 400-800 slope), so that the Cholesky's growth past year 1's rows is not extrapolated from small fits; conditioning in between (its cost is in the searches); the engine's own CPU each year as in year 1; * random search is the engine alone: year 1's CPU each year.
