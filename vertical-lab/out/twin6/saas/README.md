# The SAAS arm's record (issue 551)

What every NUTS fit and every acquisition of the twin's SAAS arm cost, and on what. The record is kept so that later
runs, the ORC study ([`hpc/byu_rc/saas6.md`](../../../../hpc/byu_rc/saas6.md)) and anyone timing a fit elsewhere add
to the same file. The code is [`twin/opt/saas6.py`](../../../twin/opt/saas6.py). Everything is simulated.

| File | What |
|---|---|
| `timings.jsonl` | The record: one JSON row per fit or acquisition, oldest first. Rows are only ever appended (by `fold`). |
| `timings.d/` | Shards not yet folded in: each process writes its own, `<UTC stamp>-<host>-<pid>.jsonl`. NFS homes don't make appends atomic, so no two processes share a file. |
| `timings.md` | The record as tables (`python -m twin.opt.saas6 summary`). |
| `cost.json`, `cost.md` | What the SAAS comparison costs: the cost model ([`twin/opt/saas6_cost.py`](../../../twin/opt/saas6_cost.py), `python -m twin.opt.saas6 estimate`). `bench6.timings` reads `cost.json`'s `groups`. |
| `runs/` | Rows of round 6c runs made by `python -m twin.opt.saas6 run` (`<run id>.json.xz`: bench6's row plus `results_at`, the days each campaign's results came back). |
| `compare_orc.py`, `compare_orc.md`, `compare_orc.json` | SAASBO against GP-BO on the ORC plans' finished rows (`out/twin6/runs/saas*.slice-saas_*.jsonl`), provisional while seeds are missing |

## Adding to it

```bash
# in vertical-lab/, in an environment from out/twin6/requirements-saas.txt
python -m twin.opt.saas6 bench --cpus 0                 # one fit per campaign and n = 25, 50, 100, 200
python -m twin.opt.saas6 run conventional saasbo 0 730  # a round 6c run: its fits and acquisitions
python -m twin.opt.saas6 fold                           # the shards into timings.jsonl (one row per id)
python -m twin.opt.saas6 summary                        # timings.md
python -m twin.opt.saas6 estimate [--source runner]     # cost.json and cost.md, from that source's one-CPU fits
```

`TWIN_SAAS_OUT` moves the record (default `<TWIN6_OUT or out/twin6>/saas`), and `TWIN_SAAS_RECORD=0` stops writing.
`TWIN_SAAS_NUTS=warmup,samples,thinning` overrides BoTorch's defaults; it is for tests and smoke runs only, and a row
made that way has `defaults: false`. `TWIN_SAAS_X64=1` runs JAX in float64; every row records `sw.jax_x64`.

## A row

Every row has these fields (`schema` 1):

| Field | Meaning |
|---|---|
| `schema` | 1 |
| `id` | A uuid4 (hex). `fold` keeps one row per id. |
| `t_utc` | When the row was written (UTC, to the second) |
| `event` | `bench_fit` (a timing fit), `nuts_fit` (a fit in a run) or `acq_opt` (an acquisition in a run) |
| `hw` | The machine: `cpu` (model name), `vendor`, `cores` (physical), `threads` (logical CPUs), `cpus_allowed` and `cpu_list` (the CPUs the process could use; JAX's thread pool follows them), `mem_gb`, `host`, `gpu` (null, or `jax_device`, `kind`, `count`, `name`, `memory`, `driver`), `slurm` (null, or the job's id, array task, partition, QOS, CPUs and node) |
| `sw` | The versions: `python`, `torch`, `pyro`, `botorch`, `gpytorch`, `numpyro`, `jax`, `jaxlib`, `numpy`, `scipy`; `jax_backend` (cpu, gpu), `jax_x64` (false: float32, BoTorch's default), `torch_threads`, `xla_flags`, `twin_pin` |
| `code` | `commit` and `twin_tree` (the tree of `vertical-lab/twin`) the row was made with |

A fit (`bench_fit`, `nuts_fit`) adds:

| Field | Meaning |
|---|---|
| `n`, `d` | The data the chain saw: rows (after the GP's cap) and input dimensions |
| `wall_s`, `cpu_s` | The whole fit, the model's evaluation after the chain included. CPU seconds are the process's, so on more than one CPU they can exceed wall. |
| `defaults` | true when the NUTS settings are BoTorch's |
| `nuts.warmup`, `samples`, `thinning`, `kept`, `max_tree_depth`, `dense_mass`, `progress_bar`, `seed` | The chain's settings. `kept` is the draws after thinning (16 at the defaults). |
| `nuts.step_size` | The step size warm-up adapted to |
| `nuts.tree_depth` | Over the 256 draws: `mean`, `max`, `hist` (draws at each depth), `at_max` (draws that hit `max_tree_depth`) |
| `nuts.leapfrog` | Leapfrog steps over the draws: `total`, `mean`, `max` |
| `nuts.accept_prob`, `nuts.divergences` | Mean acceptance, and divergent transitions, over the draws |
| `nuts.n_eff_min`, `nuts.r_hat_max` | The smallest effective sample size and the largest split R-hat over the sites, from the 256 draws before thinning |
| `nuts.compile_s`, `nuts.compile_events` | Seconds JAX spent tracing, lowering and compiling in the fit, and the events it reported. Every new n recompiles. |
| `nuts.mcmc_wall_s`, `nuts.mcmc_cpu_s` | The chain alone |

`bench_fit` adds `source` (`runner`, `orc-cpu`, `orc-gpu`, ...), `campaign`, `rep`, and `data`. `data` holds `kind`,
`seed`, `sha256` and `n_low` (the results below 0.05). The data are the first n compositions a real campaign tested,
each at the oracle's best of 8 process settings (`saas6.bench_data`), the same on every machine.

`nuts_fit` adds `n_rows` (the rows before the cap) and `sim_day` (the simulated day of the decision that asked for
the fit). It also adds the policy's context: `campaign`, `policy` (`saasbo`, `bofn3_saas`), `node` (`utility` for
SAASBO, else the BOFN node) and `output`. Finally it adds the run's context: `run_id`, `lab`, `plan`, `seed`, `days`
and `source` (`campaign`).

`acq_opt` adds `campaign`, `policy`, `sim_day`, `n`, `d`, and `acq`, which gives the kind, the designs pending, the
picks and the draws, or BOFN's nodes and their n. It also adds the run's context, and:

| Field | Meaning |
|---|---|
| `wall_s`, `cpu_s` | The decision's own time, the NUTS fits it set off left out |
| `nuts_in_call_s` | Seconds of NUTS fits inside the call (they have their own rows) |

## Round 6f's rows: every GP uncapped (PR 427, 2026-12-09)

Round 6f times what a GP's fit and acquisition cost once it keeps every row, for each model the twin uses, at n = 600,
1,000, 1,500 and 2,000 in both campaigns' dimensions ([`checks/r6f/timing.py`](../checks/r6f/timing.py), one CPU, round
6's pin), and adds the rows to this record with the fields above and these. The laws the twin charges a suggestion
with are fitted to them ([`checks/r6f/laws.py`](../checks/r6f/laws.py), `twin/opt/think6.py`).

| Field | Meaning |
|---|---|
| `event` | also `bench_acq` (a timed acquisition), `bench_grad` (one leapfrog step of the SAAS GP's NUTS chain: its potential and gradient, jitted, the median of `reps`) and `bench_mem` (a process's resident memory after a network's decision: `rss_mb`, and `hwm_mb`, its peak so far) |
| `model` | `gp_map` (the default GP: GP-BO's, and each network node's kind), `saas_nuts` (SAASBO's SAAS GP), `net_bofn3`, `net_pkgfn3` (a network's whole decision). A row without it is a SAAS NUTS fit (PR 552's `bench_fit` rows) |
| `fit` | `map` (a MAP fit of the hyperparameters, BoTorch's `fit_gpytorch_mll`) or `rebuild` (the GP rebuilt on its rows with the hyperparameters it has, plus its first prediction, which factors the kernel matrix) |
| `evals`, `full`, `eval_s` | A `map` fit's optimizer evaluations of the marginal likelihood and its gradient, whether the fit ran to its end (`full: false`: stopped after `evals`, past n = 1,000, to time an evaluation), and the seconds an evaluation |
| `nodes` | A network row's nodes: each node's rows (`n`), inputs (`d`), outputs and seconds (a `rebuild` row), or each node's rows (`bench_acq`, `bench_mem`) |
| `acq` | A `bench_acq` row's acquisition: GP-BO's and SAASBO's `ei_per_usd_kb` (the kriging believer for `pending` designs in flight, then `picks` picks of EI per dollar over a `pool` of candidates; SAASBO's over its `draws`), or a network's (`what`: `all`, a whole decision, or `new`, its new designs alone) |
| `data.kind` | also `late_ckpt_inflated`: a network's day-300 checkpoint (`ckpt`) with each node's rows grown to n by repeating its own rows with a 1 % jitter |
