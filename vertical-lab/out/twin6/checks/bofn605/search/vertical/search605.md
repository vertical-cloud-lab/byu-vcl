Best log acquisition found by each search at each frozen point (mean over search seeds), its gap to the best any search found there, evaluations and CPU seconds a search:

| Point | Baseline kept / tested | round 7 (paired runs): gap, evals, CPU s | round 8 (merged code): gap, evals, CPU s | reference (8x): gap, evals, CPU s |
|---|---|---|---|---|
| flaime_al s0 d182 | 1 / 6 | 0.000 (max 0.001), 1590, 2.9 | 0.022 (max 0.033), 3079, 2.9 | 0.003 (max 0.003), 25654, 28.4 |
| flaime_al s0 d215 | 3 / 16 | 0.058 (max 0.070), 1610, 4.2 | 0.044 (max 0.066), 3102, 4.4 | 0.000 (max 0.000), 26702, 45.6 |
| flaime_al s0 d245 | 5 / 32 | 0.160 (max 0.320), 1613, 6.7 | 0.031 (max 0.055), 3091, 8.9 | 0.028 (max 0.028), 25945, 77.8 |
| flaime_al s1 d215 | 8 / 39 | 0.090 (max 0.129), 1560, 4.6 | 0.021 (max 0.043), 3074, 7.0 | 0.041 (max 0.041), 27299, 77.9 |
| flaime_al s1 d244 | 32 / 149 | 0.277 (max 0.463), 1600, 13.3 | 0.289 (max 0.476), 3096, 22.9 | 0.000 (max 0.000), 26080, 211.8 |
