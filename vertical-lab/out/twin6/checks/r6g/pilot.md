# Round 6g's pilot

Seed 0 of the grid's config, shortened (`pilot.py`): every round 6c switch on, round 6f's `uncap` and `think` and round 6g's `bound` with them, the bound's threshold lowered so that the switches come within the run. Hours are the reference machine's (`twin/opt/think6.py`, `REF`). Everything is simulated.

| run | policy | threshold h | campaign | switched (node: day, n, predicted h, rows kept; fits / rebuilds on the subset since) | GP rows at the end, all (kept) | suggestions charged | hours charged | of which fits / rebuilds / acquisitions | the longest (h) | held past the hour | results (new alloys) | best new | run's wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bofn3_auto_b | bofn3 | 0.002 | flaime_al | print[0]: day 235.167, n = 162, 0.0021 h, 154 kept; 7 / 133; print[1]: day 235.167, n = 162, 0.0021 h, 154 kept; 7 / 133; atomize[0]: day 288.708, n = 181, 0.002 h, 180 kept; 3 / 277 | print[0]: 1,413 (154) | 907 | 1.4801 | 0.0031 / 0.0058 / 1.4712 | 0.0019 | 0 | 96 (96) | 0.7965111210720941 | 864.5 |
| bofn3_auto_b | bofn3 | 0.002 | onr_cu | ded[0]: day 339.792, n = 240, 0.0021 h, 236 kept; 3 / 123; ded[1]: day 339.792, n = 240, 0.0021 h, 236 kept; 3 / 123; ded[2]: day 339.792, n = 240, 0.0021 h, 236 kept; 3 / 123 | ded[0]: 740 (236) | 344 | 0.0805 | 0.0063 / 0.0046 / 0.0696 | 0.0017 | 0 | 4 (4) | 0.693567223488657 | 864.5 |
| bofn3_conv_b | bofn3 | 0.002 | flaime_al | print[0]: day 546.542, n = 162, 0.0021 h, 154 kept; 2 / 9; print[1]: day 546.542, n = 162, 0.0021 h, 154 kept; 2 / 9 | print[0]: 270 (154) | 270 | 0.4309 | 0.0008 / 0.0008 / 0.4293 | 0.0019 | 0 | 16 (16) | 0.7953340376095129 | 886.5 |
| bofn3_conv_b | bofn3 | 0.002 | onr_cu | - | imm_cond[0]: 20 (20) | 75 | 0.0011 | 0.0 / 0.0 / 0.001 | 0.0 | 0 | 5 (5) | 0.6908256455711933 | 886.5 |
| gpbo_auto_b | gpbo | 0.00018 | flaime_al | utility: day 276.208, n = 99, 0.0002 h, 98 kept; 1 / 59 | utility[0]: 163 (98) | 407 | 0.0601 | 0.0002 / 0.0005 / 0.0593 | 0.0002 | 0 | 163 (163) | 0.6864842732656004 | 408.9 |
| gpbo_auto_b | gpbo | 0.00018 | onr_cu | - | utility[0]: 7 (7) | 6 | 0.0009 | 0.0 / 0.0 / 0.0009 | 0.0001 | 0 | 7 (5) | 0.0 | 408.9 |

Each switch against the law (`think6.bound_rows`, `suggest_s`): 9 switches, every one kept the law's rows, came past them and predicted the law's hours.
