# The milder wrong screen, chosen without running any planner (simulated)

Written by `wrong_s0.py report` from `wrong_s0.py sample`'s draws (5,000 uniform designs a seed in the planners' limits, seeds 0-7, the same generator as `screen_s0.py`; the arrays are not kept in git: `wrong_s0.py sample` remakes them in about 4 minutes, 0.06 CPU-h). The truth is read only to score designs and to make the experimenter's counterfactual screens.

Columns: the share of each seed's truly top-decile designs the node passes (mean, then each seed); of all designs with a positive true utility; of the whole sample; the best true utility it passes as a share of the sample's best (mean, worst seed); and the share of what it passes that the truth's own crack gate fails (its quantities against the same thresholds), the screen's errors in the other direction.


## flaime_al: factor 2.71

| Screen | Top decile passed | Per seed | Positive passed | Sample passed | Best passed / best (worst seed) | Passed that truly fail the crack gate |
|---|---|---|---|---|---|---|
| right (the truth's own) | 1.00 | 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00 | 1.00 | 0.63 | 1.00 (1.00) | 0.00 |
| the pilot's node | 0.80 | 0.80, 0.80, 0.60, 0.80, 0.80, 0.80, 0.90, 0.90 | 0.84 | 0.46 | 1.00 (0.98) | 0.07 |
| half (x 4.77) | 0.50 | 0.60, 0.40, 0.20, 0.40, 0.60, 0.60, 0.50, 0.70 | 0.64 | 0.23 | 0.98 (0.93) | 0.00 |
| wrong, new default (errors x 2.71) | 0.50 | 0.50, 0.70, 0.40, 0.60, 0.30, 0.50, 0.70, 0.30 | 0.67 | 0.41 | 0.98 (0.92) | 0.17 |
| wrong_extreme (the old wrong: reflected) | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00 | 0.00 | 0.37 | 0.00 (0.00) | 1.00 |

## onr_cu: factor 15

| Screen | Top decile passed | Per seed | Positive passed | Sample passed | Best passed / best (worst seed) | Passed that truly fail the crack gate |
|---|---|---|---|---|---|---|
| right (the truth's own) | 0.99 | 1.00, 1.00, 1.00, 1.00, 1.00, 0.95, 1.00, 1.00 | 0.96 | 0.47 | 1.00 (1.00) | 0.00 |
| the pilot's node | 0.95 | 1.00, 1.00, 0.86, 0.91, 1.00, 0.90, 0.96, 1.00 | 0.95 | 0.48 | 1.00 (1.00) | 0.04 |
| half (x 2.0) | 0.50 | 0.33, 0.50, 0.41, 0.48, 0.61, 0.50, 0.71, 0.44 | 0.54 | 0.29 | 0.98 (0.91) | 0.00 |
| wrong, new default (errors x 15.0) | 0.50 | 0.42, 0.59, 0.36, 0.62, 0.44, 0.50, 0.46, 0.61 | 0.74 | 0.57 | 0.94 (0.91) | 0.30 |
| wrong_extreme (the old wrong: reflected) | 0.00 | 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00 | 0.00 | 0.00 | 0.00 (0.00) | 1.00 |

## The MS&T level's screen, for comparison (`wrong_s0.py msnt`)

The level's screen passes a composition whose freezing-range index is at most 0.25; kappa is how much the nucleant suppresses cracking, which the screen can't see. 400,000 uniform designs of the level's problem; the same measures.

| kappa | Top decile passed | Positive passed | Best passed / best |
|---|---|---|---|
| 0.0 | 0.370 | 0.193 | 0.995 |
| 0.5 | 0.093 | 0.110 | 0.887 |
| 1.0 | 0.001 | 0.066 | 0.689 |

So at kappa = 1 the MS&T screen fails essentially all of the truly top-decile designs, not about half: what it keeps is far from the best region, and the best design it passes reaches about 69 % of the best. Even at kappa = 0 its threshold (0.25, against the truth's crack midpoint 0.38) passes only 37 % of the top decile. The plan's line "failing about half of the truly best designs, as kappa = 1 does" was wrong on that point. The twin's new `wrong` fails about half, and the best design it passes is 94-98 % of the sample's best on average (91 % at the worst seed); `wrong_extreme` fails all of them and passes nothing of value, harsher than kappa = 1 on what is left.
