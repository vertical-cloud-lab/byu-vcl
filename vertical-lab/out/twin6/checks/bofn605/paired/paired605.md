At each seed's common day (the earliest day any of that lab and seed's runs ended on; a run that reached its wall-clock deadline ended early). Mean ± SD over seeds.

| Lab | Campaign | Planner | Common days | Best true utility | Recommended true utility | Alloys tested | Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Repeat lots |
|---|---|---|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | bofn7 | 256 | 0.817 | 0.000 | 185.0 | 0.49 | 1.62 | 0.21 | 0.00 |
| automated lab | flaime_al | gpbo7 | 365, 256 | 0.849 ± 0.020 | 0.743 ± 0.045 | 277.0 ± 53.7 | 0.38 ± 0.08 | 1.40 ± 0.09 | 0.36 ± 0.03 | 0.00 ± 0.00 |
| automated lab | flaime_al | random | 365, 256 | 0.722 ± 0.037 | 0.000 ± 0.000 | 45.0 ± 5.7 | 7.42 ± 0.07 | 8.45 ± 0.12 | 0.10 ± 0.00 | 0.00 ± 0.00 |
| automated lab | onr_cu | bofn7 | 256 | 0.000 | 0.000 | 1.0 | 3.00 | 23.00 | 0.07 | 0.35 |
| automated lab | onr_cu | gpbo7 | 365, 256 | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.5 ± 2.1 | 3.67 | 18.67 | 0.09 ± 0.01 | 0.49 ± 0.04 |
| automated lab | onr_cu | random | 365, 256 | 0.000 ± 0.000 | 0.000 ± 0.000 | 4.5 ± 4.9 | 1.69 ± 0.44 | 13.12 ± 9.72 | 0.11 ± 0.01 | 0.08 ± 0.03 |
| conventional lab | flaime_al | bofn7 | 365, 365 | 0.768 ± 0.003 | 0.385 ± 0.545 | 58.5 ± 0.7 | 0.58 ± 0.01 | 1.74 ± 0.01 | 0.15 ± 0.07 | 0.00 ± 0.00 |
| conventional lab | flaime_al | gpbo7 | 365, 365 | 0.768 ± 0.017 | 0.390 ± 0.551 | 44.0 ± 0.0 | 1.18 ± 0.13 | 2.32 ± 0.13 | 0.20 ± 0.02 | 0.00 ± 0.00 |
| conventional lab | flaime_al | random | 365, 365 | 0.217 ± 0.307 | 0.217 ± 0.307 | 11.0 ± 2.8 | 8.44 ± 2.36 | 9.48 ± 2.31 | 0.09 ± 0.01 | 0.00 ± 0.00 |
| conventional lab | onr_cu | bofn7 | 365, 365 | 0.209 ± 0.295 | 0.209 ± 0.295 | 2.0 ± 1.4 | 4.83 ± 3.06 | 14.17 ± 9.66 | 0.09 ± 0.00 | 0.00 ± 0.00 |
| conventional lab | onr_cu | gpbo7 | 365, 365 | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.5 ± 2.1 | 4.00 | 8.00 | 0.12 ± 0.01 | 0.00 ± 0.00 |
| conventional lab | onr_cu | random | 365, 365 | 0.202 ± 0.285 | 0.202 ± 0.285 | 1.5 ± 0.7 | 7.00 ± 5.66 | 16.50 ± 9.19 | 0.07 ± 0.02 | 0.00 ± 0.00 |

Where each run ended (its row's own measures, below, are at that day):

- conventional_bofn7_s0: day 365
- conventional_bofn7_s1: day 365
- conventional_gpbo7_s0: day 365
- conventional_gpbo7_s1: day 365
- conventional_random_uniform_s0: day 365
- conventional_random_uniform_s1: day 365
- vertical_bofn7_s1: day 256 (stopped at its wall-clock deadline)
- vertical_gpbo7_s0: day 365
- vertical_gpbo7_s1: day 293 (stopped at its wall-clock deadline)
- vertical_random_uniform_s0: day 365
- vertical_random_uniform_s1: day 365

At each run's own end:

| Lab | Campaign | Planner | Seeds (crashed) | Best true utility | Recommended true utility | Alloys tested | Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Any setting at a bound | Repeat lots | Reprints (tested) | T1 / T2 hits | CPU-h a run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | bofn7 | 2 (1) | 0.408 ± 0.578 | 0.000 | 185.0 | 0.49 | 1.62 | 0.21 | 0.86 | 0.00 | 16 (15) | 1 / 1 | 2.20 |
| automated lab | flaime_al | gpbo7 | 2 (0) | 0.849 ± 0.020 | 0.743 ± 0.045 | 337.5 ± 31.8 | 0.34 ± 0.03 | 1.36 ± 0.04 | 0.39 ± 0.00 | 0.94 ± 0.02 | 0.00 ± 0.00 | 0 (0), 0 (0) | 2 / 2 | 1.45 |
| automated lab | flaime_al | random | 2 (0) | 0.746 ± 0.004 | 0.000 ± 0.000 | 70.5 ± 30.4 | 6.94 ± 0.60 | 7.94 ± 0.60 | 0.10 ± 0.00 | 0.55 ± 0.01 | 0.00 ± 0.00 | 0 (0), 0 (0) | 1 / 0 | 0.26 |
| automated lab | onr_cu | bofn7 | 2 (1) | 0.000 ± 0.000 | 0.000 | 1.0 | 3.00 | 23.00 | 0.07 | 0.39 | 0.35 | – | 0 / 0 | 2.20 |
| automated lab | onr_cu | gpbo7 | 2 (0) | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.5 ± 2.1 | 3.67 | 18.67 | 0.09 ± 0.01 | 0.43 ± 0.01 | 0.49 ± 0.03 | – | 0 / 0 | 1.45 |
| automated lab | onr_cu | random | 2 (0) | 0.000 ± 0.000 | 0.000 ± 0.000 | 24.0 ± 22.6 | 0.94 ± 0.62 | 4.22 ± 2.86 | 0.11 ± 0.01 | 0.48 ± 0.03 | 0.14 ± 0.12 | – | 0 / 0 | 0.26 |
| conventional lab | flaime_al | bofn7 | 2 (0) | 0.768 ± 0.003 | 0.385 ± 0.545 | 58.5 ± 0.7 | 0.58 ± 0.01 | 1.74 ± 0.01 | 0.15 ± 0.07 | 0.70 ± 0.19 | 0.00 ± 0.00 | 0 (0), 2 (1) | 1 / 0 | 1.16 |
| conventional lab | flaime_al | gpbo7 | 2 (0) | 0.768 ± 0.017 | 0.390 ± 0.551 | 44.0 ± 0.0 | 1.18 ± 0.13 | 2.32 ± 0.13 | 0.20 ± 0.02 | 0.74 ± 0.01 | 0.00 ± 0.00 | 0 (0), 0 (0) | 1 / 0 | 0.58 |
| conventional lab | flaime_al | random | 2 (0) | 0.217 ± 0.307 | 0.217 ± 0.307 | 11.0 ± 2.8 | 8.44 ± 2.36 | 9.48 ± 2.31 | 0.09 ± 0.01 | 0.54 ± 0.04 | 0.00 ± 0.00 | 0 (0), 0 (0) | 0 / 0 | 0.29 |
| conventional lab | onr_cu | bofn7 | 2 (0) | 0.209 ± 0.295 | 0.209 ± 0.295 | 2.0 ± 1.4 | 4.83 ± 3.06 | 14.17 ± 9.66 | 0.09 ± 0.00 | 0.40 ± 0.02 | 0.00 ± 0.00 | – | 0 / 0 | 1.16 |
| conventional lab | onr_cu | gpbo7 | 2 (0) | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.5 ± 2.1 | 4.00 | 8.00 | 0.12 ± 0.01 | 0.52 ± 0.03 | 0.00 ± 0.00 | – | 0 / 0 | 0.58 |
| conventional lab | onr_cu | random | 2 (0) | 0.202 ± 0.285 | 0.202 ± 0.285 | 1.5 ± 0.7 | 7.00 ± 5.66 | 16.50 ± 9.19 | 0.07 ± 0.02 | 0.37 ± 0.10 | 0.00 ± 0.00 | – | 0 / 0 | 0.29 |

Paired differences (same lab, campaign and seed):

| Lab | Campaign | Comparison | Measure | Seeds | Mean difference | Wins / losses | Per seed |
|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | bofn7 − gpbo7 | best true | 2 | -0.441 | 0 / 2 | -0.835, -0.046 |
| automated lab | flaime_al | bofn7 − gpbo7 | recommended true | 1 | -0.774 | 0 / 1 | -0.774 |
| automated lab | flaime_al | bofn7 − random | best true | 2 | -0.337 | 1 / 1 | -0.748, +0.074 |
| automated lab | flaime_al | bofn7 − random | recommended true | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | flaime_al | gpbo7 − random | best true | 2 | +0.103 | 2 / 0 | +0.087, +0.120 |
| automated lab | flaime_al | gpbo7 − random | recommended true | 2 | +0.743 | 2 / 0 | +0.711, +0.774 |
| automated lab | onr_cu | bofn7 − gpbo7 | best true | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| automated lab | onr_cu | bofn7 − gpbo7 | recommended true | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | bofn7 − random | best true | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| automated lab | onr_cu | bofn7 − random | recommended true | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | gpbo7 − random | best true | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| automated lab | onr_cu | gpbo7 − random | recommended true | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| conventional lab | flaime_al | bofn7 − gpbo7 | best true | 2 | +0.001 | 1 / 1 | +0.015, -0.014 |
| conventional lab | flaime_al | bofn7 − gpbo7 | recommended true | 2 | -0.004 | 1 / 1 | +0.770, -0.779 |
| conventional lab | flaime_al | bofn7 − random | best true | 2 | +0.551 | 2 / 0 | +0.770, +0.332 |
| conventional lab | flaime_al | bofn7 − random | recommended true | 2 | +0.168 | 1 / 1 | +0.770, -0.434 |
| conventional lab | flaime_al | gpbo7 − random | best true | 2 | +0.551 | 2 / 0 | +0.756, +0.346 |
| conventional lab | flaime_al | gpbo7 − random | recommended true | 2 | +0.173 | 1 / 0 | +0.000, +0.346 |
| conventional lab | onr_cu | bofn7 − gpbo7 | best true | 2 | +0.209 | 1 / 0 | +0.000, +0.417 |
| conventional lab | onr_cu | bofn7 − gpbo7 | recommended true | 2 | +0.209 | 1 / 0 | +0.000, +0.417 |
| conventional lab | onr_cu | bofn7 − random | best true | 2 | +0.007 | 1 / 0 | +0.000, +0.014 |
| conventional lab | onr_cu | bofn7 − random | recommended true | 2 | +0.007 | 1 / 0 | +0.000, +0.014 |
| conventional lab | onr_cu | gpbo7 − random | best true | 2 | -0.202 | 0 / 1 | +0.000, -0.403 |
| conventional lab | onr_cu | gpbo7 − random | recommended true | 2 | -0.202 | 0 / 1 | +0.000, -0.403 |
| automated lab | flaime_al | bofn7 − gpbo7 | best true, common day | 1 | -0.046 | 0 / 1 | -0.046 |
| automated lab | flaime_al | bofn7 − gpbo7 | recommended true, common day | 1 | -0.774 | 0 / 1 | -0.774 |
| automated lab | flaime_al | bofn7 − random | best true, common day | 1 | +0.121 | 1 / 0 | +0.121 |
| automated lab | flaime_al | bofn7 − random | recommended true, common day | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | flaime_al | gpbo7 − random | best true, common day | 2 | +0.127 | 2 / 0 | +0.087, +0.167 |
| automated lab | flaime_al | gpbo7 − random | recommended true, common day | 2 | +0.743 | 2 / 0 | +0.711, +0.774 |
| automated lab | onr_cu | bofn7 − gpbo7 | best true, common day | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | bofn7 − gpbo7 | recommended true, common day | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | bofn7 − random | best true, common day | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | bofn7 − random | recommended true, common day | 1 | +0.000 | 0 / 0 | +0.000 |
| automated lab | onr_cu | gpbo7 − random | best true, common day | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| automated lab | onr_cu | gpbo7 − random | recommended true, common day | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| conventional lab | flaime_al | bofn7 − gpbo7 | best true, common day | 2 | +0.001 | 1 / 1 | +0.015, -0.013 |
| conventional lab | flaime_al | bofn7 − gpbo7 | recommended true, common day | 2 | -0.004 | 1 / 1 | +0.770, -0.779 |
| conventional lab | flaime_al | bofn7 − random | best true, common day | 2 | +0.551 | 2 / 0 | +0.770, +0.332 |
| conventional lab | flaime_al | bofn7 − random | recommended true, common day | 2 | +0.168 | 1 / 1 | +0.770, -0.434 |
| conventional lab | flaime_al | gpbo7 − random | best true, common day | 2 | +0.551 | 2 / 0 | +0.756, +0.346 |
| conventional lab | flaime_al | gpbo7 − random | recommended true, common day | 2 | +0.173 | 1 / 0 | +0.000, +0.346 |
| conventional lab | onr_cu | bofn7 − gpbo7 | best true, common day | 2 | +0.209 | 1 / 0 | +0.000, +0.417 |
| conventional lab | onr_cu | bofn7 − gpbo7 | recommended true, common day | 2 | +0.209 | 1 / 0 | +0.000, +0.417 |
| conventional lab | onr_cu | bofn7 − random | best true, common day | 2 | +0.007 | 1 / 0 | +0.000, +0.014 |
| conventional lab | onr_cu | bofn7 − random | recommended true, common day | 2 | +0.007 | 1 / 0 | +0.000, +0.014 |
| conventional lab | onr_cu | gpbo7 − random | best true, common day | 2 | -0.202 | 0 / 1 | +0.000, -0.403 |
| conventional lab | onr_cu | gpbo7 − random | recommended true, common day | 2 | -0.202 | 0 / 1 | +0.000, -0.403 |

Per run:

| Run | Status | Campaign | Best true | Recommended true | Alloys tested | Lots | Failed | In flight | T1 day | T2 day | CPU-h |
|---|---|---|---|---|---|---|---|---|---|---|---|
| conventional_bofn7_s0 | done | flaime_al | 0.770 | 0.770 | 58 | 101 | 34 | 8 | – | – | 1.11 |
| conventional_bofn7_s0 | done | onr_cu | 0.000 | 0.000 | 1 | 21 | 7 | 12 | – | – | 1.11 |
| conventional_bofn7_s1 | done | flaime_al | 0.766 | 0.000 | 59 | 102 | 34 | 7 | 157 | – | 1.22 |
| conventional_bofn7_s1 | done | onr_cu | 0.417 | 0.417 | 3 | 22 | 8 | 11 | – | – | 1.22 |
| conventional_gpbo7_s0 | done | flaime_al | 0.756 | 0.000 | 44 | 98 | 48 | 6 | – | – | 0.60 |
| conventional_gpbo7_s0 | done | onr_cu | 0.000 | 0.000 | 0 | 22 | 7 | 14 | – | – | 0.60 |
| conventional_gpbo7_s1 | done | flaime_al | 0.779 | 0.779 | 44 | 106 | 56 | 5 | 290 | – | 0.55 |
| conventional_gpbo7_s1 | done | onr_cu | 0.000 | 0.000 | 3 | 24 | 12 | 9 | – | – | 0.55 |
| conventional_random_uniform_s0 | done | flaime_al | 0.000 | 0.000 | 9 | 100 | 91 | 0 | – | – | 0.28 |
| conventional_random_uniform_s0 | done | onr_cu | 0.000 | 0.000 | 2 | 20 | 6 | 12 | – | – | 0.28 |
| conventional_random_uniform_s1 | done | flaime_al | 0.434 | 0.434 | 13 | 102 | 88 | 1 | – | – | 0.30 |
| conventional_random_uniform_s1 | done | onr_cu | 0.403 | 0.403 | 1 | 23 | 11 | 11 | – | – | 0.30 |
| vertical_bofn7_s0 | crashed | flaime_al | 0.000 | – | – | – | – | – | – | – | – |
| vertical_bofn7_s0 | crashed | onr_cu | 0.000 | – | – | – | – | – | – | – | – |
| vertical_bofn7_s1 | done | flaime_al | 0.817 | 0.000 | 185 | 300 | 90 | 22 | 205 | 225 | 2.20 |
| vertical_bofn7_s1 | done | onr_cu | 0.000 | 0.000 | 1 | 23 | 3 | 19 | – | – | 2.20 |
| vertical_gpbo7_s0 | done | flaime_al | 0.835 | 0.711 | 315 | 421 | 102 | 4 | 301 | 311 | 1.31 |
| vertical_gpbo7_s0 | done | onr_cu | 0.000 | 0.000 | 3 | 56 | 11 | 36 | – | – | 1.31 |
| vertical_gpbo7_s1 | done | flaime_al | 0.863 | 0.774 | 360 | 499 | 130 | 7 | 175 | 194 | 1.60 |
| vertical_gpbo7_s1 | done | onr_cu | 0.000 | 0.000 | 0 | 32 | 6 | 26 | – | – | 1.60 |
| vertical_random_uniform_s0 | done | flaime_al | 0.748 | 0.000 | 49 | 410 | 361 | 0 | – | – | 0.25 |
| vertical_random_uniform_s0 | done | onr_cu | 0.000 | 0.000 | 8 | 50 | 11 | 31 | – | – | 0.25 |
| vertical_random_uniform_s1 | done | flaime_al | 0.743 | 0.000 | 92 | 692 | 600 | 0 | 332 | – | 0.27 |
| vertical_random_uniform_s1 | done | onr_cu | 0.000 | 0.000 | 40 | 88 | 20 | 19 | – | – | 0.27 |

| Lab | Campaign | Planner | Seeds (crashed) | Best true utility | New alloys tested | Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Repeat lots | T1 / T2 hits (own seed's targets) | T1 hits (round 6's) | CPU-h a run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | bofn7 | 2 (1) | 0.408 ± 0.578 | 185.0 | 0.49 | 1.62 | 0.21 | 0.00 | 1 / 1 | 1 | 2.20 |
| automated lab | flaime_al | gpbo7 | 2 (0) | 0.849 ± 0.020 | 337.5 ± 31.8 | 0.34 ± 0.03 | 1.36 ± 0.04 | 0.39 ± 0.00 | 0.00 ± 0.00 | 2 / 2 | 2 | 1.45 |
| automated lab | flaime_al | random | 2 (0) | 0.746 ± 0.004 | 70.5 ± 30.4 | 6.94 ± 0.60 | 7.94 ± 0.60 | 0.10 ± 0.00 | 0.00 ± 0.00 | 1 / 0 | 2 | 0.26 |
| automated lab | onr_cu | bofn7 | 2 (1) | 0.000 ± 0.000 | 1.0 | 3.00 | 23.00 | 0.07 | 0.35 | 0 / 0 | 0 | 2.20 |
| automated lab | onr_cu | gpbo7 | 2 (0) | 0.000 ± 0.000 | 1.5 ± 2.1 | 3.67 | 18.67 | 0.09 ± 0.01 | 0.49 ± 0.03 | 0 / 0 | 0 | 1.45 |
| automated lab | onr_cu | random | 2 (0) | 0.000 ± 0.000 | 24.0 ± 22.6 | 0.94 ± 0.62 | 4.22 ± 2.86 | 0.11 ± 0.01 | 0.14 ± 0.12 | 0 / 0 | 0 | 0.26 |
| conventional lab | flaime_al | bofn7 | 2 (0) | 0.768 ± 0.003 | 58.5 ± 0.7 | 0.58 ± 0.01 | 1.74 ± 0.01 | 0.15 ± 0.07 | 0.00 ± 0.00 | 1 / 0 | 2 | 1.16 |
| conventional lab | flaime_al | gpbo7 | 2 (0) | 0.768 ± 0.017 | 44.0 ± 0.0 | 1.18 ± 0.13 | 2.32 ± 0.13 | 0.20 ± 0.02 | 0.00 ± 0.00 | 1 / 0 | 2 | 0.58 |
| conventional lab | flaime_al | random | 2 (0) | 0.217 ± 0.307 | 11.0 ± 2.8 | 8.44 ± 2.36 | 9.48 ± 2.31 | 0.09 ± 0.01 | 0.00 ± 0.00 | 0 / 0 | 1 | 0.29 |
| conventional lab | onr_cu | bofn7 | 2 (0) | 0.209 ± 0.295 | 2.0 ± 1.4 | 4.83 ± 3.06 | 14.17 ± 9.66 | 0.09 ± 0.00 | 0.00 ± 0.00 | 0 / 0 | 0 | 1.16 |
| conventional lab | onr_cu | gpbo7 | 2 (0) | 0.000 ± 0.000 | 1.5 ± 2.1 | 4.00 | 8.00 | 0.12 ± 0.01 | 0.00 ± 0.00 | 0 / 0 | 0 | 0.58 |
| conventional lab | onr_cu | random | 2 (0) | 0.202 ± 0.285 | 1.5 ± 0.7 | 7.00 ± 5.66 | 16.50 ± 9.19 | 0.07 ± 0.02 | 0.00 ± 0.00 | 0 / 0 | 0 | 0.29 |

Designs started with any setting within 5 % of a bound, designs in flight at the end, and CPU-h per seed:

| Lab | Campaign | Planner | Any setting at a bound | In flight at the end | CPU-h per seed |
|---|---|---|---|---|---|
| automated lab | flaime_al | bofn7 | 0.86 | 22.0 | 2.20 |
| automated lab | flaime_al | gpbo7 | 0.94 ± 0.02 | 5.5 ± 2.1 | 1.31, 1.60 |
| automated lab | flaime_al | random | 0.55 ± 0.01 | 0.0 ± 0.0 | 0.25, 0.27 |
| automated lab | onr_cu | bofn7 | 0.39 | 19.0 | 2.20 |
| automated lab | onr_cu | gpbo7 | 0.43 ± 0.01 | 31.0 ± 7.1 | 1.31, 1.60 |
| automated lab | onr_cu | random | 0.48 ± 0.03 | 25.0 ± 8.5 | 0.25, 0.27 |
| conventional lab | flaime_al | bofn7 | 0.70 ± 0.19 | 7.5 ± 0.7 | 1.11, 1.22 |
| conventional lab | flaime_al | gpbo7 | 0.74 ± 0.01 | 5.5 ± 0.7 | 0.60, 0.55 |
| conventional lab | flaime_al | random | 0.54 ± 0.04 | 0.5 ± 0.7 | 0.28, 0.30 |
| conventional lab | onr_cu | bofn7 | 0.40 ± 0.02 | 11.5 ± 0.7 | 1.11, 1.22 |
| conventional lab | onr_cu | gpbo7 | 0.52 ± 0.03 | 11.5 ± 3.5 | 0.60, 0.55 |
| conventional lab | onr_cu | random | 0.37 ± 0.10 | 11.5 ± 0.7 | 0.28, 0.30 |

The new planners' searches (decision logs; one record a search) and model updates (per quantity, summed over seeds; `same`: no new rows):

| Lab | Campaign | Planner | Searches a run | Per simulated day (run / last 60 days) | Median s a search | Picks with a setting at a bound | Updates |
|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | bofn7 | 179 | 1.34 / 1.93 | 59.0 | 0.86 | same 815, fit 424, cond 372 |
| automated lab | flaime_al | gpbo7 | 229 | 1.35 / 1.58 | 19.4 | 0.96 | same 1101, cond 816, fit 373 |
| automated lab | onr_cu | gpbo7 | 7 | 1.17 / 0.12 | 23.3 | 0.86 | fit 16, same 11, cond 8, none 7 |
| conventional lab | flaime_al | bofn7 | 137 | 0.54 / 0.56 | 44.7 | 0.79 | same 1608, fit 486, cond 372 |
| conventional lab | flaime_al | gpbo7 | 95 | 0.44 / 0.48 | 23.8 | 0.92 | same 661, fit 149, cond 140 |
| conventional lab | onr_cu | bofn7 | 6 | 0.24 / 0.10 | 11.4 | 0.22 | same 51, fit 17, cond 4 |
| conventional lab | onr_cu | gpbo7 | 1 | 1.00 / 0.02 | 21.1 | 1.00 | fit 6 |

Runs above their seed's oracle: vertical_gpbo7_s1 flaime_al 0.863 > 0.825

Aluminum's failed designs by the step that ended them (sum over seeds):

| Lab | Planner | atomize | powder | print: density | print: cracks | print: both | other |
|---|---|---|---|---|---|---|---|
| automated lab | bofn7 | 11 | 20 | 18 | 36 | 5 | 0 |
| automated lab | gpbo7 | 30 | 58 | 102 | 32 | 10 | 0 |
| automated lab | random | 55 | 510 | 231 | 51 | 114 | 0 |
| conventional lab | bofn7 | 14 | 23 | 24 | 5 | 2 | 0 |
| conventional lab | gpbo7 | 20 | 36 | 38 | 1 | 8 | 1 |
| conventional lab | random | 27 | 101 | 22 | 3 | 26 | 0 |
