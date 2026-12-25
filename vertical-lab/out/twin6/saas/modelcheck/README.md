# GP-BO's GP against SAASBO's SAAS model, on the same data (issue 557)

SAASBO does not clearly beat GP-BO in the finished ORC rows (`../compare_orc.md`), even though aluminum has 23 inputs
and copper 14. This folder compares the two planners' *models* on the same data as a campaign grows. It is offline
analysis on GitHub-hosted runners, with no ORC jobs, and nothing in the engine or the planners was changed. Everything
here is simulated (twin round 6c, tree `8a547b5`).

<!-- ANSWER -->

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

<!-- VERIFY -->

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
  refitting for every point at n = 25 (table below).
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
  in flight. Issue 591's new search (a genetic algorithm plus gradients) has not landed, so the picks come from the
  planner's own candidate list.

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

<!-- RESULTS -->

## Reproducing

<!-- REPRO -->
