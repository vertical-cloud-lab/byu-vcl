# GP-BO's GP against SAASBO's SAAS model, on the same data (issue 557)

SAASBO does not clearly beat GP-BO in the finished ORC rows (`../compare_orc.md`), even though aluminum has 23 inputs
and copper 14. This folder compares the two planners' *models* on the same data as a campaign grows. It is offline
analysis on GitHub-hosted runners, with no ORC jobs, and nothing in the engine or the planners was changed. Everything
here is simulated (twin round 6c, tree `8a547b5`).

## The short answer

**SAAS doesn't predict better than GP-BO's GP in any consistent way, and on the same candidate list the two models
pick alike.** SAASBO's own aluminum campaigns do test far more alloys that work than GP-BO's, but that comes from what
each campaign had already found, not from a better model, and it doesn't find the best alloys sooner. The reasons are
in the data, the acquisition and the candidate pool, not in the number of inputs. Everything below is simulated (twin
round 6c) and rests on two seeds per campaign.

- **Prediction.** On RMSE the two models are within about 0.01 of each other at most sizes, on a utility that is
  either 0 or about 0.4 to 0.8, and neither wins consistently. GP's error is lower more often on LOO (SAAS's is lower in only 12 of 26 aluminum comparisons and 1 of 11 copper ones),
  SAAS's slightly more often on aluminum's LOGO (16 of 26, by a median of 0.005). Each model predicts its own campaign's next results a
  little better (on SAASBO's aluminum data SAAS's next-results RMSE is lower in 8 of 10 comparisons, on GP-BO's GP's is lower in 7 of 12), which is no surprise: those are the designs that model chose. SAAS's log predictive density
  is higher more often, because its intervals are wider, except where it collapses onto one input (below). None of
  this depends on the metal or the seed.
- **LOGO against LOO.** They differ a lot. On LOO both models beat predicting the training mean at almost every size;
  on LOGO, where the held-out family is one the model hasn't seen, they are no better than that mean (median RMSE against predicting the training mean, aluminum: LOO 18 % lower for GP and 15 % lower for SAAS, LOGO 2 % lower and the same; copper: LOO 26 % lower for GP and 14 % lower for SAAS, LOGO 2 % higher and 3 % higher).
  Whatever the models learn is about the families they have already tested; none of it carries over to a new family.
- **How many inputs matter.** Over all designs, the oracle's total Sobol index is above 0.05 for 17 of aluminum's 23
  inputs and 10 of copper's 14, and almost all of it is interaction. Near the best alloys, where the campaigns spend
  most of their results, fewer matter: 6 or 7 for aluminum, led by the laser's power, speed and hatch spacing, and 5
  or 6 for copper (the powder feed, nickel, aluminum, iron and the laser's power). Neither model's importances follow
  the oracle's well: from 100 results on, their rank correlation with its indices near the best is 0.00 (GP) and 0.07 (SAAS) for aluminum, 0.41 and 0.16 for copper. GP's
  single fit puts the laser's power or speed first from 50 aluminum results on, but only in seed 0, and SAAS's 16
  draws barely agree with each other.
- **Picks.** On the same candidate list, the two models pick about equally well under every rule tried; where one
  is better, it is on its own campaign's lists. The list decides more than the model: under the planners' own rule
  (EI per dollar against the largest *measured* utility), both models pick alloys with a true utility of 0 at almost
  every aluminum decision on GP-BO's lists, as GP-BO itself did, and a working alloy at 6 or 7 of 10 decisions on
  SAASBO's lists. The rule barely uses the predictions: against an incumbent inflated by noise, EI ranks candidates
  by uncertainty and cost. With EI against the largest posterior mean instead (a noise-aware incumbent), both models'
  picks improve on every aluminum campaign's lists that hold anything to find: GP's include a working alloy at 32 of
  37 decisions instead of 13, SAAS's at 21 of 29 instead of 13. For copper the rule makes little difference.
- **The campaigns.** In ORC's own runs, SAASBO's aluminum campaigns tested alloys with a true utility above 0 at 38 %
  and 62 % of their first 200 results, against 19 % and 2 % for GP-BO's (the event logs). On the same candidate lists,
  though, GP picks working alloys as often as SAAS does: from SAASBO's lists both do, from GP-BO's neither does. Half
  of each list perturbs the campaign's six best *measured* alloys, so a campaign that has found working alloys keeps
  proposing their neighbours. That didn't make SAASBO reach the best alloys sooner: in seed 1 its best stayed at 0.50
  through 200 results, while GP-BO's reached 0.73.
- **Features.** None of the three feature sets clearly helps on LOGO, the check that matters for features. With
  CALPHAD outputs, element properties, or features without the amounts, LOGO's RMSE stays close to that of predicting
  the training mean, as it does with the raw inputs. The most any set did was rescue one GP fit that was worse than the
  mean (aluminum, 100 results: 0.338 raw, 0.279 with element properties, 0.284 for the mean). This rests on one
  campaign per metal. So no feature experiment is proposed; the smallest planner experiment worth running is on the
  acquisition (below).
- **Collapse onto one input.** It happens, and more as data grow. At 400 aluminum results, all 16 SAAS draws in both
  of GP-BO's seeds put a lengthscale of about 1e-5 on a single element (cerium in one seed, lithium in the other) and nothing
  into noise. That fit memorizes the tested designs and knows nothing about new ones. It looks fine on LOO and on the
  next results, which by then are mostly repeats and zeros, and is no better than the training mean on LOGO. Earlier,
  when nearly every result is 0, SAAS collapses onto one irrelevant process input (the atomizer's pour pressure at
  100 results of GP-BO's seed 1, its superheat at 50 results of SAASBO's seed 1), and that fit is badly overconfident
  about the next 25 results (log predictive density −144 and −28, against −4 and −0.5 for GP). Round 6g's bare Cholesky would not have failed on any of these draws.
- **The search.** Neither planner optimizes the acquisition, with gradients or with a genetic algorithm. Each decision
  scores a pool of up to 384 candidates (`policies2.Base2.pool`): 192 Sobol designs, and up to 192 random
  perturbations of the six best *measured* alloys and the soundest parts, some of which are measurement flukes. Issue
  591's genetic algorithm plus gradients hasn't landed, so every pick here comes from that pool. A better search
  would only find the top of the acquisition more precisely; the problem here is which acquisition.
- **Two seeds.** Every campaign here is seeds 0 and 1. Found in both seeds: no consistent winner on prediction, LOGO
  no better than predicting the training mean, SAAS's draws disagreeing, the collapse at 400 aluminum results, the
  planners' rule picking alloys with a true utility of 0 from GP-BO's aluminum lists, the noise-aware incumbent's
  better picks for aluminum (on GP-BO's seed-0 lists and both SAASBO seeds' lists; GP-BO's seed-1 lists hold almost
  nothing to pick), and SAASBO's campaigns testing more working aluminum alloys than GP-BO's. Found in one seed only:
  the collapse onto one process input when nearly every result is 0 (seed 1 of both planners' campaigns), and for
  copper the noise-aware incumbent's better picks. The feature
  sets were tested on one campaign per metal.


## What was done

### The data

The committed event logs (`../../events/r6c_*`) hold each tested alloy's composition and its true utility. They do not
hold the 8 process settings for aluminum (atomizer and LPBF) or the 6 for copper (atomizer and DED). They also do not
hold the utility the planner computed from the lab's measurements, which is what the models are fitted to. So
[`regen.py`](regen.py) reruns a campaign's early years with the round 6c engine and a read-only recorder. Round 6c
runs are prefix-identical, so a shorter rerun gives the same early years. Each recorded row holds what the planner
saw: the encoded design (its 23 or 14 inputs on the unit scale), the design itself, and the measured utility, in
arrival order. At about 10, 25, 50, … results the recorder also keeps the planner's whole candidate list, the designs
in flight, its picks, the incumbent best and every candidate's cost. The recorder wraps `GPBO3.propose`,
`Base2.pool` and `Base2.cost_new`: each wrapper calls the original and then only reads.

`python modelcheck.py verify` checks each rerun against the ORC run's event log ([`results/verify.json`](results/verify.json)):

| rerun | campaign | rows | same order as ORC | first difference | largest composition difference (wt%) |
|---|---|---:|---:|---|---:|
| `r6c_conventional_external_gpbo_generous_s0` | – | – | – | no ORC event log on this tree | – |
| `r6c_conventional_external_saasbo_generous_s1` | flaime_al | 75 | 18 | row 18 | 4.7260 |
| `r6c_conventional_external_saasbo_generous_s1` | onr_cu | 7 | 3 | row 3 | 11.7340 |
| `r6c_vertical_parallel_gpbo_generous_s0` | flaime_al | 636 | 636 | none | 0.0005 |
| `r6c_vertical_parallel_gpbo_generous_s0` | onr_cu | 226 | 58 | row 58 | 0.0005 |
| `r6c_vertical_parallel_gpbo_generous_s1` | flaime_al | 436 | 436 | none | 0.0005 |
| `r6c_vertical_parallel_gpbo_generous_s1` | onr_cu | 226 | 66 | row 66 | 0.0005 |
| `r6c_vertical_parallel_saasbo_generous_s0` | flaime_al | 225 | 21 | row 21 | 7.1370 |
| `r6c_vertical_parallel_saasbo_generous_s0` | onr_cu | 19 | 3 | row 3 | 0.0003 |
| `r6c_vertical_parallel_saasbo_generous_s1` | flaime_al | 226 | 34 | row 34 | 7.0639 |
| `r6c_vertical_parallel_saasbo_generous_s1` | onr_cu | 33 | 1 | row 1 | 0.0005 |

GP-BO's reruns are ORC's runs: the same designs, compositions within the event log's rounding, and the same order,
except that in copper a few pairs of results that arrived within the same hour come the other way round (5 pairs in
seed 0, 1 in seed 1). SAASBO's reruns follow ORC's runs for their first 21 (seed 0) and 34 (seed 1) aluminum results
and then diverge, and the conventional lab's SAASBO rerun for 18 (see Caveats). The conventional lab's GP-BO rows in
`compare_orc.md` are round 6f's, from another tree, so that rerun has no ORC log to match; its data are still the
round 6c engine's.

### The models

Both are fitted as the twin fits them:

- **GP-BO's model** (`twin/opt/gp.py`, `Node`): the targets standardized, then BoTorch's `SingleTaskGP` (an ARD RBF
  kernel, constant mean, Gaussian noise and BoTorch's own `Standardize`), fitted by `fit_gpytorch_mll`.
- **SAASBO's model** (`twin/opt/saas6.py`, `SaasNode`): `SaasFullyBayesianSingleTaskGP` (Matern-5/2 with the SAAS
  half-Cauchy prior on inverse lengthscales). It is sampled with one NUTS chain at BoTorch 0.18.1's defaults: 512
  warm-up steps, then 256 samples thinned to 16, maximum tree depth 6, dense mass matrix.
  `saas6.fit_nuts` also returns the chain's diagnostics (step size, tree depths, leapfrog steps, acceptance,
  divergences, effective sample size, r-hat).

Predictions use the fitted hyperparameters in numpy, as the planners' `TinyGP` and `TinySAAS` do. The kernel is built
from direct differences, and a Cholesky that fails is retried with PR 590's jitter ladder, with every retry recorded.
On held-out rows the numpy posterior matches BoTorch's own to about 1e-9.

### The checks, at each size, for both models

- **LOO-CV**, in closed form at the fitted hyperparameters: for each row, mean y_i − α_i/[K⁻¹]_ii and variance
  1/[K⁻¹]_ii, then the mixture over SAAS's draws. `python modelcheck.py loocheck` checks this shortcut against
  refitting for every point at n = 25: it is optimistic in absolute terms but ranks the two models the same way
  ("LOGO against LOO" below).
- **LOGO-CV**, refitting for every group. A family is the exact set of alloying elements switched on, so repeats of an
  alloy stay in one group. The campaigns' data are lopsided: once a planner finds a family that works, it perturbs it.
  So each of the 7 largest families with at least max(3, n/20) rows is its own group, and every other row goes into one
  group, "other families": the fold that asks about families the model has never seen. If that group would have fewer
  than 3 rows, they join the most similar family (Jaccard similarity of the element sets). At small n, where no family
  is that big, the rows are clustered instead (average linkage on Jaccard distance, at most 8 clusters, none under 3
  rows).
- **The next 25 results**, predicted from the first n.
- **Feature importances**: Ax's `feature_importances` convention (inverse lengthscales; for the fully Bayesian model,
  the inverse of BoTorch's `median_lengthscale`), normalized, and the same for each of SAAS's 16 draws. Ax is not
  installed in the twin's environment, and BoTorch 0.18.1 has no importance function of its own beyond
  `median_lengthscale`, so the script computes the convention directly. Also the Sobol indices of each model's posterior
  mean (what Ax's `SobolSensitivityGPMean` computes), and the oracle's own Sobol indices for comparison.
- **SAAS collapse**: for each draw, the shortest lengthscale and its input, whether it is below 1e-3, and whether round
  6g's bare Cholesky in `TinySAAS._factor` would have failed on that draw (the crash PR 590 fixed).
- **Picks**: at each size where the recorder kept the planner's candidate list, both models pick three, as the planner
  does: the kriging believer for the designs in flight, then expected improvement per dollar, with each pick added at
  its predicted mean before the next. The oracle scores every candidate (`oracle.true_utility` at the design's own
  settings, the mean of 8 draws of the process scatter). Issue 591 found that GP-BO's and SAASBO's in-flight set never
  drops a design that failed on the way, so most of it is stale. The picks are therefore repeated without the designs
  in flight, and under three other rules on the same fits (`python modelcheck.py picks2`):
  - **plug-in:** EI per dollar against the largest posterior mean at the tested designs, a noise-aware incumbent;
  - **log EI:** the planner's incumbent, but log EI minus log cost, which has no clamp (BoTorch's
    `LogExpectedImprovement` helper);
  - **greedy:** the largest posterior mean.

  Issue 591's new search (a genetic algorithm plus gradients) has not landed, so the picks come from the planner's own
  candidate list.

Each check reports RMSE, Spearman's rank correlation, the mean log predictive density, 95 % interval coverage, and the
RMSE on the top-scoring tenth of the rows. The planners only need to find the best alloys, so that last one matters
most.

### Feature sets (offline test, not a planner change)

Each is computed only from what a lab knows before making the alloy:

1. `raw`: the planner's own inputs.
2. `calphad`: raw plus the open-CALPHAD outputs BOFN's networks use (`policies2.BOFN.sim_of`). For aluminum these are
   Kou's cracking index and the liquidus; for copper, the freezing range, β at 900 °C, κ at 700 °C and the liquidus.
   **Shared physics:** the oracle's truth uses the same closed-form solidification model (`thermo.AlSolidification`),
   with the open database's errors in the feature but not in the truth. These features are informative partly
   because the twin's truth is built from the same equations; a real alloy would not be so obliging.
3. `elem`: raw plus composition-weighted element properties, as in Honegumi's featurization tutorial (CBFV with the
   Oliynyk table, on atomic fractions). It keeps the two statistics that depend on the amounts, the weighted average
   and the weighted deviation; range, maximum, minimum and mode depend only on which elements are present. Constant
   and duplicate columns are dropped, leaving 81 of 88 columns for aluminum. CBFV 1.1's `generate_features` fails
   under pandas 3.1 (`TypeError: unhashable type: 'StringArray'`), so `cbfv_features` re-implements its formulas.
   **Shared physics:** none directly; the oracle uses no tabulated element properties.
4. `featonly`: the CALPHAD and element features and the process settings, without the element amounts.

All features are min-max scaled on a fixed reference: 4096 random designs from the space, plus the campaign's own.

## Results

[`report.md`](report.md) has every table: each check at each size, the importances, the picks, the fits'
hyperparameters, collapse, and fit times. [`summary.json`](summary.json) has the same numbers, and its `key_numbers` has
the aggregates quoted here. The raw results are under [`results/`](results).

### Prediction

Campaigns and sizes analysed, raw inputs and the three feature sets: `conventional_gpbo_s0_al` (raw: 10, 25, 50); `conventional_saasbo_s1_al` (raw: 10, 26, 50); `vertical_gpbo_s0_al` (raw: 10, 25, 50, 100, 200, 400); `vertical_gpbo_s1_al` (raw: 10, 25, 50, 100, 200, 400); `vertical_saasbo_s0_al` (raw: 10, 25, 50, 100, 200); `vertical_saasbo_s1_al` (raw: 10, 25, 50, 100, 200); `vertical_gpbo_s0_cu` (raw: 10, 25, 50, 100, 200); `vertical_gpbo_s1_cu` (raw: 10, 25, 50, 100, 200); `vertical_saasbo_s1_cu` (raw: 10, 25); `vertical_gpbo_s0_al` (calphad: 25, 50, 100); `vertical_gpbo_s0_al` (elem: 25, 50, 100); `vertical_gpbo_s0_al` (featonly: 25, 50, 100); `vertical_gpbo_s1_cu` (calphad: 25, 50, 100); `vertical_gpbo_s1_cu` (elem: 25, 50, 100); `vertical_gpbo_s1_cu` (featonly: 25, 50, 100).

![LOO, LOGO and next results by size, aluminum](figures/metrics_al.png)

![LOO, LOGO and next results by size, copper](figures/metrics_cu.png)

How often SAAS beats GP, over every campaign, seed and size where both were fitted (raw inputs):

| campaigns | check | SAAS lower RMSE (median difference) | SAAS higher log predictive density | SAAS higher rank correlation | beats predicting the training mean: GP | SAAS |
|---|---|---|---|---|---|---|
| aluminum, all | LOO | 12/26 (+0.006) | 15/26 | 12/26 | 22/26 (+18%) | 26/26 (+15%) |
| aluminum, all | LOGO | 16/26 (-0.005) | 17/26 | 12/26 | 17/26 (+2%) | 15/26 (+0%) |
| aluminum, all | next 25 | 16/28 (-0.001) | 24/28 | 8/21 | 11/28 (-3%) | 14/28 (+0%) |
| aluminum, GP-BO's campaigns | LOO | 5/12 (+0.006) | 8/12 | 5/12 | 11/12 (+13%) | 12/12 (+8%) |
| aluminum, GP-BO's campaigns | LOGO | 10/12 (-0.006) | 9/12 | 6/12 | 6/12 (+1%) | 7/12 (+0%) |
| aluminum, GP-BO's campaigns | next 25 | 5/12 (+0.002) | 10/12 | 2/7 | 6/12 (-2%) | 6/12 (-2%) |
| aluminum, SAASBO's campaigns | LOO | 4/9 (+0.012) | 4/9 | 4/9 | 7/9 (+20%) | 9/9 (+19%) |
| aluminum, SAASBO's campaigns | LOGO | 4/9 (+0.004) | 6/9 | 3/9 | 7/9 (+3%) | 5/9 (+1%) |
| aluminum, SAASBO's campaigns | next 25 | 8/10 (-0.031) | 9/10 | 4/9 | 3/10 (-6%) | 7/10 (+2%) |
| aluminum, conventional lab, GP-BO | LOO | 1/2 (+0.028) | 1/2 | 1/2 | 1/2 (+28%) | 2/2 (+21%) |
| aluminum, conventional lab, GP-BO | LOGO | 1/2 (+0.001) | 0/2 | 2/2 | 2/2 (+10%) | 2/2 (+13%) |
| aluminum, conventional lab, GP-BO | next 25 | 1/3 (+0.000) | 2/3 | 0/2 | 1/3 (-0%) | 0/3 (-3%) |
| aluminum, conventional lab, SAASBO | LOO | 2/3 (-0.004) | 2/3 | 2/3 | 3/3 (+26%) | 3/3 (+25%) |
| aluminum, conventional lab, SAASBO | LOGO | 1/3 (+0.008) | 2/3 | 1/3 | 2/3 (+1%) | 1/3 (-1%) |
| aluminum, conventional lab, SAASBO | next 25 | 2/3 (-0.001) | 3/3 | 2/3 | 1/3 (-0%) | 1/3 (-10%) |
| aluminum, 10 to 50 results | LOO | 8/16 (+0.007) | 9/16 | 8/16 | 12/16 (+22%) | 16/16 (+20%) |
| aluminum, 10 to 50 results | LOGO | 9/16 (-0.003) | 11/16 | 8/16 | 9/16 (+2%) | 7/16 (-1%) |
| aluminum, 10 to 50 results | next 25 | 10/18 (-0.001) | 15/18 | 6/14 | 4/18 (-7%) | 7/18 (-1%) |
| aluminum, 100 to 400 results | LOO | 4/10 (+0.006) | 6/10 | 4/10 | 10/10 (+16%) | 10/10 (+14%) |
| aluminum, 100 to 400 results | LOGO | 7/10 (-0.006) | 6/10 | 4/10 | 8/10 (+3%) | 8/10 (+2%) |
| aluminum, 100 to 400 results | next 25 | 6/10 (-0.005) | 9/10 | 2/7 | 7/10 (+6%) | 7/10 (+10%) |
| copper, all | LOO | 1/11 (+0.013) | 7/11 | 2/11 | 11/11 (+26%) | 11/11 (+14%) |
| copper, all | LOGO | 3/10 (+0.003) | 10/10 | 3/10 | 4/10 (-2%) | 3/10 (-3%) |
| copper, all | next 25 | 8/12 (-0.008) | 10/12 | 5/11 | 8/12 (+4%) | 8/12 (+5%) |
| copper, GP-BO's campaigns | LOO | 1/10 (+0.011) | 7/10 | 2/10 | 10/10 (+25%) | 10/10 (+14%) |
| copper, GP-BO's campaigns | LOGO | 3/9 (+0.002) | 9/9 | 2/9 | 3/9 (-3%) | 3/9 (-3%) |
| copper, GP-BO's campaigns | next 25 | 7/10 (-0.008) | 8/10 | 4/10 | 7/10 (+4%) | 7/10 (+5%) |
| copper, SAASBO's campaigns | LOO | 0/1 (+0.045) | 0/1 | 0/1 | 1/1 (+33%) | 1/1 (+1%) |
| copper, SAASBO's campaigns | LOGO | 0/1 (+0.031) | 1/1 | 1/1 | 1/1 (+4%) | 0/1 (-16%) |
| copper, SAASBO's campaigns | next 25 | 1/2 (-0.013) | 2/2 | 1/1 | 1/2 (+2%) | 1/2 (+10%) |
| copper, 10 to 50 results | LOO | 0/7 (+0.018) | 5/7 | 1/7 | 7/7 (+33%) | 7/7 (+13%) |
| copper, 10 to 50 results | LOGO | 2/6 (+0.003) | 6/6 | 2/6 | 3/6 (+2%) | 2/6 (-3%) |
| copper, 10 to 50 results | next 25 | 6/8 (-0.010) | 7/8 | 3/7 | 4/8 (+2%) | 5/8 (+5%) |
| copper, 100 to 200 results | LOO | 1/4 (+0.006) | 2/4 | 1/4 | 4/4 (+14%) | 4/4 (+16%) |
| copper, 100 to 200 results | LOGO | 1/4 (+0.004) | 4/4 | 1/4 | 1/4 (-5%) | 1/4 (-5%) |
| copper, 100 to 200 results | next 25 | 2/4 (+0.001) | 3/4 | 2/4 | 4/4 (+9%) | 3/4 (+9%) |

Each cell counts (campaign, size) pairs; ties and checks whose targets are all equal (the conventional lab's first 10 results are all 0) are left out. The median difference is SAAS's RMSE minus GP's. "Beats predicting the training mean": the RMSE is below that of predicting the mean of the rows the model was trained on, with the median skill (1 − RMSE / that RMSE) in brackets.

The parity plots (each campaign has one, in [`figures/`](figures)) show why the numbers are so close. The measured
utility is 0 or about 0.4 to 0.8, with almost nothing between. Both models predict 0.1 to 0.4 for the nonzero rows and
put the top tenth well below the diagonal. On LOGO, both predict about 0 for most nonzero rows of a family they haven't
seen.

![Parity, aluminum, GP-BO seed 1](figures/parity_vertical_gpbo_s1_al.png)

![Parity, copper, GP-BO seed 1](figures/parity_vertical_gpbo_s1_cu.png)

![Parity, aluminum, SAASBO seed 1](figures/parity_vertical_saasbo_s1_al.png)

SAASBO's own campaigns have many more nonzero results (seed 1 above), and the picture is the same: both models pull
the nonzero rows down toward 0.1 to 0.5, and on LOGO predict about 0 for most of them.

### LOGO against LOO

LOO asks about a design whose family the model has seen, usually with near-repeats of the same alloy in the
training set. LOGO asks about a family it hasn't seen. For aluminum, LOO's RMSE is a median 18 % lower than predicting the training mean for GP and 15 % lower for SAAS, and they beat the mean in 22 and 26 of 26 comparisons. LOGO's is 2 % lower for GP and the same for SAAS, and they beat the mean in 17 and 15 of 26. For copper, LOO's RMSE is a median 26 % lower than predicting the training mean for GP and 14 % lower for SAAS, and they beat the mean in 11 and 11 of 11 comparisons. LOGO's is 2 % higher for GP and 3 % higher for SAAS, and they beat the mean in 4 and 3 of 10.

The LOGO table by fold (`report.md`, "LOGO-CV by fold") splits this further. On a held-out large family, both models
are about as far off as a constant at the family's own mean would be (RMSE close to the family's sd), so they get the
level roughly right and nothing within the family. On the "other families" fold (every small family at once, the
closest thing to a new region of the space), neither is consistently better than that constant either.

Two smaller points:

- **The LOO shortcut is optimistic, for both models, but ranks them the same way.** Closed-form LOO at the fitted
  hyperparameters keeps the held-out row's influence on the hyperparameters. Against refitting for every point at 25
  results of GP-BO's seed 0 (`report.md`, "LOO shortcut"), its RMSE is 10 % to 45 % lower: aluminum GP 0.295 against
  0.333 refitted and SAAS 0.290 against 0.320; copper GP 0.099 against 0.143 and SAAS 0.112 against 0.146. Which
  model is better doesn't change (SAAS for that aluminum set, GP for that copper set), so the shortcut is fine for
  comparing the two, not for the absolute error.
- **LOGO at fixed hyperparameters** (`lgofixed`, block deletion from the main fit) is optimistic too, in all 75
  comparisons. From 100 results on, its RMSE is a median 16 % below the refitted one for GP and 9 % below for SAAS
  (at 100 aluminum results of GP-BO's seed 0: GP 0.258 against 0.338, SAAS 0.272 against 0.283). The LOGO numbers in
  this folder are all refitted.

### Importances

![Importances against the oracle's Sobol indices, aluminum](figures/importance_al.png)

![Importances against the oracle's Sobol indices, copper](figures/importance_cu.png)

Ax's importances are inverse lengthscales, normalized. When a fit puts most of the variance into noise, all its
lengthscales are long and the normalized importances come out flat, so "inputs holding 90 % of the importance" is
about 20 of 23 for either model most of the time, and says little. The number of inputs with a lengthscale below 1
(the utility varies within the input's range) says more. GP's fits switch on 0 to 17 of aluminum's inputs. Of SAAS's
448 aluminum draws, 84 switch on none (the noise mode), 130 one or two (collapse onto one input), 148 twenty or more
(the short-lengthscale mode), and only 49 the 3 to 9 that its prior favors.

Against the oracle, the models' rankings agree with its total Sobol indices poorly or not at all, over all designs or
near the best: from 100 results on, the median rank correlation between a model's importances and the oracle's total indices near the best is 0.00 for GP and 0.07 for SAAS on aluminum, and 0.41 and 0.16 on copper; against the indices over all designs, 0.17 and 0.12, and 0.49 and 0.21. Only GP's copper ranking agrees moderately. The Sobol indices of the models' own posterior means agree no better. GP's ranking settles somewhat
(rank correlation 0.35 to 0.56 from one size to the next in seed 0), and in seed 0, from 50 aluminum results on, it
puts the laser's power or speed first, as the oracle does near the best. SAAS's doesn't settle (−0.18 to 0.45 between sizes in seed 0, −0.25 to 0.21 in seed 1), and its
own 16 draws disagree: the median rank correlation between two draws' importances is 0.07 for aluminum and 0.11 for copper, and the 16 draws of one fit rank a median of 9 (aluminum) and 6 (copper) different inputs first. The figure below shows each draw's importances at each size.

![SAAS's 16 draws](figures/draws_vertical_gpbo_s0_al.png)

![Inputs that matter, by size](figures/ninputs.png)

### Collapse

All 16 draws of a main fit went below a lengthscale of 1e-3 three times. At 400 aluminum results, in both of GP-BO's
seeds, all 16 put a lengthscale of about 1e-5 (on the unit scale) on one element, cerium in seed 0 and lithium in
seed 1, and put no variance into noise; every LOGO fold's draws did the same in seed 0, and a third of them in seed
1. At 50 results of SAASBO's seed 1, all 16 did so on the atomizer's superheat. A few LOGO folds' draws went below
1e-3 in five other fits. Round 6g's bare Cholesky would still not have failed on any of these draws, and no jitter
retry was needed.
Over 40 main fits (640 draws) and their LOGO folds (2432 draws): 48 and 124 draws below 1e-3, 0 and 0 bare-Cholesky failures, and 0 jitter retries.

A lengthscale of 1e-5 on an element whose amount differs from design to design makes each tested design its own
island. The fit then reproduces the designs it was trained on exactly and gives any new design the prior mean and
sd. It has stopped modelling the utility. Whether that hurts depends on the check:

- **LOO and the next results** don't show it, because at that stage many results repeat an earlier design and nearly
  all measure 0. In seed 0, 63 % of the results between 300 and 400 and 88 % of those between 400 and 500 re-test an
  earlier design (EI at its clamp picks the cheapest candidate, and a design whose powder exists is cheapest). The
  collapsed fit predicts those repeats exactly: its log predictive density on the next 25 results is 5.2 against
  GP's 0.8.
- **LOGO** does: there it is no better than predicting the training mean (RMSE 0.192 and 0.270, against 0.219 and
  0.300).

Collapse onto one input shows up earlier too, whenever nearly every result is 0. In GP-BO's seed 1, 15 of 16 draws
single out cerium at 10 results (90 % of the rows are 0), and all 16 single out the atomizer's pour pressure at 100
results (92 % are 0). In SAASBO's seed 1, all 16 single out the superheat at 50 results (88 % are 0), and that fit's
log predictive density on the next 25 results is −28, against −0.5 for GP. That fit describes the past well (LOO RMSE 0.086 against GP's 0.105) and the
future badly: on the next 25 results its log predictive density is −144, against −4.1 for GP, because it is
confident about an input that doesn't matter (the oracle's total Sobol index for pour pressure is 0.009 over all
designs and 0 near each of the three best alloys).

| campaign | n | share of results at 0 | SAAS draws on one input (which) | draws with a lengthscale < 0.01 | next 25: log predictive density, GP / SAAS |
|---|---:|---:|---|---:|---|
| `conventional_gpbo_s0_al` | 10 | 1.00 | 0/16 | 0 | -96.82 / -93.82 |
| `conventional_gpbo_s0_al` | 25 | 0.96 | 16/16 (Cr (15), P_W (1)) | 5 | -3.04 / -18.42 |
| `conventional_gpbo_s0_al` | 50 | 0.76 | 0/16 | 0 | -3.22 / -0.49 |
| `conventional_saasbo_s1_al` | 10 | 0.80 | 15/16 (Ti (11), Zn (2), amplitude (1), h_um (1)) | 0 | -2.52 / -0.22 |
| `conventional_saasbo_s1_al` | 26 | 0.65 | 3/16 (Li (2), amplitude (1)) | 1 | -7.98 / -0.35 |
| `conventional_saasbo_s1_al` | 50 | 0.64 | 1/16 (Li (1)) | 2 | -0.20 / -0.16 |
| `vertical_gpbo_s0_al` | 10 | 0.60 | 1/16 (Cr (1)) | 0 | -13.35 / -1.11 |
| `vertical_gpbo_s0_al` | 25 | 0.68 | 1/16 (t_um (1)) | 3 | -0.12 / -0.17 |
| `vertical_gpbo_s0_al` | 50 | 0.74 | 0/16 | 0 | -1.13 / -0.12 |
| `vertical_gpbo_s0_al` | 100 | 0.66 | 0/16 | 0 | -0.20 / -0.14 |
| `vertical_gpbo_s0_al` | 200 | 0.70 | 0/16 | 0 | 0.33 / 0.38 |
| `vertical_gpbo_s0_al` | 400 | 0.85 | 16/16 (Ce (16)) | 16 | 0.82 / 5.22 |
| `vertical_gpbo_s1_al` | 10 | 0.90 | 15/16 (Ce (15)) | 0 | -48.48 / -10.19 |
| `vertical_gpbo_s1_al` | 25 | 0.84 | 3/16 (amplitude (2), t_um (1)) | 1 | 0.53 / 0.55 |
| `vertical_gpbo_s1_al` | 50 | 0.92 | 2/16 (t_um (2)) | 7 | 1.12 / 5.15 |
| `vertical_gpbo_s1_al` | 100 | 0.92 | 16/16 (pour_mbar (16)) | 15 | -4.06 / -144.23 |
| `vertical_gpbo_s1_al` | 200 | 0.77 | 1/16 (v_mm_s (1)) | 3 | -0.60 / -0.55 |
| `vertical_gpbo_s1_al` | 400 | 0.81 | 16/16 (Li (16)) | 16 | 0.61 / 4.95 |
| `vertical_saasbo_s0_al` | 10 | 0.80 | 4/16 (Zr (2), T0_C (2)) | 0 | -2.43 / -0.55 |
| `vertical_saasbo_s0_al` | 25 | 0.68 | 1/16 (P_W (1)) | 0 | -3.54 / -0.40 |
| `vertical_saasbo_s0_al` | 50 | 0.64 | 1/16 (P_W (1)) | 0 | -1.14 / -0.49 |
| `vertical_saasbo_s0_al` | 100 | 0.52 | 0/16 | 0 | -0.40 / -0.25 |
| `vertical_saasbo_s0_al` | 200 | 0.53 | 0/16 | 0 | -0.34 / -0.34 |
| `vertical_saasbo_s1_al` | 10 | 1.00 | 0/16 | 0 | -96.76 / -93.91 |
| `vertical_saasbo_s1_al` | 25 | 0.88 | 13/16 (v_mm_s (7), t_um (6)) | 8 | 0.38 / 0.89 |
| `vertical_saasbo_s1_al` | 50 | 0.88 | 16/16 (superheat_K (16)) | 16 | -0.46 / -28.49 |
| `vertical_saasbo_s1_al` | 100 | 0.75 | 3/16 (superheat_K (3)) | 5 | -8.20 / -1.03 |
| `vertical_saasbo_s1_al` | 200 | 0.65 | 3/16 (Sc (1), Cu (1), Fe (1)) | 1 | -0.92 / -0.76 |
| `vertical_gpbo_s0_cu` | 10 | 0.70 | 0/16 | 0 | 0.65 / 0.68 |
| `vertical_gpbo_s0_cu` | 25 | 0.84 | 6/16 (Ni (5), Mn (1)) | 0 | -2.35 / -0.24 |
| `vertical_gpbo_s0_cu` | 50 | 0.72 | 13/16 (Al (13)) | 0 | -6.75 / -1.62 |
| `vertical_gpbo_s0_cu` | 100 | 0.51 | 2/16 (P_W (2)) | 0 | -0.27 / -0.05 |
| `vertical_gpbo_s0_cu` | 200 | 0.42 | 0/16 | 0 | -0.14 / -0.09 |
| `vertical_gpbo_s1_cu` | 10 | 0.90 | 16/16 (Cr (16)) | 0 | -73.75 / -94.72 |
| `vertical_gpbo_s1_cu` | 25 | 0.76 | 3/16 (P_W (2), Cr (1)) | 0 | 0.54 / 0.57 |
| `vertical_gpbo_s1_cu` | 50 | 0.80 | 3/16 (Mn (2), Ni (1)) | 0 | -0.55 / 0.00 |
| `vertical_gpbo_s1_cu` | 100 | 0.76 | 2/16 (amplitude (1), v_mm_min (1)) | 1 | -0.30 / -0.26 |
| `vertical_gpbo_s1_cu` | 200 | 0.66 | 1/16 (Si (1)) | 0 | -0.04 / -0.08 |
| `vertical_saasbo_s1_cu` | 10 | 1.00 | 0/16 | 0 | -104.96 / -103.51 |
| `vertical_saasbo_s1_cu` | 25 | 0.88 | 2/16 (v_mm_min (1), Mn (1)) | 0 | 2.81 / 3.00 |

### Picks

![Picks on the same candidate lists](figures/picks.png)

At every 25 results, up to 400 for GP and 200 for SAAS, both models pick three designs from the candidate list the
planner had at that decision, under the planner's rule and the three others (`python modelcheck.py picksall`). The
oracle scores every candidate. The figure shows the analysed sizes. The table counts the decisions at which at least
one of a model's three picks has a true utility above 0, with the picks' mean true utility in brackets (`report.md`,
"Picks at every 25 results, by campaign"). SAAS's picks stop at 200 results, so GP's are also shown at the same
decisions.

| campaign | model | decisions | best on the list (mean) | the planner's own picks | planner's rule | plug-in | log EI | greedy |
|---|---|---:|---:|---|---|---|---|---|
| `conventional_gpbo_s0_al` | GP | 4 | 0.74 | 2/4 (0.18) | 2/4 (0.18) | 3/4 (0.24) | 2/4 (0.18) | 2/4 (0.30) |
| `conventional_saasbo_s1_al` | GP | 4 | 0.68 | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 0/4 (0.00) | 1/4 (0.04) |
| `vertical_gpbo_s0_al` | GP | 17 | 0.73 | 0/17 (0.00) | 1/17 (0.01) | 14/17 (0.27) | 1/17 (0.01) | 15/17 (0.31) |
| `vertical_gpbo_s0_al` | GP, at SAAS's decisions | 9 | 0.71 | 0/9 (0.00) | 1/9 (0.02) | 7/9 (0.25) | 1/9 (0.02) | 8/9 (0.32) |
| `vertical_gpbo_s0_al` | SAAS | 9 | 0.71 | 0/9 (0.00) | 0/9 (0.00) | 3/9 (0.14) | 0/9 (0.00) | 8/9 (0.26) |
| `vertical_gpbo_s1_al` | GP | 17 | 0.71 | 0/17 (0.00) | 1/17 (0.01) | 3/17 (0.04) | 2/17 (0.02) | 3/17 (0.04) |
| `vertical_gpbo_s1_al` | GP, at SAAS's decisions | 9 | 0.68 | 0/9 (0.00) | 0/9 (0.00) | 0/9 (0.00) | 1/9 (0.01) | 0/9 (0.00) |
| `vertical_gpbo_s1_al` | SAAS | 9 | 0.68 | 0/9 (0.00) | 1/9 (0.02) | 1/9 (0.02) | 1/9 (0.02) | 1/9 (0.02) |
| `vertical_saasbo_s0_al` | GP | 10 | 0.79 | 8/10 (0.47) | 6/10 (0.22) | 9/10 (0.41) | 6/10 (0.22) | 9/10 (0.41) |
| `vertical_saasbo_s0_al` | SAAS | 10 | 0.79 | 8/10 (0.47) | 6/10 (0.35) | 10/10 (0.52) | 6/10 (0.35) | 10/10 (0.55) |
| `vertical_saasbo_s1_al` | GP | 10 | 0.68 | 5/10 (0.26) | 6/10 (0.26) | 9/10 (0.45) | 6/10 (0.26) | 8/10 (0.43) |
| `vertical_saasbo_s1_al` | SAAS | 10 | 0.68 | 5/10 (0.26) | 7/10 (0.28) | 8/10 (0.42) | 7/10 (0.28) | 8/10 (0.37) |
| `vertical_gpbo_s0_cu` | GP | 8 | 0.70 | 5/8 (0.34) | 4/8 (0.33) | 6/8 (0.47) | 4/8 (0.33) | 6/8 (0.44) |
| `vertical_gpbo_s0_cu` | SAAS | 8 | 0.70 | 5/8 (0.34) | 5/8 (0.37) | 6/8 (0.43) | 5/8 (0.37) | 6/8 (0.49) |
| `vertical_gpbo_s1_cu` | GP | 10 | 0.72 | 6/10 (0.18) | 6/10 (0.18) | 4/10 (0.13) | 6/10 (0.18) | 4/10 (0.15) |
| `vertical_gpbo_s1_cu` | GP, at SAAS's decisions | 9 | 0.71 | 5/9 (0.17) | 5/9 (0.17) | 4/9 (0.15) | 5/9 (0.17) | 4/9 (0.16) |
| `vertical_gpbo_s1_cu` | SAAS | 9 | 0.71 | 5/9 (0.17) | 5/9 (0.13) | 4/9 (0.14) | 5/9 (0.14) | 4/9 (0.13) |
| `vertical_saasbo_s1_cu` | GP | 2 | 0.71 | 1/2 (0.06) | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | 1/2 (0.10) |
| `vertical_saasbo_s1_cu` | SAAS | 2 | 0.71 | 1/2 (0.06) | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) | 0/2 (0.00) |

Under the planner's rule, GP's and SAAS's picks are about as good as each other on every campaign's lists, and
about as good as the planner's own: almost no working alloys on GP-BO's aluminum lists, and a working alloy at about
half the decisions or more on SAASBO's aluminum lists and on copper's. Each model does a little better on its own
campaign's lists (GP on GP-BO's seed 0, SAAS on SAASBO's seed 0), as on the next-results check. The noise-aware
incumbent (plug-in) helps both models on the three aluminum campaigns with anything on their lists: GP's mean true
utility goes from 0.01 to 0.27 on GP-BO's seed 0, 0.22 to 0.41 and 0.26 to 0.45 on SAASBO's; SAAS's from 0.00 to
0.14, 0.35 to 0.52 and 0.28 to 0.42. Picking the largest posterior mean (greedy) does about as well. For copper, the
plug-in helps in seed 0 (GP 0.33 to 0.47) and not in seed 1. Removing the clamp alone (log EI against the measured
incumbent) changes nothing.

So better predictions don't lead to better picks under the planners' rule, because the rule doesn't use them: EI
against an incumbent inflated by noise ranks candidates by uncertainty and cost. With a noise-aware incumbent, both
models' picks improve, and neither model is consistently better than the other.

### Feature sets

![LOGO RMSE by feature set](figures/features_logo_rmse.png)

LOGO RMSE at 25, 50 and 100 results, GP / SAAS, against predicting the training mean (aluminum: GP-BO's seed 0;
copper: seed 1):

| campaign | n | training mean | raw | calphad | elem | featonly |
|---|---:|---:|---|---|---|---|
| `vertical_gpbo_s0_al` | 25 | 0.329 | 0.319 / 0.302 | 0.320 / 0.300 | 0.345 / 0.304 | 0.351 / 0.335 |
| `vertical_gpbo_s0_al` | 50 | 0.279 | 0.289 / 0.284 | 0.289 / 0.294 | 0.300 / 0.282 | 0.307 / 0.277 |
| `vertical_gpbo_s0_al` | 100 | 0.284 | 0.338 / 0.283 | 0.325 / 0.282 | 0.279 / 0.300 | 0.284 / 0.305 |
| `vertical_gpbo_s1_cu` | 25 | 0.157 | 0.179 / 0.163 | 0.172 / 0.164 | 0.160 / 0.158 | 0.158 / 0.152 |
| `vertical_gpbo_s1_cu` | 50 | 0.154 | 0.154 / 0.158 | 0.154 / 0.156 | 0.157 / 0.153 | 0.156 / 0.154 |
| `vertical_gpbo_s1_cu` | 100 | 0.229 | 0.243 / 0.245 | 0.252 / 0.239 | 0.225 / 0.243 | 0.230 / 0.241 |

Every set stays close to the training mean, as the raw inputs do. The CALPHAD outputs change almost nothing: the
oracle's own physics is in them, but behind the same measured gate. The element properties and the set without
amounts move GP's error by up to 0.06, in both directions, and SAAS's by less. The log predictive densities
(`figures/features_logo_lpd.png`) tell the same story.

### What the models are fitting

![Measured utility against the truth](figures/truth.png)

The oracle scores every row's design at its own settings (`python modelcheck.py truth`).
The planners fit the measured utility, so this is the ceiling on what any model of it can learn about the truth.

| campaign | rows | r | true utility 0 | measured above 0, true 0 | measured 0, true above 0 |
|---|---:|---:|---:|---:|---:|
| `conventional_gpbo_s0_al` | 75 | 0.41 | 48 (64 %) | 8 | 12 |
| `conventional_saasbo_s1_al` | 75 | -0.13 | 72 (96 %) | 22 | 3 |
| `vertical_gpbo_s0_al` | 636 | 0.56 | 551 (87 %) | 50 | 30 |
| `vertical_gpbo_s1_al` | 436 | 0.16 | 424 (97 %) | 68 | 6 |
| `vertical_saasbo_s0_al` | 225 | 0.39 | 116 (52 %) | 34 | 37 |
| `vertical_saasbo_s1_al` | 226 | 0.53 | 98 (43 %) | 9 | 56 |
| `conventional_gpbo_s0_cu` | 6 | 0.02 | 4 (67 %) | 1 | 1 |
| `conventional_saasbo_s1_cu` | 7 | 0.25 | 6 (86 %) | 2 | 0 |
| `vertical_gpbo_s0_cu` | 226 | 0.60 | 87 (38 %) | 20 | 28 |
| `vertical_gpbo_s1_cu` | 226 | 0.35 | 171 (76 %) | 41 | 21 |
| `vertical_saasbo_s0_cu` | 19 | 0.39 | 18 (95 %) | 4 | 0 |
| `vertical_saasbo_s1_cu` | 33 | 0.46 | 32 (97 %) | 3 | 0 |

Repeated designs report the same measured utility, so the campaigns' repeats carry no information about the noise.

## Why SAASBO doesn't beat GP-BO here

Five reasons, in the order they matter.

**1. Most of what the models fit is noise at a gate.** The planners fit the utility computed from the lab's own
measurements. It is 0 unless the part measures dense enough (0.995 for aluminum, 0.99 for copper) and crack-free, and
about 0.4 to 0.8 otherwise. The gate is measured with error, so near it the same design can measure 0 or about 0.6.
Against the oracle's expected utility of the same designs (the mean of 8 draws of the
process scatter), the measured utility correlates at r = −0.13 to 0.56 for aluminum (6 campaigns) and 0.35 to 0.60 for copper (2; campaigns with at least 50 results). The engine's own true utility for each part it made (the event log's `u_true`) agrees with the oracle at
r = 0.97, so the disagreement comes from the measurement, not from the scoring. Faced with this, each fit takes one of
two readings of the data:

- most of the variance is noise (a noise share of 0.6 to 0.86, in 16 of GP's 40 fits on the raw inputs and 8 of
  SAAS's), with no short lengthscales;
- almost none of it is noise, and a few inputs get very short lengthscales that fit the nonzero rows one by one.

Both models switch between the two from one size to the next, which is why neither one's importances settle
(`report.md`, "What the fits say about the data").

**2. The utility isn't sparse in the way SAAS assumes.** SAAS's prior says that a few inputs matter and the rest
don't. Over all designs, the oracle disagrees: 17 of aluminum's 23 inputs and 10 of copper's 14 have a total Sobol
index above 0.05. Almost all of it is interaction (the first-order indices sum to 0.07 for aluminum and 0.28 for
copper), because any element can push a design across a gate. Near the best alloys, the oracle is sparser: 6 or 7
inputs for aluminum, led by the laser's power, speed and hatch spacing, and 5 or 6 for copper. But that structure
sits under the gate's noise. SAAS's posterior then has the same two modes as above, and one NUTS chain mixes between
them poorly (r-hat up to 1.51). Its 16 draws barely agree with each other: the median rank correlation between two draws'
importances is 0.07 for aluminum and 0.11 for copper, and the draws rank a median of 9 (aluminum) and 6 (copper) different inputs first. GP's single fit, by contrast, finds the
laser's power and speed by 50 to 100 aluminum results in seed 0.

**3. The acquisition decides the picks, not the model.** GP-BO and SAASBO both pick by expected improvement per dollar
over the largest *measured* utility so far. The noise inflates that incumbent: for GP-BO's seed 0, aluminum, it is
0.906 measured against 0.742 true. Against an incumbent that high, EI ranks candidates by their uncertainty and their
cost, not by their predicted value. Once most candidates' EI is at its 1e-12 clamp, EI per dollar just takes the
cheapest. Among GP-BO's aluminum decisions, the share at the clamp is 100 % (seed 0, 200 to 400 results), 44 % (seed 0, 400 results on), 71 % (seed 1, 200 to 400 results), 99 % (seed 1, 400 results on). On GP-BO's aluminum candidate lists,
both models' picks under this rule are almost all alloys with a true utility of 0, and so were the planner's own.
The two other rules show where the problem is:

- **A noise-aware incumbent** (EI against the largest posterior mean at the tested designs): on the three aluminum
  campaigns' lists with anything to find, GP's picks include a working alloy at 32 of 37 decisions instead of 13, and
  SAAS's at 21 of 29 instead of 13. On GP-BO's seed-0 lists alone, GP's go from 1 of 17 to 14 of 17 (mean true
  utility 0.27, where the best candidate on the list averages 0.73).
- **Log EI per dollar, against the same measured incumbent** (BoTorch's `LogExpectedImprovement`, which has no
  clamp): still almost all 0. Removing the clamp alone doesn't help; the inflated incumbent is the problem.

The kriging believer adds to it. Issue 591 found that the in-flight set never drops a design that failed on the way,
so 100 to 1,300 stale rows sit in the model at their predicted mean, shrinking its uncertainty further.

**4. SAASBO's campaigns test more working alloys, but don't find better ones sooner.** In ORC's own runs, SAASBO's
aluminum campaigns tested far more alloys with a true utility above 0 than GP-BO's. Both planners start from the same
six designs and split at the seventh. From the event logs alone (`python modelcheck.py orclogs`,
[`results/orc_logs.json`](results/orc_logs.json)):

| ORC run (automated lab) | metal | true utility > 0, first 50 / 100 / 200 results | distinct designs > 0, first 200 | repeats, results 26 to 400 | best true utility after 50 / 100 / 200 results (day of the 200th) |
|---|---|---|---:|---:|---|
| GP-BO seed 0 | aluminum | 4 % / 7 % / 19 % | 38 | 23 % | 0.67 / 0.67 / 0.74 (day 412) |
| GP-BO seed 0 | copper | 24 % / 56 % / 68 % | 135 | 1 % | 0.66 / 0.69 / 0.70 (day 798) |
| GP-BO seed 1 | aluminum | 2 % / 1 % / 2 % | 3 | 10 % | 0.41 / 0.41 / 0.73 (day 301) |
| GP-BO seed 1 | copper | 8 % / 26 % / 28 % | 55 | 38 % | 0.53 / 0.71 / 0.73 (day 712) |
| SAASBO seed 0 | aluminum | 48 % / 55 % / 38 % | 77 | 4 % | 0.76 / 0.78 / 0.78 (day 472) |
| SAASBO seed 0 | copper | 18 % / 36 % / 44 % | 59 | 54 % | 0.70 / 0.70 / 0.70 (day 759) |
| SAASBO seed 1 | aluminum | 40 % / 58 % / 62 % | 125 | 0 % | 0.45 / 0.50 / 0.50 (day 333) |
| SAASBO seed 1 | copper | 8 % / 33 % / 45 % | 90 | 3 % | 0.53 / 0.70 / 0.72 (day 659) |

On the same candidate lists, the models pick alike. Under the planners' rule, GP's picks include a working alloy at 12 of 20 decisions on SAASBO's aluminum lists and SAAS's at 13 of 20; on GP-BO's lists, at 1 of 18 each (at the decisions both were run at). So the difference is in the lists, and each
campaign builds its own. Half of each pool perturbs the six best *measured* alloys, so a campaign that has found
working alloys keeps proposing their neighbours, and one whose best measurements are flukes keeps proposing zeros.
GP-BO's aluminum campaigns also re-test earlier designs once EI is at its clamp (the cheapest candidate is an alloy
whose powder exists); SAASBO's hardly ever do. Both SAASBO seeds got their head start and neither GP-BO seed did, but
two seeds per planner can't say whether that is systematic. Either way, it didn't reach the targets sooner, because
the targets reward the best alloy. In seed 1, SAASBO kept testing a family that works moderately (best 0.50 through
200 results) while GP-BO, mostly testing zeros, found a 0.73. Copper shows no consistent difference.

**5. In GP-BO's seed 1 the data hold almost nothing to find.** Of seed 1's first 436 aluminum results, 424 (97 %) have a true
utility of 0, and 68 of those measured above 0. Its candidate lists at 100 and 200 results are 97 % to 98 % true
zeros. Over its 17 decisions to 400 results, no model under any rule picked a working alloy at more than
3 of them.

So the two planners' campaigns differ through what they happened to find in their first results, which then shapes
their candidate pools, through their suggestion times and through chance, not through the model's accuracy. In the
ORC rows, SAASBO switched to the default GP only after about 900 aluminum results, so the
comparison above covers SAAS against GP for the whole period that matters. Over five years in the automated lab,
SAASBO also waited 204 h for suggestions against GP-BO's 49 h.

## Proposals (not started)

### The smallest planner experiment: a noise-aware incumbent

No feature set clearly helps (above), so no feature experiment is proposed. What the offline checks point at is the
incumbent. On the same candidate lists and the same fits, switching EI's incumbent from the largest measured value
to the largest posterior mean raises the share of decisions with a working pick on every aluminum campaign's lists
that hold anything to find, for both models: GP's from 13 to 32 of 37 decisions, SAAS's from 13 to 21 of 29. Removing
EI's clamp alone (log EI per dollar) does not help. For copper it helped in seed 0 only. Picks on fixed lists are not
a campaign, though: a better pick changes the next list. The experiment is what would show whether it reaches the
targets sooner.

- **Change:** in `policies3.GPBO3`, compute EI against the largest posterior mean at the tested designs instead of
  `y.max()`, and leave everything else alone (EI per dollar, the kriging believer, the pool). BoTorch's
  `qLogNoisyExpectedImprovement` is the principled version of the same idea, but it also changes the clamp, the batch
  rule and the cost; the plug-in incumbent is one line.
- **Design:** GP-BO against GP-BO with the plug-in incumbent, automated lab, `generous`, paired seeds 0 to 3. Run the
  first 800 days, which covers T1 to T3 for both metals in the ORC rows (days 217 to 464). Compare the day each target
  is first reached and the best true utility at 1 and 2 years, as `compare_orc.md` does.
- **Cost:** the baseline arm exists already (ORC's rows for seeds 0 to 3, and this folder's reruns). A GP-BO
  campaign's first 800 days took 0.9 to 1.3 CPU-hours here (seed 1 to day 805: 3,272 CPU-seconds; seed 0 to day 836:
  4,634), and the new arm should cost about the same: 4 to 5 CPU-hours for four seeds, or about 1.5 hours on one
  4-core hosted runner. Five full
  years on ORC would be four runs of 22 to 52 hours each (GP-BO's seeds 0 and 1 took 78,600 and 187,000 s).
- **Confound to remove first:** issue 591's stale in-flight designs. If its fix lands before this runs, run both arms
  with it.

### Running these checks inside a planner

Every 25 new results, before the next acquisition, a planner could run the following. The costs are CPU time on one
core of the runner, from the fits above (`report.md`, "Fit times").

1. **Score its own past predictions.** Each decision already computes the posterior mean and sd at the designs it
   picks. Log them, and score them when the results arrive (RMSE, log predictive density, coverage, rank
   correlation): the next-results check, at no cost.
2. **LOO at the current hyperparameters** (closed form): well under a second for GP; about a second for SAAS at 400
   results (one n × n inverse per draw). The shortcut agrees with refitting for every point (`report.md`, "LOO
   shortcut").
3. **LOGO.** GP: refit for every group, 8 folds of under a second each. The version at fixed hyperparameters is
   optimistic, because the lengthscales were fitted with the held-out family included (RMSE a median 16 % below
   refitting, from 100 results on). SAAS: the closed-form version at fixed hyperparameters (`Post.lgo`, block
   deletion) is less optimistic (a median 9 %) and costs about nothing, so run it at every check to follow the trend,
   and refit 8 NUTS chains only every 100 results for the real number. A chain took a median of 26 CPU-seconds at 100 results, 46 at 200 and 166 at
   400, so a refit check costs about 3.5, 6 and 22 CPU-minutes at those sizes.
4. **Importances:** the lengthscales, at no cost. The Sobol indices of the posterior mean take a few seconds.
5. **What to act on:**
   - coverage far from 95 %;
   - a LOGO RMSE no better than predicting the training mean (the model knows nothing about unseen families);
   - SAAS draws that disagree with each other (median pairwise rank correlation of importances below 0.2);
   - one input holding over half of the importance in most draws (collapse);
   - EI at its clamp for most of the last 25 decisions (the planner is choosing by cost alone);
   - an incumbent well above the largest posterior mean (the measured best is probably noise).

A five-year automated campaign makes about 1,630 to 2,080 aluminum and 610 to 930 copper results (GP-BO's ORC event
logs, seeds 0 and 1), so about 90 to 120 checks. For GP, a check with LOGO refitted is under 30 CPU-seconds up to
400 results (a fit took 3.4 s at 400), and GP-BO caps its training set at 600 rows, so all the checks of a five-year
run take at most a few CPU-hours, against the 22 to 52 hours a GP-BO run took on ORC. For SAAS, the closed-form checks
every 25 results add about a CPU-minute in all, and refits every 100 results up to 400 about 35 CPU-minutes. Past
400, one chain grows faster than n² (166 s at 400 against 46 s at 200), and SAASBO switches to the GP at about 900
aluminum results anyway, so refit every 200 results there, or not at all. Neither has to block an acquisition: run
the check beside the next fit.

### What each planner decision should log

Sizes are from the reruns' own records (xz-compressed JSON), for the automated lab. The lab makes about 2.2 aluminum
and 0.5 copper decisions a day (GP-BO seed 1, first 805 days): about 5,000 decisions in five years.

| What | When | Size each | Five years |
|---|---|---|---|
| Decision summary: time, n, the incumbent, the in-flight count, and the three picks with their inputs, mean, sd, EI, cost and score | every decision | about 300 bytes | 1.5 MB |
| The ids of the training rows and of the designs in flight, from the engine's own pending list (issue 591): a hash and the counts | every decision | about 50 bytes | 0.25 MB |
| The model: every draw's hyperparameters (GP: d + 3 numbers; SAAS: 16 × (d + 3)), the fit's diagnostics (for NUTS: step size, tree depths, acceptance, divergences, n_eff, r-hat) and its CPU time | every fit (GP-BO refits every 4 results, SAASBO after every result until it switches to the GP) | GP about 0.2 kB; SAAS about 2 kB | GP 0.1 MB; SAAS 3 to 3.6 MB |
| The top 10 candidates by score, with inputs, mean, sd, EI and cost, and the share of candidates at EI's clamp | every decision | about 1.4 kB | 7 MB |
| The whole candidate list with every prediction and score, and the full in-flight list | every 25 results | about 54 kB | 5 to 6.5 MB |
| The checks above (metrics, importances, chain diagnostics) | every 25 results | about 5 kB | 0.5 MB |

**Saving the fitted model.** In a planner, save the hyperparameters at every fit; that is enough. Together with the
training rows, which the event log already holds, they rebuild the model exactly, as `modelcheck.rebuild` does for
every size here. A torch `state_dict` copies the training data every time: 86 kB for one fit at 400 aluminum
results, against about 2 kB for SAAS's 16 draws of hyperparameters. For this analysis, `models/` holds every size's
main fit both ways anyway (below).

**Expected size per five-year run** (both campaigns), compressed: about 15 MB for GP-BO and 18 MB for SAASBO, against
about 2 MB for the event log alone (the automated lab's are 1.9 to 2.1 MB). The top-10 lists and the full lists every
25 results are most of it. Without them, about 2.5 MB for GP-BO and 6 MB for SAASBO.

## Caveats

- **Two seeds.** Every campaign here is seeds 0 and 1, and the two often disagree. GP-BO's seed-1 aluminum campaign found
  almost nothing in its first 400 results (97 % of its designs have a true utility of 0), so it tests the models on
  mostly noise. The findings that hold in both seeds are marked as such above; everything else is one seed's anecdote.
  `regen.py` and `modelcheck.py` take any seed, so the other seeds' event logs can be added as they come off ORC.
- **Simulated.** Everything is the twin's simulation (round 6c, tree `8a547b5`); "true" means the oracle's.
- **SAASBO's reruns are not ORC's runs.** They match ORC's event logs for the first 21 (seed 0) and 34 (seed 1)
  aluminum results, then the campaigns diverge. The likely cause is JAX's float32 NUTS on this runner's AVX-512 CPU
  against ORC's AVX2; the GP-BO reruns match. Their data are still valid round 6c SAASBO campaigns, just not the ones
  in `compare_orc.md`, and they behave like ORC's: about half their aluminum results have a true utility above 0
  (the table under "Why", from ORC's own logs, says the same of ORC's runs).
- **Ax isn't installed** in the twin's environment, so `feature_importances` is Ax's convention computed directly,
  not Ax's own call. BoTorch 0.18.1 offers `median_lengthscale` and nothing more.
- **CBFV 1.1's `generate_features` fails under pandas 3.1**, so its formulas are re-implemented (`cbfv_features`).
- **Issue 591's new search hasn't landed,** so every pick comes from the planner's own candidate list (192 Sobol
  designs and up to 192 perturbations of the best measured alloys). The picks should be repeated with it when it lands.
- **The next-25 check is often uninformative.** At several sizes the next 25 results are all 0, so its RMSE only says
  how far the prediction is from 0, and its rank correlation is undefined.
- **LOO leaks a little on repeats.** Repeated designs report the same measured utility, so leaving one out keeps its
  twin in the training set. LOGO keeps repeats in one group, so it doesn't leak.
- **The conventional lab** makes few results. GP-BO's seed 0 had 75 aluminum and 6 copper results after 1,040 days,
  where the automated lab reaches 75 aluminum results by day 244 to 288. So only aluminum at 10, 25 and 50 results is
  analysed there (GP-BO's seed 0 and SAASBO's seed 1), and nothing here says how the two planners compare in that lab
  over five years.
- **The oracle's Sobol indices near the best** use three anchors per metal, the best designs of distinct families in
  GP-BO's reruns, each perturbed by ±0.14 on the unit scale. Other anchors would give other local rankings.


## Reproducing

Everything ran on one GitHub-hosted runner: 4 cores of an AMD EPYC 9V45, Python 3.14.4, torch 2.15.0+cpu,
BoTorch 0.18.1, GPyTorch 1.15.2, JAX 0.9.2, NumPyro 0.22.0, NumPy 2.5.5, SciPy 1.18.1, CBFV 1.1.0. Every process was
pinned to one core (`taskset -c k`). Each result file records its own versions, seeds and CPU times.

```bash
cd vertical-lab
python -m venv /tmp/venv && . /tmp/venv/bin/activate
export PIP_TIMEOUT=600 PIP_RETRIES=2
pip install torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu
pip install -r out/twin6/requirements-saas.txt CBFV==1.1.0 matplotlib

# 1. the campaigns' early years (regen.py sets TWIN_PIN=portable and PYTHONHASHSEED=0 itself)
python out/twin6/saas/modelcheck/regen.py --lab vertical --policy gpbo   --seed 0 --target-al 426 --target-cu 226
python out/twin6/saas/modelcheck/regen.py --lab vertical --policy gpbo   --seed 1 --target-al 426 --target-cu 226
python out/twin6/saas/modelcheck/regen.py --lab vertical --policy saasbo --seed 0 --target-al 226 --target-cu 50
python out/twin6/saas/modelcheck/regen.py --lab vertical --policy saasbo --seed 1 --target-al 226 --target-cu 25
python out/twin6/saas/modelcheck/regen.py --lab conventional --policy gpbo   --seed 0 --target-al 226 --target-cu 36
python out/twin6/saas/modelcheck/regen.py --lab conventional --policy saasbo --seed 1 --target-al 76  --target-cu 10
# three of these were stopped by hand once their last dump had the rows needed (a record holds its stop state):
# SAASBO seed 0 at 225 aluminum results (day 431; copper had 19), the conventional lab's GP-BO seed 0 at 75 (day
# 1,040) and SAASBO seed 1 at 75 (day 803). A SAASBO rerun also writes the planner's own NUTS fits and timings to
# data/<run>.saasrec.jsonl.xz (written by hand from /tmp/modelcheck_saasrec for the two stopped SAASBO reruns).

# 2. the checks (in out/twin6/saas/modelcheck; run is resumable and can be split over processes with --only)
cd out/twin6/saas/modelcheck
python modelcheck.py verify                       # the reruns against the ORC event logs
python modelcheck.py orclogs                      # what each ORC run tested, from its event log alone
python modelcheck.py sobol --keys flaime_al --N 4096 --draws 2
python modelcheck.py sobol --keys onr_cu --N 2048 --draws 2
python modelcheck.py local --data "data/r6c_vertical_parallel_gpbo_*.json.xz" --N 512
python modelcheck.py truth                        # every row's design scored by the oracle
python modelcheck.py run --fs raw                 # every campaign, about 10 to 400 results
python modelcheck.py run --fs calphad elem featonly --only vertical_gpbo_s0_al vertical_gpbo_s1_cu --sizes 25 50 100
python modelcheck.py loocheck --data data/r6c_vertical_parallel_gpbo_generous_s0.json.xz --size 25 --metals flaime_al onr_cu
python modelcheck.py lgofixed                     # LOGO at fixed hyperparameters against the refits
python modelcheck.py picks2                       # the picks under the three other rules, at the analysed sizes
python modelcheck.py picksall --models gp         # GP's picks at every 25 results, to 400
python modelcheck.py picksall --models saas --max-n 200   # SAAS's, to 200 (about a minute a decision)
python modelcheck.py export                       # every size's main fit as a BoTorch model, under models/
python modelcheck.py report                       # report.md, summary.json, figures/
```

**Seeds.**

- Truth and planner seeds: the run's seed (0 or 1), as in round 6c.
- Each main fit: `557 + 1000 × seed + n`.
- LOGO fold g: that plus `17 × (g + 1)`.
- LOO refit i: that plus `31 × (i + 1)`.
- The oracle's 8 draws per design: `[557, k]` for k = 0 to 7.
- The oracle's Sobol design: 557.
- The element-feature reference sample: 557.

**The other seeds.** When the rest of the event logs are copied off ORC, the same commands run on them: `regen.py`
takes any seed, and `modelcheck.py run` takes every `data/*.json.xz`. The event logs alone cannot replace the reruns,
because they lack the process settings and the measured utility. A rerun is the only way to recover those, and `verify`
says how far it matches.

**Sizes.** Everything is committed; nothing had to be left out. The folder is 20 MB: `data/` 6.5 MB (9 files), `results/` 3.6 MB (153 files), `models/` 3.5 MB (117 files), `figures/` 6.0 MB (36 files).

Each `results/<campaign>/<features>/n<size>.json.xz` holds:

- the rows, the inputs as analysed and the groups;
- every prediction of every check, and every fold's split;
- every fit's hyperparameters (all 16 draws for SAAS), with chain diagnostics and CPU times;
- the candidate list's predictions, scores and true utilities;
- seeds and package versions.

`results/<campaign>/picks/n<size>.json.xz` holds the picks at every 25 results, and `results/loocheck/` the LOO
refits.

`modelcheck.rebuild(path, model)` turns a file's main fit back into the posterior the checks used.
`models/<campaign>/<features>/n<size>_<gp|saas>.pt` holds the same fit as a BoTorch model: the `state_dict`, the
training inputs and standardized targets, the input names, and a check that BoTorch's posterior matches the one the
checks used (largest difference 2e-07 in the mean and 3e-05 in the sd, over 116 models). Load one with `modelcheck.botorch_model(result_path, model)`, or by
hand:

```python
import torch
from botorch.models import SingleTaskGP
from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP

d = torch.load("models/vertical_gpbo_s0_al/raw/n0100_gp.pt", weights_only=False)
gp = SingleTaskGP(d["train_X"], d["train_Y_standardized"])
gp.load_state_dict(d["state_dict"])
gp.eval()

d = torch.load("models/vertical_gpbo_s0_al/raw/n0100_saas.pt", weights_only=False)
saas = SaasFullyBayesianSingleTaskGP(d["train_X"], d["train_Y_standardized"])
k, dim = 16, d["train_X"].shape[1]
ones = lambda *shape: torch.ones(*shape, dtype=torch.double)
saas.load_mcmc_samples(dict(lengthscale=ones(k, 1, dim), outputscale=ones(k), noise=ones(k, 1), mean=ones(k)))
saas.load_state_dict(d["state_dict"])        # the 16 draws' hyperparameters replace the placeholders
saas.eval()
```

Predictions are on the standardized scale: multiply by `d["y_std"]` and add `d["y_mean"]` for the utility.

