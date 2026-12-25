| Point | Tested / built | Model | LOAO ys: RMSE, rank corr., in 90 % | LOAO log por: RMSE, rank corr., in 90 % | LOAO log crack: RMSE, rank corr., in 90 % | LOAO utility RMSE, rank corr. | LOFO ys RMSE | LOFO utility RMSE | next 30 d ys RMSE, in 90 % | next 30 d log por RMSE |
|---|---|---|---|---|---|---|---|---|---|---|
| flaime_al s0 d182 | 6 / 22 | gpbo7 | 41.6, 0.71, 1.00 | 0.977, 0.74, 0.88 | 0.792, 0.77, 0.96 | 0.252, -0.39 | 81.7 | 0.141 | 73.6, 0.70 | 1.64 |
| flaime_al s0 d182 | 6 / 22 | bofn7 | 42.8, 0.77, 1.00 | 0.997, 0.71, 0.92 | 0.779, 0.78, 1.00 | 0.227, -0.39 | 80.1 | 0.140 | 69.6, 0.80 | 1.62 |
| flaime_al s0 d245 | 32 / 75 | gpbo7 | 36.8, 0.89, 0.93 | 0.916, 0.75, 0.93 | 1.21, 0.58, 0.90 | 0.289, 0.27 | 96.9 | 0.337 | 42.9, 0.62 | 1.07 |
| flaime_al s0 d245 | 32 / 75 | bofn7 | 26.9, 0.96, 0.93 | 1.11, 0.64, 0.83 | 1.2, 0.61, 0.83 | 0.326, 0.12 | 79.1 | 0.355 | 34, 0.69 | 1.05 |
| flaime_al s1 d182 | 8 / 15 | gpbo7 | 89.5, 0.95, 1.00 | 0.425, 0.97, 1.00 | 1.17, 0.78, 1.00 | 0.130, 0.58 | 103 | 0.182 | 98.4, 1.00 | 1.73 |
| flaime_al s1 d182 | 8 / 15 | bofn7 | 92.3, 0.88, 1.00 | 0.446, 0.95, 1.00 | 1.18, 0.78, 1.00 | 0.157, 0.58 | 99 | 0.186 | 112, 1.00 | 1.63 |
| flaime_al s1 d244 | 138 / 199 | gpbo7 | 29.6, 0.86, 0.90 | 0.68, 0.80, 0.93 | 1.11, 0.76, 0.93 | 0.315, 0.43 | 41.8 | 0.353 | – | – |
| flaime_al s1 d244 | 138 / 199 | bofn7 | 26, 0.88, 0.97 | 0.703, 0.77, 0.91 | 1.12, 0.69, 0.93 | 0.334, 0.44 | 39.7 | 0.363 | – | – |

True utility of the picks at each point (the mean of 8 draws of each pick's part, the seed's truth):

| Point | Best measured so far | gpbo7: mean, best pick | bofn7: mean, best pick | bofn7's picks |
|---|---|---|---|---|
| flaime_al s0 d182 | 0.468 | 0.000, 0.000 | 0.462, 0.720 | new, new, new |
| flaime_al s0 d245 | 0.767 | 0.739, 0.746 | 0.737, 0.754 | new, reuse, new |
| flaime_al s1 d182 | 0.572 | 0.203, 0.609 | 0.000, 0.000 | new, new, new |
| flaime_al s1 d244 | 0.881 | 0.733, 0.774 | 0.752, 0.784 | new, reuse, new |

Over all points, by campaign (mean over points; ``bofn7 better`` counts the points where the network's number is the better one):

| Campaign | Measure | Points | gpbo7 | bofn7 | bofn7 better |
|---|---|---|---|---|---|
| flaime_al | leave one alloy out, ys, rmse | 4 | 49.4 | 47 | 2 of 4 |
| flaime_al | leave one alloy out, ys, spearman | 4 | 0.854 | 0.874 | 3 of 4 |
| flaime_al | leave one alloy out, ys, cover90 | 4 | 0.958 | 0.975 | 0 of 4 |
| flaime_al | leave one alloy out, ys, nlpd | 4 | 5.01 | 4.95 | 2 of 4 |
| flaime_al | leave one alloy out, log_el, rmse | 4 | 0.292 | 0.295 | 2 of 4 |
| flaime_al | leave one alloy out, log_el, spearman | 4 | 0.676 | 0.736 | 3 of 4 |
| flaime_al | leave one alloy out, log_el, cover90 | 4 | 0.925 | 0.9 | 0 of 4 |
| flaime_al | leave one alloy out, log_el, nlpd | 4 | -0.0279 | 0.0786 | 1 of 4 |
| flaime_al | leave one alloy out, log_por, rmse | 4 | 0.75 | 0.813 | 0 of 4 |
| flaime_al | leave one alloy out, log_por, spearman | 4 | 0.815 | 0.769 | 0 of 4 |
| flaime_al | leave one alloy out, log_por, cover90 | 4 | 0.934 | 0.915 | 2 of 4 |
| flaime_al | leave one alloy out, log_por, nlpd | 4 | 1.09 | 1.19 | 0 of 4 |
| flaime_al | leave one alloy out, log_crack, rmse | 4 | 1.07 | 1.07 | 2 of 4 |
| flaime_al | leave one alloy out, log_crack, spearman | 4 | 0.724 | 0.716 | 3 of 4 |
| flaime_al | leave one alloy out, log_crack, cover90 | 4 | 0.949 | 0.941 | 0 of 4 |
| flaime_al | leave one alloy out, log_crack, nlpd | 4 | 1.08 | 1.13 | 1 of 4 |
| flaime_al | leave one alloy out, utility, rmse | 4 | 0.247 | 0.261 | 1 of 4 |
| flaime_al | leave one alloy out, utility, spearman | 4 | 0.221 | 0.186 | 1 of 4 |
| flaime_al | leave one family out, ys, rmse | 4 | 80.8 | 74.5 | 4 of 4 |
| flaime_al | leave one family out, ys, spearman | 4 | 0.578 | 0.667 | 3 of 4 |
| flaime_al | leave one family out, ys, cover90 | 4 | 0.878 | 0.921 | 2 of 4 |
| flaime_al | leave one family out, ys, nlpd | 4 | 5.65 | 5.57 | 3 of 4 |
| flaime_al | leave one family out, log_el, rmse | 4 | 0.427 | 0.402 | 3 of 4 |
| flaime_al | leave one family out, log_el, spearman | 4 | 0.482 | 0.522 | 2 of 4 |
| flaime_al | leave one family out, log_el, cover90 | 4 | 0.823 | 0.885 | 2 of 4 |
| flaime_al | leave one family out, log_el, nlpd | 4 | 0.519 | 0.467 | 2 of 4 |
| flaime_al | leave one family out, log_por, rmse | 4 | 1.01 | 1.05 | 3 of 4 |
| flaime_al | leave one family out, log_por, spearman | 4 | 0.555 | 0.521 | 1 of 4 |
| flaime_al | leave one family out, log_por, cover90 | 4 | 0.872 | 0.914 | 2 of 4 |
| flaime_al | leave one family out, log_por, nlpd | 4 | 1.41 | 1.45 | 3 of 4 |
| flaime_al | leave one family out, log_crack, rmse | 4 | 1.15 | 1.22 | 2 of 4 |
| flaime_al | leave one family out, log_crack, spearman | 4 | 0.58 | 0.546 | 1 of 4 |
| flaime_al | leave one family out, log_crack, cover90 | 4 | 0.964 | 0.952 | 1 of 4 |
| flaime_al | leave one family out, log_crack, nlpd | 4 | 1.38 | 1.47 | 1 of 4 |
| flaime_al | leave one family out, utility, rmse | 4 | 0.253 | 0.261 | 1 of 4 |
| flaime_al | leave one family out, utility, spearman | 3 | 0.276 | 0.261 | 0 of 3 |
| flaime_al | next 30 days, ys, rmse | 3 | 71.6 | 71.8 | 2 of 3 |
| flaime_al | next 30 days, ys, spearman | 3 | 0.382 | 0.487 | 2 of 3 |
| flaime_al | next 30 days, ys, cover90 | 3 | 0.774 | 0.83 | 2 of 3 |
| flaime_al | next 30 days, ys, nlpd | 3 | 5.74 | 5.56 | 2 of 3 |
| flaime_al | next 30 days, log_el, rmse | 3 | 0.605 | 0.561 | 2 of 3 |
| flaime_al | next 30 days, log_el, spearman | 3 | 0.11 | 0.0959 | 1 of 3 |
| flaime_al | next 30 days, log_el, cover90 | 3 | 0.603 | 0.658 | 2 of 3 |
| flaime_al | next 30 days, log_el, nlpd | 3 | 2.46 | 1.34 | 3 of 3 |
| flaime_al | next 30 days, log_por, rmse | 3 | 1.48 | 1.44 | 3 of 3 |
| flaime_al | next 30 days, log_por, spearman | 3 | 0.0992 | 0.164 | 2 of 3 |
| flaime_al | next 30 days, log_por, cover90 | 3 | 0.714 | 0.746 | 1 of 3 |
| flaime_al | next 30 days, log_por, nlpd | 3 | 2.98 | 2.47 | 3 of 3 |
| flaime_al | next 30 days, log_crack, rmse | 3 | 1.45 | 1.36 | 3 of 3 |
| flaime_al | next 30 days, log_crack, spearman | 3 | 0.29 | 0.157 | 1 of 3 |
| flaime_al | next 30 days, log_crack, cover90 | 3 | 0.579 | 0.625 | 2 of 3 |
| flaime_al | next 30 days, log_crack, nlpd | 3 | 5.82 | 3.1 | 3 of 3 |
| flaime_al | true utility of the picks (mean over a decision's picks) | 4 | 0.419 | 0.488 | 2 of 4 |
| flaime_al | true utility of the picks (best of a decision's picks) | 4 | 0.532 | 0.565 | 3 of 4 |
