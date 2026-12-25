### LOO-CV and LOGO-CV

| Point | Model | n | LOO RMSE | LOO R² | LOO z-sd | LOO in 95 % | LOGO RMSE (groups) | LOGO z-sd |
|---|---|---|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00108 | ys | 88 | 45.7 | 0.65 | 1.30 | 0.85 | 36.4 (88) | 1.25 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_el | 88 | 0.401 | 0.40 | 1.41 | 0.89 | 0.404 (88) | 1.52 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_por | 148 | 1.08 | 0.47 | 1.29 | 0.89 | 0.92 (148) | 1.25 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_crack | 148 | 1.15 | 0.30 | 1.12 | 0.94 | 1.16 (148) | 1.15 |

### Top features (1 / lengthscale, normalised)

| Point | Model | Top three |
|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00108 | ys | Mn 0.30, Sc 0.11, Cu 0.11 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_el | Mn 0.52, Cu 0.09, Er 0.05 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_por | t_um 0.15, P_W 0.12, h_um 0.10 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_crack | Mg 0.13, Cu 0.13, Zr 0.10 |

### SAAS against the MAP GP on the rows measured next (held out)

| Point | Model | Train / held out | LPD, GP / SAAS | RMSE, GP / SAAS | SAAS fit (CPU s) | SAAS top two |
|---|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00108 | ys | 88 / 92 | -5.15 / -5.04 | 45.5 / 36.4 | 31 | Cu 0.15, Mn 0.11 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_el | 88 / 92 | -0.76 / -0.55 | 0.523 / 0.437 | 17 | Mn 0.51, Cu 0.07 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_por | 148 / 78 | -1.60 / -1.43 | 1.02 / 0.993 | 48 | h_um 0.15, P_W 0.11 |
| vertical_flaime_al_gpbo7_s0_d00108 | log_crack | 148 / 78 | -1.56 / -1.59 | 1.15 / 1.21 | 42 | Zr 0.15, Cu 0.11 |

### The search: gpbo7's GA + polish against pymoo's MixedVariableGA (log acquisition, exact on the grid)

| Point | Seed | gpbo7 (s, settings at a bound) | MixedVariableGA (s, at a bound) | MixedVariableGA + polish |
|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00108 | 0 | -12.152 (6 s, 0.50) | -12.238 (3 s, 0.38) | -11.245 |
| vertical_flaime_al_gpbo7_s0_d00108 | 1 | -13.345 (6 s, 0.38) | -12.585 (3 s, 0.12) | -12.087 |
| vertical_flaime_al_gpbo7_s0_d00108 | 2 | -13.539 (5 s, 0.12) | -12.952 (3 s, 0.12) | -12.463 |

### saasbo7's search at the same points (one seed; the same acquisition and GA as gpbo7's)

| Point | Rows (per quantity) | SAAS fits, all quantities (CPU s) | Search (wall s) | gpbo7's search (wall s) | Acquisition evaluations, SAAS / gpbo7 |
|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00108 | ys 88, log_el 88, log_por 148, log_crack 148 | 118 | 94 | 6 | 1535 / 1601 |
