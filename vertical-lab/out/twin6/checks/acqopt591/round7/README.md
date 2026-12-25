# Round 7 of issue 591: GP-BO and SAASBO on BoTorch's own models, with failures handled

Everything here is simulated, in the digital twin. No ORC or batch jobs were started.
`claude/twin-round6` was not touched.

## 1. Why designs fail

`trace_row.py` reruns a paired row (round 6c, generous stock, `bench6.simulate`). At the end of the run it walks the
engine's own records design by design: every atomizer run, the powder made, each build's part at the bars' settings,
the test, and the lot and part truth. `failures.py` assigns each started design to the step that ended it. It names
a cause by counterfactual on the noise-free truth:

- **composition:** the same alloy also fails at the default settings (`policies.AL_PROC`);
- **settings:** it would not have failed at the defaults;
- **scatter:** the true part was sound and the measurement put it below the bar;
- **chance:** the atomizer's failure chance at the picked settings was no higher than at the defaults.

Automated lab, seed 0, one year: the same seed as the README's paired row (one seed each: a check).

**The paired `gpbo_ga` run is replayed, not rerun.** That run (the fixed `gpbo_ga`, 89 alloys tested against 320
failed designs by day 362) stopped on a logger bug, so it has no row, only its decision logs. Rerunning it here would
not remake it: a GP run differs between CPU models, as old `gpbo` did here (0.665 against 0.783 on the 7763). Random
search, which fits no model, reproduced exactly. So [`replay_ga.py`](replay_ga.py) runs the same row through
`trace_row.py` with every search replaced by the picks the original search returned. Everything else is the run's
own: the engine, the old planner's start and the GP fits. It checks each replayed decision against the log: the same
day, rows, results, failed designs and designs in flight. One thing is approximate. The search's think charge splits
its evaluations between GA and polish, which the log does not record, so the split is estimated. That moves a
decision's submit time by well under 1e-3 h.

| Step that ended it | Cause | random | old `gpbo` | `gpbo_ga` (replayed) |
|---|---|---|---|---|
| powder: less than 30 g in the 20–63 µm cut | settings | 194 | 155 | 163 |
| print: density bar (bars part < 0.98) | settings | 52 | 39 | 32 |
| print: density and cracks | composition | 22 | 30 | 16 |
| atomizing (every run failed) | composition | 18 | 26 | 27 |
| print: density | composition | 14 | 23 | 51 |
| print: cracks (≥ 0.3 mm/mm²) | composition | 16 | 7 | 11 |
| print: density | part scatter | 11 | 14 | 9 |
| atomizing / powder | chance | 14 | 12 | 10 |
| other | | 7 | 5 | 4 |
| **failed / started** | | **348 / 404** | **311 / 475** | **323 / 412** |
| results (scored), above 0 | | 49, 5 | 162, 42 | 89, 18 |
| best true utility of a new alloy | | 0.520 | 0.665 | 0.648 |

The replay matched all 684 of the paired run's logged decisions (610 aluminum, 74 copper) on day, rows, results,
failed designs and designs in flight. All 2,052 generator seeds matched too
([`step1/vert_gpbo_ga_s0_replay.check.json`](step1/vert_gpbo_ga_s0_replay.check.json)). At day 362 it stood where the
original's log stops: 89 results, 320 failed, 2 in flight. By day 365 three more had failed. The original never had a
true utility. The replay gives it: **0.648**, below the 0.783 of old `gpbo`'s README row and above random search's 0.520.

Where the failures sit (medians of the failed designs' settings):

- Powder failures are coarse powder: pour pressure 314–319 mbar and amplitude 0.54–0.56, against 180–288 mbar and
  0.82–0.95 for the designs that gave results.
- Atomizer failures come at 346–350 mbar, in the flooding term.
- Print failures are keyholing (57–66 designs) and lack of fusion (46–52) by the truth's own pore types, at a
  median 240–250 W and 520–590 mm/s.
- For random search and old `gpbo`, the share of a design's eight settings within 5 % of a bound is 0.11–0.18 for
  every outcome, results included, and no single setting is at a bound in more than 17 % of any outcome's designs.
  Their failures are **not** a boundary effect. They are a region inside the box: high pour pressure with low
  amplitude.
- **`gpbo_ga`'s failures are at the bounds.** 0.60–0.88 of its settings sit within 5 % of a bound, whatever the
  outcome. Of its 169 powder failures, 50 % have the amplitude at its floor (0.3) and 43 % the pour pressure at its
  ceiling (400 mbar), a median 338 mbar and 0.36. Its 92 density failures have low power (51 % at the floor), wide
  hatch (52 % at the ceiling) and thick layers (50 % at the ceiling): lack of fusion. Its search, an EI per dollar on
  one GP of the zeroed score, drives settings to the box's corners. There the twin's failure laws rest mostly on
  assumed coefficients.

**Cited basis or artifact?** The direction of every failure law has a source. Most of the sizes are assumed:

| Law (file) | Basis | Assumed |
|---|---|---|
| Droplet size, `physics.lang_d50_um` | Lang (1962): d = 0.34 (8πσ/ρf²)^(1/3), about 62 µm for Al at 40 kHz | – |
| Coarsening with pour pressure and amplitude, `physics.atomize` | Direction: more flow or less amplitude gives coarser droplets (ultrasonic atomization literature) | All three coefficients (1.55, 0.55, 0.45). **This drives most powder failures.** |
| Run failure: cold melt | "the Oct 8 Al 6063 run dripped" (the lab's own run) | The logistic's centre and width (70 K, 14 K) |
| Run failure: flooding above 340 mbar | none | All of it |
| Usable fraction falls at low superheat | none | All of it |
| LPBF porosity: lack of fusion (h/W)² + (t/D)², keyholing by normalised enthalpy against πT_b/T_m (`truth_al`) | Tang, Pistorius and Beuth (2017); King et al. (2014) | The coefficients |
| Part scatter doubles at a setting's limit (round 6c `hetero`) | Direction: LPBF process maps (spread grows at the window's edges) | The size (twice at a limit); the lab's runs (DAL PR 286) span only the middle |
| Scatter of a part taken from **its design's first registered settings**, not its own (round 6c) | – | **An artifact.** `a7.edge` fixes it behind a switch |

The twin's failures at the limits are therefore partly assumed. Above all, the powder yield at high pour pressure and
low amplitude rests on unsourced coefficients, and so does flooding above 340 mbar. That is exactly the corner where
half of `gpbo_ga`'s failures are. Calibrating these laws against the lab's atomizer runs (DAL PR 286 spans only the
middle of the window) is the measurement that would settle it. Until then, a planner that learns to avoid the corner
is learning the twin's assumption. A planner that keeps going there, as `gpbo_ga` did, is paying for the twin's
assumption. Part scatter taken from the first registered settings is an artifact either way.

## 2. `gpbo7`: models of what the lab measures

[`twin/opt/bo7.py`](../../../../../twin/opt/bo7.py):

- One `SingleTaskGP` per measured quantity in a `ModelListGP`: yield strength, log elongation, log porosity
  (1 − the reported density) and log crack density. Copper adds the log corrosion rate.
- Each model is trained on the planner's own noisy readings of every part that has one. Inputs are the composition,
  the lot's atomizer settings and the part's own print or deposit settings.
- The planner's utility is a `GenericMCObjective` on posterior samples.
- The density bar and the crack-free rule are `constraints=` of `qLogNoisyExpectedImprovement`.
- Designs in flight are `X_pending` (`incremental=True`). The baseline and pending points are pruned together with
  `prune_inferior_points`.
- "Could it be made" is a GP classifier (`SingleTaskVariationalGP` + `BernoulliLikelihood`) on every lot, made or not.
- The acquisition is log qLogNEI + log P(made) − log cost.
- Failures with no measurement train the classifier only. A build that missed the density gate is a row of the
  density and crack models, but not of strength.
- The mineral-burden cap is an exact linear limit of the search.

Hand-written pieces, one line each:

- the cost line (`acqopt.CostModel`): the twin's prices, not a library's;
- the copper long-term-rate fit (`cu_rate_inf`): two unknowns of the lab's film law, solved with `scipy.optimize.lsq_linear`;
- the data routing (`data_al`, `data_cu`): the twin's records.

**It plans once a day** (`REPLAN_H = 24`, [ab1d8d7](https://github.com/vertical-cloud-lab/byu-vcl/commit/ab1d8d7)).
The engine asks a planner again whenever a lot, build or test comes back, and the first paired runs in the automated
lab searched again on each of those: 1.4–3.7 searches a simulated day on average, 4.1–6.5 over their last 20 days, at
a median 12–13.5 s a search. That would have cost about 3.7 more hours for four seeds, and a lab replans its queue
daily, not on every reading. Within a day of its last search, `gpbo7` now offers what is left of that search's picks,
less any that have been started since (made, failed or in flight, by the same distance it keeps from started designs).
It searches again when none is left. Test: `test_gpbo7_plans_daily_and_never_reoffers_a_started_pick`.

**The conventional planner no longer sees only zeros.** In round 6 it held three results, all scored 0, and
`gpbo_ga` never left the old start. `gpbo7` on day 203 had 3 tests, all 0, but 20 density rows. Its log NEI ranged
from −2.6 to −3.8 rather than flat, and it predicted 272–278 MPa (sd 83–94 MPa) at its picks.

## 3. `saasbo7`

`saasbo7` is the same planner. The only change is the model: each quantity is a `SaasFullyBayesianSingleTaskGP`
fitted by `fit_fully_bayesian_model_nuts` at BoTorch's defaults (512 warmup steps, 256 samples, thinning 16).
Between refits, new rows are added with `condition_on_observations`, which conditions every draw (tested). NUTS is
cheap at these sizes: 6–29 CPU s a model at 10–100 rows on this runner ([`fitcost/`](fitcost/),
[`points/`](points/)).

**A bug found and fixed on the way.** Timing `saasbo7`'s search at a frozen decision point raised a shape error. A
fully Bayesian model's samples carry its MCMC draws as an extra batch dimension. The objective's terms computed from
the inputs (aluminum's mineral burden, copper's Ni) lacked that dimension, so they did not broadcast. `saasbo7` would
have crashed at its first search. Those terms now get the dimension. Designs in flight are also pruned over the draws,
as BoTorch does for fully Bayesian models (`marginalize_dim`). `gpbo7` is unchanged. Test:
`test_saasbo7_acquisition_runs_on_fully_bayesian_models`, for both metals.

**SAAS is better calibrated than the MAP GP.** At frozen decision points of `gpbo7` (each model fitted on the
decision's rows), I scored the rows the lab measured next, which neither model had seen:

| Point | Model | Train / held out | Log predictive density, MAP GP / SAAS | RMSE, MAP GP / SAAS |
|---|---|---|---|---|
| automated, day 177 | log elongation | 7 / 3 | −5.02 / −2.04 | 1.02 / 0.99 |
| automated, day 177 | log porosity | 17 / 8 | −5.25 / −1.96 | 1.57 / 1.49 |
| automated, day 177 | log crack density | 17 / 8 | −1.94 / −1.88 | 1.31 / 1.43 |
| automated, day 177 | yield strength | 7 / 3 | −5.91 / −6.10 | 103 / 113 MPa |
| conventional, day 197 | log porosity | 18 / 18 | −3.37 / −1.49 | 1.17 / 1.02 |
| conventional, day 197 | log crack density | 18 / 18 | −3.76 / −1.95 | 1.45 / 1.35 |
| paired run, seed 0, day 214 | yield strength | 13 / 38 | −5.60 / −5.73 | 76 / 83 MPa |
| paired run, seed 0, day 214 | log elongation | 13 / 38 | −1.43 / −0.80 | 0.56 / 0.52 |
| paired run, seed 0, day 214 | log porosity | 31 / 58 | −3.95 / −2.04 | 2.11 / 1.69 |
| paired run, seed 0, day 214 | log crack density | 31 / 58 | −3.20 / −1.63 | 1.58 / 1.19 |
| paired run, seed 0, day 270 | yield strength | 88 / 92 | −5.15 / −5.04 | 46 / 36 MPa |
| paired run, seed 0, day 270 | log elongation | 88 / 92 | −0.76 / −0.55 | 0.52 / 0.44 |
| paired run, seed 0, day 270 | log porosity | 148 / 78 | −1.60 / −1.43 | 1.02 / 0.99 |
| paired run, seed 0, day 270 | log crack density | 148 / 78 | −1.56 / −1.59 | 1.15 / 1.21 |

The errors are about the same early and a little smaller for SAAS later (strength 36 against 46 MPa at day 270). The
MAP GP's uncertainty is too small: its leave-one-out z-scores have sd 1.3–2.2 where 1 is right (1.1–1.4 by day 270).
SAAS's priors keep the uncertainty honest when rows are few and dimensions many (23 here). EI depends on that
uncertainty, so for the full rerun this argues for `saasbo7`, or a MAP GP with SAAS-like priors.

**Its search costs 5–16 times `gpbo7`'s, and the ratio grows with rows** ([`points/`](points/)):

| Point (paired run, seed 0) | Rows (strength, porosity) | SAAS fits, four quantities (CPU s) | `saasbo7`'s search (wall s) | `gpbo7`'s search (wall s) |
|---|---|---|---|---|
| day 214 | 13, 31 | 34 | 13.9 | 2.8 |
| day 270 | 88, 148 | 118 | 94 | 5.8 |

**A second fix: memory.** The first timing at day 270 was killed at its 3 GB cap. A fully Bayesian model holds each
candidate's joint posterior once per MCMC draw (16 draws after thinning), so scoring 64 candidates at once at 88–148
rows went past 3 GB. `saasbo7` now scores 8 candidates at a time
([b87169b](https://github.com/vertical-cloud-lab/byu-vcl/commit/b87169b)); `gpbo7` still scores 256. With the
searches this slow, `saasbo7` was left out of the paired runs and measured at these points instead (step 8).

## 4. The search

The space and limits are unchanged from `gpbo_ga`: the full continuous space, every limit exact, the lab's 0.001 wt%
grid. At frozen decision points I compared it with pymoo's `MixedVariableGA` on the same acquisition, with the same
population (64) and generations (25). In `MixedVariableGA` each element is a `Binary` (present or not) times a `Real`
amount between the floor and its bound, and each setting a `Real`; every limit is a constraint. It ran alone and
followed by the same gradient polish. Every result was made exact on the grid and scored exactly.
`optimize_acqf_mixed_alternating` was not tried: its linear constraints can't express the caps on amount × presence.

Early in the year (the first runs' points, few rows):

| Point | gpbo7's GA + polish | MixedVariableGA | MixedVariableGA + polish |
|---|---|---|---|
| automated, day 165 (3 seeds) | −10.62 to −10.63 | −10.90 to −10.94 | −10.76 to −10.79 |
| automated, day 177 (3 seeds) | −10.18 to −10.26 | −10.54 to −10.81 | −10.30 to −10.54 |
| paired run, seed 0, day 214 (13 strength rows, 31 porosity rows) | −10.68 to −10.75 | −11.03 to −11.58 | −10.76 to −11.21 |

(log acquisition, so 0.1 is 10 % more expected improvement per dollar.) There, `gpbo7`'s own GA found better designs
at every point and seed. Its operators add, drop and swap elements, which a generic mixed-variable GA does not.

**Later in the year it is not reliably better, and neither search converges.** At two later points of the same run, each
search ran at `gpbo7`'s budget (population 64, 25 generations, one polish start) and at old `gpbo_ga`'s (96, 60)
([`search_budget.py`](search_budget.py), [`search_budget/`](search_budget/)):

| Point (rows: strength, porosity) | Budget | gpbo7's GA + polish, 3 seeds (mean s) | MixedVariableGA + polish, 3 seeds (mean s) |
|---|---|---|---|
| day 270 (88, 148) | 64 × 25 | −12.15, −13.34, −13.54 (5 s) | −11.25, −12.09, −12.46 (5 s) |
| day 270 (88, 148) | 96 × 60 | −11.13, −12.03, −12.02 (11 s) | −12.02, −12.09, −11.53 (17 s) |
| day 333 (276, 327) | 64 × 25 | −13.45, −13.78, −14.24 (15 s) | −13.94, −13.98, −13.98 (14 s) |
| day 333 (276, 327) | 96 × 60 | −13.86, −13.57, −14.43 (41 s) | −14.59, −14.44, −13.48 (51 s) |

At day 270, at `gpbo7`'s budget, `MixedVariableGA` + polish beat `gpbo7`'s GA at every seed, by 0.9–1.3. At
`gpbo_ga`'s budget the two were level. At day 333 they were level at both budgets. Three seeds of one search differ
by up to 1.4 there, more than the gap between the searches. So late in the year the paired runs' picks were often
well short of the acquisition's maximum, and the budget cut made in round 7 for cost made that worse at day 270.

For the rerun: keep `gpbo7`'s GA, which is level or better in 3 of the 4 late comparisons. Restore `gpbo_ga`'s polish
(4 best and 3 random starts, 150 iterations), since the polish is what lifted `MixedVariableGA` most at day 270.
Take the best of several seeds per search, and check convergence by the seed spread at saved points.

**Settings at a bound.** `gpbo7` picks bounds far more often than chance:

- 98 % of its picks in the automated lab have at least one setting within 5 % of a bound, and 0.16–0.45 of its
  settings are at one (mean by seed). Seed 0 sets the amplitude at its ceiling in 66 % of picks, the scan speed in
  74 %, the superheat in 49 %, and the hatch at its floor in 61 %.
- Uniform random settings put a setting at a bound in 57 % of designs (1 − 0.9⁸), and random search's designs did in
  60 %. Old `gpbo`'s did in 75 %.
- Some of these bounds are where the twin's laws say the optimum is: finer powder at high amplitude, fewer cold
  melts at high superheat. Others are an extrapolating GP's usual pull toward the edges of the box.
- The paired check (step 8) shows that `gpbo7`'s failures don't pile up there, as `gpbo_ga`'s did: it failed 0.25
  designs per alloy tested, against old `gpbo`'s 1.92. Its failure model learned the corner, so no trust region was
  added. If a later check finds failures at the bounds, the published remedy is SCBO (TuRBO with constraints).

## 5. Fit cost

[`fitcost/fitcost.md`](fitcost/fitcost.md): old `gpbo`'s seed-0 rows from the automated lab (162 tests, 278 density
rows), replayed every 7 days.

| Rows | MAP fit (CPU s) | Add one row with `condition_on_observations` (CPU s) | NUTS fit (CPU s) |
|---|---|---|---|
| 25 | 2.3 | 0.007 | 22 |
| 50 | 0.4 | 0.005 | 17 |
| 100 | 0.8 | 0.007 | 29 |
| 200 | 2.4 | 0.010 | – |
| 400 | 28.5 | 0.020 | – |
| 800 | 216 | 0.091 | – |

The 400 and 800 rows are the trace's rows drawn again with 0.01 jitter, which makes the fits harder than fresh rows
would; they are an upper end. A fit grows much faster than the rows, and conditioning stays near zero. That is
where the round 6 estimate of 14,000–48,000 hours a run came from: a refit every 4 rows, with failures as GP rows.

Refitting when the rows have grown 10 % halves the fit CPU at weekly decision points: 15.7 against 36.8 s for
strength, and 25 against 43 s for porosity. At daily decisions the saving is larger, because many decisions add no
rows. Over the automated lab's 923 `gpbo7` searches (four seeds), the quantity models' 3,765 updates were 1,611 with
no new rows, 1,448 conditioned on new rows and 706 refits. Every update below 8 rows is a refit. Where the
hyperparameters were kept:

- RMSE on the next 30 days' rows was within 4 % of refitting every time;
- posterior means moved by a median 0.06–0.18 of the outcome's sd (at most 0.59);
- posterior sd was unchanged (median ratio 0.99–1.01);
- **porosity's calibration worsened**: log predictive density −7.3 against −4.8.

Held hyperparameters make an overconfident model a little more overconfident. For the rerun, refit porosity at
5 % growth, or use SAAS (step 3).

## 6. Copper's objective

The reported score (`campaign._cu_check`) compares the **long-term** corrosion rate with wrought C71500's, which is
6.65 µm/yr in every seed. The old planners compared the **30-day** reading with 9.0. `gpbo7` estimates each coupon's
long-term rate from its own readings. It fits the day 1, 3, 7 and 14 interim readings (corrected for the uncleaned
coupon) and the day-30 rate to the film-growth law the lab's immersion model states (`bo7.cu_rate_inf`). It then
compares the estimate with the score's stated reference.

Against the reported score, for 600 random designs at the standard settings and 600 at random settings, with true
strength, Ni and feasibility in both rules ([`cu_objective/`](cu_objective/)):

| Designs | Readings | Spearman, feasible: old / gpbo7 | Spearman, score above 0: old / gpbo7 | Planner's best of 10 is the score's best: old / gpbo7 |
|---|---|---|---|---|
| standard settings | noise-free | 0.70 / 0.88 | 0.78 / 0.83 | 0.66 / 0.83 |
| standard settings | noisy | 0.74 / 0.75 | 0.65 / 0.47 | 0.61 / 0.64 |
| random settings | noise-free | 0.78 / 0.93 | 0.87 / 0.94 | 0.79 / 0.92 |
| random settings | noisy | 0.78 / 0.79 | 0.85 / 0.82 | 0.78 / 0.77 |

With noise-free readings, which is what the GP converges to as rows accumulate, `gpbo7`'s objective ranks alloys
much closer to the score. One coupon's noisy readings are level with the old rule, because extrapolating to the
long-term rate amplifies noise (a log error of 0.16–0.19, against 0.07 for the 30-day reading).

**A judgment call to flag.** The reference 6.65 is the twin's truth for wrought C71500, a constant of the score
for every seed. I gave it to the planner as part of the objective, like the 0.995 density bar. It is not a hidden
property of any design the planner evaluates. Using the planner's own DED C71500 deposit as the reference instead
ranks *worse* than the old rule (0.55 noise-free), because DED C71500 is porous and corrodes about 1.5 times faster
than wrought. If the stated constant counts as hidden truth, the honest alternative is a lab action that immerses a
wrought C71500 coupon. The lab stocks C71500 plate as DED substrate, but the twin has no such action yet.

## 7. Audit items behind a switch

`opts["a7"]` (`twin/round6c.py`) holds a comma list of switches. Each is off by default, so old rows reproduce.
PR 595's and PR 601's own test files (14 files; not their `parts6` files, which need those PRs' checkouts) were run
at 75d0178 with `test_acqopt591.py` and `test_round7.py`: 114 passed, 85 expected failures that document old bugs,
none failed and none passed unexpectedly.

| Item | Switch | What it does | Test (`twin/tests/test_round7.py`) |
|---|---|---|---|
| Scatter from the part's own settings | `edge` | round 6c's `hetero` takes the edge from `part["proc"]`, not the design's first registered settings | `test_a7_edge_scatter_from_the_parts_own_settings` |
| Repeat lots keyed by composition and settings | `lots` | a composition proposed again at other settings is its own design, printed at its own settings; the alloy count stays by composition | `test_a7_lots_a_repeat_at_new_settings_is_printed_at_them` |
| Targets and oracle per seed at tuned settings | `targets` | T1 and T2 from each seed's own truth, every reference at 400 settings (`twin/targets7.py`, cached) | `test_a7_targets_are_each_seeds_own` |
| Crashed seeds are failures | (in the summary) | `paired7.py` counts a crashed run as best utility 0 | `test_a_crashed_seed_counts_as_a_failure` |

The repeat share per planner is in the paired check. The tests from PRs 595 and 601, run on the new planner:

- sealed truth: no planner file reaches `__self__`, `_lot_truth`, `_part_truth`, `.truth` or `demonstrated`, and
  `gpbo7` decides from a view with no campaign behind it;
- a design given up on is a failure, not work in flight;
- an admitted design is kept away from in the next view;
- copper rows sit at the tested deposit's own settings;
- no row cap (700 rows in, 700 in the model);
- resuming: a `gpbo7` restored from a `ckpt6` pickle makes the next decision exactly as the one that carried on;
- the daily plan never offers a pick that has been started since;
- `saasbo7`'s acquisition runs on fully Bayesian models for both metals.

22 tests, about two minutes on a busy runner (the two SAAS tests run short NUTS chains).

## 8. The paired check

**`gpbo7` won every paired comparison in which any planner scored, in both labs and both metals.**

- **Aluminum, automated lab:** its true best was 0.823 and 0.862 on seeds 0 and 3. On the same seeds random search reached 0.520 and 0.688, and old `gpbo` 0.665 and 0.754. It reached its seed's T1 on both seeds, and T2 on seed 0.
- **Aluminum, conventional lab:** it beat random search on both seeds by a little (seed 0: 0.780 against 0.738; seed 1: 0.723 against 0.669). It beat old `gpbo` by far: 0.451 and 0.000 on the same seeds, because old `gpbo` rarely leaves its start there.
- **Copper, automated lab, seed 3:** `gpbo7` found the best copper of any arm, 0.623, against old `gpbo`'s 0.371 and random search's 0.
- **Copper elsewhere:** on seed 0 no arm scored above 0, and in the conventional lab no arm did on any seed.

**This is a check, not a result:** two paired seeds for `gpbo7` in each lab, not the 12 or more a result needs.

**What ran.** One year (365 days) of round 6c with generous stock, in both labs, on seeds 0–3 where they fit.

- `gpbo7` ran from [ab1d8d7](https://github.com/vertical-cloud-lab/byu-vcl/commit/ab1d8d7). Its code is unchanged since; the two `saasbo7` fixes don't touch it.
- Every run was one thread under a 3 GB memory cap on this shared 4-CPU runner (AMD EPYC 9V74).
- True utilities come from the twin's hidden truth after each run, never during it.
- [`trace_row.py`](trace_row.py) makes the rows, [`paired7.py`](paired7.py) the tables and figures, and [`cost7.py`](cost7.py) the CPU-hours. Outputs are in [`paired/`](paired/); the rows, traces and decision logs are in `paired/runs/` and `paired/decisions/`.

Missing runs:

- **`saasbo7` was not a paired arm.** Its searches cost 5–16 `gpbo7` searches each (step 3), which would have taken the whole session. One `saasbo7` run in the conventional lab, started late at low priority, was stopped before its first decision.
- **`gpbo7`'s seeds 1 and 2 in the automated lab were stopped** at days 290 and 300 to give the conventional lab CPU. They have no row and are out of the means; their own measured best is in [`paired/paired7.md`](paired/paired7.md).
- Not run for time: `gpbo7` seed 2 (conventional lab), `gpbo7` seed 3 (conventional lab), random search seed 3 (conventional lab), old `gpbo` seed 3 (conventional lab), old `gpbo` seed 1 (automated lab), old `gpbo` seed 2 (automated lab).

| Lab | Campaign | Planner | Seeds (crashed) | Best true utility | New alloys tested | Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Repeat lots | T1 / T2 hits (own seed's targets) | T1 hits (round 6's) | CPU-h a run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | old gpbo | 2 (0) | 0.710 ± 0.062 | 164.0 ± 2.8 | 2.00 ± 0.11 | 3.00 ± 0.11 | 0.19 ± 0.05 | 0.00 ± 0.00 | 0 / 0 | 2 | 0.44 |
| automated lab | flaime_al | gpbo7 | 2 (0) | 0.843 ± 0.028 | 402.5 ± 16.3 | 0.32 ± 0.10 | 1.33 ± 0.09 | 0.39 ± 0.18 | 0.00 ± 0.00 | 2 / 1 | 2 | 2.44 |
| automated lab | flaime_al | random | 4 (0) | 0.579 ± 0.155 | 67.0 ± 16.7 | 6.91 ± 0.34 | 7.91 ± 0.34 | 0.10 ± 0.00 | 0.00 ± 0.00 | 0 / 0 | 3 | 0.23 |
| automated lab | onr_cu | old gpbo | 2 (0) | 0.186 ± 0.263 | 19.0 ± 12.7 | 1.55 ± 0.08 | 5.20 ± 1.55 | 0.11 ± 0.01 | 0.30 ± 0.10 | 0 / 0 | 0 | 0.44 |
| automated lab | onr_cu | gpbo7 | 2 (0) | 0.312 ± 0.441 | 25.5 ± 34.6 | 3.63 ± 4.77 | 20.04 ± 25.40 | 0.21 ± 0.04 | 0.18 ± 0.04 | 0 / 0 | 1 | 2.44 |
| automated lab | onr_cu | random | 4 (0) | 0.000 ± 0.000 | 24.0 ± 17.4 | 0.85 ± 0.49 | 4.29 ± 2.41 | 0.10 ± 0.01 | 0.20 ± 0.05 | 0 / 0 | 0 | 0.23 |
| conventional lab | flaime_al | old gpbo | 3 (0) | 0.150 ± 0.260 | 16.0 ± 12.3 | 7.79 ± 5.37 | 9.06 ± 5.49 | 0.11 ± 0.02 | 0.00 ± 0.00 | 0 / 0 | 1 | 0.21 |
| conventional lab | flaime_al | gpbo7 | 2 (0) | 0.751 ± 0.041 | 39.0 ± 8.5 | 1.52 ± 0.55 | 2.70 ± 0.55 | 0.16 ± 0.00 | 0.00 ± 0.00 | 1 / 0 | 2 | 0.43 |
| conventional lab | flaime_al | random | 3 (0) | 0.676 ± 0.059 | 12.0 ± 1.0 | 7.64 ± 0.43 | 8.80 ± 0.36 | 0.10 ± 0.02 | 0.00 ± 0.00 | 0 / 0 | 3 | 0.22 |
| conventional lab | onr_cu | old gpbo | 3 (0) | 0.000 ± 0.000 | 0.3 ± 0.6 | 7.00 | 20.00 | 0.11 ± 0.04 | 0.02 ± 0.03 | 0 / 0 | 0 | 0.21 |
| conventional lab | onr_cu | gpbo7 | 2 (0) | 0.000 ± 0.000 | 0.5 ± 0.7 | 7.00 | 20.00 | 0.09 ± 0.01 | 0.00 ± 0.00 | 0 / 0 | 0 | 0.43 |
| conventional lab | onr_cu | random | 3 (0) | 0.000 ± 0.000 | 1.0 ± 1.0 | 7.25 ± 3.89 | 15.75 ± 10.25 | 0.11 ± 0.03 | 0.00 ± 0.00 | 0 / 0 | 0 | 0.22 |

![paired check, aluminum](paired/paired7.png)

Paired differences in best true utility (same lab, campaign and seed):

| Lab | Campaign | Comparison | Seeds | Mean difference | Wins / losses | Per seed |
|---|---|---|---|---|---|---|
| automated lab | flaime_al | gpbo7 − random | 2 | +0.238 | 2 / 0 | +0.303, +0.174 |
| automated lab | flaime_al | gpbo7 − old gpbo | 2 | +0.133 | 2 / 0 | +0.158, +0.108 |
| automated lab | flaime_al | old gpbo − random | 2 | +0.105 | 2 / 0 | +0.145, +0.065 |
| automated lab | onr_cu | gpbo7 − random | 2 | +0.312 | 1 / 0 | +0.000, +0.623 |
| automated lab | onr_cu | gpbo7 − old gpbo | 2 | +0.126 | 1 / 0 | +0.000, +0.252 |
| automated lab | onr_cu | old gpbo − random | 2 | +0.186 | 1 / 0 | +0.000, +0.371 |
| conventional lab | flaime_al | gpbo7 − random | 2 | +0.048 | 2 / 0 | +0.042, +0.054 |
| conventional lab | flaime_al | gpbo7 − old gpbo | 2 | +0.526 | 2 / 0 | +0.329, +0.723 |
| conventional lab | flaime_al | old gpbo − random | 3 | -0.526 | 0 / 3 | -0.287, -0.669, -0.622 |
| conventional lab | onr_cu | gpbo7 − random | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| conventional lab | onr_cu | gpbo7 − old gpbo | 2 | +0.000 | 0 / 0 | +0.000, +0.000 |
| conventional lab | onr_cu | old gpbo − random | 3 | +0.000 | 0 / 0 | +0.000, +0.000, +0.000 |

**Why `gpbo7` did better on aluminum: it fails far less, so the same atomizer gives it many more alloys to test.**
On seed 0 in the automated lab:

| Seed 0, automated lab | random | old `gpbo` | `gpbo7` |
|---|---|---|---|
| designs started (one powder lot each) | 397 | 473 | 523 |
| failed | 348 | 311 | 102 |
| new alloys tested | 49 | 162 | 414 |
| failed: powder / atomizing / print density | 200 / 28 / 77 | 162 / 33 / 77 | 23 / 15 / 55 |
| first above 0, T1 reached, T2 reached (day) | 157, –, – | 178, –, – | 166, 271, 363 |

- **Lots are the limit.** On seed 0 the atomizer made 400–520 lots in the year whatever the planner.
- **`gpbo7` almost stopped making powder that fails.** It had 23 powder failures, against 162 and 200. The "made" classifier sees every lot, made or not.
- **Fewer prints miss the bar.** The density bar is a constraint of its acquisition, and its density model learns from the misses as rows.
- **So it tested 2.6 times as many alloys as old `gpbo`,** and its GP had that many more readings to learn strength and elongation from.

**Its picks are at the settings' bounds, but its failures are not.** 97 % and 87 % of its designs (seeds 0 and 3) have a setting within 5 % of a bound, and 0.52 and 0.26 of their settings are at one. That is far more than random search (0.10) or old `gpbo` (0.15–0.23). Yet it fails far less.

- **Step 1's concern does not recur.** `gpbo_ga`'s failures piled up in the corner where the twin's coarsening and flooding laws are unsourced. `gpbo7`'s failure model learned to avoid that corner.
- **The bounds it does pick are mostly where the twin's laws put the optimum.** On seed 0 it picks the amplitude at its ceiling (66 % of picks), the superheat at its ceiling (49 %), the scan speed at its ceiling (74 %) and the hatch at its floor (61 %). High amplitude and superheat give finer powder and fewer cold melts in the twin.
- So step 1 and step 2 together don't call for a trust region, and none was added.
- What its picks at the bounds do measure is the twin's assumed laws there (step 1's table). The lab would need to confirm those before trusting the corner.

**Its own best reading overshoots the truth.** `gpbo7`'s best measured utility at the year's end was 0.926 and 0.959, above each seed's oracle (0.871 and 0.899); the true best was 0.823 and 0.862. With 400 alloys each read once with noise, the highest reading is mostly noise. The planner's own incumbent is the noisy-EI baseline, so this doesn't mislead its search. But a lab would pick its "best" alloy by that reading, so the rerun should also report the true utility of the alloy the planner would recommend.

**Copper, seed by seed (automated lab):**

| Copper, automated lab | random | old `gpbo` | `gpbo7` |
|---|---|---|---|
| seed 3: best true utility, new alloys tested, large deposits built | 0, 37, 65 | 0.371, 28, 68 | **0.623**, 50, 89 |
| seed 0: best true utility, new alloys tested, large deposits built | 0, 8, 46 | 0, 10, 41 | 0, 1, 4 |

- On both seeds `gpbo7`'s copper searches began only on day 270–274, when the old planner's start had 3 tests. Its own designs had about 95 days to reach a 30-day immersion result.
- **On seed 3 they did.** It first scored above 0 on day 309 and tested 50 copper alloys, more than either other arm.
- **On seed 0 they didn't.** 16 of its copper designs passed the small build and then waited all year for a large deposit, and only 4 large deposits were built: old `gpbo` built 41 on the same seed, and `gpbo7` built 89 on seed 3.
- Its aluminum load was about the same on both seeds (414 and 391 alloys tested). So the busy aluminum campaign doesn't explain it on its own. I haven't found the cause in the engine's deposit queue; it needs a look before copper results are trusted.
- One year is too short for copper in any case. A coupon needs a deposit, machining and a 30-day immersion, and the old start takes most of the year. The five-year rerun can judge copper.

**In the conventional lab,** which starts about 100 aluminum designs a year, `gpbo7` failed 1.5 designs per alloy tested, against random search's 8.1, and so tested 45 and 33 alloys against random search's 11 and 12. Its true best was a little above random search's (seed 0: 0.780 against 0.738; seed 1: 0.723 against 0.669). With so few tests the GP has little to learn from in one year.

Aluminum's failed designs by the step that ended them (sum over seeds):

| Lab | Planner | atomize | powder | print: density | print: cracks | print: both | other |
|---|---|---|---|---|---|---|---|
| automated lab | old gpbo | 60 | 342 | 165 | 21 | 66 | 1 |
| automated lab | gpbo7 | 25 | 59 | 130 | 23 | 17 | 0 |
| automated lab | random | 113 | 993 | 449 | 92 | 200 | 0 |
| conventional lab | old gpbo | 39 | 131 | 45 | 13 | 22 | 0 |
| conventional lab | gpbo7 | 20 | 37 | 34 | 12 | 11 | 0 |
| conventional lab | random | 25 | 162 | 47 | 12 | 28 | 0 |

Designs started with any setting within 5 % of a bound, designs in flight at the end, and CPU-h per seed:

| Lab | Campaign | Planner | Any setting at a bound | In flight at the end | CPU-h per seed |
|---|---|---|---|---|---|
| automated lab | flaime_al | old gpbo | 0.78 ± 0.04 | 0.5 ± 0.7 | 0.63, 0.26 |
| automated lab | flaime_al | gpbo7 | 0.92 ± 0.07 | 4.5 ± 3.5 | 2.13, 2.75 |
| automated lab | flaime_al | random | 0.57 ± 0.02 | 0.0 ± 0.0 | 0.21, 0.24, 0.23, 0.24 |
| automated lab | onr_cu | old gpbo | 0.48 ± 0.01 | 14.0 ± 0.0 | 0.63, 0.26 |
| automated lab | onr_cu | gpbo7 | 0.67 ± 0.08 | 21.0 ± 1.4 | 2.13, 2.75 |
| automated lab | onr_cu | random | 0.45 ± 0.04 | 19.0 ± 7.3 | 0.21, 0.24, 0.23, 0.24 |
| conventional lab | flaime_al | old gpbo | 0.57 ± 0.07 | 3.3 ± 1.5 | 0.22, 0.23, 0.20 |
| conventional lab | flaime_al | gpbo7 | 0.67 ± 0.01 | 6.5 ± 2.1 | 0.43, 0.42 |
| conventional lab | flaime_al | random | 0.58 ± 0.09 | 2.0 ± 1.0 | 0.23, 0.23, 0.22 |
| conventional lab | onr_cu | old gpbo | 0.44 ± 0.09 | 9.7 ± 1.5 | 0.22, 0.23, 0.20 |
| conventional lab | onr_cu | gpbo7 | 0.40 ± 0.07 | 11.0 ± 0.0 | 0.43, 0.42 |
| conventional lab | onr_cu | random | 0.40 ± 0.09 | 9.7 ± 3.2 | 0.23, 0.23, 0.22 |

**Repeats.** No arm made a second powder lot of an aluminum composition it had already made (repeat share 0 for every arm). Copper's repeat lots are the lab's top-ups for large deposits, which `paired7.py` leaves out.

**Searches and model updates** (from the decision logs):

| Lab | Campaign | Planner | Searches a run | Per simulated day (run / last 60 days) | Median s a search | Picks with a setting at a bound | Updates |
|---|---|---|---|---|---|---|---|
| automated lab | flaime_al | gpbo7 | 266 | 1.08 / 1.38 | 19.1 | 0.93 | same 1250, cond 1010, fit 395 |
| automated lab | onr_cu | gpbo7 | 51 | 0.63 / 0.62 | 10.6 | 0.83 | same 346, cond 148, fit 118 |
| conventional lab | flaime_al | gpbo7 | 90 | 0.44 / 0.45 | 8.9 | 0.82 | same 615, cond 154, fit 126 |

**Leave-one-out parity and feature importances at frozen points.** At three decisions of `gpbo7`'s seed 0 in the automated lab, [`points.py`](points.py) refits each quantity model on that decision's rows.

- Each row is scored by BoTorch's leave-one-out (`gen_loo_cv_folds`, `batch_cross_validation`).
- Importance is 1 / lengthscale of each input, normalised.
- LOGO-CV holds out all rows of one composition. It scores about as LOO does, because nearly every row has its own composition.

| Point | Rows (strength, porosity) | LOO R²: strength / elongation / porosity / cracks | LOO z-sd (1 is calibrated) | Top features |
|---|---|---|---|---|
| day 214 ([parity](points/paired_d214/vertical_flaime_al_gpbo7_s0_d00036_parity.png), [importance](points/paired_d214/vertical_flaime_al_gpbo7_s0_d00036_importance.png)) | 13, 31 | 0.32 / 0.14 / −0.16 / 0.06 | 1.4–2.2 | few rows; no clear driver |
| day 270 ([parity](points/paired_d270/vertical_flaime_al_gpbo7_s0_d00108_parity.png), [importance](points/paired_d270/vertical_flaime_al_gpbo7_s0_d00108_importance.png)) | 88, 148 | 0.65 / 0.40 / 0.47 / 0.30 | 1.1–1.4 | strength: Mn, Sc, Cu; elongation: Mn; porosity: layer, power, hatch; cracks: Mg, Cu, Zr |


![leave-one-out parity, day 270](points/paired_d270/vertical_flaime_al_gpbo7_s0_d00108_parity.png)

![feature importance, day 270](points/paired_d270/vertical_flaime_al_gpbo7_s0_d00108_importance.png)

- **Calibration improves as rows accumulate,** but the MAP GP stays overconfident (z-sd above 1).
- **A reading of no cracks is a censored value treated as exact.** The section reports 0 below 0.02 mm/mm², and that enters the model as log(0.01), the column at −4.6 in the crack panel. A censored likelihood would be the correct model.

**CPU-hours.** Measured: one year on this runner, one thread a run.

| Lab | Planner | Seeds | CPU-h a run | 12 seeds | 16 seeds |
|---|---|---|---|---|---|
| automated lab | random | 0, 1, 2, 3 | 0.21, 0.24, 0.23, 0.24 | 2.8 | 3.7 |
| automated lab | old gpbo | 0, 3 | 0.63, 0.26 | 5.3 | 7.1 |
| automated lab | gpbo7 | 0, 3 | 2.13, 2.75 | 29.3 | 39.1 |
| conventional lab | random | 0, 1, 2 | 0.23, 0.23, 0.22 | 2.7 | 3.6 |
| conventional lab | old gpbo | 0, 1, 2 | 0.22, 0.23, 0.20 | 2.6 | 3.4 |
| conventional lab | gpbo7 | 0, 1 | 0.43, 0.42 | 5.1 | 6.9 |

The full rerun is 16 seeds, both labs and five years. Projected with [`cost7.py`](cost7.py) (assumptions in [`paired/cost7.md`](paired/cost7.md)):

| Run | CPU-h, year 1 (searches / engine) | Years 2-5: searches, refits (h) | Five years (h) | `saasbo7`, year 1 (h) |
|---|---|---|---|---|
| automated lab, s0 | 2.13 (1.90 / 0.23) | 151.4, 15.7 | 170.2 | 56.5 |
| automated lab, s3 | 2.75 (2.51 / 0.24) | 108.5, 24.9 | 137.1 | 69.6 |
| conventional lab, s0 | 0.43 (0.21 / 0.23) | 1.5, 0.0 | 2.9 | 2.2 |
| conventional lab, s1 | 0.43 (0.20 / 0.23) | 1.3, 0.0 | 2.7 | 2.1 |

- **`gpbo7` in the automated lab:** about 137–170 h a seed for five years, or about 2,459 h for 16 seeds. That is far below round 6's 14,000–48,000 h a run, which assumed failures as GP rows and a refit every 4 rows.
  - Searches make up most of it. The search rate stays at the end of year 1's (about 580 a year), and each search's CPU grows about linearly with rows.
  - Refits at 10 % growth add 16–25 h.
- **Cheaper levers for the rerun:** more picks per search (each search gives 3, and late in the year the lab starts all 3 within hours), or a sparse or subsampled GP for the acquisition once rows pass a few hundred.
- **`gpbo7` in the conventional lab:** about 3 h a seed for five years.
- **`saasbo7`:** about 63 h a seed for one year in the automated lab, and about 2 h in the conventional lab.
  - Five years in the automated lab is not practical as it stands. A NUTS fit took 222 CPU s at 327 rows and grows about as rows³, and its search cost 16 times `gpbo7`'s at 88–148 rows, more with more rows.
  - It needs a switch to the MAP GP past a few hundred rows, as round 6's `saasbo` switched at 898 results.
  - In the conventional lab it is affordable as it is.
- **Random search:** about 0.2 h a seed a year, the engine alone.

## Acceptance items (issues 593 and 594)

Each row is one of the two audits' checklist items for a new planner, judged for `gpbo7` (and `saasbo7` where it
differs). "Passes" means a test in `twin/tests/` or a count below shows it; "partly" says what is missing.

### Issue 593's checklist (14 items)

| # | Item | `gpbo7` | Evidence |
|---|---|---|---|
| 1 | Acquisition gap to a strong reference search, with times | partly | Step 4, with times: ahead of pymoo's `MixedVariableGA` (alone and polished) at the three early frozen points; behind by 0.9–1.3 in log acquisition at day 270 at its own budget; level at day 333. Neither search converges late in the year (three seeds differ by up to 1.4) ([`points/`](points/), [`search_budget/`](search_budget/)) |
| 2 | Every design meets every limit exactly; element order changes nothing | passes | Every pick goes through `Domain.make_exact` and `check_exact`; the mineral-burden cap is an exact limit (`test_mbs_cap_is_exact_and_matches_the_planners_rule`). `test_acqopt591.py`: `test_returned_designs_meet_every_limit_exactly`, `test_element_order_never_changes_a_result` |
| 3 | Each model holds every result; new rows change it | passes | `test_models_keep_every_row` (700 rows in, 700 in the model), `test_refit_at_growing_intervals_and_condition_in_between` |
| 4 | Every failure reaches the model, or the report says why not | partly | Aluminum: every lot, made or not, trains the "made" classifier; a build that missed the density gate is a row of porosity and cracks (`test_failures_go_where_they_have_measurements`). Copper: a stopped coupon's density and cracks are rows, but its interim corrosion readings are not a censored row of the rate model |
| 5 | Each row carries the settings its result was made at | passes | Rows take the lot's own atomizer settings and the part's own print or deposit settings (`test_copper_model_inputs_are_the_settings_of_the_tested_deposit`) |
| 6 | Pending from the engine by design id; none without work; modeled | passes | `work_state` (engine pending, by id); `X_pending` in qLogNEI; `test_a_design_the_planner_gave_up_on_is_no_longer_pending`, `test_an_admitted_design_is_kept_away_from_in_the_next_view` |
| 7 | Noise-free utility ranks alloys as the score does; constants sourced | aluminum passes; copper partly | Aluminum's utility is the score's rule on the planner's readings. Copper: Spearman 0.88–0.94 against the score with noise-free readings (0.70–0.78 before), not 1. The reference 6.65 is the score's own constant (flagged in step 6) |
| 8 | No hidden truth; a sealed-truth test passes | passes, one flag | `test_new_planners_never_reach_the_truth`, `test_gpbo7_runs_on_a_view_with_no_campaign_behind_it`. Flag: copper's stated reference 6.65 |
| 9 | Departures from the method listed; unit test against the reference on a toy problem; fallback rates | partly | Departures listed after these tables. No toy-problem test against `optimize_acqf`. Fallback: the old planner's start until three tests (`old_start` in the counts) |
| 10 | Fixed base samples; repeated picks agree; log-EI; noise-aware incumbent | passes | qLogNEI with a seeded `SobolQMCNormalSampler` (128 samples), the noisy baseline as incumbent; the resume test gives the same picks |
| 11 | Fair starts, settings freedom, fidelity, thinking time, decision delays | partly | Same start as old `gpbo` (its own start until three tests) and the same settings freedom. Thinking time is charged by its own laws (`think6`), and its daily plan is a decision delay old `gpbo` doesn't have. Random search charges none. No generated table |
| 12 | Random search over the same space, at least 12 paired seeds, censored days to target | partly | Random search is in, over the same constrained space, in both labs. Only 2 paired seeds of `gpbo7` per lab (a check, step 8). Days to T1 and T2 are censored at the horizon in `paired7.py` |
| 13 | Reproduces from its seed; resumes to the same row | partly | Resumes from a `ckpt6` pickle to the same picks (test). GP runs do not reproduce across CPU models (old `gpbo`: 0.665 here, 0.783 on a 7763) |
| 14 | Each item a test that runs in seconds | partly | 22 tests in `test_round7.py` (about 2 minutes, NUTS included); items 11 and 12 are not tests |

### Issue 594's checklist (11 items)

| # | Item | `gpbo7` | Evidence |
|---|---|---|---|
| 1 | Inputs are what was made | passes | As 593's item 5; with `a7.lots` two lots of one alloy at different settings are two designs (`test_a7_lots_a_repeat_at_new_settings_is_printed_at_them`) |
| 2 | Failures end pending work | passes | As 593's item 6; designs in flight at the year's end are designs with engine work (table above) |
| 3 | No accidental repeats | passes | No arm made a second powder lot of an aluminum composition (repeat share 0 in every run, step 8); copper's repeats are the lab's top-ups for large deposits |
| 4 | Every result reaches the model; no cap, stale cache, swallowed error, two-row hyperparameters | partly | No cap (test); hyperparameters refit at every new row below 8 rows. The daily plan offers picks up to a day old, by design. The "made" classifier swallows a fit error and keeps its unfitted state; a failed conditioning rebuilds with the old hyperparameters (logged) |
| 5 | The acquisition is optimized and checked | partly | Checked at frozen points against `MixedVariableGA` (593's item 1), but not converged late in the year; qLogNEI with fixed base samples (593's item 10); picks in a decision are taken in turn, each earlier pick in `X_pending` |
| 6 | No leaks | passes, one flag | As 593's item 8; `gpbo7` uses no proxy and no simulator node |
| 7 | Fair against the other arms; crashed seeds count as failures | partly | As 593's item 11; `paired7.py` counts a crashed run as best utility 0 (`test_a_crashed_seed_counts_as_a_failure`) |
| 8 | Search space traced; every bound enforced | partly | The space is `spaces.py`'s, every limit exact. Copper's 1,250 °C liquidus cap is a black-box constraint that only the funnel's screen applies, so `gpbo7` can still make copper designs that never score (594's B12) |
| 9 | Keeps working to the horizon | passes for aluminum | Aluminum's searches go on to the year's end in every run (decision logs). Copper's last search on seed 0 in the automated lab was on day 331, with 20 designs in flight to the end |
| 10 | Targets per seed at tuned settings; no run beats the oracle | passes | `targets7.py` (each seed's own T1, T2 and oracle at 400 settings); `paired7.py` checks every run-campaign against its seed's oracle and none is above it (step 8) |
| 11 | Departures, each with a one-seed ablation | partly | Ablations at frozen points, not campaigns: the search (step 4), the refit schedule (step 5), SAAS against MAP (step 3), copper's rule (step 6). No campaign ablation of the daily plan or of the "made" model |

**Departures from a plain BoTorch loop** (`qLogNoisyExpectedImprovement` maximised by `optimize_acqf`), each with
its reason:

1. **The search** is a GA plus BoTorch's gradient polish (`acqopt.optimize`), not `optimize_acqf` alone. The space
   has semicontinuous amounts, an element count and caps on amount × presence, which `optimize_acqf`'s linear
   constraints and `optimize_acqf_mixed_alternating` can't express (step 4).
2. **The acquisition** is log qLogNEI + log P(made) − log cost. It is EI per dollar on designs the lab can make; the
   cost is the thin wrapper asked for.
3. **Refits:** hyperparameters are refit at every 10 % more rows, with `condition_on_observations` in between
   (step 5).
4. **The daily plan:** a search's picks are offered for a day, less any started since (step 2).
5. **The old planner's start** runs until three tests, as old `gpbo`'s does.
6. **Copper's long-term rate** comes from the lab's film law fitted to each coupon's readings (step 6).
7. **A reading of no cracks** enters as log(0.01): a censored value treated as exact (step 8).
