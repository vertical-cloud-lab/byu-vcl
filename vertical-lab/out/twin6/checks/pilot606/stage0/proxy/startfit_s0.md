# Decision 10: what the start data support, seed by seed (simulated)

Written by `startfit_s0.py` from the pilot's `gpbo7` traces (the same eight start designs). The truth is read only to score. Nothing was tuned after these scores were seen.


## flaime_al

| Lab | Seed | Start designs read by day 120 / 240 / 365 | First fit (day) | Fit at 365: designs, alpha | rho with the truth's coefficients (as ranked / strength only) | rho with true utility | Top-24 true utility (random pick) | Before decision 10: rho coef / rho u / top-24 | Old proxy: rho u / top-24 |
|---|---|---|---|---|---|---|---|---|---|
| conventional | 0 | 1 / 1 / 1 | never | 1: no fit | none | none | random order (0.0222) | 0.977 / 0.35 / 0.0255 | 0.396 / 0.079 |
| conventional | 1 | 1 / 1 / 1 | never | 1: no fit | none | none | random order (0.0181) | 0.963 / 0.208 / 0.0 | 0.082 / 0.0196 |
| conventional | 2 | 1 / 1 / 1 | never | 1: no fit | none | none | random order (0.0168) | 0.948 / 0.288 / 0.0182 | 0.26 / 0.0 |
| conventional | 3 | 3 / 3 / 3 | 75 | 3, 3.16228 | -0.112 / 0.256 | 0.222 | 0.0332 (0.0211) | 0.853 / 0.477 / 0.0575 | 0.482 / 0.0575 |
| conventional | 4 | 3 / 3 / 3 | 61 | 3, 1000 | -0.27 / 0.636 | 0.38 | 0.0 (0.0212) | 0.99 / 0.321 / 0.0 | 0.39 / 0.0 |
| conventional | 5 | 3 / 3 / 3 | 82 | 3, 1000 | -0.095 / -0.136 | 0.582 | 0.0 (0.0227) | 0.963 / 0.206 / 0.0587 | 0.345 / 0.0854 |
| conventional | 6 | 0 / 0 / 0 | never | 0: no fit | none | none | random order (0.0229) | 0.959 / 0.385 / 0.0297 | 0.357 / 0.0108 |
| conventional | 7 | 0 / 0 / 0 | never | 0: no fit | none | none | random order (0.0238) | 0.862 / 0.124 / 0.0333 | 0.405 / 0.0543 |
| vertical | 0 | 1 / 1 / 1 | never | 1: no fit | none | none | random order (0.0222) | 0.977 / 0.35 / 0.0255 | 0.396 / 0.079 |
| vertical | 1 | 1 / 1 / 1 | never | 1: no fit | none | none | random order (0.0181) | 0.963 / 0.208 / 0.0 | 0.082 / 0.0196 |
| vertical | 2 | 1 / 1 / 1 | never | 1: no fit | none | none | random order (0.0168) | 0.948 / 0.288 / 0.0182 | 0.26 / 0.0 |
| vertical | 3 | 1 / 1 / 1 | never | 1: no fit | none | none | random order (0.0211) | 0.853 / 0.477 / 0.0575 | 0.482 / 0.0575 |
| vertical | 4 | 3 / 3 / 3 | 67 | 3, 1000 | -0.27 / 0.636 | 0.38 | 0.0 (0.0212) | 0.99 / 0.321 / 0.0 | 0.39 / 0.0 |
| vertical | 5 | 3 / 3 / 3 | 66 | 3, 1000 | -0.095 / -0.134 | 0.582 | 0.0 (0.0227) | 0.963 / 0.206 / 0.0587 | 0.345 / 0.0854 |
| vertical | 6 | 0 / 0 / 0 | never | 0: no fit | none | none | random order (0.0229) | 0.959 / 0.385 / 0.0297 | 0.357 / 0.0108 |
| vertical | 7 | 0 / 0 / 0 | never | 0: no fit | none | none | random order (0.0238) | 0.862 / 0.124 / 0.0333 | 0.405 / 0.0543 |

## onr_cu

| Lab | Seed | Start designs with a tensile test by day 120 / 240 / 365 | First day three have one |
|---|---|---|---|
| conventional | 0 | 0 / 2 / 2 | never |
| conventional | 1 | 1 / 3 / 3 | 218 |
| conventional | 2 | 0 / 1 / 2 | never |
| conventional | 3 | 0 / 0 / 1 | never |
| conventional | 4 | 0 / 1 / 1 | never |
| conventional | 5 | 0 / 2 / 2 | never |
| conventional | 6 | 0 / 2 / 3 | 243 |
| conventional | 7 | 1 / 1 / 1 | never |
| vertical | 0 | 0 / 1 / 5 | 349 |
| vertical | 1 | 1 / 3 / 6 | 199 |
| vertical | 2 | 0 / 1 / 4 | 317 |
| vertical | 3 | 0 / 0 / 7 | 266 |
| vertical | 4 | 0 / 5 / 5 | 210 |
| vertical | 5 | 0 / 5 / 5 | 218 |
| vertical | 6 | 0 / 1 / 1 | never |
| vertical | 7 | 0 / 1 / 3 | 253 |
