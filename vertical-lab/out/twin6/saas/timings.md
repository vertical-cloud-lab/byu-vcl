# The SAAS timing record, summarized

803 rows in `timings.jsonl` (schema 1; `README.md` has the fields). Seconds are per fit.

## Timing fits (`bench_fit`): one NUTS fit at BoTorch's defaults

| where | CPU | CPUs allowed | device | precision | campaign | d | n | wall s | CPU s | compile s | step size | tree depth mean (max) | leapfrog steps | divergences | n_eff min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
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

## The arms' acquisitions (`acq_opt`), NUTS time left out

| lab | policy | campaign | calls | wall s (median) | wall s (max) | CPU s (sum) |
|---|---|---|---|---|---|---|
| conventional | bofn3_saas | flaime_al | 151 | 1.765 | 3.709 | 192.4 |
| conventional | bofn3_saas | onr_cu | 49 | 0.338 | 0.893 | 14.5 |
| conventional | saasbo | flaime_al | 179 | 0.166 | 0.601 | 30.9 |
| vertical | saasbo | flaime_al | 229 | 0.469 | 0.864 | 106.5 |

