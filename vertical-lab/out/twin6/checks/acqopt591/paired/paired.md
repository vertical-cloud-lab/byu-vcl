# Issue 591: short paired campaigns, old search against new, random search alongside (a check, one seed an arm)

Each cell is old → new · random. Everything is simulated.

| Arm | Planners | Campaign | Day | Best new alloy | New alloys tested | First new alloy above 0 (day) | Share of new alloys above 0 | Thinking charged, h | Run wall s |
|---|---|---|---|---|---|---|---|---|---|
| conventional s0 | `gpbo` / `gpbo_ga` / `random_uniform` | flaime_al | 730 | 0.582 → 0.582 · 0.738 | 22 → 22 · 28 | 123.4 → 123.4 · 249.4 | 0.091 → 0.091 · 0.036 | 0.02 → 0.02 · 0.00 | 5575 → 3822 · 5083 |
| conventional s0 | `gpbo` / `gpbo_ga` / `random_uniform` | onr_cu | 730 | 0.434 → 0.434 · 0.631 | 3 → 3 · 3 | 482.3 → 482.3 · 527.0 | 0.333 → 0.333 · 0.333 | 0.00 → 0.00 · 0.00 | 5575 → 3822 · 5083 |
| vertical s0 | `gpbo` / `gpbo_ga (old incumbent)` / `random_uniform` | flaime_al | 365 | 0.783 → 0.000 · 0.520 | 174 → 73 · 49 | 178.4 → None · 156.7 | 0.109 → 0.0 · 0.061 | 0.06 → 0.36 · 0.00 | 3624 → 6453 · 3300 |
| vertical s0 | `gpbo` / `gpbo_ga (old incumbent)` / `random_uniform` | onr_cu | 365 | 0.000 → 0.000 · 0.000 | 6 → 4 · 8 | None → None · None | 0.0 → 0.0 · 0.0 | 0.00 → 0.00 · 0.00 | 3624 → 6453 · 3300 |
| conventional s0 | `bofn3` / `bofn3_ga` / `random_uniform` | flaime_al | 365 | 0.766 → 0.825 · 0.738 | 29 → 45 · 11 | 95.5 → 99.7 · 249.4 | 0.793 → 0.889 · 0.091 | 1.03 → 0.63 · 0.00 | 8975 → 4722 · 3226 |
| conventional s0 | `bofn3` / `bofn3_ga` / `random_uniform` | onr_cu | 365 | 0.662 → 0.397 · 0.000 | 2 → 2 · 2 | 219.9 → 224.8 · None | 1.0 → 0.5 · 0.0 | 0.00 → 0.00 · 0.00 | 8975 → 4722 · 3226 |

The new planners' counters (decisions, picks, polished picks, failed designs, designs in flight, GA runs and finalists, settings polished):

- conventional s0 `gpbo_ga`, flaime_al: {"old_start": 3599}
- conventional s0 `gpbo_ga`, onr_cu: {"old_start": 3479}
- vertical s0 `gpbo_ga (old incumbent)`, flaime_al: {"decisions": 648, "picks": 1944, "polished": 1884, "ga_only": 60, "evals": 9334951, "failed": 379, "inflight": 3, "stale_private": 379, "old_start": 622}
- vertical s0 `gpbo_ga (old incumbent)`, onr_cu: {"decisions": 8, "picks": 24, "polished": 20, "ga_only": 4, "evals": 111558, "failed": 9, "inflight": 18, "stale_private": 9, "old_start": 3541}
- conventional s0 `bofn3_ga`, flaime_al: {"calls": 1964, "recompute": 150, "new_recompute": 246, "new_calls": 246, "new_offered": 1052, "new_low_ei": 104, "prescreened": 246, "ga_runs": 39, "ga_skipped": 4, "ga_finalists": 624, "ga_evals": 61883, "ga_finalists_kept": 14740, "set_tried": 279, "set_polished": 180, "atom_tried": 1024, "atom_rows_lot_settings": 95}
- conventional s0 `bofn3_ga`, onr_cu: {"calls": 1864, "recompute": 58, "new_recompute": 58, "new_calls": 58, "new_offered": 396, "prescreened": 58, "ga_runs": 16, "ga_skipped": 6, "ga_finalists": 256, "ga_evals": 19575, "ga_finalists_kept": 4800, "set_tried": 540, "set_polished": 539, "atom_tried": 5, "atom_polished": 5, "atom_rows_lot_settings": 8}

Rows: the twin/ tree each run started from, the commit at its end, and `twin_dirty` (true when twin/ changed while the run went, which commits during this session did; each run imports its code at the start):

- `row_gpbo_conv_s0_d730.pkl.xz`: tree b268b74 at the start, commit 53c6bc9 at the end, dirty True
- `row_gpbo_ga_conv_s0_d730.pkl.xz`: tree 2663b90 at the start, commit 5cff8ea at the end, dirty False
- `row_random_uniform_conv_s0_d730.pkl.xz`: tree 65c595a at the start, commit 5cff8ea at the end, dirty True
- `row_gpbo_vert_s0_d365.pkl.xz`: tree 47b9274 at the start, commit 53c6bc9 at the end, dirty True
- `row_gpbo_ga_oldincumbent_vert_s0_d365.pkl.xz`: tree 65c595a at the start, commit 5cff8ea at the end, dirty True
- `row_random_uniform_vert_s0_d365.pkl.xz`: tree 65c595a at the start, commit 5cff8ea at the end, dirty True
- `row_bofn3_conv_s0_d730.pkl.xz`: tree e87b1ee at the start, commit 5cff8ea at the end, dirty True
- `row_bofn3_ga_conv_s0_d365.pkl.xz`: tree 93f0d9b at the start, commit 5cff8ea at the end, dirty True
- `row_random_uniform_conv_r6g_s0_d365.pkl.xz`: tree 65c595a at the start, commit 5cff8ea at the end, dirty True
