# Round 7 of issue 591: GP-BO and SAASBO on BoTorch's own models, with failures handled

Draft, in progress. Everything here is simulated, in the digital twin. No ORC or batch jobs were started.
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
- The paired check's failure table (step 8) shows whether `gpbo7`'s failures sit there, as `gpbo_ga`'s did. No trust
  region was added in this round. If they do, the published remedy is SCBO (TuRBO with constraints), and it belongs
  in the rerun.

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

Running. See the tracking comment on PR 604.
