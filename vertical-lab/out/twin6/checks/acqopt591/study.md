# Issue 591: the old list against the new search at saved decision points

18 decision points from the automated lab's runs (round 6c, generous stock, aluminum unless stated), each with the planner's own fitted model held fixed (its posterior, its designs in flight as kriging-believer rows, today's cost line). Every method maximizes the same function: the first pick's log EI per dollar, the value `gpbo_ga` maximizes and, up to its 1e-12 clamp, what `gpbo` ranks by. The *reference* at a decision point is the best value any method reached with a design that meets every limit. A gap of g (logs) means the method reached exp(g) of the reference's EI per dollar; the tables give exp(-g), how many times more EI per dollar the reference found. Repeats use different seeds. *True* is the truth's utility of the picked design at its own settings (the run's truth seed), the mean of 8 makes. Everything is simulated.

## Each method over all decision points

| Method | median left behind | worst | median repeat sd (logs) | exact | median elements | mean true | median s | designs scored |
|---|---|---|---|---|---|---|---|---|
| old list, the planner's own | 3.94x | 2,766,430,558.32x | - | 94% | 6 | 0.119 | 2.26 | 382 |
| old list (384) | 3.28x | 7,277,782,013.69x | 0.160 | 96% | 6 | 0.149 | 0.22 | 382 |
| list of 65,536 | 1.66x | 2,257,802.71x | 0.048 | 97% | 6 | 0.122 | 31.42 | 65,535 |
| random search (384) | 17.23x | 758,221,752.41x | 0.155 | 100% | 6 | 0.000 | 0.07 | 384 |
| random search (65,536) | 5.02x | 272,353.18x | 0.089 | 100% | 6 | 0.059 | 8.10 | 65,536 |
| GA alone | 1.02x | 3.32x | 0.006 | 100% | 7 | 0.162 | 2.31 | 5,466 |
| GA + gradient polish | 1.00x | 2.81x | 0.013 | 100% | 7 | 0.149 | 4.11 | 5,818 |
| gradients, no element limit | 1.01x | 2,010,303.03x | 0.006 | 8% | 12 | 0.127 | 33.47 | 2,810 |

*Left behind*: exp(-gap), the reference's EI per dollar over the method's (1.00x: the method found the reference). *Exact*: the share of picks that meet every limit, the element count included; the gradient search without the element limit is scored on a problem the lab forbids, so its value is an upper bound that its picks can't use. The old list's own picks come from `Space.sample` and `perturb_design`, which repair by scaling down, and do not count elements.

## Each decision point

| Run | Day | Results | In flight | Old list | List of 65,536 | Random search (65,536) | GA | GA + polish | No element limit (elements) | Old pick's true | GA + polish true |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gpbo s0 | 168 | 6 | 37 | -10.612 | -10.354 ± 0.008 | -10.525 ± 0.081 | -10.166 ± 0.003 | -10.158 ± 0.000 | -10.156 ± 0.000 (10) | 0.000 | 0.000 |
| gpbo s0 | 228 | 16 | 138 | -11.235 | -10.711 ± 0.001 | -11.179 ± 0.046 | -10.570 ± 0.052 | -10.564 ± 0.050 | -10.523 ± 0.000 (14) | 0.000 | 0.121 |
| gpbo s0 | 247 | 46 | 163 | -10.487 | -9.254 ± 0.053 | -11.658 ± 0.111 | -9.119 ± 0.002 | -9.112 ± 0.000 | -11.411 ± 2.301 (8) | 0.000 | 0.000 |
| gpbo s0 | 276 | 98 | 131 | -12.856 | -12.554 ± 0.106 | -12.553 ± 0.098 | -11.494 ± 0.002 | -11.486 ± 0.000 | -11.486 ± 0.000 (11) | 0.000 | 0.000 |
| gpbo s0 | 291 | 137 | 119 | -14.716 | -13.196 ± 0.054 | -13.237 ± 0.111 | -11.777 ± 0.005 | -11.770 ± 0.000 | -11.767 ± 0.000 (9) | 0.000 | 0.000 |
| gpbo s0 | 308 | 152 | 164 | -15.892 | -14.893 ± 0.105 | -15.076 ± 0.055 | -13.086 ± 0.008 | -13.064 ± 0.011 | -13.056 ± 0.000 (10) | 0.000 | 0.630 |
| gpbo s1 | 201 | 8 | 104 | -11.483 | -11.343 ± 0.013 | -12.967 ± 0.098 | -11.178 ± 0.001 | -11.177 ± 0.000 | -11.176 ± 0.000 (14) | 0.000 | 0.000 |
| gpbo s1 | 220 | 29 | 156 | -21.223 | -19.856 ± 0.056 | -19.698 ± 0.159 | -18.021 ± 0.100 | -17.992 ± 0.107 | -18.018 ± 0.086 (14) | 0.000 | 0.000 |
| gpbo s1 | 238 | 53 | 195 | -51.244 | -43.284 ± 0.850 | -41.711 ± 0.307 | -30.239 ± 0.341 | -30.001 ± 0.286 | -30.625 ± 0.367 (8) | 0.000 | 0.000 |
| gpbo s1 | 252 | 100 | 211 | -16.849 | -10.568 ± 0.139 | -21.793 ± 0.187 | -9.741 ± 0.003 | -9.734 ± 0.000 | -20.925 ± 3.323 (4) | 0.000 | 0.000 |
| gpbo s1 | 266 | 139 | 219 | -11.379 | -9.831 ± 0.168 | -16.565 ± 0.043 | -9.181 ± 0.002 | -9.174 ± 0.000 | -16.996 ± 0.000 (11) | 0.000 | 0.000 |
| gpbo s1 | 285 | 175 | 246 | -34.823 | -30.912 ± 0.368 | -29.752 ± 0.100 | -21.850 ± 0.176 | -21.806 ± 0.188 | -22.401 ± 0.297 (12) | 0.000 | 0.000 |
| saasbo s0 | 170 | 6 | 34 | -10.999 | -10.352 ± 0.043 | -10.419 ± 0.170 | -9.438 ± 0.004 | -9.433 ± 0.000 | -9.458 ± 0.025 (10) | 0.603 | 0.581 |
| saasbo s0 | 198 | 8 | 55 | -9.762 | -9.701 ± 0.004 | -9.696 ± 0.003 | -9.604 ± 0.015 | -9.597 ± 0.021 | -9.564 ± 0.000 (14) | 0.000 | 0.000 |
| saasbo s0 | 219 | 14 | 55 | -11.432 | -10.987 ± 0.044 | -11.930 ± 0.006 | -11.546 ± 0.256 | -11.448 ± 0.408 | -11.656 ± 0.043 (14) | 0.000 | 0.150 |
| saasbo s0 | 232 | 15 | 78 | -11.977 | -11.680 ± 0.025 | -12.279 ± 0.000 | -11.305 ± 0.030 | -11.259 ± 0.015 | -11.230 ± 0.017 (15) | 0.777 | 0.301 |
| saasbo s0 | 232 | 16 | 107 | -11.751 | -11.750 ± 0.000 | -11.747 ± 0.003 | -11.729 ± 0.004 | -11.705 ± 0.025 | -11.727 ± 0.004 (8) | 0.000 | 0.138 |
| saasbo s0 | 242 | 25 | 111 | -11.673 | -10.973 ± 0.016 | -13.137 ± 0.036 | -10.508 ± 0.007 | -10.478 ± 0.017 | -10.468 ± 0.007 (15) | 0.764 | 0.760 |

Values are log EI per dollar (mean ± sd over the repeats).

## The distance rule

Every method's pick keeps 0.03 (composition features) from every design tested or in flight, `gpbo_ga`'s rule. The old planner had no such rule: at 1 of 18 decision points its own first pick sat closer than that; of its lists, a median 0.3% of designs did. The gradient search without the element limit can't take the rule as a constraint; 1 of its 36 picks broke it.

Against the first pass without the rule (`notaboo/`, the same decision points and seeds), the rule changed the log value reached by GA + gradient polish by a median -0.000 (range -0.914 to +1.329); old list (384) by a median +0.000 (range -0.099 to +0.623).

## The picks' true utility

| Method | picks | share above 0 | mean | median |
|---|---|---|---|---|
| old list, the planner's own | 18 | 17% | 0.119 | 0.000 |
| old list (384) | 90 | 21% | 0.149 | 0.000 |
| list of 65,536 | 36 | 17% | 0.122 | 0.000 |
| random search (384) | 90 | 0% | 0.000 | 0.000 |
| random search (65,536) | 36 | 11% | 0.059 | 0.000 |
| GA alone | 90 | 24% | 0.162 | 0.000 |
| GA + gradient polish | 90 | 22% | 0.149 | 0.000 |
| gradients, no element limit | 36 | 19% | 0.127 | 0.000 |

Point by point, GA + polish's picks (mean over repeats) scored higher than the old planner's own at 4 of 18 decision points and lower at 3. A pick's true utility is one draw of what the lab would find, the mean of 8 makes at its own settings; a high EI per dollar is a bet on improvement, not a promise, so this is a check of direction, not of size.

