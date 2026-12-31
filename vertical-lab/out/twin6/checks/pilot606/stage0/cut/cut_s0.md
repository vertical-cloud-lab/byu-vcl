# Stage 0: fast606's cuts against BoTorch's own path, whole runs (2026-12-31)

Each pair is one (lab, planner, seed) run twice on this session's runner (AMD EPYC 7763, `TWIN_PIN=portable`, one
thread), once without the cuts and once with them (`fast=1`), compared decision by decision by
[`cut_s0.py`](cut_s0.py) (`cmp_*.json`): the picks (each design's unit coordinates) bit for bit, and the finished
rows' campaigns. Once two runs pick a different design they are different runs, so only the decisions up to the first
difference compare like with like. The runs without the cuts are stage 0's smoke runs ([`../smoke/`](../smoke/)).
Decision times are wall seconds on a runner loaded 2-3 times over, so they compare only within a pair. Everything is
simulated.

| Pair | Decisions | Same picks, bit for bit | Row's campaigns | Decision wall s, without / with the cuts | Valid? |
|---|---|---|---|---|---|
| conventional `gpbo7_cal` seed 0, to day 130 | 8 | 8 of 8 | identical | 530 / 252 | yes |
| automated `gpbo7` seed 0, to day 160 | 10 | 10 of 10 | identical | 142 / 181 | yes |
| conventional `gpbo7` seed 0, to day 130 | 7 | 0 (the first differs) | aluminum differs | 107 / 142 | **no**: the run with the cuts started after the review's fix to the scatter draws (2026-12-31 02:27 UTC, `noisefix606.BuildScatter`), so it ran other code; the difference is that fix's, not the cuts' |
| conventional `saasbo7` seed 0, to day 130 (first try) | 9 / 8 | 0 (the first differs) | both differ | 602 / 250 | **no**, for the same reason |
| conventional `saasbo7` seed 0, to day 130, rerun without the cuts on the same code | 8 | 8 of 8 | identical | 434 / 250 | yes (`cmp_conventional_saasbo7_s0.json`, `runs/conventional_saasbo7_s0_nf` and `_cf`) |

So the three valid pairs kept every pick: 26 of 26 decisions. They are short runs, though: every decision in them
had a baseline of 3 rows and few training rows, and no run found a new alloy (`best_new` 0), so they test the
cut's plumbing more than its round-off on large data (review 2). Changes of this size can flip a pick in this code:
the pinned and unpinned runs of conventional `gpbo7` parted at their fourth decision (`../pin/`), and the pilot's
two attempts at day 359 disagreed once. Whole-run CPU is not always lower with the cuts: automated `gpbo7` to day
160 used 746.8 CPU s with them and 680.7 without (on a loaded runner; why, not measured). The planners' code changed after these runs (review 2's fixes, 2026-12-31 after 03:15 UTC: the
nine-cube pass in `observed`, SAASBO's NUTS seeds); the cuts themselves did not.

The decisions' picks are also the same, bit for bit, on the pilot's saved states at day 359 (15 of 15, slow606.md)
and in the pilot's own run carried on from day 358 (stage0/finish/). Over a full year in the automated lab, where the
cuts matter, the comparison is stage 0's `cutcheck` group (`vertical_gpbo7_s0` and `vertical_gpbo7_cal_s0_d240`,
with `_cf` and without `_nf`, each pair in one hosted job).
