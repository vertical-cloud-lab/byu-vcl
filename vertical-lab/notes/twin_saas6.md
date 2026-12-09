# Digital twin: SAASBO at BoTorch's default settings, and what a full campaign costs (issue 551)

Asked on issue 551 (2026-12-09): round 2 found SAASBO worse than the default GP ([`twin_round2.md`](twin_round2.md)
§5.5), but it ran lighter than BoTorch's defaults. Build a SAASBO arm on round 6c's engine at BoTorch's default NUTS
settings, refit at every new result, with nothing else cut, and the same for BOFN's nodes if that's natural. Time
every fit and acquisition and keep the times. Time one fit on the runner at n = 25 to 200. Write the ORC timing
study. Estimate what a full arm costs. The work is on PR #552 (branch `claude/issue-551-20261209-0414`, based on
`claude/twin-round6`). Everything here is simulated.

## 1. What was built

### 1.1 One fit, as BoTorch makes it

**BoTorch 0.18.1 fits its fully Bayesian models with NumPyro's NUTS on JAX, not with Pyro.** Round 6's pinned
environment (`out/twin6/requirements.txt`) has no JAX, so no SAAS fit could run in it.
[`out/twin6/requirements-saas.txt`](../out/twin6/requirements-saas.txt) adds what `botorch[fully_bayesian]` brings:
jax and jaxlib 0.9.2, numpyro 0.22.0, ml_dtypes, opt_einsum and multipledispatch.

A fit is `fit_fully_bayesian_model_nuts` at its own defaults, read from BoTorch's signature
(`saas6.nuts_defaults`) so they track the installed version:

* 512 warm-up steps and 256 samples, thinned by 16, so 16 hyperparameter draws are kept;
* maximum tree depth 6 and a dense mass matrix.

The model is BoTorch's `SaasFullyBayesianSingleTaskGP`: a Matérn-5/2 kernel with half-Cauchy SAAS lengthscales, an
outputscale, a constant mean and noise. Predictions are the mixture over the 16 draws.

[`twin/opt/saas6.py`](../twin/opt/saas6.py) `fit_nuts` is BoTorch's function line for line, with two departures:
the progress bar is off, and the chain's diagnostics are collected. Neither changes a draw, and
`test_fit_nuts_is_botorchs` checks the draws against BoTorch's own function, bit for bit. The diagnostics are the
step size, each draw's tree depth and leapfrog steps, acceptance, divergences, effective sample size, split R-hat,
and JAX's compile time.

Three things about JAX matter for cost and reproducibility:

* **Float32.** JAX computes in float32 unless `jax_enable_x64` is set, and BoTorch doesn't set it. That is BoTorch's
  default, so it is kept. `TWIN_SAAS_X64=1` turns float64 on, and every row says which precision it used.
* **Compiling.** JAX traces and compiles the model again at every new n, because the shapes change. That costs 4 to
  10 s a fit on the runner, most of a fit at n ≤ 50, and about 6 % of a five-year run's NUTS time.
* **Threads.** XLA's flags don't limit JAX 0.9.2's CPU threads, but the process's CPU affinity does. At n = 50,
  d = 23, a fit took 12.3 s wall and 27.7 s CPU unpinned, and 13.1 s wall and 13.1 s CPU pinned to one CPU. So the
  timing fits pin each fit (`bench --cpus`), and every row records the CPUs it could use.

### 1.2 SAASBO (`saasbo`)

`SAASBO6` is round 3's GP-BO (`policies3.GPBO3`: expected improvement per dollar over a pool, 3 picks per decision,
the kriging believer for designs in flight) with a `SaasNode` for its GP. `TinySAAS` replaces `TinyGP`: the same
algebra in numpy over the mixture of the 16 draws, matching `Node.predict` to about 1e-11. `gpbo` is the same policy
with BoTorch's default GP. The two arms therefore differ only in the model and its fit.

| | Round 2's SAASBO (`gp.Node`, `saas_nuts`) | This arm (`SaasNode`) |
|---|---|---|
| Warm-up, samples, thinning | 128, 128, 8 (16 kept) | 512, 256, 16 (16 kept): BoTorch's defaults |
| Tree depth | 6 | 6 |
| A fresh chain | when the data grew by 4 points and by half (about 6 a simulated year) | at every new result |
| Between chains | the last chain's draws reused on the new data | none: every n has its own chain |
| Chain seed | the node's seed + n | the same |
| Engine | round 2's | round 6c's (`bench6._cfg(..., r6c=True)`, the grid's) |

A new result is a new `demonstrated` row of the campaign, the GP's data. GP-BO proposes space-filling designs until it
has 4, so the first fit is at n = 4.

### 1.3 BOFN with SAAS nodes (`bofn3_saas`): natural, and built

The networks' nodes are `gp.Node` objects, and `SaasNode` is a subclass with the same data rule, so swapping them in
needs no change to the network code. `BOFN6SAAS` is round 6's BOFN (`net6.Net6`, time-aware EI, as `bofn3`). It uses
SAAS nodes where round 2's BOFN-SAAS put the SAAS prior, on the high-dimensional nodes:

* aluminum: print (2 outputs), section (2) and PIP (3);
* copper: DED (3), PIP (3) and screen (2).

Atomize, test, tensile, immersion and interim immersion keep the default GP. Each output of a node is its own GP
with its own chain, refit at every new row of that node, up to the networks' cap of 300 rows (`net3`).

Two differences from round 2 matter. Round 2's BOFN-SAAS used the SAAS prior at its MAP point (`saas_map`), not
NUTS. And the per-row refit makes BOFN-SAAS the most expensive arm here: up to 7 or 8 chains whenever a node gains a
row.

### 1.4 The experiments and the tests

`bench6` has three new experiments, none run yet:

| Experiment | Arms | Tier |
|---|---|---|
| `saas` | `gpbo` and `saasbo`, both labs, generous stock, five years, 12 seeds | 8 |
| `saas_bofn` | `bofn3_saas` in both labs | 9 |
| `decade_saas` | `saas` over ten years | 9 |

Their run times come from the cost model (§4) through `out/twin6/saas/cost.json` (`bench6.saas_costs`), so the
grid's `timings` and `test_grid` cover them.

[`twin/tests/test_saas6.py`](../twin/tests/test_saas6.py) has 10 tests, all passing:

* the defaults are BoTorch's, and the draws equal BoTorch's;
* a chain at every new result, and none when nothing changed;
* the same data as `gp.Node` (non-finite rows dropped, the cap);
* `TinySAAS` equals the node's own posterior, and its kriging believer equals a BoTorch model given the same rows;
* the record and its fold;
* the policies and the experiments;
* a fitted node survives round 6's checkpoint (`ckpt6`, cloudpickle) and draws, after it, exactly what an unbroken
  run draws;
* a short SAASBO run.

The checkpoint test matters because a five-year SAASBO run in the automated lab is longer than a hosted job, so the
grid has to carry it across waves (§4.3).

## 2. The data rule, and the cap

### 2.1 Parity with the default GP

`SaasNode.fit` applies `gp.Node.fit`'s data rule line for line:

* rows with a non-finite value are dropped;
* at most `max_n` rows are kept (the newest half, and a random half of the rest);
* the targets are standardized.

So SAASBO's GP and GP-BO's GP see the same rows at every decision (`test_saas_node_keeps_the_default_gps_data`).

### 2.2 Refit at every new result

`SaasNode` runs a fresh chain whenever its row count changes, ignoring `refit_every` and the growth factor that space
the default GP's hyperparameter refits. That is the "refit at every new result" asked for. Nothing else is cut.

The GP is refit when the policy is asked to decide, though, and results that come back between two decisions share a
fit. In the conventional lab's two-year SAASBO run (§5), aluminum gained 112 results past its third and got 59
chains: the data grew by 1 at 19 of them, by 2 at 30, by 3 at 7 and by 4 at 3. That is the default GP's schedule
too: it is rebuilt at the same calls.

### 2.3 The cap: a GP stops learning once its data pass `max_n` (pre-existing, both arms)

`gp.Node.fit` subsamples to `max_n` rows when the data exceed it (600 for GP-BO, 300 for the networks' nodes), and
then returns early if `len(y) == self.n`. After the first fit at the cap, every later call has exactly `max_n` rows
after subsampling, so the early return always fires and the model is never rebuilt. **Past the cap a GP stops
learning: it keeps its first `max_n` rows for good.** The "newest half" rule never takes effect.

This dates from round 2 and applies to the default GP as much as to the SAAS one. `SaasNode` copies it on purpose,
because changing it for one arm alone would make the comparison unfair. Fixing it would change every committed row
whose GP passed its cap, so it is reported here, not fixed. In round 6c:

* **GP-BO and SAASBO** reach 600 results in the automated lab's aluminum campaign in the second year and in copper
  in the fourth (§3). They decide from their first 600 results after that.
* **The networks' nodes** (`bofn3`, `pkgfn3`) cap at 300 rows. In tier 1, the automated lab's BOFN arm did about
  2,250 copper PIPs and 1,950 screens in two years, so those nodes stopped learning within months. That bears on
  round 6's network results, not just this arm.

It also sets the SAAS arm's cost. As the code stands, fits stop at the cap. If the rule is fixed to take in each new
result, a SAASBO run fits a chain at n = 600 at every decision past the cap, and the arm costs 5 to 7 times more
(§4, `refresh_past_cap`).

## 3. How many results a five-year campaign reaches

These are round 6c's pilot runs ([`out/twin6/checks/r6c/pilot.md`](../out/twin6/checks/r6c/pilot.md): the fast
arm, five years, seeds 0 and 1). The cost model updates them from a five-year GP-BO run once one is kept. A result
is one row of the GP: a `demonstrated` part.

| Lab | Campaign | 1 year | 2 years | 3 years | 5 years | 10 years (extrapolated) |
|---|---|---|---|---|---|---|
| Automated | aluminum | 313-431 | 831-1,118 | 1,405-1,505 | **1,969-2,297** | about 3,100-4,500 |
| Automated | copper | 3-50 | 268 | 496-515 | **1,011-1,022** | about 2,200-2,300 |
| Conventional | aluminum | 73-84 | 163-168 | 243-251 | **327-407** | about 520-760 |
| Conventional | copper | 1-2 | 6-7 | 11-13 | **21-24** | about 55 |

Round 6c builds the automated lab in its first year. The cell comes online around days 160 to 210 and the whole lab
around days 250 to 310, so results come slowly at first: a 180-day SAASBO run in the automated lab
(`out/twin6/saas/runs/`) had 1 aluminum result and no copper, so it made no fit. Over five years, the automated lab's
GP reaches its cap of 600 in both campaigns. The conventional lab's aluminum GP reaches about 370 results, and nears
the cap only in the decade. Its copper GP never gets past a few dozen.

So the n that matter run to 600. The runner timed 25 to 200, and the ORC study times 25 to 600.

## 4. What it costs

### 4.1 The record, and the runner's fits

Every NUTS fit and every acquisition is a row of [`out/twin6/saas/timings.jsonl`](../out/twin6/saas/timings.jsonl).
Its schema is in [`out/twin6/saas/README.md`](../out/twin6/saas/README.md), and
[`timings.md`](../out/twin6/saas/timings.md) shows it as tables. A row records:

* wall and CPU seconds, n, d, and the campaign or run;
* the NUTS settings, and the step size, tree depth and leapfrog steps the chain reached;
* the hardware: CPU model, cores, threads, the CPUs allowed, and the GPU;
* the torch, Pyro, BoTorch, NumPyro and JAX versions, and the commit.

Each process writes its own shard, and `python -m twin.opt.saas6 fold` merges them, so later runs and the ORC study
add to the same file.

One fit per campaign and n on the runner: Intel Xeon 6975P-C, 2 cores and 4 threads, the fit pinned to one CPU,
float32, BoTorch 0.18.1, NumPyro 0.22.0, JAX 0.9.2. The data are the compositions a real campaign tested, each at
the oracle's best of 8 process settings.

| Campaign | d | n | Wall s | Compile s | Step size | Tree depth, mean (max) | Leapfrog steps | Divergences |
|---|---|---|---|---|---|---|---|---|
| aluminum (FLAIME) | 23 | 25 | 12.2 | 10.5 | 0.367 | 3.90 (4) | 3,624 | 0 |
| | | 50 | 9.3 | 7.5 | 0.367 | 3.82 (5) | 3,480 | 0 |
| | | 100 | 16.8 | 8.1 | 0.351 | 3.93 (5) | 3,688 | 0 |
| | | 200 | 43.1 | 8.4 | 0.44 | 3.53 (5) | 2,896 | 0 |
| copper (ONR) | 14 | 25 | 6.5 | 5.6 | 0.413 | 3.52 (5) | 2,864 | 0 |
| | | 50 | 4.9 | 3.9 | 0.448 | 3.30 (5) | 2,416 | 0 |
| | | 100 | 8.4 | 3.9 | 0.427 | 3.40 (5) | 2,632 | 0 |
| | | 200 | 30.1 | 3.9 | 0.381 | 3.73 (5) | 3,300 | 0 |

No chain reached the maximum tree depth of 6, and none diverged. The work per chain hardly changes with n (2,400 to
3,700 leapfrog steps). What grows is each step, which factors an n-by-n kernel. Past compiling, a chain's CPU
seconds grow as about n^2.15 (aluminum) and n^2.33 (copper) between n = 50 and 200.

### 4.2 What the arm's own run says

The conventional lab's two-year SAASBO run (§5) is the arm at BoTorch's defaults on round 6c's engine. Over its two
years:

* **Fits:** 59 chains for aluminum, at n = 4 to 115: 845 CPU s, a median of 12.6 s each. Copper had 3 results, so
  no chain. A fit cost 1.21 times what the timing fits' law gives at the same n. JAX's compile time was 9-10 s, not
  8.3 s. The chains went deeper on the arm's data: a mean tree depth of 4 to 5 at small n, against 3.3 to 3.9 in the
  timing fits. And the run shared the runner with a GP-BO run on the other core.
* **Acquisitions:** 179 calls, 31 CPU s in all: a median of 0.17 s and at most 0.6 s. This is EI per dollar over the
  pool, with the 16 draws' kriging believer.
* **The engine:** 857 CPU s, acquisitions included, or 1.17 CPU s a simulated day. GP-BO's engine scores pools and
  keys every observed design at every call, so it costs about 18 times the fast arm's 0.065 s a day in the same lab.
  It is still small beside the fits.
* **Pace:** 28 aluminum results in the first year and 115 by the second. That is fewer than the pilot's fast arm
  (73-84 and 163-168), but it is one seed of a different policy, not a comparison.

### 4.3 A full SAASBO arm

[`twin/opt/saas6_cost.py`](../twin/opt/saas6_cost.py) prices a run as follows (output in
[`out/twin6/saas/cost.md`](../out/twin6/saas/cost.md)):

* The engine.
* Plus the fits, from n = 4 up to the cap. There are 0.53 fits per new result, each at 1.21 times the timing fits'
  law (compile plus a power law in n), both calibrated on §4.2's run. Past n = 200, `low` extrapolates the law, and
  `high` grows the chain as n^3, as a Cholesky factor would.
* Plus the acquisitions.

Results come from §3. Both labs, 12 seeds, CPU-hours on one runner CPU:

| Horizon | CPU-hours (low-high) | Automated lab | Conventional lab | One automated-lab run (wall) | Hosted waves |
|---|---|---|---|---|---|
| Two years | 186-343 | 178-335 | 8 | 15-28 h | 3-6 |
| **Five years** | **344-604** | 297-545 | 47-58 | **25-46 h** | 5-9 |
| The decade | 480-885 | 299-548 | 181-337 | 25-46 h | 5-9 |
| Five years, a fit at every result (`every_result`) | 643-1,137 | 561-1,033 | 82-104 | 47-86 h | 9-17 |
| Five years, the cap fixed (`refresh_past_cap`) | 1,908-4,397 | 1,862-4,338 | 47-58 | 155-362 h | 30-70 |

Some readings of the table:

* **The automated lab is most of the cost**, and nearly all of that is fits at n > 200: about 95 % of its NUTS time.
  So most of the low-to-high range is the extrapolation past 200, which only the ORC study measures. Its fits per
  result are taken from the conventional lab's run. The automated lab returns more results between decisions, which
  would make its ratio lower, so `every_result` is the bound.
* **A run is serial.** One fit follows another, and more threads barely help, at least at n = 50 (§1.1). The arm's
  wall time is its longest run: an automated-lab run of 25 to 46 hours, if its 24 runs go in parallel, one core
  each. The decade adds little for the automated lab, whose fits stop at the cap. The conventional lab's
  decade-long run reaches about 15 to 28 hours.
* **GP-BO's side of `saas`** is the engine plus cheap MAP refits. It is measured by the five-year GP-BO run of the
  automated lab (§5) when that finishes. Until then, the model prices it from the pilot's engine.
* **BOFN-SAAS (`saas_bofn`) is rough:** about 57 to 61 CPU-hours a five-year automated-lab run and 2.5 in the
  conventional lab, so about 720 to 760 CPU-hours for 12 seeds. It is round 6's BOFN engine plus a chain per SAAS
  node output at every new row up to 300, with tier 1's row rates. It is not calibrated: no BOFN-SAAS run was made.

### 4.4 Where it can run

A GitHub-hosted job allows about 5.2 hours of runs per wave (`ci/twin-slices.yml`). A five-year SAASBO run in the
automated lab therefore needs 5 to 9 waves, carried across by round 6's checkpoints, which the SAAS node survives
(§1.4). The conventional lab's five-year runs need 1 or 2.

On ORC, 24 one-core runs fit on one zen3 node, and the arm would finish in about 1 to 2 days of wall time if the QOS
allows jobs that long (the ORC study measures a zen3 core against the runner's). Either way, the arm is affordable as
long as the cap stays as it is: a few hundred CPU-hours.

### 4.5 How the ORC study refines it

[`hpc/byu_rc/saas6.md`](../../hpc/byu_rc/saas6.md) describes the study, with scripts `saas_orc.sh` and
`saas_timing.sbatch`. It runs one fit per campaign at n = 25, 50, 100, 200, 300, 400, 500 and 600, two of each, in
three settings:

* on one zen3 CPU;
* on four zen3 CPUs;
* on one L40S.

The rows go into the same record, and `saas_orc.sh fetch` re-runs the estimate. That refines it in four ways:

1. **n = 300 to 600 measured, not extrapolated.** `low` and `high` then agree, which removes most of the five-year
   range (344-604 CPU-hours).
2. **A zen3 core against the runner's core.** `estimate --source orc-cpu` reprices the arm from ORC's one-CPU fits.
3. **Four CPUs against one at large n.** If four CPUs pay off, an automated-lab run's wall time, the arm's critical
   path, shrinks with them.
4. **An L40S against a core.** NUTS's steps are sequential and its matrices small. Whether a GPU wins by n = 600,
   net of its compile time at every new n, is exactly what this measures.

The study was not run: this session had no ORC connection.

## 5. Runs made here

Round 6c, generous stock, seed 0, on the runner, one CPU each. Each is kept in
[`out/twin6/saas/runs/`](../out/twin6/saas/runs/), its fits and acquisitions in the record.

| Run | Days | Results (aluminum, copper) | NUTS fits (CPU s) | Acquisitions (CPU s) | Run CPU s |
|---|---|---|---|---|---|
| `r6c_vertical_parallel_saasbo_generous_s0_d180` | 180 | 1, 0 | 0 | 0 | 200 |
| `r6c_conventional_external_saasbo_generous_s0_d730` | 730 | 115, 3 | 59 (845) | 179 (31) | 1,702 |

A five-year GP-BO run of the automated lab (seed 0) was still going when this was written. A five-year GP-BO run of
the conventional lab was stopped after 27 CPU-minutes to give its core to the SAASBO run.

## 6. Not done, and open

* **No SAASBO arm has run**, and so there is no comparison yet. The `saas` experiment is ready to cut into a plan and
  run from this branch's tree.
* **The ORC study** is written but not run.
* **The cap (§2.3)** is reported, not changed. Deciding it comes before the comparison runs, since it decides what
  both arms learn from in the automated lab, and what SAASBO costs.
* **JAX on other CPUs.** Round 6's GP check (`gpcheck6`) checks that torch's GP rows reproduce on a machine. It
  doesn't cover JAX, whose float32 kernels may differ between CPU families, so a SAAS row's draws may depend on the
  machine. The ORC rows will show whether two machines' chains reach the same step size and depth on the same data.
* **BOFN-SAAS** has been built and tested, but not timed in a run.
