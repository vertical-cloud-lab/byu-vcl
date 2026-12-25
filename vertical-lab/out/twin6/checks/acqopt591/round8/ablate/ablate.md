# Where gpbo7's gain comes from: one part off at a time (issue 591, round 8, item 5)

Frozen decision points of the paired gpbo7 run (automated lab, seed 0, aluminum), rebuilt from its trace (`../search/frozen.py`), the models fitted as there, the cost held at $1000. Each variant (`ablate.py`) is searched by gpbo7's present GA (64 x 50, no polish) at 8 seeds, one thread, at nice 15 beside the paired runs (wall seconds are inflated; CPU seconds are the fairer measure). The pick is made exact on the lab's 0.001 wt% grid. *True utility*: the twin's truth for seed 0 at the pick's own settings (`oracle.true_utility`, a lot atomized at the true liquidus), mean of 8 noise draws; *feasible*: above 0. *Made*: the share of 32 lots of the pick that the truth's own atomizer makes into the 30 g a print needs, the lab's way (`made_truth`: the melt at the believed liquidus raised by the cold melts the lab had read by that day, the paired run's redo rules), and in brackets at the true liquidus. *True utility x made*: the two multiplied, pick by pick. *Log acq., full*: the pick's value under gpbo7's own acquisition, the yardstick for every variant. *Paired*: the pick's true utility less gpbo7's at the same search seed. `twin/` at commit 574708d, torch 2.15.0+cpu, BoTorch 0.18.1. Everything is simulated.

| Point | Rows: strength, porosity | Designs tested | Lots (failed) | In flight (kept) | Best measured utility | Cold reads by then | Score GP rows: tested, zeros, left out |
|---|---|---|---|---|---|---|---|
| day 214.292 | 13, 31 | 13 | 65 (24) | 14 (12) | 0.7285 | 17 | 13, 18, 0 |
| day 270.458 | 88, 148 | 88 | 178 (25) | 30 (23) | 0.8674 | 20 | 88, 50, 10 |
| day 330 | 283, 337 | 283 | 368 (29) | 8 (8) | 0.8711 | 22 | 283, 53, 1 |

## Every point pooled (days 214.292, 270.458, 330)

| Variant | Picks | True utility mean | Feasible in truth | Made in truth, lab (true liquidus) | True utility x made | Paired with gpbo7: mean change, better / worse | CPU s / search |
|---|---|---|---|---|---|---|---|
| gpbo7 as it is | 24 | 0.138 | 5/24 | 0.99 (0.99) | 0.137 | – | 4.8 |
| (a) no P(made) | 24 | 0.180 | 6/24 | 0.49 (0.45) | 0.177 | +0.042, 5 / 2 | 5.0 |
| (b) no density or crack constraints | 24 | 0.254 | 8/24 | 1.00 (0.99) | 0.254 | +0.116, 8 / 5 | 5.2 |
| (c) one GP of the score | 24 | 0.517 | 18/24 | 1.00 (0.99) | 0.517 | +0.379, 18 / 1 | 1.5 |
| (c') one GP of the score, tested builds only | 24 | 0.312 | 11/24 | 0.98 (1.00) | 0.306 | +0.173, 8 / 3 | 1.6 |
| (d) qLogEI at the best observed utility | 24 | 0.360 | 12/24 | 1.00 (1.00) | 0.360 | +0.221, 11 / 3 | 2.7 |

## Day 214.292

| Variant | True utility mean (min, max) | Feasible in truth | Made in truth: share, lab (true liquidus) | First run's failure chance | True utility x made | Log acq., full: mean (min, max) | log P(made), full model | s / search (CPU s) | Paired with gpbo7: mean change, better / worse |
|---|---|---|---|---|---|---|---|---|---|
| gpbo7 as it is | 0.000 (0.000, 0.000) | 0/8 | 0.98 (1.00) | 0.18 | 0.000 | -10.69 (-10.73, -10.67) | -0.10 | 6.2 (1.2) | – |
| (a) no P(made) | 0.000 (0.000, 0.000) | 0/8 | 0.00 (0.00) | 0.18 | 0.000 | -12.45 (-12.50, -12.35) | -2.07 | 5.9 (1.1) | +0.000, 0 / 0 |
| (b) no density or crack constraints | 0.664 (0.000, 0.767) | 7/8 | 1.00 (1.00) | 0.06 | 0.664 | -14.53 (-15.70, -11.85) | -0.10 | 7.2 (1.2) | +0.664, 7 / 0 |
| (c) one GP of the score | 0.645 (0.641, 0.650) | 8/8 | 1.00 (1.00) | 0.06 | 0.645 | -14.46 (-15.12, -12.94) | -0.09 | 4.4 (0.7) | +0.645, 8 / 0 |
| (c') one GP of the score, tested builds only | 0.082 (0.000, 0.656) | 1/8 | 1.00 (1.00) | 0.06 | 0.082 | -15.04 (-15.54, -14.60) | -0.11 | 4.4 (0.7) | +0.082, 1 / 0 |
| (d) qLogEI at the best observed utility | 0.171 (0.000, 0.688) | 2/8 | 1.00 (1.00) | 0.06 | 0.171 | -10.87 (-10.93, -10.81) | -0.08 | 12.3 (1.9) | +0.171, 2 / 0 |

Per seed, true utility / made share (lab) / log acquisition under the full model:

| Variant | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | seed 5 | seed 6 | seed 7 |
|---|---|---|---|---|---|---|---|---|
| full | 0.00 / 1.00 / -10.7 | 0.00 / 1.00 / -10.7 | 0.00 / 0.94 / -10.7 | 0.00 / 1.00 / -10.7 | 0.00 / 1.00 / -10.7 | 0.00 / 0.94 / -10.7 | 0.00 / 1.00 / -10.7 | 0.00 / 0.94 / -10.7 |
| no_made | 0.00 / 0.00 / -12.5 | 0.00 / 0.00 / -12.5 | 0.00 / 0.00 / -12.5 | 0.00 / 0.00 / -12.3 | 0.00 / 0.00 / -12.4 | 0.00 / 0.00 / -12.4 | 0.00 / 0.00 / -12.5 | 0.00 / 0.00 / -12.5 |
| no_density | 0.77 / 1.00 / -15.4 | 0.76 / 1.00 / -15.7 | 0.76 / 1.00 / -15.4 | 0.00 / 1.00 / -11.8 | 0.76 / 1.00 / -15.7 | 0.77 / 1.00 / -14.0 | 0.76 / 1.00 / -13.9 | 0.72 / 1.00 / -14.3 |
| score_gp | 0.65 / 1.00 / -12.9 | 0.64 / 1.00 / -14.7 | 0.64 / 1.00 / -14.5 | 0.65 / 1.00 / -14.1 | 0.64 / 1.00 / -14.8 | 0.65 / 1.00 / -14.6 | 0.65 / 1.00 / -15.1 | 0.65 / 1.00 / -15.1 |
| score_gp_tested | 0.00 / 1.00 / -14.8 | 0.66 / 1.00 / -15.1 | 0.00 / 1.00 / -15.5 | 0.00 / 1.00 / -14.8 | 0.00 / 1.00 / -14.6 | 0.00 / 1.00 / -15.2 | 0.00 / 1.00 / -15.1 | 0.00 / 1.00 / -15.1 |
| best_f | 0.00 / 1.00 / -10.9 | 0.69 / 1.00 / -10.8 | 0.00 / 1.00 / -10.8 | 0.00 / 1.00 / -10.8 | 0.68 / 1.00 / -10.9 | 0.00 / 1.00 / -10.8 | 0.00 / 1.00 / -10.9 | 0.00 / 1.00 / -10.9 |

## Day 270.458

| Variant | True utility mean (min, max) | Feasible in truth | Made in truth: share, lab (true liquidus) | First run's failure chance | True utility x made | Log acq., full: mean (min, max) | log P(made), full model | s / search (CPU s) | Paired with gpbo7: mean change, better / worse |
|---|---|---|---|---|---|---|---|---|---|
| gpbo7 as it is | 0.415 (0.000, 0.760) | 5/8 | 1.00 (1.00) | 0.06 | 0.412 | -11.90 (-12.76, -10.81) | -0.03 | 15.5 (2.8) | – |
| (a) no P(made) | 0.541 (0.000, 0.770) | 6/8 | 0.94 (0.98) | 0.13 | 0.532 | -12.30 (-14.16, -11.35) | -0.34 | 18.9 (2.8) | +0.126, 5 / 2 |
| (b) no density or crack constraints | 0.000 (0.000, 0.000) | 0/8 | 1.00 (1.00) | 0.06 | 0.000 | -25.78 (-28.02, -15.49) | -0.01 | 18.5 (2.9) | -0.415, 0 / 5 |
| (c) one GP of the score | 0.611 (0.000, 0.714) | 7/8 | 1.00 (1.00) | 0.06 | 0.611 | -26.37 (-50.38, -12.98) | -0.01 | 6.4 (1.0) | +0.196, 7 / 1 |
| (c') one GP of the score, tested builds only | 0.657 (0.648, 0.683) | 8/8 | 1.00 (1.00) | 0.06 | 0.657 | -12.91 (-13.03, -12.73) | -0.03 | 5.9 (1.0) | +0.243, 5 / 3 |
| (d) qLogEI at the best observed utility | 0.268 (0.000, 0.738) | 3/8 | 1.00 (1.00) | 0.06 | 0.268 | -13.42 (-13.77, -12.75) | -0.01 | 20.8 (3.4) | -0.147, 2 / 3 |

Per seed, true utility / made share (lab) / log acquisition under the full model:

| Variant | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | seed 5 | seed 6 | seed 7 |
|---|---|---|---|---|---|---|---|---|
| full | 0.00 / 1.00 / -11.6 | 0.69 / 1.00 / -12.3 | 0.00 / 1.00 / -12.1 | 0.67 / 0.97 / -12.8 | 0.00 / 1.00 / -12.1 | 0.76 / 1.00 / -10.8 | 0.64 / 1.00 / -11.6 | 0.55 / 1.00 / -11.9 |
| no_made | 0.76 / 1.00 / -11.3 | 0.75 / 0.94 / -11.7 | 0.70 / 1.00 / -12.2 | 0.63 / 1.00 / -12.5 | 0.00 / 1.00 / -12.4 | 0.00 / 0.62 / -14.2 | 0.77 / 0.97 / -11.7 | 0.71 / 1.00 / -12.3 |
| no_density | 0.00 / 1.00 / -15.5 | 0.00 / 1.00 / -26.0 | 0.00 / 1.00 / -27.2 | 0.00 / 1.00 / -28.0 | 0.00 / 1.00 / -27.2 | 0.00 / 1.00 / -27.3 | 0.00 / 1.00 / -27.7 | 0.00 / 1.00 / -27.4 |
| score_gp | 0.68 / 1.00 / -13.4 | 0.71 / 1.00 / -47.0 | 0.71 / 1.00 / -46.5 | 0.69 / 1.00 / -13.5 | 0.70 / 1.00 / -13.9 | 0.00 / 1.00 / -50.4 | 0.69 / 1.00 / -13.0 | 0.71 / 1.00 / -13.2 |
| score_gp_tested | 0.68 / 1.00 / -13.0 | 0.67 / 1.00 / -12.9 | 0.66 / 1.00 / -13.0 | 0.65 / 1.00 / -12.9 | 0.65 / 1.00 / -12.9 | 0.65 / 1.00 / -12.7 | 0.66 / 1.00 / -12.9 | 0.65 / 1.00 / -12.9 |
| best_f | 0.00 / 1.00 / -13.5 | 0.70 / 1.00 / -13.2 | 0.00 / 1.00 / -13.6 | 0.00 / 1.00 / -13.6 | 0.00 / 1.00 / -13.7 | 0.74 / 1.00 / -12.8 | 0.70 / 1.00 / -13.8 | 0.00 / 1.00 / -13.3 |

## Day 330

| Variant | True utility mean (min, max) | Feasible in truth | Made in truth: share, lab (true liquidus) | First run's failure chance | True utility x made | Log acq., full: mean (min, max) | log P(made), full model | s / search (CPU s) | Paired with gpbo7: mean change, better / worse |
|---|---|---|---|---|---|---|---|---|---|
| gpbo7 as it is | 0.000 (0.000, 0.000) | 0/8 | 1.00 (0.96) | 0.06 | 0.000 | -13.77 (-13.95, -13.58) | -0.04 | 64.4 (10.4) | – |
| (a) no P(made) | 0.000 (0.000, 0.000) | 0/8 | 0.54 (0.37) | 0.07 | 0.000 | -15.17 (-15.95, -13.84) | -1.48 | 67.2 (11.1) | +0.000, 0 / 0 |
| (b) no density or crack constraints | 0.099 (0.000, 0.795) | 1/8 | 1.00 (0.98) | 0.06 | 0.099 | -29.83 (-45.01, -14.66) | -0.04 | 71.4 (11.5) | +0.099, 1 / 0 |
| (c) one GP of the score | 0.295 (0.000, 0.791) | 3/8 | 1.00 (0.98) | 0.06 | 0.295 | -48.20 (-48.56, -47.70) | -0.04 | 18.2 (3.0) | +0.295, 3 / 0 |
| (c') one GP of the score, tested builds only | 0.195 (0.000, 0.784) | 2/8 | 0.94 (1.00) | 0.39 | 0.180 | -47.76 (-48.02, -46.95) | -0.03 | 18.6 (2.9) | +0.195, 2 / 0 |
| (d) qLogEI at the best observed utility | 0.641 (0.000, 0.745) | 7/8 | 1.00 (1.00) | 0.06 | 0.641 | -44.63 (-48.21, -27.88) | -0.02 | 16.0 (2.7) | +0.641, 7 / 0 |

Per seed, true utility / made share (lab) / log acquisition under the full model:

| Variant | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | seed 5 | seed 6 | seed 7 |
|---|---|---|---|---|---|---|---|---|
| full | 0.00 / 1.00 / -13.9 | 0.00 / 1.00 / -13.8 | 0.00 / 1.00 / -13.9 | 0.00 / 1.00 / -13.6 | 0.00 / 1.00 / -13.7 | 0.00 / 1.00 / -13.8 | 0.00 / 1.00 / -13.8 | 0.00 / 1.00 / -13.8 |
| no_made | 0.00 / 1.00 / -13.8 | 0.00 / 0.59 / -15.4 | 0.00 / 0.03 / -15.8 | 0.00 / 0.97 / -14.6 | 0.00 / 0.00 / -15.9 | 0.00 / 0.00 / -15.9 | 0.00 / 0.75 / -15.1 | 0.00 / 0.94 / -14.7 |
| no_density | 0.00 / 1.00 / -15.7 | 0.00 / 1.00 / -14.7 | 0.00 / 1.00 / -45.0 | 0.00 / 1.00 / -39.8 | 0.00 / 1.00 / -31.0 | 0.00 / 1.00 / -32.6 | 0.00 / 1.00 / -43.1 | 0.80 / 1.00 / -16.8 |
| score_gp | 0.78 / 1.00 / -48.2 | 0.00 / 1.00 / -47.7 | 0.00 / 1.00 / -48.1 | 0.79 / 1.00 / -48.2 | 0.00 / 1.00 / -48.6 | 0.00 / 1.00 / -48.2 | 0.00 / 1.00 / -48.4 | 0.79 / 1.00 / -48.2 |
| score_gp_tested | 0.00 / 0.97 / -47.8 | 0.78 / 0.91 / -47.8 | 0.00 / 0.94 / -48.0 | 0.78 / 0.94 / -47.0 | 0.00 / 0.94 / -47.9 | 0.00 / 0.94 / -47.9 | 0.00 / 0.94 / -47.9 | 0.00 / 0.94 / -47.9 |
| best_f | 0.71 / 1.00 / -48.2 | 0.72 / 1.00 / -47.1 | 0.72 / 1.00 / -46.3 | 0.73 / 1.00 / -46.9 | 0.74 / 1.00 / -27.9 | 0.00 / 1.00 / -47.3 | 0.74 / 1.00 / -45.1 | 0.74 / 1.00 / -48.1 |

<!-- notes: hand-written below this line; kept when the report is written again -->

## What each part is worth

**How to read this.** Three frozen decision points of one run (the paired gpbo7 run, automated lab, seed 0), one
acquisition seed (QMC seed 0, 128 samples) and 8 search seeds. A variant's 8 searches land on 1 to 7 element sets
(about 4 typically), so a cell is worth fewer than 8 independent picks. The true utility of the next pick is also not
what expected improvement maximizes: it trades the pick's own value for what the pick teaches. A variant that picks
safer designs can beat gpbo7 on this measure and still be the worse planner over a year. The paired runs are the test
of a planner; this table only shows where each part sends the picks. gpbo7 itself reproduces the search study's "GA 64
x 50, no polish" exactly at days 214 and 270 (log acquisition and true utility, seed by seed), so the switches leave
the default acquisition unchanged.

- **(a) The "made" classifier decides whether the powder gets made, not how good the alloy is.** Without it, the picks
  moved to higher pour pressures and lower amplitudes, where the classifier had learned that lots fail (log P(made)
  down to about -2 under it). At day 214 that meant 347-400 mbar and amplitude about 0.5, against 150-170 mbar and 0.9
  with it; at day 330, amplitudes of 0.42-0.57 at up to 266 mbar. The truth's atomizer then gives too little powder in
  the 20-63 um cut: none of 32 lots made at day 214 and 0.54 at day 330, against 0.98 and 1.00 with it. At day 270,
  with failures rarer, removing it cost little (0.94 made) and the picks scored a little higher (0.54 against 0.42, 5
  better and 2 worse). Pooled, it halves the lots the truth makes (0.49 against 0.99) and changes the true utility
  little (+0.04).
- **(b) The density constraint is worth as much as the porosity model is right, and here that went both ways.** At day
  270 it is decisive. Without it, 7 of the 8 picks were Fe-Mn binaries (the eighth adds Ni), all at slow scans
  (200-460 mm/s) and six at 310-400 W. The strength model extrapolates there: 358 MPa predicted for the binaries,
  100-130 MPa true. The truth's parts are porous there (density 0.96-0.99) or crack: 0 of 8 feasible, against 5 of 8.
  At day 214 it is the reverse. The porosity model, fitted on 31 builds, had the trend wrong at the fastest scans. It
  gave gpbo7's picks a 69-79 % chance of meeting the bar where the truth's density was 0.88 to 0.97. It gave the
  unconstrained picks 1-7 % (one 24 %) where the truth's was 0.996 to 0.997 (one 0.991). Dropping the constraint there
  gave 7 of 8 feasible picks (0.66). At day 330 it made little difference: 0 of 8 with it, 1 of 8 without. Without it
  the picks were porous low-power designs (density 0.88), several of which also crack.
- **(c) One GP of the score did better than the four quantity models at every point on this measure:** 18 of 24 picks
  feasible against 5 of 24, mean true utility 0.52 against 0.14. It also searched three times faster (1.5 CPU s
  against 4.8, one output instead of four). At day 330, all its picks are designs the full acquisition values at
  almost nothing (log acquisition about -48), largely because the strength model predicts them 120-145 MPa weaker than
  the truth does; at day 270, 3 of 8 are. Where it failed (5 of 8 at day 330), the picks crack in the truth: the score
  has no crack model of its own and learns cracking only from the zeros. Those zeros matter. With only the tested
  builds (c'), day 214 fell to 1 of 8, because the builds that missed the bar are what teach it where parts come out
  porous. A judgement call sits here: the zero rows are the builds whose density or crack reading already puts the
  planner's score at 0 (`score_rows`), which old gpbo_ga also entered. Failed lots stay with the "made" classifier,
  which (c) keeps.
- **(d) The noise-aware incumbent was mixed.** qLogNEI beat qLogEI at the best observed utility at day 270 (5 of 8
  feasible against 3 of 8; 2 better, 3 worse). It lost at day 214 (0 against 2 of 8) and at day 330 (0 against 7 of
  8). At day 330, qLogNEI's incumbent is the joint posterior's best of the 110 tested designs it keeps, with 8 designs
  in flight. Every gpbo7 pick there was at or near the slowest scan (200-280 mm/s), most at 250-400 W, with a 5-15 %
  predicted chance of meeting the bar (true density 0.96, one 0.99). qLogEI at the observed 0.871 picked designs that
  the models mostly (6 of 8) gave over 80 %, and 7 of 8 were feasible. That fits an incumbent set high enough that
  only very uncertain designs promise an improvement, though this run did not measure the incumbent itself. qLogEI is
  also four times cheaper at that size (2.7 CPU s against 10.4), since it keeps no baseline.

**So, at these points, gpbo7's picks owe little to the quantity models or the noisy incumbent on this measure. The
"made" classifier keeps lots from failing. The density constraint helps exactly when the porosity model is right (day
270) and hurts when it is wrong (day 214).** Two of the six variants, one GP of the score and qLogEI at the best
observed utility, picked feasible alloys far more often than gpbo7 at the same frozen state. That is a reason to run
them as planners in the paired setting rather than a verdict: a pick's own true utility is not the planner's
objective, and these are three points of one run.

Other limits: the cost line is held at $1000, as in the search study, so cost does not steer any variant. The GA's
seeds (the best designs so far) and the distance rule were not used, as in the search study, so a pick may sit near a
tested design. The "made" share is a reconstruction (`made_truth`: the lab's melt with the cold-read floor rebuilt
from the trace, two runs and the redo rules; round 4's learning curve is left out). The day 330 point ran as six
processes split by variant (`merge`). The models are fitted with the same seeds, so each process built the same
acquisition. The runs imported `twin/` at 574708d with this branch's `bo7.Acq` switches (commit 5ccaa2b) in the
working tree; the JSONs record 574708d.
