Trace `r6c_vertical_parallel_gpbo_generous_s0`, decision points every 7 days, refit when the rows grow by 10 %. Rows: ys 162, log_el 162, log_por 278, log_crack 278, made 473.

| Rows | MAP fit (CPU s) | Condition on one row (CPU s) | NUTS fit, BoTorch defaults (CPU s) |
|---|---|---|---|
| 25 | 2.29 | 0.0073 | 22 |
| 50 | 0.37 | 0.0049 | 17 |
| 100 | 0.80 | 0.0068 | 29 |
| 200 | 2.37 | 0.0098 | – |
| 400 | 28.52 | 0.0204 | – |
| 800 | 216.16 | 0.0909 | – |

Over every point, then (the last four columns) over the points where the growing interval kept its hyperparameters (conditioned or unchanged), where the two can differ: at a refit they are the same model.

| Model | Points | Refits / conditioned / unchanged | CPU s, growing interval / refit every time | Next 30 days' LPD, growing / every time | RMSE, growing / every time | Kept points: LPD, growing / every time | Kept: RMSE | Kept: mean shift / sd of y (median, max) | Kept: sd ratio (median) |
|---|---|---|---|---|---|---|---|---|---|
| ys | 30 (rows 5-161) | 16 / 8 / 6 | 15.7 / 36.8 | -6.222 / -6.089 | 68.930 / 67.618 | -6.850 / -6.563 | 87.537 / 84.725 | 0.180, 0.588 | 1.000 |
| log_el | 30 (rows 5-161) | 16 / 8 / 6 | 6.2 / 13.8 | -3.295 / -3.199 | 0.622 / 0.609 | -4.766 / -4.559 | 0.759 / 0.730 | 0.061, 0.238 | 0.987 |
| log_por | 37 (rows 4-277) | 25 / 10 / 2 | 25.0 / 43.1 | -4.717 / -3.895 | 1.191 / 1.201 | -7.334 / -4.799 | 1.189 / 1.221 | 0.128, 0.391 | 1.003 |
| log_crack | 37 (rows 4-277) | 25 / 10 / 2 | 12.5 / 23.6 | -3.712 / -3.757 | 1.619 / 1.625 | -3.588 / -3.727 | 1.434 / 1.452 | 0.101, 0.222 | 1.006 |
