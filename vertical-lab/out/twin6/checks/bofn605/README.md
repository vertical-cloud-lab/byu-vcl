# Issue 605: BOFN on BoTorch's own models (`bofn7`), paired with GP-BO and random search

<!-- SUMMARY -->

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
qLogNEI + log P(made) − log cost. The baseline and the designs in flight are pruned together with BoTorch's
`prune_inferior_points`, once a decision.

**Powder reuse.** Each pick compares the best new design (`acqopt.optimize`, `gpbo7`'s search over the whole space,
every limit exact) with new print settings on an aluminum lot already in stock (at least 30 g left, its first print
back). A reprint is valued by the same qLogNEI with P(made) = 1 and the cost of what follows a powder ($900). Its
settings are searched with BoTorch's `optimize_acqf_mixed`, one fixed-feature set per lot (its composition and
atomizer settings). Copper has no reuse: a copper lot goes to its small deposit and then into the large one.

**Everything else is `gpbo7`'s:** the old planner's start until three tests, the daily plan, three picks a decision
(each joining `X_pending` before the next), pending work from the engine by design id, refits at every 10 % more rows
with `condition_on_observations` in between, no row cap, the same search over the same space (no prescreen).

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

**Tests:** [`twin/tests/test_bofn7.py`](../../../../twin/tests/test_bofn7.py), 13 tests (listed with the
checklists below).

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

<!-- INVARIANCE -->

## 4. The paired check

<!-- PAIRED -->

## 3. A fair test of the network at frozen points

<!-- FROZEN -->

## 5. Cost and readiness

<!-- COST -->

<!-- CHECKLISTS -->

## Files

<!-- FILES -->
