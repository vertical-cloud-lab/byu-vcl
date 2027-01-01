# PR 606, five years: one campaign to day 1,826 (2027-01-01; simulated)

**Status: Sterling's answer applied and the code locked again at the campaign's new commit, `66f60eb` (section 8).
There is no MAP cut: every run has `fast_map=0`. Standard BO and SAASBO both run in full, with the same seeds and horizon. SAASBO's ORC cap
is 256 GB, approx1 tests `saasbo7` on its own 32 pairs, and `prune606` is compared with BoTorch's pruning at 2,500 and 4,500
rows before ORC's fully Bayesian runs start. Ready to start on hosted runners with the first set (section 8); ORC
package written, not run** (2027-01-01, 20:20 UTC). Sterling, 2027-01-01 (his prompt, trimmed, relayed on the PR by
Claude Code): "You can request as much RAM as needed to do SAASBO. [...] You should be doing both standard BO and
SAASBO." Memory: [`mem/mem_y5.md`](mem/mem_y5.md).
Sterling, 2027-01-01: "Go beyond a year (ideally closer to 3-5) and don't restrict budget." This folder reworks the benchmark around that. Nothing here has
been dispatched, and no ORC job has run. Everything is simulated: a digital twin of two alloy-discovery labs, not a
real lab. Measured numbers are marked as measured. Everything else is projected.

**A correction.** The first version of this file (commit `a85668f`) called the rework ready and marked parts 2, 4 and
5 done. It was written while the session's checks were still running, and that session lost its runner at 02:32 UTC
before they finished: `orc/` and `checks/` were never committed, two of section 1's horizon checks had only been
queued, the full-year checks of the speed cuts had not reported, and the independent review had not reported. The
table below says what each part is now. A part is called done only once its files are committed.

| Part | Where | State now |
|---|---|---|
| 1. One campaign to day 1,826 | [`../stage2/`](../stage2/) (job list, workflow, ledger), this file section 1 | job list and workflow committed; each run pinned to its options and commit; horizon check 1 of 4 committed (automated `gpbo7` s0, identical); the other 3 are jobs of [`../../../../../ci/checks606.yml`](../../../../../ci/checks606.yml), not yet run |
| 2. Five years in the automated lab: profiles, speed cuts, the approximation | [`prof/`](prof/), [`checks/`](checks/), [`approx/`](approx/), [`cost/`](cost/), `twin/opt/fast606.py`, `prune606.py`, `fitcap606.py` | code and unit tests committed (prune606, `fit_max`, uncapped network nodes; the MAP cut is written but off in every run since 2027-01-01, `fast_map=0`); profiles committed at 500 and 1,500 rows, **not yet at 2,500 and 4,500** (checks606 `prof2500`, `prof4500`); the full-year checks of the cuts: `cut_gpbo7_score` run here at the campaign's code and passed (260 of 260 aluminum decisions identical); `cut_gpbo7` run here and **failed its rule** (identical decisions): 179 of 256 identical, then the arms part inside one decision's search, with inputs and fits bit-identical (section 3). Sterling chose BoTorch's own path for the MAP planners, so no rule is relaxed (section 10 item 9); `cut_gpbo7_cal` **not yet run** (checks606); `approx1` (the approximation's check) designed and revised after the review (32 pairs a planner, `fit_max=100`, one-sided; `saasbo7` added 2027-01-01), not run; costs projected with the lab's own protocol fits, measured only in year 1 and in single fits |
| 3. What to measure over five years | [`analysis/analysis_y5.md`](analysis/analysis_y5.md) | committed; the oracles for seeds 8 to 31 computed and committed (`../oracle/oracle606.md`: no run beats its seed's oracle) |
| 4. The screen right and wrong; the authors' pKGFN | section 7; [`orc/`](orc/) | the screen cases are in the job list (committed); the authors' pKGFN for ORC: their code copied (`msnt/SOURCES.md`) and its 60 runs packaged (`orc/pkgfn_msnt.sbatch`), **not run** |
| 5. Ready to start: hosted runs, ORC package | [`../stage2/README.md`](../stage2/README.md), [`orc/README.md`](orc/README.md) | hosted workflow and dispatch inputs committed; ORC package committed (scripts, timing test, threads rule, sizing; `submit` tested against a fake Slurm), **not run**; independent review done, 10 findings, each fixed or listed, then a second review of the fixes, 7 findings, each fixed or listed (section 9); the campaign's commit was `b4b113d`, then `2ef5ee4` (the memory fix), and is now `66f60eb` (Sterling's answer: no MAP cut, SAASBO's memory, approx1 on SAASBO, full-size pruning check; section 8) |

## 1. One campaign, with readouts from the same runs

- **Every method in both labs runs from day 0 to day 1,826**, in one chain of decisions per run. The readouts at days
  365, 730, 1,096 and 1,826 (years 1, 2, 3 and 5) all come from the same runs. This replaces stages 2, 3 and 4. No
  one-year run is started. Seeds 0 and 1 of every method also keep full checkpoints at days 120, 240, 365, 730 and
  1,096, for looking back.
- **The job list** (`../stage2/jobs_s2.py`, full version): 1,282 runs. Every method in both labs, 32 seeds (the 12
  methods of the twin, 768 runs); the screen right and wrong for four methods, 16 seeds (256); the approximation's
  check over year 1 (256: 32 pairs for each of four planners, section 4); and the self-test (2).
  1,012 go on GitHub-hosted runners. The automated lab's model-based runs
  from seed 2 on (268, with 28 screened `gpbo7` runs) go to ORC.
- **Standard BO, SAASBO, BOFN and both random searches** run in both labs all the way, as asked.
- **A run's code never changes partway through.** The whole campaign runs one commit, the one the first dispatch
  planned (the ledger keeps it), and both methods of every comparison run it. The conventional lab doesn't wait for
  anything: its runs need none of the automated lab's speed cuts to reach day 1,826 on hosted runners.

### Nothing before day 365 depends on the horizon

The twin draws ten years of market and breakdowns for every run, whatever its horizon (`round6c.DRAW_DAYS = 3652`),
and every campaign is made with the same ten-year planning horizon (87,648 hours). The planners don't read the run's
length. So a run to day 1,826 and a run to day 365 should be identical up to day 365. Checked by running the same
seed with both horizons and comparing the whole saved state (`horizon/horizon_y5.py`):

| Run | Compared at | Result |
|---|---|---|
| automated `gpbo7`, seed 0 | hour 3,600 (day 150): every test, lot, decision and random state | identical |
| conventional `gpbo7`, seed 1 | hour 8,700 (day 362) | not run yet (checks606 `horizon_conv_gpbo7_s1`) |
| automated `bofn7`, seed 0 | hour 3,600 | not run yet (checks606 `horizon_auto_bofn7_s0`) |
| automated `tiered`, seed 2 | hour 3,600 | not run yet (checks606 `horizon_auto_tiered_s2`); the same check at hour 480 (day 20) ran on this session's runner as checks606's self-test: identical ([`checks/local/selftest/`](checks/local/selftest/)) |

Two things do depend on the horizon, by design: a run stops at its horizon, and a readout's caps for misses are set
per readout ([`analysis/analysis_y5.md`](analysis/analysis_y5.md) section 4). Neither touches a run before day 365.

## 2. Where the time goes

Profiled on saved states of stage 0's automated `gpbo7_cal` seed 0 at day 365 (about 460 rows), extended with
made-up rows drawn near the real ones to 1,500, 2,500 and 4,500 rows (`prof/prof5y.py`; results in
[`prof/results/`](prof/results/)). CPU seconds on this session's loaded 4-core machine, which runs about 1.5 to 1.9
times slower than a hosted core.

| Piece of a decision | 500 rows | 1,500 rows | 4,500 rows | How it grows |
|---|---|---|---|---|
| Pruning the baseline, MAP models (2 a pick, 3 picks a decision) | 1.3-1.6 s each | 13-17 s each | not run yet (checks606 `prof4500`) | about n² to n³ |
| One candidate's acquisition value, BoTorch's path (in chunks of 8) | 0.088 s | 0.52-0.66 s | not run yet | about n² |
| The same on the speed cut's path, MAP models (`fast606`) | 0.00068 s | | not run yet | about n² |
| The same, the calibrated porosity model's 16 draws (`fast606`) | 0.0049 s | | | about n² |
| MAP refit of the four models (at 10 % more rows) | 95 s | | not run yet | about n³ |
| NUTS refit of the calibrated porosity model (at 5 % more rows) | 234 s | 3,606 s | (not run) | about n^2.5 |

A decision scores about 6,000 candidates (stage 0: 5,977 to 6,161; `bofn7` 10,061), so:

- **`gpbo7`, `gpbo7_ei`, `gpbo7_score`** (MAP models): on BoTorch's path the candidates were most of the time. With
  the speed cut they are a small part, and the pruning and the refits grow to dominate past about 1,500 rows.
- **`gpbo7_cal`** (NUTS for porosity): the NUTS refits dominate past about 1,000 rows. At 1,500 rows one refit is an
  hour of CPU, and refits come every 5 % of new rows.
- **`saasbo7`** (four NUTS models): the same, four times over.
- **`bofn7`, `bofn7_noreuse`, `pkgfn3_ga`** (networks): the candidates. Each node's posterior is already computed in
  exact explicit algebra with its inverse cached once a fit (`bofn7._GPPart`, since stage 0). But the network's samples
  reach each node at different inputs, so every sample needs its own products against that node's n x n inverse:
  samples x points x n² a node a candidate. No caching removes that. It is dense matrix products, which is what more
  threads and a GPU speed up.
- **`random_filtered`**: two MAP models and 256 candidates; small until about 2,000 rows, then its refits.
- **`random_uniform`, `tiered`, `expert`** fit no models: about 2 CPU seconds a simulated day.

An exact GP's Cholesky factor at 4,500 rows takes about a second. The cost is in what is done with it many times a
decision, which is what the two speed cuts below go after.

## 3. Faster without changing the method

Two exact speed cuts, each on by default in every run that can use it, and each checked against the path it replaces.

- **The candidate cut on MAP models** (`twin/opt/fast606.py`, `MAP_LISTS`). **Off in every run since 2027-01-01**
  (`fast_map=0` in the job list, hosted and ORC; Sterling's answer: standard BO in full, no shortcuts). Described here
  for the record. Stage 0's cut computed qLogNEI's value
  from cached posterior pieces for lists with a fully Bayesian model. It now does the same for lists of MAP models
  (`gpbo7` and its variants; `random_filtered` builds no acquisition, so it isn't served): the baseline's joint
  posterior and its Cholesky factor are
  computed once a pick, and each candidate adds only its own rows. At 500 rows: 0.00068 s a candidate against 0.0532
  s on BoTorch's path (79 times less); largest relative difference in the log acquisition value 1.6e-12; the same
  ranking of 64 candidates. It checks 2 candidates against BoTorch's path at every decision and falls back to it for
  good if they ever differ.
- **Leaner pruning for fully Bayesian models** (`twin/opt/prune606.py`). BoTorch's `prune_inferior_points` draws a
  joint sample of every model's posterior over the baseline. For lists with a fully Bayesian model it now draws the
  same samples block by block, keyed the same way. At 500 rows it keeps the same points in 2.1 times less CPU
  (`gpbo7_cal`). It also checks itself against BoTorch's on each run's first two prunings. It has matched BoTorch's
  pruning wherever that fitted in memory, up to about 1,400 rows, and at 700 rows of the `saasbo7_day0` save
  (2027-01-01, 670 and 620 points, [`mem/runs/saas700_prunecmp/`](mem/runs/saas700_prunecmp/)). **At full size:** ORC's
  timing test compares the two at 2,500 and 4,500 rows for `gpbo7_cal` and `saasbo7` (`prunecmp`, 300 GB, every
  pruning of one pick checked). If any pruning keeps other points, every fully Bayesian run on ORC uses BoTorch's
  pruning (`prune=0`). `orc606.py decide` writes that verdict, and `submit` holds those runs until there is one.
- **Checked over a full year** on paired runs (same seed, each cut on and off, `stage0/cut/cut_s0.py`; results in
  [`checks/`](checks/)):

| Pair | Decisions compared | Identical | Planner CPU, cut against none |
|---|---|---|---|
| automated `gpbo7`, seed 0, `fast_map=1` against `0`, to day 365 | aluminum 256 and 264 | **179, then they part.** At decision 179 (day 311) both arms' inputs and all four models' hyperparameters are bit-identical and the batch's first pick is the same; the genetic search's path then parts and the batch's other two picks differ. Until then the same designs' acquisition values agree to about 1e-11 | aluminum planner 658 s against 3,128 s (4.8 times less) ([`checks/local/cut_gpbo7/`](checks/local/cut_gpbo7/), `analysis.txt`; this session's runner, code of `b4b113d`) |
| automated `gpbo7_score`, seed 0, `fast_map=1` against `0`, to day 365 (the one-model list, finding 5) | aluminum 260, copper 9 | **all**, and the runs' rows (best new alloy, new alloys, spend, demonstrated, spend curve) | aluminum planner 322 s against 1,220 s (3.8 times less); whole run 832 s against 1,709 s ([`checks/local/cut_gpbo7_score/`](checks/local/cut_gpbo7_score/), this session's runner, code of `b4b113d`) |
| automated `gpbo7_cal`, seed 0, `prune=1` against `0`, to day 240 | aluminum 74 | **all** (checks606 on a hosted EPYC 7763, run 53095172090, `b4b113d`) | |
| the same three on hosted runners (EPYC 7763, run 53095172090, `b4b113d`) | `gpbo7` aluminum 217, copper 43; `gpbo7_score` aluminum 228, copper 8 | **all**: `cut_gpbo7` passed there | |

- **What "exact" means, after `cut_gpbo7`.** Each cut gives the values of the path it replaces to about 1e-11, from
  the same fits: exact to floating point, not bit for bit. Over a year, `gpbo7_score`'s 260 decisions came out
  identical, while `gpbo7`'s parted at its 180th, where a near-tie in the genetic search went the other way (the
  batch's second pick: -13.197296 against -13.197205). After that the two runs are two realizations of the same
  method. The campaign already accepts differences at this level: it runs with `pin=off`, so runs are not promised
  bit-identical across CPU models, and stage 0 adopted its own cut for the fully Bayesian planners as "exact in
  algebra, different in round-off" (`pilot606.py`; 15 picks the same at one day). But the check's rule, fixed before it ran, is identical decisions, and by that rule
  `cut_gpbo7` failed. Keeping the cut would have meant revising the rule after seeing the result. **Sterling chose
  BoTorch's own path for the MAP planners instead** (2027-01-01): every run has `fast_map=0`, so the rule stands as
  written and nothing is relaxed. `fast=1` stays on, because it keeps stage 0's cut for the fully Bayesian planners
  (`gpbo7_cal`, `saasbo7`), whose checks passed. Their lists hold a fully Bayesian model, so the cut serves them
  whatever `fast_map` says.
- **BoTorch's own path also parts between CPU models** (from the PR, 2027-01-01, written by Claude Code for
  Sterling). With `fast_map=0` and seed 0, `gpbo7_score` made 228 aluminum decisions by day 365 on an EPYC 7763
  (hosted, `b4b113d`) and 260 on an EPYC 9V45 (an earlier Claude session's runner, the same twin code); `gpbo7` made 217
  and 264. On each machine `gpbo7_score` was identical with and without the cut, and `gpbo7` was identical on the EPYC
  7763. So the same path, with no cut, gives two runs that part on two CPU models, as `cut_gpbo7`'s two arms parted
  on one. The rule is left as it is. The MAP planners now run BoTorch's path (section 10 item 9).
- **What BoTorch's path costs the MAP planners** (2027-01-01, [`cost/costs_y5.md`](cost/costs_y5.md)). In the
  campaign's own pair (`cut_gpbo7`: automated `gpbo7` seed 0 to day 365), BoTorch's path spent 41.3 s of planner time
  a decision at 400-460 porosity rows against 2.8 s with the cut. It grows as the rows to the power 2.1, and that law
  gives 184 s at 900 rows. Measured at 900 rows on this session's runner: 0.0306 s a candidate, 184 s for 6,000
  ([`mem/runs/map900_botorch/`](mem/runs/map900_botorch/)). Projected to day 1,826, automated `gpbo7` costs 998 CPU-h (high end
  3,359) against 590 (1,658) with the cut. ORC's share at 16 threads rises to 958,791 core-hours (high end 4,246,690)
  from 916,790 (3,983,142). The profile also peaked at 4.3 GB of address space, too close to a packed run's 5.72 GiB.
  So the first wave's automated `gpbo7` (with its screen cases) and `gpbo7_score` get a job and 14 GiB each, as
  `gpbo7_cal` and `saasbo7` do. Above 900 rows the exponent is projected (1.84 to 2.2). ORC's timing test profiles
  `gpbo7` on BoTorch's path at 2,500 and 4,500 rows before the runs depend on it.
- **Tried or weighed, and not used.** Larger candidate chunks: already 256 on the MAP path. Pruning MAP lists the
  lean way: BoTorch already samples a list of MAP models block by block. More threads and GPUs: they change no
  number, so they are left to the ORC timing test (section 6), which measures them before any run depends on them.

## 4. Past about 1,000 rows: one labeled approximation, checked first

The exact cuts keep year 1 and most of year 2 cheap, but a refit still grows as n³ (MAP) or steeper (NUTS). At the
automated lab's pace the largest model passes 1,000 rows between days 470 and 580, and reaches 4,400 to 5,900 rows by
day 1,826. A `gpbo7_cal` NUTS refit at 4,500 rows would take the better part of a day of CPU, every 5 % of new rows.

**The approximation: `fit_max=1000`** (`twin/opt/fitcap606.py`). Every hyperparameter fit, MAP or NUTS, in every
model-based method, uses at most 1,000 rows, a subset kept stable from fit to fit by hashing each row's identity. The
model is then conditioned on **all** rows with those hyperparameters, so every prediction still uses every test. No
row is ever thrown away. Below 1,000 rows it does nothing, so year 1 is untouched. This is plan item 8 (a capped GP
past year 1) in its mildest form: it caps what is fitted, not what is known. The twin's think time is still charged
at the exact method's law on all rows, so the simulated lab waits as long as it would for an exact fit.

**Checked before any run depends on it** (group `approx1`, hosted): `fit_max=100` against none, over year 1, on 32
paired seeds for each of `gpbo7`, `gpbo7_cal`, `bofn7` and, since 2027-01-01, `saasbo7` (256 runs). The verdict is
one-sided (non-inferiority: only harm matters) on B at day 365 (the true utility of the best alloy tested), capped
minus exact, margin 0.02. It passes if the one-sided 95 % lower bound is above −0.02 for all three of `gpbo7`,
`gpbo7_cal` and `bofn7`, shows harm if an upper bound is below −0.02, and is otherwise inconclusive.

**SAASBO on its own** (2027-01-01). `fit_max=1000` would also cap `saasbo7`'s four NUTS fits, so `saasbo7` has its own
32 pairs under the same rule, read separately. If they pass, `saasbo7` runs with the cap like the others. If they show
harm or are inconclusive, `saasbo7` runs with `fit_max=0`, whatever the others' verdict. `approx_y5.py` lists it under
`exact`, the hosted dispatch adds `exact=saasbo7` beside `fit_max=1000`, and ORC's `submit` takes
`FIT_EXACT=saasbo7`. Its samples, seeds, rows and horizon are never cut to save memory or time.

**Where `fit_max` reaches untested, and what stands in:**

| Reached by `fit_max`, not in approx1 | Stands in |
|---|---|
| `gpbo7_score` (one MAP model of the score), `gpbo7_ei` (qLogEI on the same four MAP models) | `gpbo7`: the same MAP GP fits |
| `bofn7_noreuse` | `bofn7`: the same network-node fits, without reuse |
| `pkgfn3_ga` | `bofn7`, imperfectly: MAP network nodes, but net3's nodes are other code |
| `random_filtered` (its filter models) | `gpbo7`: MAP fits of the same quantities |
| the lab's own protocol fits in every method, `random_uniform`, `tiered` and `expert` included (review finding 1) | the protocol fits inside every approx1 run, which the capped arm caps too | R, and B at days 240 and 300, are reported alongside
([`approx/approx_y5.py`](approx/approx_y5.py)). As first drafted it was `fit_max=150`, equivalence within ±0.02 and
72 runs (`gpbo7` and `gpbo7_cal` seeds 0 to 15, `bofn7` seeds 0 to 3). A question on the PR (written by Claude Code
for Sterling) and the review of 2027-01-01 (finding 2) changed all three, as below.

### Is that check harsher than the real cap, and can it settle ±0.02? (a question on the PR, written by Claude Code for Sterling, 2027-01-01)

**Harsher? As drafted, only in one respect.** The draft said a cap of 150 "binds from the first weeks" and so is "a
much harsher test". Both parts were wrong. In stage 0 the models reach 100 rows at about days 200 to 250, 150 rows
at about days 220 to 270, and 464 to 591 rows by day 365 (aluminum has 23 inputs, so a fit has about 25
hyperparameters).

| | `fit_max=150`, year 1 (as drafted) | `fit_max=100`, year 1 (approx1 now) | `fit_max=1000`, year 5 (the campaign) | Harsher |
|---|---|---|---|---|
| Rows each fit uses (absolute) | 150 | 100 | 1,000 | year 1: about 25 hyperparameters from 100-150 rows are much noisier |
| Share of the rows each fit uses, at the end | 150 of 464-591 (25-32 %) | 100 of 464-591 (17-22 %) | 1,000 of 4,400-5,900 (17-23 %) | **year 5** against 150; **the same** at 100 |
| How long the cap binds | from about day 220-270: 95-145 days | from about day 200-250: 115-165 days | day 470-580 to 1,826: about 1,300 days, about 70 % of the run | **year 5** |
| How much of the readout the cap can move | B at day 365 is partly settled before the cap binds, when both arms are still identical | the same | most of what years 2-5 find is found under the cap | **year 5** |
| Large-model failure | can't occur: 591 rows at most | can't occur | a 1,000-row subset may be too sparse to resolve fine structure where the campaign has sampled densely by years 3-5, so fitted lengthscales come out too long exactly where it exploits; NUTS posteriors from 1,000 of 4,500 rows | **year 5**, and year 1 can't probe it |

So `fit_max=100` matches year 5's share and is harsher in absolute rows, but it still binds for a tenth as long and
can't probe a large model. That needs the audit (point 2 below).

**Can 16 pairs (4 for `bofn7`) settle ±0.02? No.** The chance that approx1 passes when the cap truly changes
nothing, by simulation (40,000 draws, t-based interval). The paired spread of B (sd) is not yet measured. 0.025-0.029
was the draft's basis; stage 0's paired modeling changes (`stage0/paired_s0.json`) ran from 0.007 (`gpbo7`) to
0.047-0.06 (`bofn7` and `gpbo7_cal` at day 240, `gpbo7_score`).

| Pairs for each planner, rule | sd 0.015 | sd 0.025 | sd 0.03 | sd 0.045 | sd 0.06 |
|---|---|---|---|---|---|
| **all three, as drafted (16, 16, 4), equivalence** | 0.42 | **0.07** | | | |
| all three, 16 each, equivalence | 1.00 | 0.59 | | | |
| all three, 32 each, equivalence | 1.00 | 0.98 | 0.88 | 0.20 | 0.01 |
| **all three, 32 each, non-inferiority (approx1 now)** | 1.00 | 0.99 | **0.94** | 0.50 | 0.19 |
| one planner, 32 pairs, non-inferiority | 1.00 | 1.00 | 0.98 | 0.79 | 0.58 |

With 4 pairs and sd 0.025, the 90 % interval's half-width alone is 0.029, wider than the margin. As drafted, approx1
would almost surely have failed even for a harmless cap, and a fail sent every run to exact fits (`fit_max=0`). Now a
true harm of −0.04 is flagged as harm 98 % of the time at sd 0.03, and never passes. At a spread of 0.045 or more even
32 pairs often can't decide, so the verdict is *inconclusive* and comes to Sterling, not an automatic fall-back.

**What would settle it, and what was done (2027-01-01):**

1. **32 pairs for each planner** (seeds 0 to 31, the campaign's own). **Done:** 192 runs, about 1,340 CPU-hours on
   hosted runners (2,800 at the high end), mostly `bofn7`'s year 1. The first set grows from 152 to 272 runs.
   (Later on 2027-01-01, `saasbo7`'s own 32 pairs were added: 256 runs, about 1,750 CPU-hours, and the first set is 336
   runs.)
2. **A cap matching year 5's share, and a one-sided test.** **Done:** `fit_max=100` and non-inferiority, as the review
   proposed.
3. **Three outcomes, not two.** **Done:** `approx_y5.py` reports pass, harm, inconclusive or incomplete (exit 0 to 3),
   and only harm sends the runs to exact fits.
4. **A check at year 5's sizes, on the models themselves.** Specified, not yet written. On real saved states at
   1,500, 2,500 and 4,500 rows, fit exact and capped on the same data and compare:
   - hyperparameters;
   - 30-day held-out log loss and coverage (`stage0/models/models_s0.py`);
   - whether the capped model's pick is the exact model's, or within its top 8;
   - the exact acquisition's regret of the capped pick.

   There is no campaign noise, so a few dozen states settle it, at the sizes where the cap matters.
   - **Real states only.** The profiler's grown states can't be used: their added rows are the model's own mean plus
     noise, too smooth by construction to show a subset missing fine structure.
   - **So it runs as an audit while the campaign goes on.** Every run saves its models every 30 days, and seeds 0-1
     keep whole states at days 730 and 1,096. It catches a problem at the size where it appears. If it fails, the
     methods affected are re-run exactly from their last passing state, or labeled, as Sterling decides.
   - It is first needed at about 1,500 rows (around days 650-750), so it can follow the first set (section 10).

**The gate.** Until `approx1` is read, no run may fit on more than 1,000 rows. So every five-year run is exact and
stops and saves at the first day's boundary at which one of its models, or a quantity of the lab's own rows (the
protocol's fits), has 900 rows (`pilot606.py gate_rows=900`), and waits. Then the campaign resumes with `fit_max=1000` (the check passed) or `fit_max=0` (it showed harm: exact
fits throughout, on ORC, and the network planners aim for year 3). If it is inconclusive, the runs stay held while
Sterling decides. The ledger keeps held runs apart from failures.

## 5. Wall time, and how far each method goes

Full table: [`cost/costs_y5.md`](cost/costs_y5.md) (`cost/project_y5.py`). Wall hours of one run from day 0, as mean
(high end), with `fit_max=1000` past the gate. Year 1 on hosted runners is **measured** (stage 0, before this PR's
cuts). Everything else is **projected** from stage 0's CPU a day at its end, scaled by the profiles, plus the lab's
own protocol fits (scaled from single fits measured at up to 4,000 rows; the review's finding 4).

| Lab | Method | Year 1, hosted | Year 2: hosted / ORC CPU / ORC GPU | Year 3: hosted / ORC CPU / ORC GPU | Year 5: hosted / ORC CPU / ORC GPU |
|---|---|---|---|---|---|
| automated | `random_uniform` | 1 (1) | 2 (4) / 2 (3) / 2 (3) | 5 (10) / 4 (6) / 4 (6) | 10 (15) / 8 (13) / 8 (13) |
| automated | `random_filtered` | 1 (1) | 10 (15) / 2 (2) / 1 (2) | 31 (36) / 3 (5) / 2 (5) | 107 (128) / 11 (17) / 5 (16) |
| automated | `tiered` | 1 (1) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (3) / 2 (2) / 2 (2) |
| automated | `expert` | 1 (1) | 1 (1) / 0 (0) / 0 (0) | 2 (2) / 1 (1) / 1 (1) | 5 (10) / 4 (6) / 4 (6) |
| automated | `gpbo7` | 2 (3) | 46 (92) / 5 (13) / 3 (12) | 204 (525) / 20 (66) / 9 (60) | 1,132 (3,810) / 106 (469) / 42 (422) |
| automated | `gpbo7_cal` | 3 (10) | 51 (76) / 6 (14) / 4 (13) | 230 (398) / 23 (53) / 10 (49) | 1,510 (2,968) / 141 (368) / 56 (332) |
| automated | `gpbo7_score` | 1 (2) | 15 (20) / 2 (3) / 1 (3) | 51 (97) / 5 (13) / 2 (11) | 250 (617) / 24 (77) / 10 (70) |
| automated | `gpbo7_ei` | 2 (2) | 15 (20) / 2 (4) / 1 (3) | 51 (102) / 6 (13) / 3 (12) | 280 (704) / 27 (88) / 11 (79) |
| automated | `saasbo7` | 10 (26) | 102 (245) / 13 (48) / 8 (45) | 459 (1,300) / 46 (177) / 21 (162) | 2,963 (9,614) / 277 (1,196) / 110 (1,079) |
| automated | `bofn7` | 20 (46) | 265 (418) / 36 (83) / 22 (78) | 1,081 (2,009) / 111 (278) / 51 (254) | 5,508 (12,526) / 518 (1,567) / 207 (1,414) |
| automated | `bofn7_noreuse` | 15 (46) | 148 (250) / 20 (62) / 12 (60) | 586 (1,112) / 60 (168) / 28 (155) | 2,978 (6,793) / 280 (864) / 112 (782) |
| automated | `pkgfn3_ga` | 20 (87) | 265 (831) / 36 (166) / 22 (156) | 1,081 (4,014) / 111 (556) / 51 (508) | 5,508 (25,031) / 518 (3,132) / 207 (2,826) |
| conventional | `random_uniform` | 1 (1) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) |
| conventional | `random_filtered` | 1 (1) | 2 (2) / 0 (1) / 0 (1) | 10 (10) / 1 (2) / 1 (2) | 31 (46) / 3 (6) / 2 (6) |
| conventional | `tiered` | 1 (1) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 1 (1) / 1 (1) |
| conventional | `expert` | 1 (1) | 1 (1) / 0 (0) / 0 (0) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 2 (2) / 2 (2) |
| conventional | `gpbo7` | 1 (1) | 2 (2) / 0 (1) / 0 (1) | 5 (10) / 1 (2) / 1 (2) | 20 (36) / 3 (5) / 2 (5) |
| conventional | `gpbo7_cal` | 1 (1) | 2 (2) / 1 (1) / 0 (1) | 3 (5) / 1 (1) / 1 (1) | 15 (26) / 2 (4) / 2 (4) |
| conventional | `gpbo7_score` | 1 (1) | 1 (2) / 0 (1) / 0 (1) | 2 (3) / 1 (1) / 1 (1) | 10 (15) / 2 (3) / 1 (2) |
| conventional | `gpbo7_ei` | 1 (1) | 1 (1) / 0 (1) / 0 (1) | 2 (2) / 1 (1) / 1 (1) | 4 (4) / 1 (1) / 1 (1) |
| conventional | `saasbo7` | 1 (2) | 3 (5) / 1 (2) / 1 (2) | 10 (20) / 2 (4) / 1 (3) | 51 (117) / 5 (16) / 3 (14) |
| conventional | `bofn7` | 1 (1) | 4 (5) / 1 (1) / 1 (1) | 15 (20) / 2 (3) / 1 (3) | 56 (107) / 6 (14) / 3 (13) |
| conventional | `bofn7_noreuse` | 1 (1) | 2 (3) / 1 (1) / 0 (1) | 10 (15) / 1 (2) / 1 (2) | 36 (61) / 4 (8) / 2 (7) |
| conventional | `pkgfn3_ga` | 1 (2) | 4 (10) / 1 (3) / 1 (3) | 15 (41) / 2 (6) / 1 (6) | 56 (204) / 6 (27) / 3 (24) |

Hosted: one core, 4.5-hour links of a chain. ORC CPU: 16 threads. ORC GPU: one GPU in double precision. The last two
assume speedups (16 threads 7 to 10 times one, a GPU 8 to 25 times) that the ORC timing test measures first. **The GPU
column is a what-if:** no planner has a GPU path today (only the SAASBO timing study's `saas6.py` has one), so it
assumes a port that would be its own request ([`orc/README.md`](orc/README.md) section 5 says when one would pay; an
L40S's double precision is likely too slow for it to).

**What this means:**

- **Conventional lab: every method reaches day 1,826 on hosted runners.** It never has more than about 600 rows. The
  longest are `saasbo7`, `bofn7` and `pkgfn3_ga`, about 50 to 60 hours each (up to about 200 at the high end), a
  dozen links of a chain.
- **Automated lab, no model of its own** (`random_uniform`, `tiered`, `expert`): day 1,826 on hosted in 2 to 10
  hours (up to 15), a few links, most of it the lab's own protocol fits. `random_uniform` is priced at
  `random_filtered`'s pace of rows (stage 0 has no `random_uniform` runs), an upper bound: its lab had only 16 rows at
  day 190 in a check. `random_filtered`: about 110 hours on hosted, so it stays there too. With every fit exact,
  `random_filtered` would need about 420 CPU-h (800 at the high end) and go to ORC, and `random_uniform` up to 170.
- **Automated lab, model-based: year 5 on ORC.** `gpbo7`, on BoTorch's own path since 2027-01-01: about 4.5 days on
  a 16-thread node (up to 20 at the high end). `gpbo7_ei` and `gpbo7_score`: 1 to 3 days (up to 10). `gpbo7_cal`: about 6 days (up to 15). `saasbo7`: about 12 days (up to 50).
- **The network planners (`bofn7`, `bofn7_noreuse`, `pkgfn3_ga`) aim for year 5, with year 3 as the least.** Year 3
  on a 16-thread node: 2.5 to 5 days (up to 12; `pkgfn3_ga` up to 23). Year 5: 12 to 22 days (up to 65; `pkgfn3_ga`
  up to 130). A GPU might halve that, if a port were made and the timing test showed it paid. So comparisons that
  include them are made at the latest year that all their runs reached by the closing date (the analysis plan's
  fallback to day 1,096).
- **Seeds 0 and 1 of the automated model-based methods** (the first wave) start on hosted runners and carry on there
  until the gate. After the gate, they and the other seeds go to ORC.

## 6. What to measure over five years

Fixed in advance in [`analysis/analysis_y5.md`](analysis/analysis_y5.md), before any five-year run:

- **Year 1's main measure stays as written**: days and dollars to T90, with the family of 13 at 0.77 % each.
- **Year 5 in the automated lab: days and dollars to T95** (a new family of 7 comparisons, Holm at 10 %), since the
  strong planners often reach T90 within year 1. **Year 5 in the conventional lab: days and dollars to T90**, which
  completes year 1's family. Years 2 and 3 are reported but test nothing; year 3 is the fallback horizon.
- Also reported: T85, T98, the best known alloy (T1), halfway from it to the best possible (T2), B and R at every
  readout, against days and dollars.
- **Caps for misses, by a rule blind to method**: year 1's cap plus the lab's fastest spending rate in year 1's last
  quarter times the extra years. Automated aluminum $3.5M, $5.5M and $9.6M at years 2, 3 and 5; conventional $0.6M,
  $0.8M and $1.3M.
- **Seeds**: 32 for every method in both labs. What 32 detect at each horizon is in the plan's section 5. For BOFN
  against standard BO in the automated lab, 48 seeds would detect differences about 18 % smaller (16 more five-year
  runs each, on ORC).
- **Two views**: "keep going for five years" (B and R at each readout) and "time and money to each target".
- **The twin past year 1** (section 8 there): money never binds; labor, facility and wear stay flat; copper's
  campaign ramps up late; the planners never stop by themselves; `expert` runs out of moves in years 2 to 3; think
  time past 2,000 rows rests on extrapolated laws. One thing must be done before any scoring: the oracles for seeds 8
  to 31.

## 7. The screen right and wrong, and the authors' pKGFN

- **The screen right and wrong** (formerly stage 5) is in the same campaign, at the same horizons and readouts:
  `tiered`, `expert`, `gpbo7` and `random_uniform`, each with the screen right and with it wrong, seeds 0 to 15 in
  both labs (256 runs). Seeds 0 and 1 are in the first wave; the rest are groups `conv_screen` (112, hosted),
  `auto_screen` (84, hosted) and, for the automated lab's `gpbo7`, `orc` (28).
- **The authors' pKGFN at the MS&T level**: all 60 runs are packaged for ORC in [`orc/`](orc/) (run by the authors'
  own code, as in the plan). **In the twin**: realistic for the conventional lab on ORC (about 13 CPU-h a year a run,
  some 800 CPU-h for five years across a method's runs). In the automated lab, about 730 CPU-h a year a run, so it
  stays priced but unrun unless the MS&T level shows it competitive.

## 8. Ready to start

**The campaign's commit is `66f60ebbd20d3b9f607271be5ca2d01557c28a7a`** (`66f60eb`), after Sterling's answer of 2027-01-01. It replaces `2ef5ee4` (the memory
fix), which replaced `b4b113d` (both reviews' fixes). Every later commit on this branch changes only documents and
check records; to check, this prints nothing from the repository's root:
`git diff --stat 66f60eb HEAD -- vertical-lab ':!*.md' ':!vertical-lab/out/twin6/checks/pilot606/y5/checks/local' ':!vertical-lab/out/twin6/checks/pilot606/y5/mem/runs'`.
Every job below runs that commit: the campaign's first dispatch takes it as `runs="commit=..."`, which the ledger keeps
for every later dispatch (the stage 2 workflow's `branch` input must name a branch), and ORC's `setup` takes it.

**What differs from `2ef5ee4`** (`git diff --stat 2ef5ee4 66f60eb -- vertical-lab ':!*.md' ':!*/y5/mem/runs/*' ':!*/y5/checks/local/*'`):
the engine, `vertical-lab/twin/`, is unchanged (fast606, prune606 and fitcap606 included), and so are `pilot606.py`,
every planner, `y5/checks/checks606.py` and `ci/checks606.yml`. The files that changed:

| File (under `vertical-lab/`) | Change |
|---|---|
| `ci/stage2_606.yml` | `exact=` in `tuning` (methods kept exact beside `fit_max=1000`: `saasbo7` if its approx1 pairs don't pass), carried to the chain's next dispatch; counts, `groups=all` and the blank-groups rule in its notes and input descriptions. **Changed: install it on `main`** (the first set runs with either copy, since the blank-groups fix is in `jobs_s2.py` and the installed copy already passes the groups to the ledger; `exact=` needs the new one) |
| `out/twin6/checks/pilot606/stage2/jobs_s2.py`, `test_stage2.py` | `fast_map=0` in every run (hosted, ORC, every horizon); `SOLO` adds the first wave's automated `gpbo7` (and its screen cases) and `gpbo7_score`, and every hosted `saasbo7` run of a year or more; approx1 adds 32 `saasbo7` pairs (256 runs); `FIT_EXACT` (`S2_FIT_EXACT`); ORC's memory (`ORC_MEM_GB`: `saasbo7` 256 GB, `gpbo7_cal` 128, MAP lists 64); blank groups on a resume take the last dispatch's groups from the ledger, or are refused; `all`; stop rule 7 priced by method |
| `out/twin6/checks/pilot606/y5/approx/approx_y5.py` | `saasbo7` read on its own; `exact` list in `approx_y5.json` |
| `out/twin6/checks/pilot606/y5/cost/project_y5.py`, `costs_y5.json` | the MAP lists' candidates on BoTorch's path (`BT_MAP`), `NEW_PATH["gpbo7"]` back to stage 0's |
| `out/twin6/checks/pilot606/y5/orc/orc606.py`, `orc606.sh`, `run606.sbatch`, `timing606.sbatch`, `orc_cost.json` | the raised caps, `BIGMEM_GB`/`BIGMEM_PARTITION`/`BIGMEM_CONSTRAINT`, `--exact`/`FIT_EXACT`; the timing test's `prunecmp` tasks (300G) and `gpbo7` profiled on BoTorch's path; `decide`'s prune verdict and `submit`'s hold |
| `out/twin6/checks/pilot606/y5/prof/prof5y.py` | `nbot=K` (candidates on BoTorch's path) |
| `out/twin6/checks/pilot606/y5/mem/saas_fit_mem.py`, `saas_refit4.py` | new: the SAAS refit memory diagnostics ([`mem/mem_y5.md`](mem/mem_y5.md)) |

**Which finished checks still hold.**
- **Hold, unchanged.** The three cuts and three horizons of run 53095172090. `cut_gpbo7_score` and `cut_gpbo7`, whose
  `fast_map=0` arms are now the campaign's path for the MAP planners. `gc=1`'s day-365 to 378 check (every decision
  identical). `gate_gpbo7_cal` (run 53114042513: the gate at day 521, 918 rows, 6.8 GB of 14 GiB). `saasbo7_day0`'s
  memory records, read in [`mem/mem_y5.md`](mem/mem_y5.md). The engine and `pilot606.py` are unchanged. `gpbo7_cal` and
  `saasbo7` are served by the cut whatever `fast_map` says, so the memory checks ran their campaign path.
- **Run here at `66f60eb`:** `stage2/test_stage2.py` (13 passed), `twin/tests` for prune606, fitcap606, fast606, the arms,
  node caps, mbs and noisefix (71 passed), `approx_y5.py selftest` (ok), and `orc606.sh submit` against a fake Slurm
  ([`checks/local/orc_fake/`](checks/local/orc_fake/)).
- **Repeat:** the stage 2 self-test (about 10 minutes; `jobs_s2.py`'s plan, packs and ledger changed), step 2 below.
- **Not run yet:** approx1 (in the first set) and ORC's timing test, `prunecmp` included.

**On GitHub-hosted runners, now** ([`../stage2/README.md`](../stage2/README.md), "How to run it"). Don't use the saves of
runs 53117259754 to 53129453063 (the self-test resumed with groups blank): the first set starts fresh, with no
`resume_run_id`.

1. Install `ci/stage2_606.yml` as `.github/workflows/stage2_606.yml` on `main` (a person's commit: the Claude app
   can't write there). `ci/checks606.yml` is unchanged since `2ef5ee4`.
2. Self-test of the campaign's workflow at the new commit:
   `gh workflow run stage2_606.yml -f groups=selftest -f chain=4 -f runs="commit=66f60ebbd20d3b9f607271be5ca2d01557c28a7a" -f tuning="hours=0.002 max_parallel=40 tests=0"`
3. **The first set** (336 runs in 207 jobs, 78 of them alone on a runner with 14 GiB: the first wave's automated
   `gpbo7_cal`, `saasbo7`, `gpbo7` with its 4 screen cases, and `gpbo7_score`, the conventional lab's `saasbo7` seeds 0
   and 1, and approx1's 64 `saasbo7` runs; the first wave's 80 runs and approx1's 256):
   `gh workflow run stage2_606.yml -f version=full -f groups=wave1,approx1 -f chain=0 -f pin=off -f fast=1 -f release=y5-606-data -f runs="commit=66f60ebbd20d3b9f607271be5ca2d01557c28a7a" -f tuning="hours=4.5 max_parallel=40 tests=1 fit_max=gate"`
4. Read its verdict, then everything else on hosted: `groups=all` (from then on a blank `groups` carries on the last
   dispatch's), `resume_run_id` = the first set's dispatch, `chain=60`, `runs` empty (the ledger has the commit),
   `tuning="hours=4.5 max_parallel=40 tests=0 fit_max=gate"`. All hosted groups are 1,012 runs, at most 256 jobs a
   dispatch.
5. When `approx1` has finished, read it (`approx/approx_y5.py`) and resume with `fit_max=1000` (passed), adding
   `exact=saasbo7` if `saasbo7`'s own pairs did not pass, or `fit_max=0` (harm). If it is inconclusive or incomplete,
   the runs stay held while Sterling decides.

**On ORC, with Sterling's approval code** ([`orc/README.md`](orc/README.md) section 2, commands in order):

1. `orc606.sh limits` (read-only): check that a node takes `saasbo7`'s 260G (and `gpbo7_cal`'s 132G, the prune
   comparison's 300G); if not, set `BIGMEM_PARTITION` (and `BIGMEM_CONSTRAINT`) to a partition whose nodes do. Then
   `setup 66f60ebbd20d3b9f607271be5ca2d01557c28a7a`.
2. The timing test (under 7,200 core-hours at its high end, plus the 4 prune comparisons, 16 cores and up to 48 h
   each): kernels, each model-based method's day-365 state carried on 20 simulated days at 1, 4, 8 and 16 threads,
   profiles at 1,500, 2,500 and 4,500 rows (`gpbo7` on BoTorch's path), and `prunecmp`. `decide` sets each method's
   threads by the rule written before it runs and the prune verdict. Raise a cap in `$Y5/mem.json` if a profile
   needs it (no new commit).
3. `submit gate`: the `orc` group's 268 runs from day 0 (70 h links under ORC's 3-day limit, saved every hour,
   resumed from the save), which stop at the gate; the first wave's 20 tails join them from their gate checkpoints
   (`import RUN_ID NAME...`), and so does any hosted run that stopped for memory. The 64 fully Bayesian runs wait
   for the prune verdict.
4. After `approx1`: `submit 1000` (with `FIT_EXACT=saasbo7` if `saasbo7` did not pass), or `submit 0`.
5. The authors' pKGFN: `submit-pkgfn reduced` (60 runs, 850-2,700 core-hours), then `authors` (at least 18,600).

Size (projected): year 5 for ORC's 288 runs is **958,791 core-hours** at 16 threads (high end 4,246,690), with every
fit on at most 1,000 rows. It was 916,790 with the MAP cut, so BoTorch's path adds 42,001 at the mean (263,548 at the high
end). That is about 40 days at 1,024 cores at once (174 at the high end). With every fit exact it is 1,411,507 (58
days). If ORC bills memory as cores, `saasbo7`'s 260G may cost more than its 16 threads: ask before the first
`submit`. Everything ORC produces is kept.

## 9. Reviewed

An independent review of this rework ran on 2027-01-01. It covered equal treatment of the methods, leaks of the
truth, both speed cuts, `fit_max`, the gate, and stopping and resuming. It read the code and ran small probes, with
no campaign runs. It returned 10 findings. Each is listed below with what was done. Commits are on this PR's branch;
everything is simulated.

| # | Finding | Severity | What was done | State |
|---|---|---|---|---|
| 1 | The gate missed the lab's own protocol fits, which fitcap606 also caps, and left some runs ungated. `random_uniform`'s planner fits nothing, yet its lab has 1,000 rows of a quantity by about day 630. | blocker | The gate counts the lab's rows by quantity as well as the planners' models. Every five-year run is gated and exact (`fit_max=0`) while the dispatch says `gate`. Checked: automated `random_uniform` stopped at the gate at day 122 with `gate_rows=5`. | fixed, `42f661f` |
| 2 | approx1 could not settle ±0.02 (as drafted, a harmless cap passed 3-7 % of the time), and a cap of 150 is milder by share than 1,000 at year 5. | should-fix | 32 pairs for each planner; `fit_max=100`, the same share of rows at day 365 as year 5; one-sided non-inferiority; three outcomes. A harmless cap now passes 94 % of the time at sd 0.03. The model-level audit at 1,500-4,500 rows is specified, not yet written (section 4). | fixed, `507942a`, `d4eaeb1`; audit open |
| 3 | `pkgfn3_ga`'s nodes keep at most 300 rows, and past the cap a node never rebuilds its model. From about day 300 it stopped learning, for four years. | should-fix | `net3.NODE_MAX`, set by `pilot606.py node_cap`. Five-year runs get `node_cap=0`: every node keeps every row, as the other planners' models do, with `fit_max` capping its fits. Test: `test_node_cap606.py`. The projection already priced it as growing. | fixed, `bf56c07` |
| 4 | The cost projection left out the lab's protocol fits, which grow as n³, so stop rule 7 would have halted the methods without a model. | should-fix | One protocol fit measured at 550-2,000 rows exact and 550-4,000 capped ([`cost/protofit_y5.jsonl`](cost/protofit_y5.jsonl)). The projection adds the protocol on its days and has two branches: capped, and exact (`cpu_h_exact`). Rule 7 prices by the dispatch's branch. Automated `random_uniform`: 8.2 CPU-h capped (1.1 before), 173 exact, both upper bounds (priced at `random_filtered`'s rows). ORC: 916,790 core-hours (913,209 before), 1,384,555 exact. | fixed, `70e8dbc` |
| 5 | fast606 fell back to BoTorch's path on every call for `gpbo7_score`, whose one-model list has a 2-D factor. | should-fix | Reshaped. A new test agrees with BoTorch to 1e-10 with no fallback, and checks606 gains `cut_gpbo7_score`, run here at the campaign's code: all 260 aluminum decisions of a year identical, the planner 3.8 times faster (section 3). | fixed, `42f661f` |
| 6 | fitcap606's subset was drawn by position from a seed keyed on its size, so a row's membership changed whenever a row was added. | should-fix | The subset is now the M rows with the smallest hash of their own inputs. It is blind to the targets, stable as rows are added, and nested in M. New test. | fixed, `bf56c07` |
| 7 | Save and reload are proven exact only for MAP models, early in the year. A fully Bayesian model's reload changes last bits, so checks whose arms reload on different days differ for that reason alone. | should-fix | The paired checks no longer reload in one arm only (no hourly save, no memory restart where both arms can't match). `reload_gpbo7_cal` measures a reload's effect from a day-365 state. Reload checks for `bofn7` and `saasbo7` need the first set's kept day-365 states. | fixed in part, `42f661f` |
| 8 | A run's options and commit weren't pinned. A later dispatch with `fast=0` or `commit=SHA` would silently switch runs under way. | should-fix | `NAME.pin.json` at a run's first start. A resume that would change it exits 4, except the gate's release. The ledger holds the run as refused, and ORC's `submit` skips it. Checked on real links ([`checks/local/pin/`](checks/local/pin/)). | fixed, `70e8dbc` |
| 9 | The self-checks go dark after year 1: prune606 checked only a process's first 2 prunes at 800 points or fewer. | nit | prune606 also checks every 50th prune at up to 1,000 points. BoTorch's own dense matrix runs out of memory at 1,378, so not larger. fast606 already checks 2 candidates at every decision, at any size. Past 1,000 rows the model-level audit takes over. The second review found these checks could themselves run out of memory; they now skip or fail without ending a run (below). | fixed, `366497e` |
| 10 | Nits: comments on refit growth; the MAP cut said to serve `random_filtered`; `test_no_truth.py` without the five-year switches; gate holds only in 90-day artifacts; `random_filtered`'s fits charged no think time; NUTS in float32 untested at 4,500 rows. | nit | Comments corrected (10 % growth, porosity 5 %; section 3). `test_no_truth.py` now installs fast606, prune606, fitcap606 and uncapped nodes. Gate-held runs go to the release as well. Not fixed: `random_filtered`'s think time, which predates this PR and is the same in every comparison it is in; NUTS float32 at 4,500 rows, which only the exact branch reaches, on ORC, and which the audit and the timing test's states will show. | fixed in part, `366497e` |

**Found sound:**
- fitcap606 conditions on all rows, and every fit path reaches it at call time: `bo7.Fit`, `saasbo7`'s NUTS,
  noisefix606, calib606, `bofn7`'s nodes and the vendored pKGFN.
- Think time is charged on all rows at the exact law.
- The numerics are exact: fast computations are off and the Cholesky limit is 4,096.
- No truth leaks in fitcap606, fast606, prune606 or the gate's row counts.
- Restores never silently start from day 0.
- prune606 matches BoTorch's seeding.

### A second review, of the fixes (2027-01-01)

A second independent review read the fixes above (commits `bf56c07` to `6d5d2f7`) and probed them, again with no
campaign runs. It returned 7 findings.

| # | Finding | Severity | What was done | State |
|---|---|---|---|---|
| 1 | prune606's periodic check (finding 9) builds BoTorch's dense matrix: measured 2.3 GB at 600 points, 3.8 at 900, 4.3 at 1,000. Under a 6 GB cap it raised and would have ended the run. Hosted runs are capped at 8 GB, and stage 0's `gpbo7_cal` peaked at 6.3. | blocker | A check that raises is counted (`check_failed`) and the run carries on with prune606's own result and the random state it would have had. A periodic check runs only if the address-space cap (`ulimit -v`, on hosted runners and on ORC) leaves 1.3 × 4.3 GB × (n/1,000)² free; otherwise it is skipped and counted (`check_skipped_mem`). New test: a check that raises never ends a run. | fixed |
| 2 | A run refused by its pin could never be resumed on hosted runners: the planner never planned refused runs again, so fixing the cause didn't help. | should-fix | A refused run is planned again, from its save, by the next dispatch; only a missing seed artifact still holds it. A refusal still holds the chain for a person to read (stop rule 1). Test extended. | fixed |
| 3 | The gate's count of the lab's rows called the campaign's `view()`, which sets its clock. | nit | The clock is saved and restored. The gate stops where it did (automated `random_uniform` at day 122 with `gate_rows=5`). | fixed |
| 4 | The pin refused a resume from a dirty tree even when the run had started dirty, and treated a resume with no git as a commit change. It allows the release to any cap, not just 1,000 or 0. | nit | A dirty tree is refused only if the run started clean; a commit that can't be read is recorded, not checked. The release is left as is: the dispatch offers only `1000` and `0`. | fixed in part |
| 5 | `random_uniform` is priced at `random_filtered`'s pace of rows (stage 0 ran no `random_uniform`): a check had 16 of the lab's rows at day 190. | nit | Stated as an upper bound here (section 5), in the ORC README and in `project_y5.py`. The prices are unchanged. | documented |
| 6 | `test_no_truth.py` left the five-year switches installed for later tests in the same process. | nit | A module fixture uninstalls them. | fixed |
| 7 | A stale comment; a released run killed in its first hour is published again; ORC's per-day price list ignored the branch. | nit | Comment replaced. The per-day list follows the branch (`gpbo7` at day 1,826: 590 CPU-h capped, 1,089 exact). The second publication replaces the first with the same save, so it is left. | fixed in part |

Found sound by the second review: the dispatch's branch in rule 7, the job list (1,216 runs and the selftest's 2) and
approx1's names, `approx_y5.py`,
the projection (recomputed with no mismatch), prune606's random state, the pin across restarts and copies, the gate
(no run stops before day 365), the release filter, and the tests.

Checked after these fixes: prune606 14 passed; stage2 12; `test_no_truth.py` with the five-year switches, with
fitcap606, node_cap606, fast606 and prune606, 47 passed and 7 slow arms skipped as by default; `approx_y5.py
selftest` ok; the pin's legs on real links as before ([`checks/local/pin/`](checks/local/pin/)); and the slow
truth-leak tests, in which each of the 9 model arms makes a model decision through the five-year code (fast606 with
MAP lists, prune606, fitcap606 at a cap that engages, uncapped nodes) and reads no truth: 9 passed
([`checks/local/notruth_slow/`](checks/local/notruth_slow/)).

**The campaign's commit** was `b4b113d`, the one after both reviews' fixes, then `2ef5ee4`, after the memory fix of
2027-01-01 ([`mem/mem_y5.md`](mem/mem_y5.md)), and is now `66f60eb`, after Sterling's answer (no MAP cut, SAASBO's
memory, approx1 on SAASBO, the full-size pruning check). Section 8 gives it in full, with the dispatch inputs and what
changed. The reviews read the code before these changes; the changes since are the job list's options, caps and
groups, the projection, approx1's reading and ORC's package, each tested as section 8 lists.

## 10. For Sterling to decide

1. **The approximation past 1,000 rows.** Recommended: `fit_max=1000` if `approx1` passes (32 pairs for each planner
   at `fit_max=100`, one-sided, section 4), with the model-level audit at 1,500-4,500 rows (to be written) on real
   saved states at each readout; if it fails, the methods are re-run exactly from their last passing state. If
   `approx1` shows harm: exact fits on ORC, 1,411,507 core-hours at 16 threads, 58 days at 1,024 cores, with the
   network planners compared at year 3. `random_filtered` then moves to ORC too, since its lab's protocol fits grow
   to about 420 CPU-h a run (800 at the high end). If it is inconclusive, add pairs (seeds 32-47) rather than fall
   back. `saasbo7` is read on its own 32 pairs (section 4): if they don't pass, it runs exact whatever the others do.
2. **The network planners' reach.** Recommended: aim for year 5, with a closing date set now, and compare at the
   latest year every run reached by then.
3. **GPUs on ORC.** Recommended: run the timing test's kernels on an L40S (and an A100 if ORC has one), and propose
   a port of the network planners' GP algebra, as a separate request, only if a GPU runs float64 Cholesky, solve and
   products at 2,500 rows or more at least 3 times as fast as 16 threads ([`orc/README.md`](orc/README.md) section
   5). No planner has a GPU path today.
4. **48 seeds for `bofn7` and `gpbo7` in the automated lab**, or stay at 32. Recommended: 48, if ORC time allows after
   the timing test.
5. **The authors' pKGFN's search effort.** Recommended: `reduced` for all 60 runs first (PR 656's setting, directly
   comparable, 850-2,700 core-hours), then the authors' own effort for all 60 (at least 18,600 core-hours, 2% of the
   twin's ORC campaign) ([`orc/README.md`](orc/README.md) section 6).
6. **approx1's margin and rule.** 0.02 on B at day 365, one-sided: two thirds of the paired spread between two
   automated methods in year 1 (0.029). Recommended: confirm both before the first set's approx1 is read, since
   they were set before any run.
7. **Moving the commit under runs already going.** Each run now refuses it (`NAME.pin.json`) unless `P606_REPIN=1`.
   Recommended: never repin. After a fix, restart the affected runs from day 0 (`fresh=`), so every run's rows come
   from one commit.
8. The analysis plan's own items (caps' valve, T95 margins, `expert` once it runs out of moves, the closing date):
   [`analysis/analysis_y5.md`](analysis/analysis_y5.md) section 9, each with a recommendation.
9. **The MAP cut (`fast_map`): decided, 2027-01-01.** Sterling: standard BO and SAASBO both run in full, with no
   shortcuts and no budget limit. Every run in the job list, hosted and ORC, has `fast_map=0`, so `gpbo7` and
   `gpbo7_score` run BoTorch's own path, and `cut_gpbo7`'s rule stands unrevised (section 3). `gpbo7_ei` was never served
   by the cut. The cost is in section 3: 42,001 more ORC core-hours at the mean, 263,548 at the high end.
10. **ORC's memory caps** ([`mem/mem_y5.md`](mem/mem_y5.md)): **raised in the code, 2027-01-01**. `saasbo7` 256 GB,
    `gpbo7_cal` 128 GB, the MAP lists 64 GB on BoTorch's path, set by `orc606.py MEM_GB`. Runs of 128 GB or more go to
    `BIGMEM_PARTITION` if ORC's default nodes are smaller. The `saasbo7_day0` save's components project 40 to 60
    GB at 4,500 rows (`mem/mem_y5.md`). The one jump that save showed, 4 GB at day 339, is not explained yet, so the
    caps keep a wide margin. If a run needs more than 85 % of its cap it stops, saves and waits, and `$Y5/mem.json`
    raises the cap with no new commit. SAASBO's samples, seeds, rows and horizon are never cut for memory or time.

## Files

- `README.md` (this file).
- `analysis/`: what to measure, caps, seeds and power (`analysis_y5.md`, `history_y5.*`, `seeds_y5.*`).
- `approx/approx_y5.py`: reads `approx1`.
- `checks/`: `checks606.py`, the heavy checks' driver (the full-year cut pairs, the remaining horizon checks, the
  profiles at 2,500 and 4,500 rows, the oracles for seeds 8 to 31), run one check per hosted job by
  `ci/checks606.yml`; `local/selftest/`, its self-test on this branch's runner.
- `cost/`: `project_y5.py`, `costs_y5.json`, `costs_y5.md` (CPU and wall time by method, lab and readout).
- `horizon/`: `horizon_y5.py` and its results.
- `jobs_y5.py`: the five-year job list (a thin layer over `../stage2/jobs_s2.py`).
- `orc/`: the ORC package ([`orc/README.md`](orc/README.md)): `orc606.sh`, the job scripts, the timing test,
  `orc606.py` (run list, threads rule), `orc_cost.py` and its tables.
- `prof/`: `prof5y.py` and its results.
- Code in `twin/opt/`: `fast606.py` (the candidate cut), `prune606.py` (leaner pruning), `fitcap606.py` (the
  approximation), each with tests in `twin/tests/`.
