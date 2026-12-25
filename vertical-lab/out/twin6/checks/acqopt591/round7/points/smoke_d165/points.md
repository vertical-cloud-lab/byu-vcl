### LOO-CV and LOGO-CV

| Point | Model | n | LOO RMSE | LOO R² | LOO z-sd | LOO in 95 % | LOGO RMSE (groups) | LOGO z-sd |
|---|---|---|---|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00010 | ys | 5 | 172 | -0.37 | 1.66 | 0.80 | 172 (5) | 1.66 |
| vertical_flaime_al_gpbo7_s0_d00010 | log_el | 5 | 0.708 | -0.52 | 1.59 | 0.60 | 0.708 (5) | 1.59 |
| vertical_flaime_al_gpbo7_s0_d00010 | log_por | 15 | 1.02 | 0.14 | 1.45 | 0.87 | 1.02 (15) | 1.45 |
| vertical_flaime_al_gpbo7_s0_d00010 | log_crack | 15 | 2.17 | -0.61 | 2.01 | 0.80 | 2.17 (15) | 2.02 |

### Top features (1 / lengthscale, normalised)

| Point | Model | Top three |
|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00010 | ys | Sc 0.10, Cu 0.05, Mg 0.05 |
| vertical_flaime_al_gpbo7_s0_d00010 | log_el | Sc 0.07, Fe 0.05, Cu 0.05 |
| vertical_flaime_al_gpbo7_s0_d00010 | log_por | Mn 0.13, Ce 0.11, superheat_K 0.10 |
| vertical_flaime_al_gpbo7_s0_d00010 | log_crack | Cu 0.30, Mg 0.07, T0_C 0.06 |

### The search: gpbo7's GA + polish against pymoo's MixedVariableGA (log acquisition, exact on the grid)

| Point | Seed | gpbo7 (s, settings at a bound) | MixedVariableGA (s, at a bound) | MixedVariableGA + polish |
|---|---|---|---|---|
| vertical_flaime_al_gpbo7_s0_d00010 | 0 | -10.629 (5 s, 0.12) | -10.899 (2 s, 0.00) | -10.793 |
| vertical_flaime_al_gpbo7_s0_d00010 | 1 | -10.622 (3 s, 0.00) | -10.938 (2 s, 0.00) | -10.760 |
| vertical_flaime_al_gpbo7_s0_d00010 | 2 | -10.632 (4 s, 0.12) | -10.935 (3 s, 0.12) | -10.759 |
