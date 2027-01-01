# Memory between day 365 and the gate (PR 606, five years, 2027-01-01; simulated)

**Status, later on 2027-01-01 (Sterling's answer; campaign commit `66f60eb`): SAASBO and standard BO run in full.
Corrected here: SAASBO's memory, whose 900-row projection was too low. Every hosted `saasbo7` run now has a job and
14 GiB, and ORC's caps are `saasbo7` 256 GB, `gpbo7_cal` 128 GB and 64 GB for the MAP lists on BoTorch's own path
(`fast_map=0`, no MAP cut), which also need 14 GiB alone at 900 rows. The jump `saasbo7_day0` showed at day 339 is
located but its cause is not established (section below). Nothing was dispatched.** The earlier status, the
memory fix, follows.

## Later the same day: SAASBO's jump, BoTorch's path, and the new caps (2027-01-01)

**The checks at `2ef5ee4`** (checks606 run 53114042513, hosted EPYC 7763). `gate_gpbo7_cal` reached the gate at day
521 with 918 rows, peaking at 6.8 GB of address space of its 14 GiB. `saasbo7_day0` stopped and saved at day 371,
when its 5 hours ran out, with 481 porosity rows, after peaking at 8.0 GB. This file had projected 6.5 to 8 GB for
`saasbo7` at 900 rows, so that projection was too low, and so was the year-5 one.

**The jump, located** (the run's own `memdiag.jsonl`; measured). Of the run's 8,910 hourly records, one stands out:
the hour ending at day 339.458. Its resident peak was 7,259 MB and its address space 7,962 MB, about 4 GB above the
process's 3.3 GB. It used 1,306 CPU seconds, where no other hour used more than 856. Every other hour stayed within
about 1 GB of the process's size, the highest reaching 4.8 GB resident (day 367). The porosity model had 372 rows
then, the strength model 322, with 18 to 36 designs pending.

**What it is likely to be.** The hour's CPU matches a decision that refits all four aluminum SAAS models by NUTS and then builds
its acquisition, with the collection (`gc=1`) only at the decision's end. From the run's day-371 save, the same four
refits back to back took 1,388 CPU s here ([`saas_refit4.py`](saas_refit4.py),
[`runs/saasrefit4/`](runs/saasrefit4/)).

**What it is not, measured on this session's runner** (AMD EPYC 9V74, one thread; jax 0.9.2, numpyro 0.22.0, BoTorch
0.18.1, GPyTorch 1.15.2, the versions the hosted check installed from `out/twin6/requirements.txt`):

| Candidate | Measured | Peak (address space; resident) |
|---|---|---|
| the four refits of a step, back to back, no collection between (the campaign's order) | 415 to 467 rows, 1,388 CPU s | 3.0 GB; 2.2 GB (1.0 GB above the save's 1.2 GB) ([`runs/saasrefit4/`](runs/saasrefit4/)) |
| one refit at a time ([`saas_fit_mem.py`](saas_fit_mem.py)) | 467 rows (porosity), 415 (strength) | +0.85 and +0.32 GB; 2.1 and 2.4 GB ([`runs/saasfit481/`](runs/saasfit481/)) |
| one pick's acquisition, prune606 included | 481 rows (the save as it is) | 5.7 GB; 3.6 GB ([`runs/saas481/`](runs/saas481/)) |
| the same grown to 700 rows, with every pruning also checked against BoTorch's dense pruning | 700 rows | 6.8 GB; 4.8 GB ([`runs/saas700_prunecmp/`](runs/saas700_prunecmp/)) |
| fast606's fallback to BoTorch's path | none in the run (`fallback` 0); its one `mismatch` was in a check, and the run's checks on BoTorch's path took 215 CPU s in all | |
| prune606 falling back to BoTorch's pruning | none (`prune_botorch` 0); its 40 dense checks took 56 CPU s in all, at most 431 points | |

None of these alone, nor the four refits and an acquisition together (about 3.7 GB resident), reaches 7.3 GB. So the
cause is **not established**. The caps below therefore assume the jump can come back, and grow with the rows.

**`saasbo7`, corrected.** At 900 rows: the process about 4.5 to 5.5 GB (3.3 to 3.9 GB over days 339 to 369, at 395
to 481 rows), plus an acquisition's 3 to 3.5 GB (2.1 GB at 481 rows, 2.7 GB at 700). That makes 7.5 to 9 GB, or 11.5
to 13 GB or more if a 4 GB jump recurs at that size: up to 85 to 90 % of 14 GiB. So `mem_stop` may stop a first-wave
`saasbo7` run before the gate. It then carries on at ORC's 256 GB. The conventional lab's `saasbo7` (about 460 rows
by day 1,826, at most about 650) and approx1's `saasbo7` runs (one year, under 500 rows) are at `saasbo7_day0`'s size:
about 8 GB, 55 % of 14 GiB. At 4,500 rows on ORC: four (16, n, n) caches are 10.4 GB, up to two or three more such
copies live while the acquisition is built, and the build's own transient is 11 GB at n^0.7, so 40 to 60 GB. If the
jump grows as the rows, add about 40 GB. 256 GB holds that four times over. If it grows as the rows squared it would
not fit, and `mem_stop` stops the run at 85 % to wait for `$Y5/mem.json`. ORC's timing test measures a `saasbo7`
pick with the dense pruning at 2,500 and 4,500 rows (`prunecmp`, 300 GB) before any run depends on it.

**The MAP lists on BoTorch's own path** (`fast_map=0` in every run since 2027-01-01). One `gpbo7` pick at 900 rows, 256
candidates in one call ([`runs/map900_botorch/`](runs/map900_botorch/)): 4.3 GB of address space at its peak, 2.7 GB resident, in a fresh
process: 74 % of a packed run's 5.72 GiB, past the 60 % restart and close to the 85 % stop. So the first wave's
automated `gpbo7`, its 4 screen cases and `gpbo7_score` get a job and 14 GiB each. The conventional lab's MAP runs
stay packed: `cut_gpbo7`'s `fast_map=0` arm peaked at 3.5 GB at about 455 rows, and that lab has at most about 650.
`gpbo7_ei` was never served by the cut. At 4,500 rows on ORC the MAP lists are projected at 10 to 20 GB, against a 64 GB cap.

| Where | `saasbo7` | `gpbo7_cal` | `gpbo7`, `gpbo7_score` | others |
|---|---|---|---|---|
| hosted | 14 GiB, a job each (every run of a year or more) | 14 GiB alone (first wave, automated), else 7.6 GiB | 14 GiB alone (first wave, automated), else 5.72 GiB packed | as before |
| ORC (`orc606.py MEM_GB`) | **256 GB** (was 48) | **128 GB** (was 24) | **64 GB** (was 16) | `gpbo7_ei` 32, network planners 16 |

Runs of `BIGMEM_GB` (128) or more go to `BIGMEM_PARTITION`/`BIGMEM_CONSTRAINT` if those are set, for when ORC's default
nodes are smaller (`orc606.sh limits` shows them). SAASBO's samples, seeds, rows and horizon are unchanged. It has 32
seeds in both labs to day 1,826, the same as `gpbo7`.

## The first memory fix (2027-01-01, commit `2ef5ee4`)

**Status: cause found and fixed in `pilot606.py` (`gc=1`, on by default), with no decision changed; a stop for memory
(`mem_stop=0.85`) added as a safety valve; the first wave's automated `gpbo7_cal` and `saasbo7` get a hosted job each
with a 14 GiB cap; two checks added to `checks606.yml` for Sterling to dispatch (`gate_gpbo7_cal`, `saasbo7_day0`).
Nothing was dispatched.** Everything is simulated: a digital twin of two alloy-discovery labs, not a real lab.
Numbers from this session's runner (AMD EPYC 7763, the hosted checks' CPU model; 4 vCPUs, 16 GB; Python 3.14.4,
torch 2.15.0+cpu, BoTorch 0.18.1, GPyTorch 1.15.2)
are marked measured; the rest are projected.

## What failed

In `checks606` run 53095172090 (commit `b4b113d`), the check `reload_gpbo7_cal` carried the real day-365 state of
automated `gpbo7_cal` seed 0 (artifact `checks606-state`) on to day 380. Its unbroken arm (`mem_restart=0`, cap
8,000,000 kB, 7.6 GiB) ran out of address space after day 378, inside `prune606.prune_lean`, asking for 64 MB. Its
address space was 5.0 GB at the end of day 377, 5.9 GB a day later, then past the cap. Until then both arms had made
the same decisions. No run had gone past day 365 before.

## What takes the memory

**1. Garbage that only Python's cycle collector can free (most of it).** Every GPyTorch module is in a reference
cycle from the moment it is made: `gpytorch.Module.__init__` registers its own bound method as a `load_state_dict`
pre-hook (`gpytorch/module.py` line 80), so module → `_load_state_dict_pre_hooks` → `_WrappedHook` → bound method →
module. A model that the planner replaces (a refit, or a model conditioned on new rows), and every acquisition,
sampler, cache and block of samples that holds one, is therefore never freed by reference counting. It waits for the
cycle collector, which runs on counts of Python objects allocated, not on bytes. A decision allocates few Python
objects but hundreds of MB of tensors, so the garbage piles up between collections. Found with
[`memdiag_y5.py`](memdiag_y5.py), which collects with `gc.DEBUG_SAVEALL` and prints one cycle through each kind:

| From the day-365 state (measured) | Day 366 | Day 367 |
|---|---|---|
| Objects freed by the cycle collector | 7,570 | 10,423 |
| Tensors among them | 602 MB | 906 MB |
| Kinds | models (`SingleTaskGP`, `FullyBayesianSingleTaskGP`, `ModelListGP`), their `DenseLinearOperator` caches, 16 `SobolQMCNormalSampler`s and 16 `BuildScatter`s (noisefix606's sample blocks), acquisitions | the same, 22 of each |

Without the fix, on this runner, from the same state with the same options as the failed arm (cap 8.5 GiB so that it
could be watched past day 378), the tensors Python can reach went from 120 MB at day 365 to 789 MB after the first
day, 2.3 GB at day 370, 0.8 GB at day 371 (the collector happened to run), and 3.0 GB at day 378. The address space
followed: 1.5 GB, 2.3 GB, 4.5 GB, 4.3 GB, 6.0 GB, and 7.3 GB at its peak on day 378 (stopped there by hand). In year 1
the same growth is what the memory restarts absorbed (10 for `gpbo7_cal` seed 0, 19 to 30 for `gpbo7`); step 1 of the
pilot took it for torch's own growth.

**2. JAX's compilation caches (the rest).** With the garbage collected, the heap in use still grew, in steps: 177 MB
at day 365, 722 MB at day 370, 1,039 MB at day 372, 1,487 MB at day 378, while the tensors stayed at 120 to 155 MB.
Each step fell on a day with NUTS refits (day 370: five refits in the copper campaign). The objects that grew were
JAX's (day 369 to 370: 5,639 `PyTreeDef`, 5,050 `Var`, 2,076 `JaxprEqn`, 1,897 `DebugInfo`): every NUTS fit at a new
row count traces and compiles its sampler again, and JAX keeps every version. The ~1,000 new classes and 23,000
functions that appear on the first day after a restore are lazy imports, once per process, not a leak.

**3. A decision's own peak.** One pick's acquisition on the same state grown to N rows
([`../prof/prof5y.py`](../prof/prof5y.py), now collecting after each stage; measured on this runner):

| Kind | Rows (porosity; strength) | Address space after growing | Peak building the acquisition and scoring | Resident peak |
|---|---|---|---|---|
| `gpbo7` (MAP lists) | 900; 797 | 1,666 MB | 2,198 MB | 1,564 MB |
| `gpbo7_cal` (porosity fully Bayesian, 16 draws) | 900; 797 | 1,860 MB | 5,072 MB | 4,446 MB |
| `gpbo7_cal` | 2,500; 2,214 | 3,499 MB | 11,624 MB (under a 12 GiB cap) | 10,998 MB |

The hosted `prof2500` and `prof4500` ran out of 14 GiB: at 2,500 rows in the calibrated acquisition, and at 4,500
rows in all three calibrated parts at the same 1.0 GB allocation, while still growing the models. Growing conditions
a new model on each chunk of rows, and every old one was garbage of kind 1, never collected. With the collection, the
calibrated acquisition at 2,500 rows fits under 12 GiB. The 16-draw batch of the fully Bayesian model is what makes
`gpbo7_cal`'s pick 2.3 times `gpbo7`'s: its covariances and factors are (16, n, n), and prune606 draws (samples, 16,
n, outputs).

**Not the cause.** The heap keeping freed memory: tried with a fixed `MALLOC_MMAP_THRESHOLD_`, dropped once the census
showed the memory was held by live garbage (789 MB of reachable tensors after the first day under both allocators).
prune606's slices: each is at most 256 MB (`SLICE_BYTES`); the failing 64 MB request was simply the last one.

## The fix, with no decision changed

**`gc=1` in `pilot606.py`, on by default.** At the hour's step after any planner decision or refit, and after each
day's protocol hooks: `jax.clear_caches()`, then a full `gc.collect()`. Neither draws a random number, and a
collection frees only what nothing can reach; a NUTS fit after a cleared cache compiles the same program again.
Carried, not pinned (like `threads` and `mem_restart`), so runs pinned before it resume with it.

| From the day-365 state, cap 7.6 GiB, `mem_restart=0` (measured) | Before (`b4b113d`) | `gc=1`, collection only | `gc=1` with `jax.clear_caches()` |
|---|---|---|---|
| Decisions to day 378, against the failed check's unbroken arm | (that arm) | **all identical, bit for bit**: aluminum 17 of 17, copper 12 of 12 | **all identical, bit for bit**: aluminum 17 of 17 (this run made 19 by day 379), copper 12 of 12 |
| Tensors Python can reach, day 378 | 3,041 MB | 152 MB (day 377) | 155.3 MB (day 378; heap in use 304.0 MB against 1,487 MB) |
| Address space at day 378 | 6,038 MB, then out of memory on hosted | 3,472 MB (day 378.5) | 2677.1 MB (day 378) |
| Peak address space to day 378 | past 7,812 MB (hosted), 7,279 MB here | 4,181 MB | 3382.7 MB |
| Collections, CPU | | 31, 10.0 s in 12 days (about 1.5 %) | 42, 13.4 s in 14 days (clearing and collecting; a NUTS fit's compiling is in its own time, and the copper refits still chose the same) |

**A stop for memory, `mem_stop=0.85`, on by default.** At a day's boundary, a process that has needed more than 85 %
of its cap (`VmPeak`) stops and saves, recorded as at the gate with `gate_why: memory` in `NAME.status.json`, instead
of raising on a later, larger day. It comes after the memory restart (60 % of the cap, which the campaign keeps), so
it acts only on a fresh process's own need. On hosted runners such a run is held whatever the dispatch's `fit_max`
(`stage2/jobs_s2.py` `at_gate`) and carries on at ORC's larger cap (`orc606.sh import RUN_ID NAME` marks it `.tail`;
`orc606.py runs --runs-dir` lists it). On ORC, a run that stopped for memory at its own cap (or a larger one) is held
by `orc606.sh submit` until its method's cap is raised, which `$Y5/mem.json` does without a new commit.

**One run a job, 14 GiB, for the first wave's automated `gpbo7_cal` and `saasbo7`** (`stage2/jobs_s2.py` `SOLO`,
`SOLO_KB`; seeds 0 and 1, the only five-year runs of those two methods on hosted runners). Two more hosted jobs in
all. Every other run keeps two a job and its cap.

The first wave's automated model-based runs carry on at ORC from the gate (`orc606.py runs`, `tail`). Until now the
hosted planner would also have planned them again once approx1 was read (`fit_max` 1000 or 0 drops `gate_rows`, so
`at_gate` went false): now they stay held on hosted, whatever the dispatch says (`orc_tail`).

## The peak at 900 rows, by planner

Projected for a run at the gate (900 rows in its largest model, about day 430 to 520), with the fix: one pick's
measured peak (above) plus what the process has grown to by then, which the memory restart keeps under 60 % of the
cap. The network planners and `saasbo7` have no profile; their figures are projections from stage 0's year 1 and the
algebra.

| Planner | Basis | Peak at 900 rows (projected) | Hosted cap | Share of the cap |
|---|---|---|---|---|
| `gpbo7`, `gpbo7_ei`, `gpbo7_score` | a `gpbo7` pick measured at 900 rows: 2.2 GB; stage 0's year 1 peaked at 1.6 to 3.0 GB with the garbage | 2.5 to 3.5 GB | 5.7 GiB (6,000,000 kB) | 45 to 60 % |
| `gpbo7_cal` | a pick measured at 900 rows: 5.1 GB | 5.5 to 6.5 GB | **14 GiB** (was 7.6 GiB: 70 to 85 %) | 38 to 45 % |
| `saasbo7` | four fully Bayesian models: `gpbo7_cal`'s pick plus three more (16, n, n) covariances, factors and caches (about 0.4 GB each at 900 rows) | 6.5 to 8 GB | **14 GiB** (was 7.6 GiB: over 85 %) | 45 to 55 % |
| `bofn7`, `bofn7_noreuse`, `pkgfn3_ga` | MAP node models; stage 0's `bofn7` seed 0 peaked at 2.7 GB at day 365 (about 600 rows) with the garbage, no restart | 3 to 4.5 GB | 7.6 GiB | 40 to 60 % |

If one of them needs more, `mem_stop` stops it at 85 % and it carries on at ORC.

**Superseded later the same day** for `saasbo7` (9 to 13 GB at 900 rows) and for `gpbo7` and `gpbo7_score` on
BoTorch's own path (a pick 4.3 GB): see the section at the top.

## ORC's caps at year 5 (about 4,500 porosity rows), `fit_max=1000` and `0`

`fit_max` changes only the rows a hyperparameter fit sees (`twin/opt/fitcap606.py`): the model is conditioned on every
row, so the acquisition, which is the peak, is the same size with `1000` and with `0`. With `0`, each fit also sees
every row: a MAP fit's matrices are n × n (162 MB at 4,500 rows) and NUTS's gradient the same. The hosted 2,500-row
fits finished with a 9.5 GB resident peak, but that was mostly growing garbage; their size with the collection is not
measured yet.

| Method | ORC cap | Projected peak at 4,500 rows | Verdict |
|---|---|---|---|
| `gpbo7_cal` | 24 GB | 20 to 22 GB: the pick's transient grew from 3.2 GB (900 rows) to 8.1 GB (2,500), about as n^0.9, so about 14 GB at 4,500, plus 6 to 8 GB of state (the porosity model's (16, n, n) cache alone is 2.6 GB) | **too tight** (83 to 92 %): 32 GB recommended |
| `saasbo7` | 48 GB | 35 to 45 GB: four (16, n, n) models, each with its cache and, in the pruning, its covariance and factor (2 to 2.6 GB apiece) | **tight** (73 to 94 %): 64 GB recommended |
| MAP methods, network methods | 8 to 16 GB | a `gpbo7` pick at 2,500 rows finished under 14 GiB on hosted (hosted `prof2500`, `acq_map`), and at 4,500 rows too (`prof4500`) | likely enough |

**Superseded later the same day:** the caps are now 256 GB (`saasbo7`), 128 GB (`gpbo7_cal`) and 64 GB (MAP lists), in the
code; see the section at the top. As first written: the caps come from `orc606.py MEM_GB`, and `$Y5/mem.json` can now raise any method's cap
without a new commit. The ORC timing test already runs `prof5y.py` at 1,500, 2,500 and 4,500 rows for `gpbo7` and
`gpbo7_cal` (`orc606.py timing-tasks`), and `prof5y.py` now records each stage's memory with the collection, so the
4,500-row peak is measured on ORC before any run depends on it. `saasbo7` has no profile there; `saasbo7_day0`
(below) gives its first months, and its first ORC links would show the rest. With `mem_stop`, a run that needs more
than its cap stops and waits instead of failing.

## The two checks to dispatch

`ci/checks606.yml`, input `checks=gate_gpbo7_cal,saasbo7_day0` (the state check runs first, since `gate_gpbo7_cal`
needs it):

- `gate_gpbo7_cal`: the state check's day-365 state of automated `gpbo7_cal` seed 0, carried on toward the gate with
  the campaign's own options (`gc` and `mem_stop` on, memory restarts and hourly saves as the campaign has them) and
  the first wave's cap (14 GiB, alone on the runner), for as far as one hosted job gets (5 hours of running).
- `saasbo7_day0`: automated `saasbo7` seed 0 from day 0, the same.

Both run through `memdiag_y5.py`, which records each hour's memory and each day's heap, tensors and largest model's
rows, and changes nothing the run computes. Each passes if its run stops and saves (hours, the gate or `mem_stop`),
and fails if it raises. The summary line gives the last day, the rows, and the peak against the cap.

**Tried here in quick mode** (`checks606.py run saasbo7_day0 OUT --quick`, `hours=0.1`, this runner): the run went through `memdiag_y5.py` under its 14 GiB cap, stopped and saved (exit 3) at day 90.4, before the planner's first model, at 1,254 MB of address space, and the summary line came out as above ([`runs/saasbo7_day0_quick/`](runs/saasbo7_day0_quick/)). A quick `gate_gpbo7_cal` needs the quick state check first and was not run here.

## Files

- [`memdiag_y5.py`](memdiag_y5.py): the wrapper (memory each hour, the heap, tensors and counters each day; with
  `MEMDIAG_CYCLE_DAYS`, the cycle collector's garbage and one cycle through each kind; with `MEMDIAG_DEEP_DAYS`,
  objects by type, NumPy arrays, autograd graphs, JAX's live arrays, classes made at run time).
- [`runs/`](runs/): this session's records (each run's `memdiag.jsonl`, `mem.jsonl`, console and the decision
  comparison; the profiles' JSON).
- `pilot606.py` (`gc`, `mem_stop`), `stage2/jobs_s2.py` (`SOLO`, `at_gate`, `orc_tail`), `y5/orc/orc606.py` and
  `orc606.sh` (memory tails and holds, `mem.json`), `y5/prof/prof5y.py` (collection, memory records),
  `y5/checks/checks606.py` and `ci/checks606.yml` (the two checks).
