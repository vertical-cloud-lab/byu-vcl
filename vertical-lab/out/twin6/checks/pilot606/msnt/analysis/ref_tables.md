# PRs 652 and 656's committed runs, scored by this level's rules

The runs digital-alloy-lab PRs 652 (`rerun-651/results-opt`, a14314c) and 656 (`library-reference/results`, b9c08a0) committed with the same code as a method here (Ax: PR 656 `ax_ei`; BOFN with reuse: PR 656 `bofn_reuse_lib`; tiered: PR 656 `tiered_lib`; random: PR 656 `random_stored`; plain EI: PR 652 `ei_nofloor`; pKGFN stand-in: PR 652 `pkgfn`), read by `fetch_ref_msnt606.py` and scored by `analyze_msnt606.py --ref` with the rules above. Their seed counts are the PRs' own.
B is the best alloy printed and tested so far, as % of each kappa's optimum. Intervals are 90 % t-intervals of the mean over seeds (paired, for differences). "–" means no runs.

## kappa = 0 (optimum 0.4848)

| Method | Seeds | B at $25k | B at $50k | B at $100k | Reach T80 by $100k | Restricted mean $ to T80 ($k) | Reach T90 | Restricted mean $ to T90 ($k) |
|---|---|---|---|---|---|---|---|---|
| Uniform random *(partial: 12 of 20)* | 12 | 23.2 (7.9 to 38.6) | 27.8 (13.3 to 42.3) | 35.7 (23.4 to 47.9) | 0% (0/12) | 100.0 (100.0 to 100.0) | 0% (0/12) | 100.0 (100.0 to 100.0) |
| Feasible-only random | 0 | – | – | – | – | – | – | – |
| Tiered CALPHAD screening *(partial: 12 of 20)* | 12 | 33.7 (26.2 to 41.2) | 63.3 (52.9 to 73.7) | 78.5 (69.4 to 87.7) | 67% (8/12) | 71.7 (57.3 to 86.0) | 8% (1/12) | 98.5 (95.8 to 101.2) |
| Researcher-led, one factor at a time | 0 | – | – | – | – | – | – | – |
| Standard BO (Ax) *(partial: 12 of 20)* | 12 | 12.2 (5.6 to 18.7) | 33.6 (22.2 to 45.0) | 56.9 (45.1 to 68.6) | 33% (4/12) | 91.9 (84.5 to 99.3) | 0% (0/12) | 100.0 (100.0 to 100.0) |
| Plain EI (ablation) *(partial: 4 of 20)* | 4 | 25.4 (6.4 to 44.4) | 50.5 (17.7 to 83.3) | 73.8 (50.2 to 97.5) | 50% (2/4) | 77.4 (38.2 to 116.5) | 25% (1/4) | 96.0 (86.8 to 105.3) |
| SAASBO | 0 | – | – | – | – | – | – | – |
| BOFN with powder reuse *(partial: 9 of 20)* | 9 | 41.7 (27.5 to 55.8) | 75.1 (61.1 to 89.1) | 92.2 (84.8 to 99.6) | 89% (8/9) | 50.7 (34.3 to 67.1) | 67% (6/9) | 68.9 (52.9 to 85.0) |
| BOFN without reuse (ablation) | 0 | – | – | – | – | – | – | – |
| pKGFN, hand-written stand-in (not the authors') *(partial: 8 of 20)* | 8 | 13.9 (5.7 to 22.2) | 40.1 (22.4 to 57.9) | 54.0 (34.6 to 73.4) | 25% (2/8) | 91.7 (81.0 to 102.4) | 12% (1/8) | 94.8 (85.0 to 104.7) |

## kappa = 0.5 (optimum 0.5307)

| Method | Seeds | B at $25k | B at $50k | B at $100k | Reach T80 by $100k | Restricted mean $ to T80 ($k) | Reach T90 | Restricted mean $ to T90 ($k) |
|---|---|---|---|---|---|---|---|---|
| Uniform random *(partial: 12 of 20)* | 12 | 43.3 (28.1 to 58.5) | 47.5 (33.1 to 62.0) | 52.4 (39.8 to 64.9) | 8% (1/12) | 93.4 (81.6 to 105.2) | 0% (0/12) | 100.0 (100.0 to 100.0) |
| Feasible-only random | 0 | – | – | – | – | – | – | – |
| Tiered CALPHAD screening *(partial: 12 of 20)* | 12 | 36.1 (25.8 to 46.3) | 55.1 (44.4 to 65.7) | 72.3 (65.9 to 78.7) | 42% (5/12) | 82.8 (69.5 to 96.0) | 0% (0/12) | 100.0 (100.0 to 100.0) |
| Researcher-led, one factor at a time | 0 | – | – | – | – | – | – | – |
| Standard BO (Ax) *(partial: 12 of 20)* | 12 | 32.7 (18.3 to 47.2) | 52.4 (37.6 to 67.3) | 73.3 (59.7 to 86.9) | 67% (8/12) | 67.4 (51.8 to 82.9) | 42% (5/12) | 89.6 (81.9 to 97.2) |
| Plain EI (ablation) | 0 | – | – | – | – | – | – | – |
| SAASBO | 0 | – | – | – | – | – | – | – |
| BOFN with powder reuse *(partial: 8 of 20)* | 8 | 47.1 (32.5 to 61.7) | 79.4 (71.0 to 87.9) | 94.8 (91.3 to 98.2) | 100% (8/8) | 43.8 (34.8 to 52.7) | 75% (6/8) | 68.3 (51.9 to 84.6) |
| BOFN without reuse (ablation) | 0 | – | – | – | – | – | – | – |
| pKGFN, hand-written stand-in (not the authors') | 0 | – | – | – | – | – | – | – |

## kappa = 1 (optimum 0.6937)

| Method | Seeds | B at $25k | B at $50k | B at $100k | Reach T80 by $100k | Restricted mean $ to T80 ($k) | Reach T90 | Restricted mean $ to T90 ($k) |
|---|---|---|---|---|---|---|---|---|
| Uniform random | 20 | 52.2 (42.9 to 61.5) | 61.1 (54.2 to 67.9) | 68.4 (64.5 to 72.3) | 15% (3/20) | 89.6 (77.8 to 101.5) | 0% (0/20) | 100.0 (100.0 to 100.0) |
| Feasible-only random | 0 | – | – | – | – | – | – | – |
| Tiered CALPHAD screening | 20 | 46.8 (38.1 to 55.6) | 54.1 (46.7 to 61.6) | 64.9 (61.9 to 67.8) | 10% (2/20) | 90.0 (78.1 to 101.9) | 0% (0/20) | 100.0 (100.0 to 100.0) |
| Researcher-led, one factor at a time | 0 | – | – | – | – | – | – | – |
| Standard BO (Ax) | 20 | 47.9 (36.2 to 59.6) | 65.0 (54.9 to 75.1) | 82.2 (74.5 to 89.9) | 75% (15/20) | 58.5 (45.9 to 71.1) | 45% (9/20) | 83.8 (75.5 to 92.2) |
| Plain EI (ablation) | 20 | 52.6 (41.6 to 63.6) | 65.0 (54.7 to 75.3) | 79.7 (70.5 to 88.9) | 70% (14/20) | 55.9 (40.6 to 71.2) | 40% (8/20) | 84.8 (76.0 to 93.6) |
| SAASBO | 0 | – | – | – | – | – | – | – |
| BOFN with powder reuse | 20 | 60.2 (48.8 to 71.6) | 76.9 (67.0 to 86.8) | 91.0 (85.3 to 96.8) | 85% (17/20) | 46.1 (32.5 to 59.7) | 75% (15/20) | 58.7 (46.3 to 71.0) |
| BOFN without reuse (ablation) | 0 | – | – | – | – | – | – | – |
| pKGFN, hand-written stand-in (not the authors') | 20 | 64.0 (57.6 to 70.4) | 72.3 (66.5 to 78.0) | 83.9 (81.0 to 86.7) | 60% (12/20) | 71.5 (56.9 to 86.2) | 20% (4/20) | 98.4 (96.9 to 100.0) |

## Paired differences against standard BO (Ax), exploratory

Method minus Ax on the seeds both have: B in points of the optimum (positive: better than Ax); restricted mean spend to the target in $k (negative: cheaper than Ax). Wins/losses: share of seeds where the method is better/worse than Ax (ties are neither). p: two-sided exact sign-flip permutation test.

### kappa = 0

| Method | Pairs | B at $25k | B at $50k | B at $100k (wins/losses; p) | $ to T80 ($k; p) | $ to T90 ($k; p) |
|---|---|---|---|---|---|---|
| Uniform random | 12 | 11.0 (-4.2 to 26.3) | -5.8 (-23.9 to 12.4) | -21.2 (-39.7 to -2.7) (33%/67%; p=0.067) | 8.1 (0.7 to 15.5); p=0.12 | 0.0 (0.0 to 0.0); p=1 |
| Feasible-only random | 0 | – | – | – | – | – |
| Tiered CALPHAD screening | 12 | 21.5 (12.1 to 30.9) | 29.7 (16.1 to 43.3) | 21.7 (5.3 to 38.0) (92%/8%; p=0.044) | -20.3 (-36.1 to -4.4); p=0.047 | -1.5 (-4.2 to 1.2); p=1 |
| Researcher-led, one factor at a time | 0 | – | – | – | – | – |
| Plain EI (ablation) | 4 | 14.3 (-5.5 to 34.1) | 22.9 (-2.1 to 47.8) | 4.9 (-9.2 to 18.9) (50%/50%; p=0.62) | -12.6 (-31.6 to 6.3); p=0.5 | -3.9 (-13.2 to 5.3); p=1 |
| SAASBO | 0 | – | – | – | – | – |
| BOFN with powder reuse | 9 | 29.9 (15.8 to 44.0) | 41.6 (20.2 to 62.9) | 34.6 (21.4 to 47.8) (100%/0%; p=0.0039) | -42.2 (-60.4 to -24.0); p=0.0078 | -31.1 (-47.1 to -15.0); p=0.031 |
| BOFN without reuse (ablation) | 0 | – | – | – | – | – |
| pKGFN, hand-written stand-in (not the authors') | 8 | 1.3 (-5.4 to 8.0) | 5.3 (-11.9 to 22.5) | -6.8 (-17.9 to 4.4) (38%/62%; p=0.3) | -0.3 (-8.6 to 8.0); p=1 | -5.2 (-15.0 to 4.7); p=1 |

### kappa = 0.5

| Method | Pairs | B at $25k | B at $50k | B at $100k (wins/losses; p) | $ to T80 ($k; p) | $ to T90 ($k; p) |
|---|---|---|---|---|---|---|
| Uniform random | 12 | 10.6 (-9.8 to 31.0) | -4.9 (-27.9 to 18.1) | -20.9 (-40.9 to -0.9) (25%/75%; p=0.088) | 26.1 (3.5 to 48.6); p=0.074 | 10.4 (2.8 to 18.1); p=0.062 |
| Feasible-only random | 0 | – | – | – | – | – |
| Tiered CALPHAD screening | 12 | 3.3 (-6.3 to 13.0) | 2.6 (-12.2 to 17.5) | -1.0 (-13.9 to 11.9) (33%/67%; p=0.89) | 15.4 (-3.5 to 34.3); p=0.18 | 10.4 (2.8 to 18.1); p=0.062 |
| Researcher-led, one factor at a time | 0 | – | – | – | – | – |
| Plain EI (ablation) | 0 | – | – | – | – | – |
| SAASBO | 0 | – | – | – | – | – |
| BOFN with powder reuse | 8 | 7.7 (-8.0 to 23.4) | 17.8 (0.6 to 35.0) | 17.6 (2.0 to 33.3) (75%/25%; p=0.039) | -16.5 (-40.1 to 7.1); p=0.23 | -24.7 (-41.4 to -8.1); p=0.031 |
| BOFN without reuse (ablation) | 0 | – | – | – | – | – |
| pKGFN, hand-written stand-in (not the authors') | 0 | – | – | – | – | – |

### kappa = 1

| Method | Pairs | B at $25k | B at $50k | B at $100k (wins/losses; p) | $ to T80 ($k; p) | $ to T90 ($k; p) |
|---|---|---|---|---|---|---|
| Uniform random | 20 | 4.3 (-8.5 to 17.1) | -3.9 (-14.9 to 7.0) | -13.8 (-22.7 to -5.0) (15%/85%; p=0.016) | 31.2 (20.2 to 42.1); p=0.00049 | 16.2 (7.8 to 24.5); p=0.0039 |
| Feasible-only random | 0 | – | – | – | – | – |
| Tiered CALPHAD screening | 20 | -1.0 (-7.3 to 5.2) | -10.9 (-18.0 to -3.7) | -17.3 (-25.0 to -9.7) (10%/90%; p=0.0016) | 31.5 (20.8 to 42.3); p=0.00024 | 16.2 (7.8 to 24.5); p=0.0039 |
| Researcher-led, one factor at a time | 0 | – | – | – | – | – |
| Plain EI (ablation) | 20 | 4.7 (-1.9 to 11.4) | 0.0 (-5.1 to 5.1) | -2.5 (-6.6 to 1.7) (35%/65%; p=0.31) | -2.6 (-14.8 to 9.6); p=0.73 | 1.0 (-9.5 to 11.5); p=0.89 |
| SAASBO | 0 | – | – | – | – | – |
| BOFN with powder reuse | 20 | 12.3 (5.1 to 19.6) | 11.9 (4.4 to 19.4) | 8.8 (1.3 to 16.4) (75%/25%; p=0.044) | -12.4 (-23.1 to -1.6); p=0.057 | -25.2 (-38.5 to -11.8); p=0.0046 |
| BOFN without reuse (ablation) | 0 | – | – | – | – | – |
| pKGFN, hand-written stand-in (not the authors') | 20 | 16.1 (8.0 to 24.3) | 7.3 (-1.4 to 15.9) | 1.7 (-6.6 to 9.9) (40%/60%; p=0.73) | 13.0 (-0.9 to 27.0); p=0.12 | 14.6 (6.9 to 22.3); p=0.0039 |

