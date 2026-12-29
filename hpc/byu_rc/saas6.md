# The SAAS timing study on ORC (issue 551)

What one NUTS fit of the twin's SAAS arm costs on BYU's supercomputer, on CPU (`CONSTRAINT=zen3`) and on one L40S,
at the n the runner can't reach. The scripts are [`saas_orc.sh`](saas_orc.sh) (setup, submit, status, pack, fetch)
and [`saas_timing.sbatch`](saas_timing.sbatch) (one task), shaped after `orc.sh` and `twin_slices.sbatch` on `main`
but self-contained: `hpc/` is on `main`, and this study runs from the SAAS branch's own tree. **It has not been run
yet.** The session that wrote it had no ORC connection.

## What a fit is, and what is measured

One fit is `fit_fully_bayesian_model_nuts` at BoTorch 0.18.1's defaults: 512 warm-up steps, 256 samples, thinning 16
(16 draws kept), tree depth 6. BoTorch runs it with NumPyro's NUTS on JAX in float32, which is JAX's default and
BoTorch leaves it. The fit is `twin/opt/saas6.py` `fit_nuts`, which gives the same draws as BoTorch's function bit
for bit and also records the chain's diagnostics. The data are the compositions a real campaign tested, each at the
oracle's best of 8 process settings (`bench_data`): identical on every machine, and each row records their sha256.

The values of n are 25, 50, 100 and 200, as on the runner, and 300, 400, 500 and 600. 600 is where the GP-BO arms'
GP stops growing (`gp.Node.max_n`). Five years of round 6c reach well past 300 in the automated lab. These are the
results the GP gains: for the automated lab, GP-BO's own five-year run (seed 0); for the conventional lab, round 6c's
pilot (the fast arm, two seeds), until a GP-BO run of it is kept. `out/twin6/saas/cost.md` has the details.

| Lab | Aluminum at 2 / 5 y | Copper at 2 / 5 y |
|---|---|---|
| Automated | about 240 / 1,950 | about 220 / 500 |
| Conventional | about 165 / 370 | about 6 / 22 |

So in five years the automated lab's aluminum GP reaches its cap of 600 (early in the fourth year), and its copper
GP gets to about 500. The conventional lab's aluminum GP holds about 370 results at five years and nears the cap
only in the decade.

Each fit is a row of `vertical-lab/out/twin6/saas/timings.jsonl`, the record the runner's fits are in
(`out/twin6/saas/README.md` lists the fields). A row holds:

* wall and CPU seconds;
* n and d;
* the step size and tree depth NUTS reached, its leapfrog steps, and JAX's compile seconds;
* the node's CPU model, cores, threads, the CPUs the fit could use, and its GPU;
* the torch, Pyro, BoTorch, NumPyro and JAX versions;
* the Slurm job.

| Array | Tasks | A task |
|---|---|---|
| `saas6-cpu1` | 16: 2 campaigns × 8 n | one CPU (`--cpus-per-task=1`, and the fit pinned to it), 2 fits |
| `saas6-cpu4` | 16 | four CPUs: does JAX's thread pool shorten a large fit? |
| `saas6-gpu` | 2: one a campaign, every n | one L40S (`GPUS=l40s:1`), 4 CPUs, 2 fits per n |

On the runner's Xeon 6975P-C, one CPU, a fit at n = 200 took 43 s (aluminum) and 30 s (copper). The chain grew as
about n^2.2, which puts n = 600 at 5 to 7 minutes, and up to about 16 minutes if it grows as n^3 past 200. Two
fits of every n on one CPU take half an hour to an hour a campaign. The CPU arrays need roughly 5 to 10
core-hours in all, and the GPU array 2 jobs of an hour or two. `TIME` defaults to 3 hours (CPU) and 4 hours (GPU).

## Running it

From a session with the ORC connection open (`ssh orc` works). The first command makes the study's worktree on a
login node, at the branch's commit at that moment, and both environments: `twin6-saas` is round 6's pins plus JAX
and NumPyro (`out/twin6/requirements-saas.txt`), and `twin6-saas-gpu` adds `jax[cuda12]==0.9.2`.

```bash
ssh orc 'bash -lc "git -C ~/byu-vcl fetch -q origin claude/issue-551-20261209-0414 && git -C ~/byu-vcl show FETCH_HEAD:hpc/byu_rc/saas_orc.sh | bash -s setup both"'
ssh orc 'bash -lc "bash ~/vcl_hpc/saas6/tree/hpc/byu_rc/saas_orc.sh submit cpu"'
ssh orc 'bash -lc "bash ~/vcl_hpc/saas6/tree/hpc/byu_rc/saas_orc.sh submit gpu"'
ssh orc 'bash -lc "bash ~/vcl_hpc/saas6/tree/hpc/byu_rc/saas_orc.sh status"'
# when the jobs are done, on the runner, in this branch's checkout, with the twin's SAAS environment's Python:
PYTHON=/path/to/venv/bin/python bash hpc/byu_rc/saas_orc.sh fetch
```

`fetch` packs on ORC, with home paths and the username scrubbed from the logs and the accounting. A row that names
either stops the pack. It copies the tarball back and puts the shards in `vertical-lab/out/twin6/saas/timings.d/`.
Then it runs `python -m twin.opt.saas6 fold`, `summary` and `estimate`, and keeps the jobs' logs and Slurm
accounting in `hpc/byu_rc/results/saas6/<stamp>/`. Review them, then commit `timings.jsonl`, `timings.md`,
`cost.json`, `cost.md` and the results folder.

The settings are environment variables, listed at the top of `saas_orc.sh`. The ones that matter most:

* `N` and `CAMPAIGNS` pick the fits.
* `REPS` is the number of fits per (campaign, n), default 2.
* `CPUS_LIST` is the CPU counts, default `1 4`.
* `X64=1` adds float64 fits, kept apart in the record by `sw.jax_x64`.
* `QOS`, `TIME`, `MEM`, `GPUS`, `CONSTRAINT` and `EXCLUDE` work as in `orc.sh`. CPU arrays default to `normal` and
  `zen3`. The GPU job's QOS is left to ORC, which puts an L40S job on `m13l`, and the GPU job avoids the A100 nodes
  that share a GPU.

## What it refines

The cost estimate is `vertical-lab/out/twin6/saas/cost.md`, made by `twin/opt/saas6_cost.py`. It prices a run as:

* the engine;
* plus the fits, from n = 4 up to the cap;
* plus the acquisitions.

Each fit's CPU seconds come from the timing fits: compile plus a power law in n. Two calibrations come from the
arm's own SAASBO runs, one in each lab: the fits per new result (0.98 in the automated lab, 0.53 in the conventional
lab, where results between two decisions share a fit), and a fit's cost, about 1.2 times the law's. From the
runner's numbers, a full SAASBO arm (both labs, 12 seeds) costs:

* about 515 to 880 CPU-hours over five years, or up to about 940 if every result got its own fit;
* about 790 to 1,390 CPU-hours over the decade;
* 39 to 68 hours of wall time over five years, the longest run's, if each of the 24 runs has its own core.

The range is almost all about n above 200, which only ORC's fits measure: `low` extrapolates the power law, and
`high` grows the chain as n^3. The ORC rows refine the estimate in four ways:

1. **n = 300 to 600 measured, not extrapolated.** With fits up to the cap, `low` and `high` agree, and most of the
   five-year range goes away. That is because 95 to 97 % of an automated-lab run's NUTS time is at n > 200.
2. **A zen3 core against the runner's core.** The grid's runs go to whichever machine runs them, and the estimate's
   CPU-hours are the runner's. `estimate --source orc-cpu` reprices the arm from ORC's one-CPU fits.
3. **Four CPUs against one.** On the runner, two threads cut a fit's wall time by only 6 % at n = 50. If four CPUs do
   better at n = 600, a SAASBO run's wall time, the longest part of the arm, shrinks by that factor.
4. **An L40S against a core.** NUTS takes its leapfrog steps one after another, each one small matrix algebra on an
   n-by-n kernel, so a GPU helps only once n is large. The fits show whether that happens by n = 600, and whether
   the GPU's compile time, paid at every new n, eats the gain.

Everything is simulated.
