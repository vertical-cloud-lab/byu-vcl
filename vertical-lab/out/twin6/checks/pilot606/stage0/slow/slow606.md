# Stage 0: why `vertical_gpbo7_cal_s6` stops at day 359, and cuts that keep its picks

Everything here is simulated. The run is the pilot's `vertical_gpbo7_cal_s6` (automated lab, planner `gpbo7_cal`,
seed 6), carried on from its day-359 checkpoint (the pilot's artifact). Every measurement in this folder was made on
one AMD EPYC 7763 core shared with three other workers (load average about 14 on 4 cores, so a process got 40 to 45 %
of a core): CPU seconds are the measure, and wall times here are about 2.4 times longer. The environment is
`env606.sh`: the portable pin in effect, one thread, `PYTHONHASHSEED=0`, a 6.5 GB address-space cap. "Measured" means
timed here or read from the run's own logs; "estimated" means computed from measured numbers, with the arithmetic
given.

## 1. Day 359 is slow, and finite

**Nothing on day 359 runs forever.** The day needs about eight full searches by the aluminum planner, each taking
2,258 to 4,000 s on the pilot's runners, so about 7.5 hours in all: more than one 5.4-hour job. The pilot saved only
at a day's end, so every job restarted day 359 from hour 0 and was stopped inside it (`pilot606.py` counts six such
jobs).

Evidence:

* **The stuck run's own log** (measured, `bursts606.py`, `log_bursts606.txt`). The two jobs whose console logs are in
  the artifact made 4 searches (hours 4 to 7 of day 359: 2,258, 2,687, 2,751 and 2,613 s) and 5 searches (hours 4 to 8:
  2,811, 3,361, 3,444, 3,297 and 4,000 s, 16,914 s in all). Every one finished and wrote its record, and each job then
  ended "at the job's limit inside a simulated day; the last save stands". The job that finished day 358 used
  8,165.6 s of CPU in 8,169.5 s of wall time: the process was computing, not waiting.
* **The same day, carried on here with the cuts** (measured, `snap606.py`, `log_forward.txt`, `fw_calls.jsonl`). Every
  hourly planner call returns. Hours 0 to 3 offer the plan's held pick (rejected for capacity, admitted at hour 3); from
  hour 4 a full search comes every hour, and each search's three picks are admitted within the same hour, until hour 10,
  when the third is rejected for capacity. Hours 11 to 15 offer that pick (admitted at hour 15), and the plan being
  empty, hour 16 searches again. That is 8 full searches on day 359, at the hours the stand-in run below predicted. The
  first 7 (hours 4 to 10) took 1,366 s of CPU without the checks' cost (169 to 177 s each; 328 s at hour 9, which also
  refit two models); the 8th (hour 16) was stopped unfinished after about 420 s, to keep to this work's time. The
  searches at hours 4 to 8 reach the stuck run's states and picks bit for bit (section 4).
* **The engine asks a planner at most once a simulated hour** (`round6.run_async`, `DT_H` = 1 h), so a day has at
  most 24 searches.
* **The whole remaining year, with stand-in searches** (estimated, `admit606.py`, `log_admit606.txt`,
  `admit606.json`). The twin was run from the checkpoint to day 365 with each full search replaced by three new
  stand-in designs (a real pick's settings, a uniformly drawn composition clear of the planner's taboo); the
  planner's daily plan and the lab's admissions are the run's own. Through hour 16 it matches the carried-on run call
  for call: the same admissions, the same rejections, searches at the same hours. The burst
  ends at hour 10, when the atomizer's queue fills (two of three admitted, then "capacity"): **day 359 has 8 full
  searches** (hours 4, 5, 6, 7, 8, 9, 10 and 16) and **days 360 to 364 have one each**, 13 in all. The run reached the
  year's end in 36.9 s of CPU.

**Why the bursts.** The planner plans once a day (`REPLAN_H` = 24 h): a full search picks 3 designs, which are offered
hour by hour until each has started, and a new full search comes only when none is left
(`bo7._BO7.propose`). The lab admits a powder only when its gate (machine shop, then the doser, then the atomizer's
queue, at most `GATE_W` hours behind; `campaign.gate_ok`) can take it. Most hours it can't: up to day 359 the lab
answered "capacity" 28,052 times and "ok" 1,779 times, so picks wait in the plan and no search is needed. When the
atomizer's queue has room, all three picks are admitted in the hour they are offered, the plan is empty at the next
hourly call, and the planner searches again: a search every hour until the queue fills. The WIP limit (kanban,
73.2 lots) is never near: 17 to 46 lots were waiting. Days 300 to 359 averaged 1.75 searches a day; the burst days (2 or
more searches an hour apart) 319, 326, 337, 351, 358 and 359 had 3 to 8, usually between hours 10 and 15. Day 359's
burst starts at hour 4 and each of its searches costs more than earlier ones: a search's cost grows with the data
(485 rows for strength and elongation, 579 for porosity and cracks at day 359) and with the designs in flight, which
join the acquisition's baseline (50 at the burst's start, 60 by hour 8): from about 900 s a search at day 300 to 2,300
to 4,000 s from day 347.

## 2. Where a decision's time goes

**Profile** (measured): py-spy at 50 Hz on a replay of the hour-4 decision (decision 251) without cuts
(`prof606.py ... cuts=none`), stopped after 37.8 minutes of wall time, about 1,000 s of CPU, mostly pick 1's genetic
search (2,268 s of samples; top 40 in `prof_base_pyspy.txt`, raw stacks in `spy_base1.txt.xz`). Shares of the
samples:

| part | share |
| --- | ---: |
| the genetic search (pymoo, pick 1) | 97.7 % |
| qLogNEI's samples and objectives, per candidate | 97.4 % |
| the four models' joint posterior over [baseline; candidate] | 93.7 % |
| of which the fully Bayesian porosity model (16 MCMC draws) | 83.6 % |
| GPyTorch's predictive covariance | 72.2 % |
| of which the product `K(X_full, X_train) S` | 52.6 % |
| kernel evaluations | 20.2 % |
| BoTorch's cached-Cholesky sampling (what qLogNEI needs from the posterior) | 3.9 % |

**One acquisition evaluation** on BoTorch's path costs 1.035 s of CPU here (16 designs, `cands606.py`,
`log_cands606.txt`, with a cProfile top 40 of 16 more). Each call asks every model for the joint posterior over the
pruned baseline (219 rows: 485 measured designs and 50 in flight, pruned) plus the candidate, and GPyTorch computes
`K(X_full, X_train) S` for all 220 rows (`S S^T = (K + s^2 I)^-1`): for the porosity model a 220 x 579 by 579 x 579
product per draw, 16 draws, 2.4 GFLOP, of which qLogNEI then uses one row.

**The rest of the decision** (measured, `prof606.py` wrappers, `replay_snap1.json`; the cuts leave these parts as they
are), per pick: building the acquisition 46 to 47 s, nearly all of it two calls of `prune_inferior_points`, each
drawing 2,048 posterior samples for 64 (draw, output) blocks: bo7's own on the 535 measured and in-flight designs
(24 to 26 s; it keeps 40 of the 50 in flight), then BoTorch's on the 485 measured ones inside qLogNEI (20 to 21 s; it
keeps about 219); per decision: model updates 3.1 s (conditioning; a refit adds more), the
made-classifier 0.46 s, `Acq.parts` 0.15 s. The searches score 2,525 designs for pick 1 (population 64, 50
generations) and about 1,000 each for picks 2 and 3 (`WARM_GENS` = 25), 4,533 in all, of which 4,510 are distinct: no
repeats worth caching.

**The baseline decision, per pick** (CPU here; evaluations x 1.035 s is estimated, the rest measured):

| | pick 1 | pick 2 | pick 3 | decision |
| --- | ---: | ---: | ---: | ---: |
| genetic search: population x generations | 64 x 50 | 64 x 25 (warm) | 64 x 25 (warm) | |
| acquisition evaluations | 2,525 | 996 | 1,009 | 4,530 (+3 final) |
| their cost on BoTorch's path (estimated) | 2,613 s | 1,031 s | 1,044 s | 4,692 s |
| the search's own work (pymoo) | 0.8 s | 0.5 s | 1.0 s | 2.3 s |
| building the acquisition | 46.5 s | 45.8 s | 47.2 s | 139.5 s |
| of which the two prunings | 45.3 s | 44.6 s | 45.9 s | 135.8 s |
| model updates (conditioning), made-classifier, `Acq.parts`, data, cost line | | | | 3.9 s |
| **total** | | | | **4,837 s** (estimated) |

On the pilot's runners (another CPU, no pin in effect) the same decision took 2,258 s and 2,811 s.

## 3. The cuts (`twin/opt/fast606.py`)

Opt-in, in this process only: `from twin.opt import fast606; fast606.install()` (`uninstall()` restores). The
module's docstring explains each cut and its class (plan606.md section 9).

* **rows** (exact in algebra, different round-off). For an `Acq`'s qLogNEI, each model's posterior is computed for
  the candidate rows only: with `W_b = K(X_b, X_train) S` cached once per acquisition, `mean(x) = m0 + K(x, X_train) a`,
  `cov(x, X_b) = K(x, X_b) - (K(x, X_train) S) W_b^T`, `cov(x, x) = K(x, x) - (K(x, X_train) S)(K(x, X_train) S)^T`,
  un-standardized as `Standardize` does, then BoTorch's own low-rank Cholesky update and sampling with the same cached
  `baseline_L` and base samples. The models, caches, sampler, objective and constraints are BoTorch's and GPyTorch's
  own objects. GPyTorch centers each kernel block on the mean of its first argument's rows, so a candidate's kernel row
  computed alone differs from the same row of `K(X_full, X_train)` in the last bits: bit-identical reuse of BoTorch's
  rows is not possible, and the values agree to round-off. Inside it, two pieces are exact reuse (bit-identical): the
  base samples are reshaped once per acquisition rather than per call, and the MAP models' blocks of `baseline_L`
  (16 copies under the fully Bayesian model's draws, checked bit for bit at run time) are solved once, not 16 times.
* **chunk** (exact in algebra, different round-off; only with rows): an ensemble's `Acq` scores 64 candidates a call
  (a generation) instead of 8. A value then moves in its last bits with the other candidates of its call.
* **Safety.** The first call of each acquisition also runs BoTorch's path on 2 candidates and compares; with
  `fast606.CHECK = k` every k-th call compares 8 more. A difference above `1e-6 x (1 + largest value)` (a model the rows
  don't cover) sends that acquisition BoTorch's way for good; a NaN, an infinity or a failed Cholesky falls back to
  BoTorch's path for that call. `twin/tests/test_fast606.py` checks both on a small fully Bayesian plus MAP qLogNEI
  (2 tests, 5 s).

**Measured savings** (CPU here):

| | BoTorch's path | with the cuts | ratio |
| --- | ---: | ---: | ---: |
| one acquisition evaluation (`log_cands606.txt`) | 1.035 s | 0.0085 s (8 a call, rows) / 0.0056 s (64 a call, rows + chunk) | 122x / 185x |
| the genetic searches of one decision (4,533 evaluations) | 4,692 s (estimated) | 32.9 s | 143x |
| one decision, day 359 hour 4 (`replay_snap1.json`) | 4,837 s (estimated) | 178.2 s | 27x |
| full searches of the carried-on run, hours 4 to 10 (without the checks' cost) | 2,258 to 4,000 s (the stuck run, its runners, hours 4 to 8) | 172.5, 169.0, 169.7, 177.3, 175.1, 327.9 (two refits), 174.6 s; mean 195.2 s | |

With the cuts, 76 % of a decision is the two prunings (135.8 s of 178.2 s), which the cuts don't touch, and a search
that refits models pays for the fits as before (the one at hour 9 refit two MAP models: 328 s instead of about 175 s).
The cut decision's peak resident memory was 3.2 GB (the prunings' samples), under the run's 7.8 GB cap.

## 4. The picks are kept

**Same states, same picks as the run without cuts** (measured, `check606.py`, `check606.json`). The carried-on run's
searches at hours 4 to 8 of day 359 reach the stuck run's decisions 251 to 255, every search the stuck run made that
day, with every model's rows, the baseline and the designs in flight bit for bit equal (the stuck run's `dNNNNN.npz`).
**All 15 picks (3 a decision) are the same designs, bit for bit** (`z`, 23 numbers each). Their acquisition values
(-14.3 to -15.8) differ by at most 7.9e-9 (5.2e-10 relative); 12 of the 15 by 1.6e-12 or less. The stuck run made its
picks without cuts, on other CPUs, without the pin in effect, yet BoTorch's own path gives its values bit for bit here
too (`final606.py`, `log_final606.txt`: picks 1 and 2 of decision 251, both ways in the same acquisition), so these
differences are the cut's own: 3.5e-13 (2.4e-14 relative) for pick 1, 5.3e-9 (3.6e-10 relative) for pick 2. The three
larger differences are all second picks (5.3e-9, 7.3e-10, 7.9e-9), whose acquisitions hold the first pick among the
designs in flight; why round-off grows there was not studied. The searches at hours 9, 10 and 16 go past the stuck run's
last record, so they have nothing to compare with; their shadow checks are in the totals below.

**Same machine, with and without** (measured). On 16 designs of decision 251's first acquisition, the cut's values
differ from BoTorch's by at most 2.6e-12 (4.3e-14 relative) at 8 a call and 2.4e-11 at 64 a call, and rank the 16
designs in the same order (`log_cands606.txt`); BoTorch's own values are bit-identical between 4 and 8 a call. The
shadow checks inside the carried-on run (BoTorch's path on 8 candidates every 16th call and on 2 at every acquisition's
first call: 56 of 763 calls) found at most 7.8e-10 on an MC objective sample (8.9e-10 relative) and 5.4e-8 on a
posterior sample, with no fallback and no mismatch.

**Reproducible.** A replay of decision 251's state in a fresh process (`prof606.py`, `replay_snap1.json`) gives the
carried-on run's picks and values bit for bit.

**Why round-off doesn't move the picks here, and when it could.** The genetic search uses values only through
comparisons. The smallest gap between two distinct values among those one search scored is 6.4e-13 (pick 3) to
1.9e-9 (pick 2), close to the largest difference measured, so a tie to that precision could in principle flip one
comparison; in 15 of 15 picks it did not. The cuts' class is "identical up to round-off", not "bit-identical".

## 5. Days 359 to 365

| | searches | CPU |
| --- | ---: | ---: |
| day 359 (`admit606.py`; 8 confirmed by the carried-on run) | 8 | without cuts 7.5 h (range 5.0 to 8.9 h); with cuts 0.43 h (measured: 0.38 h for the first 7) |
| days 360 to 364 (`admit606.py`) | 5 | without cuts 4.7 h (range 3.1 to 5.6 h); with cuts 0.27 h |
| **all** | **13** | **without cuts 12.2 h (8.2 to 14.4 h); with cuts 0.70 h** |

Arithmetic: searches x the stuck run's day-359 search time without cuts (mean 3,383 s, 5 searches of the last job;
low 2,258 s, high 4,000 s, both measured), and searches x 195 s with cuts (the mean of the carried-on run's 7
finished searches, refits included, here). The
engine's own hours cost little (the stand-in run did 6 days in 36.9 s); add about 0.1 h a job for loading and saving
the 114 MB checkpoint. The cut's 195 s is measured with the portable pin in effect on this AMD CPU; the pilot's
runners without the pin would be faster (section 6).

**Jobs** (5-hour jobs: `hours=5.0`, the step's timeout 335 minutes):

* without cuts, saving only at a day's end (the pilot as it ran): **never**. Day 359 alone needs 7.5 h of searches
  (5.0 to 8.9 h), more than a job.
* without cuts, saving at a planner call inside a day (stage 0's `inday`): **3 jobs** (12.2 h of searches with
  `hours=4.4`, below; 4 at the high end, 14.4 h), on runners like the pilot's and without the pin in effect
  (`legacy=1`).
  With the pin in effect, 2 to 5 times as many (section 6). Caution: a job stops at the first hour's step after its
  hours, so it runs up to one search past them, and an uncut search at day 359 (2,258 to 4,000 s, and growing) is
  longer than the 35 minutes the step's timeout leaves after `hours=5.0`. A job whose last search runs past 335 minutes
  is killed before it saves and loses everything since its last save. For this run without cuts, `hours=4.4` or less
  keeps the last search inside the timeout.
* with the cuts: **1 job** (0.70 h of searches here), with or without saves inside a day.

## 6. Measured and not taken

* **The pin's cost.** The portable pin (`MKL_CBWR=COMPATIBLE`, MKL's CPU-independent branch) makes the decision's
  matrix products 2 to 5 times slower on this AMD CPU (`pinmm606.py`, one thread, GFLOP/s by CPU time): the posterior's
  `K S` product 4.97 against 19.58 with the AVX2 pin and 19.08 with no pin, pruning's sampling product 5.61 against
  29.05 and 28.59, Cholesky 4.08 against 8.67 and 8.68. The pilot imported numpy before `twin`, so its pin never took
  effect; stage 0's runs (`pilot606.py` without `legacy=1`) will have it, and every matrix-heavy planner will slow
  down by about that much. Not a cut of this kind: it is a choice of reproducibility over speed, for plan606.md.
* **Pruning (76 % of a decision with the cuts).** Its 64 (draw, output) blocks include 48 copies of the MAP models'
  blocks, but each draw gets its own base samples, so the products aren't repeats and only the Cholesky factors (a
  small part) could be shared. Skipping BoTorch's second pruning of a baseline bo7 has just pruned would change the
  baseline (other random draws): not exact, and it would need an edit in `bo7.py`. Not taken.
* **Caching repeated candidates**: 4,510 of 4,533 are distinct. Nothing to gain.
* **Model refits** (MAP, L-BFGS) come every few days and cost about 150 s here (hour 9); untouched.

## 7. Using the cuts in the pilot

Nothing in `bo7.py`, `bofn7.py`, `arms606.py`, `calib606.py`, `confirm606.py` or `pilot606.py` needs to change for the
cuts themselves. To use them in a pilot job, `pilot606.py` needs a switch (I may not edit it): after
`bo7.RandomFiltered.REFIT_GROWTH_BY = {"log_por": 0.05}`, add

```python
FAST = kv.pop("fast", "0") == "1"                       # stage 0: fast606's cuts (twin/opt/fast606.py), picks kept
if FAST:                                                 # to round-off (slow606.md)
    from twin.opt import fast606                         # noqa: E402
    fast606.install()
```

and `fast=FAST` in `SWITCHES`. To finish this run as the pilot ran it: `legacy=1 inday=1 fast=1` (`inday` defaults to
off with `legacy=1`). The cuts change only how the acquisition is computed and nothing that is saved, so a run can
switch them on at a resume; its picks then match the uncut run's to round-off (15 of 15 the same designs here).

## Files

Scripts (all take `source env606.sh` first): `common606s.py` (the pilot's switches, loading and saving states),
`bursts606.py` (the stuck run's searches by day), `snap606.py` (carry the run on from the checkpoint, save each
search's state, log every planner call), `prof606.py` (one decision from a saved state, timed, with or without cuts,
optionally under cProfile), `acq1606.py` (a decision's first acquisition, built as the planner builds it),
`cands606.py` (one acquisition both ways), `final606.py` (a decision's picks scored both ways), `check606.py` (the
pick checks), `admit606.py` (the stand-in run to the year's end), `pinmm606.py` (the pin's cost), `spysum606.py`
(py-spy summary), `summ606.py` (`slow606.json`). The cuts: `twin/opt/fast606.py`; their tests:
`twin/tests/test_fast606.py`.

Outputs: `slow606.json` (every measurement and estimate), `bursts606.json`, `fw_state0.json`, `fw_calls.jsonl`,
`fw_decisions.jsonl`, `replay_snap1.json` (+ `.evals.npz`: every candidate scored, with its value), `check606.json`,
`admit606.json`, `admit_calls.jsonl`, `pinmm606.json`, `prof_base_pyspy.txt`, `spy_base1.txt.xz`, and every run's
console output in `log_*.txt`.

## CPU used

Process CPU time of every run this work made, from `/usr/bin/time` in the logs unless marked "about" (those were
read from `ps` or not logged):

| run | CPU s |
| --- | ---: |
| `snap606.py` without cuts, to the first search (`log_snap1.txt`) | 14.4 |
| the baseline decision under py-spy, stopped (`log_base1.txt`): Python, about; py-spy itself | 1,000; 180.3 |
| development runs not kept (profiles of 16 candidates, first versions of the cut, matrix timings), about | 630 |
| `prof606.py` with the cuts: two runs that failed at the end (log path), about; the clean one (`log_fast1.txt`) | 278; 183.6 |
| `snap606.py` with the cuts, day 359 carried on (`log_forward.txt`) | 2,167.4 |
| `cands606.py` (a failed start; `log_cands606.txt`) | 9.2; 92.5 |
| `pinmm606.py` (two failed starts; `log_pinmm606.txt`) | 24.1; 135.8 |
| `admit606.py` (three stopped starts, about; `log_admit606.txt`) | 205; 47.0 |
| `final606.py` (`log_final606.txt`) | 128.4 |
| `twin/tests/test_fast606.py`; `check606.py`, `bursts606.py`, `spysum606.py`, `summ606.py` | 5.3; under 10 |
| **total** | **about 5,100 s = 1.4 CPU-hours** (about 1,900 s of it approximate) |
