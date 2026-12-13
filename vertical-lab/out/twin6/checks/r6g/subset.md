# Round 6g: the bounded GP's subset rule against fitting on every row

Made 2026-12-09T22:42:26Z by `out/twin6/checks/r6g/subset.py` on AMD EPYC 9V45 96-Core Processor, TWIN_PIN=portable. A GP-BO GP fitted on the first N alloys a real campaign tested (`full`) or on m of them chosen by a rule; judged on the next 100 results, on the pool of 384 candidates against the full GP, and by its three EI picks (the true utility of each is the oracle's). The same optimizer cap for every fit. Everything is simulated.

| campaign | N | rule | m | fit (s, evals) | next 100: RMSE | log density | pool: rank corr. with full | mean diff. (full sd) | full's picks shared | full EI at 1st pick / best | true utility of picks |
|---|---|---|---|---|---|---|---|---|---|---|---|
| onr_cu | 1,000 | full | 1,000 | 136 s, 364 | 0.0209 | 2.438 | 1.000 | 0.000 | 3/3 | 1.000 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | 6g | 500 | 26 s, 532 | 0.0210 | 2.433 | 0.977 | 0.230 | 2/3 | 1.000 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | 6g_both | 500 | 8 s, 157 | 0.0209 | 2.437 | 0.769 | 0.240 | 0/3 | 0.452 | 0.000, 0.000, 0.570 |
| onr_cu | 1,000 | newest | 500 | 5 s, 99 | 0.0215 | 2.396 | 0.616 | 0.177 | 0/3 | 0.452 | 0.000, 0.000, 0.570 |
| onr_cu | 1,000 | half | 500 | 14 s, 289 | 0.0287 | 2.312 | 0.778 | 0.107 | 2/3 | 1.000 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | random | 500 | 10 s, 205 | 0.0213 | 2.413 | 0.955 | 0.114 | 2/3 | 0.984 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | 6g | 250 | 4 s, 521 | 0.0220 | 2.383 | 0.951 | 0.238 | 2/3 | 1.000 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | 6g_both | 250 | 5 s, 600 (cap) | 0.0255 | 2.216 | 0.440 | 0.739 | 0/3 | 0.127 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | newest | 250 | 3 s, 324 | 0.0242 | 2.297 | 0.782 | 0.145 | 2/3 | 0.984 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | half | 250 | 3 s, 425 | 0.0230 | 2.355 | 0.924 | 0.293 | 2/3 | 1.000 | 0.000, 0.000, 0.000 |
| onr_cu | 1,000 | random | 250 | 2 s, 274 | 0.0249 | 2.325 | 0.234 | 0.426 | 1/3 | 0.327 | 0.000, 0.000, 0.000 |
| onr_cu | | the pool's best true utility | | | | | | | | | 0.666 |
| flaime_al | 800 | full | 800 | 91 s, 458 | 0.1206 | 0.387 | 1.000 | 0.000 | 3/3 | 1.000 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | 6g | 400 | 5 s, 186 | 0.1160 | 0.506 | 0.565 | 0.322 | 1/3 | 1.000 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | 6g_both | 400 | 8 s, 274 | 0.1169 | 0.426 | 0.541 | 0.326 | 1/3 | 1.000 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | newest | 400 | 18 s, 600 (cap) | 0.1677 | -20.731 | 0.206 | 1.209 | 0/3 | 0.077 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | half | 400 | 18 s, 600 (cap) | 0.1639 | -19.829 | 0.227 | 1.131 | 0/3 | 0.182 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | random | 400 | 18 s, 600 (cap) | 0.1918 | -24.377 | 0.191 | 1.266 | 0/3 | 0.077 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | 6g | 200 | 3 s, 441 | 0.2209 | -6.271 | 0.353 | 0.429 | 1/3 | 1.000 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | 6g_both | 200 | 4 s, 600 (cap) | 0.1753 | -20.350 | 0.148 | 1.006 | 1/3 | 1.000 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | newest | 200 | 4 s, 600 (cap) | 0.1643 | -18.391 | 0.171 | 1.260 | 0/3 | 0.245 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | half | 200 | 4 s, 600 (cap) | 0.1778 | -23.084 | 0.161 | 1.048 | 0/3 | 0.077 | 0.000, 0.000, 0.000 |
| flaime_al | 800 | random | 200 | 4 s, 600 (cap) | 0.2031 | -22.685 | 0.154 | 1.307 | 0/3 | 0.089 | 0.000, 0.000, 0.000 |
| flaime_al | | the pool's best true utility | | | | | | | | | 0.750 |
