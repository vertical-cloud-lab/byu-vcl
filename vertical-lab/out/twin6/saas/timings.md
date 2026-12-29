# The SAAS timing record, summarized

1008 rows in `timings.jsonl` (schema 1; `README.md` has the fields). Seconds are per fit.

## Timing fits (`bench_fit`): one NUTS fit at BoTorch's defaults

| where | CPU | CPUs allowed | device | precision | campaign | d | n | wall s | CPU s | compile s | step size | tree depth mean (max) | leapfrog steps | divergences | n_eff min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 300 | 137.0 | 133.4 | 15.6 | 0.32 | 3.95 (5) | 3752 | 0 | 72.9 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 300 | 115.9 | 195.3 | 14.9 | 0.32 | 3.95 (5) | 3752 | 0 | 72.9 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 300 | 102.9 | 180.5 | 13.5 | 0.226 | 4.20 (6) | 4672 | 0 | 29.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 300 | 134.3 | 132.9 | 16.8 | 0.226 | 4.20 (6) | 4672 | 0 | 29.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 400 | 143.4 | 254.0 | 14.2 | 0.411 | 3.65 (5) | 3136 | 0 | 125.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 400 | 203.7 | 199.6 | 15.3 | 0.411 | 3.65 (5) | 3136 | 0 | 125.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 400 | 146.0 | 263.3 | 14.6 | 0.353 | 3.90 (5) | 3648 | 0 | 96.7 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 400 | 222.7 | 220.5 | 17.1 | 0.353 | 3.90 (5) | 3648 | 0 | 96.7 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 500 | 246.0 | 438.5 | 11.5 | 0.378 | 3.84 (5) | 3520 | 0 | 118.2 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 500 | 353.2 | 347.7 | 15.4 | 0.378 | 3.84 (5) | 3520 | 0 | 118.2 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 500 | 244.9 | 450.5 | 14.3 | 0.333 | 3.94 (4) | 3712 | 0 | 127.7 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 500 | 323.7 | 320.0 | 16.0 | 0.333 | 3.94 (4) | 3712 | 0 | 127.7 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 600 | 386.4 | 705.1 | 12.2 | 0.442 | 3.54 (5) | 2944 | 0 | 36.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | flaime_al | 23 | 600 | 281.2 | 510.1 | 11.9 | 0.43 | 3.56 (5) | 2936 | 0 | 85.2 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 600 | 928.0 | 919.2 | 19.5 | 0.421 | 3.52 (5) | 2856 | 0 | 95.7 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 600 | 1160.6 | 1153.4 | 27.4 | 0.185 | 4.72 (5) | 6784 | 0 | 77.5 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 300 | 60.0 | 97.4 | 10.4 | 0.315 | 3.95 (5) | 3760 | 0 | 115.7 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 300 | 50.8 | 88.0 | 11.0 | 0.424 | 3.55 (5) | 2928 | 0 | 110.6 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 300 | 111.1 | 107.2 | 18.5 | 0.315 | 3.95 (5) | 3760 | 0 | 115.7 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 300 | 118.3 | 117.6 | 20.1 | 0.424 | 3.55 (5) | 2928 | 0 | 110.6 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 400 | 92.6 | 156.7 | 10.4 | 0.311 | 3.93 (4) | 3704 | 0 | 110.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 400 | 90.4 | 158.3 | 10.8 | 0.378 | 3.68 (5) | 3208 | 0 | 78.8 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 400 | 183.6 | 178.7 | 17.5 | 0.311 | 3.93 (4) | 3704 | 0 | 110.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 400 | 191.3 | 189.9 | 17.4 | 0.378 | 3.68 (5) | 3208 | 0 | 78.8 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 500 | 176.0 | 304.0 | 10.8 | 0.355 | 3.84 (5) | 3524 | 0 | 142.8 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 500 | 176.1 | 312.6 | 11.1 | 0.317 | 3.91 (4) | 3648 | 0 | 95.2 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 500 | 360.6 | 354.4 | 17.9 | 0.355 | 3.84 (5) | 3524 | 0 | 142.8 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 500 | 310.5 | 308.4 | 17.7 | 0.317 | 3.91 (4) | 3648 | 0 | 95.2 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 600 | 233.9 | 409.9 | 11.0 | 0.295 | 3.97 (5) | 3792 | 0 | 81.3 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 4 | cpu | float32 | onr_cu | 14 | 600 | 230.2 | 405.6 | 10.7 | 0.333 | 3.96 (5) | 3768 | 0 | 100.0 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 600 | 480.8 | 474.3 | 17.9 | 0.361 | 3.80 (4) | 3424 | 0 | 110.3 |
| orc-cpu | AMD EPYC 7763 64-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 600 | 465.1 | 461.8 | 15.2 | 0.312 | 3.96 (4) | 3760 | 0 | 108.9 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 300 | 28.8 | 24.8 | 13.4 | 0.302 | 3.97 (4) | 3776 | 0 | 56.8 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 300 | 27.4 | 24.9 | 10.6 | 0.236 | 4.21 (5) | 4720 | 0 | 28.5 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 400 | 24.1 | 22.1 | 12.3 | 0.359 | 3.87 (5) | 3576 | 0 | 113.7 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 400 | 22.5 | 20.0 | 10.5 | 0.363 | 3.88 (5) | 3592 | 0 | 75.1 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 500 | 29.1 | 25.9 | 14.2 | 0.335 | 3.94 (4) | 3728 | 0 | 96.0 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 500 | 26.6 | 24.0 | 10.7 | 0.295 | 3.99 (4) | 3824 | 0 | 60.1 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 600 | 31.8 | 28.7 | 14.2 | 0.435 | 3.56 (5) | 2960 | 0 | 143.4 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | flaime_al | 23 | 600 | 28.0 | 25.5 | 10.9 | 0.44 | 3.51 (5) | 2840 | 0 | 97.6 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 300 | 26.5 | 22.2 | 13.3 | 0.31 | 3.94 (5) | 3760 | 0 | 79.5 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 300 | 21.8 | 18.9 | 10.9 | 0.36 | 3.85 (5) | 3536 | 0 | 87.7 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 400 | 23.0 | 20.7 | 12.7 | 0.335 | 3.81 (4) | 3440 | 0 | 115.3 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 400 | 22.1 | 19.2 | 11.7 | 0.417 | 3.52 (5) | 2880 | 0 | 83.2 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 500 | 26.9 | 23.9 | 13.9 | 0.364 | 3.73 (5) | 3308 | 0 | 99.6 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 500 | 24.4 | 21.8 | 10.8 | 0.345 | 3.79 (5) | 3408 | 0 | 115.9 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 600 | 30.1 | 28.1 | 13.6 | 0.343 | 3.90 (4) | 3624 | 0 | 132.0 |
| orc-gpu | INTEL(R) XEON(R) PLATINUM 8562Y+ | 4 | NVIDIA L40S | float32 | onr_cu | 14 | 600 | 27.3 | 24.6 | 10.8 | 0.305 | 3.96 (4) | 3768 | 0 | 79.6 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 100 | 31.6 | 31.5 | 19.3 | 0.375 | 3.79 (5) | 3432 | 0 | 124.6 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 200 | 57.7 | 57.7 | 13.9 | 0.451 | 3.42 (5) | 2672 | 0 | 57.6 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 400 | 256.4 | 256.3 | 14.7 | 0.411 | 3.65 (5) | 3136 | 0 | 125.0 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | flaime_al | 23 | 600 | 709.2 | 708.2 | 17.4 | 0.395 | 3.80 (5) | 3448 | 0 | 107.0 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 100 | 23.8 | 23.7 | 17.5 | 0.394 | 3.56 (5) | 2944 | 0 | 82.5 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 200 | 46.0 | 45.9 | 12.3 | 0.328 | 3.90 (4) | 3640 | 0 | 122.0 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 400 | 177.3 | 177.1 | 12.8 | 0.314 | 3.91 (5) | 3664 | 0 | 91.7 |
| runner | AMD EPYC 9V74 80-Core Processor | 1 | cpu | float32 | onr_cu | 14 | 600 | 588.8 | 586.1 | 17.5 | 0.408 | 3.52 (5) | 2864 | 0 | 125.3 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | flaime_al | 23 | 25 | 12.2 | 12.2 | 10.5 | 0.367 | 3.90 (4) | 3624 | 0 | 97.7 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | flaime_al | 23 | 50 | 9.3 | 9.3 | 7.5 | 0.367 | 3.82 (5) | 3480 | 0 | 95.0 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | flaime_al | 23 | 100 | 16.8 | 16.8 | 8.1 | 0.351 | 3.93 (5) | 3688 | 0 | 75.9 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | flaime_al | 23 | 200 | 43.1 | 43.1 | 8.4 | 0.44 | 3.53 (5) | 2896 | 0 | 162.0 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | onr_cu | 14 | 25 | 6.5 | 6.4 | 5.6 | 0.413 | 3.52 (5) | 2864 | 0 | 93.0 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | onr_cu | 14 | 50 | 4.9 | 4.9 | 3.9 | 0.448 | 3.30 (5) | 2416 | 0 | 109.8 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | onr_cu | 14 | 100 | 8.4 | 8.4 | 3.9 | 0.427 | 3.40 (5) | 2632 | 0 | 76.0 |
| runner | Intel(R) Xeon(R) 6975P-C | 1 | cpu | float32 | onr_cu | 14 | 200 | 30.1 | 30.1 | 3.9 | 0.381 | 3.73 (5) | 3300 | 0 | 97.4 |

## The arms' fits (`nuts_fit`)

| lab | policy | campaign | node | fits | n range | wall s (median) | CPU s (sum) | defaults |
|---|---|---|---|---|---|---|---|---|
| conventional | bofn3_saas | flaime_al | pip[0] | 3 | 3-5 | 4.0 | 15 | True |
| conventional | bofn3_saas | flaime_al | pip[1] | 3 | 3-5 | 3.3 | 10 | True |
| conventional | bofn3_saas | flaime_al | pip[2] | 3 | 3-5 | 3.3 | 10 | True |
| conventional | bofn3_saas | flaime_al | print[0] | 6 | 18-63 | 10.6 | 63 | True |
| conventional | bofn3_saas | flaime_al | print[1] | 6 | 18-63 | 5.2 | 32 | True |
| conventional | bofn3_saas | flaime_al | section[0] | 3 | 3-5 | 7.2 | 19 | True |
| conventional | bofn3_saas | flaime_al | section[1] | 3 | 3-5 | 3.2 | 10 | True |
| conventional | bofn3_saas | onr_cu | ded[0] | 2 | 4-8 | 7.1 | 14 | True |
| conventional | bofn3_saas | onr_cu | ded[1] | 2 | 4-8 | 3.2 | 6 | True |
| conventional | bofn3_saas | onr_cu | ded[2] | 2 | 4-8 | 3.3 | 7 | True |
| conventional | saasbo | flaime_al | utility[0] | 59 | 4-115 | 12.6 | 845 | True |
| vertical | saasbo | flaime_al | utility[0] | 95 | 4-100 | 12.7 | 1225 | True |

## Round 6f's timing rows: every GP uncapped (`out/twin6/checks/r6f/timing.py`)

One CPU each, seconds of wall time. `map`: a default GP's hyperparameter fit (its optimizer's evaluations of the marginal likelihood, in full, or stopped and timed per evaluation); `rebuild`: the GP rebuilt on its rows with the fitted hyperparameters, and its first prediction; `grad`: one leapfrog step of the SAAS GP's NUTS chain; `acq`: one acquisition (GP-BO's on the default GP or SAASBO's on the SAAS mixture; a network's whole decision, `all`, or its new designs, `new`).

| CPU | model | event | campaign | d | n | wall s | detail |
|---|---|---|---|---|---|---|---|
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | acq | flaime_al | 23 | 1407 | 1.260 |  |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | acq | flaime_al | 23 | 2408 | 10.869 |  |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | acq | onr_cu | 14 | 1407 | 2.183 |  |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | acq | onr_cu | 14 | 2408 | 3.818 |  |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | map | flaime_al | 23 | 1407 | 11.215 | 12 evaluations (stopped), 0.935 s each |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | map | flaime_al | 23 | 2408 | 52.410 | 12 evaluations (stopped), 4.368 s each |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | map | onr_cu | 14 | 1407 | 11.663 | 12 evaluations (stopped), 0.972 s each |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | map | onr_cu | 14 | 2408 | 55.087 | 12 evaluations (stopped), 4.591 s each |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | rebuild | flaime_al | 23 | 1407 | 0.420 |  |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | rebuild | flaime_al | 23 | 2408 | 1.904 |  |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | rebuild | onr_cu | 14 | 1407 | 0.410 |  |
| AMD EPYC 9V45 96-Core Processor | gp_map_bound | rebuild | onr_cu | 14 | 2408 | 1.980 |  |
| AMD EPYC 9V45 96-Core Processor | net_bofn3_bound | acq | flaime_al | None | 2339 | 56.689 | all |
| AMD EPYC 9V45 96-Core Processor | net_bofn3_bound | acq | flaime_al | None | 2339 | 54.610 | new |
| AMD EPYC 9V45 96-Core Processor | net_bofn3_bound | acq | onr_cu | None | 2383 | 26.724 | all |
| AMD EPYC 9V45 96-Core Processor | net_bofn3_bound | acq | onr_cu | None | 2383 | 27.083 | new |
| AMD EPYC 9V45 96-Core Processor | net_bofn3_bound | rebuild | flaime_al | None | 2339 | 10.025 |  |
| AMD EPYC 9V45 96-Core Processor | net_bofn3_bound | rebuild | onr_cu | None | 2383 | 9.999 |  |
| AMD EPYC 9V45 96-Core Processor | net_pkgfn3_bound | acq | flaime_al | None | 2341 | 62.127 | all |
| AMD EPYC 9V45 96-Core Processor | net_pkgfn3_bound | acq | flaime_al | None | 2341 | 60.572 | new |
| AMD EPYC 9V45 96-Core Processor | net_pkgfn3_bound | acq | onr_cu | None | 2358 | 44.590 | all |
| AMD EPYC 9V45 96-Core Processor | net_pkgfn3_bound | acq | onr_cu | None | 2358 | 42.769 | new |
| AMD EPYC 9V45 96-Core Processor | net_pkgfn3_bound | rebuild | flaime_al | None | 2341 | 9.488 |  |
| AMD EPYC 9V45 96-Core Processor | net_pkgfn3_bound | rebuild | onr_cu | None | 2358 | 9.590 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | flaime_al | 23 | 600 | 0.563 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | flaime_al | 23 | 600 | 0.782 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | flaime_al | 23 | 1000 | 1.381 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | flaime_al | 23 | 1500 | 5.896 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | flaime_al | 23 | 2000 | 5.590 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | onr_cu | 14 | 600 | 0.988 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | onr_cu | 14 | 1000 | 0.814 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | onr_cu | 14 | 1500 | 2.314 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | acq | onr_cu | 14 | 2000 | 5.386 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | flaime_al | 23 | 600 | 5.229 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | flaime_al | 23 | 600 | 4.268 | 34 evaluations (full), 0.126 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | flaime_al | 23 | 1000 | 6.810 | 12 evaluations (stopped), 0.568 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | flaime_al | 23 | 1500 | 23.453 | 12 evaluations (stopped), 1.954 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | flaime_al | 23 | 2000 | 60.893 | 12 evaluations (stopped), 5.074 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | onr_cu | 14 | 600 | 28.736 | 199 evaluations (full), 0.144 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | onr_cu | 14 | 1000 | 240.351 | 305 evaluations (full), 0.788 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | onr_cu | 14 | 1500 | 30.640 | 12 evaluations (stopped), 2.553 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | map | onr_cu | 14 | 2000 | 70.409 | 12 evaluations (stopped), 5.867 s each |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | flaime_al | 23 | 600 | 0.067 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | flaime_al | 23 | 600 | 0.057 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | flaime_al | 23 | 1000 | 0.261 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | flaime_al | 23 | 1500 | 0.756 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | flaime_al | 23 | 2000 | 2.498 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | onr_cu | 14 | 600 | 0.082 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | onr_cu | 14 | 1000 | 0.298 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | onr_cu | 14 | 1500 | 1.098 |  |
| AMD EPYC 9V74 80-Core Processor | gp_map | rebuild | onr_cu | 14 | 2000 | 2.441 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 600 | 14.450 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 600 | 13.698 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 1000 | 30.196 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 1000 | 29.705 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 1500 | 65.826 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 1500 | 67.049 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 2000 | 112.788 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | flaime_al | None | 2000 | 111.184 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 600 | 5.182 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 600 | 3.674 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 1000 | 13.624 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 1000 | 13.806 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 1500 | 30.254 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 1500 | 28.672 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 2000 | 30.655 | all |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | acq | onr_cu | None | 2000 | 31.031 | new |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | flaime_al | None | 600 | 1.186 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | flaime_al | None | 1000 | 2.473 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | flaime_al | None | 1500 | 10.140 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | flaime_al | None | 2000 | 22.358 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | onr_cu | None | 600 | 0.701 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | onr_cu | None | 1000 | 3.246 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | onr_cu | None | 1500 | 10.485 |  |
| AMD EPYC 9V74 80-Core Processor | net_bofn3 | rebuild | onr_cu | None | 2000 | 20.289 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 600 | 12.021 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 600 | 13.861 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 1000 | 28.791 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 1000 | 34.128 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 1500 | 76.765 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 1500 | 69.957 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 2000 | 106.495 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | flaime_al | None | 2000 | 102.562 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 600 | 9.855 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 600 | 9.584 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 1000 | 24.424 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 1000 | 23.937 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 1500 | 39.158 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 1500 | 37.850 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 2000 | 66.573 | all |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | acq | onr_cu | None | 2000 | 69.768 | new |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | flaime_al | None | 600 | 0.926 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | flaime_al | None | 1000 | 3.428 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | flaime_al | None | 1500 | 10.844 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | flaime_al | None | 2000 | 20.974 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | onr_cu | None | 600 | 0.790 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | onr_cu | None | 1000 | 3.442 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | onr_cu | None | 1500 | 8.242 |  |
| AMD EPYC 9V74 80-Core Processor | net_pkgfn3 | rebuild | onr_cu | None | 2000 | 18.365 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | flaime_al | 23 | 100 | 9.221 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | flaime_al | 23 | 200 | 0.419 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | flaime_al | 23 | 400 | 11.036 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | flaime_al | 23 | 600 | 13.315 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | flaime_al | 23 | 1000 | 26.018 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | flaime_al | 23 | 1500 | 47.992 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | flaime_al | 23 | 2000 | 107.401 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | onr_cu | 14 | 100 | 2.117 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | onr_cu | 14 | 200 | 0.657 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | onr_cu | 14 | 400 | 8.431 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | onr_cu | 14 | 600 | 5.009 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | onr_cu | 14 | 1000 | 26.954 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | onr_cu | 14 | 1500 | 37.440 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | acq | onr_cu | 14 | 2000 | 100.946 |  |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | flaime_al | 23 | 100 | 0.001 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | flaime_al | 23 | 200 | 0.003 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | flaime_al | 23 | 400 | 0.015 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | flaime_al | 23 | 600 | 0.061 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | flaime_al | 23 | 1000 | 0.207 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | flaime_al | 23 | 1500 | 0.523 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | flaime_al | 23 | 2000 | 1.085 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | onr_cu | 14 | 100 | 0.001 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | onr_cu | 14 | 200 | 0.002 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | onr_cu | 14 | 400 | 0.010 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | onr_cu | 14 | 600 | 0.028 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | onr_cu | 14 | 1000 | 0.154 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | onr_cu | 14 | 1500 | 0.457 | median of 5 |
| AMD EPYC 9V74 80-Core Processor | saas_nuts | grad | onr_cu | 14 | 2000 | 0.935 | median of 5 |

## The arms' acquisitions (`acq_opt`), NUTS time left out

| lab | policy | campaign | calls | wall s (median) | wall s (max) | CPU s (sum) |
|---|---|---|---|---|---|---|
| conventional | bofn3_saas | flaime_al | 151 | 1.765 | 3.709 | 192.4 |
| conventional | bofn3_saas | onr_cu | 49 | 0.338 | 0.893 | 14.5 |
| conventional | saasbo | flaime_al | 179 | 0.166 | 0.601 | 30.9 |
| vertical | saasbo | flaime_al | 229 | 0.469 | 0.864 | 106.5 |

