# PR 606: the full benchmark, a plan for approval

**This is a plan for Sterling to approve, not a launch.** Nothing here has been run beyond the pilot. Every stage
below needs his go-ahead before any hosted or ORC job starts. Everything is simulated.

It follows the MS&T benchmark (digital-alloy-lab `benchmarks/bofn-prelim`, the talk's figure, rerun in its PRs 652 and
656: eight methods, 20 seeds, one $100k budget) and extends it to the twin. The costs come from the pilot's measured CPU
([`cpu606.py`](cpu606.py), [`cost_plan606.py`](cost_plan606.py), [`totals606.py`](totals606.py); tables in
[`costs606.md`](costs606.md)), not from the pre-pilot projections ([`../cost606.md`](../cost606.md)). The mock-up
figures are drawn from the pilot's runs by [`mock606.py`](mock606.py).

**In short.**

- **What runs.** Every method on the list, in both labs: two kinds of random search, the CALPHAD screening funnel, a
  researcher-led campaign, standard Bayesian optimization (always kept) and three variants of it, SAASBO, BOFN with
  and without powder reuse, and pKGFN (the authors' code, and the twin's own as a stand-in). It runs at two levels: on
  the MS&T talk's problem, where most runs take minutes, and in the twin, where the labs' noise, queues and decision
  time are part of the run.
- **What it answers.** Which planners find better alloys for the money and the time; how much of the gain comes from
  the automated lab and how much from the AI planner; and whether the answers hold when the CALPHAD screen is wrong.
- **How it's judged.** One primary measure, B, the best alloy found by day 365. Seven comparisons are named in advance,
  with a correction for testing seven things at once. The recommended alloy, R, under part 2's rule is reported
  beside it. Everything else is labeled exploratory.
- **Seeds.** 16 in the automated lab, enough to see a difference of 0.03 in B. 32 in the conventional lab, where a
  year is only about 50 tests and the results vary more.
- **Cost.** About 18,700 CPU-hours as recommended, nearly all on ORC, or about 3,300 for a cheaper core. It comes in
  stages, each useful alone, and each launched only with Sterling's approval. Two things are priced but not planned:
  the slow planners beyond year 1 in the automated lab, which would take tens of thousands of CPU-hours because a
  decision's cost grows about as the square of the data, and the authors' pKGFN in the automated lab, about 730
  CPU-hours a run for one year.
- **Before anything runs** (stage 0): fix the screening funnel's copper proxy, which reads the truth; put part 2's
  recommendation rule in every method; and add a test that no planner sees the truth.

## 1. What it asks, at two levels

Three questions, in this order:

1. **Methods.** In each lab, which planners find better alloys for the money and the time, and recommend alloys that
   really pass?
2. **Lab against planner.** How much of the gain comes from the automated lab, and how much from the AI planner?
3. **The screen.** Do the answers hold when the CALPHAD screen is right, half right or wrong?

| Level | What it is | Noise | Time | A run costs |
|---|---|---|---|---|
| **MS&T** | The talk's problem (`bofn_alloy.py`): 7 inputs, a CALPHAD → atomize → print → tensile network, $100k of new spend, the same start data for every method | none | none (dollars only) | seconds to minutes; the authors' pKGFN 14–44 CPU-h |
| **Twin** | Round 8's engine with the pilot's switches: two labs, both alloys in every run, the lab's own instruments, queues, meetings and money | the twin's measurement model (part 2) | simulated days, with decision time charged | 0.2 CPU-h to tens of thousands (section 9) |

The MS&T level answers questions 1 and 3 cheaply and is the like-for-like successor of the talk's figure. The twin adds
noise, time and the two labs, and so is the only level that can answer question 2.

## 2. Methods

Each method runs in both labs, and both alloys' campaigns are in every twin run. "Ablation" marks a variant that tests
one part of standard BO; it is reported apart from the methods.

| Method | Role | MS&T level | Twin arm | Ready? | Notes |
|---|---|---|---|---|---|
| Uniform random | baseline | `random` | `random_uniform` | yes | |
| Feasible-only random | baseline | random among the designs the CALPHAD screen passes (the problem has no other way to fail) | `random_filtered` (draws kept only if the planner's own models give P(made), P(density bar) and P(crack-free) ≥ 0.5) | twin yes; MS&T new, a few lines | the two levels' versions differ, since only the twin has failures to filter |
| Tiered CALPHAD screening | baseline | `tiered_lib.py` (PR 656) | `tiered` | needs a round 8 check | **fix first:** the plain funnel's copper proxy reads the truth's own coefficients (`twin/policies.py`, `TieredMis`'s docstring). Use a proxy not taken from the truth (`tiered_mis`'s lognormal error, or published coefficients) |
| Researcher-led campaign | baseline | new: one factor at a time from the best known alloy, with the screen (round 6g's rules without time) | `expert` (round 6g: known systems first, one factor at a time, the screen, batches at the weekly meeting, `decide_h` hours a composition) | needs a round 8 check | its decision time is the lab's; see section 3 |
| Standard BO | **primary** | Ax (`ax_standard_bo.py`, PR 656) | `gpbo7` | yes | always kept |
| Standard BO, calibrated | ablation | not applicable (no noise to calibrate) | `gpbo7_cal` (fully Bayesian porosity) | yes | |
| Standard BO, score only | ablation | not applicable (one objective, no constraints: the same as standard BO) | `gpbo7_score` | yes | |
| Standard BO, EI | ablation | plain EI (`ei`) | `gpbo7_ei` | yes | |
| SAASBO | method | new: BoTorch's SAAS GP with qLogNEI | `saasbo7` | conventional yes; automated needs a price decision | automated: about 67 CPU-h a run for one year (estimated), about 2,500 for two |
| BOFN with powder reuse | method | `bofn_reuse.py` (PR 656) | `bofn7` | yes | |
| BOFN without powder reuse | ablation | `eifn` (full pipeline) | `bofn7` with `REUSE` off (a new arm name) | a small change | |
| pKGFN, the authors' `partial_kgfn` | method | `pkgfn_authors.py` (PR 656: their commit 501924b, search cut to 2 restarts and 16 raw samples) | an adapter through `propose(view, n_free)` | MS&T yes (slow); twin new | **cannot run fairly or affordably in the automated lab as it is** (below) |
| pKGFN, the twin's own | stand-in | the talk's pKGFN (`run_pkgfn`, PR 652's search) | `pkgfn3_ga` | needs a round 8 check | not the authors' method; labeled as such everywhere |

**The authors' pKGFN.** Two problems, each with a price:

- *Affordable?* On the MS&T problem it took about 326 CPU s a step with its search cut down, so 14–44 CPU-h a run;
  at the authors' own settings at least 310 CPU-h a run (PR 656). In the twin a step grows with the data. Priced at
  the twin's decision rates and BOFN's growth, a year costs about **730 CPU-h a run in the automated lab** (16 seeds:
  about 11,600) and **about 13 in the conventional lab** (32 seeds: about 400); five conventional years about 800 a
  run. At the authors' own search, ten times that.
- *Fair?* PR 656 found its Monte Carlo knowledge gradient is mostly an offset shared by every candidate. Divided by
  costs that span 1:250, it favors the $10 CALPHAD step. Run it as published, and once more with the offset removed
  (the current best computed on the same fantasy draws), marked as our change.

So the plan runs it at the MS&T level (60 runs, 850–2,700 CPU-h on ORC), and in the twin's conventional lab for year
1. In the automated lab it stays priced but unrun, unless the MS&T level shows it competitive. The twin's own
`pkgfn3_ga` stands in there, labeled as a different implementation.

## 3. Lab against planner

The four combinations, at the same seeds:

| | Researcher-led (`expert`) | AI-planned (`gpbo7`, part 2's recommendation rule) |
|---|---|---|
| **Conventional lab** | today's practice | the planner alone |
| **Automated lab** | the lab alone | both |

**Decision time counts on both sides.** The researchers choose new compositions at the weekly meeting, at most a batch
at a time, and each takes `decide_h` working hours before it is released (round 6g). The AI's computing is charged as
simulated time before its actions start: every fit and acquisition at `think6`'s size laws on the reference machine (one
core of a hosted runner), whatever machine runs the twin (round 6f). Researchers work office hours; the AI computes
around the clock. That difference is real and stays.

Reported: the best alloy and the recommended alloy against days and dollars, and the days and dollars to each seed's
targets (T1, the best known alloy; T2, halfway from it to the oracle). The conventional lab runs five years, since it
takes about that long to run as many tensile tests as the automated lab runs in one (about 400; section 9). The
contrasts: the lab alone, the planner alone, both, and their interaction.

Mock-up from the pilot (the AI-planned column only; the pilot ran no researcher-led planner):

![four-way mock-up](fig_mock_fourway606.png)

## 4. The screen right, half right and wrong

- **MS&T level:** κ = 0, 0.5 and 1 already make the screen right, half right and wrong (the truth's freezing range is
  f(1 − 0.85κ g/(g + 0.12)); the screen sees only f). At κ = 1 the best design the screen passes reaches 63.5 % of the
  optimum. Every method, 20 seeds at each κ.
- **Twin:** a new switch for the open CALPHAD node's gate quantities (Kou's index, liquidus, freezing range, β):
  *right*, the truth's own values; *the pilot's node*, as now; *wrong*, a systematic error that fails the truly best
  region. Stage 0 measures what share of each seed's truly top-decile designs the pilot's node passes, which says
  whether it is the "half right" case or needs one made. The screen drives `tiered` and `expert`, and copper's
  liquidus cap in every planner, so the right and wrong cases run for `tiered`, `expert`, `gpbo7` and
  `random_uniform` (the references).

## 5. Fairness

The same for every method:

- **start data:** the lab's old start (the reference alloys and the prior data every arm began with in the pilot);
- **search limits:** `acqopt.Domain` (every element's bounds, the 0.05 wt% floor, the element counts, the caps and
  copper's rules, every process setting's limits). Stage 0 checks that `tiered`'s and `expert`'s candidates lie
  inside it;
- **information:** the lab's own readings, as `view` gives them. Network methods use intermediate readings (powder,
  density) that the others ignore but could read;
- **seeds:** paired; one seed is one truth and one lab's randomness for every method;
- **thinking time:** section 3's rule;
- **recommendation:** part 2's rule, for every method at every date;
- **what nobody sees:** no planner reads the truth, the oracle or a hidden value. The truth is read only to score.
  Stage 0 adds a test that fails if any planner's inputs hold a truth field, and fixes `tiered`'s copper proxy.

Differences that remain, stated in every report:

- random search and the screen don't learn from the start data;
- the researchers' time is office hours, the AI's is around the clock;
- the authors' pKGFN searches with 2 restarts and 16 raw samples, against their 70 and 700;
- the pilot ran on seven CPU models, and its runs are not bit-reproducible across them (the portable pin is applied
  after numpy is imported in `pilot606.py`; stage 0 moves it first);
- SAASBO and the authors' pKGFN may be missing from the automated lab's later years, for cost.

## 6. Measures, fixed before the benchmark runs

**Primary measure: B**, the true utility of the best new alloy each method has tested by day 365, in each lab. A run
that tests no new alloy scores 0. B measures the search, which is where the methods differ, and it is what the talk's
figure plots (the best so far against spend). It is also the steadiest measure in the pilot (section 7). At the MS&T
level the same measure is the best design found within the $100k.

**Key secondary measure: R**, the true utility of the alloy each method recommends at day 365, under part 2's rule
(V1 + V2 + V3; [`../results/noise/noise606.md`](../results/noise/noise606.md)). A date with no recommendation scores
0. R is what a lab would actually hand over, so it is reported next to B everywhere, with the same comparisons and the
same correction as a family of its own. Under part 2's rule it is nearly as steady as B in the automated lab, but not
in the conventional lab, where after a year's ~50 tests most arms still recommend a truly failing alloy in 1 or 2 of
8 runs (section 7).

**The main comparisons**, each paired by seed and named now (B at day 365):

1. and 2. BOFN with powder reuse against standard BO, in each lab (the talk's claim);
3. and 4. standard BO against the researcher-led campaign, in each lab;
5. and 6. standard BO against feasible-only random, in each lab (does modeling beat a smart random search?);
7. the automated lab with standard BO against the conventional lab with researchers (the lab's case).

That is seven comparisons. Each gets a Holm-adjusted p-value at a 10 % family-wise level and a simultaneous 90 %
interval (Bonferroni: 98.6 % each).

**Everything else is exploratory**, reported with plain 90 % paired intervals and labeled exploratory:

- B and R at the longer horizons (the conventional lab's day 1,826, the automated lab's day 730);
- the best and recommended alloys against days and dollars;
- days and dollars to T1 and T2, counting runs that never get there (restricted mean to the horizon, and the share
  that got there);
- the share of recommendations that truly fail;
- calibration (stated against actual pass rate);
- the ablations, the screen cases, copper, and every other method pair.

## 7. Seeds

From the pilot's spread ([`seeds606.py`](seeds606.py) → [`seeds606.md`](seeds606.md)): the paired sd of each measure
between arms in each lab (every pair of arms but `random_uniform`), and the smallest paired difference detectable at
80 % power. "Main" is after the Bonferroni correction over the seven main comparisons at a 10 % family-wise level;
Holm is never less powerful. The lab-against-lab row is the automated against the conventional lab's `gpbo7`, the
nearest the pilot has to comparison 7.

| Measure | Lab | Paired sd | 16 seeds: unadjusted / main | 24 seeds | 32 seeds |
|---|---|---|---|---|---|
| **B** | automated | 0.029 | 0.021 / **0.026** | 0.017 / 0.021 | 0.015 / 0.017 |
| **B** | conventional | 0.155 | 0.116 / 0.142 | 0.092 / 0.111 | 0.079 / **0.095** |
| **B** | lab against lab | 0.063 | 0.047 / **0.058** | 0.038 / 0.045 | 0.032 / 0.039 |
| R, part 2's rule | automated | 0.049 | 0.037 / **0.045** | 0.029 / 0.035 | 0.025 / 0.030 |
| R, part 2's rule | conventional | 0.372 | 0.279 / 0.341 | 0.222 / 0.267 | 0.190 / 0.227 |
| R, the pilot's recorded rule | automated | 0.404 | 0.302 / 0.370 | 0.241 / 0.290 | 0.206 / 0.247 |
| R, the pilot's recorded rule | conventional | 0.387 | 0.290 / 0.355 | 0.231 / 0.279 | 0.198 / 0.237 |

For scale, the pilot's own paired differences in B (8 seeds, 90 % t-interval): in the automated lab `bofn7` minus
`gpbo7` +0.001 [−0.006, +0.008] and `gpbo7` minus `random_filtered` +0.059 [+0.037, +0.081]; in the conventional lab
−0.043 [−0.080, −0.005] and +0.131 [+0.042, +0.219].

**Recommended: 16 seeds in the automated lab and 32 in the conventional lab.** Seeds 0–15 run in both labs, so
comparison 7 pairs 16; seeds 16–31 run in the conventional lab only.

- **The automated lab:** 16 seeds detect a difference of 0.026 in B after the correction, and 0.045 in R. That is
  enough to settle the main comparisons, including "no real difference".
- **The conventional lab:** B varies five times as much, since a year there is only about 50 tests. 32 seeds detect
  0.095 after the correction, about the size of the pilot's `gpbo7` against `random_filtered` gap. The 16 extra seeds
  cost about 290 CPU-h, since a conventional year is cheap (stage 2b, section 9). The longer horizons keep 16 seeds.
- **Part 2's rule is what makes R usable.** Under the pilot's recorded rule, R's paired sd is 0.40 in the automated
  lab, so 16 seeds would detect only 0.37. Under part 2's rule no automated run but uniform random's recommends a
  truly failing alloy at day 365, and the sd falls to 0.049. The conventional lab's barely falls (0.387 to 0.372): most
  of its arms still recommend a truly failing alloy in 1 or 2 of 8 runs, with about 50 tests in the year to go on.
- **R as the primary measure instead** would work in the automated lab at 16 seeds (0.045 after the correction). In
  the conventional lab at year 1 even 32 seeds detect only 0.23, so its R comparisons would have to be judged at year 5
  (stage 3). R's spread there is unknown until stage 3's first seeds report.

## 8. Checks on the methods

Run on saved states (checkpoints at days 120, 240 and 365 for 2 seeds of every arm), so they change no run:

- **Acquisition search quality:** each saved decision searched again with ten times the restarts and raw samples.
  Report the gap between the planner's pick and the best found, and how often it is within 1 %.
- **Parity plots:** leave-one-out, and leave-one-group-out with a group being every build of one alloy. For each
  model (yield strength, elongation, porosity, crack) at days 120, 240 and 365: predicted against measured, the 90 %
  interval's coverage, and the log predictive density. Round 8's next-30-day check (`calib/calib606.md`) is the
  pattern.
- **Feature importances** at the same days: inverse ARD lengthscales per input and model, and permutation importance
  on the held-out predictions. For SAASBO, the posterior of its inverse lengthscales; for BOFN, per node.

**Tried on the pilot's saved data** ([`checks/checks606.md`](checks/checks606.md)): the parity and importance checks
on the recommendation's models, for every finished run at days 120, 240 and 365. Against the lab's readings every
model is calibrated by day 365: its 90 % intervals hold 0.88–0.95 of held-out readings. Against the truth, the crack
model is not. For an unseen alloy only 51 % of true crack densities fall inside its 90 % interval at day 365 in the
automated lab, because the readings miss sparse cracks. Part 2's crack model brings that to 83 %. So the benchmark
reports each model's held-out calibration against the truth as well as against the readings.

![held-out calibration, pilot](checks/fig_checks_calibration606.png)

## 9. Costs

### A run, by method, lab and horizon

From the pilot's measured CPU. Year 1 is measured where the pilot ran the arm. Years 2–5 are projected: a decision's
CPU grows with the data as a fitted power law, and the lab keeps its year-end pace and decision rate. A method the
pilot didn't run is estimated from the stated basis. Each run holds both alloys. The full table, with the exponent's
90 % range and where each run would go, is [`costs606.md`](costs606.md).

| Method | Automated lab: 1 year | 2 years | 3 years | 5 years | Conventional lab: 1 year | 3 years | 5 years |
|---|---|---|---|---|---|---|---|
| uniform random | 0.2 | 0.4 | 0.6 | 1.2 | 0.2 | 0.5 | 0.7 |
| feasible-only random | 0.6 | 2.6 | 5.2 | 12 | 0.3 | 0.8 | 1.2 |
| tiered CALPHAD screening \* | 0.3 | 0.6 | 1.0 | 1.7 | 0.2 | 0.7 | 1.1 |
| researcher-led campaign \* | 0.2 | 0.3 | 0.5 | 0.8 | 0.2 | 0.5 | 0.8 |
| **standard BO** | 3.5 | 121 | 581 | 3,438 | 0.3 | 5.8 | 31 |
| standard BO, calibrated | 33 | 1,273 | 6,331 | 38,848 | 0.7 | 26 | 144 |
| standard BO, score only | 1.1 | 20 | 76 | 343 | 0.2 | 1.6 | 5.5 |
| standard BO, EI | 0.9 | 7.7 | 21 | 68 | 0.3 | 2.0 | 5.6 |
| SAASBO (automated \*) | 67 | 2,546 | 12,662 | 77,695 | 1.2 | 60 | 337 |
| BOFN with powder reuse | 24 | 634 | 2,615 | 12,898 | 0.6 | 18 | 81 |
| BOFN without powder reuse \* | 24 | 634 | 2,615 | 12,898 | 0.6 | 18 | 81 |
| pKGFN, the twin's own \* | 36 | 951 | 3,923 | 19,347 | 0.7 | 21 | 98 |
| pKGFN, the authors' \* | 728 | 10,781 | 38,682 | 172,444 | 13 | 191 | 796 |

CPU-hours a run (mean over seeds). \* estimated, not run in the pilot (basis in [`costs606.md`](costs606.md)). The
uncertainty is in the exponent: at the high end of its 90 % interval, automated `gpbo7_cal` costs about 10,000 CPU-h a
run for 3 years and 73,000 for 5.

![cost figure](fig_cost_decision606.png)

**What drives it.** In the automated lab a decision's CPU grows about as the square of the aluminum tests so far
(fitted exponents: `gpbo7_cal` 2.0, `gpbo7` 1.95, `bofn7` 1.6, `gpbo7_score` 1.5, `gpbo7_ei` 1.0). The lab adds about
3 tests a day, so by year 3 it has about 2,500 and by year 5 about 4,500. A single simulated day of `gpbo7_cal` would
then take about 22 CPU-h at year 3 and 72 at year 5. A pilot job stops only at a day's boundary, so such days can't run
on hosted runners as the code stands. The conventional lab runs about 50 tensile tests in year 1 and about 95 a year
after that, and stays cheap.

**Before the pilot** the projections were 3.4 CPU-h for a year of automated `gpbo7_cal` and 6.3 for `bofn7`. The
pilot measured 33.5 and 23.9.

### Stages, each useful alone

Each stage is worth having even if the next is never approved. Twin runs in a later stage carry on from the
previous stage's day-365 checkpoints, so a longer horizon costs only its extra years.

| Stage | What | Why it stands alone | CPU-h (recommended) | Where |
|---|---|---|---|---|
| **0. Prepare** | Part 2's rule in `confirm606` for every arm, with a test that it reproduces the replay's picks. The new arms (`tiered` with a proxy not taken from the truth, `expert`, `bofn7` without reuse, `pkgfn3_ga`, the authors' pKGFN adapter), each checked on round 8's engine. The screen switch, and a measurement of the pilot's node. The no-truth test. The portable pin moved before numpy. Checkpoints at days 120/240/365. A one-seed smoke year of each new arm. Any cost cut below, verified | the improved rule can re-score the pilot at once; the leak test and arm checks are needed whatever is run | about 200 (smoke years and the cost-cut check) | hosted, and ORC for the slow smoke years |
| **1. MS&T level** | Every method that runs there, 20 seeds, κ = 0, 0.5 and 1, $100k: the talk's figure with paired intervals | the like-for-like successor of the talk's figure, in a day | about 85, plus the authors' pKGFN about 1,740 (850–2,700) | hosted; the authors' pKGFN on ORC |
| **2. Twin, year 1** | Both labs, every method but the authors' pKGFN in the automated lab, 16 seeds; 2b: 16 more seeds in the conventional lab (section 7) | the main twin comparisons, and the four-way at day 365 | 3,630 (2b: 290) | hosted 690, ORC 2,940 |
| **3. Conventional lab to year 5** | Every method but the authors' pKGFN to day 1,826, the ablations to day 1,095 | the conventional lab's own answer, and the four-way on days to target | 9,490 | mostly ORC |
| **4. Automated lab to year 2** | The planners that can: random, tiered, researcher-led, `gpbo7`, `gpbo7_score`, `gpbo7_ei` | whether the ranking holds as the data doubles | 2,330 | mostly ORC |
| **5. The screen right and wrong** | `tiered`, `expert`, `gpbo7`, `random_uniform`; year 1 automated, year 5 conventional | question 3 in the twin | 1,210 | mostly ORC |
| *not planned* | The slow planners past year 1 in the automated lab, as they are | | 2 years for 16 seeds: `gpbo7_cal` 20,000, `bofn7` 10,000, `pkgfn3_ga` 15,000, `saasbo7` 41,000 | ORC, and only after a cost cut |

The longest single run sets the wall-clock: a five-year conventional `saasbo7` run is about 340 CPU-h, two weeks
on one core. An automated year of `gpbo7_cal` is 17–60 CPU-h.

### Totals

| Version | What | CPU-h | Hosted | ORC |
|---|---|---|---|---|
| **Recommended** | stages 0–5 as above: 16 seeds, and 32 in the conventional lab's year 1 | **about 18,700** (twin 16,700; MS&T 85 + 1,740; stage 0 about 200) | about 1,600 | about 17,100 |
| **Cheaper** | stage 0; the MS&T level with a 3-seed spot check of the authors' pKGFN at κ = 1; the twin's core methods (both random arms, tiered, researcher-led, `gpbo7`, SAASBO, BOFN with reuse) for year 1 in both labs (16 seeds, 32 in the conventional lab) and to year 3 in the conventional lab (16 seeds); no ablations or screen cases in the twin | **about 3,300** (twin 2,950; MS&T 85 + 90; stage 0 about 200) | about 700 | about 2,600 |

The cheaper version's ORC share is mostly automated SAASBO in year 1 (about 67 CPU-h a run, estimated, since the
pilot didn't run it there), then automated `bofn7` (24 a run) and conventional SAASBO to year 3 (60 a run). The
pilot's longest run, 60 CPU-h, ran on hosted runners by chaining jobs, so most of this could run without ORC. It is
slow to shepherd, though.

### Cutting the slow planners' cost without changing their picks

What a decision costs in the automated lab at year end, from the pilot's counters: `gpbo7_cal` about 1,900 CPU s
(n 400–600, 1.1 decisions a day), `bofn7` about 900, `gpbo7` about 200. The NUTS refits are probably a small part:
`gpbo7_cal` refits under once a day, and a fit took 27 CPU s at the calibration windows' sizes (README section 3).
Most of it is the acquisition over the data, which for `gpbo7_cal` runs over 16 draws. A profile of a saved day-300
state would settle it, and is stage 0's first step. The
confirmation and recommendation hooks are under 0.15 CPU-h a run.

**Cuts that keep the picks, and how to check each:**

1. **Four runs to a hosted job.** The pilot ran one single-threaded run on each 4-vCPU runner. Packing four (two for
   the 8 GB arms) quarters the jobs and the wall time, though not the CPU-h. *Check:* the rows are bit-identical to
   one-run jobs on the same CPU model (round 6's reproducibility standard).
2. **Reuse work within a decision.** Each decision's three picks and restarts can share the baseline posterior and its
   Cholesky factor. `bofn7` retried powder reuse 8,578 times by day 365 in one run. If each retry recomputes the
   network's posterior, caching it is exact. *Check:* profile a day-300 checkpoint first, then require the decision logs
   to be bit-identical over a full year for 2 seeds of each slow arm.
3. **Exact in algebra, different in round-off.** For example, rank-k Cholesky updates in place of rebuilding the GP on
   new rows between refits, more threads per run, or faster CPUs. These are the same picks up to round-off, the class of
   difference the pilot already has across its seven CPU models. *Check:* the picks match for at least the first 20
   decisions on 2 seeds (step 1's restart test matched 21), and over 8 seeds R and B are equivalent within a margin set
   in advance (±0.03 in B by a paired two one-sided test at 90 %).

**Cuts that change the picks are new methods, not savings.** Examples: a cap on the GP's rows, a sparse GP, fewer NUTS
draws, fewer restarts. Each must be named, validated against the exact planner over year 1 (paired, 8 seeds), and
used only for later years, labeled. A cap at 500 rows is the main lever. It holds a decision's cost near year 1's
end, so five automated years of `gpbo7_cal` would cost about 1,200 CPU-h a run instead of 39,000, `bofn7` about 590
instead of 12,900, and `gpbo7` about 130 instead of 3,400 (`cost_plan606.py`, `y5_h_cap500`).

## 10. Figures

The headline figure, mocked up from the pilot: the best alloy against spend for every pilot arm, with 90 % bands (the
benchmark adds the missing methods, 16+ seeds and the longer horizons):

![best against spend mock-up](fig_mock_spend606.png)

The lab-against-planner figure is in section 3.

## 11. What needs approval

Sterling's decisions, each separate:

1. The method list and roles (section 2), including leaving the authors' pKGFN out of the automated lab, and
   running SAASBO there for year 1 (about 67 CPU-h a run, estimated).
2. The primary measure (B), the key secondary (R under part 2's rule) and the seven main comparisons (section 6), and
   the seeds: 16 in the automated lab, 32 in the conventional lab's year 1 (section 7). Or R as the primary measure,
   with the conventional lab's R comparisons judged at year 5 (section 7 gives its power).
3. The horizons: year 1 for both labs, year 5 for the conventional lab, year 2 for the automated lab's cheaper
   planners.
4. Which version: recommended (about 18,700 CPU-h, mostly ORC) or cheaper (about 3,300).
5. Whether to try the cost cuts in stage 0, and whether a capped GP may be used past year 1 in the automated lab.
6. Then each stage's launch, one at a time. This session launched nothing.

## 12. In plain language

We want to know three things: which ways of choosing the next experiment find better alloys for the money and the
time; how much of the gain comes from the automated lab itself rather than from the AI; and whether the answers hold
when the computer screen that filters alloys is wrong. The plan runs every method many times, with the same start
data and the same rules, on two simulated problems: the simple one from the MS&T talk and the full twin of both labs.
We fix in advance which number counts most (the best alloy found within a year) and which seven comparisons we test,
so the results can't be picked after the fact. It costs about 18,700 CPU-hours, mostly on ORC, in stages that are
each worth having on their own, and nothing runs until Sterling approves each stage.
