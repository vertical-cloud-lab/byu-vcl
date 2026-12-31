# Stage 0: the planners' noise models on the pilot's saved data, held out 30 days ahead

Written by `models_s0.py report` from `rows/*.jsonl`. Everything is simulated.

240 run-dates (dates 150, 240, 330; the builds back in the next 30 days, judged against the truth of each build's bars-cube part). *Latent*: the probability the pilot's planners used (the posterior of the mean). *Build*: with a new build's scatter (V1). Brier score and log loss: lower is better. Coverage: the share of the truth's own log values inside the 90 % predictive interval (0.90 is calibrated).

## Automated lab

4508 held-out builds in 72 run-dates.

| Quantity | Model | Probability | Brier | Log loss | Stated P(pass), mean | Actual pass rate | 90 % coverage of the truth |
|---|---|---|---|---|---|---|---|
| porosity | porosity (one noise level) | latent | 0.1888 | 0.5946 | 0.626 | 0.651 | 0.82 |
| porosity | porosity (one noise level) | build | 0.1833 | 0.5560 | 0.573 | 0.651 | 0.94 |
| crack | crack, pilot's (bars cube) | latent | 0.2127 | 0.9371 | 0.780 | 0.708 | 0.67 |
| crack | crack, pilot's (bars cube) | build | 0.1897 | 0.6013 | 0.689 | 0.708 | 0.92 |
| crack | crack, stage 0's (V2 + V3) | latent | 0.1595 | 0.5416 | 0.634 | 0.708 | 0.79 |
| crack | crack, stage 0's (V2 + V3) | build | 0.1567 | 0.4966 | 0.610 | 0.708 | 0.90 |

Calibration of P(crack-free), held-out builds (stated in bins against the actual share crack-free):

| Bin | pilot's, latent: n / stated / actual | stage 0's (V2 + V3 + V1): n / stated / actual |
|---|---|---|
| 0.00-0.50 | 775 / 0.251 / 0.454 | 1601 / 0.215 / 0.399 |
| 0.50-0.80 | 842 / 0.650 / 0.666 | 1080 / 0.664 / 0.777 |
| 0.80-0.95 | 852 / 0.888 / 0.718 | 1051 / 0.885 / 0.919 |
| 0.95-0.99 | 691 / 0.974 / 0.802 | 534 / 0.972 / 0.961 |
| 0.99-1.00 | 1348 / 0.998 / 0.826 | 242 / 0.997 / 0.979 |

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

