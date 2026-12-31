# PR 606's pilot, part 2: how noise is handled, tested on the saved data

<!-- uncapped606 -->
> **Marked on 2026-12-31:** the pilot's random searches (`random_filtered`, `random_uniform`) drew their designs from a region without aluminum's mineral-burden cap, which every other arm's region has (stage 0's fault 2, [`faults_s0.md`](../../stage0/faults/faults_s0.md)). They were not rerun. Wherever this report's tables show them, they are marked † *uncapped*; stage 0's and stage 2's random searches have the cap. Text written before this note refers to the uncapped versions too.


Sterling asked how the pilot handles noise. This report checks his five findings, separates the causes of failed
recommendations, and replays every final and monthly recommendation under four ways of handling noise. Each variant
is tried alone and in every combination. The rule is chosen on seeds 0–3 and checked on seeds 4–7. Everything is
simulated. The truth is read only to score; no rule under test reads it.

Files:

- [`causes606.py`](causes606.py) → [`causes606.json`](causes606.json): the measurement's errors cube by cube, and why
  each failed recommendation failed.
- [`replay606.py`](replay606.py) → [`replay/`](replay/): every pilot run's nine recommendation dates under 16
  configurations (logs in [`logs/`](logs/)).
- [`noise606.py`](noise606.py) → [`noise606.json`](noise606.json) and [`noise606_tables.md`](noise606_tables.md): the
  selection, the check, every arm's results and the figures. Its selection rule was written down before any replay
  result was read.

**In short.**

- **All five findings hold** (section 1).
- **Most of the final recommendations that fail were read as passing.** One polished section misses sparse cracks, so a
  single reading passes about a third of the cubes that truly fail on cracks. 19 of the 22 final failures had a build
  the lab read as passing. Only 3 were the models ranking first an alloy every build of which read as failing
  (section 3).
- **The rule chosen on seeds 0–3 is V1 + V2 + V3.** It scores with observation noise, puts the mean of the nine cubes
  in the crack model, and gives the crack model each build's noise from its nine readings. On the check seeds (4–7)
  its effect on R at day 365 is **+0.024 [−0.035, +0.083]** against the recorded rule, so **an effect on R is not
  shown**. Across all seeds it is +0.093 [+0.049, +0.138], but that includes the seeds it was chosen on. Run the other
  way round (exploratory), the rule picks V2 + V3, which gains +0.129 [+0.069, +0.188] on seeds 0–3. Both directions
  choose the nine-cube crack model, but its gain is shown only on seeds 0–3 (on seeds 4–7, +0.032 [−0.024,
  +0.087]).
- **What it clearly fixes is the stated confidence.** Under the recorded rule the recommendations state on average a
  0.82 chance of passing, and 0.56 of their tested parts truly pass. Under V1 + V2 + V3 it is 0.67 against 0.64. The
  Brier score falls from 0.285 to 0.133 on all seeds, and from 0.217 to 0.137 on the check seeds. Final
  recommendations that truly score 0 fall from 36 to 19 of the 119 runs (check seeds: 14 to 11 of 59).
- **V4 (two passing builds) is too strict on its own.** Few alloys have two builds the lab read as passing, so it
  recommends on only 258 of the 1,003 dates, and on none at day 365 in 19 of the 119 runs.
- **A replay changes only the last step.** The planners still chose what to build the recorded way, so the full
  effect needs new campaigns (section 5).

## 1. The five findings, checked

| # | Finding | Holds? | Where |
|---|---|---|---|
| 1 | One noise level per quantity model | **Yes.** Each quantity's model is a BoTorch `SingleTaskGP` with the default homoskedastic `GaussianLikelihood`, so one learned noise level covers every design | `twin/opt/bo7.py` `Fit`; `twin/confirm606.py` `rank` |
| 2 | `bo7.recommend` averages over the latent posterior, without build-to-build scatter | **Yes.** The score is the posterior mean of utility × hard constraints over 512 Sobol draws of the latent function. A new build's scatter (the models' noise) never enters | `confirm606.posterior_scores` |
| 3 | `data_al` trains on one cube per build (`bars_at`), although up to nine are measured | **Yes.** `B["measured"][bars_at]`, the cube the tensile bars are cut from, is the build's only row | `bo7.Data` / `data_al` |
| 4 | Of 81 final recommendations with stated feasibility ≥ 0.99, 16 are truly 0; 68 of the 103 rest on one test | **Yes**, exactly: 81 and 16; 68 of 103 (the 103 are every run but `random_uniform` †'s) | `results606.md` |
| 5 | In the repeats, measured pass/fail disagreed with the truth in 180 of 542 | **Yes**, counting the first build tested after each repeat was sent: 65 read as passing but truly fail, 115 read as failing but truly pass. Over every build of a repeated design it is 192 of 574 | `causes606.json` `repeats` |

## 2. What the measurement does

From all 271,458 cubes in the pilot's 30,162 aluminum builds (`causes606.measurement`):

**Density** reads a little low on average (bias −0.0026, sd 0.029). Its errors grow with porosity in linear units (sd
0.0025 below 0.2 % porosity, 0.084 above 5 %). Near the bar it passes parts that fail: 37 % of cubes with 0.5–1 %
porosity read at or above 0.995. On the model's log scale the scatter is nearly level (sd 0.68–0.89 in every porosity
band, bias −0.03 to −0.22), so one noise level is a fair description of porosity.

**Cracks** are where the reading goes wrong. One polished section often misses sparse cracks, and anything under 0.02
reads as 0:

| True crack density (per mm²) | Cubes | Read as 0 | Read as passing (< 0.05) |
|---|---|---|---|
| under 0.02 | 42,838 | 65 % | 83 % |
| 0.02–0.05 | 143,030 | 60 % | 78 % |
| 0.05–0.08 (fails) | 26,979 | 47 % | **62 %** |
| 0.08–0.12 (fails) | 15,815 | 36 % | **50 %** |
| 0.12–0.2 (fails) | 12,455 | 24 % | **34 %** |
| over 0.2 (fails) | 30,341 | 4 % | 6 % |

So a single reading passes 36 % of the cubes that truly fail on cracks and fails 21 % of those that truly pass. The
error is not symmetric noise. It is a bias toward passing just above the bar, and no amount of modeling one reading per
build removes it.

**The nine cubes are replicates for cracks, not for porosity.** Within a build the true crack density hardly changes
across the nine cubes (median log sd 0.009), but the readings scatter (0.97). The true porosity does change (0.54),
because eight of the nine cubes are printed at settings perturbed around the design's, and the trace doesn't record
those settings.

**One statistic of the nine crack readings, chosen on seeds 0–3 and checked on 4–7** (`causes606.nine_choice`; each
build's reading against its truth):

| Statistic | Seeds 0–3: false pass | false fail | Seeds 4–7: false pass | false fail |
|---|---|---|---|---|
| the bars cube alone (now) | 37.3 % | 21.4 % | 33.8 % | 20.7 % |
| **mean of nine (chosen)** | **19.1 %** | **12.6 %** | **17.9 %** | **10.9 %** |
| log-mean of nine | 48.5 % | 0.5 % | 44.6 % | 0.4 % |
| median of nine | 38.0 % | 3.6 % | 35.1 % | 2.8 % |

The mean halves both errors. The log-mean passes more cracked parts than one reading does, because any section that
reads 0 drags it down; the median passes about as many.

**Build to build:** of 1,228 alloys tested in two or more builds, the truth differs between builds in 286 (23 %): one
build passes and another fails. The lab's reading differs in 579 (47 %).

## 3. Why recommendations fail

A recommendation fails when every tested part of the recommended alloy truly scores 0 (R = 0). Each failure is sorted
by what fails in truth and by why it was recommended: either the lab's own reading passed at least one of its builds
(a measurement error), or every build read as failing and the models still ranked it first (a model error at a new
setting). `random_uniform` is left out (`causes606.summarize`).

| Scope | Failed | Read as passing: cracks misread | both misread | density misread | Read as failing (model error) | Nine-cube mean would have read the cracks |
|---|---|---|---|---|---|---|
| final (day 365), 103 runs | 22 | 11 | 3 | 5 | 3 | 5 of 14 |
| every date, 9 a run | 340 | 85 | 65 | 78 | 112 | 85 of 150 |

- **Measurement is the main cause at the final date:** 19 of the 22 failures had a build the lab read as passing.
  Cracks were misread in 14 of those 19, and in 11 they were the only reading at fault.
- **Model error is an early-year problem.** A third of the failures across all dates (112 of 340) are alloys every
  build of which read as failing, ranked first anyway. 84 of the 112 are at days 120–210, and only 3 at day 365.
- **Almost every failure rests on one test:** 111 of the 112 model errors and 210 of the 228 measurement errors. That
  is Sterling's finding 4 from the other side.
- **Build-to-build scatter can't make R exactly 0.** That needs every tested part to fail, but scatter does lower
  R. Of the 34 final recommendations (the recorded rule as replayed, `random_uniform` aside) tested in two or more
  builds, 26 truly passed in every build (mean R 0.743) and 6 truly failed in every build. In only 2 did the builds
  differ (mean R 0.467). Scatter between builds is common (23 % of the alloys tested twice, section 2), but it rarely
  decides a final pick.
- **Measurement bias:** the crack reading's bias toward passing just above the bar (section 2) is the one cause
  no modeling choice can remove. The nine-cube mean reduces it; more sections or CT would remove it, and that is a
  question for the lab.

## 4. The replay

**Setup.** Each of the 119 finished runs is replayed at its nine recommendation dates (days 120, 150, … 330 and 365),
1,071 dates in all. On 68 of them, all at days 120–270 and 63 of them at days 120 and 150, no new alloy had been
tested yet, or too few builds were back to fit a model. No rule can recommend on those dates, and they score 0 under
every rule. On the other 1,003, the replayed
recorded rule (V0) picks the recorded alloy on 992. The other 11 are near-ties: the recorded alloy is in the replay's
top five each time (second in 7, third in 3, fifth in 1), and a fresh MAP fit and its 512 draws can reorder close
scores.

Every variant is applied to the planner's view on that date: the builds back by then, their nine cubes, and the tests
back by then. The 16 configurations cross four model sets (V0, V2, V3, V2 + V3) with four rules (plain, V1, V4,
V1 + V4). The docstring of [`replay606.py`](replay606.py) defines each variant. V3 has one custom part, for a one-line
reason: BoTorch 0.18 has no heteroskedastic GP, and `train_Yvar` alone fixes the noise at the replicates' and leaves
out the scatter between builds. So the crack model takes GPyTorch's
`FixedNoiseGaussianLikelihood(learn_additional_noise=True)` as `SingleTaskGP`'s likelihood. The whole replay, four
fits and 16 scorings on each date, took 3.2 CPU-h; a fit of all four model sets averages 11 CPU s a date.

**The selection rule, written down before any result was read** (`noise606.py`): the highest mean R at day 365 on
seeds 0–3, every arm and both labs, with a date that has no recommendation scoring 0. Within 0.005 of the best, the
higher monthly mean wins, then the configuration with fewer changes. The check is the paired difference from the
recorded rule on seeds 4–7, run by run, with a 90 % t-interval. V1 + V2 + V3 won on seeds 0–3 by 0.019, so the
tie-breaks were not needed.

### 4.1 Selection and check

R is the true utility of the recommended alloy (the mean over its tested parts by that date). Differences are from the
recorded rule, paired by run, with 90 % t-intervals. The full table, all 16 configurations and three exploratory ones,
is in [`noise606_tables.md`](noise606_tables.md).

| Configuration | Seeds 0–3: R at 365 | Seeds 4–7: R at 365 | Check seeds: difference | All seeds: difference | All seeds: monthly R difference | R = 0 at 365, all seeds | Brier score, check seeds |
|---|---|---|---|---|---|---|---|
| recorded rule (V0) | 0.460 | 0.560 | | | | 0.303 | 0.217 |
| V1 observation noise | 0.579 | 0.560 | −0.000 [−0.050, +0.050] | +0.060 [+0.020, +0.100] | +0.015 [+0.004, +0.026] | 0.218 | 0.197 |
| V2 nine cubes | 0.573 | 0.578 | +0.018 [−0.032, +0.069] | +0.066 [+0.028, +0.104] | +0.034 [+0.020, +0.048] | 0.210 | 0.189 |
| V3 noise by design | 0.507 | 0.576 | +0.016 [−0.011, +0.044] | +0.032 [+0.005, +0.058] | +0.013 [+0.003, +0.023] | 0.252 | 0.203 |
| V4 two passing builds | 0.463 | 0.506 | −0.054 [−0.115, +0.008] | −0.025 [−0.069, +0.019] | **−0.213 [−0.236, −0.189]** | 0.311 | 0.098 (118 made) |
| V2 + V3 | 0.589 | 0.591 | +0.032 [−0.024, +0.087] | +0.081 [+0.040, +0.121] | +0.041 [+0.026, +0.056] | 0.185 | 0.164 |
| **V1 + V2 + V3 (chosen)** | **0.621** | 0.584 | **+0.024 [−0.035, +0.083]** | **+0.093 [+0.049, +0.138]** | +0.039 [+0.022, +0.056] | **0.160** | **0.137** |
| all four | 0.544 | 0.454 | −0.106 [−0.185, −0.028] | −0.010 [−0.061, +0.040] | −0.204 [−0.228, −0.179] | 0.286 | 0.089 (115 made) |
| V4, else the plain rule (exploratory) | 0.471 | 0.568 | +0.008 [−0.037, +0.053] | +0.009 [−0.029, +0.048] | −0.007 [−0.014, −0.001] | 0.252 | 0.208 |

- **On the check seeds the gain in R is not shown.** The recorded rule did unusually badly on seeds 0–3 (0.460, against
  0.560 on seeds 4–7), so the gains on all seeds are mostly gains on the seeds the rule was chosen on. That is the
  reason to check on held-out seeds. The best configuration on the check seeds is V2 + V3 (+0.032), within noise of the
  chosen one.
- **V1, V2 and V3 each raised R on all seeds; none did by more than 0.02 on the check seeds alone.** Of the three,
  V2, the nine cubes, does the most for both R and calibration. V4 alone lowered R.
- **The gain comes from fewer failures.** R = 0 at day 365 falls from 36 to 19 of 119 runs on all seeds, and from 14 to
  11 of 59 on the check seeds (`random_uniform` aside, 22 to 8 of 103, and 8 to 6 of 51). Recommendations made that
  truly fail, over every date: 440 to 363 of 1,003.
- **V4 makes few recommendations, but good ones.** It recommends on 258 of the 1,003 dates, and on none at day 365 in
  19 runs (26 with V2). The ones it makes are well calibrated (Brier 0.098 on the check seeds, and 0.089–0.096 for
  its combinations, against the recorded rule's 0.217), but a date with no recommendation scores 0, and that costs
  0.21 in monthly R.
- **Run the other way round** (exploratory, added after the results were read): chosen on seeds 4–7, the same rule
  picks V2 + V3 (0.591 there, against V1 + V2 + V3's 0.584). On seeds 0–3 that gains +0.129 [+0.069, +0.188] over the
  recorded rule (monthly +0.066 [+0.044, +0.088]). Both directions pick the nine-cube crack model with its own noise.
  Adding V1 is a near-tie on R. What V1 adds is the end of the average overconfidence: on seeds 4–7 the mean stated
  probability is 0.74 against 0.62 actual without it, and 0.66 against 0.62 with it (Brier score 0.164 and 0.137).

![Each configuration's mean R at day 365 on the selection and the check seeds](fig_noise_configs606.png)

### 4.2 Every arm

All seeds, both labs (`saasbo7` ran in the conventional lab only). The full tables, by lab and for the check seeds
alone, are in [`noise606_tables.md`](noise606_tables.md).

| Arm | Runs | R at 365: recorded → chosen | Difference | Monthly R difference | R = 0 at 365: recorded → chosen | Stated → actual pass, recorded | Stated → actual pass, chosen |
|---|---|---|---|---|---|---|---|
| `gpbo7` | 16 | 0.405 → **0.731** | **+0.326 [+0.154, +0.499]** | +0.051 [−0.017, +0.118] | 8 → 1 | 0.875 → 0.593 | 0.732 → 0.696 |
| `gpbo7_cal` | 15 | 0.628 → 0.647 | +0.019 [−0.108, +0.145] | +0.034 [−0.012, +0.079] | 3 → 2 | 0.920 → 0.617 | 0.772 → 0.688 |
| `gpbo7_score` | 16 | 0.579 → 0.571 | −0.008 [−0.031, +0.015] | +0.013 [−0.014, +0.040] | 2 → 2 | 0.791 → 0.589 | 0.669 → 0.633 |
| `gpbo7_ei` | 16 | 0.524 → 0.693 | **+0.169 [+0.029, +0.309]** | **+0.094 [+0.051, +0.136]** | 5 → 1 | 0.917 → 0.585 | 0.735 → 0.733 |
| `bofn7` | 16 | 0.590 → 0.713 | +0.123 [−0.026, +0.273] | +0.047 [−0.001, +0.096] | 3 → 1 | 0.926 → 0.717 | 0.768 → 0.819 |
| `saasbo7` | 8 | 0.765 → 0.646 | −0.119 [−0.304, +0.065] | +0.002 [−0.128, +0.132] | 0 → 1 | 0.893 → 0.676 | 0.787 → 0.735 |
| `random_filtered` † | 16 | 0.644 → 0.662 | +0.018 [−0.051, +0.087] | **+0.051 [+0.010, +0.092]** | 1 → 0 | 0.785 → 0.526 | 0.599 → 0.613 |
| `random_uniform` † | 16 | 0.076 → 0.183 | **+0.106 [+0.005, +0.208]** | +0.002 [−0.035, +0.039] | 14 → 11 | 0.468 → 0.231 | 0.315 → 0.231 |

- **The rule changes the ranking.** Under the recorded rule `gpbo7` had the lowest R of the model-based arms, and part
  1 dropped it from the automated lab on that. Under V1 + V2 + V3 it has the highest (0.731; automated lab 0.800,
  against `bofn7`'s 0.798 and `gpbo7_cal`'s 0.787). Its recommendations, not its search, were at fault: the recorded
  rule had it recommend an alloy that truly scores 0 in 8 of its 16 runs.
- **Under the chosen rule the model-based arms span 0.571 (`gpbo7_score`) to 0.731 (`gpbo7`)**, with
  `random_filtered` (0.662) in the middle. With 8 seeds a lab, a paired test detects only differences of about 0.33
  (section 4.4), so these can't be told apart.
- **Where it does worse:** `saasbo7` (−0.119 [−0.304, +0.065], 8 runs) and, on the check seeds alone, the automated
  lab's `gpbo7_cal`, which lost in each of its 3 check runs (−0.060 [−0.079, −0.041]). Every other arm's interval on the
  check seeds includes 0.
- **Every arm's stated confidence comes closer to what happens**, random search included.

![Each arm's paired difference in R, chosen rule minus recorded rule](fig_noise_arms606.png)

### 4.3 Calibration

Every arm, lab and date, all seeds. "Actual" is the share of the recommended alloy's tested parts that truly pass
every rule.

| Rule | Recommendations | Mean stated | Actual | Brier score | Stated ≥ 0.99: number, actual | Stated 0.9–0.99 | Stated below 0.9 |
|---|---|---|---|---|---|---|---|
| recorded rule (V0) | 1,003 | 0.818 | 0.561 | 0.285 | 621, 0.71 | 129, 0.56 | 253, 0.20 (stated 0.30) |
| V1 | 1,003 | 0.751 | 0.591 | 0.229 | 334, 0.66 | 129, 0.74 | 540, 0.52 (stated 0.55) |
| V2 | 1,003 | 0.778 | 0.626 | 0.194 | 515, 0.82 | 181, 0.73 | 307, 0.25 (stated 0.30) |
| V3 | 1,003 | 0.798 | 0.582 | 0.243 | 430, 0.78 | 256, 0.67 | 317, 0.24 (stated 0.39) |
| V4 | 258 | 0.965 | 0.778 | 0.175 | 182, 0.83 | 51, 0.74 | 25, 0.52 (stated 0.73) |
| **V1 + V2 + V3** | 1,003 | **0.666** | **0.639** | **0.133** | 60, 0.85 | 229, 0.90 | 714, 0.54 (stated 0.55) |

At day 365 alone, the recorded rule states 0.932 and 0.690 truly pass (Brier 0.232). V1 + V2 + V3 states 0.773 and
0.836 truly pass (Brier 0.087), a little under-confident by the year's end.

![Calibration of the recommendation, recorded and chosen rules](fig_noise_calibration606.png)

### 4.4 What this means for the number of seeds

The paired sd of R at day 365 between arms (each lab, every pair of arms but `random_uniform`, 36 pairs) and the
smallest difference a paired t-test detects at 80 % power, two-sided 5 %, unadjusted:

| Rule | Paired sd of R | Detectable with 16 seeds | 24 seeds | 32 seeds | Seeds to detect 0.1 | Seeds to detect 0.2 |
|---|---|---|---|---|---|---|
| recorded rule (V0) | 0.394 | 0.296 | 0.236 | 0.202 | 125 | 33 |
| V1 + V2 + V3 | 0.286 | 0.214 | 0.171 | 0.146 | 66 | 19 |

Pooled over the labs, these numbers hide a large difference between them (part 3's
[`seeds606.md`](../../plan/seeds606.md)). In the automated lab the chosen rule takes R's paired sd from 0.404 to
0.049, because no run but uniform random's recommends a truly failing alloy at day 365 any more. In the conventional
lab it barely moves (0.387 to 0.372): with about 50 tests in the year, most arms still recommend a truly failing alloy
in 1 or 2 of 8 runs. Part 3 uses the per-lab numbers to pick the primary measure and the number of seeds.

## 5. What a replay shows, and what needs new campaigns

**A replay shows only the effect on the recommendation.** It reruns the final step on the data each run already
collected, so it can't show how a variant would change what the planner chose to build. The planners' own models and
acquisitions still ran the recorded way.

To judge the rest takes new campaigns:

- **V1 in the planner.** The acquisition's constraint probabilities with the predictive noise (qLogNEI's feasibility),
  not just the recommendation.
- **V2 and V3 in the planners' models.** The crack model on the mean of nine cubes with its known variance changes every
  pick, not just the last.
- **V4 with the repeats.** A rule that needs two passing builds only works if the lab builds second copies of its
  candidates. The pilot's confirmations (top 3 repeated on days 300/330 or 270/300) are the only repeats it plans
  now. V4 interacts with how many there are and when.
- **Porosity's nine cubes.** They need each cube's settings, which the trace doesn't keep. That takes a trace change
  and then a campaign.

## 6. The choice, and what it means for the benchmark

**Recommend with V1 + V2 + V3 in the full benchmark, and report the recorded rule's R next to it** so that the
benchmark stays comparable with this pilot:

- **It was chosen by the rule written down beforehand.** Its gain in R on the check seeds is not shown
  (+0.024 [−0.035, +0.083]). Chosen the other way round, the rule picks V2 + V3 and gains +0.129 [+0.069, +0.188]
  (exploratory). So both directions choose the nine-cube crack model, though its gain is shown only on seeds 0–3
  (+0.032 [−0.024, +0.087] on seeds 4–7), and V1 adds little to R either way.
  Against the recorded rule, V1 + V2 + V3 clearly shows three things:
  - its stated probabilities mean what they say (Brier score 0.137 against 0.217 on the check seeds). V2 + V3 does
    most of that (0.164), and V1 removes the average overconfidence that is left;
  - fewer final recommendations truly score 0 (19 against 36 of 119 runs);
  - R becomes less noisy between seeds (paired sd 0.286 against 0.394), so the same number of seeds detects smaller
    differences.
- **It costs nothing that matters**: seconds of CPU a date.
- **It changes part 1's picture of `gpbo7`.** Under the recorded rule `gpbo7` had the lowest R of the model-based arms
  and was dropped from the automated lab on it. Under V1 + V2 + V3 it has the highest. The fault was in the
  recommendation, not in `gpbo7`'s search. Part 3's plan keeps `gpbo7` in every lab, whatever the measure.
- **Drop V4 as a gate on the recommendation.** Needing two passing builds leaves many dates with no recommendation and
  lowers R on the check seeds (−0.054 [−0.115, +0.008] alone, −0.106 [−0.185, −0.028] with the other three). As a
  fallback (V4, else the plain rule; exploratory, added after the partial results were read) it changes nothing
  (+0.008 [−0.037, +0.053]). Its strength, that the few recommendations it makes are well calibrated, belongs in the
  planner: spend builds on repeats of the leading alloys. That is a campaign question (section 5).
- **For the lab rather than the models.** The crack reading's bias toward passing just above the bar is the largest
  single cause of failed recommendations, and no modeling choice removes it. The nine-cube mean halves the misreads.
  More sections per cube, or CT, would remove most of the rest. That is worth raising with whoever specifies the lab's
  measurement.
