| Point | Tested / built | Model | LOAO ys: RMSE, rank corr., in 90 % | LOAO log por: RMSE, rank corr., in 90 % | LOAO log crack: RMSE, rank corr., in 90 % | LOAO utility RMSE, rank corr. | LOFO ys RMSE | LOFO utility RMSE | next 30 d ys RMSE, in 90 % | next 30 d log por RMSE |
|---|---|---|---|---|---|---|---|---|---|---|
| flaime_al s0 d182 | 13 / 23 | gpbo7 | 47.1, 0.90, 1.00 | 0.839, 0.73, 0.96 | 0.708, 0.90, 0.96 | 0.174, 0.46 | 47.9 | 0.264 | 50.2, 0.86 | 1.79 |
| flaime_al s0 d182 | 13 / 23 | bofn7 | 51.9, 0.92, 0.92 | 0.871, 0.74, 0.87 | 0.644, 0.92, 1.00 | 0.154, 0.58 | 53.2 | 0.250 | 83.4, 0.71 | 1.84 |
| flaime_al s0 d245 | 24 / 40 | gpbo7 | 39.3, 0.94, 0.96 | 0.974, 0.56, 0.93 | 1.2, 0.70, 0.97 | 0.197, 0.16 | 53.6 | 0.186 | 32, 0.62 | 1.34 |
| flaime_al s0 d245 | 24 / 40 | bofn7 | 56.1, 0.84, 0.83 | 0.987, 0.58, 0.90 | 1.07, 0.70, 0.90 | 0.214, 0.05 | 45.7 | 0.194 | 72, 0.38 | 1.33 |
| flaime_al s0 d302 | 40 / 56 | gpbo7 | 24.2, 0.89, 0.87 | 0.941, 0.70, 0.90 | 1.03, 0.66, 0.95 | 0.243, 0.59 | 52.3 | 0.278 | 26.6, 0.83 | 1.33 |
| flaime_al s0 d302 | 40 / 56 | bofn7 | 32.4, 0.89, 0.90 | 0.933, 0.70, 0.93 | 1.19, 0.60, 0.85 | 0.273, 0.49 | 44.7 | 0.282 | 48.6, 0.83 | 1.27 |
| flaime_al s1 d186 | 14 / 22 | gpbo7 | 30.8, 0.95, 0.93 | 0.349, 0.97, 1.00 | 0.76, 0.88, 0.96 | 0.178, 0.61 | 37.4 | 0.260 | 95.9, 0.43 | 1.57 |
| flaime_al s1 d186 | 14 / 22 | bofn7 | 28.5, 0.93, 0.93 | 0.378, 0.95, 1.00 | 0.677, 0.90, 0.96 | 0.157, 0.56 | 44.4 | 0.251 | 94.5, 0.43 | 1.59 |
| flaime_al s1 d246 | 29 / 39 | gpbo7 | 28.6, 0.86, 0.97 | 0.632, 0.89, 0.95 | 0.866, 0.72, 0.93 | 0.223, 0.40 | 52.6 | 0.245 | 22, 0.83 | 1.41 |
| flaime_al s1 d246 | 29 / 39 | bofn7 | 29.8, 0.84, 0.93 | 0.561, 0.91, 0.95 | 0.856, 0.75, 0.93 | 0.222, 0.47 | 53.8 | 0.248 | 26.6, 0.83 | 1.88 |
| flaime_al s1 d302 | 41 / 56 | gpbo7 | 22.4, 0.92, 1.00 | 0.692, 0.89, 0.93 | 0.977, 0.66, 0.88 | 0.284, 0.25 | 59.8 | 0.223 | 37.8, 0.50 | 1.21 |
| flaime_al s1 d302 | 41 / 56 | bofn7 | 24.2, 0.90, 0.93 | 0.707, 0.84, 0.90 | 1.1, 0.41, 0.90 | 0.308, 0.15 | 62 | 0.232 | 28.3, 0.67 | 1.01 |

True utility of the picks at each point (the mean of 8 draws of each pick's part, the seed's truth):

| Point | Best measured so far | gpbo7: mean, best pick | bofn7: mean, best pick | bofn7's picks |
|---|---|---|---|---|
| flaime_al s0 d182 | 0.609 | 0.000, 0.000 | 0.000, 0.000 | new, new, new |
| flaime_al s0 d245 | 0.609 | 0.473, 0.724 | 0.500, 0.754 | reuse, new, new |
| flaime_al s0 d302 | 0.804 | 0.236, 0.707 | 0.472, 0.754 | reuse, new, new |
| flaime_al s1 d186 | 0.784 | 0.000, 0.000 | 0.000, 0.000 | new, new, new |
| flaime_al s1 d246 | 0.784 | 0.249, 0.746 | 0.244, 0.732 | new, new, reuse |
| flaime_al s1 d302 | 0.784 | 0.255, 0.764 | 0.378, 0.745 | reuse, new, new |

Over all points, by campaign (mean over points; ``bofn7 better`` counts the points where the network's number is the better one):

| Campaign | Measure | Points | gpbo7 | bofn7 | bofn7 better |
|---|---|---|---|---|---|
| flaime_al | leave one alloy out, ys, rmse | 6 | 32.1 | 37.2 | 1 of 6 |
| flaime_al | leave one alloy out, ys, spearman | 6 | 0.91 | 0.887 | 1 of 6 |
| flaime_al | leave one alloy out, ys, cover90 | 6 | 0.953 | 0.908 | 4 of 6 |
| flaime_al | leave one alloy out, ys, nlpd | 6 | 4.59 | 4.67 | 2 of 6 |
| flaime_al | leave one alloy out, log_el, rmse | 6 | 0.253 | 0.322 | 0 of 6 |
| flaime_al | leave one alloy out, log_el, spearman | 6 | 0.816 | 0.615 | 1 of 6 |
| flaime_al | leave one alloy out, log_el, cover90 | 6 | 0.904 | 0.873 | 2 of 6 |
| flaime_al | leave one alloy out, log_el, nlpd | 6 | -0.226 | 0.0799 | 0 of 6 |
| flaime_al | leave one alloy out, log_por, rmse | 6 | 0.738 | 0.74 | 2 of 6 |
| flaime_al | leave one alloy out, log_por, spearman | 6 | 0.792 | 0.785 | 4 of 6 |
| flaime_al | leave one alloy out, log_por, cover90 | 6 | 0.943 | 0.925 | 3 of 6 |
| flaime_al | leave one alloy out, log_por, nlpd | 6 | 0.941 | 0.972 | 3 of 6 |
| flaime_al | leave one alloy out, log_crack, rmse | 6 | 0.924 | 0.921 | 4 of 6 |
| flaime_al | leave one alloy out, log_crack, spearman | 6 | 0.755 | 0.714 | 4 of 6 |
| flaime_al | leave one alloy out, log_crack, cover90 | 6 | 0.941 | 0.923 | 2 of 6 |
| flaime_al | leave one alloy out, log_crack, nlpd | 6 | 1.22 | 1.32 | 1 of 6 |
| flaime_al | leave one alloy out, utility, rmse | 6 | 0.216 | 0.221 | 3 of 6 |
| flaime_al | leave one alloy out, utility, spearman | 6 | 0.411 | 0.383 | 2 of 6 |
| flaime_al | leave one family out, ys, rmse | 6 | 50.6 | 50.6 | 2 of 6 |
| flaime_al | leave one family out, ys, spearman | 6 | 0.619 | 0.742 | 4 of 6 |
| flaime_al | leave one family out, ys, cover90 | 6 | 0.924 | 0.936 | 2 of 6 |
| flaime_al | leave one family out, ys, nlpd | 6 | 5.3 | 5.25 | 2 of 6 |
| flaime_al | leave one family out, log_el, rmse | 6 | 0.339 | 0.367 | 1 of 6 |
| flaime_al | leave one family out, log_el, spearman | 6 | 0.516 | 0.454 | 3 of 6 |
| flaime_al | leave one family out, log_el, cover90 | 6 | 0.869 | 0.875 | 2 of 6 |
| flaime_al | leave one family out, log_el, nlpd | 6 | 0.308 | 0.385 | 1 of 6 |
| flaime_al | leave one family out, log_por, rmse | 6 | 1.04 | 1.01 | 3 of 6 |
| flaime_al | leave one family out, log_por, spearman | 6 | 0.642 | 0.63 | 2 of 6 |
| flaime_al | leave one family out, log_por, cover90 | 6 | 0.815 | 0.837 | 2 of 6 |
| flaime_al | leave one family out, log_por, nlpd | 6 | 1.41 | 1.38 | 2 of 6 |
| flaime_al | leave one family out, log_crack, rmse | 6 | 1.08 | 1.02 | 5 of 6 |
| flaime_al | leave one family out, log_crack, spearman | 6 | 0.583 | 0.593 | 4 of 6 |
| flaime_al | leave one family out, log_crack, cover90 | 6 | 0.929 | 0.928 | 3 of 6 |
| flaime_al | leave one family out, log_crack, nlpd | 6 | 1.44 | 1.45 | 3 of 6 |
| flaime_al | leave one family out, utility, rmse | 6 | 0.243 | 0.243 | 2 of 6 |
| flaime_al | leave one family out, utility, spearman | 6 | 0.279 | 0.211 | 2 of 6 |
| flaime_al | next 30 days, ys, rmse | 6 | 44.1 | 58.9 | 2 of 6 |
| flaime_al | next 30 days, ys, spearman | 6 | 0.544 | 0.302 | 2 of 6 |
| flaime_al | next 30 days, ys, cover90 | 6 | 0.68 | 0.642 | 1 of 6 |
| flaime_al | next 30 days, ys, nlpd | 6 | 5.95 | 6.28 | 2 of 6 |
| flaime_al | next 30 days, log_el, rmse | 6 | 0.506 | 0.472 | 3 of 6 |
| flaime_al | next 30 days, log_el, spearman | 6 | 0.288 | 0.169 | 1 of 6 |
| flaime_al | next 30 days, log_el, cover90 | 6 | 0.618 | 0.669 | 2 of 6 |
| flaime_al | next 30 days, log_el, nlpd | 6 | 5.51 | 2.77 | 4 of 6 |
| flaime_al | next 30 days, log_por, rmse | 6 | 1.44 | 1.49 | 3 of 6 |
| flaime_al | next 30 days, log_por, spearman | 6 | 0.247 | 0.166 | 3 of 6 |
| flaime_al | next 30 days, log_por, cover90 | 6 | 0.626 | 0.483 | 0 of 6 |
| flaime_al | next 30 days, log_por, nlpd | 6 | 7.86 | 7 | 2 of 6 |
| flaime_al | next 30 days, log_crack, rmse | 6 | 1.15 | 1.08 | 4 of 6 |
| flaime_al | next 30 days, log_crack, spearman | 6 | 0.323 | 0.432 | 4 of 6 |
| flaime_al | next 30 days, log_crack, cover90 | 6 | 0.699 | 0.788 | 3 of 6 |
| flaime_al | next 30 days, log_crack, nlpd | 6 | 2.8 | 2.62 | 4 of 6 |
| flaime_al | true utility of the picks (mean over a decision's picks) | 6 | 0.202 | 0.266 | 3 of 6 |
| flaime_al | true utility of the picks (best of a decision's picks) | 6 | 0.490 | 0.497 | 2 of 6 |
