# PR 606: the pilot that chooses the full rerun's arms, prepared and not dispatched

<!-- uncapped606 -->
> **Marked on 2026-12-31:** the pilot's random searches (`random_filtered`, `random_uniform`) drew their designs from a region without aluminum's mineral-burden cap, which every other arm's region has (stage 0's fault 2, [`faults_s0.md`](stage0/faults/faults_s0.md)). They were not rerun. Wherever this report's tables show them, they are marked † *uncapped*; stage 0's and stage 2's random searches have the cap. Text written before this note refers to the uncapped versions too.


**Update, 2026-12-29: the pilot has run** (119 of its 120 runs finished then; the 120th finished in stage 0 on
2026-12-31). Its results are in section 9, how it
handles noise in section 10, and the full benchmark's plan, for approval, in section 11. The rest of this file
describes the pilot as prepared.

**Update, 2026-12-31: stage 0 and the MS&T level** (section 12). Sterling approved two changes to the plan, stage 0
and the fast part of stage 1, about 285 CPU-h on hosted runners. Section 12 says what ran here, what it cost, and what
is left for the two workflows in `ci/`.

Sterling asked on [PR 606](https://github.com/vertical-cloud-lab/byu-vcl/pull/606) (issue 605) for a pilot that
decides which planners go into the full rerun: one simulated year, both labs, 8 paired seeds. The pilot is prepared
and has **not** been dispatched. No ORC job has been started. Everything here is simulated.

Section 7's decision rule was committed before any pilot job ran
([`c22ef97`](https://github.com/vertical-cloud-lab/byu-vcl/commit/c22ef97)). Later commits add the cost and one change
to the protocol, made after the conventional lab's measurement runs and still before any pilot job
([`7397c01`](https://github.com/vertical-cloud-lab/byu-vcl/commit/7397c01)). That lab now confirms on days 270 and 300
rather than 300 and 330, because a repeat sent on day 330 may not come back by day 365. A third recommendation rule is
also recorded, for the report only; R is still the posterior mean rule.

After Sterling approved the pilot, one fix went in first, also before any pilot job
([`24d63da`](https://github.com/vertical-cloud-lab/byu-vcl/commit/24d63da)). The planners' objective and the
recommendation now apply the mineral-burden cap that the planner's score and the truth already applied (section 8). The
decision rule is unchanged.

## In short

1. **`bofn7`'s two fixes work, and two more faults were found and fixed** (section 1). Pruning carried the automated
   lab past day 278, and the conventional lab built 16 reprints (issue 605's seed 0: none). Each decision's acquisition objects
   kept the network's cached factors alive, up to 633 MB of tensors, which killed the automated run at the cap after
   day 329; `bofn7` now frees them. A start-up fault that needs round 8's engine switches delayed `bofn7`'s first
   decision by about 90 days in both labs; holding its calculation requests until it first decides restores
   `gpbo7`'s start. Through the pilot's own job script, under the same 3.5 GB cap, the automated lab reached day 310 (stopped at its hours and saved) at 2.0 GB of address space at most (the first run: out of memory after day 329 at 3.2 GB), with 50 reprints chosen, 52 built and 35 of those tested; the conventional lab finished the year at 1.5 GB, with 31 chosen, 25 built and 16 tested.
2. **The variants are arms** (section 2): `gpbo7_score`, `gpbo7_ei`, and `gpbo7_cal` from step 3. Round 8's "5 of 24"
   came from three frozen points of round 7's run. At 19 points of round 8's own runs the full acquisition picked
   feasible designs most often (37 of 76, against 35 and 25). Its misses come from the porosity model's optimism at
   the designs the search picks (the optimizer's curse), not from multiplying uncertain constraints.
3. **A fully Bayesian porosity model fixes the overconfidence** (section 3). BoTorch's `FullyBayesianSingleTaskGP`
   takes the next 30 days' z sd from 1.53 to 1.10 and 95 % coverage from 0.76 to 0.87, and wins 13 of 14 windows.
   Input warping is worse, and leave-one-out cannot see the problem. `gpbo7_cal` joins the pilot.
4. **Confirmation is built** (section 4): the lab repeats its top three candidates on fixed days, by the same rule for
   every arm, in lab time and money, and three recommendation rules are recorded. In the five finished
   conventional-lab runs, 3 recommend an alloy whose true utility is 0 at day 365. With the mineral-burden cap fixed,
   2 would (section 8).
5. **The oracle searches every setting** (section 5). No run of 100 beats it (the closest reaches 0.970 of it).
   Targets are recomputed for seeds 0–7.
6. **The pilot is ready and not dispatched** (section 6): 120 jobs, about 194 CPU-h, each one hosted-runner job
   (the automated lab's `bofn7` may need a second, resumed from its checkpoint), with full logs kept. Its job script was run here end to end. The fully Bayesian arms (`saasbo7`,
   `gpbo7_cal`) gain 70–100 MB with every decision, in torch's own memory rather than in any Python object, so a year
   would not fit their 8 GB cap. The job script now saves such a run when it passes 60 % of its cap and carries it on
   in a fresh process within the same job. In a test, the restarted run's picks matched the unbroken run's through
   decision 21. After that, last-bit round-off changed some picks, so a restarted run is a valid run of its arm and
   seed rather than a bit-identical copy. It is a reproducible one, though: a second run restarted on the same days
   matched the first bit for bit (section 1).
7. **The decision rule was committed before any pilot job** (section 7). The full rerun costs about 1,475–3,646 CPU-h for
   three years and 4,138–11,163 for five, depending on the arms and seeds. The automated lab's model-based arms need ORC.
   The longest single run is the automated lab's `bofn7`, at about 430 CPU-h for five years.
8. **The mineral-burden cap is fixed, before any pilot job** (section 8). `bo7.Acq`'s objective, which every model-based
   arm and the recommendation of every arm use, now gives 0 above MBS 0.174, as the planner's score and the truth do.
   Before the fix, in the conventional lab's `gpbo7` seed 1, a tested design above the cap was the most frequent
   incumbent at 34 of 109 decisions. The posterior mean rule named an alloy above the cap, true utility 0, on 8 of 9
   dates, including day 365. After it, no run had such an incumbent or recommendation. Of the recommendations already
   recorded, those on 14 of 77 dates named an alloy above the cap. Under the fixed rule, `random_filtered` seed 0's
   recommendation at day 365 goes from true utility 0 to 0.608. The pilot should run from
   [`c061f9c`](https://github.com/vertical-cloud-lab/byu-vcl/commit/c061f9c) (in full
   `c061f9cc937933bc55a50b1be9b6926f178f46ea`).

## Before dispatch

1. **Copy the workflow into place.** [`ci/pilot606.yml`](../../../../ci/pilot606.yml) goes to
   `.github/workflows/pilot606.yml`; the Claude app cannot write there. The mineral-burden fix did not change it.
2. **The mineral-burden cap is fixed** (section 8, [`24d63da`](https://github.com/vertical-cloud-lab/byu-vcl/commit/24d63da)).
   It reaches every model-based arm (`gpbo7`, its variants, `saasbo7` and `bofn7`) and the recommendation of every arm,
   random search included.
3. **Dispatch from the commit checked here**, not the branch name, so that later pushes cannot change what runs. The
   workflow passes `branch` to `actions/checkout`, which takes a full commit SHA:

   ```
   gh workflow run pilot606.yml -f branch=c061f9cc937933bc55a50b1be9b6926f178f46ea
   ```

   The defaults run all 120 jobs. Runs still going at 5 hours are saved; dispatch again with the same SHA and
   `resume_run_id` set until none is waiting.

## 1. `bofn7`'s two fixes, through a campaign

Issue 605 fixed two `bofn7` faults after its paired runs, each with a test but neither through a campaign:

- **The crash.** The automated lab's seed 0 ran out of memory at day 278. A pruning fallback had kept every tested
  design, 129 of them. The baseline is now pruned on its own, as BoTorch's `prune_baseline` does for `gpbo7`.
- **Lost reprints.** In the conventional lab `bofn7` chose 246 reprints over two seeds (143 in seed 0) and only 2 were
  built. The engine turned them away for capacity and `bofn7` dropped them. Now a reprint turned away for capacity
  waits for the printer.

### The first runs: both fixes work, and two more faults

Both seed-0 runs were repeated with round 8's engine and every switch on: `a7=edge,lots,targets,ids,keyed,routes`,
`WARM_GENS=25`, copper's liquidus cap, and porosity refits at 5 % growth. Each ran under a 3.5 GB address-space cap
(`ulimit -v`). The runner is [`run606.py`](run606.py); the tables are [`step1/step1_606.md`](step1/step1_606.md).

| Run | Reached | Peak resident (VmHWM), MB | Peak address space (VmPeak), MB | CPU-h | Issue 605, seed 0 |
|---|---|---|---|---|---|
| automated lab | **day 329**, then out of memory at the cap | 2664 | 3176 | 1.12 | out of memory at day 278 |
| conventional lab | day 365 | 1049 | 1570 | 0.52 | finished |

- **Pruning works.** No decision kept every tested design. After day 260 the baseline kept at most 44 of up to 179
  tested designs.
- **Reprints are built.** In the conventional lab 28 reprints were chosen, 16 were built on a lot printed before and
  10 of those were tested. Issue 605's seed 0 chose 143 and built none. The automated lab chose 21 by day 328.

**A second memory fault, in the automated lab.** The run still died after day 329, at the same cap. A replay that
counted live tensors every simulated day ([`step1/diag_mem606.py`](step1/diag_mem606.py),
[`step1/mmap2/`](step1/mmap2/)) showed a sawtooth: 4.7 MB of tensors between decisions on day 229, 517 MB on day 235,
633 MB on day 239, 35 MB on day 240. Grouped by shape and owner, they were (128, n, n) inverse Cholesky factors in
the network's cached baseline samples (`NetModel._cache`), from several decisions at once. Each decision's acquisition
objects outlived the decision and kept them alive, so several decisions' worth piled up before they were freed. Now
`bofn7.BOFN7.RELEASE` (off by default, on in `pilot606.py`) frees every acquisition's BoTorch object and the
network's caches when a decision ends. A test checks that the decision is unchanged and the caches are gone.

**Low throughput in the conventional lab.** That `bofn7` run tested 23 new alloys in the year, against 47 for `gpbo7`
on the same engine. The cause is in the start-up, before any model decides
([`step1/diag3/`](step1/diag3/), [`step1/diag4/`](step1/diag4/)):

- Both planners use the same start-up designs, and the two runs are identical to day 51.
- On day 52, `bofn7`'s first calculation requests added a planner call. Initial designs that the lab refuses go back on
  the list one at a time at the front, which reverses their order, so from then on `bofn7` took them in a different
  order. Under keyed draws each design's luck follows it, so the runs diverged.
- In this seed that order made lots too small to print: 9 of 15 usable lots before day 130 were under the 30 g a
  print needs, against 5 of 15 for `gpbo7`. Its first model decision came on day 207.5, against 109.5.

**The automated lab had the same fault.** Its first `bofn7` run made its first model decision on day 227.8, against
day 140.4 for round 8's `gpbo7` on the same seed, so it reached day 329 with only 117 decisions. Issue 605's paired
runs were not affected (first decisions on days 109.5–122.4): the fault needs round 8's engine switches, under which
the lab refuses start-up designs and each design keeps its own draws.

The fix holds `bofn7`'s calculation requests until its network first decides (`bofn7.BOFN7.DEFER_SIMS`, on in
`pilot606.py`; tested). The start-up is then `gpbo7`'s: in the automated lab the first decision moves to day 140.5,
and in the conventional lab
([`step1/defer606.md`](step1/defer606.md); new alloys tested / best true utility at each day):

| Run | First model decision | Day 150 | Day 210 | Day 240 |
|---|---|---|---|---|
| `bofn7`, no hold | day 207.5 | 0 / 0 | 3 / 0 | 7 / 0 |
| `bofn7`, with the hold | day 112.5 | 5 / 0.57 | 12 / 0.71 | 17 / 0.73 |
| `gpbo7` | day 109.5 | 4 / 0.38 | 12 / 0.73 | 18 / 0.73 |

### The verification runs: the pilot's own job script, every switch on

Both seed-0 runs again, now through the pilot's own job script (`pilot606.py`, as the workflow runs it): every round 8 switch on, the release and the hold, the same 3.5 GB address-space cap, `MALLOC_ARENA_MAX=2`, one thread ([`step1/verify606.md`](step1/verify606.md), from `step1_606.py verify`).

| Run | Reached | Peak resident (VmHWM), MB | Peak address space (VmPeak), MB | CPU-h | Aluminum decisions | Tested designs, most / kept in the baseline, most |
|---|---|---|---|---|---|---|
| automated lab | day 310 (stopped at its hours, saved) | 1412 (first run: 2664) | 1955 (first run: 3176) | 3.04 | 171 | 240 / 52 |
| conventional lab | day 365 (finished) | 997 (first run: 1049) | 1541 (first run: 1570) | 0.91 | 115 | 63 / 19 |

| Run | Reprints chosen | Turned away for capacity and put back (times) | Built on a lot printed before | Of those, tested | New alloys tested | Best true utility |
|---|---|---|---|---|---|---|
| automated lab | 50 | 1027 | 52 | 35 | 207 | 0.7818 |
| conventional lab | 31 | 4509 | 25 | 16 | 48 | 0.7613 |

**The fully Bayesian arms need more than 3.5 GB of address space.** `saasbo7`'s first measurement run died at its
first fit (day 109) with `std::bad_alloc` at 3.5 GB while resident memory was 1.35 GB. A NUTS fit starts about 20
threads, and glibc gives each its own malloc arena. `MALLOC_ARENA_MAX=2` (now in the workflow) takes a fit's peak
address space from 3.0 to 2.1 GB. With it, `saasbo7` and both `gpbo7_cal` runs still stopped at 3.5 GB, on days 133,
140 and 178, at 3.2–3.3 GB of address space and 2.6 GB resident
([`measure/*/crash_3p5GB*/`](measure/)). The pilot gives `saasbo7`, `gpbo7_cal` and `bofn7` 8 GB
(`jobs606.MEM_KB`); a hosted runner has 16 GB and runs one job. At 8 GB the three runs were run again here. `conventional_saasbo7_s0` reached day 186 before I stopped it, at 5.6 GB of address space and 4.7 GB resident at most (past 3.5 GB from day 134); `conventional_gpbo7_cal_s0` reached day 163 before I stopped it, at 4.5 GB of address space and 3.6 GB resident at most (past 3.5 GB from day 141); `vertical_gpbo7_cal_s0` reached day 207 before I stopped it, at 4.6 GB of address space and 3.8 GB resident at most (past 3.5 GB from day 179).

**The fully Bayesian arms leak, and a fresh process clears it.** Resident memory grew with every decision: `conventional_saasbo7_s0` from 1.71 GB after decision 1 (day 110) to 4.58 GB after decision 30 (day 186), 99 MB a decision; `conventional_gpbo7_cal_s0` from 1.44 GB after decision 1 (day 110) to 3.61 GB after decision 22 (day 163), 103 MB a decision; `vertical_gpbo7_cal_s0` from 1.40 GB after decision 1 (day 141) to 3.70 GB after decision 33 (day 207), 72 MB a decision. At that rate a year would not fit in 8 GB. No tensor visible to Python grows and none holds an autograd graph (census by [`step1/diag_mem606.py`](step1/diag_mem606.py), [`step1/mem_cal_1/`](step1/mem_cal_1/)). Tracing every Python and NumPy allocation across the day-123 decision found 89 MB still live, all of it the engine's own records ([`step1/mem_cal/`](step1/mem_cal/), `DIAG_TM=117,124`). The growth is therefore in torch's own memory. In isolation ([`step1/leak/`](step1/leak/)), each NUTS fit leaves about 14.5 MB more in use, at calib606's settings and at BoTorch's defaults alike, and repeated ensemble acquisitions leave nothing. That accounts for only part of the growth, so I did not chase the rest. Instead, `pilot606.py` now saves the run at a day's boundary once its address space passes 60 % of the cap (`mem_restart`, 4.7 GB of the 8 GB), and carries it on in a fresh process within the same job. The arms capped at 3.5 GB never come near their 2.1 GB threshold: the most any of them reached here is 1.6 GB.

**A restart keeps the run's rules and random draws, but not every last bit.** In a test with the threshold lowered to 0.35 of the cap, the conventional `gpbo7_cal` restarted 3 times by day 168: on day 129 at 2.75 GB, down to 1.36 GB the next day; on day 144 at 2.76 GB, down to 1.42 GB the next day; on day 166 at 2.79 GB, down to 1.37 GB the next day. Over the 164 days both runs reached, its address space peaked at 2.81 GB, against 4.48 GB for the unbroken run. Through the first restart nothing changed. After the second, builds measured later differed in the last bits of their simulated measurements: log porosity by 4e-14 (from decision 15 on); observed utility by 2e-16 (from decision 21 on); yield strength (MPa) by 1e-13 (from decision 21 on), one or two units in the last place. At decision 22 the models were refit on those values, the fits came out slightly different, and 3 of that decision's 8 proposals differ. Every pick before decision 22, and the planners' counters on all 164 days, are identical to the unbroken run's. So a restarted run is a valid run of the same arm and seed, with the same rules and the same keyed random draws, but not a bit-identical copy of an unbroken one. A run on a different CPU type isn't either, and hosted runners vary. The likeliest source is state that a fresh process rebuilds slightly differently (a cache recomputed, or a set iterated in another order); I did not trace it. The 5-hour stop and resume uses the same save and load, so it can do the same; the earlier `gpbo7` resume test happened to stay bit-identical to day 175 (section 6). The comparison: [`step1/memstop/compare.json`](step1/memstop/compare.json), from [`step1/memstop606.py`](step1/memstop606.py). **The difference is deterministic.** A second run of the same test, saved on the same days and carried on from its day-144 checkpoint, is bit-identical to the first in all 24 decisions both made. So a restarted run reproduces itself, and the pilot's runs stay repeatable as long as their restarts fall on the same days ([`step1/memstop_repeat/`](step1/memstop_repeat/)).

**At the pilot's own settings** (8 GB, restart at 60 %), the conventional `saasbo7` reached day 341 (stopped at its hours and saved) with 3 restarts: on day 162 at 4.79 GB, 1.37 GB the next day; on day 201 at 4.81 GB, 1.37 GB the next day; on day 271 at 4.92 GB, 1.37 GB the next day. Its address space never passed 5.08 GB; the unbroken run had passed 5.6 GB by day 186 and was still growing ([`step1/memstop_saasbo7/`](step1/memstop_saasbo7/)). Against its unbroken 8 GB run (to day 186), every pick in all 30 decisions both made is identical; some data differ in the last bits ([`compare.json`](step1/memstop_saasbo7/compare.json)).

## 2. Round 8's ablation variants as planners

### 2a. The arms ([`twin/opt/arms606.py`](../../../../twin/opt/arms606.py))

At round 8's frozen points, `gpbo7`'s full acquisition picked 5 feasible designs of 24. One GP of the score picked
18, and EI at the best observed value picked 12. A pick's own utility is not what expected improvement maximizes, so
the test is a campaign. Each variant below is a campaign arm that differs from `gpbo7` in one thing only:

| Arm | What differs from `gpbo7` | How |
|---|---|---|
| `gpbo7_score` | One BoTorch `SingleTaskGP` of the planner's own score replaces the four quantity models (strength, elongation, porosity, cracks). There are no outcome constraints, because the density bar and the crack rule are inside the score. | `GPBO7Score`. The same `bo7.Fit` handles fitting, refits and conditioning. The rows are round 8's `ablate.score_rows`: one per build (aluminum) or per measured deposit block (copper). A tested part enters at its measured utility. An untested part already past a bar enters at 0. An untested part still waiting for its test is left out. |
| `gpbo7_ei` | qLogEI at the best observed utility replaces qLogNEI's noisy incumbent | `GPBO7EI`. `bo7.Acq(incumbent="best_f")` is reached through a hook that is off by default, `bo7._BO7.acq_kw`. |
| `gpbo7_cal` | Step 3's calibration fix replaces the porosity model: BoTorch's `FullyBayesianSingleTaskGP` (NUTS) on porosity alone | `GPBO7Cal`. It raises an error unless a fix is set (`arms606.use_cal`); `pilot606.py` sets step 3's (`calib606.use_in_arms606()`). |

Everything else is `gpbo7`'s own code: the old start, the daily plan, three picks per decision, designs in flight as
`X_pending`, the "made" classifier, the cost line, the search, warm-started picks and refits. Nine tests pass
([`twin/tests/test_arms606.py`](../../../../twin/tests/test_arms606.py); with `bofn7`'s, 31 in
[`tests_bofn7_arms606.txt`](tests_bofn7_arms606.txt)). Among them: `gpbo7_score` decides on one model with no
constraints, `gpbo7_ei` is qLogEI at the best observed value, `gpbo7_cal` fits porosity fully Bayesian and is charged
the lab's thinking time for it, and `gpbo7` is unchanged by the hooks.

### 2b. Why the full acquisition picked worse at round 8's points ([`why/why606.md`](why/why606.md))

**Round 8's 5 of 24 came from three frozen points of one run, and that run was round 7's.** Round 8's ablation froze
round 7's paired `gpbo7` run (automated lab, seed 0) at days 214, 270 and 330. Rebuilt here, those points reproduce
exactly. The same comparison was then made at 19 frozen points from round 8's own five `gpbo7` runs, with 4 search
seeds each:

| Variant | Feasible picks, round 8's own runs (19 points) | True utility of the picks, mean | Round 8's points (days 214, 270, 330) |
|---|---|---|---|
| `gpbo7`, the full acquisition | **37 of 76** | 0.35 | 0, 5 and 0 of 8 |
| one GP of the score (`gpbo7_score`) | 35 of 76 | 0.28 | 8, 7 and 3 of 8 |
| qLogEI at the best observed (`gpbo7_ei`) | 25 of 72 | 0.24 | 2, 3 and 7 of 8 |
| no constraints | 0 of 14 | – | – |

On round 8's own runs the full acquisition picked feasible designs most often. Round 8's ranking does not hold
beyond its three points, so all three arms go into the pilot to be judged in campaigns. The full acquisition's
shortfall is worst early in the year (4 of 16 before day 220, every miss a density failure).

The request named three possible causes. Checked by day and by constraint:

- **Overconfidence on new designs: yes, at the designs the search picks.** At 1,600 designs drawn at random, the
  porosity model is calibrated (z sd 0.93, mean +0.14; P(feasible) 0.04 predicted, 0.03 realized). At `gpbo7`'s picks
  it is optimistic (z sd 1.60, mean +0.99; P(feasible) 0.71 predicted, 0.59 realized). Over all 3,006 picks of the
  year, P(feasible) was 0.69 predicted and 0.53 realized. The lab's own readings show the same, with no truth
  involved (0.58 against 0.47). The search picks where the model errs in its favor, which is the optimizer's curse.
  Every variant shows it: one GP of the score 0.63 against 0.47, qLogEI 0.46 against 0.35. Day 214 is the extreme
  case: P(density bar met) 0.74 predicted, 0 realized.
- **Several uncertain constraints multiplied: a minor part.** The crack constraint is calibrated at the picks (0.88
  predicted, 0.87 realized). Nearly every miss is the density bar: 29 of 39 at round 8's runs, 18 of 19 at round 8's
  points.
- **Something else: at day 330, one fixed set of QMC draws.** There the model itself rated the picks at 0.10: `gpbo7`
  picked long shots. Late in the year, qLogNEI's improvement is measured against a joint sample of 110 tested designs,
  which leaves almost nothing for designs whose utility moves with theirs. Among those long shots, the GA took
  whichever its one fixed set of 128 draws favored. On other draws those picks lose a median of 20 log units; at every
  other point checked, at most 0.5.

**A correctness bug found on the way, not the cause, and since fixed.** `bo7.Acq`'s objective had no mineral-burden
cap, so a tested design above the cap entered qLogNEI's incumbent at its uncapped utility. It happened in 2 of the 5
round 8 runs, early in the year (the automated lab's seed 0, days 140–235: an incumbent of 0.73 against a best observed
of 0.07). Removing it did not raise feasibility (0 of 16 feasible picks against 3 of 16). It was fixed before any
pilot job ([`24d63da`](https://github.com/vertical-cloud-lab/byu-vcl/commit/24d63da)), and the fix reached further
than the incumbent (section 8).

Step 3 addresses the overconfidence. The fork's other suggestion, re-scoring the GA's best designs on fresh QMC draws
late in the year, is not built.

## 3. The overconfidence on new designs ([`calib/calib606.md`](calib/calib606.md))

BoTorch 0.18.1's `SingleTaskGP` defaults already are the dimension-scaled priors (Hvarfner et al. 2024): an RBF kernel
with a LogNormal(√2 + log(d)/2, √3) lengthscale prior and a LogNormal(−4, 1) noise prior. That is `gpbo7`'s current
porosity model, and it is the model that is overconfident. The options tried are all BoTorch's own
([`twin/opt/calib606.py`](../../../../twin/opt/calib606.py), each a drop-in `bo7.Fit`).

**How they were judged.** For each window, a fresh fit on the rows a traced `gpbo7` run had at that day was scored on
the rows that came back over the next 30 days. Those rows are the planner's own new picks. Scores: log predictive
density (LPD) and coverage. There were 14 automated-lab windows with 10 or more rows to come (round 7 seed 0; round 8
seeds 0, 2 and 3):

| Option | LPD, next 30 days | z mean / sd | 68 % / 95 % coverage | Beats the default (median LPD gain) | CPU s per fit |
|---|---|---|---|---|---|
| default (`gpbo7` now) | −2.84 | +0.32 / 1.53 | 0.52 / 0.76 | – | 1.3 |
| **fully Bayesian `FullyBayesianSingleTaskGP`** (NUTS 128/128/8, 16 draws) | **−1.72** | **0.00 / 1.10** | **0.62 / 0.87** | **13 of 14 (+0.31)** | 27 |
| BoTorch's pre-0.12 defaults (Matern-5/2, Gamma priors), MAP | −1.74 | −0.43 / 1.00 | 0.63 / 0.92 | 9 of 14 (+0.12) | 0.3 |
| Matern-5/2 with the dimension-scaled priors, MAP | −2.26 | +0.18 / 1.38 | 0.54 / 0.83 | 11 of 14 (+0.16) | 1.4 |
| input warping (`Warp` after `Normalize`), MAP | −4.08 | +0.61 / 1.94 | 0.41 / 0.68 | 3 of 10 (−0.71) | 4.0 |

- **Leave-one-out cannot see the problem:** its z sd is 0.87–0.95 for every option.
- **Input warping makes it worse.**
- **The Gamma-prior defaults** cost nothing extra and are calibrated on average, but biased the other way: new picks
  come out less porous than predicted. They beat the default at only 18 of 32 windows across the four runs. In the
  conventional lab they are clearly better (7 of 9 windows). A cheap runner-up, not a clear fix.
- **The crack model needs no fix:** the default is near calibrated (z sd 1.09–1.23).
- CPU seconds were measured on 2 crowded cores, so about 2× high.

**The fix: the fully Bayesian porosity model, on porosity alone.** `calib606.use_in_arms606()` gives it to
`gpbo7_cal`; the other quantity models stay `gpbo7`'s. It meets section 7's rule 6 (better next-30-day LPD and
coverage), so `gpbo7_cal` is in the pilot. Its acquisition becomes an ensemble over the 16 draws, so `gpbo7_cal`
is charged the lab's thinking time as `saasbo7` is, through two hooks that change nothing for the other arms
(`bo7._BO7.acq_draws`, `arms606.GPBO7Cal._charge_fit`; tested).

**What it costs.** A NUTS fit of porosity took 27 CPU s here at the windows' rows, against 1.3 s for the default, and
`gpbo7_cal`'s acquisition averages over 16 draws. Over one year that is affordable (section 6). Over three or five
years in the automated lab it is not cheap: refit at every 5 % more rows, as round 8's switches refit porosity, a
NUTS fit grows with the cube of the rows like any GP fit, and the projection puts `gpbo7_cal` at 230 CPU-h a run
for five years against `gpbo7`'s 77 (section 7). If it goes to a long rerun, its fully Bayesian refits should be
rationed after year 1 (for example at every 25 % more rows), or the Gamma-prior MAP fit used after year 1.

**Limits.** These are fresh fits, not the planner's held 10 %-growth models. The next 30 days' rows are picks that
`gpbo7` made with its MAP model, so only a campaign shows whether the fully Bayesian model picks better; that is
what `gpbo7_cal` in the pilot measures.

## 4. Confirm before recommending ([`twin/confirm606.py`](../../../../twin/confirm606.py))

In round 8, many recommended alloys had one lucky test and a true utility of 0. The confirmation step is what a real
lab would do about that. It is run by the lab, not the planner, and follows the same rule for every arm, random search
included:

- **When.** Aluminum only, whatever the arm: on days 300 and 330 in the automated lab, and on days 270 and 300 in
  the conventional lab, where a repeat sent on day 330 may not come back by day 365 (see below).
- **Which.** The 3 new alloys with the largest posterior mean utility, constraints included, under the common models.
  The common models are `gpbo7`'s quantity models (a fresh MAP `SingleTaskGP` per quantity), fitted to the arm's own
  measurements, scored by `bo7.recommend`'s rule. An alloy confirmed on day 300 is not sent again on day 330; the next
  one down takes its place.
- **What.** The repeat is an exact copy of the build behind the alloy's best measured test: the same lot, all nine
  cube settings, and the bars in the same place. If that lot no longer holds the 30 g a print needs, another lot of the
  alloy is used. If none has enough, a new lot is atomized. The planner's own step tests the repeat if it is sound, as
  for any build.
- **Cost.** It is paid in lab time and money like any print or lot. It waits for the printer like any downstream step
  (`GPBO3.rejected`): a repeat turned away for capacity waits at the front of the planner's list, and one turned away
  for any other reason is recorded and dropped.
- **Recommending.** On days 120, 150, … 330 and 365, three rules are recorded, all on data that include the repeats:
  - the alloy with the largest posterior mean, which is round 8's rule;
  - the alloy with the largest 10th percentile of the same posterior. This is 0 unless the models give the alloy at
    least a 90 % chance of passing every rule;
  - added after seeing the runs below: the largest posterior mean among alloys **tested at least twice**. A repeat
    that came out unsound and was never tested does not count. This rule names nothing while no alloy has two tests.

  Each recommendation is reported with its true utility. The truth is read only for that report. Section 7's
  measure R stays the posterior mean rule, as it was written before any pilot job ran; the other two are reported
  beside it.
- **Copper** has no confirmation step. A copper repeat is a second large deposit (1–2 kg of powder, usually a new
  atomization) plus a 30-day immersion. In one year most arms test 0–3 copper alloys in the conventional lab.
- **Random states.** The hooks save and restore every random state, so the run's own draws are untouched except by
  the confirmation work itself.

**One example, from a test run** (the conventional lab, `gpbo7`, seed 0, confirmations moved to days 150 and 160;
[`resume_test/`](resume_test/)):

- On day 150 the top candidate was alloy 35. It had a posterior mean of 0.62 and a 10th percentile of 0.61 from one
  test, but its true utility is 0.
- Its repeat came in at 98.65 % density, under the 99.5 % bar, and scored 0.
- By day 175 alloy 35's posterior mean had fallen to 0.07. Both rules then named alloy 55, whose true utility is
  0.32.

How often each arm and rule recommends an alloy whose true utility is 0 is what the pilot measures, over 8 seeds per
arm. The runs made here, one seed per arm, show the mechanism ([`confirm_report606.md`](confirm_report606.md)):

| Run (conventional lab, seed 0) | Best tested alloy | Posterior mean rule: alloy (true utility) | 10th percentile rule: alloy (true utility) |
|---|---|---|---|
| `gpbo7` | 0.804 | 230 (0.803) | 179 (0.782) |
| `gpbo7_ei` | 0.770 | 252 (0.727) | 150 (0.729) |
| `gpbo7_score` | 0.761 | 200 (**0**) | 200 (**0**) |
| `random_filtered` † | 0.609 | 99 (**0**) | 99 (**0**) |
| `random_uniform` † | 0 | 163 (**0**) | 163 (**0**) |

At day 365, 3 of these 5 runs recommend an alloy whose true utility is 0, under either rule. These runs confirmed on
days 300 and 330; they began before the conventional lab's dates moved to 270 and 300 and before the third rule.
They also ran before the mineral-burden fix (section 8). Alloy 99 is above the cap (MBS 0.45), so its true utility is 0
by definition. Scored again with the cap on the same data, both rules name alloy 120 (true utility 0.608) instead, and 2
of the 5 runs recommend an alloy whose true utility is 0.

**What the runs showed about timing.** In the conventional lab, a repeat sent on day 330 may not come back by day
365. `gpbo7_score`'s three day-330 repeats did not: one was built but not tested, and two were never built while the
printer worked through the planner's own picks. At day 365, both rules then named alloy 200: one test, posterior mean
0.81, 10th percentile 0.77, true utility 0. Its repeat was the untested build. Random search, with a lighter load,
got all three of its day-330 repeats tested. The 10th percentile rule did no better there, because the MAP models'
10th percentile sits barely below the mean for an alloy tested once: the same overconfidence as in step 3. The
measurement runs began before the third rule existed, so it is not in their records.

## 5. The oracle ([`oracle/oracle606.md`](oracle/oracle606.md), [`twin/targets606.py`](../../../../twin/targets606.py))

A `gpbo7` run scored 0.863 (issue 605, automated lab, seed 1) against an oracle of 0.825. The old oracle
(`targets7`) drew compositions at random, used one fixed random grid of 400 print or deposit settings, held the
atomizer at its defaults, and climbed on composition only. The planners tune every setting and go to its limits:
that run had four print settings at a limit and a lot poured at 115 mbar.

The new oracle searches the planners' own space (`acqopt.Domain`: every limit and every setting). It scores a design
by `oracle.true_utility` at the design's own settings, averaged over atomizer draws. Its starts include every run's
best part from every seed, round 7's oracle designs, the reference alloys and random designs. Then come 3 GA
restarts and local climbs, about 9,000–15,000 evaluations per seed and campaign (57,000 for seed 1's aluminum).
T1 is the best reference alloy with every setting searched; T2 is halfway from T1 to the oracle.

| Seed | Aluminum: old → new oracle | Best aluminum run | Al T1 / T2 | Copper: old → new | Cu T1 / T2 |
|---|---|---|---|---|---|
| 0 | 0.871 → 0.898 | 0.851 | 0.778 / 0.838 | 0.758 → 0.760 | 0.584 / 0.672 |
| 1 | 0.825 → **0.890** | 0.863 | 0.743 / 0.816 | 0.789 → 0.791 | 0.551 / 0.671 |
| 2 | 0.871 → 0.883 | 0.833 | 0.762 / 0.823 | 0.762 → 0.764 | 0.608 / 0.686 |
| 3 | 0.899 → 0.900 | 0.862 | 0.842 / 0.871 | 0.775 → 0.778 | 0.655 / 0.716 |
| 4 | – → 0.878 | – | 0.782 / 0.830 | – → 0.782 | 0.614 / 0.698 |
| 5 | – → 0.914 | – | 0.751 / 0.832 | – → 0.757 | 0.568 / 0.662 |
| 6 | – → 0.893 | – | 0.821 / 0.857 | – → 0.783 | 0.586 / 0.684 |
| 7 | – → 0.890 | – | 0.761 / 0.825 | – → 0.749 | 0.587 / 0.668 |

**No run beats it:** 0 of 100 run-campaigns, the closest at 0.970 of its seed's oracle. The 0.863 run is now under
0.890. Each run's best part, rebuilt from its trace and scored the oracle's way, is within 0.0006 of what the run
recorded. Every copper oracle design has a liquidus of 1,100–1,128 °C, under the 1,250 °C cap. Seeds 4–7 had no old
oracle. `targets606.targets(seed)` has the same shape as `targets7.targets`.

## 6. The pilot, prepared and not dispatched

### What runs

One simulated year, both labs, seeds 0–7, round 8's engine with every switch on. The job list is
[`jobs606.py`](jobs606.py):

- in both labs: `gpbo7`, `gpbo7_score`, `gpbo7_ei`, `gpbo7_cal`, `bofn7`, `random_filtered` (filtered random search)
  and `random_uniform` (uniform random search);
- in the conventional lab only: `saasbo7`.

That is 7 × 2 × 8 + 8 = **120 jobs, one run each**. `gpbo7_cal` earned its place by section 7's rule 6 (section 3).
The job names are `<lab>_<arm>_s<seed>`, for example `vertical_gpbo7_ei_s3` or `conventional_saasbo7_s7`.
`python out/twin6/checks/pilot606/jobs606.py list` prints all of them; `table` prints each with its memory cap and
CPU-hours.

### CPU-hours and memory, per job

One run is one thread. "Measured here" is a run made on this runner while it was shared, which gave a run 0.2–0.3 of
a CPU, so its decision CPU is inferred from wall time and is the least reliable figure here. The budget is the larger
of every basis that applies ([`cost606.md`](cost606.md), section 7): round 8's measured years, issue 605's runs, the
runs made here, and for the variants at least `gpbo7`'s cost, since they run `gpbo7`'s search.

| Lab | Arm | Year 1, a run: measured here | Year 1, a run: the budget (largest seed) | Budget's basis | Memory cap | 8 seeds |
|---|---|---|---|---|---|---|
| vertical | `gpbo7` | – | 1.99 | round 8 (cost8, warm, 3 seeds) | 3.5 GB | 16.0 |
| vertical | `gpbo7_score` | 0.80 (this runner, projected from day 341) | 1.99 | gpbo7's budget (the same search) | 3.5 GB | 16.0 |
| vertical | `gpbo7_ei` | 0.83 (this runner, projected from day 326) | 1.99 | gpbo7's budget (the same search) | 3.5 GB | 16.0 |
| vertical | `gpbo7_cal` | – | 3.42 | gpbo7's budget + NUTS refits of the porosity model | 8.0 GB | 27.3 |
| vertical | `bofn7` | 6.26 (this runner, projected from day 310) | 6.26 | PR 606, this runner, projected from day 310 | 8.0 GB | 50.1 |
| vertical | `random_filtered` † | – | 0.63 | round 8 (cost8, 4 seeds) | 3.5 GB | 5.1 |
| vertical | `random_uniform` † | – | 0.25 | round 8 (cost8, 4 seeds) | 3.5 GB | 2.0 |
| conventional | `gpbo7` | 0.42 | 0.42 | PR 606, this runner | 3.5 GB | 3.4 |
| conventional | `gpbo7_score` | 0.36 | 0.42 | gpbo7's budget (the same search) | 3.5 GB | 3.4 |
| conventional | `gpbo7_ei` | 0.44 | 0.44 | PR 606, this runner | 3.5 GB | 3.5 |
| conventional | `gpbo7_cal` | – | 0.60 | gpbo7's budget + NUTS refits of the porosity model | 8.0 GB | 4.8 |
| conventional | `bofn7` | 0.92 | 0.92 | PR 606, this runner | 8.0 GB | 7.4 |
| conventional | `random_filtered` † | 0.41 | 0.41 | round 8 (cost8, 2 seeds) | 3.5 GB | 3.3 |
| conventional | `random_uniform` † | 0.27 | 0.27 | PR 606, this runner | 3.5 GB | 2.2 |
| conventional | `saasbo7` | – | 4.20 | gpbo7's budget, its decisions x16 (round 7's saasbo7 search), + NUTS refits of all four models | 8.0 GB | 33.6 |
| **all** | **120 jobs** | | | | | **194** |

Every job is one hosted-runner job: the largest budget is under the 5 hours after which a run saves and stops.
The pilot's budget is about 194 CPU-h. A hosted runner runs one job, so a run has a whole CPU and its wall time is about its CPU time: the longest job is about 6.3 hours (vertical bofn7). At 20 jobs at once (for example, GitHub's Free plan) the 120 jobs take about 10 hours of wall time. A check on the automated lab's `bofn7`: its verification run had used 3.0 CPU-h by day 310, its decisions growing dearer with the rows (about 10 CPU s a simulated day over days 140-200, 356 over its last 10). At that last pace, still rising, its year comes to at least 8.5 CPU-h, more than one 5-hour job, so the budget above, issue 605's, is low for it: its 8 pilot jobs will probably each need one resume (`resume_run_id`), and its three- and five-year costs are likely higher than projected.

<details><summary>The 120 jobs (<code>jobs606.py table</code>)</summary>

| Job | Lab | Planner | Seed | Memory cap, GB | CPU-h (year 1) |
|---|---|---|---|---|---|
| `vertical_gpbo7_s0` | vertical | `gpbo7` | 0 | 3.5 | 1.99 |
| `vertical_gpbo7_s1` | vertical | `gpbo7` | 1 | 3.5 | 1.99 |
| `vertical_gpbo7_s2` | vertical | `gpbo7` | 2 | 3.5 | 1.99 |
| `vertical_gpbo7_s3` | vertical | `gpbo7` | 3 | 3.5 | 1.99 |
| `vertical_gpbo7_s4` | vertical | `gpbo7` | 4 | 3.5 | 1.99 |
| `vertical_gpbo7_s5` | vertical | `gpbo7` | 5 | 3.5 | 1.99 |
| `vertical_gpbo7_s6` | vertical | `gpbo7` | 6 | 3.5 | 1.99 |
| `vertical_gpbo7_s7` | vertical | `gpbo7` | 7 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s0` | vertical | `gpbo7_score` | 0 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s1` | vertical | `gpbo7_score` | 1 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s2` | vertical | `gpbo7_score` | 2 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s3` | vertical | `gpbo7_score` | 3 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s4` | vertical | `gpbo7_score` | 4 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s5` | vertical | `gpbo7_score` | 5 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s6` | vertical | `gpbo7_score` | 6 | 3.5 | 1.99 |
| `vertical_gpbo7_score_s7` | vertical | `gpbo7_score` | 7 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s0` | vertical | `gpbo7_ei` | 0 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s1` | vertical | `gpbo7_ei` | 1 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s2` | vertical | `gpbo7_ei` | 2 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s3` | vertical | `gpbo7_ei` | 3 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s4` | vertical | `gpbo7_ei` | 4 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s5` | vertical | `gpbo7_ei` | 5 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s6` | vertical | `gpbo7_ei` | 6 | 3.5 | 1.99 |
| `vertical_gpbo7_ei_s7` | vertical | `gpbo7_ei` | 7 | 3.5 | 1.99 |
| `vertical_gpbo7_cal_s0` | vertical | `gpbo7_cal` | 0 | 8.0 | 3.42 |
| `vertical_gpbo7_cal_s1` | vertical | `gpbo7_cal` | 1 | 8.0 | 3.42 |
| `vertical_gpbo7_cal_s2` | vertical | `gpbo7_cal` | 2 | 8.0 | 3.42 |
| `vertical_gpbo7_cal_s3` | vertical | `gpbo7_cal` | 3 | 8.0 | 3.42 |
| `vertical_gpbo7_cal_s4` | vertical | `gpbo7_cal` | 4 | 8.0 | 3.42 |
| `vertical_gpbo7_cal_s5` | vertical | `gpbo7_cal` | 5 | 8.0 | 3.42 |
| `vertical_gpbo7_cal_s6` | vertical | `gpbo7_cal` | 6 | 8.0 | 3.42 |
| `vertical_gpbo7_cal_s7` | vertical | `gpbo7_cal` | 7 | 8.0 | 3.42 |
| `vertical_bofn7_s0` | vertical | `bofn7` | 0 | 8.0 | 6.26 |
| `vertical_bofn7_s1` | vertical | `bofn7` | 1 | 8.0 | 6.26 |
| `vertical_bofn7_s2` | vertical | `bofn7` | 2 | 8.0 | 6.26 |
| `vertical_bofn7_s3` | vertical | `bofn7` | 3 | 8.0 | 6.26 |
| `vertical_bofn7_s4` | vertical | `bofn7` | 4 | 8.0 | 6.26 |
| `vertical_bofn7_s5` | vertical | `bofn7` | 5 | 8.0 | 6.26 |
| `vertical_bofn7_s6` | vertical | `bofn7` | 6 | 8.0 | 6.26 |
| `vertical_bofn7_s7` | vertical | `bofn7` | 7 | 8.0 | 6.26 |
| `vertical_random_filtered_s0` | vertical | `random_filtered` † | 0 | 3.5 | 0.63 |
| `vertical_random_filtered_s1` | vertical | `random_filtered` † | 1 | 3.5 | 0.63 |
| `vertical_random_filtered_s2` | vertical | `random_filtered` † | 2 | 3.5 | 0.63 |
| `vertical_random_filtered_s3` | vertical | `random_filtered` † | 3 | 3.5 | 0.63 |
| `vertical_random_filtered_s4` | vertical | `random_filtered` † | 4 | 3.5 | 0.63 |
| `vertical_random_filtered_s5` | vertical | `random_filtered` † | 5 | 3.5 | 0.63 |
| `vertical_random_filtered_s6` | vertical | `random_filtered` † | 6 | 3.5 | 0.63 |
| `vertical_random_filtered_s7` | vertical | `random_filtered` † | 7 | 3.5 | 0.63 |
| `vertical_random_uniform_s0` | vertical | `random_uniform` † | 0 | 3.5 | 0.25 |
| `vertical_random_uniform_s1` | vertical | `random_uniform` † | 1 | 3.5 | 0.25 |
| `vertical_random_uniform_s2` | vertical | `random_uniform` † | 2 | 3.5 | 0.25 |
| `vertical_random_uniform_s3` | vertical | `random_uniform` † | 3 | 3.5 | 0.25 |
| `vertical_random_uniform_s4` | vertical | `random_uniform` † | 4 | 3.5 | 0.25 |
| `vertical_random_uniform_s5` | vertical | `random_uniform` † | 5 | 3.5 | 0.25 |
| `vertical_random_uniform_s6` | vertical | `random_uniform` † | 6 | 3.5 | 0.25 |
| `vertical_random_uniform_s7` | vertical | `random_uniform` † | 7 | 3.5 | 0.25 |
| `conventional_gpbo7_s0` | conventional | `gpbo7` | 0 | 3.5 | 0.42 |
| `conventional_gpbo7_s1` | conventional | `gpbo7` | 1 | 3.5 | 0.42 |
| `conventional_gpbo7_s2` | conventional | `gpbo7` | 2 | 3.5 | 0.42 |
| `conventional_gpbo7_s3` | conventional | `gpbo7` | 3 | 3.5 | 0.42 |
| `conventional_gpbo7_s4` | conventional | `gpbo7` | 4 | 3.5 | 0.42 |
| `conventional_gpbo7_s5` | conventional | `gpbo7` | 5 | 3.5 | 0.42 |
| `conventional_gpbo7_s6` | conventional | `gpbo7` | 6 | 3.5 | 0.42 |
| `conventional_gpbo7_s7` | conventional | `gpbo7` | 7 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s0` | conventional | `gpbo7_score` | 0 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s1` | conventional | `gpbo7_score` | 1 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s2` | conventional | `gpbo7_score` | 2 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s3` | conventional | `gpbo7_score` | 3 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s4` | conventional | `gpbo7_score` | 4 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s5` | conventional | `gpbo7_score` | 5 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s6` | conventional | `gpbo7_score` | 6 | 3.5 | 0.42 |
| `conventional_gpbo7_score_s7` | conventional | `gpbo7_score` | 7 | 3.5 | 0.42 |
| `conventional_gpbo7_ei_s0` | conventional | `gpbo7_ei` | 0 | 3.5 | 0.44 |
| `conventional_gpbo7_ei_s1` | conventional | `gpbo7_ei` | 1 | 3.5 | 0.44 |
| `conventional_gpbo7_ei_s2` | conventional | `gpbo7_ei` | 2 | 3.5 | 0.44 |
| `conventional_gpbo7_ei_s3` | conventional | `gpbo7_ei` | 3 | 3.5 | 0.44 |
| `conventional_gpbo7_ei_s4` | conventional | `gpbo7_ei` | 4 | 3.5 | 0.44 |
| `conventional_gpbo7_ei_s5` | conventional | `gpbo7_ei` | 5 | 3.5 | 0.44 |
| `conventional_gpbo7_ei_s6` | conventional | `gpbo7_ei` | 6 | 3.5 | 0.44 |
| `conventional_gpbo7_ei_s7` | conventional | `gpbo7_ei` | 7 | 3.5 | 0.44 |
| `conventional_gpbo7_cal_s0` | conventional | `gpbo7_cal` | 0 | 8.0 | 0.6 |
| `conventional_gpbo7_cal_s1` | conventional | `gpbo7_cal` | 1 | 8.0 | 0.6 |
| `conventional_gpbo7_cal_s2` | conventional | `gpbo7_cal` | 2 | 8.0 | 0.6 |
| `conventional_gpbo7_cal_s3` | conventional | `gpbo7_cal` | 3 | 8.0 | 0.6 |
| `conventional_gpbo7_cal_s4` | conventional | `gpbo7_cal` | 4 | 8.0 | 0.6 |
| `conventional_gpbo7_cal_s5` | conventional | `gpbo7_cal` | 5 | 8.0 | 0.6 |
| `conventional_gpbo7_cal_s6` | conventional | `gpbo7_cal` | 6 | 8.0 | 0.6 |
| `conventional_gpbo7_cal_s7` | conventional | `gpbo7_cal` | 7 | 8.0 | 0.6 |
| `conventional_bofn7_s0` | conventional | `bofn7` | 0 | 8.0 | 0.92 |
| `conventional_bofn7_s1` | conventional | `bofn7` | 1 | 8.0 | 0.92 |
| `conventional_bofn7_s2` | conventional | `bofn7` | 2 | 8.0 | 0.92 |
| `conventional_bofn7_s3` | conventional | `bofn7` | 3 | 8.0 | 0.92 |
| `conventional_bofn7_s4` | conventional | `bofn7` | 4 | 8.0 | 0.92 |
| `conventional_bofn7_s5` | conventional | `bofn7` | 5 | 8.0 | 0.92 |
| `conventional_bofn7_s6` | conventional | `bofn7` | 6 | 8.0 | 0.92 |
| `conventional_bofn7_s7` | conventional | `bofn7` | 7 | 8.0 | 0.92 |
| `conventional_random_filtered_s0` | conventional | `random_filtered` † | 0 | 3.5 | 0.41 |
| `conventional_random_filtered_s1` | conventional | `random_filtered` † | 1 | 3.5 | 0.41 |
| `conventional_random_filtered_s2` | conventional | `random_filtered` † | 2 | 3.5 | 0.41 |
| `conventional_random_filtered_s3` | conventional | `random_filtered` † | 3 | 3.5 | 0.41 |
| `conventional_random_filtered_s4` | conventional | `random_filtered` † | 4 | 3.5 | 0.41 |
| `conventional_random_filtered_s5` | conventional | `random_filtered` † | 5 | 3.5 | 0.41 |
| `conventional_random_filtered_s6` | conventional | `random_filtered` † | 6 | 3.5 | 0.41 |
| `conventional_random_filtered_s7` | conventional | `random_filtered` † | 7 | 3.5 | 0.41 |
| `conventional_random_uniform_s0` | conventional | `random_uniform` † | 0 | 3.5 | 0.27 |
| `conventional_random_uniform_s1` | conventional | `random_uniform` † | 1 | 3.5 | 0.27 |
| `conventional_random_uniform_s2` | conventional | `random_uniform` † | 2 | 3.5 | 0.27 |
| `conventional_random_uniform_s3` | conventional | `random_uniform` † | 3 | 3.5 | 0.27 |
| `conventional_random_uniform_s4` | conventional | `random_uniform` † | 4 | 3.5 | 0.27 |
| `conventional_random_uniform_s5` | conventional | `random_uniform` † | 5 | 3.5 | 0.27 |
| `conventional_random_uniform_s6` | conventional | `random_uniform` † | 6 | 3.5 | 0.27 |
| `conventional_random_uniform_s7` | conventional | `random_uniform` † | 7 | 3.5 | 0.27 |
| `conventional_saasbo7_s0` | conventional | `saasbo7` | 0 | 8.0 | 4.2 |
| `conventional_saasbo7_s1` | conventional | `saasbo7` | 1 | 8.0 | 4.2 |
| `conventional_saasbo7_s2` | conventional | `saasbo7` | 2 | 8.0 | 4.2 |
| `conventional_saasbo7_s3` | conventional | `saasbo7` | 3 | 8.0 | 4.2 |
| `conventional_saasbo7_s4` | conventional | `saasbo7` | 4 | 8.0 | 4.2 |
| `conventional_saasbo7_s5` | conventional | `saasbo7` | 5 | 8.0 | 4.2 |
| `conventional_saasbo7_s6` | conventional | `saasbo7` | 6 | 8.0 | 4.2 |
| `conventional_saasbo7_s7` | conventional | `saasbo7` | 7 | 8.0 | 4.2 |
| **120 jobs** | | | | | **193.7** |

</details>

### The job script ([`pilot606.py`](pilot606.py))

One run per job: `pilot606.py LAB ARM SEED 365 DIR hours=5.0`.

- **Switches.** It sets everything on as round 8's `run8.py` runs it, plus round 8's rerun switches
  (`a7=edge,lots,targets,ids,keyed,routes`, `WARM_GENS=25`, copper's liquidus cap, porosity refits at 5 % growth),
  `bofn7`'s release of each decision's caches and its held calculation requests (section 1), and step 3's porosity
  model for `gpbo7_cal`. All of them are recorded in the run's files.
- **Arms.** It registers `bofn7` and the new arms, and installs copper's CALPHAD node and the confirmation step (on
  days 300 and 330 in the automated lab, 270 and 300 in the conventional lab).
- **Stopping and resuming.** A run still going 5 hours after its job started stops at the next simulated day's
  boundary and saves a checkpoint (`twin/ckpt6.py`: the twin, its planners, the hooks' state and every random state).
  It writes `status.json` and exits 3. The next job, given the same arguments and that file, carries on from that day.
- **Restarting for memory.** At a day's boundary where the run's address space is past 60 % of its cap, the run is
  saved the same way and carried on in a fresh process within the same job (`mem_restart`; each restart is logged in
  `restarts.jsonl`). Only the fully Bayesian arms are expected to restart (section 1).
- **Files.** A finished run writes its row, its trace (every design's lots, builds and tests, with the truth beside
  them), `rec.json` (all three recommendation rules at every date, plus the confirmations and what became of them),
  the memory and CPU log for every simulated day, the planners' decision logs and its console log. It then exits 0.

**Resuming gives the same run, up to round-off.** A conventional `gpbo7` run was stopped at day 26 and resumed. To
day 175 it matched an unbroken run in every row field, trace, confirmation and decision; only timings differed
([`resume_test/compare.json`](resume_test/compare.json)). A `gpbo7_cal` run restarted three times for memory matched its
unbroken run's picks through decision 21. After that, last-bit differences in two simulated measurements changed 3 of
the 8 proposals at decision 22 (section 1). A resumed run is a valid run of the same arm and seed, not always a
bit-identical one.

**Tested end to end here.** A 15-day `bofn7` job in the conventional lab ran through the script and recorded every
switch. Every measurement run above is the job script itself, run as the workflow runs it (the job's own cap,
`MALLOC_ARENA_MAX=2`, one thread): 13 runs in [`measure/`](measure/), 6 of them a full year (all in the
conventional lab: `gpbo7`, its two variants, `bofn7` and both random searches), plus step 1's first `bofn7` runs in both
labs ([`step1/`](step1/)) and the restart test ([`step1/memstop/`](step1/memstop/)).

### The workflow ([`ci/pilot606.yml`](../../../../ci/pilot606.yml), to be copied into `.github/workflows/`)

The Claude app cannot write to `.github/workflows/`, so a person has to copy the file there. The workflow only starts
by hand (`workflow_dispatch`) and runs on plain GitHub-hosted runners, with no secrets beyond `GITHUB_TOKEN`. Nothing
is committed.

**Inputs:**

| Input | Meaning |
|---|---|
| `branch` | The branch whose code runs. |
| `arms` | The arms to run. Empty means the pilot's seven, plus `saasbo7` in the conventional lab. |
| `seeds` | The seeds to run. The default is `0-7`. |
| `only` | Single jobs by name. |
| `resume_run_id` | A previous dispatch, whose stopped runs are carried on and whose finished runs are skipped. |
| `max_parallel` | The most jobs at once. |

1. `plan` lists the jobs.
2. `run` is one matrix job per run, with a 355-minute timeout. Each job:
   - restores its run directory from `resume_run_id` if given;
   - installs Python 3.14.4, torch 2.15.0 (CPU build) and `out/twin6/requirements.txt` (pymoo 0.6.2 is pinned
     there: the first step-1 runs died at their first GA without it);
   - skips itself if a row already exists;
   - runs the script under its address-space cap (`ulimit -v`: 3.5 GB, or 8 GB for `saasbo7`, `gpbo7_cal` and
     `bofn7`, from `jobs606.py spec`), one thread, with `MALLOC_ARENA_MAX=2`, `TWIN_PIN=portable` and
     `PYTHONHASHSEED=0`. The console log is kept in the run directory;
   - uploads the directory as the artifact `pilot606-<job>`, kept for 90 days. A failed run still uploads its logs.
3. `collect` gathers every finished run into `pilot606-collected` (`collected.json`, `status.json`) and lists any
   run waiting on a checkpoint in the run summary. To finish those, dispatch again with `resume_run_id` set.

`list`, `spec`, the job script with a checkpoint and a resume, `status` and `collect` were all run here. The collect
step needs torch to read rows, so that job installs the pinned environment; if a row cannot be read, collect falls
back to the JSON files and records the error.

## 7. The decision rule, written before the pilot runs

> Changed after this section was committed, before any pilot job
> ([`7397c01`](https://github.com/vertical-cloud-lab/byu-vcl/commit/7397c01)): in the conventional lab the repeats go
> out on days 270 and 300, not 300 and 330 (section 4). The text below is as committed.
>
> Also before any pilot job ([`24d63da`](https://github.com/vertical-cloud-lab/byu-vcl/commit/24d63da)), the
> mineral-burden cap was fixed (section 8). The planners' objective and the recommendation now give 0 to an alloy
> above the cap, as the planner's score and the truth always did, so the posterior mean rule can no longer recommend
> or confirm one. R, B and the rule below are unchanged.
>
> **Changed on 2026-12-29, after the pilot's results were seen** (Sterling, PR 606): **the pilot no longer decides
> which methods are benchmarked. It is used to find and fix faults.** Applied as written, the rule would have sent
> `gpbo7_cal` and `bofn7` to the automated lab with the two random arms, and dropped plain `gpbo7` there. In the
> conventional lab it would have sent `gpbo7`, `gpbo7_cal`, `bofn7`, `saasbo7` and the two random arms. That outcome
> is recorded in section 9 and [`results/results606.md`](results/results606.md) and is not used. The methods are set by
> the benchmark plan, which keeps `gpbo7` in both labs. The text below is as committed.

### What is measured

For each pilot run (one lab, arm and seed), in the aluminum campaign:

- **R, the confirmed recommendation.** This is the true utility of the alloy recommended at day 365. The
  recommendation is the new alloy with the largest posterior mean utility under the common models (constraints
  included), after the lab has rebuilt and retested its top candidates on days 300 and 330 (section 4,
  `confirm606.recommend`, field `rec`).
- **B, the best tested alloy.** This is the true utility of the best new alloy tested by day 365.

These are reported next to R and B but are not used to decide:

- the recommendation by the 10th percentile of the same posterior (`rec_q`);
- how often each rule recommends an alloy whose true utility is 0;
- alloys tested, failed designs per alloy tested, and CPU-hours;
- copper. In one year the conventional lab tests 0–3 copper alloys per arm (round 8), which is too few to separate
  arms.

### How arms are compared

Arms are compared by paired differences: the same lab and seed, and the same measure. Both labs are pooled, which gives
16 pairs per comparison (`saasbo7` has 8, conventional lab only). Each difference is reported as a mean with a 90 %
t-interval. "Shown worse" means that the whole 90 % interval lies below 0.

### The rule

1. **Both random arms always go.** `random_uniform` and `random_filtered` go to the full rerun in both labs, whatever
   the pilot shows. Every result is shown against them, and each costs at most about 6 CPU-h per seed for five years.
2. **The leader goes.** The leader is the model-based arm with the highest mean R (ties broken by mean B).
3. **Other model-based arms go unless shown worse.** An arm goes if it is not shown worse than the leader on R or on B,
   pooled over both labs. An arm shown worse than the leader in one lab (8 pairs) is dropped from that lab only.
4. **`gpbo7` always stays in the conventional lab.** It is the reference for rounds 6–8 and costs about 3 CPU-h per
   seed for five years there. In the automated lab it goes only by rules 2 and 3.
5. **Cost cap in the automated lab.** At most three model-based arms go there besides the two random arms, chosen by
   mean R and then by mean B. `saasbo7` is judged against the leader in the conventional lab only, and goes to that lab
   only: round 7 projected about 60 CPU-h per seed for one automated-lab year.
6. **`gpbo7_cal` must earn its place before the pilot.** It is added only if step 3 finds a fix that improves the next
   30 days' log predictive density and coverage over the default fit (section 3). It is then judged like the others.

### Seeds for the full rerun

The full rerun uses the larger of the seed counts that B and R need. Each count is the number of paired seeds giving
80 % power at a two-sided 5 % level against a paired difference of 0.05, using the pilot's pooled paired standard
deviation among the arms that go. The count is capped at 16.

If R would need more than 16 seeds for 0.05, the rerun uses 16 and reports the smallest difference in R it can detect
at 16 seeds.

**The spread seen so far** ([`decision606.md`](decision606.md); round 8 and issue 605, aluminum, true utility):

| Measure, comparison | Pooled paired sd | Seeds for 0.05 | Seeds for 0.10 |
|---|---|---|---|
| B, model-based arm against a model-based or filtered arm (`gpbo7` − filtered, `bofn7` − `gpbo7`) | 0.051 | 11 | 5 |
| B, any arm against uniform random search | 0.141 | 65 | 18 |
| Recommended at day 365, round 8's rule without confirmation | 0.457 | 658 | 166 |
| Recommended, mean of days 270–365, round 8's rule without confirmation | 0.366 | 424 | 108 |

On B, 11 seeds separate model-based arms 0.05 apart. Arms against uniform random search differ by far more than 0.05
(0.13–0.77 so far), so the 65 in that row is not the binding count. A recommendation without confirmation would need
hundreds of seeds, which is why the confirmation step was added (step 4). The pilot measures how much confirmation
reduces that spread.

### The full rerun's cost ([`cost606.md`](cost606.md), from [`cost606.py`](cost606.py))

**One projection for every arm.** Years 2–5 follow issue 605's rule
([`bofn605/cost605.py`](../bofn605/cost605.py)): decisions at year 1's last-60-day pace, each search's CPU growing as
rows^b with b fitted on the run's own searches, every model refit at each 10 % more rows at the larger of the run's
own fit times and round 7's MAP fit benchmark, and the engine's CPU each year as in year 1. Applied to round 8's own
`gpbo7` runs, this rule agrees with round 8's `cost8` within 3–12 % (automated lab, five years without warm starts:
129, 123 and 99 CPU-h a run against 116, 118 and 88). The budget takes the larger of every basis that applies:

- `gpbo7`: round 8's projection with warm-started picks (automated lab: three seeds of a measured year), or the run
  made here (conventional lab).
- `gpbo7_score` and `gpbo7_ei`: at least `gpbo7`'s. They run its search over a cheaper acquisition (one model; qLogEI
  has no baseline), and their own runs here project lower, but those runs had 0.29 of a CPU.
- `gpbo7_cal`: `gpbo7`'s plus the fully Bayesian porosity refits. A NUTS fit is taken as 19 times round 7's MAP fit at
  the same rows, the ratio of round 7's own NUTS fits at 100–327 rows, and grows like it, with the cube of the rows.
  The fully Bayesian runs made here stopped with 16–27 rows in their models, too few to project from: a partial run
  is projected only once every model has 30 rows.
- `saasbo7`: `gpbo7`'s with its decisions ×16 (round 7: its search costs 5–16 times `gpbo7`'s, growing with rows),
  plus NUTS refits of all four models.
- `bofn7`: a full year made here, once there is one; until then the larger of that run and issue 605's runs, which
  searched with the pruning fallback since fixed. The random arms: round 8's or the runs made here.

Every run made here has warm-started picks on (`WARM_GENS = 25`). A run of at most 5 CPU-h is one hosted-runner job;
up to four chained jobs (20 h) can carry a run on through its checkpoints. Longer runs go to ORC as one batch job each.

| Lab | Arm | 3 years, a run (largest seed) | Where | 5 years, a run (largest seed) | Where |
|---|---|---|---|---|---|
| vertical | `gpbo7` | 25.6 (28.3) | ORC | 76.7 (82.2) | ORC |
| vertical | `gpbo7_score` | 25.6 (28.3) | ORC | 76.7 (82.2) | ORC |
| vertical | `gpbo7_ei` | 25.6 (28.3) | ORC | 76.7 (82.2) | ORC |
| vertical | `gpbo7_cal` | 57.5 (60.2) | ORC | 229.8 (235.4) | ORC |
| vertical | `bofn7` | 130.6 (130.6) | ORC | 429.6 (429.6) | ORC |
| vertical | `random_filtered` † | 2.6 (3.1) | hosted, one job | 5.8 (7.0) | hosted, 2 chained jobs |
| vertical | `random_uniform` † | 0.7 (0.7) | hosted, one job | 1.2 (1.2) | hosted, one job |
| conventional | `gpbo7` | 2.1 (2.1) | hosted, one job | 4.9 (4.9) | hosted, one job |
| conventional | `gpbo7_score` | 2.1 (2.1) | hosted, one job | 4.9 (4.9) | hosted, one job |
| conventional | `gpbo7_ei` | 2.6 (2.6) | hosted, one job | 6.0 (6.0) | hosted, 2 chained jobs |
| conventional | `gpbo7_cal` | 2.5 (2.5) | hosted, one job | 5.9 (5.9) | hosted, 2 chained jobs |
| conventional | `bofn7` | 6.3 (6.3) | hosted, 2 chained jobs | 17.6 (17.6) | hosted, 4 chained jobs |
| conventional | `random_filtered` † | 1.2 (1.2) | hosted, one job | 2.1 (2.3) | hosted, one job |
| conventional | `random_uniform` † | 0.8 (0.8) | hosted, one job | 1.4 (1.4) | hosted, one job |
| conventional | `saasbo7` | 25.3 (25.3) | ORC | 65.1 (65.1) | ORC |

If every pilot arm went to the full rerun (CPU-hours, all seeds):

| Years | Seeds | Hosted runners | ORC | Total |
|---|---|---|---|---|
| 3 | 12 | 250 | 3,483 | 3,732 |
| 3 | 16 | 333 | 4,644 | 4,976 |
| 5 | 12 | 596 | 11,454 | 12,051 |
| 5 | 16 | 795 | 15,273 | 16,067 |

Under rule 5 the automated lab takes at most three model-based arms besides the two random ones. With every arm in the conventional lab (all eight, `saasbo7` included), the whole rerun costs (CPU-hours):

| Automated lab's three model-based arms | 3 years, 12 seeds | 3 years, 16 seeds | 5 years, 12 seeds | 5 years, 16 seeds |
|---|---|---|---|---|
| three MAP arms (e.g. `gpbo7`, `gpbo7_score`, `gpbo7_ei`) | 1,475 | 1,966 | 4,138 | 5,517 |
| `gpbo7`, `gpbo7_score`, `bofn7` | 2,735 | 3,646 | 8,372 | 11,163 |
| `gpbo7`, `gpbo7_score`, `gpbo7_cal` | 1,858 | 2,477 | 5,975 | 7,967 |

**The longest single run** is the automated lab's `bofn7`: about 430 CPU-h for five years and 131 for three, one thread, so about 17.9 and 5.5 days of wall time on a dedicated core. 

**The seed count** comes from the pilot, by the rule above: the larger of B's and R's counts, capped at 16. At the
spread seen so far B needs 11. R without confirmation would need hundreds, so the rerun takes 16 unless confirmation
narrows R's spread a great deal. Both 12 and 16 are costed.

## 8. The mineral-burden cap, fixed before the pilot ([`mbs/`](mbs/))

Sterling approved the pilot on PR 606 on one condition: the missing mineral-burden cap had to be fixed first, so that the
pilot would not run with it. The fix is [`24d63da`](https://github.com/vertical-cloud-lab/byu-vcl/commit/24d63da), and
no pilot job had run before it. Section 7's decision rule is as committed. Everything here is simulated.

### What was wrong, and how far it reached

An aluminum alloy's utility is 0 when its mineral-burden score is above 0.174. The score is
MBS_lin = Σ NIR_i (c_i / c_Al) w_i / 100, from USGS import reliance and prices. The 0 holds in the planner's own score
(`policies.al_obs_utility`) and in the truth (`campaign._al_score`: 10 % of Scalmalloy's 1.743). `gpbo7`'s search
never proposes such a design (`MBS_CAP`), but `bo7.Acq`'s objective, which turns the models' samples into utility, left
the cap out. A design above the cap that had been tested, or was in flight, counted at its uncapped utility.

Such designs come from two places. One is the old start: its three reference alloys are under the cap, but its Sobol
draws ignore it (4 of the first 5 in `gpbo7` seed 1 are above it). The other is random search, which draws without
the cap by design. Of 4,332 aluminum designs tested in 39 recorded traces, 767 are above the cap.

Each reading in the request holds:

- **`bofn7`.** `BOFN7.objective` builds a `bo7.Acq` on stand-in models and takes its objective and constraints, so the
  network's qLogNEI and its reprints had the same fault.
- **The recommendation.** `confirm606.posterior_scores` scores alloys with `acq.objective_fn`, as `bo7.recommend` does.
  It is behind every recorded recommendation rule and the choice of repeats. So for every arm, random search included,
  an alloy above the cap could be recommended and confirmed. R is read from this rule.
- **`gpbo7_score`.** It fits one GP to the observed score, which is already 0 above the cap, but the GP smooths over
  that step. The cap now applies to its samples too.
- **Copper has no such rule.** Its truth sets the utility to 0 only for density and cracks, which the objective already
  enforces as constraints. Its one term computed from the composition, nickel, is already taken from the design.

### The fix ([`twin/opt/bo7.py`](../../../../twin/opt/bo7.py), [`twin/confirm606.py`](../../../../twin/confirm606.py))

- **The objective.** `Acq`'s aluminum objective is 0 wherever the design's MBS_lin is above 0.174. It uses the rule and
  formula of the planner's score, computed from the amounts in X (`mbs_row`, with `usgs.mineral_burden`'s
  coefficients). BoTorch evaluates the objective on every row it uses, so this one change covers the baseline (qLogNEI's
  incumbent), the designs in flight, the candidates, `bofn7`'s reprints and the recommendation. It works the same with
  the quantity models, the score model and the fully Bayesian models' extra sample dimension.
- **Below the cap nothing changes.** Rows under the cap keep their value bit for bit, so a decision with no tested or
  in-flight design above the cap is the one made before the fix.
- **A margin for round-off.** The objective allows 1e-12 above 0.174. The search checks its cap in exact arithmetic, so
  a design it accepts on the cap is never set to 0. The tested design closest to the cap is 1.45e-6 from it.
- **The ranking.** `confirm606.rank` leaves alloys above the cap out, so no rule recommends or confirms one. Their tests
  still train the models.
- **The old objective is kept only for comparison.** `Acq.MBS_ZERO = False` restores it, only to reproduce earlier
  runs. `pilot606.py`, `jobs606.py` and `ci/pilot606.yml` did not change.

### Tests ([`twin/tests/test_mbs606.py`](../../../../twin/tests/test_mbs606.py), output in [`tests_mbs606.txt`](tests_mbs606.txt))

- **The objective.** It equals `al_obs_utility` just below, at and just above the cap (1e-6 apart in MBS), on three
  compositions and for ordinary and fully Bayesian sample shapes. The same holds for `gpbo7_score`'s score model and
  for `bofn7`'s objective. Before the fix the objective gave the uncapped utility above the cap.
- **The incumbent.** A tested or in-flight design above the cap, with an uncapped utility of 0.75, is never qLogNEI's
  incumbent. This holds with MAP models, `gpbo7_cal`'s fully Bayesian porosity model and `saasbo7`'s fully Bayesian
  models. Before the fix the same design was the incumbent.
- **The recommendation.** `confirm606` never recommends (by any of the three rules) or confirms an alloy above the cap.
  On the same data, the code before the fix did.
- **Nothing else changes.** With no design above the cap, the acquisition values on 200 candidates are bitwise equal
  with and without the cap, and the search picks the same design, with quantity models and with the score model.
  Copper's objective is unchanged.

The 14 new tests pass. So do the existing suites (`test_round7`, `test_round8`, `test_bofn7`, `test_arms606`,
`test_acqopt591`), after one change to an existing test. Round 8's ablation test drew its designs from a region without
the cap, so after the fix most of them scored the objective's floor and the test failed. It now draws them from
`gpbo7`'s search region, as the planner does. The rerun of `test_mbs606.py` and `test_round8.py` as committed: 29
passed, and 1 skipped: the slow random-search test, which runs only with `TWIN_SLOW=1`. Run on its own with it, it
passed too.

### Campaigns, before and after ([`mbs/mbs606.md`](mbs/mbs606.md))

**How the runs were made.** Each run is `pilot606.py` with its own settings, run as the workflow runs it: the job's
address-space cap, one thread and `MALLOC_ARENA_MAX=2`. *Before* is the code just before the fix
([`b1696df`](https://github.com/vertical-cloud-lab/byu-vcl/commit/b1696df)) and *after* is the fix
([`24d63da`](https://github.com/vertical-cloud-lab/byu-vcl/commit/24d63da)); all of them are in
[`mbs/runs/`](mbs/runs/).

**The recorder.** [`mbs/mbs_hook606.py`](mbs/mbs_hook606.py), installed by [`mbs/run_mbs606.py`](mbs/run_mbs606.py),
reads the samples qLogNEI drew at each aluminum model decision for the designs it was given, and records the incumbent
in each sample. It draws no random number and changes nothing. The pre-fix `bofn7` run with it made the same 61
decisions as the measurement run made without it ([`mbs/compare606.json`](mbs/compare606.json)). That run covered days
112.5–228.5; this session's 30-minute limit on background commands then stopped it, so its record ends there. That
run's recommendations before the fix are the measurement run's, for the whole year.

| Run (conventional lab) | Code | Model decisions | With a design above the cap given | Incumbent above the cap: most frequent / in any sample | Dates a rule named an alloy above the cap (posterior mean, 10th percentile, tested twice) | Repeats of an alloy above the cap | R at day 365 (alloy) | B |
|---|---|---|---|---|---|---|---|---|
| `gpbo7` seed 1 | before | 109 | 109 | 34 / 107 | 8, 5, 0 of 9 | 1 of 6 | 0.000 (60) | 0.784 |
|  | after | 101 | 101 | 0 / 0 | 0, 0, 0 of 9 | 0 of 6 | 0.698 (196) | 0.764 |
| `bofn7` seed 0 | before | 61 (to day 228.5) | 4 | 0 / 0 | 0, 0, 0 of 9 | 0 of 6 | 0.747 (166) | 0.761 |
|  | after | 115 | 4 | 0 / 0 | 0, 0, 0 of 9 | 0 of 6 | 0.747 (166) | 0.761 |
| `random_filtered` † seed 0 | before | – (no model) | – | – | 4, 4, 0 of 9 | 1 of 6 | 0.608 (120) | 0.715 |
|  | after | – (no model) | – | – | 0, 0, 0 of 9 | 0 of 6 | 0.677 (250) | 0.677 |

For `bofn7`, "given" counts decisions at which a design above the cap stayed in its baseline after pruning; for the
others, decisions at which one was tested or in flight. R and B are true utilities. `bofn7`'s recommendations before the
fix are the measurement run's, whose decisions its recorded run matches.

- **`gpbo7` seed 1, the request's phantom.** Before the fix, a tested design above the cap was the most frequent
  incumbent at 34 decisions: 32 on days 144.5–273.5 and 2 on days 318.5–319.5. At those decisions it was the incumbent
  in 45 % of the samples and raised the expected incumbent by 0.06 on average (up to 0.52). The recommendation fared
  worse. From day 150 on, the posterior mean rule named alloy 60 on every date. Alloy 60 is above the cap, so its true
  utility is 0. It was repeated on day 270, and R was 0. After the fix there was no such incumbent or recommendation,
  and R was 0.698. B went from 0.784 to 0.764. With one seed, and decisions that differ from the first one on, that
  difference says nothing about the fix.
- **`bofn7` seed 0.** `bofn7` prunes its baseline harder, and before the fix a design above the cap stayed in it at 4
  of the 61 recorded decisions (days 112.5–130.5). In some samples that design's objective reached 0.43, but in no
  sample was it the best design meeting every constraint. The fixed run's picks differ from the pre-fix run's at only
  2 of its 115 decisions: day 123.5, the first decision at which that design had a positive objective, and day 128.5,
  the second. Every other decision is the same, and so are the year's repeats, recommendations, R (0.747, alloy 166)
  and B (0.761). Neither run's recommendation ever named an alloy above the cap.
- **`random_filtered` seed 0.** Random search has no incumbent, but it is scored by the same recommendation rule.
  Before the fix, the posterior mean and 10th percentile rules named alloy 99 on days 210–300. Alloy 99 is above the
  cap (MBS 0.45), so its true utility is 0. It was repeated on day 270. The rules moved to alloy 120 (0.608) only on
  day 330, once 120's repeat had come back, and even then 120 led 99 by 0.0002 in posterior mean. Alloy 99's own
  repeat later came out dense and crack-free, and scored 0 by the cap. After the fix no rule named an alloy above the
  cap. Both runs made the same builds and tests until day 297.5, where the repeats first differ. From there the two
  years part, and B went from 0.715 to 0.677 while R went from 0.608 to 0.677.
- **Decisions with no design above the cap in play are unchanged.** In these runs a design above the cap was given to
  the acquisition from the first model decision on, since the old start's Sobol draws ignore the cap. So the
  campaigns cannot show this by themselves; the bit-for-bit test above does. `bofn7` comes closest. Its decisions on
  days 112.5–122.5 match the pre-fix run's exactly. On those days the one design above the cap in its baseline had an
  objective of 0 even before the fix. The first decision at which that design had a positive objective is the first
  that differs. The short runs differ from the earlier measurement runs from their first model decision, at which a
  design above the cap was already in play, so they add nothing to this check
  ([`mbs/compare606.json`](mbs/compare606.json)).

**Every other arm, past its first model decision.** These are the fixed code's runs, to day 150 in the automated lab
and day 125 in the conventional lab:

| Run (fixed code) | Day reached | First model decision | Model decisions | With a design above the cap given | Incumbent above the cap (any sample) | Dates a rule named an alloy above the cap | Errors |
|---|---|---|---|---|---|---|---|
| automated, `bofn7` | 150 (done) | 140.5 | 7 | 7 | 0 | 0 of 0 | 0 |
| automated, `gpbo7` | 150 (done) | 140.4 | 5 | 5 | 0 | 0 of 0 | 0 |
| automated, `gpbo7_score` | 150 (done) | 140.4 | 4 | 4 | 0 | 0 of 0 | 0 |
| automated, `gpbo7_ei` | 150 (done) | 140.4 | 4 | 4 | – (best observed) | 0 of 0 | 0 |
| automated, `gpbo7_cal` | 150 (done) | 140.4 | 4 | 4 | 0 | 0 of 0 | 0 |
| automated, `random_filtered` † | 150 (done) | – (no model) | – | – | – | 0 of 2 | 0 |
| automated, `random_uniform` † | 150 (done) | – (no model) | – | – | – | 0 of 2 | 0 |
| conventional, `gpbo7_score` | 125 (done) | 109.5 | 6 | 5 | 0 | 0 of 1 | 0 |
| conventional, `gpbo7_ei` | 125 (done) | 109.5 | 7 | 5 | – (best observed) | 0 of 1 | 0 |
| conventional, `gpbo7_cal` | 125 (done) | 109.5 | 5 | 4 | 0 | 0 of 1 | 0 |
| conventional, `saasbo7` | 125 (done) | 109.5 | 7 | 6 | 0 | 0 of 1 | 0 |
| conventional, `random_uniform` † | 125 (done) | – (no model) | – | – | – | 0 of 0 | 0 |

Every run finished without an error, in the run or in the record. Every model-based run had a design above the cap in
play from its first model decision, and none had one as the incumbent in any sample. `gpbo7_ei`'s incumbent is the best
observed utility, which was already 0 above the cap. No rule named an alloy above the cap. In the automated lab the
model-based arms had tested no new alloy by day 150, so their rules named nothing yet.

### The recorded recommendations, scored again ([`mbs/rescore606.md`](mbs/rescore606.md))

**The records.** The pilot-preparation runs recorded recommendations on 77 dates, in 18 runs counting step 1's
diagnostic runs. On 14 of those dates a recorded rule named an alloy above the cap, and 3 of the 46 confirmations sent
were repeats of one.

**The fixed rule on the same data.** For the finished runs, each date's view was rebuilt from the trace and both rules
were applied to it ([`mbs/rescore606.py`](mbs/rescore606.py) `exact`). The rebuild reproduces the recorded ranking: the
same first choice on all 60 dates and the same top five on 57. Every change replaces an alloy above the cap, whose true
utility is 0:

| Run (conventional lab, seed 0) | Days | Rules | Recorded: alloy (MBS) | Fixed rule: alloy (true utility) |
|---|---|---|---|---|
| `random_filtered` † | 210 | posterior mean, 10th percentile | 99 (0.45) | 22 (0) |
| | 240–300 | posterior mean, 10th percentile | 99 | 120 (0.607) |
| | 365 | all three | 99 | 120 (0.608) |
| `random_uniform` † | 150–240 | posterior mean, 10th percentile | 32 (1.50) | 35 (0) |
| | 330, 365 | tested twice (not recorded then) | 32 | 144 (0) |
| step 1's first `bofn7` run | 180–240 | posterior mean, 10th percentile | 85 (0.83) | none: no alloy under the cap tested yet |

All other recorded recommendations stand. At day 365 `random_filtered`'s R goes from 0 to 0.608; its best tested alloy
is 0.609. Section 4's count of runs recommending a true-0 alloy at day 365 goes from 3 of 5 to 2 of 5. This applies the
rule to the recorded histories. With the fix in place from the start, the confirmations, and so the later histories,
would have differed.

### Ready to dispatch

**Yes, from [`c061f9c`](https://github.com/vertical-cloud-lab/byu-vcl/commit/c061f9c)**, in full
`c061f9cc937933bc55a50b1be9b6926f178f46ea`. The commit after it only writes this SHA into the README. The engine and the
job script are as of the fix ([`24d63da`](https://github.com/vertical-cloud-lab/byu-vcl/commit/24d63da)). Every later
commit adds only tests, check scripts, records and this README; `git diff 24d63da c061f9c` touches nothing under `twin/`
but `twin/tests/`, and nothing in `pilot606.py`, `jobs606.py` or `ci/`.

- **The fix is at the source and tested.** The objective gives what the planner's score gives, and a design above the
  cap can no longer be the incumbent, a repeat or the recommendation.
- **It ran through the pilot's own job script.** That covered three full years and every other arm past its first model
  decision, in both labs. No run failed. After the fix, no design above the cap was the incumbent in any sample, and no
  rule recommended or repeated one.
- **It costs nothing measurable.** `gpbo7` seed 1 took 1,341 CPU-s and 1.51 GB of address space at most, against 1,321
  CPU-s and 1.52 GB before. `bofn7` seed 0 took 3,029 CPU-s and 1.52 GB, against 3,292 CPU-s and 1.54 GB for its
  measurement run before the fix.
- **The workflow did not change.** The copy of `ci/pilot606.yml` going to `main` is the one to use.

**What would make me hold it:**

- the workflow on `main` differing from `ci/pilot606.yml` at `c061f9c`;
- a dispatch by branch name. A push between a run and its resume would then change the code under it.

**One reading to settle before the results come in, not a reason to hold.** With the fix, a run whose tested new alloys
are all above the cap recommends nothing: `rec` is None, as on three of step 1's early dates. Section 7 does not say
what R is then. Reading it as 0, which is the true utility such a run's recommendation had before the fix, keeps the
rule as committed. At day 365 it is unlikely to arise. Every finished run here had tested an alloy under the cap by day
150, except step 1's first `bofn7` run, made before its start-up fault was fixed (section 1), which had by day 270.

## 9. The pilot's results ([`results/results606.md`](results/results606.md))

The pilot ran from `c061f9c` in `pilot606.yml`'s runs 51904188544 to 52504447820. **119 of its 120 runs finished
there.** The last, `vertical_gpbo7_cal_s6`, stuck at day 359, was finished on 2026-12-31 by stage 0: carried on from
its day-358 save with the speed cut, its decisions matched the pilot's logged ones
([`stage0/finish/`](stage0/finish/)). The pilot's tables now cover all 120 runs, and one close call changed:
`gpbo7_ei` is no longer shown worse on B pooled, so the selection rule now keeps it in the conventional lab
([`results/results606.md`](results/results606.md), top). The numbers quoted in this section are from the 119 runs.
Everything here is simulated.

**What was committed.** [`results/runs/`](results/runs/) holds each finished run's row, recommendations, status,
logs and the trace's tested designs: 19 MB, fetched by [`results/fetch606.py`](results/fetch606.py). The full traces
and the planners' decision logs (1.7 GB) stay in the artifacts. Those expire 2027-03-26 to 2027-03-29
([`results/artifacts606.json`](results/artifacts606.json)).

**What it shows.** Numbers come from [`results/analyze606.py`](results/analyze606.py) and agree with Sterling's to three
decimals.

- **B, the best tested alloy, is 0.72–0.85 for every model-based arm except `gpbo7_score`.** Filtered random search
  reaches 0.79 in the automated lab and 0.66 in the conventional one; uniform random search reaches 0.62 and 0.17.
- **R, the recommendation, fails often.** 36 of the 119 day-365 recommendations have a true utility of 0. The other
  83 average 0.73.
  - Mean R is mostly an arm's failure rate, and its paired sd is 0.40. At that spread, 16 seeds detect a difference of
    only 0.30.
  - B's paired sd is 0.083, so 16 seeds detect 0.062.
- **Section 7's rule, applied as written,** names `gpbo7_cal` the leader and keeps `bofn7`, plus `saasbo7` in the
  conventional lab.
  - It drops `gpbo7_score` and `gpbo7_ei` on B (`gpbo7_ei` by 0.0003).
  - It drops plain `gpbo7` from the automated lab on R alone. On B, `gpbo7` is level with the leader.
- **The rule is no longer used to choose methods** (section 7's dated note, 2026-12-29, made after seeing the pilot).
  The pilot is used to find and fix faults, and the benchmark plan sets the methods.
- **Cost.** The pilot used 509 CPU-h, 479 of them in the automated lab. A year of the automated lab's `gpbo7_cal`
  averaged 33.5 CPU-h, against a pre-pilot budget of 3.4. Its `bofn7` averaged 23.9, against 6.3.

## 10. How the pilot handles noise, tested on its data ([`results/noise/noise606.md`](results/noise/noise606.md))

Sterling's five findings were checked, the causes of failed recommendations separated, and every final and monthly
recommendation replayed under four ways of handling noise, alone and together. The rule was chosen on seeds 0–3 and
checked on seeds 4–7. The truth is read only to score. Everything is simulated.

- **All five findings hold**, with his counts.
- **Most final recommendations that fail were read as passing.** One polished section misses sparse cracks, so one
  reading passes about a third of the cubes that truly fail on cracks. 19 of the 22 final failures (`random_uniform`
  aside) had a build the lab read as passing. Model error at a new setting is mostly an early-year problem.
- **The rule chosen is V1 + V2 + V3**: observation noise in the score, the nine cubes' mean in the crack model, and
  the crack model's noise from each build's nine readings.
  - On the check seeds its effect on R is +0.024 [−0.035, +0.083]: a gain in R is not shown.
  - Run the other way round (exploratory), the rule picks V2 + V3, which gains +0.129 [+0.069, +0.188] on seeds 0–3.
    Both directions choose the nine-cube crack model, but its gain is shown only on seeds 0–3 (on seeds 4–7, +0.032
    [−0.024, +0.087]).
  - Its stated probabilities mean what they say: Brier score 0.217 → 0.137 on the check seeds.
  - Final recommendations that truly score 0 fall from 36 to 19 of 119 runs.
  - In the automated lab, R's paired sd between arms falls from 0.404 to 0.049.
- **It changes the picture of `gpbo7`.** Under the recorded rule it had the lowest R of the model-based arms, and
  section 7's rule, applied in section 9, dropped it from the automated lab. Under V1 + V2 + V3 it has the highest.
  Its recommendations were at fault, not its search.
- **V4, two passing builds before an alloy can be recommended, lowers R** (it often has nothing to recommend) and is
  dropped as a gate.
- **A replay changes only the recommendation.** The fixes in the planners' own models and acquisitions need new
  campaigns; the report lists which.

## 11. The full benchmark, a plan for approval ([`plan/plan606.md`](plan/plan606.md))

**A plan, not a launch: nothing has been dispatched.** Each stage needs Sterling's approval.

- **Methods:** both random searches, the CALPHAD funnel (its copper proxy fixed first, since it reads the truth), a
  researcher-led campaign, `gpbo7` (always kept) and its calibrated, score-only and EI ablations, SAASBO, BOFN with
  and without powder reuse, and pKGFN: the authors' `partial_kgfn`, and the twin's own as a labeled stand-in.
- **Design:** the four-way lab × planner comparison, with decision time charged on both sides; two levels (the MS&T
  problem and the twin), with the screen right, half right and wrong.
- **Measures:** B at day 365 is primary, with seven named comparisons, Holm-adjusted at a 10 % family-wise level. R
  under section 10's rule is the key secondary. The rest is exploratory.
- **Seeds:** 16 in the automated lab (B's paired sd 0.029: 0.026 detectable after the correction) and 32 in the
  conventional lab's year 1 (0.155: 0.095 detectable), from [`plan/seeds606.py`](plan/seeds606.py).
- **Cost, from the pilot's measured CPU:**
  - In the automated lab a decision's CPU grows about as the square of the data.
  - A year of `gpbo7_cal` is 33 CPU-h a run, three years about 6,300 and five about 39,000.
  - Recommended: about 18,700 CPU-h, nearly all ORC. Cheaper: about 3,300.
  - The slow planners past the automated lab's year 1 are priced but not planned until a cost cut that keeps their
    picks is verified.
- **Figures:** mock-ups from the pilot, labeled as such: the best alloy against spend for every arm, and the four-way
  comparison.
- **The model checks, tried on the pilot's saved data** ([`plan/checks/checks606.md`](plan/checks/checks606.md)).
  Against the lab's readings every model is calibrated by day 365. Against the truth, the crack model is not: only 51 %
  of true crack densities fall inside its 90 % interval for an unseen alloy in the automated lab at day 365, because
  the readings miss sparse cracks. Part 2's crack model brings that to 83 %.

## 12. Stage 0 and the MS&T level, 2026-12-31 ([`plan/plan606.md`](plan/plan606.md) section 9)

Sterling approved on 2026-12-30 two changes to the plan, stage 0, and the MS&T level without the authors' pKGFN: about
285 CPU-h on GitHub-hosted runners (about 200 for stage 0, about 85 for the MS&T level). Nothing else. Both changes are
marked in the plan as made after seeing the pilot. Everything is simulated.

- **Change 1, noise inside the planners** (plan section 2, *Noise inside the planners*;
  [`twin/opt/noisefix606.py`](../../../../twin/opt/noisefix606.py)). Every model-based planner now chooses what to
  build with part 2's crack model (each build's nine-cube mean, with its own known noise and a learned extra) and
  judges feasibility for a new build's scatter. The pilot's version is the labeled ablation `noise=pilot` (`_pn`).
  Each cube's own print settings are saved in the trace. On the pilot's saved data, 30 days ahead and against the
  truth, the new crack model is better calibrated in both labs ([`stage0/models/models_s0.md`](stage0/models/models_s0.md)):
  in the automated lab its Brier score is 0.157 against the pilot's 0.213, though most of the gain in its intervals'
  coverage comes from allowing for a new build's scatter alone.
- **Change 2, days and dollars to a fixed target** (plan sections 6 and 7; [`plan/reach/`](plan/reach/)). T90, 90 % of
  each seed's oracle, scored on the truth, misses counted. The seeds were re-estimated: 32 automated seeds for the
  main comparisons' four methods.
- **Stage 0** ([`stage0/`](stage0/)): part 2's rule in every arm and its replay test; the new arms; the copper proxy
  no longer the truth's exact coefficients (but still centered on them: review 2) and a test that fails if a planner
  holds the truth or calls it while deciding; the screen switch; the pin before numpy; checkpoints and saves inside a
  day; the slow planners' cost cut (`fast=1`: the same picks in all 31 decisions checked, about 27 times less CPU a
  decision on the pilot's stuck day against an estimate of the uncut one); the pilot's stuck run carried on; two
  independent reviews, whose faults were fixed or are stated ([`stage0/review/`](stage0/review/)). The rest is
  [`ci/stage0_606.yml`](../../../../ci/stage0_606.yml): 178 runs, about 146 CPU-h.
- **The MS&T level** ([`msnt/msnt606.md`](msnt/msnt606.md)): the talk's benchmark with every method, 20 seeds,
  κ = 0, 0.5 and 1. 283 of its 600 runs ran here, among them all 20 seeds of BOFN with reuse at κ = 1. Against
  standard BO (Ax) on the same seeds it reaches 90 % of the optimum for $26.2k less (p = 0.007), as in PR 656's runs of
  the same code and seeds; at $100k the means match the talk's figure (90 against 83 %), but the paired gap,
  7.0 points (-2.1 to 16.1; 16 of 20 seeds better), is not clear of zero. The rest is
  [`ci/msnt606.yml`](../../../../ci/msnt606.yml): 29 jobs, 317 runs, about 48 CPU-h. Each run now starts in its own
  process (SAASBO's memory grew from run to run in one process).
- **New prices** (plan section 9, *Totals*): stage 2 about 4,076 CPU-h; recommended about 19,100; cheaper about 3,800.
