# Issue 591: planners that optimize their acquisition

<!-- ANSWER -->

The twin's Bayesian-optimization planners used to pick their next alloy from a random list:

- `gpbo` and `saasbo` took the best of 384 designs from `pool`;
- `bofn3` and `pkgfn3` took at most 384 from the random stream of simulated compositions;
- process settings came from 64 or 128 random tries.

The replacements are new, separately named planners, so finished rows reproduce:

- `gpbo_ga`, `saasbo_ga` and `random_uniform` ([`twin/opt/gpbo_ga.py`](../../../../twin/opt/gpbo_ga.py));
- `bofn3_ga`, `pkgfn3_ga` ([`twin/opt/net_ga.py`](../../../../twin/opt/net_ga.py)).

They are built on [`twin/opt/acqopt.py`](../../../../twin/opt/acqopt.py), and the tests are in
[`twin/tests/test_acqopt591.py`](../../../../twin/tests/test_acqopt591.py). No experiment of the grid uses the new
names yet. Everything is simulated.

## What the search is

- **Variables.** One variable per element plus every process setting: 23 for aluminum, 14 for copper. An absent
  element is an exact 0 in its own variable, never a slot (facebook/Ax 727). The base metal is the remainder, so
  amounts sum to 100% exactly. Elements are held in alphabetical order, so the order a `Space` lists them in never
  changes a result (tested).
- **Limits, all checked exactly** (`Domain.check_exact`, in `Fraction` arithmetic):
  - bounds, and the 0.05 wt% floor on an element that is present;
  - the number of elements, now a real constraint. `Space.check` never checked it, and `perturb_design` could
    break it. Aluminum: 2–8, from FLAIME's plan of ternary to 9-component subsystems (DAL `consolidation-2`,
    `genesis-mission-proposal/flaime-genesis-proposal.tex`, as cited in `twin/spaces.py`). Copper: 1–8, with no
    cap, as in the ONR proposal (Sterling, 06:08). `Space`'s 1–6 for copper has no source. A cap is available
    (`Domain(..., k_range=)`) but off by default;
  - the linear caps: the base metal's minimum, and for aluminum Mg+Zn+Li, Cu+Mg and Sc+Zr;
  - copper's conditional rules, each a disjunction. Silicon follows the proposal's table, "silicon: below 7 %"
    (held as Al ≤ 6.999 on the grid). **This differs from the code:** `Space`'s rule, and so the old planners',
    allows silicon only where Al ≤ 3. `Domain(..., si_al_max=3.0)` restores the code's rule.

  Every pick is also put on the lab's 0.001 wt% grid (`Domain.to_grid`), with every limit still exact.
- **Sampling** is uniform on the constrained region (`Domain.sample_uniform`). The number of elements is uniform in
  its range, the choice of elements is uniform, amounts are uniform on the polytope (by rejection) and settings are
  uniform. Designs are never drawn and then scaled back inside the caps, which piles them up near the caps
  (facebook/Ax 903).
- **The GA** (pymoo 0.6.2) works on the whole vector. Crossover swaps elements and blends amounts. Mutation adds,
  drops or swaps an element and moves amounts and settings. A limit with an obvious nearest point is projected: an
  amount below the floor goes to 0 or the floor, extra elements are dropped, and values go to their bounds. Every
  other limit is handled by feasibility ranking: an invalid design is ranked by how far it breaks the limits, never
  scaled into range. The GA is seeded with the best results and the soundest parts plus a uniform sample, and it
  returns the exact design it scored. GP-BO and SAASBO run 96 designs for 60 generations per pick.
- **The gradient polish.** Once the GA has chosen the elements, BoTorch's `optimize_acqf` (SLSQP) polishes amounts
  and settings on the convex piece that holds the GA's design. Absent elements are fixed at 0, the caps and
  copper's active rule sides are passed in as linear constraints, there are several restarts, and the acquisition is
  in log form. A polished design is kept only if it scores higher and still meets every limit exactly.
- **Picks keep their distance** (net3's `D_TAKEN` and `D_BATCH`). A pick's composition features (amount over
  bound) sit at least 0.03 from every design tested or in flight, and 0.08 from the decision's earlier picks. This
  is a constraint in the GA and a check on the polish and the grid. The GA's seeds are first moved just outside
  those balls (`Domain.move_out`).

  Without the rule, the exact search re-picked designs in flight. The kriging believer gives such a design its own
  mean as a result, so when the GP rates it above the best, its EI stays at about mean − best. The first run picked
  one composition three times in a decision ([`early/`](early/)). The old list almost never drew a design that
  close, so it never needed the rule.
- **What each planner maximizes:**
  - **GP-BO and SAASBO:** log EI per dollar, the old acquisition in log form. The old planners clamp EI at 1e-12, so
    once the GP rates every candidate below the best, all score the same and the pick is the cheapest. SAASBO's EI
    is now averaged over the NUTS draws (the mean of each draw's EI, taken in logs). The old planner used one normal
    with the mixture's mean and variance.
  - **The networks, for new designs:** the value `_cands_new` ranks them by, network EI × chance of usable powder
    per bottleneck-hour. A GP emulator supplies the CALPHAD features inside the GA. Each week, the 16 best designs
    that keep the distances go to the real, charged calculation. Once calculated, they compete in each planner's
    own `_cands_new` with the stream's candidates, so the final choice is still each planner's. For pKGFN, the GA
    searches by this criterion (the one its shortlist uses), not by knowledge gradient.
  - **Their settings searches:** polished by gradients from the old trials.
- **The start.** Until the acquisition can rank designs (four results, not all the same), `gpbo_ga` and `saasbo_ga`
  run the old planner's own `propose`. A paired run therefore differs from the old planner only in the search. A
  uniform start scored 0 until day 310 in seed 0 ([`early/`](early/)).

## What Sterling's comments changed

| Comment | What the new planners do now | Where |
|---|---|---|
| 06:08: copper has no 6-element limit | 1–8 elements; a cap is optional and off by default | `acqopt.CU_K_RANGE`, `Domain(k_range=)` |
| 06:08: silicon in copper | Si only where Al < 7, per the proposal; the code's Al ≤ 3 differs and is kept as an option | `acqopt.CU_SI_AL_MAX`, `Domain(si_al_max=)` |
| 06:08: always include random search | `random_uniform` (every new design uniform on the same constrained region); random search is in every table and figure here | `gpbo_ga.RandomUniform`, `study.py`, `paired.py` |
| 06:30, 06:38: failed designs stay pending | Pending comes from the engine (`v["pending"]` and the steps queued), by design id. A design that was started and has no work left and no result counts as failed, never pending. Failures enter the GP as utility 0 (`FAILED_U`) | `gpbo_ga._Opt.work_state`; test `test_no_design_without_work_stays_pending` |
| 07:18: no silent GP cap | The new planners' GP keeps every row (`max_n = None`); a test fits 601 rows, then 602, and checks the model holds both | `_Opt._setup_opt`; test `test_new_planners_never_cap_their_gp` |
| 07:18: atomizer rows at the settings used | `bofn3_ga` and `pkgfn3_ga` build each atomize row from its lot's own settings (`L["proc"]`) | `net_ga._NetGA.datasets` |
| 07:18: SAASBO not averaging over draws | EI is averaged over the NUTS draws | `acqopt.LogEIPerCost` |
| 07:48: use libraries, not hand-written versions | See [the table below](#hand-written-pieces-and-the-built-in-that-should-replace-each) | |

## The fixed-model study

At 18 decision points the old planners actually faced, each search maximized the same function: the first pick's log
EI per dollar, on the planner's own fitted model held fixed (its posterior, its designs in flight as kriging-believer
rows, the day's cost line). The decision points are 12 from GP-BO (automated lab, seeds 0 and 1, days 168–308) and 6
from SAASBO (seed 0, days 170–242), saved by `snap.py`. Every pick also keeps 0.03 from the designs made or in flight.
The *reference* at a point is the best value any search reached with a design that meets every limit; "left behind"
is the reference's EI per dollar over the search's. Five repeats per search, two for the slow ones. Full tables:
[`study.md`](study.md). Everything is simulated.

| Search | EI per dollar left behind: median over points | worst point | picks exact | median elements | mean true utility of the pick | median seconds |
|---|---|---|---|---|---|---|
| Old list, the planner's own pick | 3.9× | 2.8e9× | 94% | 6 | 0.119 | 2.3 (with its fit) |
| Old list, fresh draws (384) | 3.1× | 5.3e8× | 96% | 6 | 0.149 | 0.22 |
| List of 65,536 | 1.8× | 9.7e5× | 97% | 6 | 0.122 | 31 |
| Random search (384) | 17× | 7.3e7× | 100% | 6 | 0.000 | 0.07 |
| Random search (65,536) | 5.2× | 2.0e5× | 100% | 6 | 0.059 | 8.1 |
| GA alone | 1.04× | 2.5× | 100% | 7 | 0.162 | 2.3 |
| **GA + gradient polish** (`gpbo_ga`'s search) | **1.01×** | **2.3×** | **100%** | 7 | 0.149 | 4.1 |
| Gradients alone, no element limit | 1.02× | 7.3e4× | **8%** | **12** | 0.127 | 33 |

(Per point, the mean over repeats; seconds are on a GitHub-hosted AMD EPYC 7763 shared by up to twelve processes.)

- **What the old search left behind.** The old planner's own pick reached a median 1/3.9 of the best EI per dollar
  found: 13× at GP-BO's points, 2.2× at SAASBO's. It was more than 2× short at 14 of 18 points, more than 10× at 6,
  and more than 1,000× at 3 (GP-BO seed 1, days 238, 252 and 285). At those three, every design in the list sat far in
  EI's tail. A list of 65,536 designs halves the median shortfall (1.8×) but still misses by 1e4–1e6× at two points.
- **The new search** reached the reference at the median point (1.01×), was within 2.3× everywhere, and met every
  limit exactly in every pick. Its worst point is SAASBO's day 219, a 16-draw mixture where the 65,536 list did
  better; there its repeats also spread most (sd 0.41 in logs). It beat the old planner's own pick at 17 of 18 points,
  by a median 1.37 in logs (3.9×).
- **The element limit costs nothing at the median.** Gradients alone, without the limit, reached about the same value
  (1.02×), but only 8% of their picks were legal: they used a median of 12 elements against a limit of 8, with
  amounts under the 0.05 wt% floor.
- **Random search** does worse than the old list (17× against 3.1× at 384 designs), because the old list also
  perturbs the best results so far.
- **Are the picks better?** Their true utility (the truth's, at the pick's own settings, the mean of 8 makes)
  favors the new search, weakly. GA + polish's picks scored above 0 in 22% of repeats (the old planner's own picks:
  17%; random search: 0% and 11%), mean 0.149 against 0.119. Point by point, the new pick scored higher at 4 points
  and lower at 3, and at the other 11 both scored 0: in the automated lab's first year most designs fail in the
  truth. A high EI per dollar is a bet on improvement, so 18 points test direction, not size.
- **The distance rule** changed GA + polish's value by a median 0.000 in logs against the first pass without it
  ([`notaboo/`](notaboo/)). The old planner's own pick broke it at 1 of 18 points.
- **This measures the search, on the old acquisition.** `gpbo_ga` now also counts the kriging believer's means in the
  incumbent (`KB_BEST`, below), which changes the function where a design in flight is rated above the best. The
  study keeps the old function so that the searches are compared on the same one.

![The same acquisition maximized by each search](study_methods.png)

![What each search left behind at each decision point](study_points.png)

### Copies in a batch: found in the paired run, fixed in `gpbo_ga`

The study looks at the first pick only. In the paired automated-lab run, `gpbo_ga`'s first eight decisions each picked
one design three times over: the same settings, compositions about 0.08 apart (the distance rule's floor), kernel
correlation at least 0.995 under the GP's own RBF kernel and lengthscales. The cause is the old planners' kriging
believer, which never raises the incumbent above the best measured result. A design the GP rates above that result
keeps an EI of about mean − best after it is believed, so an exact search returns it again, just outside the 0.08
rule. To a GP whose composition lengthscales are 4–7, 0.08 is nothing, and the settings are not spaced at all. The old
list escaped this only because it was random.

`gpbo_ga` and `saasbo_ga` now count the believed means of designs in flight and of earlier picks in the incumbent
(`KB_BEST`, `kb_incumbent`). That is how the kriging believer is defined (Ginsbourger et al. 2010), and how BoTorch's
qNEI treats pending points. `test_a_decisions_picks_are_not_copies` holds both directions at a saved decision point.

How often a decision held two picks closer than 0.15 in the GP's inputs (amounts over bounds, settings on their unit
range), measured by [`paired/batch_copies.py`](paired/batch_copies.py):

<!-- COPYTABLE -->

With few results the GP's lengthscales are long (median 11–15), so every pair of designs looks alike to it: kernel
correlation alone overstates copies early in a run.
<!-- COPIES -->

<!-- PAIRED -->

## Thinking time

A decision is charged `opt_acq_s` seconds on the reference machine, a law in the work done (`gpbo_ga.OPT_LAW`),
never the clock, so runs reproduce:

t = picks × c0 + n_GA (g1 + g2 S N²) + n_polish (p1 + p2 S N²),

where N is the posterior's rows (results and designs in flight) and S its draws (1 for GP-BO, 16 for SAASBO). The law
in the code was fitted to the first pass's 85 timed searches ([`notaboo/laws.json`](notaboo/laws.json): median error
18%, GA 10%, polish 34%). A refit on the final pass's 90 searches, SAASBO's included ([`laws.json`](laws.json)),
charges 0.74–1.30× as much over N = 50–2,000 and S = 1–16, with a worse fit (polish 77%), so the code keeps the first
law. Both are CPU seconds on a shared 7763 divided by 2.1. A GP-BO pick costs about 0.7 s at 300 rows and 7.6 s at
2,000; a SAASBO pick 3 s at 300 rows. The N² term is extrapolated past the 421 rows it was fitted on.

## Issue 593's checklist, item by item

This is the audit's acceptance test for a new planner
([issue 593](https://github.com/vertical-cloud-lab/byu-vcl/issues/593#issuecomment-8058643769)). PR 595's tests are on
another branch and were not run here.

| # | Item | Status | Evidence, or what is missing |
|---|---|---|---|
| 1 | Acquisition gap on frozen models, and time | Done for GP-BO and SAASBO; not done for the networks | [The fixed-model study](#the-fixed-model-study) |
| 2 | Every design meets every limit exactly; element order changes nothing | Done | `check_exact` on every pick and finalist; tests for exact limits, order invariance, known optima with an element limit, the grid |
| 3 | Rows equal the results in the view, no silent cap, new rows change the model | Partly | The new planners' GP keeps every row (tested). Round 6c already uncaps every network node (`uncap`). The CALPHAD emulator's 256 rows are a documented subsample (above). Rows held against the view at every decision: logged (`n_obs`, `n_failed`, `n_inflight`), not tested |
| 4 | Failures and stopped tests reach the model | Partly | GP-BO and SAASBO learn a failed design as utility 0. Stopped (censored) tests are not handled; the networks are as before |
| 5 | Each row carries the settings it was made at | Partly | The networks' atomize rows use the lot's settings. No test here (PR 595 has one) |
| 6 | Pending from the engine, by design id; a design with no work left is not pending | Done for GP-BO and SAASBO (tested) | Pending designs enter as kriging-believer rows, not fantasies. The networks use `v["pending"]` as before |
| 7 | The utility ranks alloys as the reported score does | Not done | Copper's planners still aim at a different objective from the reported score (rank correlation 0.72–0.78 in the audit) |
| 8 | No hidden truth | Not tested here | The new planners see only what the old ones see (`view()`). PR 595's sealed-truth test was not run on them |
| 9 | Departures from the method listed; unit test against the reference; fallback rates | Partly | Departures: the kriging believer (with its means in the incumbent) instead of fantasies, EI per dollar, the old start, the distance rule. Log EI comes from BoTorch's helper, but there is no toy test against `qLogEI`, and no KG. Fallback rates: <!-- FALLBACK --> |
| 10 | Fixed base samples, repeated picks agree, log EI, a noise-aware incumbent | Partly | GP-BO's EI is analytic; SAASBO averages over its draws; the network value uses fixed common random numbers. Repeated searches agree: the median spread of GA + polish's value over five seeds is 0.013 in logs (1% of EI per dollar), against 0.16 for the old list (the study). Log EI: yes. The incumbent is the best measured result or believed mean, not noise-aware |
| 11 | Same starts, start-up rule, settings freedom, thinking-time accounting and delays | Done, with one difference by design | Paired runs share the lab, stock, seed and start (the old planner's own), and thinking time is charged from a law. The new planners search the settings continuously, where the old ones tried 64 or 128: that is the difference under test |
| 12 | Random search, 12 paired seeds, days to target censored at the horizon | Partly | Random search is in every table and figure. One seed an arm here (a hosted-runner check), not 12; the first day above 0 is reported, not days to target |
| 13 | Reproduces from its seed, resumes from a checkpoint to the same row | Partly | Thinking time comes from a law, never the clock. Resuming was not tested for the new planners |
| 14 | Each item a test that runs in seconds | Partly | 28 tests in `test_acqopt591.py`, about 3 minutes in all; items 3–5, 7, 8 and 13 have no test here |

## Hand-written pieces and the built-in that should replace each

Sterling asked (07:48) for library built-ins wherever one fits.

- **Built-ins used:** pymoo's GA machinery (`GA`, `Problem`, feasibility ranking), BoTorch's `optimize_acqf` with
  linear `inequality_constraints`, BoTorch's `_log_ei_helper` for log EI, and the old planners' own model fits.
- **Hand-written:**

| Hand-written here | Why | The built-in that should replace it |
|---|---|---|
| `acqopt.Post`: the GP posterior rebuilt in numpy and torch from the old planners' fitted numbers (TinyGP's RBF, TinySAAS's Matérn-5/2 draws), plus the kriging believer's rows | The new planners keep the old models and fits, so a paired run differs only in the search. Direct squared distances also rule out issue 557's crash | BoTorch `SingleTaskGP` (with `Normalize` and `Standardize`) fit by `fit_gpytorch_mll`, and `SaasFullyBayesianSingleTaskGP` fit by `fit_fully_bayesian_model_nuts`; their `posterior()` |
| TinyGP and TinySAAS themselves (the old planners' models, used unchanged) | Not touched in this branch | The same two BoTorch models |
| `log_ei`, `LogEIPerCost`: analytic log EI (BoTorch's `_log_ei_helper`) minus log cost, averaged over draws | EI per dollar with the twin's cost line; BoTorch has no cost-weighted analytic log EI | `LogExpectedImprovement` or `qLogExpectedImprovement` on the model above, divided by the cost in a thin wrapper (only the cost stays custom). On a fully Bayesian model BoTorch averages over the MCMC draws itself |
| The kriging believer: designs in flight and earlier picks enter as rows at the posterior mean | The old planners' rule, kept so the comparison isolates the search | `qLogNoisyExpectedImprovement` with `X_pending` (fantasized outcomes), the picks made in sequence by `optimize_acqf(..., sequential=True)` |
| The incumbent is the best observed result | As the old planners | `qLogNoisyExpectedImprovement`'s noise-aware incumbent (the audit's item 10) |
| `Domain.sample_uniform`: the support drawn, then amounts by rejection in the polytope | The element count and the floor make the region a union of polytopes that no sampler covers | Within a support, BoTorch's `get_polytope_samples` (hit-and-run). The support draw and copper's disjunctions stay custom |
| The GA's operators (`acqopt._ops`: add, drop and swap elements; blend amounts; project the floor and the count) on pymoo's `GA` | pymoo has no operators that keep an element count and a semicontinuous floor | pymoo's `MixedVariableGA` with an on/off variable per element plus amounts, or BoTorch's `optimize_acqf_mixed_alternating` with binary on/off variables |
| `polish` | Already BoTorch's `optimize_acqf`; custom only in fixing the support and copper's rule sides | (none needed) |
| `Domain.check_exact`, `make_exact`, `to_grid`, `move_out`, `taboo_g` | Exact arithmetic on the lab's 0.001 wt% grid, and the distance rule; no library does either | Keep. The distance rule could become a nonlinear inequality constraint in `optimize_acqf` |
| `CostModel`: the cost line from `cost_new`, checked against it | The twin's own pricing | Keep |
| `net_ga`'s CALPHAD emulator: one twin `Node("gp")` per feature, on 256 rows (the newest 128 plus 128 at random) | Speed: a 500-row fit took about 100 s on a loaded runner. The emulator only guides the GA, and the finalists get the real calculation | `SingleTaskGP` per feature, or one `ModelListGP` |
| `net_ga`'s value function: network EI × chance of usable powder per bottleneck-hour, Monte Carlo through the nodes with common random numbers | The old `bofn3`/`pkgfn3` shortlist criterion, so the paired run differs only in the search | For `bofn3_ga`, the BOFN reference code's Gaussian-process network and network EI (Astudillo & Frazier 2021). For `pkgfn3_ga`, `partial_kgfn`'s network and its fantasy-based partial knowledge gradient |
| Ax: not used | Ax's parameter constraints are linear only: no semicontinuous floor, no element count (facebook/Ax 727), no disjunctions such as copper's rules | Ax would fit a settings-only search |

## The full rerun: proposal and cost

No ORC jobs were started. CPU-hours below are on the reference machine (one AMD EPYC 9V45 core), as
[`out/twin6/slices/`](../../slices/) counts them.

**First: `saas` becomes `saas_ga`.** It keeps the same 16 seeds, both labs, generous stock and five years (round 6c),
with `gpbo_ga`, `saasbo_ga` and `random_uniform` in place of `gpbo` and `saasbo`: 96 runs in place of 64.
`decade_saas` (48 runs, ten years) would follow the same way.

| Arm | Old arm, h a run | Search added, h a run | Runs |
|---|---|---|---|
| conventional `gpbo_ga` | 1.3 | 0.1 | 16 |
| conventional `saasbo_ga` | 10.8 | 0.2 | 16 |
| conventional `random_uniform` | about 0.8 (engine only, as the expert arm) | 0 | 16 |
| automated `gpbo_ga` | 37.1 | 1.9 | 16 |
| automated `saasbo_ga` | 175.1 | 5.4 | 16 |
| automated `random_uniform` | 0.8–2.9 (engine only) | 0 | 16 |

The search's share is the thinking-time law summed over a run's picks. That assumes one pick per result: 1,950
aluminum and 502 copper results in five years of the automated lab, and 367 and 22 in the conventional lab
([`saas/cost.md`](../../saas/cost.md)). It also assumes 150 designs in flight in the automated lab and 15 in the
conventional one, and SAASBO's switch to the default GP at 898 results. Under those assumptions the search adds about
5% to `saas`'s 3,589 h, for about 3,750 h in all, nearly all of it the automated lab's SAASBO, which goes to ORC as
`saas_orc` did.

<!-- FAILCOST -->

**Not yet: the networks.** `bofn3_ga` and `pkgfn3_ga` would replace the network arms of `arms`, `g_arms`,
`g_arms_cap`, `decade_bofn3` and `decade_pkgfn3`. They should wait for pKGFN's fantasy-based KG (`partial_kgfn`) and
the copper objective fix: rerunning before then would measure a better search on top of known faults.
In the paired conventional run, `bofn3_ga`'s year took about as long as the old planner's (4,724 s of wall time
against 8,976 s for two years, both on the shared runner). It charged less thinking time: 0.63 h for aluminum by day 365,
against 1.03 h. Its GA ran 39 times for aluminum and 16 for copper, at about 1,600 evaluations a run. So the networks'
rerun would cost about what the old arms do: 2.1 h a run in the conventional lab, and 40–50 h (capped) or 700–1,000 h
(uncapped, ORC) in the automated lab.

## Files

| Path | What | Size |
|---|---|---|
| `snap.py` | Runs an old planner in the twin and saves every second fresh decision: the fitted posterior, the designs in flight, the data, the cost line, the 384 designs it scored and its picks | |
| `snaps/` | The saved decision points: the old planners' fitted models at intervals (345 files, three runs) | 22 MB |
| `study.py` | The fixed-model study (`run`, `report`, `laws`) | |
| `study.jsonl` | One row per decision point, method and repeat | <!-- SZ_JSONL --> |
| `study.md`, `study_methods.png`, `study_points.png` | The study's report and figures | |
| `laws.json` | The thinking-time law fitted to the study's timed searches | |
| `logs/` | Repeat 0's GA log at each decision point: every generation's population, values and violations | <!-- SZ_LOGS --> |
| `notaboo/` | The study's first pass, before the distance rule | 3.7 MB |
| `early/` | The first `gpbo_ga` run (one year) and the first `bofn3_ga` GA weeks, before the distance rule and the old start | 3.0 MB |
| `paired.py` | The paired comparison: old, new and random search at the same day | |
| `paired/run_row.py` | Makes one row of a paired campaign | |
| `paired/rows/` | The paired campaigns' rows (`bench6.simulate` output, pickled) | <!-- SZ_ROWS --> |
| `paired/logs/` | The new planners' decision logs in those runs (`TWIN_ACQOPT_LOG`): every decision's data, fitted posterior, cost line, GA generations, polish and picks | <!-- SZ_PLOGS --> |
| `paired/paired.md`, `paired.png`, `paired.json` | The paired comparison | |

<!-- LARGER -->

### How to remake

From `vertical-lab/`, with round 6's requirements (`out/twin6/requirements.txt`) and pymoo 0.6.2. Every run is
deterministic on one CPU model; these were made on GitHub-hosted AMD EPYC 7763s.

```bash
# decision points
python out/twin6/checks/acqopt591/snap.py vertical gpbo 0 730 2 /tmp/snaps     # stopped at day 308
python out/twin6/checks/acqopt591/snap.py vertical gpbo 1 365 2 /tmp/snaps     # stopped at day 285
python out/twin6/checks/acqopt591/snap.py vertical saasbo 0 365 2 /tmp/snaps   # stopped at day 245
# the study: six decision points a run, evenly spaced over those with at least six results that differ
python out/twin6/checks/acqopt591/study.py run /tmp/snaps --per-run 6 --reps 5 --workers 2
python out/twin6/checks/acqopt591/study.py run /tmp/snaps --methods uniform384,uniform65k   # adds methods to done points
python out/twin6/checks/acqopt591/study.py report
python out/twin6/checks/acqopt591/study.py laws
# the paired campaigns: three rows each, then the comparison
R=out/twin6/checks/acqopt591/paired
TWIN_ACQOPT_LOG=/tmp/logs python $R/run_row.py conventional gpbo_ga 0 730 /tmp/new.pkl.xz   # and gpbo, random_uniform
python $R/run_row.py vertical gpbo 0 365 /tmp/old_v.pkl.xz                                   # and gpbo_ga, random_uniform
python $R/run_row.py conventional bofn3_ga 0 365 /tmp/net.pkl.xz --r6g                       # and bofn3, random_uniform
python out/twin6/checks/acqopt591/paired.py OLD NEW RANDOM [OLD NEW RANDOM ...]
```

`TWIN_ACQOPT_LOG=<dir>` makes the new planners log every decision under `<dir>/<campaign>_<policy>_s<seed>/`, and
`TWIN_ACQOPT_LOG_FULL=1` adds every generation's whole population.
