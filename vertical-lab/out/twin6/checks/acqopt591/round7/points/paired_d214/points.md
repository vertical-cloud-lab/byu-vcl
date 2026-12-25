### LOO-CV and LOGO-CV

| Point | Model | n | LOO RMSE | LOO R² | LOO z-sd | LOO in 95 % | LOGO RMSE (groups) | LOGO z-sd |
|---|---|---|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00036 | ys | 13 | 84.4 | 0.32 | 1.41 | 0.85 | 84.4 (13) | 1.41 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_el | 13 | 0.502 | 0.14 | 1.57 | 0.77 | 0.501 (13) | 1.56 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_por | 31 | 1.51 | -0.16 | 1.86 | 0.81 | 1.51 (31) | 1.84 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_crack | 31 | 1.72 | 0.06 | 2.24 | 0.74 | 1.73 (31) | 2.23 |

### Top features (1 / lengthscale, normalised)

| Point | Model | Top three |
|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00036 | ys | Sc 0.13, Sn 0.07, Ce 0.07 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_el | Sc 0.12, Ce 0.08, h_um 0.07 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_por | h_um 0.24, Sn 0.09, Li 0.08 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_crack | Cu 0.21, Mg 0.16, Li 0.09 |

### SAAS against the MAP GP on the rows measured next (held out)

| Point | Model | Train / held out | LPD, GP / SAAS | RMSE, GP / SAAS | SAAS fit (CPU s) | SAAS top two |
|---|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00036 | ys | 13 / 38 | -5.60 / -5.73 | 76.4 / 83 | 19 | Sc 0.08, Sn 0.07 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_el | 13 / 38 | -1.43 / -0.80 | 0.563 / 0.523 | 6 | Mn 0.07, h_um 0.06 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_por | 31 / 58 | -3.95 / -2.04 | 2.11 / 1.69 | 17 | Ni 0.08, pour_mbar 0.07 |
| vertical_flaime_al_gpbo7_s0_d00036 | log_crack | 31 / 58 | -3.20 / -1.63 | 1.58 / 1.19 | 10 | Cu 0.07, Zr 0.06 |

### The search: gpbo7's GA + polish against pymoo's MixedVariableGA (log acquisition, exact on the grid)

| Point | Seed | gpbo7 (s, settings at a bound) | MixedVariableGA (s, at a bound) | MixedVariableGA + polish |
|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00036 | 0 | -10.749 (3 s, 0.25) | -11.035 (2 s, 0.00) | -10.758 |
| vertical_flaime_al_gpbo7_s0_d00036 | 1 | -10.683 (3 s, 0.38) | -11.581 (2 s, 0.12) | -11.213 |
| vertical_flaime_al_gpbo7_s0_d00036 | 2 | -10.704 (3 s, 0.25) | -11.174 (2 s, 0.00) | -10.883 |

### saasbo7's search at the same points (one seed; the same acquisition and GA as gpbo7's)

| Point | Rows (per quantity) | SAAS fits, all quantities (CPU s) | Search (wall s) | gpbo7's search (wall s) | Acquisition evaluations, SAAS / gpbo7 |
|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00036 | ys 13, log_el 13, log_por 31, log_crack 31 | 34 | 14 | 3 | 1612 / 1568 |
