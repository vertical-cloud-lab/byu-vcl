Best log acquisition found by each search at each frozen point (mean over search seeds), its gap to the best any search found there, evaluations and CPU seconds a search:

| Point | Baseline kept / tested | round 7 (paired runs): gap, evals, CPU s | round 8 (merged code): gap, evals, CPU s | reference (8x): gap, evals, CPU s |
|---|---|---|---|---|
| flaime_al s0 d182 | 3 / 13 | 0.012 (max 0.025), 1554, 2.8 | 0.008 (max 0.013), 3022, 2.8 | 0.005 (max 0.005), 25702, 27.2 |
| flaime_al s0 d215 | 4 / 20 | 0.031 (max 0.053), 1574, 3.4 | 0.023 (max 0.029), 3072, 3.8 | 0.000 (max 0.000), 26156, 38.5 |
| flaime_al s0 d245 | 6 / 24 | 0.163 (max 0.322), 1598, 4.4 | 0.134 (max 0.197), 3082, 4.4 | 0.000 (max 0.000), 26019, 42.9 |
| flaime_al s1 d215 | 2 / 21 | 0.305 (max 0.337), 1617, 4.6 | 0.306 (max 0.449), 3066, 3.7 | 0.000 (max 0.000), 27485, 45.0 |
| flaime_al s1 d246 | 2 / 29 | 0.017 (max 0.029), 1568, 3.3 | 0.030 (max 0.032), 3041, 3.4 | 0.000 (max 0.000), 25391, 31.8 |
| flaime_al s0 d302 | 6 / 40 | 0.902 (max 1.199), 1606, 4.9 | 0.743 (max 1.107), 3066, 5.2 | 0.000 (max 0.000), 24237, 42.1 |
| flaime_al s1 d302 | 5 / 41 | 0.085 (max 0.170), 1595, 4.4 | 0.341 (max 0.544), 3066, 5.3 | 0.071 (max 0.071), 25736, 54.1 |
