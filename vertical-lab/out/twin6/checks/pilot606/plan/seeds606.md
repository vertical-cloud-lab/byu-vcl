
<!-- uncapped606 -->
> **Marked on 2026-12-31:** the pilot's random searches (`random_filtered`, `random_uniform`) drew their designs from a region without aluminum's mineral-burden cap, which every other arm's region has (stage 0's fault 2, [`faults_s0.md`](../stage0/faults/faults_s0.md)). They were not rerun. Wherever this report's tables show them, they are marked † *uncapped*; stage 0's and stage 2's random searches have the cap. Text written before this note refers to the uncapped versions too.

**The paired sd of each measure between arms in the pilot (each lab: every pair of arms but `random_uniform`; lab against lab: automated against conventional `gpbo7` at the same seed), and the smallest difference detectable at 80 % power: unadjusted at two-sided 5 %, and for the 7 main comparisons at a 10% family-wise level (Bonferroni, each at 1.43 %)**

| Measure | Scope | Paired sd | 8 seeds (the pilot) | 16 seeds | 24 | 32 | 16 seeds, main comparisons | 24 | 32 | Seeds for 0.05 (unadjusted / main) | for 0.1 | for 0.2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B | automated lab | 0.029 | 0.033 | 0.021 | 0.017 | 0.015 | 0.026 | 0.021 | 0.017 | 5 / 7 | 3 / 4 | 2 / 3 |
| B | conventional lab | 0.155 | 0.179 | 0.116 | 0.092 | 0.079 | 0.142 | 0.111 | 0.095 | 78 / 107 | 21 / 30 | 7 / 10 |
| B | both labs pooled | 0.120 | 0.138 | 0.090 | 0.071 | 0.061 | 0.110 | 0.086 | 0.073 | 47 / 66 | 14 / 19 | 6 / 8 |
| B | lab against lab | 0.063 | 0.073 | 0.047 | 0.038 | 0.032 | 0.058 | 0.045 | 0.039 | 15 / 21 | 6 / 8 | 4 / 5 |
| R, recorded rule | automated lab | 0.404 | 0.467 | 0.302 | 0.241 | 0.206 | 0.370 | 0.290 | 0.247 | 514 / 709 | 130 / 180 | 34 / 48 |
| R, recorded rule | conventional lab | 0.387 | 0.448 | 0.290 | 0.231 | 0.198 | 0.355 | 0.279 | 0.237 | 473 / 653 | 120 / 166 | 32 / 44 |
| R, recorded rule | both labs pooled | 0.394 | 0.456 | 0.295 | 0.235 | 0.202 | 0.361 | 0.284 | 0.241 | 490 / 677 | 124 / 172 | 33 / 46 |
| R, recorded rule | lab against lab | 0.717 | 0.829 | 0.538 | 0.428 | 0.367 | 0.657 | 0.516 | 0.439 | 1617 / 2233 | 406 / 561 | 103 / 143 |
| R, part 2's rule | automated lab | 0.049 | 0.057 | 0.037 | 0.029 | 0.025 | 0.045 | 0.035 | 0.030 | 10 / 14 | 5 / 6 | 3 / 4 |
| R, part 2's rule | conventional lab | 0.372 | 0.430 | 0.279 | 0.222 | 0.190 | 0.341 | 0.267 | 0.227 | 436 / 602 | 111 / 153 | 30 / 41 |
| R, part 2's rule | both labs pooled | 0.286 | 0.330 | 0.214 | 0.171 | 0.146 | 0.262 | 0.206 | 0.175 | 259 / 357 | 66 / 92 | 19 / 26 |
| R, part 2's rule | lab against lab | 0.287 | 0.332 | 0.215 | 0.171 | 0.147 | 0.263 | 0.206 | 0.175 | 261 / 360 | 67 / 93 | 19 / 26 |
| monthly R, part 2's rule | automated lab | 0.134 | 0.154 | 0.100 | 0.080 | 0.068 | 0.122 | 0.096 | 0.082 | 59 / 81 | 17 / 23 | 6 / 8 |
| monthly R, part 2's rule | conventional lab | 0.262 | 0.303 | 0.196 | 0.156 | 0.134 | 0.240 | 0.188 | 0.160 | 218 / 301 | 56 / 78 | 16 / 22 |
| monthly R, part 2's rule | both labs pooled | 0.218 | 0.252 | 0.163 | 0.130 | 0.111 | 0.200 | 0.157 | 0.133 | 151 / 209 | 40 / 55 | 12 / 16 |
| monthly R, part 2's rule | lab against lab | 0.119 | 0.137 | 0.089 | 0.071 | 0.061 | 0.109 | 0.085 | 0.073 | 47 / 65 | 14 / 19 | 5 / 7 |

**For scale: the pilot's own paired differences for the main comparisons it ran (8 seeds, 90 % t-interval)**

| Comparison | B | R, part 2's rule |
|---|---|---|
| automated: bofn7 minus gpbo7 | +0.001 [-0.006, +0.008] (n 8) | -0.002 [-0.030, +0.026] (n 8) |
| automated: gpbo7 minus random_filtered † | +0.059 [+0.037, +0.081] (n 8) | +0.065 [+0.035, +0.096] (n 8) |
| conventional: bofn7 minus gpbo7 | -0.043 [-0.080, -0.005] (n 8) | -0.035 [-0.297, +0.226] (n 8) |
| conventional: gpbo7 minus random_filtered † | +0.131 [+0.042, +0.219] (n 8) | +0.073 [-0.140, +0.287] (n 8) |
