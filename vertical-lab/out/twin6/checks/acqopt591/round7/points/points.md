### LOO-CV and LOGO-CV

| Point | Model | n | LOO RMSE | LOO R² | LOO z-sd | LOO in 95 % | LOGO RMSE (groups) | LOGO z-sd |
|---|---|---|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00020 | ys | 7 | 139 | -0.18 | 1.87 | 0.86 | 139 (7) | 1.87 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_el | 7 | 0.573 | -0.23 | 1.45 | 0.71 | 0.573 (7) | 1.45 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_por | 17 | 0.94 | 0.20 | 1.34 | 0.88 | 0.942 (17) | 1.34 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_crack | 17 | 1.94 | -0.22 | 1.96 | 0.71 | 1.93 (17) | 1.86 |
| conventional_flaime_al_gpbo7_s0_d00010 | log_por | 18 | 1.02 | -0.69 | 1.67 | 0.72 | 0.99 (18) | 1.60 |
| conventional_flaime_al_gpbo7_s0_d00010 | log_crack | 18 | 1.53 | 0.24 | 1.51 | 0.83 | 1.52 (18) | 1.51 |

### Top features (1 / lengthscale, normalised)

| Point | Model | Top three |
|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00020 | ys | Sc 0.12, Cu 0.06, Mg 0.05 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_el | Sc 0.11, Mg 0.05, Er 0.05 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_por | Mn 0.14, superheat_K 0.13, Ce 0.11 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_crack | Cu 0.33, Mg 0.09, Ti 0.07 |
| conventional_flaime_al_gpbo7_s0_d00010 | log_por | P_W 0.18, Ce 0.17, t_um 0.14 |
| conventional_flaime_al_gpbo7_s0_d00010 | log_crack | Cu 0.20, Mg 0.11, Ce 0.07 |

### SAAS against the MAP GP on the rows measured next (held out)

| Point | Model | Train / held out | LPD, GP / SAAS | RMSE, GP / SAAS | SAAS fit (CPU s) | SAAS top two |
|---|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00020 | ys | 7 / 3 | -5.91 / -6.10 | 103 / 113 | 18 | t_um 0.07, Sc 0.06 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_el | 7 / 3 | -5.02 / -2.04 | 1.02 / 0.991 | 6 | t_um 0.06, Sc 0.06 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_por | 17 / 8 | -5.25 / -1.96 | 1.57 / 1.49 | 14 | superheat_K 0.08, Li 0.07 |
| vertical_flaime_al_gpbo7_s0_d00020 | log_crack | 17 / 8 | -1.94 / -1.88 | 1.31 / 1.43 | 7 | Cu 0.08, Zn 0.07 |
| conventional_flaime_al_gpbo7_s0_d00010 | log_por | 18 / 18 | -3.37 / -1.49 | 1.17 / 1.02 | 14 | h_um 0.07, t_um 0.07 |
| conventional_flaime_al_gpbo7_s0_d00010 | log_crack | 18 / 18 | -3.76 / -1.95 | 1.45 / 1.35 | 7 | Mg 0.09, Cu 0.08 |

### The search: gpbo7's GA + polish against pymoo's MixedVariableGA (log acquisition, exact on the grid)

| Point | Seed | gpbo7 (s, settings at a bound) | MixedVariableGA (s, at a bound) | MixedVariableGA + polish |
|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00020 | 0 | -10.259 (5 s, 0.62) | -10.808 (3 s, 0.00) | -10.295 |
| vertical_flaime_al_gpbo7_s0_d00020 | 1 | -10.178 (6 s, 0.38) | -10.716 (2 s, 0.25) | -10.535 |
| vertical_flaime_al_gpbo7_s0_d00020 | 2 | -10.203 (5 s, 0.62) | -10.537 (3 s, 0.25) | -10.365 |
