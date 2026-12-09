# Round 6f's pilot

Seed 0 of the grid's config, shortened (`pilot.py`): every round 6c switch on, round 6f's `uncap` and `think` with them. Hours are the reference machine's (`twin/opt/think6.py`, `REF`). Everything is simulated.

| run | lab | policy | days | threshold h | campaign | GP rows at the end | suggestions charged | hours charged | of which fits / rebuilds / NUTS / acquisitions | the longest (h) | held past the hour | over 0.25 h / 1 h | switched | run's wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bofn3_conv | conventional | bofn3 | 730 | - | flaime_al | 288 | 275 | 0.4429 | 0.0019 / 0.0008 / 0.0 / 0.4403 | 0.0028 | 0 | 0 / 0 | - | 1672.6 |
| bofn3_conv | conventional | bofn3 | 730 | - | onr_cu | 20 | 77 | 0.0011 | 0.0 / 0.0 / 0.0 / 0.0011 | 0.0 | 0 | 0 / 0 | - | 1672.6 |
| gpbo_auto | vertical | gpbo | 365 | - | flaime_al | 183 | 429 | 0.0656 | 0.0025 / 0.0005 / 0.0 / 0.0627 | 0.0004 | 0 | 0 / 0 | - | 944.3 |
| gpbo_auto | vertical | gpbo | 365 | - | onr_cu | 4 | 1 | 0.0001 | 0.0 / 0.0 / 0.0 / 0.0001 | 0.0001 | 0 | 0 / 0 | - | 944.3 |
| saasbo_auto_switch | vertical | saasbo | 365 | 0.0055 | flaime_al | 147 | 397 | 0.2391 | 0.001 / 0.0003 / 0.1946 / 0.0431 | 0.0055 | 0 | 0 / 0 | day 263.75, n = 44 (predicted 0.0055 h, threshold 0.0055 h) | 1734.2 |
| saasbo_auto_switch | vertical | saasbo | 365 | 0.0055 | onr_cu | 4 | 7 | 0.0051 | 0.0 / 0.0 / 0.0051 / 0.0 | 0.0051 | 0 | 0 / 0 | - | 1734.2 |
| saasbo_conv | conventional | saasbo | 730 | 0.5 | flaime_al | 77 | 164 | 0.2369 | 0.0 / 0.0 / 0.2361 / 0.0008 | 0.0064 | 0 | 0 / 0 | - | 2591.2 |
| saasbo_conv | conventional | saasbo | 730 | 0.5 | onr_cu | 0 | 0 | 0.0 | 0.0 / 0.0 / 0.0 / 0.0 | 0.0 | 0 | 0 / 0 | - | 2591.2 |
