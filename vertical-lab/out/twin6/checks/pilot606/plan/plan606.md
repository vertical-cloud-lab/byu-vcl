# PR 606: the full benchmark, a plan for approval

**This is a plan for Sterling to approve, not a launch.** Every stage below needs his go-ahead before any hosted or
ORC job starts. Everything is simulated.

> **Changed on 2026-12-31, after seeing the pilot.** On 2026-12-30 Sterling approved two changes to this plan, stage 0,
> and the fast part of stage 1 (the MS&T level without the authors' pKGFN), about 285 CPU-h on GitHub-hosted runners.
> He has approved nothing else. The changes, each marked where it is made:
>
> 1. **Noise inside the planners** (section 2, *Noise inside the planners*). Every model-based planner now chooses
>    what to build with part 2's crack model (the nine cubes' mean, with each build's own noise) and judges
>    feasibility for a new build's scatter. The pilot's version stays as a labeled ablation.
> 2. **Days and dollars to a fixed target as the primary measure** (sections 6 and 7). The target is T90, 90 % of
>    each seed's oracle, and B and R become companions. The pilot says days and dollars don't separate the three
>    leading planners in the automated lab either, and they are noisier than B. Seeds were re-estimated: 32 in the
>    automated lab for the four methods in the main comparisons.
> 3. **Stage 0 and the MS&T level** (section 9, *Stage 0, 2026-12-31* and *The MS&T level, 2026-12-31*): what ran,
>    what it cost, and what is left for hosted runners, with the workflow inputs.
> 4. **New prices** (section 9, *Totals*): stage 2, and the recommended and cheaper versions.
> 5. **Decision 10, made on 2026-12-31 before `new_arms` and `screen` ran** (sections 2, 4, 5, 9 and 11). The
>    funnel's proxy is fitted to the start data, and the default wrong screen is a milder one; the old wrong screen is
>    now the extreme case. *Corrected in the evening:* Sterling didn't decide these. Claude Code requested both in
>    [the PR thread](https://github.com/vertical-cloud-lab/byu-vcl/pull/606#issuecomment-8244897489), and they are choices he can still change (section 11, item 10).
>
> 6. **Stage 0's faults fixed and stage 2 re-priced, 2026-12-31, after stage 0 and the MS&T level ran** (section 9,
>    *Re-priced from stage 0*; [`../stage0/faults/faults_s0.md`](../stage0/faults/faults_s0.md)). Stage 2 is now about
>    1,776 CPU-h in full (896 to 3,415) or 1,094 cheaper (530 to 1,748), from stage 0's measured CPU, with the
>    authors' pKGFN on a line of its own; most of it is extrapolated past day 240. About 170 of the 285 approved
>    CPU-hours are used counting the runs' CPU, about 185 counting the hosted runners' time. *(Superseded by 7.)*
> 7. **Stage 2 re-priced again, 2026-12-31, evening, after the checks of the fixes** (section 9, *Re-priced again*).
>    A full automated year, one seed each, replaced the extrapolation: stage 2 is now about 1,351 CPU-h in full (719
>    to 2,935) or 808 cheaper (454 to 1,384). All of it can run on GitHub-hosted runners, with no ORC, in about a
>    week (full) or 3 to 4 days (cheaper) at 20 to 40 jobs at once. About 193 of the 285 approved CPU-hours are used
>    counting the runs' CPU, at least about 221 counting the hosted runners' time (this session's runner included). Stage 2's workflow and job list are
>    ready ([`../stage2/`](../stage2/README.md)) and not started.
>
> Before these changes, sections 6 and 7 were as in commit `633ce6f`.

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
- **How it's judged** (changed on 2026-12-31). The primary measure is the days and the dollars each method takes to
  reach a fixed target, T90 (90 % of each seed's best possible alloy), scored on the truth, with runs that never reach
  it counted. B, the best alloy by day 365, and R, the recommended alloy under part 2's rule, are companions. The
  comparisons are named in advance (section 6), with a correction for testing several things at once. Everything else
  is labeled exploratory.
- **Seeds** (changed on 2026-12-31). 32 in the automated lab for the four methods in the main comparisons and 16 for
  the rest; 32 in the conventional lab, where a year is only about 50 tests. Days and dollars to T90 are noisier than
  B (section 7).
- **Cost** (changed again on the evening of 2026-12-31). Stage 2, year 1 in both labs with every method but the
  authors' pKGFN, is about 1,351 CPU-hours (719 to 2,935), or 808 (454 to 1,384) for the core methods. All of it can
  run on GitHub-hosted runners in about a week, or 3 to 4 days. The stages after it are still at the pilot's prices,
  about 13,000, mostly on ORC. The whole benchmark comes to about 16,800 as recommended, or about 2,500 for a cheaper
  core (section 11, item 4). It comes in stages, each useful alone, and each launched only with Sterling's approval.
  Two things are priced but not planned: the slow planners beyond year 1 in the automated lab, and the authors'
  pKGFN in the automated lab, about 730 CPU-hours a run for one year (estimated from PR 656's step time).
- **Stage 0 and the MS&T level** (approved 2026-12-30, run 2026-12-31, section 9): the planners now use the noise
  fixes inside their own choices; a test fails if a planner holds the truth or calls it while deciding (section 9
  says what it can't see); the new methods are in; a speed cut makes the slowest planner's late decisions many times
  cheaper (about 27 times at day 359, against an estimate of the uncut decision) and kept every pick it was checked
  on; and the pilot's stuck run is finished: carried on with the cut, it reached day 365, so the pilot has all 120 runs.
  At the MS&T level (all 600 runs; BOFN with powder reuse against standard BO on 20 paired seeds at each κ), BOFN
  reaches 90 % of the optimum for $29.4k, $20.7k and $26.2k less at κ = 0, 0.5 and 1 (exploratory, since that measure
  was chosen after some runs were seen); at $100k and κ = 1 the means match the talk and PR 656 (90 against 83 %), but
  the paired gap, 7.0 points (-2.1 to 16.1), is not clear of zero.
  The rest runs on hosted runners from two workflow files, with their inputs given below. An independent review's findings, and what changed for them, are in section 9.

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
| Feasible-only random | baseline | random among the designs the CALPHAD screen passes (the only check before building; density also depends on laser settings the screen doesn't see) | `random_filtered` (draws kept only if the planner's own models give P(made), P(density bar) and P(crack-free) ≥ 0.5) | twin yes; MS&T new, a few lines | the two levels' versions differ, since only the twin has failures to filter |
| Tiered CALPHAD screening | baseline | `tiered_lib.py` (PR 656) | `tiered` | needs a round 8 check | **fix first:** the plain funnel's copper proxy reads the truth's own coefficients (`twin/policies.py`, `TieredMis`'s docstring). Use a proxy not taken from the truth (`tiered_mis`'s lognormal error, or published coefficients). *2026-12-31:* stage 0 took the lognormal error, which is still centered on the truth (review 2; section 5's differences and decision 10). *2026-12-31, decision 10 (requested by Claude Code in the PR thread; Sterling's to change, section 11):* fitted instead to the lab's own readings of the old start, which rarely support a fit ([`../stage0/proxy/proxy_s0.md`](../stage0/proxy/proxy_s0.md)); the lognormal version stays only as the labeled upper bound `tiered_knowstruth` |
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

### Noise inside the planners

**Changed on 2026-12-31, after seeing the pilot (Sterling's change 1).** In the pilot every planner chose what to build
with the one-cube crack model, and part 2's noise fixes ([`../results/noise/noise606.md`](../results/noise/noise606.md))
reached only the lab's final recommendation. Now every model-based planner uses them inside its own models and
acquisition ([`twin/opt/noisefix606.py`](../../../../../twin/opt/noisefix606.py), whose docstring has the details):

- **V2, the nine cubes:** one crack row a build, the log of the mean of its nine cubes' readings, not the bars cube
  alone. The lab's own pass of a build reads the same mean.
- **V3, each build's own noise:** each crack row carries the known variance of its mean, from its nine replicates,
  and the model learns an extra noise on top (the scatter between builds).
- **V1, a new build's scatter in feasibility:** the density bar and the crack rule are applied to what a *new build*
  would measure, the model's latent sample plus a draw of its noise, not to the latent mean.

| Arm | Crack model | How its acquisition treats the noise |
|---|---|---|
| `gpbo7`, `gpbo7_ei` | V2 + V3 | qLogNEI (`gpbo7_ei`: qLogEI at the best measured utility), BoTorch's own, with V1 in its two constraints. qLogNEI's baseline is the noisy incumbents, as built in |
| `gpbo7_cal` | V2 + V3 | as `gpbo7`, with each NUTS draw's own porosity noise in V1 |
| `saasbo7` | V2, with SAAS's own learned noise | BoTorch's fully Bayesian SAAS GP takes a learned noise or a fixed one, not both, so it gets no V3; V1 with each draw's noise |
| `gpbo7_score` | none (one GP of the score) | V2 in the score it models (a build passes on its nine-cube mean); V1 and V3 don't apply |
| `bofn7`, `bofn7_noreuse` | the crack node V2 + V3 | the network's qLogNEI with V1 on the porosity and crack nodes; reprints valued by the same acquisition |
| `random_filtered` | V2 + V3 | its filter keeps a draw if the chance a new build is made, dense and crack-free is at least 0.5 each (V1: the predictive probability) |
| `random_uniform`, `tiered`, `expert` | no models | unchanged |
| `pkgfn3_ga` | its own GP code: one learned noise per node, not part 2's crack model | its own network KG on the latent posterior; stage 0 did not change it (section 9, *Stage 0*) |

Copper takes V1 only (each of its deposit's blocks is already a row). **Built-ins first:** BoTorch's
`FixedNoiseGaussianLikelihood` (with `learn_additional_noise`) for V3, and its qLogNEI/qLogEI and constraint
handling. Two custom pieces, one line of reason each: BoTorch 0.18 has no heteroskedastic GP, so the likelihood is
built by hand and handed to `SingleTaskGP`; and `posterior(X, observation_noise=True)` can't add noise to some outputs
of a model list and not others (the utility's outputs must stay latent), so V1's noise draws are added inside the
constraints, from fixed seeded draws shared by every candidate, as BoTorch's base samples are (since the review of
2026-12-31, a candidate's draws are independent of the baseline points' draws; they had shared the first point's).

What V1 does to each bar (from the review): for porosity, a new build's scatter is the model's whole noise; for
crack, only the learned extra between builds (median sd about 0.11 on the log scale), since a build's own reading
noise is in V3 and the lab now passes a build on its nine cubes' mean. So V1 widens porosity's feasibility more than
crack's.

**The pilot's version stays as a labeled ablation:** `pilot606.py ... noise=pilot` (run names `_pn`). Stage 0's
paired check runs both versions under part 2's recommendation rule, so they differ only in the planners' noise
handling. Each build's nine cubes' own print settings are now saved in the trace (`all_params`), so all nine can be
used for porosity later. The lab's recommendation uses part 2's rule (V1 + V2 + V3) in both versions.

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
  f(1 − 0.85κ g/(g + 0.12)); the screen sees only f). At κ = 1 the best design the screen passes reaches 70.3 % of the
  optimum, and the tiered funnel's shortlist 63.5 % (this line said 63.5 % for the screen until review 2 corrected it
  on 2026-12-31; `../msnt/analysis/screen_cap606.txt`). Every method, 20 seeds at each κ. Measured the twin's way
  (2026-12-31, [`../stage0/arms/wrong_s0.md`](../stage0/arms/wrong_s0.md)), the level's screen passes 37 %, 9 % and
  0.1 % of the truly top-decile designs at κ = 0, 0.5 and 1: at κ = 1 it fails essentially all of them, not about
  half as decision 10 below said.
- **Twin:** a switch for the open CALPHAD node's gate quantities (Kou's index, liquidus, freezing range, β):
  - *right*: the truth's own values;
  - *the pilot's node*: as now. It passes 80 % of aluminum's truly top-decile designs and 95 % of copper's
    (`screen_s0.md`), so it is close to right, not half right;
  - *half*: made for that reason. The truth's crack-gate quantities times one factor per alloy, failing about half of
    the truly best designs. It is wrong one way only: it overstates cracking;
  - *wrong*, since decision 10 (2026-12-31): the open node's own errors in the crack-gate quantities times a factor
    (aluminum × 2.71, copper × 15), a database that many times as wrong as the open one. The factor makes it fail
    about half of the truly best designs: 50 % on average, 30–70 % a seed in aluminum and 36–62 % in copper. It was
    chosen from samples of designs without running any planner. Unlike *half*, it is wrong both ways: of what it
    passes, 17 % (aluminum) and 30 % (copper) truly crack;
  - *wrong_extreme*: stage 0's first *wrong*, the truth's quantities reflected about the gate. It passes none of the
    designs with a positive true utility, in all 16 seed × alloy cells (review 2), so `tiered` and `expert` can make
    nothing of value under it. It is kept as the extreme case, and is harsher than the MS&T level's κ = 1 on what it
    leaves: κ = 1 still passes designs at 69 % of the best.

  The screen drives `tiered` and `expert`, and copper's liquidus cap in every planner, so the right and wrong cases
  run for `tiered`, `expert`, `gpbo7` and `random_uniform` (the references). Stage 0's `screen` group runs `tiered`
  under all four (one seed, both labs); stage 5 runs *wrong*, with *wrong_extreme* an unpriced extra.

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
  Stage 0 adds a test that fails if a planner holds a truth field or calls the truth while deciding (section 9 lists
  what it can't see), and, since decision 10, one that fails if a planner's proxy is built from the truth's
  coefficients, with or without noise (`twin/tests/test_proxy_s0.py`). `tiered`'s and `pkgfn3_ga`'s proxy is fitted
  to the start data (below).

Differences that remain, stated in every report:

- `tiered` and `pkgfn3_ga` rank designs by a strength proxy fitted to the lab's own readings of the old start's eight
  designs, which they now make first like the model-based arms (decision 10, 2026-12-31;
  [`../stage0/proxy/proxy_s0.md`](../stage0/proxy/proxy_s0.md)). The start data rarely support a fit: in the pilot's
  `gpbo7` runs at most 3 of the 8 aluminum start designs were read, and only in 5 of 16 lab-seeds. Copper's third
  reading came on day 199–349 in 9 of 16. So for most of the year they rank by the screen alone, in a random order.
  Until decision 10 the proxy was the truth's coefficients times lognormal factors (σ 0.4, median Spearman 0.96 with
  them), a prior no other method got. It is kept only as the labeled upper bound `*_knowstruth`, not scheduled;
- random search doesn't learn from the start data, and the funnel learns only its strength proxy from it;
- the researchers' time is office hours, the AI's is around the clock;
- the authors' pKGFN searches with 2 restarts and 16 raw samples, against their 70 and 700;
- the pilot ran on seven CPU models, and its runs are not bit-reproducible across them (the portable pin is applied
  after numpy is imported in `pilot606.py`; stage 0 moves it first);
- SAASBO and the authors' pKGFN may be missing from the automated lab's later years, for cost.

## 6. Measures, fixed before the benchmark runs

**Changed on 2026-12-31, after seeing the pilot** ([`reach/target606.md`](reach/target606.md)). The primary measure
was B. By day 365 in the automated lab `gpbo7`, `gpbo7_cal` and `bofn7` all have a mean B of about 0.85, so B at one
year can't separate them, and the talk's claim was about reaching a good alloy for less. The target below was fixed
from each seed's oracle and reference alloys before any method's days or dollars were computed.

**The target, T90: 90 % of each seed's oracle** (step 5's, [`../oracle/oracle606.md`](../oracle/oracle606.md); no run
reaches it). It is the same value in both labs and for every method. It is the same share of the best possible alloy
in every seed, and above the best reference alloy in 6 of the pilot's 8. A run reaches T90 with the first new alloy
whose **true** utility, the twin's score of the tested part, is at or above it. The lab's reading never counts: in the
pilot it would have credited 37 of 55 automated runs earlier than the truth did, or with an alloy that never truly
reached T90.

**Primary measures: days and dollars to T90.**

- **Days**: when the result of the test that reached T90 came back. A run that hasn't reached T90 by the horizon scores
  the horizon (the restricted mean).
- **Dollars**: the campaign's direct spend by then (stock, consumables, partners and services, the opening stock
  included; the row's `spend_to_target` definition). A run that hasn't reached T90 by the horizon scores the lab's cap.
  The cap is the largest spend at the horizon among all that lab's runs, every method pooled, rounded up to the next
  $0.1M: in the pilot's year 1, $1.4M automated and $0.3M conventional. (Each run's own spend would make a method that
  spends little and finds nothing look cheap.)
- **Horizons**: day 365 in the automated lab. Day 1,826 in the conventional lab (stage 3): it takes about five years
  to run the automated lab's year of tests (section 3), and in its first year 55 of the pilot's 64 runs never reached
  T90. If stage 3 is not run, comparisons 2, 4 and 6 are judged on B at day 365 instead, and the primary family is the
  seven tests left.
- Reported beside each: the share of runs that reached T90, the median days and dollars, and the share reached
  against days and against dollars.
- **At the MS&T level**, which has no time, the same rule gives the new spend to reach 90 % of the problem's optimum,
  with a run that never gets there within the $100k scoring $100k, and the best design found within the $100k as its
  companion. That level's target was not checked against data here.

**Companions: B and R.** B is the true utility of the best new alloy tested by day 365; a run that tests none scores
0. R is the true utility of the alloy recommended at day 365 under part 2's rule (V1 + V2 + V3;
[`../results/noise/noise606.md`](../results/noise/noise606.md)); a date with no recommendation scores 0. Each is
reported for the same seven comparisons, as a family of its own with the same correction. B is the conventional lab's
measure at year 1, and its main result until stage 3 reports.

**The main comparisons**, each paired by seed:

1. and 2. BOFN with powder reuse against standard BO, in each lab (the talk's claim);
3. and 4. standard BO against the researcher-led campaign, in each lab;
5. and 6. standard BO against feasible-only random, in each lab (does modeling beat a smart random search?);
7. the automated lab with standard BO against the conventional lab with researchers (the lab's case), at day 365 in
   both labs.

Days for all seven and dollars for the six within a lab make 13 tests. Each gets a Holm-adjusted p-value at a 10 %
family-wise level and a simultaneous 90 % interval (Bonferroni: 99.2 % each). Comparison 7's dollars are exploratory:
direct dollars leave out the automated lab's capital, its opening stock (about $470k) is a stocking choice, and the cap
would score a conventional run that misses T90 at more than five times what that lab spends in a year.

**Comparison 1 is also read for equivalence.** In the pilot `bofn7` reached T90 3 days sooner than `gpbo7` on average
(90 % interval: 27 days sooner to 20 days later), for $36k more (−$57k to +$128k). At 32 seeds a paired two one-sided
test at 90 % shows equivalence within ±19 to ±29 days and ±$73k to ±$163k with 80 % power, if the two are truly equal.
Sterling fixes the margins before stage 2; ±30 days and ±$150k would fit.

**Everything else is exploratory**, reported with plain 90 % paired intervals and labeled exploratory:

- days and dollars to T85, T95, T1 (the best reference alloy) and T2 (halfway from T1 to the oracle);
- days and dollars to T90 at the other horizons (the conventional lab's day 365, the automated lab's day 730);
- dollars with the lab's fixed costs (capital, facility, labor), and comparison 7's dollars;
- B and R at the longer horizons, and the best and recommended alloys against days and dollars;
- the share of recommendations that truly fail;
- calibration (stated against actual pass rate);
- the ablations, the screen cases, copper (in the pilot's year, 7 of 55 automated runs and none of 64 conventional runs
  reached T90), and every other method pair.

## 7. Seeds

**Re-estimated on 2026-12-31 for the new measure** ([`reach/target606.py`](reach/target606.py) →
[`reach/target606.md`](reach/target606.md)), the way [`seeds606.py`](seeds606.py) estimated B's: the paired sd in
each lab over every pair of arms but `random_uniform`. The table gives the smallest paired difference detectable at 80
% power. "Corrected" is Bonferroni over the 13 primary tests at a 10 % family-wise level (0.77 % each); for B and R it
is over their own seven (1.43 % each). Holm is never less powerful. The lab-against-lab row is the automated against
the conventional lab's `gpbo7`, the nearest the pilot has to comparison 7.

| Measure | Lab | Paired sd | 16 seeds: unadjusted / corrected | 24 seeds | 32 seeds |
|---|---|---|---|---|---|
| **days to T90** | automated | 53 d | 40 / **53** d | 32 / 41 d | 27 / **35** d |
| **dollars to T90** | automated | $304k | $228k / **$303k** | $182k / $236k | $156k / **$200k** |
| **days to T90** | lab against lab, day 365 | 70 d | 52 / 69 d | 42 / 54 d | 36 / **46** d |
| days to T90, year 1 (too censored) | conventional | 54 d | 41 / 54 d | 32 / 42 d | 28 / 36 d |
| dollars to T90, year 1 (too censored) | conventional | $52k | $39k / $52k | $31k / $40k | $27k / $34k |
| B (companion) | automated | 0.029 | 0.022 / 0.026 | 0.017 / 0.021 | 0.015 / 0.018 |
| B (companion) | conventional | 0.155 | 0.116 / 0.142 | 0.092 / 0.111 | 0.079 / 0.095 |
| B (companion) | lab against lab | 0.063 | 0.047 / 0.058 | 0.038 / 0.045 | 0.032 / 0.039 |
| R, part 2's rule (companion) | automated | 0.049 | 0.037 / 0.045 | 0.029 / 0.035 | 0.025 / 0.030 |
| R, part 2's rule (companion) | conventional | 0.372 | 0.279 / 0.341 | 0.222 / 0.267 | 0.190 / 0.227 |

*Updated on 2026-12-31 with the pilot's 120th run (`vertical_gpbo7_cal_s6`, finished by stage 0): the automated
rows moved by a day or a few thousand dollars at most; the seed counts below don't change.* *2026-12-31, evening:
the pilot's random searches had no mineral-burden cap (fault 2), so the pairs with its `random_filtered` (†, here and
below) compare against an uncapped arm. Stage 2's own 16 seeds re-estimate these spreads.*

For scale, the pilot's own paired differences in days and dollars to T90 (8 seeds, 90 % t-interval):

- automated, `bofn7` minus `gpbo7`: −3 days [−27, +20] and +$36k [−57, +128] (B: +0.001);
- automated, `gpbo7` minus `random_filtered` † (uncapped): −51 days [−85, −18] and −$420k [−675, −165] (B: +0.059);
- lab against lab, `gpbo7`: −68 days [−114, −21] (B: +0.063);
- conventional, year 1: `bofn7` minus `gpbo7` +11 days [−7, +29]; `gpbo7` minus `random_filtered` † −38 days [−85, +9]
  (B: −0.043 and +0.131).

**Recommended: in the automated lab, 32 seeds for the four methods in comparisons 1, 3, 5 and 7, and 16 for the
others. In the conventional lab, 32 seeds at year 1 as before, and 16 to year 5, topped up to 32 if stage 3's first
seeds call for it.**

- **The automated lab.** 32 seeds detect 35 days and $202k after the correction. In the pilot, standard BO beat
  feasible-only random (uncapped †) by 51 days and $420k. Two strong planners vary less (`bofn7` against `gpbo7`: sd 35 days and
  $138k), so between them 32 seeds detect about 23 days and $91k. At 16 seeds the figures are 53 days and $306k. The
  16 extra seeds of standard BO, BOFN, the researchers and feasible-only random cost about 450 CPU-h, mostly
  BOFN's (24 a run, ORC).
- **The conventional lab.** In a year there, days and dollars to T90 are too censored to be primary: only 9 of the
  pilot's 64 runs reached T90, and six of its eight methods did so in at most one of eight runs. So comparisons 2, 4
  and 6 are judged at day 1,826, with stage 3's 16 seeds. The pilot can't estimate the spread there. If the
  conventional lab's fifth year looks like the automated lab's first, as their test counts suggest, 16 seeds would
  detect about 265 days and 32 about 175 (15 % and 10 % of the horizon, as in the automated lab). Re-estimate after
  stage 3's first 16 seeds, from the pooled paired sd, which doesn't say which method leads. If needed, carry seeds
  16–31 of the four methods in comparisons 2, 4 and 6 to year 5: about 1,800 CPU-h more, mostly BOFN's 81 a run. Year
  1 keeps 32 seeds (stage 2b), for B and for comparison 7.
- **The lab against lab.** Comparison 7 pairs 32 seeds: standard BO's 32 in the automated lab against the
  researchers' 32 in the conventional lab's year 1. That detects 46 days after the correction. In the pilot, the
  automated lab's `gpbo7` reached T90 68 days before the conventional lab's.
- **Days and dollars answer the talk's question; they don't buy power.** For every main comparison the pilot can
  stand in for, B needs as few seeds as days or dollars, or fewer. To detect the pilot's own difference at 5 %,
  standard BO against feasible-only random (uncapped †) takes 5 seeds on B against 10 on days and 9 on dollars in the automated
  lab, and 11 against 29 and 18 in the conventional lab's year 1. The lab against lab takes 10 on B and 11 on days.
  **Nor do days and dollars separate the three planners B couldn't**: `bofn7` and `gpbo7_cal` each reached T90 within
  3 days and $36k of `gpbo7` on average. What they add is the answer in days and dollars and, at 32 seeds, equivalence
  within about a month.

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
| uniform random † | 0.2 | 0.4 | 0.6 | 1.2 | 0.2 | 0.5 | 0.7 |
| feasible-only random † | 0.6 | 2.6 | 5.2 | 12 | 0.3 | 0.8 | 1.2 |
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

CPU-hours a run (mean over seeds). \* estimated, not run in the pilot (basis in [`costs606.md`](costs606.md)). †
uncapped: the pilot's random searches had no mineral-burden cap (fault 2; marked 2026-12-31, evening); with the cap,
stage 0's reruns of `random_filtered` cost 1.2 to 1.5 times as much (*Re-priced again* below). The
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
| **0. Prepare** | Part 2's rule in `confirm606` for every arm, with a test that it reproduces the replay's picks. The noise fixes inside the planners (change 1), checked on the pilot's saved data, and a paired check of old against new. The new arms (`tiered` with a proxy no longer the truth's exact one, `expert`, `bofn7` without reuse, `pkgfn3_ga`, the authors' pKGFN adapter), each checked on round 8's engine. The screen switch, and a measurement of the pilot's node. The no-truth test. The portable pin moved before numpy. Checkpoints at days 120/240/365, and saves inside a day. The slow planners' cost cut, verified | the improved rule can re-score the pilot at once; the leak test and arm checks are needed whatever is run | **approved 2026-12-30**, about 200. Run here about 15; the rest about 150 (from the pilot's CPU; up to 270) in `ci/stage0_606.yml` (*Stage 0, 2026-12-31* below) | hosted |
| **1. MS&T level** | Every method that runs there, 20 seeds, κ = 0, 0.5 and 1, $100k: the talk's figure with paired intervals | the like-for-like successor of the talk's figure, in a day | **approved 2026-12-30 without the authors' pKGFN**, about 85. Run here about 7; the rest about 48 in `ci/msnt606.yml`. The authors' pKGFN about 1,740 (850–2,700), not approved | hosted; the authors' pKGFN on ORC |
| **2. Twin, year 1** | Both labs, every method but the authors' pKGFN in the automated lab, 16 seeds; 2b: 16 more seeds in the conventional lab; 2c: 16 more automated seeds for the four methods in the main comparisons (sections 6 and 7, changed on 2026-12-31) | the main twin comparisons, and the four-way at day 365 | **4,076** (2: 3,338; 2b: 288; 2c: 450), from the pilot's CPU, unpinned and without the speed cut (re-priced on 2026-12-31). *Evening of 2026-12-31:* 1,351 (719 to 2,935), 808 cheaper, without the authors' pKGFN (*Re-priced again*) | hosted 754, ORC 3,323; now all hosted |
| **3. Conventional lab to year 5** | Every method but the authors' pKGFN to day 1,826, the ablations to day 1,095 | the conventional lab's own answer, and the four-way on days to target | 9,490 | mostly ORC |
| **4. Automated lab to year 2** | The planners that can: random, tiered, researcher-led, `gpbo7`, `gpbo7_score`, `gpbo7_ei` | whether the ranking holds as the data doubles | 2,330 | mostly ORC |
| **5. The screen right and wrong** | `tiered`, `expert`, `gpbo7`, `random_uniform`; year 1 automated, year 5 conventional | question 3 in the twin | 1,210 | mostly ORC |
| *not planned* | The slow planners past year 1 in the automated lab, as they are | | 2 years for 16 seeds: `gpbo7_cal` 20,000, `bofn7` 10,000, `pkgfn3_ga` 15,000, `saasbo7` 41,000 | ORC, and only after a cost cut |

The longest single run sets the wall-clock: a five-year conventional `saasbo7` run is about 340 CPU-h, two weeks
on one core. An automated year of `gpbo7_cal` is 17–60 CPU-h.

### Totals

*Evening of 2026-12-31:* stage 2 is re-priced at 1,351 CPU-h in full and 808 cheaper, all on hosted runners
(*Re-priced again* below). With the other stages still at the pilot's prices, the totals are about 16,800 and 2,500
(section 11, item 4). The table keeps the pilot's prices.

| Version | What | CPU-h | Hosted | ORC |
|---|---|---|---|---|
| **Recommended** | stages 0–5 as above: 16 seeds, 32 in the conventional lab's year 1 and 32 in the automated lab's year 1 for the four main methods | **about 19,100** (twin 17,110; MS&T 85 + 1,740; stage 0 about 200) | about 1,800 | about 17,350 |
| **Cheaper** | stage 0; the MS&T level with a 3-seed spot check of the authors' pKGFN at κ = 1; the twin's core methods (both random arms, tiered, researcher-led, `gpbo7`, SAASBO, BOFN with reuse) for year 1 in both labs (16 seeds, 32 in the conventional lab, and 32 in the automated lab for the main comparisons' methods) and to year 3 in the conventional lab (16 seeds); no ablations or screen cases in the twin | **about 3,800** (twin 3,398; MS&T 85 + 90; stage 0 about 200) | about 900 | about 2,860 |
| *Priced apart* | 3c: the conventional lab's main comparisons at 32 seeds to year 5, only if stage 3's first 16 seeds call for it (section 7) | 1,811 | 26 | 1,785 |

**Re-priced on 2026-12-31** ([`totals606.py`](totals606.py)). Before, the totals were about 18,700 and 3,300; the
change is the 32 automated seeds for the main comparisons (2c, +450). Three things move these prices, none of them
counted yet:

- **The speed cut** (`fast=1`, *Cutting the slow planners' cost* below) makes a `gpbo7`-family decision at the
  automated lab's year end many times cheaper (about 27 times in the decision timed, against an estimate of the uncut
  one) and kept every pick it was checked on, though mostly on small data. Most of automated `gpbo7_cal`'s and SAASBO's
  CPU is in their last 65 days, so their year-1 runs (33 and an estimated 67 CPU-h each, most of stage 2's ORC share)
  could fall several-fold. Stage 0's `cutcheck` group was to measure it over a whole run before any price counted on it.
  *(2026-12-31: it did so for `gpbo7`, where the cut never engaged, and for `gpbo7_cal` only to day 240; see
  *Re-priced from stage 0*.)*
- **The pin.** These prices are unpinned (the pilot's pin took no effect). A conventional-lab run costs the same
  pinned (measured), but the automated lab's late decisions are large matrix products that run 2 to 5 times slower
  pinned. Stage 2's automated share is about 3,500 of its 4,076 (conventional 576), so pinning it would bring stage 2
  to about 7,600 to 18,000, about 11,000 at 3 times.
- **Packing.** Two runs a 2-core hosted runner keep each run at the pilot's speed; four would inflate each run's CPU
  clock about 1.6-fold through hyper-threading.

The cheaper version's ORC share is mostly automated SAASBO in year 1 (about 67 CPU-h a run, estimated, since the
pilot didn't run it there), then automated `bofn7` (24 a run) and conventional SAASBO to year 3 (60 a run). The
pilot's longest run, 60 CPU-h, ran on hosted runners by chaining jobs, so most of this could run without ORC. It is
slow to shepherd, though.

### Stage 0, 2026-12-31

**Added on 2026-12-31.** Sterling approved stage 0 on 2026-12-30, about 200 CPU-h on hosted runners. What this
session did on its own runner, and what is left for [`ci/stage0_606.yml`](../../../../../ci/stage0_606.yml):

| Item | State | Where |
|---|---|---|
| Part 2's recommendation rule in every arm, and a test that it reproduces the replay's picks | done: 17 of 17 tests pass, the replay's picks on five saved dates | `twin/confirm606.py`, `twin/tests/test_noisefix606.py`, [`../stage0/tests_noisefix606_replay.txt`](../stage0/tests_noisefix606_replay.txt) |
| The noise fixes inside the planners (change 1), the pilot's version kept as an ablation | done; smoke runs of `gpbo7` (both labs), `bofn7`, `random_filtered`, `gpbo7_cal` and `saasbo7` (conventional) ran clean, and each decision log shows the new noise handling | section 2; `twin/opt/noisefix606.py`; [`../stage0/smoke/`](../stage0/smoke/) |
| The new models on the pilot's saved data, 30 days ahead, against the truth | done (below) | [`../stage0/models/models_s0.md`](../stage0/models/models_s0.md) |
| The paired check of old against new | in the workflow: every model-based planner in the conventional lab, 8 seeds; the automated lab's `gpbo7`, `gpbo7_score`, `gpbo7_ei` and `random_filtered` for a year and `gpbo7_cal` and `bofn7` to day 240, 4 seeds | [`../stage0/jobs_s0.py`](../stage0/jobs_s0.py), [`../stage0/paired_s0.py`](../stage0/paired_s0.py) |
| `tiered`'s copper proxy no longer from the truth, and a test that fails if any planner can read a truth field | **done (decision 10, 2026-12-31).** The proxy is fitted to the lab's readings of the old start ([`proxy_s0.md`](../stage0/proxy/proxy_s0.md)); `twin/tests/test_proxy_s0.py` fails any proxy built from the truth's coefficients, with or without noise, and passes the fitted one. Before decision 10 each coefficient was the truth's times a lognormal factor (σ 0.4), centered on the truth (median Spearman 0.96; review 2, [`proxy_corr_s0.txt`](../stage0/review/proxy_corr_s0.txt)); that version is the labeled upper bound `*_knowstruth`, and the truth's exact one stays as `*_truthproxy` for old rows. Planners see a sealed view. The test fails on the old code. On the new, it passes: every arm's six-day campaign in both alloys (13 arms) and the 5 checks that it catches the old leaks, 18 of 18 ([`no_truth_campaigns_after_review2.txt`](../stage0/arms/no_truth_campaigns_after_review2.txt)); and every model-based arm's decision on an informative aluminum view, 10 of 10: 7 on the code before review 2's fixes, and 3 after two faults were fixed (the test's scan crashed on JAX arrays; the pKGFN adapter divided by a $0 cost; [`no_truth_slow_first.txt`](../stage0/arms/no_truth_slow_first.txt), [`no_truth_slow_rerun.txt`](../stage0/arms/no_truth_slow_rerun.txt)). The workflow's tests job reruns all of it on the final code. It checks what a planner holds and which truth methods it calls while deciding. It can't see a planner read the hidden records' data directly while deciding, or module-level state imported on purpose (`arms_s0._LABS` reaches the campaign); no planner does either, checked by reading (review 2) | `twin/opt/arms_s0.py`, `twin/policies.py`, `twin/tests/test_no_truth.py`, [`../stage0/arms/`](../stage0/arms/) |
| The new arms on round 8's engine, with short smoke runs | done: `tiered`, `expert`, `bofn7_noreuse`, `pkgfn3_ga`, 23 tests; short conventional smoke runs (their gates hold the planners back from a model decision in a short run); a year of each in the workflow's `new_arms`. *Decision 10 (2026-12-31):* `tiered` and `pkgfn3_ga` rebuilt on the fitted proxy, with 9 smoke runs (both arms in both labs), four of them past the first fit, and both wrong screens in a campaign ([`proxy_s0.md`](../stage0/proxy/proxy_s0.md)); `test_arms_s0.py` 26 tests, `test_proxy_s0.py` 23 | `twin/opt/arms_s0.py`, `twin/opt/proxy_s0.py`, `twin/tests/test_arms_s0.py`, `twin/tests/test_proxy_s0.py` |
| The authors' pKGFN adapter, tested on a few decisions | done, on frozen decisions only; not campaign-ready (it raises unless `PKGFN_AUTHORS_TRY=1`) and not scheduled | `twin/opt/pkgfn_authors_s0.py`, `twin/opt/vendor_pkgfn/` (frazier-lab/partial_kgfn at `501924b`, MIT) |
| The screen switch, and the share of the truly best designs the pilot's node passes | done: of the truly best tenth of designs, the pilot's node passes 80 % in aluminum (60–90 % over seeds) and 95 % in copper (86–100 %); right 100 % and 99 %; half 50 % and 50 % (by construction: its factor was fitted to give 50 % on these samples); wrong 0 %, and none of the designs with any positive true utility (an extreme case; section 4). *Decision 10 (2026-12-31):* that one is now `wrong_extreme`, and `wrong` is a milder one, 50 % and 50 % by construction ([`wrong_s0.md`](../stage0/arms/wrong_s0.md)) | [`../stage0/arms/screen_s0.md`](../stage0/arms/screen_s0.md), [`half_s0.md`](../stage0/arms/half_s0.md), [`wrong_s0.md`](../stage0/arms/wrong_s0.md) |
| The portable pin before numpy | done (not with `legacy=1`); its cost measured (above) | `pilot606.py`, [`../stage0/pin/`](../stage0/pin/) |
| Checkpoints at days 120, 240 and 365; saves inside a day; an hourly save | done; a run stopped at day 112.5 and carried on, and one saved 13 times, each match the unbroken run bit for bit | `pilot606.py`, [`../stage0/cmp_inday_s0.txt`](../stage0/cmp_inday_s0.txt), [`../stage0/savetest/`](../stage0/savetest/) |
| The slow planners' cost: profile, then the cuts that keep the picks | done (above) | [`../stage0/slow/`](../stage0/slow/), `twin/opt/fast606.py` |
| The pilot's `vertical_gpbo7_cal_s6` | **done** (03:45 UTC): carried on from the pilot's day-358 save with `legacy=1 inday=1 fast=1`, it reached day 365 in 13 decisions at 194 to 688 s each (the pilot's: 2,258 to 4,000). Every decision the pilot's attempts had logged came out with the same picks; at the one where its two attempts disagreed, it matched one. The pilot's tables are regenerated with all 120 runs, and one close call changed (`gpbo7_ei`, [`../results/results606.md`](../results/results606.md)) | [`../stage0/finish/`](../stage0/finish/) |
| An independent review of the stage-0 code | done: 11 faults found and fixed before any hosted run, among them a crash the finish job would have hit at its first decision and the workflow's Python set-up | [`../stage0/review/review1_s0.md`](../stage0/review/review1_s0.md) |

**The new models on the pilot's saved data.** Each model was refitted at days 150, 240 and 330 of the pilot's runs and asked about the
builds that came back in the next 30 days, judged against the truth. In the automated lab (4,508 held-out builds from
seeds 0-3: 24 runs and 72 run-dates), the pilot's planners' crack model, the latent probability from the bars cube,
put 1,348 builds in its top bin (0.99 to 1.00, mean 0.998), of which 83 % were crack-free; its Brier score was 0.213
and its 90 % intervals held the truth 67 % of the time. Stage 0's model (V2 + V3 with a new build's scatter, V1)
scored 0.157, held the truth 90 % of the time, and of the 242 builds in its top bin, 98 % were crack-free. There, most
of the coverage gain is V1's alone: the pilot's model with V1 added holds the truth 92 % of the time (Brier 0.190);
V2 + V3 add the rest of the Brier gain. In the conventional lab (1,374 builds, 168 run-dates), where V2 + V3 carry most
of the gain: Brier 0.241 against 0.179 (the pilot's model with V1, 0.237), and coverage 0.66 against 0.79 (with V1,
0.73). (Until 04:15 UTC this paragraph had the automated lab from one seed, which review 2 flagged; the other three
seeds finished then and the conclusions held.) V1 also fixed the automated
lab's porosity intervals (coverage 0.82 to 0.94) but hardly the conventional lab's (0.72 to 0.75), an open point:
the conventional lab's porosity model is still overconfident.

**What `pkgfn3_ga` does with noise.** It is the twin's own network knowledge-gradient code, with one learned noise per
node on a latent posterior. Stage 0 did not give it part 2's crack model: its nodes are its own GPs, and fitting V2 +
V3 into them is a change to the method, not a fix. It is a stand-in for the authors' pKGFN, labeled so.

**What is left, and how to start it.** Install [`ci/stage0_606.yml`](../../../../../ci/stage0_606.yml) as
`.github/workflows/stage0_606.yml`, then dispatch on branch `claude/issue-605-20261225-1556`:

1. `groups=selftest` (a few minutes): two 30-day runs to try the machinery on hosted runners.
2. All inputs at their defaults (`groups` empty, `pin=off`, `fast=1`, `hours=4.5`, `tests=true`): 180 runs in 90
   jobs, two runs a job, plus the tests job. About 147 CPU-h from the pilot's CPU (267 if every run cost as much as
   the pilot's costliest seed); the speed cut should bring it lower. (Decision 10 added `screen`'s two
   `wrong_extreme` runs, 0.5 CPU-h; it was 178 runs and 146 CPU-h. As dispatched on 2026-12-31: the self-test, then
   `paired_conv,paired_auto,cutcheck` and `paired_auto_slow` from `ac32eba`; `new_arms` and `screen` from the commit
   that has decision 10, given in the PR thread.)
3. Again with `resume_run_id` set to the previous dispatch's run id, until its summary says nothing is waiting.

With this session's runner (17.2 busy CPU-h in all at 05:05 UTC, helpers included: about 7 for the MS&T level and
about 10.6 for stage 0), stage 0 comes to about 157 of the approved 200 CPU-h. **Staying inside the 285 approved
even at worst** (updated 05:05 UTC): expected, this runner's 17.2 plus stage 0's 146 plus the MS&T workflow's 48 is
about 212; if every run cost as much as the pilot's costliest seed, 17.2 + 266 + 72 = about 355. Dispatching every
group but `paired_auto_slow` first (192.9 CPU-h at worst) alongside the MS&T workflow (72.1 at worst) keeps the
total under 285 whatever happens (282); then `paired_auto_slow` (23.8 expected, 73.2 at worst) once the first jobs' CPU is
known. `pin=portable` would make it about 320; I recommend unpinned for stage 0, since every compared
pair shares a runner.

*Updated 06:30 UTC, 2026-12-31 (decision 10).* That session's runner used about 1.6 CPU-h more
([`../stage0/proxy/proxy_s0.md`](../stage0/proxy/proxy_s0.md)), and `screen` gained two `wrong_extreme` runs (0.5
expected, 0.8 at worst). Expected: 17.2 + 1.6 + 146.9 + 48 = about 214. At worst, with the same order: every group
but `paired_auto_slow` 193.6, the MS&T workflow 72.1 and the runner's 18.8 make 284.5, still under 285, then
`paired_auto_slow`.

### The MS&T level, 2026-12-31

**Added on 2026-12-31.** Approved on 2026-12-30 without the authors' pKGFN, about 85 CPU-h. The talk's benchmark
(digital-alloy-lab `benchmarks/bofn-prelim`, with PR 652's and PR 656's code at heads `a14314c` and `b9c08a0`; nothing
was posted there) is copied into [`../msnt/`](../msnt/), with the commits in [`../msnt/SOURCES.md`](../msnt/SOURCES.md)
and the full report in [`../msnt/msnt606.md`](../msnt/msnt606.md). Every method that runs there, 20 paired seeds,
κ = 0, 0.5 and 1, $100k of new spend. Uniform random, feasible-only random (new), standard BO in Ax, SAASBO (new),
tiered screening, a researcher-led method (new), plain EI, BOFN with and without powder reuse, and the twin's
hand-written pKGFN, labeled everywhere as a different implementation from the authors'. **The authors' pKGFN is not
run:** about 326 CPU s a step in PR 656 with its search cut down, 14 to 44 CPU-h a run, 850 to 2,700 CPU-h for 60
runs, on ORC. It needs Sterling's approval.

**Where it stands** (05:05 UTC). 283 of the 600 runs ran here: all 20 seeds at every κ of uniform random,
feasible-only random, the researcher-led method and Ax; all 20 seeds of BOFN with powder reuse at κ = 1; 11 seeds of
plain EI at κ = 1; one seed of each other method at each κ that fit. SAASBO's seed-0 runs were re-run with each fit's
own random key (review 2, finding 9f). About 6.6 CPU-h so far.

![best alloy against spend, every method, each kappa](../msnt/analysis/fig_best_vs_spend.png)

**Compared with the talk and the PRs.** Uniform random repeats PR 656's runs and the talk's stored runs purchase for
purchase, so the problem, its starting data and its seeds are the talk's. Standard BO (Ax, 20 seeds) ends at 64, 74
and 83 % of the optimum at κ = 0, 0.5 and 1, against PR 656's 57, 73 and 82 % and the talk's 84 % at κ = 1 (the
talk's was a hand-written EI). Model-based runs don't repeat seed for seed across machines (1 of 61 identical to the
PRs' committed run of the same code and seed; floating point on different processors, amplified by BO), so the
comparison with the PRs is between distributions over seeds. Against Ax, on 20 paired seeds: uniform random ends 27,
21 and 15 points behind, feasible-only random 11, 24 and 31 behind, the researcher-led method level at κ = 0 after
leading by 42 points at $25k, and 11 and 26 behind at κ = 0.5 and 1. Both screen-bound methods gain when the screen
is right (κ = 0) and lose when it misses the nucleant's effect (κ = 1).

**BOFN against standard BO.** At κ = 1, on 20 paired seeds, BOFN with powder reuse reaches 90 % of the optimum
for $26.2k less than Ax (11.5 to 41.0; p = 0.007), in 15 of the 20 seeds against Ax's 10, and leads at $25k and $50k
(12.0 and 12.8 points of the optimum; p = 0.01 and 0.002). At $100k the means are where the talk and PR 656 had them
(BOFN 90 %, Ax 83 %), but the paired gap, 7.0 points (-2.1 to 16.1; better on 16 of 20; p = 0.22), is not clear of
zero: two seeds on which one method stalled pull it both ways (seed 8: Ax 22 %, BOFN 93 %; seed 15: Ax 93 %, BOFN
32 %). PR 656's runs of the same code and seeds (not independent of these) had 8.8 points at $100k (1.3 to 16.4;
p = 0.044) and $25k less to 90 %; the talk's figure had 90 % against 84 % at $100k, not paired, and no spend to a
target. κ = 0 and 0.5 are the workflow's; PR 656 had BOFN ahead there too (34.6 and 17.6 points at κ = 0 and 0.5,
9 and 8 seeds). On 16 seeds (04:35 UTC) the $100k gap was 12.5 points (4.6 to 20.3); the last four seeds, run
from 04:45 to 04:58 UTC, changed that. All exploratory, as the
level's rules say.

![spend to reach the targets, every method, each kappa](../msnt/analysis/fig_reach_vs_spend.png)

**Two things weren't blind**, as the report says: the researcher-led method's rules were revised after its first
results (its first version started from the best starting alloy, which fails the screen in 18 to 19 of 20 seeds, and
so never left it), and the targets T80 and T90 were chosen after reading the PRs' tables, before any model-based run
here.

**What is left, and how to start it.** Install [`ci/msnt606.yml`](../../../../../ci/msnt606.yml) as
`.github/workflows/msnt606.yml`, then dispatch on branch `claude/issue-605-20261225-1556` with the defaults
(`methods` empty: all ten; `kappas` `0,0.5,1`; `seeds` `0-19`), and again with `resume_run_id` until every run is
done. The workflow skips the runs committed in `msnt/results`: 29 jobs, 317 runs, about 48 CPU-h expected (no job
over 2.6; about 72 at 1.5 times the measured rate). Each run now starts in a process of its own, since SAASBO's
memory grew from run to run in one process (found and fixed 2026-12-31, tested on the workflow's own step scripts).
With this session's runs, the level comes to about 55 of the 85 CPU-h approved. (Corrected 04:35 UTC, review 2's
finding 9h: the earlier 53 CPU-h counted this session's BOFN runs a second time.)

### Cutting the slow planners' cost without changing their picks

**Measured on 2026-12-31** ([`../stage0/slow/slow606.md`](../stage0/slow/slow606.md)). The pilot's stuck run,
automated `gpbo7_cal` seed 6, is slow, not endless: day 359 holds 8 planner searches of 2,258 to 4,000 CPU s each.
97.7 % of a search is the genetic search's acquisition calls, and 84 % is the fully Bayesian porosity model's
posterior, computed for all 219 baseline rows when the acquisition needs only the candidate's. The cut (`fast=1`,
[`twin/opt/fast606.py`](../../../../../twin/opt/fast606.py)) computes the candidate's rows alone, from GPyTorch's own
caches, and scores 64 candidates a call. It is exact in algebra and differs in round-off (about 1e-13 relative). Its
checks, all passed:

- 15 of 15 picks the same designs on saved day-359 states, bit for bit; a decision about 27 times cheaper (178 CPU s
  measured, against 4,837 estimated for the uncut decision on the same runner; slow606.md);
- the pilot's own run carried on with it from day 358 (`legacy=1 fast=1`): the five decisions the pilot's stuck
  attempts had logged (days 359.17 to 359.33) were the same picks, bit for bit (at one of them the pilot's two attempts,
  on different runners, disagreed with each other, and it matched one), at 194 to 432 s a decision on a loaded runner
  against 2,258 to 4,000; it went on to day 365 (13 decisions, 194 to 688 s each);
- whole runs with and without it: conventional `gpbo7_cal` to day 130, 8 of 8 decisions the same picks and the row
  identical, at half the decision time; automated `gpbo7` to day 160, 10 of 10 and the row identical; conventional
  `saasbo7` to day 130, 8 of 8 and the row identical ([`../stage0/cut/`](../stage0/cut/)). These are small-data
  decisions (3-row baselines, no new alloy found), so they test the cut's plumbing more than its round-off; changes
  of this size can flip a pick here (the pin flipped one at a fourth decision), and the cut does not always lower a
  short run's CPU (automated `gpbo7` to day 160: 746.8 CPU s with it, 680.7 without; review 2);
- each acquisition checks itself against BoTorch's own path at its first call and falls back if they differ.

Stage 0's `cutcheck` group compares it over a full automated `gpbo7` year and `gpbo7_cal` to day 240 before any
price counts on it. About 76 % of a cut decision is BoTorch's pruning of the baseline, which the cut leaves alone.
Measured and not taken: the pin's cost (next), caching repeated candidates (4,510 of 4,533 are distinct), and skipping
BoTorch's second pruning (not exact).

**The pin's cost** (measured 2026-12-31). The portable pin (twin/repro.py: MKL's CPU-independent branch, numpy's AVX2
kernels, OpenBLAS's Haswell kernels with a fixed cache size) never took effect in the pilot, which imported numpy
first. Stage 0's job script now applies it before numpy when `TWIN_PIN=portable`. On this session's AMD EPYC 7763 it
makes large matrix products 2 to 5 times slower (posterior products 4.97 against 19.08 GFLOP/s; pruning's sampling
5.61 against 28.59; Cholesky 4.08 against 8.68). A whole conventional `gpbo7` run to day 130 cost the same pinned and
unpinned (625 and 630 CPU s, side by side; the picks differed from the fourth decision, the row didn't), since its
matrices are small. So the pin is a choice of reproducibility on any CPU against about 3 times the automated lab's
CPU, and stage 0's workflow defaults to unpinned, as the pilot ran in effect (`pin` input).

**Before 2026-12-31**, this section read:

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

### Re-priced again, 2026-12-31 evening, after the checks of the fixes (supersedes the morning's prices below)

**Added on 2026-12-31, evening.** Two checks ran inside the 285 approved: the fixes of faults 2 and 3 (run
52954273732: the 24 `random_filtered` runs with the cap, and `vertical_bofn7_pn_s3_d240` with fault 3's fix), and a
full automated year of `gpbo7_cal` and `bofn7`, seed 0, day 0 to 365 (runs 52954277432 and 52993682767). The full
year replaces the extrapolation past day 240, and the capped reruns price the cap. Every price and its basis:
[`costs_s0.md`](costs_s0.md) ([`reprice_s0.py`](reprice_s0.py)); the full year against the pilot:
[`fullyear_s0.md`](fullyear_s0.md). Everything is simulated.

**Reading one seed's year.** Sterling read a full automated year as 1.8 CPU-h for `gpbo7_cal` and 8.9 for `bofn7`.
That is seed 0 alone, so it is compared with the pilot's seed 0 first: `gpbo7_cal` 1.82 against 25.81 CPU-h (x0.070),
`bofn7` 8.89 against 12.54 (x0.709). The price is that ratio times the pilot's mean over its 8 seeds (35.8 and 23.9
CPU-h). The range runs from the lower of seed 0's own year and the ratio times the low end of the pilot mean's 90 %
interval, up to the ratio times its high end and then x1.25 for a slower CPU. One seed's ratio is not every seed's.
To day 240, stage 0's seeds 0 to 3 ran at 0.22 to 0.63 times the pilot's same seeds for `gpbo7_cal` and 0.44 to 1.21
for `bofn7`, and two draws of one seed differed by a factor of 2 on other CPUs. The pilot's costliest seeds were not
costly in proportion under the new code, so scaling to the pilot's mean leans high.

**A run, year 1** (CPU-h a run, mean, with the range of the mean; the morning's price in brackets where it changed):

| Method | Automated lab | Conventional lab | Basis | Still an estimate? |
|---|---|---|---|---|
| standard BO (`gpbo7`) | 1.5 (1.3 to 2.1) | 0.34 | stage 0, less the cut's fallback (fault 5) | no |
| standard BO, calibrated (`gpbo7_cal`) | **2.5 (1.8 to 4.1)** [11.3] | 0.43 | automated: the full-year check | one seed, scaled to the pilot's mean |
| SAASBO | **6.3 (2.9 to 16.3)** [22.6] | 0.68 | automated: 2.5 times `gpbo7_cal` (1.6 to 4) | **yes**, in the automated lab: never run there |
| BOFN with powder reuse | **16.9 (8.9 to 28.1)** [16.8] | 0.60 | automated: the full-year check | one seed, scaled to the pilot's mean |
| BOFN without reuse | 9.1 (4.8 to 28.1) [9.0] | 0.37 | automated: BOFN's price times its one run's CPU to day 240 over BOFN's there (0.54) | **yes**, in the automated lab |
| pKGFN, the twin's own | 16.9 (6.0 to 56.1) [16.8] | 0.66 | automated: as BOFN (fault 1's check run to day 240 at 0.67 times BOFN's; round 6f's laws 1.4 to 1.5 times late); conventional: one check run | **yes**, in the automated lab; conventional one run |
| score only, EI | 0.67, 0.86 | 0.21, 0.29 | stage 0 | no |
| feasible-only random | **0.71** [1.24] | **0.36** [0.51] | stage 0's capped reruns (4 and 8 runs) | no |
| uniform random | **0.23** [0.38] | **0.23** [0.32] | the pilot's year times the cap's measured cost in `random_filtered` (1.3, 1.5) | the cap's factor |
| tiered, researcher-led | 0.18, 0.17 | 0.17, 0.16 | stage 0, one run each | one run |

The cap costs 1.2 to 1.5 times the uncapped CPU, measured (fault 2's estimate was 2.1). SAASBO's basis: fits were
35 % of a `gpbo7_cal` decision with the cut in the full year (0.49 of 1.39 h), and SAASBO fits all four models fully
Bayesian, so up to about four times the fits plus a costlier search; stage 2's first wave measures it.

**Stage 2, year 1, re-priced** (the authors' pKGFN is a line of its own, as before):

| Version | Runs | CPU-h | Range | Longest run (high end) | Hosted runners only, 20 jobs at once | 40 jobs at once |
|---|---|---|---|---|---|---|
| **Full** (2, 2b and 2c) | 640 | **1,351** [1,776] | 719 to 2,935 | 74 CPU-h (automated pKGFN, estimated), 17 links of 4.5 h | 4.4 days at the prices, 5.1 at the high ends | 3.6 and 3.7 days |
| **Cheaper** (the core methods) | 400 | **808** [1,094] | 454 to 1,384 | 37 CPU-h (automated BOFN), 9 links | 2.0 and 2.5 days | 1.7 and 1.8 days |

Automated BOFN is 40 % of the full version (32 runs, 541 CPU-h). The three estimated automated prices (pKGFN, BOFN
without reuse, SAASBO) are 38 % of it (517 CPU-h) and over half of its range's high end.

**All of stage 2 can run on GitHub-hosted runners, with no ORC.** A run that needs more than one job runs as a chain of
4.5-hour links, each saving a checkpoint the next resumes; the longest needs 17. Stage 2's workflow
([`../stage2/`](../stage2/README.md), `ci/stage2_606.yml`) re-dispatches itself after each dispatch until nothing is
left, or until a dispatch makes no progress. The wall times above are simulated dispatch by dispatch
(`reprice_s0.simulate`): 20 or 40 jobs at once, since other work shares the organization's runners (stage 0 reached
57); two runs a job; one CPU-hour a run per hour, as the full-year check ran; 0.15 h of set-up a job, 0.25 h between
dispatches; the runs with the most left first. *At the prices* puts every run at its method's price, except one run
per method and lab at a run's high end; *at the high ends* puts every run at the high end of its range. Queue waits,
lost runners, reruns and the first wave's review come on top. **Allow about a week for the full version and 3 to 4
days for the cheaper one.** At the prices, the full version's bulk is done in 1 to 2 days, and one estimated tail run
sets the finish. Hosted runners cost nothing for a public repository; the limits are jobs at once, 6 hours a job and
256 jobs a dispatch.

**Used so far against the 285 approved** (2026-12-31, evening; [`costs_s0.md`](costs_s0.md)): about 192 counting the
runs' CPU (Sterling's 145 for the five dispatches, 22.8 for the three check dispatches, 18.8 for earlier sessions,
5.5 for the morning's checks), or at least about 217 counting the hosted runners' time (160 + 32.7 core-hours for the
dispatches, 18.8, 4.6). This session's own runner adds 1.1 CPU-h, or 4.2 core-hours ([`costs_s0.md`](costs_s0.md)): about 193 and at
least about 221 in all, so about 92 are left by the first count and at most about 64 by the second.

### Re-priced from stage 0, 2026-12-31 morning (superseded by *Re-priced again* above; kept for the record)

**Added on 2026-12-31, after stage 0 and the MS&T level ran on hosted runners.** Measured CPU, from the committed
rows; [`costs_s0.md`](costs_s0.md) has every method's price and basis ([`reprice_s0.py`](reprice_s0.py)). Stage 0 ran
the code stage 2 would run (the noise fixes, round 8's engine, the speed cut, two runs a hosted runner), so where it
ran a whole year its CPU is the price. The earlier prices in this section, from the pilot, are kept for the record.
Everything is simulated.

**CPU-hours used so far, against the 285 approved** (2026-12-31, about 10:40 UTC). Two ways to count, since the
approval doesn't say which: the runs' own CPU, as Sterling's count of the rows does, or the hosted runners' time, each
job holding a runner of 4 vCPUs on 2 cores, which takes in tests, setup and idle time.

| What | The runs' CPU | Runner time | Source |
|---|---|---|---|
| Stage 0 on hosted runners (180 runs; the crash to its last record) | 93.2 | | `../stage0/results/runs/` |
| The MS&T level on hosted runners (317 runs) | 26.2 | | `../msnt/results/`, files added in 72d57f9 |
| **The five hosted dispatches, as Sterling counts them** (the rows' CPU, about 125, plus his allowance for tests, setup and one lost machine; the unit is his) | **about 145** | | his note on PR 606 |
| The five hosted dispatches' runner time: 80.2 runner-hours over 141 jobs, 2 cores each | | **160 core-hours** | [`jobs_s0/`](jobs_s0/) (the GitHub API's job start and end times), `reprice_s0.py` |
| Earlier sessions' runners (to 05:05 UTC 17.2, of which about 7 for the MS&T level; 06:30 session 1.6) | 18.8 | at least 18.8 (their busy CPU; their runners' time was not recorded) | this section, *Stage 0* |
| This session's checks of the fixes (the reruns of faults 1 to 3, the filter replays, two capped `random_filtered` runs, checkpoint scans, tests) | about 5.5 | about 4.6 (this runner's 2.3 hours, 2 cores) | `../stage0/faults/` |
| **Total** | **about 170 of 285** (about 115 left) | **at least about 185 of 285** (at most about 100 left) | |

Sterling's 145 may already include the MS&T runs the earlier session ran (his 32 CPU-h for the MS&T level against
the 26.2 on hosted runners here), so the first total may be about 6 high.

**A run, year 1, re-priced** (CPU-h a run, mean; for measured prices the range is a 90 % interval of the mean, for
*extrapolated* and *estimated* ones a judgment range whose reasons `reprice_s0.py` gives; revised at about 10:40 UTC
after the independent review):

| Method | Automated lab | Conventional lab | Basis |
|---|---|---|---|
| standard BO (`gpbo7`) | 1.5 (1.3 to 2.1) | 0.34 | stage 0, less the cut's fallback (fault 5) |
| standard BO, calibrated (`gpbo7_cal`) | 11.3 (6.4 to 20.3), *extrapolated* | 0.43 | automated: stage 0 to day 240, then the pilot's late days (8 seeds) times 0.17 (the cut's saving late, a ratio across seeds) to 0.57 (its saving to day 240 only) |
| SAASBO | 22.6 (10.2 to 40.6), *estimated* | 0.68 | automated: 1.6 to 2 times `gpbo7_cal` |
| BOFN with powder reuse | 16.8 (7.6 to 25.2), *extrapolated* | 0.60 | automated: stage 0 to day 240, then the pilot's late days times stage 0's ratio to day 240 (0.71; its runs 0.31 to 1.07) |
| BOFN without reuse | 9.0 (7.4 to 24.9), *extrapolated* | 0.37 | one run each; automated with BOFN's range |
| pKGFN, the twin's own | 16.8 (5.1 to 50.3), *estimated* | 0.66, *one check run* | stage 0's runs printed nothing (fault 1); fault 1's check runs: conventional measured, automated as BOFN (its day-240 CPU 0.67 times BOFN's in the check run with both of fault 1's fixes, round 6f's laws 1.4 to 1.5 times late) |
| score only, EI | 0.67, 0.86 | 0.21, 0.29 | stage 0 |
| feasible-only, uniform random | 1.24, 0.38 | 0.51, 0.32 | stage 0 (uniform: the pilot), times 2.1 for the cap they now search under (fault 2's check runs, corrected for this session's slower runner; range x1 to x3.3) |
| tiered, researcher-led | 0.18, 0.17 | 0.17, 0.16 | stage 0, one run each |

The pilot's prices for a year in the automated lab were 33 (`gpbo7_cal`), 67 (SAASBO, estimated), 24 (BOFN), 3.5
(`gpbo7`) CPU-h a run. Stage 0's are lower. Part of it is the speed cut (43 % off `gpbo7_cal` to day 240 on one
CPU, more on the late days); the rest is not traced here: stage 0's automated `gpbo7`, which never took the cut,
cost 1.8 CPU-h a year against the pilot's 3.5 for the same planner (its old-noise variant 1.8 too), on other runner
CPUs and after stage 0's engine and job-script changes. The automated lab's `gpbo7_cal`, SAASBO, BOFN and pKGFN for days 241 to 365 are the least certain prices here: stage 0
didn't run those days, which hold 96 to 97 % of these planners' year in the pilot, so about 1,500 of the full
version's 1,776 CPU-h are extrapolated. Stage 0's CPU ran well below the pilot's (about half for standard BO over a
year, without the cut; 0.71 times for BOFN, which has no cut, to day 240), and nothing says that drop lasts past day 240, so the high ends now allow for it not lasting. A check that would
settle it (one automated `gpbo7_cal` and one `bofn7` carried on from their day-240 checkpoints, about 25 CPU-h) fits
in what is left of the 285, and should come before the full price is relied on.

**Stage 2, year 1, re-priced** (the authors' pKGFN is a line of its own, below; both versions keep standard BO and
both random searches in every lab):

| Version | What | Runs | CPU-h | Range | Hosted / ORC (runs over 20 CPU-h at their high end on ORC) | Wall time |
|---|---|---|---|---|---|---|
| **Full** | 2, 2b and 2c as in *Stages* above: every method but the authors' pKGFN in both labs, 16 seeds; 32 in the conventional lab and 32 for the four main methods in the automated lab | 640 | **1,776** | 896 to 3,415 | 280 / 1,496 | hosted only: about 5 to 8 days (the longest run, an automated pKGFN at its high end, 88 CPU-h, is 18 chained 5-hour jobs); split: about 1 day hosted, and on ORC the longest run, about 88 h (3.7 days), plus the queue |
| **Cheaper** | the core methods (both random searches, tiered, researcher-led, standard BO, SAASBO, BOFN with reuse), the same seeds | 400 | **1,094** | 530 to 1,748 | 193 / 901 | hosted only: about 4 to 6 days (longest: automated SAASBO at its high end, 68 CPU-h, 14 links); split: about 1 day hosted, and about 68 h (2.8 days) on ORC plus the queue |

Before stage 0, stage 2 was priced at 4,076 CPU-h with the authors' pKGFN (about 3,670 without it; the cheaper
version's stage 2 about 2,070), from the pilot's CPU, uncut. Hosted wall time assumes 40 to 57 jobs at once (stage 0
ran up to 57) with two runs a job; a long run's links each need a re-dispatch.

**The authors' pKGFN, its own line** (not run; needs its own Python 3.9 environment and, for hosted runners, an
adapter that can checkpoint):

| Option | Runs | CPU-h | Where, wall time |
|---|---|---|---|
| The MS&T level, all 60 runs (20 seeds at κ = 0, 0.5 and 1) | 60 | about 1,740 (850 to 2,700); at least 310 a run at the authors' own search settings | ORC: 14 to 44 CPU-h a run, about 2 days if all start at once, plus the queue |
| A 3-seed spot check at κ = 1 | 3 | about 90 (40 to 130) | ORC, about 2 days; or hosted, 3 to 9 chained jobs each, once an adapter checkpoints |
| The twin's conventional lab, year 1 (stage 2 and 2b, 32 runs) | 32 | about 400 (up to about 4,000) | estimated from PR 656's step time; not measured in the twin |

## 10. Figures

The headline figure, mocked up from the pilot: the best alloy against spend for every pilot arm, with 90 % bands (the
benchmark adds the missing methods, 16+ seeds and the longer horizons):

![best against spend mock-up](fig_mock_spend606.png)

The lab-against-planner figure is in section 3.

## 11. What needs approval

Sterling's decisions, each separate (updated on 2026-12-31; stage 0 and the MS&T level without the authors' pKGFN
were approved on 2026-12-30):

1. The method list and roles (section 2), including leaving the authors' pKGFN out of the automated lab, and
   running SAASBO there for year 1 (about 6.3 CPU-h a run, 2.9 to 16.3; still an estimate, since SAASBO has never run
   in the automated lab. It was 67 before the speed cut and the full-year check).
2. The primary measure, now days and dollars to T90 with B and R as companions, the main comparisons (section 6),
   and the seeds: 32 in the automated lab for the four main methods and 16 for the rest, 32 in the conventional
   lab's year 1 (section 7). Changed after seeing the pilot. Stage 2's analysis is written down before any of its
   runs ([`../stage2/analysis_s2.md`](../stage2/analysis_s2.md)), with two settings to confirm (item 11).
3. The horizons: year 1 for both labs, year 5 for the conventional lab, year 2 for the automated lab's cheaper
   planners.
4. Which version of stage 2 (**re-priced on the evening of 2026-12-31**, section 9, *Re-priced again*): **full**,
   the twin's 12 methods (every one but the authors' pKGFN), 640 runs, about **1,351 CPU-h (719 to 2,935)**; or
   **cheaper**, the 7 core methods, 400 runs, about **808 (454 to 1,384)**. Either runs on GitHub-hosted runners
   alone, with no ORC: about a week for the full version, 3 to 4 days for the cheaper one. **Recommended: the full
   version, starting with its first wave** (seeds 0 and 1 of every method in both labs, 48 runs, about 121 CPU-h to
   finish them) and its stop rules ([`../stage2/README.md`](../stage2/README.md)). The ablations and the twin's pKGFN, which the cheaper
   version drops, say why a planner wins or loses; they add about 540 CPU-h and about 3 days. Stage 2's earlier
   prices were 4,076 from the pilot and 1,776 (896 to 3,415) from stage 0 in the morning.
   - *The whole benchmark at these prices:* about **16,800 CPU-h** as recommended and about **2,500** cheaper (they
     were about 19,100 and 3,800). Recommended: stage 0 and the MS&T level, about 285; the authors' pKGFN, about
     2,140 on ORC (item 7, and about 400 in the conventional lab's year 1); stage 2, 1,351; stages 3 to 5, about
     13,000 (9,490, 2,330 and 1,210). Cheaper: 285; a 3-seed spot check of the authors' pKGFN, 90; stage 2's core
     methods, 808; the conventional lab to year 3, 1,328. **Stages 3 to 5 are still at the pilot's prices**, from
     before the speed cut, mostly on ORC. They are likely high for the slow planners, and they will be re-priced
     from stage 2's own runs before any of them is proposed.
5. The pin for stage 2 and later. **Recommended: off.** Pinned, every row repeats on any CPU, but the automated
   lab's late decisions run 2 to 5 times slower: at 3 times, the full version of stage 2 would cost about 3,800 CPU-h
   instead of 1,351 (the automated lab is 1,208 of them), and the cheaper one about 2,300 instead of 808. Unpinned, a
   run's rows depend on the CPU models it ran on. Every comparison is across seeds, and GitHub assigns machines to
   jobs regardless of method, so that acts as more seed-to-seed noise, not a bias. Each run records the CPU model of
   every job, so the effect can be checked afterwards. Stage 0 ran unpinned.
6. The speed cut (`fast=1`) for stage 2 and later. **Recommended: on; the full-year check settled it** (2026-12-31,
   evening, [`fullyear_s0.md`](fullyear_s0.md)). With the cut, a full automated year of `gpbo7_cal` cost 1.82 CPU-h,
   against 25.81 for the pilot's same seed without it, and its days 241 to 365, the part the morning's check left
   open, cost 0.06 times as much. It kept the picks wherever it was checked: the same tested designs, B and R in the
   `cutcheck` pair to day 240 ([`../stage0/slow/cutcheck_s0.md`](../stage0/slow/cutcheck_s0.md)), and all 31 decisions
   checked before that. Since fault 5 it engages only for fully Bayesian models, and every acquisition checks itself
   against BoTorch's own path. A disagreement sends that acquisition back to BoTorch's path for good, so it can't
   change a pick. The full-year runs had none, and stage 2's summary lists any. Without it, `gpbo7_cal` and SAASBO
   would cost about ten times more in the automated lab.
7. The authors' pKGFN at the MS&T level: all 60 runs (850 to 2,700 CPU-h on ORC) or a 3-seed spot check at κ = 1
   (about 90).
8. Whether a capped GP may be used past year 1 in the automated lab.
9. Then each stage's launch, one at a time. Stage 0 and the MS&T level ran on hosted runners on 2026-12-31 (section
   9), and two checks of the fixes ran inside the same approval. Stage 2's workflow is written and tested but not
   installed or dispatched ([`../stage2/README.md`](../stage2/README.md)). Once approved, a person installs it, runs its self-test and
   dispatches the first wave; the rest runs only after the wave's verdict has been read.
10. **Requested by Claude Code, not decided by Sterling; both halves done before `new_arms` and `screen` ran.** The
    request was [a comment in this PR's thread](https://github.com/vertical-cloud-lab/byu-vcl/pull/606#issuecomment-8244897489) (2026-12-31, 05:06 UTC), written by Claude Code for Sterling.
    His own prompt was "Yes" to running the preparation stage, which included fixing the CALPHAD baseline that sees
    some of the true answers. The two choices below are Claude Code's, and **Sterling can still change either one**.
    Both versions of each are in the code, so a change needs no new code. Going back to the old proxy would change
    `tiered` and `pkgfn3_ga` in stage 2, which hasn't run. The wrong screen is used only in stage 0's `screen` group
    and in stage 5.
    - *Its strength proxy:* fitted to the start data ([`../stage0/proxy/proxy_s0.md`](../stage0/proxy/proxy_s0.md)).
      The start data rarely support a fit, so the funnel ranks by its screen alone for most of the year; nothing was
      added to make up for it. The previous version (the truth's coefficients with lognormal error) is the labeled
      upper bound `*_knowstruth`. The MS&T level's tiered method doesn't have the problem: it ranks by the CALPHAD node
      outputs it pays for, which every method can query.
    - *The wrong screen:* a milder one is the default `wrong`, failing about half of the truly best designs, and the
      old one is `wrong_extreme` ([`../stage0/arms/wrong_s0.md`](../stage0/arms/wrong_s0.md)). The reason given for
      it, "as κ = 1 does at the MS&T level", was wrong: κ = 1 fails essentially all of that level's top decile
      (section 4).
    - *Still open:* whether stage 1 or 5 should also run the upper bound `tiered_knowstruth`, and whether the funnel
      should refit its proxy on all of its own readings rather than the start's alone. That would be a learning
      funnel, a different method.
11. **New:** two settings of stage 2's analysis ([`../stage2/analysis_s2.md`](../stage2/analysis_s2.md)), fixed before
    any run unless Sterling changes them. *The misses' caps:* $1.4M in the automated lab and $0.3M in the conventional
    one, the plan's rule applied to the pilot, raised by the same rule if a stage-2 run spends more. *Comparison 1's
    equivalence margins:* ±30 days and ±$150k (section 6). Recommended: both as written.

## 12. In plain language

*Brought up to date on the evening of 2026-12-31. Everything here is simulated.*

We want to know three things: which ways of choosing the next experiment find a good alloy soonest and for the least
money; how much of the gain comes from the automated lab itself rather than from the AI; and whether the answers hold
when the computer screen that filters alloys is wrong. The plan runs every method many times, with the same start
data and the same rules, on two simulated problems: the simple one from the MS&T talk and the full twin of both labs.
The main yardstick is how many days and dollars a method needs to reach a good alloy (90 % of the best possible),
because by the end of a year the three leading methods all reach about the same alloy.

**State, 2026-12-31, evening.** Sterling approved the preparation stage and the quick MS&T comparison on 2026-12-30,
about 285 CPU-hours on GitHub's runners, and nothing else. Both have run.

- **The preparation stage** put the planners' noise fixes into their own choices and added the new methods. It added
  a test that fails if a planner holds or asks for the simulated truth, and a speed cut for the slowest planners. It
  turned up five faults, each now fixed, with tests and check runs ([`../stage0/faults/faults_s0.md`](../stage0/faults/faults_s0.md)).
- **On the MS&T problem** (all 600 runs, 20 paired seeds at each of three nucleant strengths), BOFN with powder reuse
  reached 90 % of the best possible for $21k to $29k less than standard Bayesian optimization at every strength. By
  the talk's own measure, the best alloy found within $100k, its lead shrinks as the screen misses more, to 7 points
  that 20 runs can't separate from zero. Both are exploratory: the first measure was chosen after some runs were
  seen.
- **A hand-written rule of thumb** used by two of the methods had been built from the truth's own numbers. Claude Code
  asked for it to be refitted to the start data, and for a milder "wrong screen". Both are done, and Sterling can
  still change either (section 11, item 10).
- **Used so far:** about 193 of the 285 CPU-hours counting the runs' own CPU, or at least about 221 counting the
  runners' time, this session's runner included.

**What comes next, and what it costs.** Stage 2 is the year-1 comparison of every method in both labs, the core of the
benchmark. A full simulated year of the two costliest planners replaced the earlier extrapolation.
- **Price:** about 1,350 CPU-hours (720 to 2,940) for all 12 of the twin's methods, or about 810 (450 to 1,380) for
  the 7 core ones. The earlier estimates were 4,100 and then 1,780.
- **Where and how long:** it needs no ORC. It can run on GitHub's own runners in about a week, or 3 to 4 days for the
  cheaper version, at 20 to 40 jobs at once.
- **Ready, not started:** its workflow, job list and analysis are written and tested here, and nothing has been
  started. It would begin with a small first wave (two seeds of every method in both labs, about 5 hours), which
  stops the rest if anything looks wrong.

The later stages are the conventional lab to year 5, the automated lab to year 2, and the screen right and wrong.
They are still at the pilot's prices, about 13,000 CPU-hours, mostly on ORC. Those prices predate the speed cut, so
they are likely high, and they will be re-priced from stage 2's runs before any of them is proposed. At these prices,
the whole benchmark comes to about 16,800 CPU-hours, or about 2,500 for the cheaper version (it was 19,100 and 3,800).
Nothing more runs until Sterling approves each stage.
