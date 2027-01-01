# Issue 605: BOFN on BoTorch's own models (`bofn7`), paired with GP-BO and random search

**Summary.**

* **The planner** ([`twin/opt/bofn7.py`](../../../../twin/opt/bofn7.py)) is `gpbo7` with a function network and powder
  reuse. The network has one BoTorch `SingleTaskGP` per measured quantity, wired composition → CALPHAD → powder →
  part → properties. It is scored by BoTorch's `qLogNoisyExpectedImprovement` through the network's posterior, with
  `gpbo7`'s own objective, constraints, designs in flight, "made" classifier and cost line, and searched by `gpbo7`'s
  search over the same space. 20 tests pass, including a sealed-truth run, a copper decision through all nine copper
  nodes, and a check against the textbook BOFN sampler. Round 8's switches for the rerun reach it as they reach
  `gpbo7`.
* **Leak closed.** Copper's open CALPHAD node returned the truth's own beta and kappa (R² 1.000). `calphad7` gives it an
  error with a cited source, for every planner (R² against the truth 0.90–0.92 for beta, 0.76–0.86 for kappa).
  Aluminum's proxy is used by no planner here. Aluminum's open liquidus is a poor predictor (R² −1.1, 85 °C low); its
  Kou index is fair (R² 0.88–0.90).
* **Paired check, one year, two seeds a lab (section 4).** Aluminum, conventional lab: a tie with `gpbo7` (best true
  utility 0.768 for both, per-seed differences +0.015 and −0.013), both 0.55 above random search; `bofn7` tested a
  third more alloys with half the failed designs. Automated lab: behind `gpbo7` at the one seed both finished (0.817
  against 0.863 at day 256), 0.12 above random search; **seed 0 crashed out of memory at day 278**, from a pruning
  fallback that kept every tested design (found here and fixed after the runs, with a test). Copper says
  nothing about the network: the old start made almost every copper decision, for every arm. In the conventional lab
  `bofn7` chose 246 reprints and only 2 were built: the engine turned them away for capacity and `bofn7` dropped
  them, a fault found in these runs and fixed after them (with a test).
* **A fair test at 10 frozen points (section 3).** On the same rows the network predicts no better than `gpbo7`'s
  models: slightly worse on a held-out alloy, even on a held-out family, slightly better calibrated on the next 30
  days. Its picks' true utility is a little higher (0.35 against 0.29 on average), within the noise of 30 picks.
  **Plainly, the network does not clearly help in this twin.**
* **Search (section 5).** `bofn7`'s acquisition is searched to within 5 % of an eight-times-larger reference at half of
  12 frozen points, and falls 0.13 to 0.9 short (in log acquisition) at 5 of them.
* **Cost and readiness (section 5).** A `bofn7` run costs about twice a `gpbo7` run (year 1: 4.4 against 2.0 CPU-h in
  the automated lab, 1.2 against 0.6 in the conventional lab). One year of the rerun at 16 seeds in both labs is about
  90 CPU-h for `bofn7`, 40 for `gpbo7` and 10 for random search; five years roughly 700 to 1,500 for each
  model-based planner (extrapolated from one or two runs). **`bofn7` is not ready for the full rerun**: the
  crash's cause and the reprint fault are fixed with tests but neither fix has been through a campaign, and no
  campaign has run copper through the network. Issue 593's checklist:
  6 of 14 items pass, 2 more for aluminum or as `gpbo7`, 6 partly; issue 594's: 5 of 11 pass, 4 partly, 2 fail (the crash; the oracle check flags a
  `gpbo7` run).

Everything here is simulated.

## 1. The planner: [`twin/opt/bofn7.py`](../../../../twin/opt/bofn7.py)

`bofn7` is `gpbo7` (round 7's GP-BO, [`bo7.py`](../../../../twin/opt/bo7.py)) with a function network and powder reuse.
Everything else is `gpbo7`'s own object or code, so the two differ only in those two things. The module docstring has
the full description; in short:

**The network** (Astudillo and Frazier 2021, "Bayesian optimization of function networks", NeurIPS; the BoTorch build
in digital-alloy-lab PR 656, `benchmarks/bofn-prelim/library-reference/network.py`). One BoTorch `SingleTaskGP` per
measured quantity, at BoTorch's defaults (RBF kernel with dimension-scaled priors, `Standardize`, `Normalize`,
`fit_gpytorch_mll`), wired as the lab's chain:

| Node | Aluminum (LPBF) | Copper (DED) | Inputs (design columns) | Parents |
|---|---|---|---|---|
| CALPHAD | Kou crack index, liquidus | freezing range, beta at 900 °C, kappa at 700 °C, liquidus | composition | – |
| Powder | log oxygen, satellite fraction | the same | composition, the lot's atomizer settings | CALPHAD |
| Part | log porosity, log crack density | the same | composition, the part's print or deposit settings | CALPHAD, powder |
| Properties | yield strength, log elongation | yield strength, log elongation, log long-term corrosion rate | composition, print or deposit settings | CALPHAD, part |

The CALPHAD node learns from the open calculation the engine runs (`sim_open`, $1 each) for every composition the
planner starts. The atomizer settings reach the part only through the powder they make. Each row carries the
settings its result was made at (`bo7`'s routing), and the network is sampled node by node (`NetModel`).

**The acquisition** is BoTorch's `qLogNoisyExpectedImprovement` on the network's posterior, with `gpbo7`'s own objective
and constraints (taken from a `bo7.Acq`, so the two can't drift apart): the planner's utility as a `GenericMCObjective`,
the density bar and the crack-free rule as `constraints=`, the designs tested as the noisy baseline, designs in flight
as `X_pending` (`incremental=True`), 128 fixed Sobol base samples, `gpbo7`'s "made" classifier and its cost line: log
qLogNEI + log P(made) − log cost. Once a decision the baseline is pruned alone with BoTorch's
`prune_inferior_points`, as BoTorch's `prune_baseline` does for `gpbo7`, and the designs in flight are pruned jointly
with the kept baseline (one never the best of the two in any sample adds nothing to the improvement; BoTorch keeps
them all). The paired runs pruned the two together, which section 4's crash came from; fixed after them.

**Powder reuse.** Each pick compares the best new design (`acqopt.optimize`, `gpbo7`'s search over the whole space,
every limit exact) with new print settings on an aluminum lot already in stock (at least 30 g left, its first print
back). A reprint is valued by the same qLogNEI with P(made) = 1 and the cost of what follows a powder ($900). Its
settings are searched with BoTorch's `optimize_acqf_mixed`, one fixed-feature set per lot (its composition and
atomizer settings). Copper has no reuse: a copper lot goes to its small deposit and then into the large one. A
reprint the engine turns away for capacity (the printer busy or the plan full) waits for the printer and stays in
flight, as `gpbo7`'s downstream steps do (`test_bofn7_reprint_turned_away_for_capacity_waits_for_the_printer`). In the
paired runs below it was dropped instead, which this found and fixed only after they ran (section 4).

**Everything else is `gpbo7`'s:** the old planner's start until three tests, the daily plan, three picks a decision
(each joining `X_pending` before the next), pending work from the engine by design id, refits at every 10 % more rows
with `condition_on_observations` in between, no row cap, the same search over the same space (no prescreen).
Round 8's switches for the rerun (PR 604's `cb5d2d6`) reach it the same way: `gpbo_ga._Opt.CU_LIQUIDUS_CAP` (the
search's domain is `gpbo7`'s), `bo7._BO7.WARM_GENS` (the same warm start of a decision's later picks) and
`bo7._BO7.REFIT_GROWTH_BY` (by node name, e.g. `log_por`). `CU_CENSORED` has no counterpart in the network, so `bofn7`
refuses to run copper with it on rather than differ from `gpbo7` silently; round 8 recommends it off
(`test_bofn7_takes_round8s_rerun_switches`).

**Built-ins used:** `SingleTaskGP`, `fit_gpytorch_mll`, `Normalize`, `Standardize`, `condition_on_observations`,
`qLogNoisyExpectedImprovement` (with `constraints=`, `X_pending`, `prune_baseline`), `GenericMCObjective`,
`SobolQMCNormalSampler`, `prune_inferior_points`, `optimize_acqf_mixed`, `SingleTaskVariationalGP` (the "made"
classifier, `gpbo7`'s), and `gpbo7`'s `acqopt.optimize` (a GA and BoTorch's gradient polish; the space's
semicontinuous amounts and element counts are not linear constraints).

**Hand-written, one line each:**

* `NetModel` and `NetPosterior`: BoTorch has no function-network model; PR 656's is hand-written too.
* `_GPPart`: the exact GP formulas with BoTorch's fitted numbers (checked against `SingleTaskGP.posterior` to 1e-13),
  so the network can batch over samples and cache the baseline.
* The baseline cache (`NetModel._sample_q1`): BoTorch's `cache_root` serves only GPyTorch posteriors; without it each
  candidate costs the network's posterior at the whole baseline once per sample (checked equal to the plain path).
* `_NetLogNEI.compute_best_f`: with `cache_root=False` BoTorch recomputes the incumbent at every call, drawing fresh
  random points when no baseline point is feasible in a sample; computing it once gives the same number and keeps the
  acquisition deterministic.
* The per-dollar comparison of a new design with a reprint: BoTorch's cost-aware utilities are for multi-fidelity KG,
  not a choice between kinds of experiment.
* The data routing: it reads the twin's own records.

**Departures from the published method and PR 656:** the network has a node per measured quantity rather than per
process step (a step with two readings has two nodes); the acquisition is qLogNEI (log-EI with a noisy incumbent,
constraints and pending points) rather than EI on a noise-free incumbent; the cost line and the "made" classifier
multiply it, as in `gpbo7`; the search is `gpbo7`'s GA and polish over the exact space rather than `optimize_acqf`.

**Thinking time.** The twin charges each planner for its own computing (round 6f, `think6`), in posterior draws on its
rows; `gpbo7` is charged 1. `bofn7` costs a GP posterior per node with parents for each of the 128 samples, where
`gpbo7`'s cached posterior costs about one per quantity, so it is charged (nodes with parents) × 128 / 16 /
(quantities): 12 draws for aluminum, 11 for copper. Measured here at 200 rows, a GA evaluation of `bofn7`'s acquisition
takes 11.8 times `gpbo7`'s (6.3 against 0.53 ms) and a gradient evaluation 3.8 times, so the charge is of the right
size.

**Tests:** [`twin/tests/test_bofn7.py`](../../../../twin/tests/test_bofn7.py), 20 tests, about 3 minutes together
(listed with the checklists below). `test_bofn7_copper_decision_meets_the_liquidus_cap` is a full copper decision
through all nine copper nodes: the paired runs below never got that far in copper (section 4).

## 2. No leaks: the CALPHAD node

**Aluminum's proxy** (`policies.Tiered.proxy`, the truth's own solid-solution coefficients) is used by no planner here:
`bofn7`, `gpbo7` and random search start from the same space with no prescreen and no proxy
(`test_bofn7_never_reaches_the_truth` greps the planner for both).

**Copper's open node** returned the hidden truth's own beta and kappa (R² = 1.000 against the truth in the table
below). [`twin/opt/calphad7.py`](../../../../twin/opt/calphad7.py) gives it an error of its own, with a cited source:

* beta at 900 °C is read 70 K higher, at 970 °C (digital-alloy-lab PR 117 finds MatCalc mc_ni puts the NAB beta
  eutectoid near 730 °C against about 800 °C in Hasan, Jahanafrooz, Lorimer and Ridley, Metall. Trans. A 13 (1982)
  1337; that README asks for the number to be checked before it is cited, so this is the size of the error as that
  work found it);
* kappa at 700 °C is multiplied by exp(0.3 g), g a smooth random field of the composition with unit variance (the same
  README calls mc_ni's kappa compositions approximate; the 30 % size is assumed);
* the liquidus and freezing range are unchanged (the open view already differs from the truth there).

`run605.py` installs the patch for every arm of the paired check, so every planner sees the same node (version
`calphad7-1`). Aluminum's open node already carries the open databases' own errors and is unchanged.

**How good the node is as a predictor** ([`calphad/calphad605.md`](calphad/calphad605.md), 1,000 designs drawn
uniformly from each space, truth seeds 0 and 1):

| Campaign | Feature | Node | RMSE | Bias | R² | Spearman | Truth's SD |
|---|---|---|---|---|---|---|---|
| aluminum | Kou crack index (K) | open databases (unchanged) | 75.5 / 70.5 | -12 / -11 | 0.88 / 0.90 | 0.93 / 0.93 | 217 / 224 |
| aluminum | liquidus (°C) | open databases (unchanged) | 114 / 115 | -84 / -86 | -1.10 / -1.21 | 0.21 / 0.20 | 79 / 77 |
| aluminum | freezing range (K) | open databases (unchanged) | 29.3 / 29.1 | +0.78 / +1.2 | 0.83 / 0.84 | 0.93 / 0.92 | 71.1 / 73.8 |
| copper | beta at 900 °C (fraction) | before: the truth's own values | 3.78e-06 / 4.91e-06 | -3.5e-08 / +1.6e-07 | 1.00 / 1.00 | 1.00 / 1.00 | 0.0457 / 0.0545 |
| copper | beta at 900 °C (fraction) | calphad7 (the planners' node) | 0.0125 / 0.0172 | +0.0021 / +0.0031 | 0.92 / 0.90 | 0.97 / 0.95 | 0.0457 / 0.0545 |
| copper | kappa at 700 °C (fraction) | before: the truth's own values | 1.56e-06 / 1.17e-06 | -9.2e-08 / +2.7e-08 | 1.00 / 1.00 | 1.00 / 1.00 | 0.0291 / 0.0293 |
| copper | kappa at 700 °C (fraction) | calphad7 (the planners' node) | 0.0143 / 0.0112 | +0.0016 / +0.00063 | 0.76 / 0.86 | 0.98 / 0.98 | 0.0291 / 0.0293 |
| copper | liquidus (°C) | calphad7 (the planners' node) | 10.1 / 10.6 | -3.6 / -3.5 | 0.99 / 0.99 | 0.99 / 0.99 | 89.1 / 90.4 |
| copper | freezing range (K) | calphad7 (the planners' node) | 11.9 / 12 | -6.2 / -6.1 | 0.99 / 0.99 | 0.99 / 0.99 | 124 / 125 |

Seed 0 / seed 1 in each cell. What this says about the node as a predictor:

* **Copper's beta and kappa were a leak**: R² 1.000, the truth's own numbers. With `calphad7` they keep a strong
  signal (R² 0.90–0.92 for beta, 0.76–0.86 for kappa, rank correlation 0.95–0.98) with errors about a third of the
  truth's spread. Copper's liquidus and freezing range were never the truth's and are good (R² 0.99).
* **Aluminum's open liquidus is a poor predictor**: R² −1.1 to −1.2 and rank correlation 0.2, 85 °C low on average.
  It carries the open databases' known faults (`twin/thermo.py`: MatCalc mc_al's Zr and Sc partition coefficients on
  the wrong side of 1, Ni's coefficient twenty times too large, no primary Al3Zr below 1 wt% Zr, no Er). The Kou crack index and freezing range are
  fair (R² 0.83–0.90, rank correlation 0.92–0.93). So the network's aluminum CALPHAD layer mostly adds the Kou index.


The sealed-truth tests pass: `test_bofn7_never_reaches_the_truth` (no planner code dereferences the campaign or the
truth's stores) and `test_bofn7_runs_on_a_view_with_no_campaign_behind_it` (a decision from a synthetic view whose
estimate is a plain function, so there is no truth to reach).

**The patch changes nothing for a planner that reads no simulations.** `gpbo7`, its old start and random search never
read `v["sims"]` (only the old network planners and the funnel do), and `calphad7` draws nothing from the engine's
random streams. Checked on a run: random search in the automated lab, seed 0, 45 days, with and without the patch,
gives the same row and the same trace field by field, wall times aside
([`calphad/invariance/`](calphad/invariance/), compared by `calphad605.py --invariance`). That is why the paired
check's `gpbo7` and random-search runs, launched through round 7's `trace_row.py` without the patch, stand as they are.

## 4. The paired check

**Setup.** One year in both labs, seeds 0 and 1, three arms: `bofn7`, `gpbo7` and uniform random search. Round 6c's
engine at `e218c76` (the base this PR branched from) with round 7's audit switches `a7=edge,lots,targets`, generous
stock, parallel plan in the automated lab and external in the conventional lab; each seed's own targets
(`targets7`). `gpbo7` and random search ran through round 7's `trace_row.py`; `bofn7` through
[`run605.py`](run605.py), which registers it and installs `calphad7` (which changes nothing for the other two,
section 2). One thread a run, 3.5 GB address-space cap each.

**What the runs are not.** Round 8 (PR 604, merged here) changed `gpbo7`'s search to a 64 × 50 GA with no polish,
added the model-based recommendation (`bo7.recommend`) and the switches `ids`, `keyed` and `routes`. The full rerun
will use those; this check kept round 7's code so that its arms match round 7's paired check. Without `a7.routes`,
copper's large deposits stall in the automated lab (round 8's finding), for every arm alike.

**Stopped runs.** The runner had 4 cores for 9 to 11 runs at a time. A `bofn7` decision costs several times a `gpbo7`
decision at the same rows (its acquisition samples the network node by node), and in stretches where the automated
lab's engine asks for designs every simulated hour (it does so for every arm at `e218c76`: designs pile up in its
queue) a `bofn7` run made 24 decisions a simulated day at 30 to 110 s of wall time each. So `bofn7`'s runs were the
slowest. A run still going at 20:40 UTC ended at the next simulated day (`run605.py`'s `TWIN605_STOP_AT`) and wrote
its row and trace for that shorter year. Up to that day it is the same run as an unstopped one, so each seed's three
arms are compared at that seed's common day: the earliest day any of them ended on, with the same function cutting
every arm's record at that day (`paired605.at_day`). Process priorities were changed during the runs to keep the
slowest arms moving (`nice`; it changes no result).

**`gpbo7` in the automated lab, seed 1** could not reach day 365 in time: at day 312 it had 52 days left at about two
minutes a decision. A second copy of the same run, started at 18:08 with the deadline, made the same decisions pick
for pick (every decision both had made when the first was stopped), so that copy stands in, at its own last day. The
first copy's decision log, to day 312, is kept with the logs.

**The recommended alloy** is the tested alloy with the best mean of the planner's own measured utility at that day, and
its true utility is the twin's for the same tests. This is the same rule for every arm. It is not round 8's
model-based rule, which needs the run's live state and the merged code.

### Results

[`paired/paired605.md`](paired/paired605.md) has every table; the figures are below. **`bofn7` in the automated
lab, seed 0, crashed** (out of memory at day 278, below), so the automated lab has one comparable seed, and by round
7's rule the crashed run counts as best utility 0 in the full-year table.

**Aluminum at each seed's common day** (automated lab: day 256 for seed 1, day 365 for seed 0 without `bofn7`;
conventional lab: day 365 for both seeds). Mean ± SD over seeds; a value without ± is one seed:

| Lab | Planner | Best true utility | Recommended true utility | Alloys tested | Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Repeat lots | Reprints made (tested) |
|---|---|---|---|---|---|---|---|---|---|
| automated | `bofn7` | 0.817 (seed 1) | 0.000 (seed 1) | 185 | 0.49 | 1.62 | 0.21 | 0.00 | 16 (15) |
| automated | `gpbo7` | 0.849 ± 0.020 | 0.743 ± 0.045 | 277 ± 54 | 0.38 ± 0.08 | 1.40 ± 0.09 | 0.36 ± 0.03 | 0.00 | – |
| automated | random | 0.722 ± 0.037 | 0.000 ± 0.000 | 45 ± 6 | 7.42 ± 0.07 | 8.45 ± 0.12 | 0.10 ± 0.00 | 0.00 | – |
| conventional | `bofn7` | 0.768 ± 0.003 | 0.385 ± 0.545 | 58.5 ± 0.7 | 0.58 ± 0.01 | 1.74 ± 0.01 | 0.15 ± 0.07 | 0.00 | 0 (0), 2 (1) |
| conventional | `gpbo7` | 0.768 ± 0.017 | 0.390 ± 0.551 | 44.0 ± 0.0 | 1.18 ± 0.13 | 2.32 ± 0.13 | 0.20 ± 0.02 | 0.00 | – |
| conventional | random | 0.217 ± 0.307 | 0.217 ± 0.307 | 11.0 ± 2.8 | 8.44 ± 2.36 | 9.48 ± 2.31 | 0.09 ± 0.01 | 0.00 | – |

"Settings at a bound" is the share of a design's settings within 5 % of a limit; the share of designs with any setting
there is in `paired605.md` (`bofn7` 0.86 and 0.70 ± 0.19, `gpbo7` 0.94 and 0.74, random 0.55 and 0.54, automated and
conventional).

**Paired differences in best true utility, aluminum** (same lab and seed, at the common day):

| Lab | `bofn7` − `gpbo7` | `bofn7` − random | `gpbo7` − random |
|---|---|---|---|
| automated, seed 1 (day 256) | −0.046 | +0.121 | +0.167 |
| automated, seed 0 (day 365) | `bofn7` crashed (−0.835 counted as 0) | crashed | +0.087 |
| conventional, seeds 0 / 1 | +0.015 / −0.013 | +0.770 / +0.332 | +0.756 / +0.346 |

What this says:

* **Conventional lab: a tie with `gpbo7`**, both far ahead of random search (+0.55 on average). `bofn7` tested a third
  more alloys (58.5 against 44) with half the failed designs and fewer lots per alloy tested; the best each found is
  the same to 0.015.
* **Automated lab: `bofn7` behind `gpbo7` at the one seed both finished** (0.817 against 0.863 by day 256; `gpbo7`
  reached its first and second targets on days 175 and 194, `bofn7` on days 205 and 225), and ahead of random search
  (+0.121). Seed 0 crashed at day 278; up to then it was keeping pace by its own measurements (best measured utility
  0.859 at days 256 and 278, against `gpbo7`'s 0.775 and 0.871 on that seed; measured, not true, utility, since the
  crash left no trace to score).
* **The recommended alloy is noisy for every arm**: the tested alloy with the best measured mean is often a lucky
  single test whose true utility is 0 (it fails the density bar or the crack rule in truth). That is why the
  recommended column swings between 0 and 0.78, `bofn7`'s automated seed 1 included. Round 8's model-based
  recommendation is meant for this; this check kept the measured rule for every arm.
* **Copper says nothing about the network.** Without round 8's `a7.routes` copper's large deposits stall in both labs
  (round 8's finding), and every copper decision but a handful at the year's end came from the old start, for every
  arm (`bofn7`'s first copper network decisions: conventional seed 1, from day 334, 6 in all). The copper bests (0.417
  for `bofn7`'s conventional seed 1, 0.403 for random search's) come from that start. Copper's repeat lots (0.35 to
  0.49 in the automated lab, random 0.14) are those stalled deposits.
* **Powder reuse barely happened in the conventional lab.** `bofn7` chose a reprint 143 and 103 times (seeds 0 and 1)
  but only 2 were built: the engine turned them away for capacity (the printer busy or the plan full) and `bofn7`
  dropped them. This is fixed now (section 1, after the runs); in the automated lab, where the printer is free more
  often, 16 reprints were built and 15 tested. So the conventional result is close to `gpbo7` with a network and no
  reuse.
* **Round 7's oracle check flags a run**: `gpbo7` in the automated lab, seed 1, reached 0.863 against its seed's oracle
  of 0.825. The oracle (`targets7`) is not the best reachable for that seed; this is about the targets, for every arm,
  not about `bofn7` (all its runs are under their oracle).

**The crash, and its cause.** `bofn7`'s network caches, for each node with parents, a factor per sample at the
baseline and the designs in flight: 128 × (n × n) for n points. At day 278.1 BoTorch's `prune_inferior_points`, run on
the tested designs and the designs in flight together, kept none of the tested designs (the designs in flight beat
them all in every sample), and `bofn7`'s fallback for that case kept every tested design: 129, with 46 designs in
flight (the search before kept 2). The next search's tensors crossed the run's 3.5 GB address-space cap
(`DefaultCPUAllocator: can't allocate memory`, in `bofn7._rbf`; `paired/logs/vertical_bofn7_s0.log.xz`). The fallback
fired in 52 of that run's 170 searches, 27 of seed 1's 179 and 17 of the conventional seed 1's 137; otherwise the
pruned baseline never passed 35 tested designs. Pruning jointly was also a departure from `gpbo7`: the incumbent is the
baseline's best in each sample, so dropping a tested design that a design in flight beats lowers the incumbent in that
sample. **Fixed after the runs**: the baseline is now pruned alone, exactly as BoTorch's `prune_baseline` does for
`gpbo7`, and the designs in flight jointly with what is kept
(`test_bofn7_baseline_is_pruned_alone_when_designs_in_flight_beat_it`). The paired runs' `bofn7` had the old pruning,
so in the decisions where designs in flight beat the tested ones it differed from `gpbo7` in more than the network
and reuse.

![Aluminum: best and recommended true utility, failed designs and powder lots per alloy tested, by planner and lab, with random search](paired/paired605_al.png)

![Best true utility against simulated days, every run, with random search](paired/curves605.png)

![Copper: the same measures](paired/paired605_cu.png)


## 3. A fair test of the network at frozen points

[`frozen605.py`](frozen605.py) takes the data of a `bofn7` decision at chosen days of the paired runs (180, 244 and
300; `TWIN605_FREEZE` dumps every node's rows, `gpbo7`'s rows, the designs in flight, the cost line, the GA's seeds and
the picks) and fits both models on the same rows with the same fitting: `gpbo7`'s one `SingleTaskGP` per measured
quantity on the design's unit vector, and `bofn7`'s network. So the two differ only in the model. At each point:

* **Leave one alloy out**: every row of one composition (its CALPHAD row, its lots' powder, its builds and tests) out of
  every model, the models rebuilt on the rest at their fitted hyperparameters, and the alloy's readings predicted from
  its design alone (the network samples every node, as the acquisition does for a new design). Up to 40 alloys a point.
* **Leave one family out**: every alloy whose largest addition is the same element held out together (families of at
  least three alloys).
* **Next 30 days**: the rows that are new in the same run's dump 25 to 40 days later, predicted from the point's fit.
* **Calibration**: the share of held-out readings inside the central 90 % predictive interval (noise included), and
  the mean negative log predictive density.
* **The picks' true utility**: `bofn7`'s picks at that decision (the ones it made in the run) and `gpbo7`'s picks from
  the same data (its acquisition and the paired runs' search, with the dump's cost line, seeds, taboo set and designs
  in flight), each scored by the seed's own truth (`oracle.true_utility`, 8 draws of the part's scatter).

Only aluminum: no copper decision of either planner left the old start in time to be frozen (section 4).

### Results

Ten frozen points, aluminum only: in the automated lab seed 0 at days 182 and 245 and seed 1 at days 182 and 244; in
the conventional lab seed 0 at days 182, 245 and 302 and seed 1 at days 186, 246 and 302
([`frozen/vertical/frozen605.md`](frozen/vertical/frozen605.md),
[`frozen/conventional/frozen605.md`](frozen/conventional/frozen605.md); "next 30 days" needs a later dump, so it has
9 points). Each cell is the mean over points of `gpbo7`'s / `bofn7`'s number, and the count of points where
`bofn7`'s is better:

| Test | Quantity | RMSE, `gpbo7` / `bofn7` | `bofn7` lower | Rank corr. | `bofn7` higher | In 90 % interval | NLPD | `bofn7` lower |
|---|---|---|---|---|---|---|---|---|
| leave one alloy out | yield strength | 39.0 / 41.1 | 3 of 10 | 0.89 / 0.88 | 4 of 10 | 0.96 / 0.93 | 4.76 / 4.78 | 4 of 10 |
| leave one alloy out | log elongation | 0.269 / 0.311 | 2 of 10 | 0.76 / 0.66 | 4 of 10 | 0.91 / 0.88 | −0.15 / 0.08 | 1 of 10 |
| leave one alloy out | log porosity | 0.742 / 0.769 | 2 of 10 | 0.80 / 0.78 | 4 of 10 | 0.94 / 0.92 | 1.00 / 1.06 | 3 of 10 |
| leave one alloy out | log crack density | 0.983 / 0.981 | 6 of 10 | 0.74 / 0.71 | 7 of 10 | 0.94 / 0.93 | 1.16 / 1.25 | 2 of 10 |
| leave one alloy out | utility | 0.228 / 0.237 | 4 of 10 | 0.34 / 0.30 | 3 of 10 | – | – | – |
| leave one family out | yield strength | 62.7 / 60.2 | 6 of 10 | 0.60 / 0.71 | 7 of 10 | 0.91 / 0.93 | 5.44 / 5.37 | 5 of 10 |
| leave one family out | log elongation | 0.374 / 0.381 | 4 of 10 | 0.50 / 0.48 | 5 of 10 | 0.85 / 0.88 | 0.39 / 0.42 | 3 of 10 |
| leave one family out | log porosity | 1.03 / 1.02 | 6 of 10 | 0.61 / 0.59 | 3 of 10 | 0.84 / 0.87 | 1.41 / 1.41 | 5 of 10 |
| leave one family out | log crack density | 1.11 / 1.10 | 7 of 10 | 0.58 / 0.57 | 5 of 10 | 0.94 / 0.94 | 1.42 / 1.46 | 4 of 10 |
| leave one family out | utility | 0.247 / 0.250 | 3 of 10 | 0.28 / 0.23 | 2 of 9 | – | – | – |
| next 30 days | yield strength | 53.3 / 63.2 | 4 of 9 | 0.49 / 0.36 | 4 of 9 | 0.71 / 0.70 | 5.88 / 6.04 | 4 of 9 |
| next 30 days | log elongation | 0.539 / 0.501 | 5 of 9 | 0.23 / 0.14 | 2 of 9 | 0.61 / 0.67 | 4.49 / 2.29 | 7 of 9 |
| next 30 days | log porosity | 1.46 / 1.47 | 6 of 9 | 0.20 / 0.17 | 5 of 9 | 0.66 / 0.57 | 6.23 / 5.49 | 5 of 9 |
| next 30 days | log crack density | 1.25 / 1.17 | 7 of 9 | 0.31 / 0.34 | 5 of 9 | 0.66 / 0.73 | 3.81 / 2.78 | 7 of 9 |

Over every quantity, test and point, `bofn7`'s RMSE is lower in 65 of 136 comparisons, its rank correlation higher in
60 of 135 and its NLPD lower in 50 of 116.

**The picks' true utility** (three picks a decision, each scored by the seed's truth):

| Lab | Seed | Day | Alloys tested / designs built | Best measured so far | `gpbo7`'s picks: mean, best | `bofn7`'s picks: mean, best | `bofn7`'s picks |
|---|---|---|---|---|---|---|---|
| automated | 0 | 182 | 6 / 22 | 0.468 | 0.000, 0.000 | 0.462, 0.720 | new, new, new |
| automated | 0 | 245 | 32 / 75 | 0.767 | 0.739, 0.746 | 0.737, 0.754 | new, reuse, new |
| automated | 1 | 182 | 8 / 15 | 0.572 | 0.203, 0.609 | 0.000, 0.000 | new, new, new |
| automated | 1 | 244 | 138 / 199 | 0.881 | 0.733, 0.774 | 0.752, 0.784 | new, reuse, new |
| conventional | 0 | 182 | 13 / 23 | 0.609 | 0.000, 0.000 | 0.000, 0.000 | new, new, new |
| conventional | 0 | 245 | 24 / 40 | 0.609 | 0.473, 0.724 | 0.500, 0.754 | reuse, new, new |
| conventional | 0 | 302 | 40 / 56 | 0.804 | 0.236, 0.707 | 0.472, 0.754 | reuse, new, new |
| conventional | 1 | 186 | 14 / 22 | 0.784 | 0.000, 0.000 | 0.000, 0.000 | new, new, new |
| conventional | 1 | 246 | 29 / 39 | 0.784 | 0.249, 0.746 | 0.244, 0.732 | new, new, reuse |
| conventional | 1 | 302 | 41 / 56 | 0.784 | 0.255, 0.764 | 0.378, 0.745 | reuse, new, new |

Mean over points: `gpbo7` 0.289, `bofn7` 0.354; `bofn7`'s picks are better at 5 points, worse at 3 and tied at 2 (both
0). A 0 is a pick that fails the density bar or the crack rule in truth.

**Plainly: on these data the network predicts no better than `gpbo7`'s models.** On a held-out alloy it is slightly
worse (RMSE lower at 17 of 50 quantity-points, NLPD lower at 10 of 40, mostly from elongation); on a held-out family
it is even (26 of 50); on the next 30 days' rows it is slightly better, mostly in calibration (NLPD lower at 23 of 36,
elongation and crack density 7 of 9 each). Its picks score a little higher on average (0.35 against 0.29), from
3 picks at 10 points, which is within the noise of a few lucky or unlucky picks. The campaigns agree (section 4): a
tie in the conventional lab and behind in the automated lab's one finished seed. The aluminum CALPHAD layer gives the
network little to work with (section 2: the open liquidus is a poor predictor, the Kou index fair), and every node's
inputs include the composition and settings, so the network can only add the intermediate readings' structure.


## 5. Cost and readiness

**Measured.** Each run's CPU time is its process's, on this runner (one thread a run, shared with up to ten other
runs, so wall times are 2 to 5 times the CPU). [`cost605.py`](cost605.py) projects the full rerun from the paired
runs with round 7's method (`acqopt591/round7/cost7.py`): a stopped run is carried on to day 365 at the decision rate
of its last 60 days; for years 2 to 5, rows grow in proportion to time, a search's CPU grows with rows as fitted on
the run's own searches, and every model (`gpbo7`: one per measured quantity; `bofn7`: one per node) is refit at every
10 % more rows at the larger of the run's own refit times and round 7's fit benchmark extended past 800 rows. The
runs used round 7's search (GA 64 × 25 and a 40-step polish); round 8's (64 × 50, no polish) costs the same CPU a pick
at these points (`search605`, below), and round 8's `WARM_GENS = 25` cuts a decision's search by about a third
(round 8, item 7), so these numbers are an upper bound for the rerun's searches.

**CPU-hours for the full rerun** ([`paired/cost605.md`](paired/cost605.md) has every run and the method in full):

| Lab | Planner | Runs behind it | Year 1, a run | 1 y, 12 seeds | 1 y, 16 seeds | 3 y, 12 | 3 y, 16 | 5 y, 12 | 5 y, 16 |
|---|---|---|---|---|---|---|---|---|---|
| automated | `bofn7` | 1 (stopped at day 256; seed 0 crashed) | 4.38 | 53 | 70 | 287 | 382 | 649 | 866 |
| automated | `gpbo7` | 2 (one stopped at day 293) | 1.96 | 24 | 31 | 342 | 456 | 998 | 1331 |
| automated | random | 2 | 0.26 | 3 | 4 | 9 | 13 | 16 | 21 |
| conventional | `bofn7` | 2 | 1.16 | 14 | 19 | 56 | 74 | 94 | 125 |
| conventional | `gpbo7` | 2 | 0.58 | 7 | 9 | 81 | 107 | 130 | 173 |
| conventional | random | 2 | 0.29 | 3 | 5 | 10 | 14 | 17 | 23 |
| both | `bofn7` | | | 67 | 89 | 342 | 456 | 743 | 991 |
| both | `gpbo7` | | | 30 | 41 | 422 | 563 | 1128 | 1504 |
| both | random | | | 7 | 9 | 20 | 26 | 33 | 44 |

How far to trust these:

* **Year 1 is measured**: a `bofn7` run costs about twice a `gpbo7` run (4.4 against 2.0 CPU-h in the automated lab,
  1.2 against 0.6 in the conventional lab), and random search is the engine alone (0.3). A `bofn7` search takes a
  median 59 s of wall time in the automated lab against `gpbo7`'s 19 (45 against 24 in the conventional lab).
* **Years 2 to 5 are extrapolated from one or two runs on a crowded machine, and the runs disagree.** `gpbo7`'s
  automated projection is driven by seed 0's search CPU growing as rows^1.13 (seed 1: rows^0.39), so its 5-year run is
  114 CPU-h against seed 1's 52. `gpbo7`'s conventional seed 1 has a line through its own refits (which reach only 15 to 42 rows
  and include fits of 10 to 31 s of wall time on the crowded machine) that reaches 695 s at 100 rows, against round 7's benchmark of about
  3 s; with seed 0's numbers alone the conventional `gpbo7` would be 22 / 29 CPU-h at three years and 36 / 48 at five
  (12 / 16 seeds). `bofn7`'s automated projection rests on one run (search CPU growing as rows^0.09). Read them as an
  order of magnitude: one year of the full rerun at 16 seeds in both labs is about 90 CPU-h for `bofn7`, 40 for `gpbo7`
  and 10 for random search, and five years is roughly 700 to 1,500 CPU-h for each model-based planner.
* **Memory.** `bofn7`'s cache grows as 128 × (kept baseline + designs in flight)² per node. The crash came from a
  fallback that kept the whole baseline (section 4), now fixed; outside it the kept baseline never passed 35 tested
  designs, but the automated lab can have 80 or more designs in flight, so a three- or five-year run needs its memory
  watched. These CPU numbers assume the fix changes no decision's cost much (it keeps fewer points, not more).

**Readiness: `bofn7` is not ready for the full rerun.** What stands in the way, in order:

1. **Run the crash's fix in a campaign**: the baseline is now pruned alone, as for `gpbo7`
   (`test_bofn7_baseline_is_pruned_alone_when_designs_in_flight_beat_it`), but no run has used it. Rerun the automated
   lab's seed 0 past day 278 under the same 3.5 GB cap; if the designs in flight make the cache too large, build it in
   chunks of samples.
2. **Check the reprint fix in a campaign**: the conventional lab's reuse was lost to it (section 4); the fix has a
   test, not a run.
3. **Run copper through the network**: no campaign got there (a test decision through all nine copper nodes passes).
4. **Rerun the pair on round 8's code and switches** (`ids`, `keyed`, `routes`, `CU_LIQUIDUS_CAP`, `WARM_GENS`,
   `REFIT_GROWTH_BY` and the model-based recommendation) with more seeds: two seeds a lab, one of them lost, cannot
   tell a planner 0.05 better from one 0.05 worse.

**Search gap** (issue 593's item 1, [`search605.py`](search605.py)): at frozen points, `bofn7`'s own first-pick
acquisition maximized by the paired runs' search, round 8's search, and a reference with eight times round 8's
evaluations, each from the dump's own seeds and taboo set.

At 12 frozen points (two searches with different seeds at each), the gap in log acquisition (log of qLogNEI × P(made)
/ cost) to the best any search found there (the mean of the two; [`search/vertical/search605.md`](search/vertical/search605.md),
[`search/conventional/search605.md`](search/conventional/search605.md)):

| Lab | Seed | Day | Baseline kept / tested | Paired runs' search (GA 64 × 25, 40-step polish): gap, CPU s | Round 8's (GA 64 × 50): gap, CPU s | Reference (GA 128 × 200, 150-step polish of 9): gap, CPU s |
|---|---|---|---|---|---|---|
| automated | 0 | 182 | 1 / 6 | 0.000, 2.9 | 0.022, 2.9 | 0.003, 28.4 |
| automated | 0 | 215 | 3 / 16 | 0.058, 4.2 | 0.044, 4.4 | 0.000, 45.6 |
| automated | 0 | 245 | 5 / 32 | 0.160, 6.7 | 0.031, 8.9 | 0.028, 77.8 |
| automated | 1 | 215 | 8 / 39 | 0.090, 4.6 | 0.021, 7.0 | 0.041, 77.9 |
| automated | 1 | 244 | 32 / 149 | 0.277, 13.3 | 0.289, 22.9 | 0.000, 211.8 |
| conventional | 0 | 182 | 3 / 13 | 0.012, 2.8 | 0.008, 2.8 | 0.005, 27.2 |
| conventional | 0 | 215 | 4 / 20 | 0.031, 3.4 | 0.023, 3.8 | 0.000, 38.5 |
| conventional | 0 | 245 | 6 / 24 | 0.163, 4.4 | 0.134, 4.4 | 0.000, 42.9 |
| conventional | 0 | 302 | 6 / 40 | 0.902, 4.9 | 0.743, 5.2 | 0.000, 42.1 |
| conventional | 1 | 215 | 2 / 21 | 0.305, 4.6 | 0.306, 3.7 | 0.000, 45.0 |
| conventional | 1 | 246 | 2 / 29 | 0.017, 3.3 | 0.030, 3.4 | 0.000, 31.8 |
| conventional | 1 | 302 | 5 / 41 | 0.085, 4.4 | 0.341, 5.3 | 0.071, 54.1 |

Pooled over the 24 searches: the paired runs' search is within 0.05 of the best in 46 % (median gap 0.052, mean
0.175, largest 1.20), round 8's in 50 % (median 0.049, mean 0.166, largest 1.11), and the reference (12 searches) in
92 % (median 0.000, largest 0.071). So at half the points the search finds the acquisition's best to within 5 %, at
the same CPU for both GA settings, but at 5 of the 12 points it falls short by 0.13 to 0.9 (a pick worth 0.4 to 0.88 of the
best by the planner's own measure), the largest at day 302. The reference costs ten times as much.
Round 8's warm start (`WARM_GENS`) was not part of this check.


### Issue 593's checklist (14 items), for `bofn7`

"Passes" means a test in [`test_bofn7.py`](../../../../twin/tests/test_bofn7.py) (or round 7's for what `bofn7`
inherits from `gpbo7` unchanged) or a count in this report shows it; "partly" says what is missing.

| # | Item | `bofn7` | Evidence |
|---|---|---|---|
| 1 | Acquisition gap to a strong reference search, with times | partly | The search is `gpbo7`'s (`acqopt.optimize`), checked by round 7 and round 8 on `gpbo7`'s acquisition. On `bofn7`'s own acquisition at 12 frozen points (section 5): the paired runs' and round 8's searches come within 0.05 in log acquisition of an eight-times-larger reference at half of them and fall 0.13 to 0.9 short at 5 of 12, at a tenth of the reference's CPU |
| 2 | Every design meets every limit exactly; element order changes nothing | passes | New designs go through `gpbo7`'s `Domain.make_exact` and `check_exact` (`test_bofn7_runs_on_a_view_with_no_campaign_behind_it` checks every pick); a reprint changes only print settings, each inside its limit even when the search hands it a corner (`test_bofn7_reprint_settings_meet_every_limit`) |
| 3 | Each model holds every result; new rows change it | passes | `test_bofn7_models_keep_every_row_and_condition_between_refits`: every node keeps every row; refits at 10 % growth, `condition_on_observations` in between |
| 4 | Every failure reaches the model, or the report says why not | aluminum passes; copper partly | A lot that made no powder is a row of the "made" classifier only; a build that missed the density gate is a row of the part nodes, not of the properties (`test_bofn7_node_rows_carry_the_settings_they_were_made_at`, and the row counts in the sealed test). A row whose parent reading is missing (a lot whose powder is not measured yet) waits and is counted (`skipped` in each decision's log). Copper: a coupon's interim corrosion readings are not a row, as in `gpbo7` at the defaults; round 8's `CU_CENSORED` (recommended off) makes them censored rows of `gpbo7`'s rate model only, so `bofn7` refuses that switch for copper (`test_bofn7_takes_round8s_rerun_switches`) |
| 5 | Each row carries the settings its result was made at | passes | Each part and property node's rows are `gpbo7`'s rows for that quantity, row for row; a lot's powder rows sit at the lot's own atomizer settings (`test_bofn7_node_rows_carry_the_settings_they_were_made_at`); the CALPHAD node's rows are the compositions made, each calculated once (`test_bofn7_asks_for_the_calculation_of_what_it_started_only`) |
| 6 | Pending from the engine by design id; none without work; modeled | passes | `gpbo7`'s `work_state` (engine pending, by id); designs in flight are `X_pending` through the network; a reprint is pending at its own settings until its build is back and tested or skipped, and doesn't hold its design in flight (`test_bofn7_reprint_is_pending_until_its_build_is_back_and_tested`); a reprint turned away for capacity waits for the printer, still pending, and one turned away for any other reason leaves the pending set (`test_bofn7_reprint_turned_away_for_capacity_waits_for_the_printer`) |
| 7 | Noise-free utility ranks alloys as the score does; constants sourced | as `gpbo7` | The objective and both constraints are `gpbo7`'s own objects (`test_bofn7_objective_and_constraints_are_gpbo7s`); round 7's step 6 has the ranking (aluminum exact, copper Spearman 0.88–0.94) |
| 8 | No hidden truth; a sealed-truth test passes | passes | `test_bofn7_never_reaches_the_truth`, `test_bofn7_runs_on_a_view_with_no_campaign_behind_it`; copper's open node has its own error (`calphad7`, section 2) |
| 9 | Departures from the method listed; unit test against the reference on a toy problem; fallback rates | partly | Departures listed in section 1. On a synthetic network in both spaces, the network's samples equal the textbook BOFN sampler's (Astudillo and Frazier; PR 656's): each node's own `SingleTaskGP.posterior` at its parents' sampled values, chained node by node, from the same base samples, before and after conditioning (`test_bofn7_network_samples_are_botorchs_chained_posteriors`); each node's GP math equals `SingleTaskGP.posterior` (`test_bofn7_gp_part_matches_botorch`); the cached sampler equals the plain one (`test_bofn7_cached_equals_plain`); the acquisition is BoTorch's class (`test_bofn7_acquisition_is_botorchs_qlognei_and_deterministic`). No optimization campaign on a toy network against PR 656's BOFN. Fallback: `gpbo7`'s old start until three tests |
| 10 | Fixed base samples; repeated picks agree; log-EI; noise-aware incumbent | passes | qLogNEI with 128 fixed Sobol base samples and the noisy baseline; the same candidate scores the same at every call (`test_bofn7_acquisition_is_botorchs_qlognei_and_deterministic`); a restored pickle picks the same (`test_bofn7_resumes_from_a_pickle_to_the_same_picks`) |
| 11 | Fair starts, settings freedom, fidelity, thinking time, decision delays | partly | The same start, settings freedom, daily plan and search as `gpbo7`; its thinking time is charged at 12 (aluminum) or 11 (copper) draws against `gpbo7`'s 1 (section 1). Random search is charged none. No generated table |
| 12 | Random search over the same space, at least 12 paired seeds, censored days to target | partly | Random search is in, over the same space, in both labs; two paired seeds per lab (a check, section 4) |
| 13 | Reproduces from its seed; resumes to the same row | partly | Resumes from a `ckpt6` pickle to the same picks (test). As for every GP planner, runs do not reproduce across CPU models |
| 14 | Each item a test that runs in seconds | partly | 20 tests in `test_bofn7.py` (about 3 minutes together on an idle core, most in seconds); items 11 and 12 are not tests |

### Issue 594's checklist (11 items), for `bofn7`

| # | Item | `bofn7` | Evidence |
|---|---|---|---|
| 1 | Inputs are what was made | passes | As 593's item 5 |
| 2 | Failures end pending work | passes | As 593's item 6; a reprint leaves the pending set when its build is back and tested, or skipped |
| 3 | No accidental repeats | passes (aluminum) | Repeat lots 0.00 in aluminum for every arm in both labs (`paired605`). `bofn7`'s reprints are deliberate (new print settings on a lot in stock) and counted apart. Copper's repeat lots (0.35 to 0.49 in the automated lab, random search 0.14) are the large deposits stalled without `a7.routes`, decided by the old start for every arm |
| 4 | Every result reaches the model; no cap, stale cache, swallowed error, two-row hyperparameters | partly | No cap (test); each node is a `gpbo7` fit (`NodeFit` is `bo7.Fit`: refit at every new row below 8 rows, then at 10 % growth); the baseline cache is rebuilt at every decision. The "made" classifier keeps `gpbo7`'s behavior (a fit error keeps its unfitted state). A row waiting for a parent's reading is counted, not dropped silently |
| 5 | The acquisition is optimized and checked | partly | As 593's item 1 |
| 6 | No leaks | passes | As 593's item 8; no proxy, no prescreen; copper's open node has its own error |
| 7 | Fair against the other arms; crashed seeds count as failures | partly | As 593's item 11; `paired605.py` counts a crashed run as round 7 does (best utility 0) and compares runs that stopped at their deadline at a common day. `bofn7`'s automated seed 0 crashed (out of memory, day 278) and counts so |
| 8 | Search space traced; every bound enforced | passes with round 8's switch | As `gpbo7`: the space is `spaces.py`'s, every limit exact. With round 8's `CU_LIQUIDUS_CAP` (recommended on for every arm) copper's 1,250 °C cap on the open liquidus is a limit of `bofn7`'s search, as of `gpbo7`'s: a copper decision's picks all sit under it (`test_bofn7_copper_decision_meets_the_liquidus_cap`). The paired runs here predate the switch, for every arm |
| 9 | Keeps working to the horizon | fails | The automated lab's seed 0 crashed out of memory at day 278 (section 4): a pruning fallback kept every tested design. Fixed after the runs (`test_bofn7_baseline_is_pruned_alone_when_designs_in_flight_beat_it`), not yet run in a campaign (section 5). Otherwise `bofn7` kept deciding to the end: the automated seed 1 to its deadline (day 255; 1.9 searches a simulated day over its last 60 days), the conventional lab's runs to days 364 and 365 |
| 10 | Targets per seed at tuned settings; no run beats the oracle | fails (the targets, for every arm) | `targets7.py`'s targets; `paired605.py` (round 7's check) flags any run above its seed's oracle. It flags `gpbo7` in the automated lab, seed 1 (0.863 against 0.825), so that seed's oracle is not the best reachable. No `bofn7` run is above its oracle |
| 11 | Departures, each with a one-seed ablation | partly | The network is ablated at frozen points (section 3: the same data, the network against `gpbo7`'s models). No campaign ablation of reuse alone |


## Files

* The planner: [`twin/opt/bofn7.py`](../../../../twin/opt/bofn7.py); copper's open node with its own error:
  [`twin/opt/calphad7.py`](../../../../twin/opt/calphad7.py); tests:
  [`twin/tests/test_bofn7.py`](../../../../twin/tests/test_bofn7.py) (the merged tree's run:
  [`tests_after_merge_cb5d2d6.txt`](tests_after_merge_cb5d2d6.txt); after the pruning fix, 20 tests:
  [`tests_prune_fix.txt`](tests_prune_fix.txt)).
* [`run605.py`](run605.py): one paired run of `bofn7` (or any round 7 arm) with `calphad7` installed, the wall-clock
  deadline (`TWIN605_STOP_AT`) and the frozen-point dumps (`TWIN605_FREEZE`).
* [`paired605.py`](paired605.py) → [`paired/paired605.md`](paired/paired605.md), `paired605.json`, the figures
  `paired605_al.png`, `paired605_cu.png` and `curves605.png`; [`collect605.py`](collect605.py) gathers the runs.
* `paired/runs/`: every run's row and trace (and a stopped run's `stopped.json`), and `queue.json` (each run's status);
  `paired/decisions/`: the planners' decision logs (one record a search, xz), with the first copy of `gpbo7`'s
  automated seed 1 to day 312 kept beside the copy that stands in; `paired/logs/`: every run's log (xz), including the
  `bofn7` runs stopped and restarted at 17:07 and 17:25 UTC (`killed/`, `killed2/`); `paired/freeze/`: the
  frozen-point dumps.
* [`frozen605.py`](frozen605.py) → `frozen/<lab>/frozen605.md` and `.json` (section 3).
* [`cost605.py`](cost605.py) → [`paired/cost605.md`](paired/cost605.md) (section 5).
* [`search605.py`](search605.py) → `search/<lab>/search605.md` and `.json` (section 5).
* [`calphad605.py`](calphad605.py) → [`calphad/calphad605.md`](calphad/calphad605.md) and the invariance check in
  [`calphad/invariance/`](calphad/invariance/) (section 2).

