> [!WARNING]
> **WARNING: weak acquisition search.** The BO planners built on this code do not optimize their acquisition function. They score a short random list of designs (at most about 384) and take the best. Treat results from these planners as provisional, and do not copy this search into new work. Replacement: https://github.com/vertical-cloud-lab/byu-vcl/issues/591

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

One change to the node was needed. The networks predict a whole batch of samples at once, an (S, M, d) array, and
BoTorch puts the draws' dimension third from the end of such a posterior (`MCMC_DIM = -3`). `gp.Node._predict`
averages its `saas_nuts` mixture over the first dimension, which is the draws only for an (M, d) array. The first
BOFN-SAAS run therefore crashed at its first full network (day 177 in the conventional lab), when the batch and the
draws were averaged into each other. `SaasNode._predict` averages over the draws' own dimension, and
`test_saas_node_predicts_batches` checks that a batch predicts what each of its slices does alone. SAASBO was never
affected, since `TinySAAS` predicts (M, d) arrays. Round 2's `saas_nuts` nodes have the same latent fault, but no
round-2 network used them: its BOFN-SAAS was `saas_map`.

### 1.4 The experiments and the tests

`bench6` has three new experiments, none run yet:

| Experiment | Arms | Tier |
|---|---|---|
| `saas` | `gpbo` and `saasbo`, both labs, generous stock, five years, 12 seeds | 8 |
| `saas_bofn` | `bofn3_saas` in both labs | 9 |
| `decade_saas` | `saas` over ten years | 9 |

Their run times come from the cost model (§4) through `out/twin6/saas/cost.json` (`bench6.saas_costs`), so the
grid's `timings` and `test_grid` cover them.

[`twin/tests/test_saas6.py`](../twin/tests/test_saas6.py) has 11 tests, all passing. The whole twin suite passes
too, but for two narration tests that need `soundfile`, which the runner lacks. The 11 tests cover:

* the defaults are BoTorch's, and the draws equal BoTorch's;
* a chain at every new result, and none when nothing changed;
* the same data as `gp.Node` (non-finite rows dropped, the cap);
* `TinySAAS` equals the node's own posterior, and its kriging believer equals a BoTorch model given the same rows;
* a batch of inputs, as the networks predict them, gives what each slice gives alone;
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
fit. That is the default GP's schedule too: it is rebuilt at the same calls. How often that happens depends on the
lab (§5):

* **The automated lab** asks for decisions often, so nearly every result gets its own chain. Its 330-day run had
  95 chains for 97 new aluminum results.
* **The conventional lab** asks less often. In its two-year run, aluminum gained 112 results past its third and got
  59 chains: the data grew by 1 at 19 of them, by 2 at 30, by 3 at 7 and by 4 at 3.

### 2.3 The cap: a GP stops learning once its data pass `max_n` (pre-existing, both arms)

`gp.Node.fit` subsamples to `max_n` rows when the data exceed it (600 for GP-BO, 300 for the networks' nodes), and
then returns early if `len(y) == self.n`. After the first fit at the cap, every later call has exactly `max_n` rows
after subsampling, so the early return always fires and the model is never rebuilt. **Past the cap a GP stops
learning: it keeps its first `max_n` rows for good.** The "newest half" rule never takes effect.

This dates from round 2 and applies to the default GP as much as to the SAAS one. `SaasNode` copies it on purpose,
because changing it for one arm alone would make the comparison unfair. Fixing it would change every committed row
whose GP passed its cap, so it is reported here, not fixed. In round 6c:

* **GP-BO and SAASBO** reach 600 results in the automated lab's aluminum campaign in the fourth year, in GP-BO's
  five-year run (§3). They decide from their first 600 results after that. That run's copper GP reached 502 in five
  years, so it would cap in the sixth.
* **The networks' nodes** (`bofn3`, `pkgfn3`) cap at 300 rows. In tier 1, the automated lab's BOFN arm did about
  2,250 copper PIPs and 1,950 screens in two years, so those nodes stopped learning within months. That bears on
  round 6's network results, not just this arm.

It also sets the SAAS arm's cost. As the code stands, fits stop at the cap. If the rule is fixed to take in each new
result, a SAASBO run fits a chain at n = 600 at every decision past the cap, and the five-year arm costs 5 to 7 times
more (§4, `refresh_past_cap`).

## 3. How many results a five-year campaign reaches

A result is one row of the GP: a `demonstrated` part. For the automated lab the numbers come from GP-BO's own
five-year run (seed 0, §5), which SAASBO shares a policy with. For the conventional lab they come from round 6c's
pilot runs ([`out/twin6/checks/r6c/pilot.md`](../out/twin6/checks/r6c/pilot.md): the fast arm, five years, seeds 0
and 1), since no five-year GP-BO run of that lab was kept. The cost model takes the same sources.

| Lab | Campaign | From | 1 year | 2 years | 3 years | 4 years | 5 years | 10 years (extrapolated) |
|---|---|---|---|---|---|---|---|---|
| Automated | aluminum | GP-BO, seed 0 | 163 | 238 | 537 | 1,155 | **1,950** | about 5,900 |
| Automated | copper | GP-BO, seed 0 | 5 | 216 | 317 | 412 | **502** | about 960 |
| Automated | aluminum | the pilot's fast arm | 313-431 | 831-1,118 | 1,405-1,505 | | 1,969-2,297 | |
| Automated | copper | the pilot's fast arm | 3-50 | 268 | 496-515 | | 1,011-1,022 | |
| Conventional | aluminum | the pilot's fast arm | 73-84 | 163-168 | 243-251 | | **327-407** | about 520-760 |
| Conventional | copper | the pilot's fast arm | 1-2 | 6-7 | 11-13 | | **21-24** | about 55 |

The decade's numbers carry each run's fifth-year rate on to year ten.

Round 6c builds the automated lab in its first year: the cell comes online around days 160 to 210 and the whole lab
around days 250 to 310. So results come slowly at first. A 180-day SAASBO run of the automated lab had 1 aluminum
result and no copper, so it made no fit, and the 330-day run had 100 aluminum results.

GP-BO's results came slower than the fast arm's. It had 238 aluminum results by the second year, against 831 to
1,118, and caught up only by the fifth. Its copper reached 502, half the fast arm's. In five years:

* The automated lab's aluminum GP reaches its cap of 600 early in the fourth year. Its copper GP stays below the cap
  until about the sixth year.
* The conventional lab's aluminum GP reaches about 370 results, and nears the cap only in the decade. Its copper GP
  never gets past a few dozen. (SAASBO's two-year run of that lab had 115 aluminum results, against the fast arm's
  163 to 168.)

These are one or two seeds each, so they give the scale, not a comparison between arms. The n that matter run to
600. The runner timed 25 to 200, and the ORC study times 25 to 600.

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

### 4.2 What the arm's own runs say

Two SAASBO runs at BoTorch's defaults on round 6c's engine (§5): the conventional lab for two years, and the
automated lab for its first 330 days, by which time it had 100 aluminum results.

| | Automated lab, 330 days | Conventional lab, two years |
|---|---|---|
| Aluminum results | 100 | 115 |
| Chains (n) | 95 (4-100) | 59 (4-115) |
| Chains a new result | 0.98 | 0.53 |
| NUTS CPU s (median a chain) | 1,225 (12.7) | 845 (12.6) |
| A chain's cost against the timing fits' law at the same n | 1.18x | 1.21x |
| Acquisitions (CPU s; median, max a call) | 229 (107; 0.47 s, 0.86 s) | 179 (31; 0.17 s, 0.60 s) |
| Run CPU s (simulated days) | 1,724 (330) | 1,702 (730) |

Copper had 1 and 3 results, so no chain. A five-year GP-BO run of the automated lab (§5) gives the rest of the run.
Six things stand out:

* **A chain cost about 1.2 times the timing fits' law** at the same n in both labs. JAX's compile time was 9-10 s,
  not 8.3 s. The chains went deeper on the arm's data: a mean tree depth of 4 to 5 at small n, against 3.3 to 3.9
  in the timing fits. And each run shared the runner with a GP-BO run on the other core.
* **The two labs differ in fits per result**, as in §2.2. The cost model takes each lab's own ratio.
* **Acquisitions are small:** EI per dollar over the pool, with the 16 draws' kriging believer, took at most 0.9 s a
  call at n ≤ 115. They will cost more at n = 600, but a run makes only about 2,300 of them in five years, so even
  several seconds each is a few CPU-hours, small beside its fits.
* **The conventional lab's engine** came to 857 CPU s over two years, acquisitions included: 1.17 CPU s a simulated
  day. GP-BO's engine scores pools and keys every observed design at every call, so it costs about 18 times the fast
  arm's 0.065 s a day in the same lab. It is still small beside the fits.
* **GP-BO's engine in the automated lab is not small.** Its five-year run took 10,914 CPU s (3.0 hours). Its GP's
  274 MAP fits took 262 s of that. The rest, 5.8 CPU s a simulated day, is the policy's own work at each call: it
  re-keys every observed design and scores the pool, and both grow with the results. The fast arm costs 0.34 s a day
  in the same lab. SAASBO shares the policy, so the cost model takes GP-BO's engine for it too.
* **Pace:** the conventional lab had 28 aluminum results in the first year and 115 by the second. That is fewer than
  the pilot's fast arm (73-84 and 163-168), but it is one seed of a different policy, not a comparison.

### 4.3 A full SAASBO arm

[`twin/opt/saas6_cost.py`](../twin/opt/saas6_cost.py) prices a run as follows (output in
[`out/twin6/saas/cost.md`](../out/twin6/saas/cost.md)):

* The engine: GP-BO's, 5.8 CPU s a simulated day in the automated lab, and SAASBO's own, 1.17, in the conventional
  lab (§4.2).
* Plus the fits, from n = 4 up to the cap. Each lab has its own fits per new result (0.98 automated, 0.53
  conventional), and each fit costs about 1.2 times the timing fits' law (compile plus a power law in n). Both are
  calibrated on §4.2's runs. Past n = 200, `low` extrapolates the law, and `high` grows the chain as n^3, as a
  Cholesky factor would.
* Plus the acquisitions.

Results come from §3. Both labs, 12 seeds, CPU-hours on one runner CPU:

| Horizon | CPU-hours (low-high) | Automated lab | Conventional lab | One automated-lab run (wall) | Hosted waves |
|---|---|---|---|---|---|
| Two years | 57-58 | 48-49 | 8 | 4 h | 1 |
| **Five years** | **515-878** | 468-819 | 47-58 | **39-68 h** | 8-14 |
| The decade | 788-1,394 | 607-1,056 | 181-338 | 51-88 h | 10-17 |
| Five years, a fit at every result (`every_result`) | 559-939 | 477-835 | 82-104 | 40-70 h | 8-14 |
| Five years, the cap fixed (`refresh_past_cap`) | 2,548-5,960 | 2,501-5,902 | 47-58 | 208-492 h | 41-95 |

Some readings of the table:

* **The automated lab is most of the cost**, and nearly all of that is fits at n > 200: 95 to 97 % of its NUTS time.
  So most of the low-to-high range is the extrapolation past 200, which only the ORC study measures.
* **Fits per result matter only in the conventional lab.** The automated lab's ratio (0.98) is nearly one already,
  so `every_result` adds 2 % there. It was measured in the first 330 days, though; later, more results may come
  back between decisions, which would lower it. The conventional lab's 0.53 is the one `every_result` bounds.
* **A run is serial.** One fit follows another, and more threads barely help, at least at n = 50 (§1.1). The arm's
  wall time is its longest run: an automated-lab run of 39 to 68 hours, if its 24 runs go in parallel, one core
  each. Its fits are 36 to 65 hours of that, and its engine 3. The decade adds 12 to 20 hours to that run: the
  engine's second five years, and copper's fits from 502 to 600. The conventional lab's decade-long run takes 15 to
  28 hours.
* **GP-BO's side of `saas`** is the engine plus cheap MAP refits: 3.0 CPU-hours a five-year automated-lab run, as
  measured, and 0.6 in the conventional lab. That is about 44 CPU-hours for 12 seeds of both labs, so the whole
  five-year `saas` experiment comes to about 560 to 920 CPU-hours.
* **BOFN-SAAS (`saas_bofn`) is rough:** about 57 to 61 CPU-hours a five-year automated-lab run and 2.5 in the
  conventional lab, so about 720 to 760 CPU-hours for 12 seeds. It is round 6's BOFN engine plus a chain per SAAS
  node output at every new row up to 300, with tier 1's row rates. It is not calibrated. The one BOFN-SAAS run (§5),
  a year of the conventional lab, cost 782 CPU s; the model gives about twice that for the same year. Its chains
  were fewer than the model's (results between decisions share a chain, as in SAASBO), and its acquisitions cost as
  much as its chains.

### 4.4 Where it can run

A GitHub-hosted job allows about 5.2 hours of runs per wave (`ci/twin-slices.yml`). A five-year SAASBO run in the
automated lab therefore needs 8 to 14 waves, carried across by round 6's checkpoints, which the SAAS node survives
(§1.4). The conventional lab's five-year runs fit in one.

On ORC, 24 one-core runs fit on one zen3 node. The arm would finish in about 2 to 3 days of wall time (39 to 68
hours) if the QOS allows jobs that long. Otherwise the same checkpoints carry a run from one job to the next. The ORC
study measures a zen3 core against the runner's. Either way, the arm is affordable as long as the cap stays as it
is: 500 to 900 CPU-hours for five years, against 2,500 to 6,000 if the cap is fixed.

### 4.5 How the ORC study refines it

[`hpc/byu_rc/saas6.md`](../../hpc/byu_rc/saas6.md) describes the study, with scripts `saas_orc.sh` and
`saas_timing.sbatch`. It runs one fit per campaign at n = 25, 50, 100, 200, 300, 400, 500 and 600, two of each, in
three settings:

* on one zen3 CPU;
* on four zen3 CPUs;
* on one L40S.

The rows go into the same record, and `saas_orc.sh fetch` re-runs the estimate. That refines it in four ways:

1. **n = 300 to 600 measured, not extrapolated.** `low` and `high` then agree, which removes most of the five-year
   range (515-878 CPU-hours).
2. **A zen3 core against the runner's core.** `estimate --source orc-cpu` reprices the arm from ORC's one-CPU fits.
3. **Four CPUs against one at large n.** If four CPUs pay off, an automated-lab run's wall time, the arm's critical
   path, shrinks with them.
4. **An L40S against a core.** NUTS's steps are sequential and its matrices small. Whether a GPU wins by n = 600,
   net of its compile time at every new n, is exactly what this measures.

The study was not run: this session had no ORC connection.

## 5. Runs made here

Round 6c, generous stock, seed 0, on the runner, one CPU each. Each is kept in
[`out/twin6/saas/runs/`](../out/twin6/saas/runs/), its fits and acquisitions in the record. The default GP's fits are
MAP fits, not NUTS, and GP-BO's acquisitions are not recorded.

| Run | Arm | Days | Results (aluminum, copper) | NUTS fits (CPU s) | Acquisitions (CPU s) | Run CPU s |
|---|---|---|---|---|---|---|
| `r6c_vertical_parallel_saasbo_generous_s0_d180` | SAASBO | 180 | 1, 0 | 0 | 0 | 200 |
| `r6c_vertical_parallel_saasbo_generous_s0_d330` | SAASBO | 330 | 100, 1 | 95 (1,225) | 229 (107) | 1,724 |
| `r6c_conventional_external_saasbo_generous_s0_d730` | SAASBO | 730 | 115, 3 | 59 (845) | 179 (31) | 1,702 |
| `r6c_vertical_parallel_gpbo_generous_s0` | GP-BO | 1,826 | 1,950, 502 | none (274 MAP fits, 262 s) | | 10,914 |
| `r6c_conventional_external_bofn3_saas_generous_s0_d365` | BOFN-SAAS | 365 | 5, 3 | 33 (185) | 200 (207) | 782 |

A five-year GP-BO run of the conventional lab was stopped after 27 CPU-minutes to give its core to a SAASBO run.

**BOFN-SAAS's year in the conventional lab.** Its 33 chains, one per output of a node each time the node had gained
rows when the network was fitted:

| Node | d | Outputs | Chains | Rows (n) | CPU s |
|---|---|---|---|---|---|
| aluminum print | 24 | 2 | 12 | 18-63 | 95 |
| aluminum section | 17 | 2 | 6 | 3-5 | 29 |
| aluminum PIP | 19 | 3 | 9 | 3-5 | 34 |
| copper DED | 17 | 3 | 6 | 4-8 | 27 |

The print node gained 45 rows and was refit 6 times, since many prints come back between two decisions. A node's
first output pays JAX's compile; its other outputs have the same shapes and reuse it, so they cost about 3.3 s a
chain at these n against 7 to 11 s for the first. The network's acquisitions (time-aware EI over the network's
samples) took a median of 1.8 s a call in aluminum and 0.3 s in copper, at most 3.7 s, so in BOFN-SAAS they cost
about as much as the chains in the first year. One chain in 33 had a divergence.

The first BOFN-SAAS run crashed at day 177, at its first full network (§1.3). The fixed run repeats its 11 chains
before the crash with the same seed, so the crashed run's 85 rows (11 chains, 74 acquisitions) were left out of the
record.

## 6. Not done, and open

* **No full SAASBO arm has run**, so there is no comparison yet. The `saas` experiment is ready to cut into a plan
  and run from this branch's tree. Merging this branch into `claude/twin-round6` changes `vertical-lab/twin`'s tree,
  so a plan cut before the merge has to be cut again after it. The existing arms behave exactly as before.
* **The base has moved on to rounds 6d and 6e** (9 commits since this branch left it at `8abda27`). The branch merges
  without conflicts. On the merged tree, `test_saas6`, `test_round6` and `test_round6c` pass (54 tests). There,
  `r6c=True` also turns on round 6d and 6e's switches (`consum`, `cold`), so the SAAS experiments would run on the
  base's current engine. The runs and calibrations here are round 6c's.
* **The ORC study** is written but not run.
* **The cap (§2.3)** is reported, not changed. Deciding it comes before the comparison runs, since it decides what
  both arms learn from in the automated lab, and what SAASBO costs.
* **JAX on other CPUs.** Round 6's GP check (`gpcheck6`) checks that torch's GP rows reproduce on a machine. It
  doesn't cover JAX, whose float32 kernels may differ between CPU families, so a SAAS row's draws may depend on the
  machine. The ORC rows will show whether two machines' chains reach the same step size and depth on the same data.
* **BOFN-SAAS** ran for a year in the conventional lab only (§5). It has not run in the automated lab, where it costs
  most, and its cost model still uses tier 1's row rates.
* **The conventional lab's results** still come from the pilot's fast arm, since its five-year GP-BO run was stopped.
  One five-year GP-BO run of that lab would replace them. It needs more than the 27 CPU-minutes the stopped run had,
  so the model's 0.6 CPU-hours for GP-BO's five years in that lab is probably low.
* **GP-BO's engine** costs 5.8 CPU s a simulated day in the automated lab, mostly work that is redone from scratch at
  each call. It could be made incremental, but it is round 3's policy, shared by every GP-BO arm, so it was left
  alone.
