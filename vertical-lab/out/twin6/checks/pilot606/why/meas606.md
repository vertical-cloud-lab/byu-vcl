# What the lab measures, and how gpbo7's predictions at its picks compare (PR 606, step 2)

`why606_meas.py`. Everything is simulated.

## 1. The reported readings against the part's own (every printed cube, round 8's paired runs)

| Cubes | n | Bar | Reported pass | True pass | True fail when reported pass | Reported fail when true pass |
|---|---|---|---|---|---|---|
| all cubes | 54756 | density | 0.345 | 0.347 | 0.225 | 0.231 |
| all cubes | 54756 | crack | 0.603 | 0.625 | 0.184 | 0.213 |
| all cubes | 54756 | both | 0.249 | 0.283 | 0.300 | 0.383 |
| bars cubes | 6084 | density | 0.417 | 0.446 | 0.171 | 0.225 |
| bars cubes | 6084 | crack | 0.606 | 0.624 | 0.184 | 0.207 |
| bars cubes | 6084 | both | 0.304 | 0.363 | 0.251 | 0.373 |
| tested bars | 4059 | density | 0.612 | 0.649 | 0.162 | 0.210 |
| tested bars | 4059 | crack | 0.723 | 0.758 | 0.164 | 0.203 |
| tested bars | 4059 | both | 0.456 | 0.535 | 0.251 | 0.362 |

Reported minus true density: mean -0.0035, median +0.0002; a true density of 0.990-0.995 reads as passing in 34% of cubes.

## 2. gpbo7's prediction at each pick against the first build and test of it

| Days | Picks | Built | z sd: ys | log el | log por | log crack | 95 % coverage: log por | log crack | P(density bar), predicted / built passing | P(crack-free), predicted / passing | P(both) / both | Both pass in the truth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0-180 | 396 | 89 | 1.46 | 2.45 | 2.09 | 2.08 | 0.57 | 0.74 | 0.65 / 0.33 | 0.89 / 0.58 | 0.59 / 0.21 | 0.31 |
| 180-240 | 714 | 306 | 1.11 | 1.93 | 1.65 | 1.82 | 0.73 | 0.80 | 0.68 / 0.49 | 0.81 / 0.68 | 0.58 / 0.36 | 0.41 |
| 240-300 | 876 | 452 | 1.47 | 1.44 | 1.47 | 1.21 | 0.84 | 0.92 | 0.77 / 0.73 | 0.82 / 0.73 | 0.63 / 0.54 | 0.76 |
| 300-365 | 1020 | 572 | 1.19 | 1.16 | 1.37 | 1.23 | 0.86 | 0.96 | 0.69 / 0.69 | 0.77 / 0.74 | 0.53 / 0.52 | 0.59 |
| 0-365 | 3006 | 1419 | 1.32 | 1.56 | 1.59 | 1.47 | 0.81 | 0.90 | 0.71 / 0.64 | 0.80 / 0.72 | 0.58 / 0.47 | 0.59 |

Mean z at the picks (measured - predicted, in predictive sd): ys -0.34, log_el -0.59, log_por +0.28, log_crack +0.23

**P(both bars) predicted on one build against the share of built picks passing both** (binned):

| Predicted | Picks | Mean predicted | Passing (reported) | Passing (true part) |
|---|---|---|---|---|
| 0.0-0.1 | 41 | 0.06 | 0.07 | 0.10 |
| 0.1-0.3 | 134 | 0.20 | 0.21 | 0.18 |
| 0.3-0.5 | 267 | 0.42 | 0.42 | 0.48 |
| 0.5-0.7 | 556 | 0.60 | 0.55 | 0.73 |
| 0.7-0.9 | 343 | 0.78 | 0.53 | 0.68 |
| 0.9-1.0 | 78 | 0.95 | 0.49 | 0.51 |
