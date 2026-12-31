# Stage 0's faults: causes, fixes, tests (PR 606, 2026-12-31; simulated)

Stage 0's hosted runs (runs 52906387435, 52916234534, 52926088255 and 52933697288, collected in `../results/`) found
four faults. For each: what the runs showed, the cause, found before anything was changed, the fix, its test, and
the stage-0 rows that no longer describe the arm. Checking the speed cut found a fifth, which is described at the end.
Every number here is recomputed from the committed rows or from the scripts in this folder, which say how they were
run. Everything is simulated.

| Fault | Cause | Fix | Test | Stage-0 rows that no longer describe the arm |
|---|---|---|---|---|
| 1. `pkgfn3_ga` tested no new alloys | A bug: on round 8's engine its lots could not find the CALPHAD result they were chosen by, so none was offered for printing | `net6._Six.sim_of` falls back to the composition, then to the planner's memory of the result or, if the result had already left the view, of its features | `twin/tests/test_faults_s0.py` (5) | `conventional_pkgfn3_ga_s0`, `vertical_pkgfn3_ga_s0_d240` |
| 2. `random_filtered` worse with the new noise handling | The random arms searched without aluminum's mineral-burden cap, which every model-based planner's search region has (`pkgfn3_ga` screens over-cap alloys out instead) | `gpbo_ga.RandomUniform.MBS_CAP`: the cap is added to both random arms | `twin/tests/test_faults_s0.py` (3) | all 24 `random_filtered` rows (both labs, both variants); the pilot's 32 random-arm rows |
| 3. `NotPSDError` in `bofn7` | Copper's first `ys` fit had a crack column that was the floor on every row; its range was clamped to 1e-6, sampled crack values landed up to 2.6e7 lengthscales away, and the kernel's distances lost every digit. Not round-off: jitter was already the library's, up to 1e-3 | `bofn7.NodeFit._bounds`: BoTorch's own `Normalize` rule for such a column, bounds [0, 1] (`FLAT_AS_IS`) | `twin/tests/test_faults_s0.py` (2) | `vertical_bofn7_pn_s3_d240`, whose first 17 decisions refit on a constant crack column without crashing; the crashed `conventional_bofn7_pn_s2` is replaced by its rerun |
| 4. The replay test failed on another CPU | Consistent with CPU-dependent BLAS kernels in the GP fits moving the stated mean (up to 1.4e-3 on the hosted runner; shown for 1 of the 2 cases) | Tolerance 2e-3 on the mean, 3/512 on `p_feas`; the pick check stays exact, and part 2's configuration must be the nearest | `test_noisefix606.py` | none (a test only) |
| 5. The speed cut cost `gpbo7` 16 % | The cut raised on every call of a planner with MAP models only and fell back at 8 candidates a call | `fast606.has_ensemble`: the cut only for fully Bayesian models | `test_fast606.py` | their CPU times (`gpbo7`, `gpbo7_score`); B and R come from BoTorch's path either way, and the one pair checked had the same picks |

## Fault 1: `pkgfn3_ga` tested no new alloys

**Seen.** `conventional_pkgfn3_ga_s0` (365 days) and `vertical_pkgfn3_ga_s0_d240` (240 days) tested no new alloy
after the start's builds.

**Cause: a bug, not the method choosing never to finish a build.** `pkgfn3_ga` offers a powder lot for printing only
if the lot's design has an open CALPHAD result (`net3._cands_al` through `net6._Six.sim_of`). Round 8's engine
switches (`a7.ids`, `a7.lots`) file a lot under a new lab design id, keyed by composition and settings, not under
the stream design the planner chose it by. The engine keeps a started design's result visible only when the design's
id is a stream candidate's (`Twin6._keep_visible`), and the stream's pool holds 8,192 results, dropping the oldest.
So the lab design had no result under its id, and the result the planner chose it by had been dropped. Replaying
the hosted run from its day-120 checkpoint with a log of why each lot was passed over (`diag_pkgfn_s0.py`;
`fault1/before_fix_from_d120_cands.jsonl`): at day 133.5, of 26 lots, 16 were under 30 g, 1 was built, and 9 had
"no open-CALPHAD result for its design"; 0 were offered. The method never got to choose: its list of lots to print
was empty. A lookup by composition in the current view was not enough by itself (`first_try_from_d120_cands.jsonl`:
still 0 offered at day 142.5), because the matching stream results had been dropped; the nearest remaining stream
composition was not the same one.

**Fix** (`twin/opt/net6.py`, `_Six.sim_of` and `_Six.admitted`; the planner's side only, so no other arm changes):
when the lot's id has no result, look the composition up among the view's results, then in the planner's own memory
of the results of designs it admitted for powder. The independent review found a gap in that memory: `sim_of` caches
a design's features, so a design can be chosen from its cached features after the stream has dropped its result, and
then `admitted` found no result to remember. `admitted` now remembers the cached features in that case
(`_feat_by_comp`), and `sim_of` reads them last. `bofn7` and the `gpbo7` family are not affected: they request
their own open calculations and read them by composition (`bofn7.calphad`).

**Test.** `test_faults_s0.py`: a lab design finds the result its stream design was chosen by after the stream drops
it; without the planner's memory nothing is found (the fault as it was); a result for the same composition under
another id is found and a composition one grid step away is not; a design chosen from cached features after the
stream dropped its result is found too (the review's case; this test fails without the second fix); round 6's ids are
unchanged.

**Check runs** (this session, seed 0, fresh, with the diagnostic log; `fault1/`). Automated lab to day 240, with the first fix only (`fault1/runs_first_fix/`): 56 new aluminum alloys tested (41 with true utility above 0, the best 0.729), against none before the fix; lots were offered for printing in 221 of its 275 decisions (up to 9 at once). One lot was never offered from day 123.2 on (232 decisions): the gap the review found, fixed since. For scale, `bofn7`'s stage-0 run of the same seed tested 37 by day 240. Conventional lab to day 365: 59 new aluminum alloys tested (37 with true utility above 0, the best 0.770), against none before; lots offered in 127 of 133 decisions, and no lot without a result. `bofn7`'s stage-0 run of the same seed tested 46 (best 0.810). One seed each, so this shows the arm works again, nothing about how good it is. **Rerun with both fixes** (automated lab, seed 0, to day 240; its files replace the first check run's in
`fault1/runs/`, which moved to `fault1/runs_first_fix/`; `fault1/pkfix2_v_cands.jsonl`, summarized by `cands_s0.py`):
lots offered for printing in 215 of 264 decisions (up to 19 at once), and no decision passed a lot over for lacking a
result (232 did in the first check run). 55 new aluminum alloys tested, 41 with true utility above 0, the best 0.709,
none over the cap. The conventional check run never had a lot without a result, so the second fix leaves it as it
was. Their CPU (0.40 and 0.66 CPU-h, with the diagnostic log on a shared runner) is in the stage-2 price's basis
(`../../plan/costs_s0.md`).

## Fault 2: `random_filtered` in the conventional lab

**Seen.** New minus old noise handling over 8 pairs (`../paired_s0.md`): B -0.232 [-0.492, +0.029], R -0.243
[-0.544, +0.058], fail share +0.124 [+0.058, +0.190]. The new variant's final recommendation had a true utility of 0
on 4 of 8 seeds (seeds 0, 1, 3 and 7), the old variant's on 0 of 8. On seeds 0, 3 and 7 no tested new alloy had a
utility above 0: on seed 0 none was feasible, and seeds 3 and 7 had 2 and 1 feasible alloys, each with utility 0.

**Cause: the random arms searched a larger region than every other method.** The model-based planners search
`arms_s0.planner_domain`, which has aluminum's mineral-burden cap (MBS ≤ 0.174), or, for `pkgfn3_ga`, screen
over-cap alloys out (its check runs tested 0 of 115 over the cap); the random arms drew from the composition region
without it, against plan606.md section 5 (the same caps for every method). The truth's feasibility
rule includes the cap (`campaign._al_score`), so an over-cap alloy fails whatever its density and cracking, and 41 %
of uniform draws are over it (2,513 of 6,144 in the replays below). Of the conventional lab's tested new alloys
(traces, 8 seeds; truth used only to classify): new noise handling 267 tested, 124 over the cap (46 %), 19 with
utility above 0; old 243 tested, 75 over the cap (31 %), 40 above 0 (each design counted at its first test; 20 and
41 counting any of its tests).

**Why the new noise handling made it worse** (`filter_s0.py`, `fault2/filter_s0.json`: the filter replayed at the
saved day-120 and day-240 checkpoints of seeds 0 and 1 of both variants, 8 states, 24 calls of 256 draws, each state
under both filters).

- *Is the filter too strict once build scatter is counted?* Not through the scatter: `random_filtered` keeps a draw
  when both models give it at least a 0.5 chance of passing the density and crack bars, and at 0.5 the scatter term
  cannot change pass or fail (Φ(z) ≥ 0.5 exactly when the mean is under the bar, whatever the variance). What
  changes is the crack model's mean (nine-cube means and known variances, the same model every planner uses under the
  new handling). On the same states the new filter passed fewer draws than the old in 7 of 8: all 4 states from
  the new variant's runs (1 against 125; 12 against 38; 15 against 19; 71 against 111, of 6,144) and 3 of the 4
  from the old variant's (0 against 1, 9 against 12, 24 against 25; 16 against 12 the exception).
- *Does it fall back to something poor?* Few draws pass under either filter (new: 0 to 71 of 6,144, and 12 to 24 of
  24 calls short of their 3 picks; old: 1 to 125, and 1 to 24 calls short), so many picks come from the fallback,
  the draws most likely to pass by the product of the two probabilities: 445 of 576 picks under the new filter, 334
  of 576 under the old. That is a sound rule, but neither it nor the filter can see the cap. Over all 8 states the new
  filter's picks were over the cap 208 times of 576 (36 %) and the old filter's 163 (28 %), against 41 % of uniform
  draws: the models steer away from over-cap alloys a little, the new ones less. Seed 0's day 240 was the extreme
  case (58 against 28 of 72). This matches the tested alloys' shares above (46 % against 31 %).
- *Chance?* Not only: the fail-share increase is clear of zero, and the mechanism is visible in the replays. B's own
  interval includes zero, and 8 states of 2 seeds are a small sample.

**Fix** (`twin/opt/gpbo_ga.py`, `RandomUniform.MBS_CAP`, inherited by `RandomFiltered`): the cap is added to the
random arms' region at their first setup, so every method searches the same region. A planner carried on from an
older checkpoint keeps its region; `MBS_CAP = False` gives the old one. Judged on the rule, not on the score: it is
plan section 5's rule, which the code did not follow.

**Test.** `test_faults_s0.py`: both random arms' region equals the planners' (the same caps, `A` and `b`) and every
draw is under the cap; copper's region is unchanged and the switch restores the old region; a resumed planner keeps
its region. The first is the one that catches a missing fix; the other two check that nothing else changes.

**Rows no longer describing it:** all 24 stage-0 `random_filtered` rows (16 conventional, 8 automated, both noise
variants), and the pilot's 16 `random_filtered` and 16 `random_uniform` rows. The MS&T level's feasible-only random
is other code (the talk's benchmark) and is not affected.

**Check run** (this session; seed 0, conventional lab, a year, both noise variants, with the cap; `fault2/runs/`,
scored by `overcap_s0.py` into `fault2/capped_s0.json`, the uncapped rows into `fault2/uncapped_s0.json`). Each tested
25 new alloys, none over the cap, against 23 of 32 and 11 of 32 in seed 0's uncapped stage-0 rows. New noise
handling: B 0.688, R 0.651, 8 alloys with utility above 0 (uncapped: B 0, R 0). Old: B 0.731, R 0.731, 7 above 0
(uncapped: 0.681 and 0.608). Neither reached T90 in the year. One seed each, so this shows that the cap works and the
new variant's seed 0 no longer ends at zero; it says nothing about how far apart the variants are. CPU 0.77 and 0.73
CPU-h. Counted this way (each tested alloy's own `mbs` in the row, the made alloy's), the uncapped rows over all 8
seeds have 121 of 267 and 72 of 243 over the cap, against 124 and 75 from the planners' traces above; borderline
alloys can differ.

## Fault 3: `NotPSDError` in `bofn7`

**Seen.** `conventional_bofn7_pn_s2` (old noise handling) raised `NotPSDError` on day 322 of its hosted run, in
`bofn7._chol` called from `_build_cache`.

**Cause: a parent column that was the same on every row, not round-off.** Rerunning the seed from the start through
the job script (`rerun_notpsd_s0.py`) reproduced the crash on day 322 on this session's AMD EPYC 7763, the CPU model
of the hosted job that crashed. A replay from the day-270 checkpoint with a diagnostic wrapper (`diag_notpsd_s0.py`,
`notpsd_analyze_s0.py`) caught the failing node: **copper's** `ys`, on its first fit, of 3 rows, between day 315 and
day 322 (copper's network had no rows at all at day 315). Copper's crack value is log(x + 0.01) of a crack density,
and all 3 builds read no cracks, so the `log_crack` parent column was log(0.01) on every row. `NodeFit._bounds`
clamped that column's range to 1e-6, so `Normalize` divided it by 2e-7, and the baseline's sampled crack values
(-7.6 to +2.3 on the model's scale) sat up to 2.6e7 lengthscales from the training rows. `_rbf` computes squared
distances as |a|² + |b|² - 2a·b, which at that size keeps none of the digits, so the covariance was wrong rather than
nearly singular: one of the 128 sampled baselines had a smallest eigenvalue of -3.9e-3, recomputing the same matrix
in another order changed entries by up to 0.008, and with the distances computed directly its smallest eigenvalue is
+0.007. The library's own jitter handling was already in place: `_chol` is gpytorch's `psd_safe_cholesky` with 6
tries, adding up to 1e-3 (the default stops at 1e-6). In that run it rescued 1,200 factorizations whose negative
eigenvalues were round-off (median -3e-15) before this one. More jitter would have hidden a covariance that was
wrong, not fixed it.

**Fix** (`twin/opt/bofn7.py`, `NodeFit._bounds`): BoTorch's `Normalize` has a rule for exactly this case ("If the
range of an input dimension is smaller than `min_range`, that input dimension will not be normalized. This is
equivalent to using bounds of `[0, 1]` for this dimension, and helps avoid division by zero errors and related
numerical issues"), but applies it only to bounds it learns itself, and `bofn7` passes its own. `_bounds` now applies
the same rule: a parent column whose rows span less than 1e-6 gets bounds [0, 1], so its values stay on their own
scale. Every other column's bounds are as before. `NodeFit.FLAT_AS_IS = False` gives the old rule. The threshold is
the 1e-6 the old clamp used, not BoTorch's default `min_range` of 1e-8; either catches a column that is exactly
constant, the case that occurs. A column whose range is just above 1e-6 would still be stretched by up to about 1e6
and could lose digits in `_rbf`; computing the distances centered, as gpytorch does, would remove that too (the
smallest eigenvalue of the failing matrix becomes +0.031), but it would move every run by round-off, so it is left
for a decision before stage 2.

**Test.** `test_faults_s0.py`: a constant parent column gets [0, 1] and the other columns are unchanged; on a node like
copper's `ys` (a constant crack column, sampled crack values well away from it, each design twice in the baseline),
the baseline covariance's smallest eigenvalue is round-off and `_chol` factors it. With the old rule the same node's
covariance has a smallest eigenvalue below -0.01 and `_chol` raises `NotPSDError`, so the test catches the fault.

**Can the new noise handling hit it?** Yes. `ys` and `log_el` are plain `NodeFit`s in both versions, and the fault needs
every row of a fit to share a parent value. Under the new handling the crack parent is the mean of a build's nine
cubes, so a constant column needs every cube of every build in the fit to read no cracks. That happens: at day 365,
aluminum's `ys` rows sat exactly at the floor 1 or 2 times in 4 of the 8 new-variant conventional runs, against 30 or
31 of 54 or 55 rows in the old variant's two runs with checkpoints, so for aluminum it looks rarer. For copper, where
the crash happened, too few runs had rows to compare (rows in 4 of the 11 conventional runs by day 365,
`fault3/cu_rows.json`). Both flat cases in stage 0 (below) were in old-noise runs. The fix covers both versions.

**Which runs it touches.** First from the 18 runs whose checkpoints were kept (`flatfits_s0.py`, `fault3/flatfits.json`:
each node's log lists its refits, and a refit on k rows saw the node's first k rows, since `bo7.Fit.update` refits
whenever earlier rows change): no flat refit. The independent review pointed out that this left 7 of the 25 finished
`bofn7`-family runs unchecked, all old-noise. So all 26 were checked again from their per-decision dumps
(`flatdumps_s0.py`, `fault3/flatdumps.json`; each dump holds every node's training rows at that decision, every
decision is dumped, and a model is fitted from 2 rows). Two runs refit on a constant crack column:
`conventional_bofn7_pn_s2` (copper's `ys`, `log_el` and `log_rate`, its 3 decisions before the crash) and
**`vertical_bofn7_pn_s3_d240`** (aluminum's `ys` and `log_el`, its first 17 of 115 decisions, on 3 to 5 rows). The
second never crashed, but under the fix those refits get other bounds, so **its row no longer describes the arm**. It is
not rerun; its hosted run used 0.53 CPU-h, so a rerun with the fix would cost about that. The
other 24 runs never refit on a constant column, so their rows are the same under the fix. The pilot's `bofn7` rows
were not checked; their dumps are not here.

**Rerun** of `conventional_bofn7_pn_s2` with the fix, from its day-315 checkpoint (the fix changes nothing before:
copper had no rows and no aluminum node refit on a constant column) reached day 365 with no error: B 0.741, R 0.717,
47 new aluminum alloys tested, T90 not reached; copper tested 1, none above 0. From day 315 on, the factorizations
needed jitter 246 times, the worst eigenvalue -2.3e-11, round-off (`fault3/chol_jitter_after.json`; before the fix,
`chol_jitter_before.json`). Its row is in `fault3/runs/`, and the paired table now uses it, so conventional `bofn7`
has 8 pairs: new minus old noise handling, B -0.031 [-0.125, +0.063] (it was -0.047 over 7 pairs).

## Fault 4: the replay test on another CPU

**Seen.** In run 52906387435, "2 failed, 41 passed": both failures were cases of one test,
`test_part2_rule_reproduces_the_replays_picks`. The picks matched, but the stated posterior mean differed by more
than 1e-4 (0.289386 against 0.290040 for `vertical_random_filtered_s3` at day 180, 0.651830 against 0.650470 for
`vertical_bofn7_s5` at day 365).

**Cause: consistent with the CPU, through the BLAS kernels, shown for 1 of the 2 cases.** OpenBLAS picks its kernels
by CPU at load, and the round-off moves the L-BFGS-B fits of the GPs, and so the stated means. On this session's AMD
EPYC 7763 all five cases match the replay to within 2.5e-5 with the default kernels, with ATen's default CPU
capability and with NumPy's CPU features off. Forcing OpenBLAS's `Prescott` kernels moves `random_filtered_s3` to
0.289361, close to the hosted 0.289386, with the same picks (`fault4/`, `replay_kernels_s0.py`). Under `Prescott`,
`bofn7_s5` gave 0.650496, 2.6e-5 from the replay, not the hosted 1.36e-3 shift, so that case is not explained; the
picks matched there too.

**Fix** (`twin/tests/test_noisefix606.py`): the pick is still checked exactly; the mean to 2e-3, above the largest
hosted shift (1.36e-3); `p_feas` to 3 of its 512 draws; and the configuration whose mean is nearest must be part 2's
(`V23|obs`). That last check, not the tolerance, is what tells the configurations apart: the nearest other
configuration with the same pick is 2.94e-3 away in `vertical_gpbo7_score_s1`, so a CPU shift of 1.47e-3 or more
toward it would fail the test falsely. (The commit message of 3dc2400 said 2e-3 was under half that gap; it is not.)
It passes under `Prescott`.

## Fault 5: the speed cut never engaged for `gpbo7`

Found while checking the cut (`../slow/cutcheck_s0.md`). Each cut-check pair ran in one job on one CPU model, so
runner CPUs do not explain the difference. `gpbo7_cal` (automated lab, to day 240, the pair where the cut engaged):
0.44 against 0.77 CPU-hours with and without the cut (-43 %), the same tested designs, B and R. `gpbo7` (a year,
where it never engaged): 1.49 against 1.28 (+16 %, one pair), the same designs, B and R. fast606's
counters show why: across stage 0, `gpbo7` and `gpbo7_score` took the cut on 0 calls (every call raised inside it and
fell back to BoTorch's own path, 8 candidates a call instead of the 256 `bo7.Acq` gives a list of MAP models), while
`gpbo7_cal` and `saasbo7` took it on every call (`saasbo7`'s checks sent 20 acquisitions BoTorch's way). Fix
(`twin/opt/fast606.py`, `has_ensemble`): the cut is given only to acquisitions with a fully Bayesian model, so
`gpbo7` and `gpbo7_score` with `fast=1` run exactly as with `fast=0`. Test: `test_fast606.py`, which now also builds
`bo7.Acq` with the cut installed and checks it is given to a fully Bayesian model and not to MAP models. Their
stage-0 CPU times are high, by about 16 % in the one pair measured. Their B and R come from BoTorch's path either
way, but the fallback scored 8 candidates a call instead of 256, which can move the last bits and so, rarely, a pick:
the one pair checked had the same picks.

## Tests

After all five fixes, this session ran the eight test files that cover them and the arms (`test_faults_s0`,
`test_fast606`, `test_arms_s0`, `test_bofn7`, `test_noisefix606`, `test_proxy_s0`, `test_mbs606`, `test_arms606`): 127
passed ([`tests_s0.txt`](tests_s0.txt)). The new tests each fail with their fix removed: fault 1's second fix and fault
3's were checked by reverting them, the speed cut's wiring by dropping `has_ensemble`.
