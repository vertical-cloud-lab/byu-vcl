# Stage 0: the planners' noise models on the pilot's saved data, held out 30 days ahead

Written by `models_s0.py report` from `rows/*.jsonl`. Everything is simulated.

185 run-dates (dates 150, 240, 330; the builds back in the next 30 days, judged against the truth of each build's bars-cube part). *Latent*: the probability the pilot's planners used (the posterior of the mean). *Build*: with a new build's scatter (V1). Brier score and log loss: lower is better. Coverage: the share of the truth's own log values inside the 90 % predictive interval (0.90 is calibrated).

## Automated lab

1252 held-out builds in 17 run-dates.

| Quantity | Model | Probability | Brier | Log loss | Stated P(pass), mean | Actual pass rate | 90 % coverage of the truth |
|---|---|---|---|---|---|---|---|
| porosity | porosity (one noise level) | latent | 0.2293 | 0.7323 | 0.627 | 0.593 | 0.76 |
| porosity | porosity (one noise level) | build | 0.2038 | 0.6040 | 0.565 | 0.593 | 0.96 |
| crack | crack, pilot's (bars cube) | latent | 0.2630 | 1.4071 | 0.812 | 0.649 | 0.57 |
| crack | crack, pilot's (bars cube) | build | 0.2102 | 0.6328 | 0.703 | 0.649 | 0.92 |
| crack | crack, stage 0's (V2 + V3) | latent | 0.1733 | 0.5912 | 0.623 | 0.649 | 0.73 |
| crack | crack, stage 0's (V2 + V3) | build | 0.1662 | 0.5161 | 0.596 | 0.649 | 0.88 |

Calibration of P(crack-free), held-out builds (stated in bins against the actual share crack-free):

| Bin | pilot's, latent: n / stated / actual | stage 0's (V2 + V3 + V1): n / stated / actual |
|---|---|---|
| 0.00-0.50 | 187 / 0.274 / 0.422 | 459 / 0.204 / 0.336 |
| 0.50-0.80 | 205 / 0.649 / 0.624 | 303 / 0.669 / 0.710 |
| 0.80-0.95 | 210 / 0.893 / 0.638 | 318 / 0.885 / 0.893 |
| 0.95-0.99 | 171 / 0.975 / 0.702 | 126 / 0.970 / 0.913 |
| 0.99-1.00 | 479 / 0.998 / 0.733 | 46 / 0.998 / 0.957 |

## Conventional lab

1374 held-out builds in 168 run-dates.

| Quantity | Model | Probability | Brier | Log loss | Stated P(pass), mean | Actual pass rate | 90 % coverage of the truth |
|---|---|---|---|---|---|---|---|
| porosity | porosity (one noise level) | latent | 0.2323 | 0.8430 | 0.532 | 0.443 | 0.72 |
| porosity | porosity (one noise level) | build | 0.2287 | 0.7949 | 0.524 | 0.443 | 0.75 |
| crack | crack, pilot's (bars cube) | latent | 0.2414 | 1.0314 | 0.741 | 0.644 | 0.66 |
| crack | crack, pilot's (bars cube) | build | 0.2370 | 0.9299 | 0.723 | 0.644 | 0.73 |
| crack | crack, stage 0's (V2 + V3) | latent | 0.1794 | 0.6401 | 0.610 | 0.644 | 0.78 |
| crack | crack, stage 0's (V2 + V3) | build | 0.1790 | 0.6009 | 0.607 | 0.644 | 0.79 |

Calibration of P(crack-free), held-out builds (stated in bins against the actual share crack-free):

| Bin | pilot's, latent: n / stated / actual | stage 0's (V2 + V3 + V1): n / stated / actual |
|---|---|---|
| 0.00-0.50 | 305 / 0.282 / 0.436 | 521 / 0.216 / 0.365 |
| 0.50-0.80 | 284 / 0.653 / 0.595 | 284 / 0.662 / 0.680 |
| 0.80-0.95 | 286 / 0.883 / 0.675 | 257 / 0.877 / 0.852 |
| 0.95-0.99 | 176 / 0.973 / 0.756 | 135 / 0.973 / 0.859 |
| 0.99-1.00 | 323 / 0.998 / 0.796 | 177 / 0.998 / 0.944 |

