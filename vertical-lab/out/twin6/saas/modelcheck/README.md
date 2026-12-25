# GP-BO's GP against SAASBO's SAAS model, on the same data (issue 557)

SAASBO does not clearly beat GP-BO in the finished ORC rows (`../compare_orc.md`), even though aluminum has 23 inputs
and copper 14. This folder compares the two planners' *models* on the same data as a campaign grows. It is offline
analysis on GitHub-hosted runners, with no ORC jobs, and nothing in the engine or the planners was changed. Everything
here is simulated (twin round 6c, tree `8a547b5`).

## The short answer

**SAAS doesn't predict better than GP-BO's GP in any consistent way. Where the two differ, the difference doesn't change
what the planner picks.** The reasons are in the data and the acquisition, not in the number of inputs. Everything
below is simulated (twin round 6c) and rests on two seeds per campaign.

- **Prediction.** ⟦PRED⟧
- **LOGO against LOO.** They differ a lot. ⟦LOGO⟧ Whatever the models learn is about the families they have already
  tested; none of it carries over to a new family.
- **How many inputs matter.** Over all designs, the oracle's total Sobol index is above 0.05 for 17 of aluminum's 23
  inputs and 10 of copper's 14, and almost all of it is interaction. Near the best alloys, where the campaigns spend
  most of their results, fewer matter: 6 or 7 for aluminum, led by the laser's power, speed and hatch spacing, and 5
  or 6 for copper (the powder feed, nickel, aluminum, iron and the laser's power). ⟦IMP⟧
- **Picks.** ⟦PICKS⟧
- **Features.** None of the three feature sets clearly helps on LOGO, the check that matters for features. With
  CALPHAD outputs, element properties, or features without the amounts, LOGO's RMSE stays close to that of predicting
  the training mean, as it does with the raw inputs. The most any set did was rescue one GP fit that was worse than the
  mean (aluminum, 100 results: 0.338 raw, 0.279 with element properties, 0.284 for the mean). This rests on one
  campaign per metal. So no feature experiment is proposed; the smallest planner experiment worth running is on the
  acquisition (below).
- **Collapse onto one input.** It happens, and more as data grow. At 400 aluminum results, all 16 SAAS draws in both
  seeds put a lengthscale of about 1e-5 on a single element (cerium in one seed, lithium in the other) and nothing
  into noise. That fit memorizes the tested designs and knows nothing about new ones. It looks fine on LOO and on the
  next results, which by then are mostly repeats and zeros, and is no better than the training mean on LOGO. Earlier,
  when nearly every result is 0, SAAS collapses onto one irrelevant input (the atomizer's pour pressure at seed 1, 100
  results), and that fit is badly overconfident about the next 25 results (log predictive density −144, against −4
  for GP). Round 6g's bare Cholesky would not have failed on any of these draws.
- **The search.** Neither planner optimizes the acquisition, with gradients or with a genetic algorithm. Each decision
  scores a pool of up to 384 candidates (`policies2.Base2.pool`): 192 Sobol designs, and up to 192 random
  perturbations of the six best *measured* alloys and the soundest parts, some of which are measurement flukes. Issue
  591's genetic algorithm plus gradients hasn't landed, so every pick here comes from that pool. A better search
  would only find the top of the acquisition more precisely; the problem here is which acquisition.
- **Two seeds.** ⟦SEEDS⟧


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

⟦VERIFY_TABLE⟧

GP-BO's reruns are ORC's runs: the same designs in the same order, compositions within the event log's rounding.
SAASBO seed 1's matches as far as it was checked. SAASBO seed 0's matches for 20 aluminum results and then drifts (see
Caveats). The conventional lab's GP-BO rows in `compare_orc.md` are round 6f's, from another tree, so that rerun has
no ORC log to match; its data are still the round 6c engine's.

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

Campaigns and sizes analysed, raw inputs and the three feature sets: ⟦DATASETS_LIST⟧.

![LOO, LOGO and next results by size, aluminum](figures/metrics_al.png)

![LOO, LOGO and next results by size, copper](figures/metrics_cu.png)

How often SAAS beats GP, over every campaign, seed and size where both were fitted (raw inputs):

⟦WINTABLE⟧

The parity plots (each campaign has one, in [`figures/`](figures)) show why the numbers are so close. The measured
utility is 0 or about 0.4 to 0.8, with almost nothing between. Both models predict 0.1 to 0.4 for the nonzero rows and
put the top tenth well below the diagonal. On LOGO, both predict about 0 for most nonzero rows of a family they haven't
seen.

![Parity, aluminum, GP-BO seed 1](figures/parity_vertical_gpbo_s1_al.png)

⟦PARITY_MORE⟧

### LOGO against LOO

LOO asks about a design whose family the model has seen, usually with near-repeats of the same alloy in the
training set. LOGO asks about a family it hasn't seen. ⟦LOGONUM⟧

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
- **LOGO at fixed hyperparameters** (`lgofixed`) is optimistic for GP in the same way (RMSE 0.258 against 0.338
  refitted, at 100 aluminum results, seed 0), and close for SAAS (0.272 against 0.283). The LOGO numbers in this
  folder are all refitted.

### Importances

![Importances against the oracle's Sobol indices, aluminum](figures/importance_al.png)

![Importances against the oracle's Sobol indices, copper](figures/importance_cu.png)

Ax's importances are inverse lengthscales, normalized. When a fit puts most of the variance into noise, all its
lengthscales are long and the normalized importances come out flat, so "inputs holding 90 % of the importance" is
about 20 of 23 for either model most of the time, and says little. The number of inputs with a lengthscale below 1
(the utility varies within the input's range) says more. GP switches on 0 to 11 of aluminum's inputs. SAAS switches on
either none (the noise mode) or nearly all 23 (the short-lengthscale mode), and rarely the handful its prior favors.

Against the oracle, neither model's ranking agrees with the oracle's total Sobol indices, over all designs or near the
best: ⟦IMPRHO⟧. The Sobol indices of the models' own posterior means agree no better. GP's ranking settles somewhat
(rank correlation 0.35 to 0.56 from one size to the next in seed 0), and from 50 aluminum results on it puts the laser's
power or speed first, as the oracle does near the best. SAAS's doesn't settle (−0.22 to 0.45 between sizes), and its
own 16 draws disagree: ⟦DRAWS⟧. The figure below shows each draw's importances at each size.

![SAAS's 16 draws](figures/draws_vertical_gpbo_s0_al.png)

![Inputs that matter, by size](figures/ninputs.png)

### Collapse

Up to 200 aluminum results, no SAAS draw on the raw inputs had a lengthscale below 1e-3. At 400, every draw did, in
both seeds: all 16 put a lengthscale of about 1e-5 (on the unit scale) on one element, cerium in seed 0 and lithium
in seed 1, and put no variance into noise. Every LOGO fold's draws did the same in seed 0, and a third of them in
seed 1. Round 6g's bare Cholesky would still not have failed on any of these draws, and no jitter retry was needed.
⟦COLLNUM⟧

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

Collapse onto one input with a moderate lengthscale shows up earlier, whenever nearly every result is 0. At seed 1,
15 of 16 draws single out cerium at 10 results (90 % of the rows are 0), and all 16 single out the atomizer's pour
pressure at 100 results (92 % are 0). That fit describes the past well (LOO RMSE 0.086 against GP's 0.105) and the
future badly: on the next 25 results its log predictive density is −144, against −4.1 for GP, because it is
confident about an input that doesn't matter (the oracle's total Sobol index for pour pressure is 0.009 over all
designs and 0 near each of the three best alloys).

⟦COLLTABLE⟧

### Picks

![Picks on the same candidate lists](figures/picks.png)

At each analysed size, both models pick three designs from the planner's own candidate list, under the planner's
rule and three others (`report.md`, "Picks on the same candidate list" and "Picks under the other rules"). The oracle
scores every candidate. ⟦PICKNUM⟧

So better predictions don't lead to better picks under the planners' rule, because the rule doesn't use them: EI
against an incumbent inflated by noise ranks candidates by uncertainty and cost. With a noise-aware incumbent, the
model starts to matter, and GP's picks are at least as good as SAAS's.

### Feature sets

![LOGO RMSE by feature set](figures/features_logo_rmse.png)

LOGO RMSE at 25, 50 and 100 results, GP / SAAS, against predicting the training mean (aluminum: GP-BO's seed 0;
copper: seed 1):

⟦FEATTABLE⟧

Every set stays close to the training mean, as the raw inputs do. The CALPHAD outputs change almost nothing: the
oracle's own physics is in them, but behind the same measured gate. The element properties and the set without
amounts move GP's error by up to 0.06, in both directions, and SAAS's by less. The log predictive densities
(`figures/features_logo_lpd.png`) tell the same story.

### What the models are fitting

![Measured utility against the truth](figures/truth.png)

The oracle scores every row's design at its own settings (`python modelcheck.py truth`).
The planners fit the measured utility, so this is the ceiling on what any model of it can learn about the truth.

⟦TRUTH_TABLE⟧

Repeated designs report the same measured utility, so the campaigns' repeats carry no information about the noise.

## Why SAASBO doesn't beat GP-BO here

Four reasons, in the order they matter.

**1. Most of what the models fit is noise at a gate.** The planners fit the utility computed from the lab's own
measurements. It is 0 unless the part measures dense enough (0.995 for aluminum, 0.99 for copper) and crack-free, and
about 0.4 to 0.8 otherwise. The gate is measured with error, so near it the same design can measure 0 or about 0.6.
Against the oracle's expected utility of the same designs (the mean of 8 draws of the
process scatter), the measured utility correlates at ⟦TRUTH_R⟧. The engine's own true utility for each part it made (the event log's `u_true`) agrees with the oracle at
r = 0.97, so the disagreement comes from the measurement, not from the scoring. Faced with this, each fit takes one of
two readings of the data:

- most of the variance is noise (a noise share of 0.65 to 0.86), with no short lengthscales;
- almost none of it is noise, and a few inputs get very short lengthscales that fit the nonzero rows one by one.

Both models switch between the two from one size to the next, which is why neither one's importances settle
(`report.md`, "What the fits say about the data").

**2. The utility isn't sparse in the way SAAS assumes.** SAAS's prior says that a few inputs matter and the rest
don't. Over all designs, the oracle disagrees: 17 of aluminum's 23 inputs and 10 of copper's 14 have a total Sobol
index above 0.05. Almost all of it is interaction (the first-order indices sum to 0.07 for aluminum and 0.28 for
copper), because any element can push a design across a gate. Near the best alloys, the oracle is sparser: 6 or 7
inputs for aluminum, led by the laser's power, speed and hatch spacing, and 5 or 6 for copper. But that structure
sits under the gate's noise. SAAS's posterior then has the same two modes as above, and one NUTS chain mixes between
them poorly (r-hat up to ⟦RHAT⟧). Its 16 draws barely agree with each other: the median rank correlation between two draws'
importances is ⟦DRAWRHO⟧, and the draws rank ⟦DISTINCT⟧ different inputs first. GP's single fit, by contrast, finds the
laser's power and speed by 50 to 100 aluminum results in seed 0.

**3. The acquisition decides the picks, not the model.** GP-BO and SAASBO both pick by expected improvement per dollar
over the largest *measured* utility so far. The noise inflates that incumbent: for GP-BO's seed 0, aluminum, it is
0.906 measured against 0.742 true. Against an incumbent that high, EI ranks candidates by their uncertainty and their
cost, not by their predicted value. Once most candidates' EI is at its 1e-12 clamp, EI per dollar just takes the
cheapest. Among GP-BO's aluminum decisions, the share at the clamp is ⟦CLAMP⟧. On the same candidate lists, the
two models' picks under this rule are almost all alloys with a true utility of 0, and so were the planner's own picks.
The two other rules show where the problem is:

- **A noise-aware incumbent** (EI against the largest posterior mean at the tested designs): GP's picks at seed 0
  score 0.56 to 0.73 from 25 results on, close to the best on the list (0.66 to 0.77).
- **Log EI per dollar, against the same measured incumbent** (BoTorch's `LogExpectedImprovement`, which has no
  clamp): still almost all 0. Removing the clamp alone doesn't help; the inflated incumbent is the problem.

The kriging believer adds to it. Issue 591 found that the in-flight set never drops a design that failed on the way,
so 100 to 1,300 stale rows sit in the model at their predicted mean, shrinking its uncertainty further.

**4. In seed 1 the data hold almost nothing to find.** Of seed 1's first ⟦S1ROWS⟧ aluminum results, ⟦S1TRUEZERO⟧ have a true
utility of 0, and ⟦S1FP⟧ of those measured above 0. Its candidate lists at 100 and 200 results are 97 % to 98 % true
zeros. No model and no rule picked anything above 0 there.

So the two planners' campaigns differ through their first hundred results, their suggestion times and chance, not
through the model. In the ORC rows, SAASBO switched to the default GP only after about 900 aluminum results, so the
comparison above covers SAAS against GP for the whole period that matters. Over five years in the automated lab,
SAASBO also waited 204 h for suggestions against GP-BO's 49 h.

## Proposals (not started)

### The smallest planner experiment: a noise-aware incumbent

No feature set clearly helps (above), so no feature experiment is proposed. What the offline checks point at is the
incumbent. On the same candidate lists and the same GP fit, switching EI's incumbent from the largest measured value
to the largest posterior mean takes GP's picks at seed 0 from true utility 0 to 0.56–0.73. Removing EI's clamp alone
(log EI per dollar) does not.

- **Change:** in `policies3.GPBO3`, compute EI against the largest posterior mean at the tested designs instead of
  `y.max()`, and leave everything else alone (EI per dollar, the kriging believer, the pool). BoTorch's
  `qLogNoisyExpectedImprovement` is the principled version of the same idea, but it also changes the clamp, the batch
  rule and the cost; the plug-in incumbent is one line.
- **Design:** GP-BO against GP-BO with the plug-in incumbent, automated lab, `generous`, paired seeds 0 to 3. Run the
  first 800 days, which covers T1 to T3 for both metals in the ORC rows (days 217 to 464). Compare the day each target
  is first reached and the best true utility at 1 and 2 years, as `compare_orc.md` does.
- **Cost:** the baseline arm exists already (ORC's rows for seeds 0 to 3, and this folder's reruns). A GP-BO
  campaign's first 800 days took 0.9 CPU-hours here (seed 1 to day 805: 3,272 CPU-seconds), and the new arm should
  cost about the same: about 4 CPU-hours for four seeds, or about an hour on one 4-core hosted runner. Five full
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
   optimistic for GP, because the lengthscales were fitted with the held-out family included (RMSE 0.258 against
   0.338 refitted, at 100 aluminum results). SAAS: the closed-form version at fixed hyperparameters (`Post.lgo`, block
   deletion) is close to refitting (RMSE 0.272 against 0.283 at 100 results). Run it at every check, and refit 8
   NUTS chains only every 100 results. A chain took a median of 26 CPU-seconds at 100 results, 47 at 200 and 166 at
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
400, one chain grows faster than n² (166 s at 400 against 47 s at 200), and SAASBO switches to the GP at about 900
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

**Saving the fitted model.** Save the hyperparameters at every fit; that is enough. Together with the training rows,
which the event log already holds, they rebuild the model exactly, as `modelcheck.rebuild` does for every size here
(predictions agree to 5e-7). A torch `state_dict` would copy the training data every time and add nothing.

**Expected size per five-year run** (both campaigns), compressed: about 15 MB for GP-BO and 18 MB for SAASBO, against
about 2 MB for the event log alone (the automated lab's are 1.9 to 2.1 MB). The top-10 lists and the full lists every
25 results are most of it. Without them, about 2.5 MB for GP-BO and 6 MB for SAASBO.

## Caveats

- **Two seeds.** Every campaign here is seeds 0 and 1, and the two often disagree. Seed 1's aluminum campaign found
  almost nothing in its first 400 results (97 % of its designs have a true utility of 0), so it tests the models on
  mostly noise. The findings that hold in both seeds are marked as such above; everything else is one seed's anecdote.
  `regen.py` and `modelcheck.py` take any seed, so the other seeds' event logs can be added as they come off ORC.
- **Simulated.** Everything is the twin's simulation (round 6c, tree `8a547b5`); "true" means the oracle's.
- **SAASBO seed 0's rerun is not ORC's run.** It matches ORC's event log for the first 20 aluminum results, then two
  rows swap and the campaigns diverge. The likely cause is JAX's float32 NUTS on this runner's AVX-512 CPU against
  ORC's AVX2; the GP-BO reruns match row for row. Its data are still a valid round 6c SAASBO campaign, just not the
  one in `compare_orc.md`.
- **Ax isn't installed** in the twin's environment, so `feature_importances` is Ax's convention computed directly,
  not Ax's own call. BoTorch 0.18.1 offers `median_lengthscale` and nothing more.
- **CBFV 1.1's `generate_features` fails under pandas 3.1**, so its formulas are re-implemented (`cbfv_features`).
- **Issue 591's new search hasn't landed,** so every pick comes from the planner's own candidate list (192 Sobol
  designs and up to 192 perturbations of the best measured alloys). The picks should be repeated with it when it lands.
- **The next-25 check is often uninformative.** At several sizes the next 25 results are all 0, so its RMSE only says
  how far the prediction is from 0, and its rank correlation is undefined.
- **LOO leaks a little on repeats.** Repeated designs report the same measured utility, so leaving one out keeps its
  twin in the training set. LOGO keeps repeats in one group, so it doesn't leak.
- **The conventional lab** makes few results: ⟦CONV⟧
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

# 2. the checks (in out/twin6/saas/modelcheck; run is resumable and can be split over processes with --only)
cd out/twin6/saas/modelcheck
python modelcheck.py verify                       # the reruns against the ORC event logs
python modelcheck.py sobol --keys flaime_al --N 4096 --draws 2
python modelcheck.py sobol --keys onr_cu --N 2048 --draws 2
python modelcheck.py local --data "data/r6c_vertical_parallel_gpbo_*.json.xz" --N 512
python modelcheck.py truth                        # every row's design scored by the oracle
python modelcheck.py run --fs raw                 # every campaign, about 10 to 400 results
python modelcheck.py run --fs calphad elem featonly --only vertical_gpbo_s0_al vertical_gpbo_s1_cu --sizes 25 50 100
python modelcheck.py loocheck --data data/r6c_vertical_parallel_gpbo_generous_s0.json.xz --size 25 --metals flaime_al onr_cu
python modelcheck.py lgofixed                     # LOGO at fixed hyperparameters against the refits
python modelcheck.py picks2                       # the picks under two noise-aware rules, at the analysed sizes
python modelcheck.py picksall --max-n 200         # the picks at every 25 results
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

**Sizes.** The `data/` records are [X] MB, and `results/` is [X] MB in total, all committed. Nothing had to be left
out. Each `results/<campaign>/<features>/n<size>.json.xz` holds:

- the rows, the inputs as analysed and the groups;
- every prediction of every check, and every fold's split;
- every fit's hyperparameters (all 16 draws for SAAS), with chain diagnostics and CPU times;
- the candidate list's predictions, scores and true utilities;
- package versions.

`modelcheck.rebuild(path, model)` turns a file's main fit back into the posterior the checks used.

