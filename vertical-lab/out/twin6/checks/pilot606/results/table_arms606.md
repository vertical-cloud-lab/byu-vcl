† uncapped: the pilot's random searches drew from a region without aluminum's mineral-burden cap, which every other arm's region has (fault 2, found by stage 0 and fixed on 2026-12-31; stage 0's and stage 2's random searches have the cap). Not rerun, so not like for like with the other arms.

| Lab | Arm | Runs | R mean [90 % CI] | B mean [90 % CI] | R = 0 | R on one test | `rec_q` mean | `rec_conf` mean (runs with none) | New alloys tested | Copper B | CPU-h a run, mean (min-max) | Jobs a run, mean (max) | Memory restarts | Peak address space, GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| automated | `gpbo7` | 8 | 0.524 [0.233, 0.815] | 0.852 [0.840, 0.864] | 3 | 7 | 0.525 | 0.702 (0) | 394 | 0.454 | 3.6 (0.9-5.6) | 1.2 (2) | 7 | 2.4 |
| automated | `gpbo7_cal` | 8 | 0.729 [0.532, 0.927] | 0.853 [0.839, 0.867] | 1 | 5 | 0.726 | 0.717 (0) | 445 | 0.465 | 35.9 (16.9-59.8) | 7.8 (15) | 40 | 6.4 |
| automated | `gpbo7_score` | 8 | 0.723 [0.702, 0.745] | 0.781 [0.770, 0.792] | 0 | 5 | 0.724 | 0.644 (0) | 348 | 0.368 | 1.2 (0.5-2.1) | 1.0 (1) | 0 | 1.7 |
| automated | `gpbo7_ei` | 8 | 0.707 [0.513, 0.900] | 0.834 [0.815, 0.853] | 1 | 7 | 0.602 | 0.480 (0) | 403 | 0.413 | 1.0 (0.5-1.4) | 1.0 (1) | 2 | 2.2 |
| automated | `bofn7` | 8 | 0.723 [0.526, 0.920] | 0.853 [0.838, 0.868] | 1 | 4 | 0.723 | 0.819 (0) | 417 | 0.402 | 23.9 (11.8-41.9) | 6.1 (11) | 0 | 2.6 |
| automated | `random_filtered` † | 8 | 0.729 [0.695, 0.763] | 0.793 [0.769, 0.817] | 0 | 2 | 0.735 | 0.539 (0) | 365 | 0.000 | 0.7 (0.4-1.1) | 1.0 (1) | 7 | 2.1 |
| automated | `random_uniform` † | 8 | 0.071 [-0.064, 0.207] | 0.616 [0.540, 0.692] | 7 | 4 | 0.142 | 0.071 (0) | 67 | 0.054 | 0.2 (0.1-0.3) | 1.0 (1) | 0 | 1.4 |
| conventional | `gpbo7` | 8 | 0.285 [0.020, 0.551] | 0.789 [0.756, 0.822] | 5 | 7 | 0.286 | 0.470 (0) | 47 | 0.112 | 0.3 (0.2-0.4) | 1.0 (1) | 0 | 1.4 |
| conventional | `gpbo7_cal` | 8 | 0.549 [0.318, 0.781] | 0.754 [0.708, 0.799] | 2 | 6 | 0.555 | 0.537 (0) | 44 | 0.000 | 0.7 (0.4-1.0) | 1.0 (1) | 15 | 4.9 |
| conventional | `gpbo7_score` | 8 | 0.435 [0.239, 0.631] | 0.534 [0.371, 0.697] | 2 | 6 | 0.430 | 0.334 (0) | 37 | 0.062 | 0.2 (0.1-0.3) | 1.0 (1) | 0 | 1.3 |
| conventional | `gpbo7_ei` | 8 | 0.341 [0.095, 0.587] | 0.718 [0.664, 0.773] | 4 | 3 | 0.305 | 0.380 (0) | 42 | 0.046 | 0.3 (0.2-0.4) | 1.0 (1) | 0 | 1.3 |
| conventional | `bofn7` | 8 | 0.455 [0.252, 0.657] | 0.746 [0.691, 0.802] | 2 | 4 | 0.684 | 0.383 (0) | 43 | 0.021 | 0.6 (0.4-0.9) | 1.0 (1) | 0 | 1.4 |
| conventional | `saasbo7` | 8 | 0.765 [0.732, 0.799] | 0.794 [0.768, 0.821] | 0 | 7 | 0.587 | 0.534 (0) | 49 | 0.166 | 1.2 (0.6-1.6) | 1.0 (1) | 33 | 5.1 |
| conventional | `random_filtered` † | 8 | 0.559 [0.390, 0.728] | 0.658 [0.591, 0.726] | 1 | 5 | 0.559 | 0.402 (0) | 33 | 0.109 | 0.3 (0.2-0.3) | 1.0 (1) | 0 | 1.3 |
| conventional | `random_uniform` † | 8 | 0.081 [-0.073, 0.235] | 0.166 [-0.040, 0.372] | 7 | 4 | 0.081 | 0.166 (0) | 12 | 0.186 | 0.2 (0.1-0.2) | 1.0 (1) | 0 | 1.3 |

**Section 7's rule: each model-based arm against the leader (`gpbo7_cal`), paired by lab and seed, 90 % t-interval** (shown worse: the whole interval below 0)

| Arm | Measure | Pooled | Automated lab | Conventional lab |
|---|---|---|---|---|
| `gpbo7` | R | -0.235 [-0.409, -0.061] (16) **shown worse** | -0.206 [-0.459, +0.047] (8) | -0.264 [-0.558, +0.031] (8) |
| `gpbo7` | B | +0.017 [-0.003, +0.037] (16) | -0.001 [-0.016, +0.014] (8) | +0.035 [-0.003, +0.073] (8) |
| `gpbo7_score` | R | -0.060 [-0.212, +0.092] (16) | -0.006 [-0.213, +0.201] (8) | -0.114 [-0.379, +0.151] (8) |
| `gpbo7_score` | B | -0.146 [-0.225, -0.067] (16) **shown worse** | -0.072 [-0.091, -0.053] (8) **shown worse** | -0.220 [-0.379, -0.061] (8) **shown worse** |
| `gpbo7_ei` | R | -0.115 [-0.293, +0.062] (16) | -0.023 [-0.324, +0.279] (8) | -0.208 [-0.449, +0.032] (8) |
| `gpbo7_ei` | B | -0.027 [-0.055, +0.001] (16) | -0.018 [-0.034, -0.003] (8) **shown worse** | -0.036 [-0.095, +0.024] (8) |
| `bofn7` | R | -0.051 [-0.255, +0.154] (16) | -0.007 [-0.306, +0.293] (8) | -0.095 [-0.437, +0.248] (8) |
| `bofn7` | B | -0.004 [-0.019, +0.011] (16) | +0.000 [-0.013, +0.013] (8) | -0.008 [-0.038, +0.023] (8) |
| `saasbo7` | R | – | – | +0.216 [-0.007, +0.440] (8) |
| `saasbo7` | B | – | – | +0.041 [-0.003, +0.085] (8) |

**What the rule sends to the full rerun**

| Lab | Arm | Goes | Why |
|---|---|---|---|
| automated | `gpbo7` | no | rule 3: shown worse than the leader pooled on R |
| automated | `gpbo7_cal` | yes | rule 2: the leader; rule 5: among the automated lab's three |
| automated | `gpbo7_score` | no | rule 3: shown worse than the leader pooled on B |
| automated | `gpbo7_ei` | no | rule 3: shown worse than the leader in this lab on B |
| automated | `bofn7` | yes | rule 3: not shown worse than the leader; rule 5: among the automated lab's three |
| automated | `random_filtered` † | yes | rule 1 |
| automated | `random_uniform` † | yes | rule 1 |
| conventional | `gpbo7` | yes | rule 3: shown worse than the leader pooled on R; rule 4: always stays in the conventional lab |
| conventional | `gpbo7_cal` | yes | rule 2: the leader |
| conventional | `gpbo7_score` | no | rule 3: shown worse than the leader pooled on B |
| conventional | `gpbo7_ei` | yes | rule 3: not shown worse than the leader |
| conventional | `bofn7` | yes | rule 3: not shown worse than the leader |
| conventional | `saasbo7` | yes | rule 3: not shown worse than the leader |
| conventional | `random_filtered` † | yes | rule 1 |
| conventional | `random_uniform` † | yes | rule 1 |

**Seeds (section 7: 80 % power, two-sided 5 %, paired; pooled paired sd among the arms that go, uniform random search aside)**

| Measure | Pooled paired sd | df | Seeds for 0.05 | Seeds for 0.10 | Detectable at 16 seeds | at 20 |
|---|---|---|---|---|---|---|
| R | 0.388 | 126 | 475 | 121 | 0.291 | 0.256 |
| B | 0.085 | 126 | 25 | 8 | 0.064 | 0.056 |

**Mean R by date** (the posterior-mean rule on each date, true utility; confirmations on days 300 and 330 in the automated lab, 270 and 300 in the conventional lab)

| Lab | Arm | day 120 | day 150 | day 180 | day 210 | day 240 | day 270 | day 300 | day 330 | day 365 |
|---|---|---|---|---|---|---|---|---|---|---|
| automated | `gpbo7` | 0.118 | 0.239 | 0.357 | 0.352 | 0.633 | 0.681 | 0.806 | 0.718 | 0.524 |
| automated | `gpbo7_cal` | 0.087 | 0.191 | 0.235 | 0.323 | 0.568 | 0.585 | 0.708 | 0.714 | 0.729 |
| automated | `gpbo7_score` | 0.096 | 0.192 | 0.143 | 0.194 | 0.430 | 0.636 | 0.675 | 0.648 | 0.723 |
| automated | `gpbo7_ei` | 0.048 | 0.226 | 0.347 | 0.440 | 0.494 | 0.380 | 0.595 | 0.575 | 0.707 |
| automated | `bofn7` | 0.108 | 0.242 | 0.435 | 0.542 | 0.574 | 0.677 | 0.805 | 0.703 | 0.723 |
| automated | `random_filtered` † | 0.000 | 0.000 | 0.126 | 0.146 | 0.283 | 0.262 | 0.371 | 0.465 | 0.729 |
| automated | `random_uniform` † | 0.128 | 0.128 | 0.180 | 0.171 | 0.102 | 0.053 | 0.192 | 0.211 | 0.071 |
| conventional | `gpbo7` | 0.153 | 0.225 | 0.147 | 0.191 | 0.128 | 0.439 | 0.575 | 0.376 | 0.285 |
| conventional | `gpbo7_cal` | 0.145 | 0.158 | 0.255 | 0.264 | 0.396 | 0.419 | 0.540 | 0.558 | 0.549 |
| conventional | `gpbo7_score` | 0.000 | 0.049 | 0.282 | 0.232 | 0.281 | 0.141 | 0.331 | 0.389 | 0.435 |
| conventional | `gpbo7_ei` | 0.137 | 0.211 | 0.229 | 0.328 | 0.318 | 0.236 | 0.466 | 0.457 | 0.341 |
| conventional | `bofn7` | 0.121 | 0.230 | 0.373 | 0.352 | 0.495 | 0.587 | 0.550 | 0.471 | 0.455 |
| conventional | `saasbo7` | 0.115 | 0.214 | 0.415 | 0.430 | 0.425 | 0.585 | 0.481 | 0.665 | 0.765 |
| conventional | `random_filtered` † | 0.118 | 0.256 | 0.274 | 0.220 | 0.361 | 0.448 | 0.380 | 0.533 | 0.559 |
| conventional | `random_uniform` † | 0.000 | 0.085 | 0.085 | 0.085 | 0.085 | 0.085 | 0.166 | 0.166 | 0.081 |
