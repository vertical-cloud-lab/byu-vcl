# Stage 0: the second independent review, and what changed (2026-12-31)

An independent agent reviewed stage 0 and the MS&T level for leaks of the truth, unequal treatment of methods, and
claims the data don't support. It was given the code and the reports, not my conclusions, and it could not edit. A
second reviewer it started did the MS&T level. It used about 2 CPU-minutes. Its scratch scripts were in `/tmp/review2/`;
the one whose numbers are quoted here is kept as [`proxy_corr_s0.py`](proxy_corr_s0.py) with its output
[`proxy_corr_s0.txt`](proxy_corr_s0.txt). Everything is simulated.

It found no planner reading a truth field in a run. It found the fairness and reporting problems below, most severe
first. "Fixed" means code changed and tested; "stated" means the claim was corrected and the gap is said where the
claim was.

| # | Finding | Severity | What changed |
|---|---|---|---|
| 1 | The proxy of `tiered` and `pkgfn3_ga` is the truth's own coefficients times lognormal factors (σ 0.4, median 1), with the truth's functional form and unperturbed penalties, yet was described as "not taken from the truth". It ranks designs almost as the truth's coefficients do: median Spearman 0.96 in both alloys (minimum 0.85 aluminum, 0.60 copper), and 20 of the top 24 the same in aluminum and 22 in copper (medians). `pkgfn3_ga` uses it at every decision to choose which designs its network scores | high | **Stated, not fixed.** Re-measured ([`proxy_corr_s0.txt`](proxy_corr_s0.txt)). Every description now says what it is (`twin/policies.py`, `twin/opt/arms_s0.py`, the plan's stage-0 table, section 5's *Differences that remain*, the README). Replacing it (published coefficients, or a proxy fitted to the start data) is a choice about the method, so it is decision 10 in the plan's section 11, priced |
| 2 | "No planner can read the truth (a test fails if one can)" claims more than the test shows: the model-decision checks had never passed (their only recorded run failed building its input); the committed fast run covered 6 of 10 arms; the checks poison truth *methods*, not the hidden records' data; the scan skips modules, classes and function globals, so `arms_s0._LABS[v["estimate"].lab]` reaches the campaign from a sealed view unseen | high | **Run, fixed in part, stated.** The model-decision checks ran with `NO_TRUTH_SLOW=1`: 7 of 10 passed; the other 3 failed on two faults, both fixed (the scan crashed on JAX arrays in the NUTS models, a test bug; the pKGFN adapter divided by a $0 cost, finding 7) and the three were rerun: 3 of 3 pass ([`../arms/no_truth_slow_rerun.txt`](../arms/no_truth_slow_rerun.txt)), so 10 of 10. Every arm's six-day campaign was rerun on the final code, all 13 arms, with the 5 detector tests: 18 of 18 pass ([`../arms/no_truth_campaigns_after_review2.txt`](../arms/no_truth_campaigns_after_review2.txt)). The claim now says what the test checks and what it can't see; no planner uses `_LABS` or reads the hidden records (checked by reading). Poisoning the data attributes too is left for stage 1 |
| 3 | The `wrong` screen passes none of the designs with positive true utility (all 16 seed × alloy cells; copper passes 0 of 5,000 random designs in 7 of 8 seeds), so `tiered` and `expert` can't make anything of value under it; "half 50 % and 50 %" holds by construction (its factor was fitted on the same samples) | medium | **Stated.** The plan's section 4 and stage-0 table say both. A milder wrong screen is part of decision 10, before stage 5 spends on it. The screens were not tuned to favor a method (the scripts run no planner) |
| 4 | The evidence that the pilot's stuck run finished was missing (`stage0/finish/` not committed), and the plan said both "finished" and "running" | medium-high | **Fixed.** `stage0/finish/` committed (its script, and the run's comparison once it ends); the plan's wording follows the run's real state |
| 5 | "The same picks" and "27 times" go beyond the data: 15 picks from one day-359 state and 18 decisions from two short runs, all on small data; 27× compares a measured cut decision with an *estimated* uncut one; "fast606's cuts only lower" the CPU is contradicted (automated `gpbo7` to day 160: 746.8 CPU s with the cut, 680.7 without); `fast606.py` said 12 picks matched, the plan 15 | medium | **Stated, and one more check run.** A clean SAASBO pair (conventional, seed 0, day 130) kept 8 of 8 picks with an identical row ([`../cut/cut_s0.md`](../cut/cut_s0.md)). The plan, README, `cut_s0.md`, `jobs_s0.py` and `fast606.py` now say: 31 decisions checked, 26 of them on small data; 27× against an estimate; not always lower on short runs; 15 picks (five decisions). The year-long check is the workflow's `cutcheck` group |
| 6 | The held-out model check was described wrongly: the automated lab is seed 1 only (6 runs, 17 run-dates), not seeds 0-3; "0.998 or more" is the 0.99-1.00 bin; the automated coverage gain is V1's alone (the pilot's model with V1 holds the truth 92 % of the time against the new model's 88 %) | medium | **Stated, then measured.** The plan's paragraph says all three; the README no longer says "far better". The other three automated seeds were then finished (4,508 builds, 72 run-dates): the conclusions hold (Brier 0.213 to 0.157, coverage 0.67 to 0.90; the pilot's model with V1 alone 0.92) |
| 7 | The authors' pKGFN adapter would price the CALPHAD step at $0 in a campaign (the engine's estimate for the open node), and the authors divide each value by its cost, so CALPHAD would always win; the frozen test hard-coded $1 | medium-low (not scheduled) | **Fixed.** A $1 floor (`C_FLOOR_USD`, `twin/opt/pkgfn_authors_s0.py`), what the frozen check used. The slow no-truth check had hit exactly this (`ZeroDivisionError`) |
| 8 | The researcher-led planner judged crack-free on the bars cube alone when picking its next base, while the lab's pass reads the nine-cube mean | low-medium | **Fixed.** `policies2.Base2.observed` reads the nine-cube mean when a planner's noise mode is `fixed` (every planner's measured utilities, so this also reaches the other arms' bookkeeping); the expert records the mode at its first decision. Under `noise=pilot` and in old runs, unchanged. New test `test_observed_reads_the_nine_cubes_when_fixed` |
| 9a | MS&T: "worse on 20 of 20" is 14 worse and 6 tied | low | **Fixed** in `msnt606.md` (recounted) |
| 9b | MS&T: "pre-registered" can't be shown: the analysis script, the new planners and the results first appear together in commit `110e185`, and the researcher-led rules were revised after their results were seen | medium | **Stated.** The word is gone; the report says the rules were written first but committed with the results. The revision was already disclosed |
| 9c | MS&T: the plan makes spend to T90 the primary measure at this level, but the report led with B at $100k; Ax reaches T90 in 0 of 20 seeds at κ = 0 | medium | **Fixed.** The report's summary now leads with spend to T90, and says where it can't separate methods |
| 9d | MS&T: "the problem has no other way to fail" is false: density depends on a window of laser settings the screen doesn't see | low | **Fixed** in `planners_new.py`'s docstring and the plan |
| 9e | MS&T: 63.5 % at κ = 1 is the tiered shortlist's cap, not the screen's; a design the screen passes reaches 70.2 % | low | **Fixed**, re-measured: 70.3, 90.7 and 99.2 % at κ = 1, 0.5 and 0 ([`../../msnt/analysis/screen_cap606.txt`](../../msnt/analysis/screen_cap606.txt)) |
| 9f | MS&T: SAASBO's NUTS fit always used seed 0 whatever the run's seed (BoTorch 0.19 samples with NumPyro, which ignores torch's seed) | low (not a bias between methods) | **Fixed**: each fit gets its own key, and the seed-0 runs were re-run (04:27 UTC): 76, 78 and 67 % of the optimum at κ = 0, 0.5 and 1, against 71, 83 and 62 % with key 0 (kept in `msnt/results/superseded_key0/`). Re-running them also found that SAASBO's memory grows from run to run in one process, so the workflow now starts each run in its own process (`run_msnt.py --process-per-run`). The twin's `saasbo7` had the same fault (`twin/opt/bo7.py`; `gpbo7_cal` was already seeded): fixed from stage 0 on (`bo7.SAAS_SEEDED`, set by `arms_s0.install`); `legacy=1` runs keep the pilot's key 0 |
| 9g | MS&T: nothing tests this level for truth reads; the planners are handed the truth object, though none uses it to decide | low | **Stated** in `msnt606.md` |
| 9h | MS&T: the plan counted this session's 19 BOFN runs twice (in "run here" and in the workflow's 53 CPU-h), about 4.5 CPU-h | low | **Fixed** (04:35 UTC): 15 more BOFN runs finished here and are committed (16 seeds at κ = 1; time ran out for 4), and the workflow's job table was re-made from the committed results: 30 jobs, 321 runs, 49.0 CPU-h expected. By 05:05 UTC the last four seeds had run here too: 29 jobs, 317 runs, 48.1 CPU-h |

What it checked and found sound: the sealed view closes the object-reference paths, and `estimate`/`load` read prices
and schedules only; only the expert has `bind`, and its CALPHAD node holds just the key and seed; copper's liquidus
cap follows the installed screen for every planner; simulated thinking time comes from size-based laws, not measured
CPU, so the speed cut can't favor the arms it speeds up; the targets are used only after a run, for scoring; and these
numbers match their sources: 178 runs / 89 jobs / 146.4 (266.0) CPU-h, the screen pass shares, the Brier and coverage
values, the pin's 625 against 630 CPU s, review 1's 11 faults, the arm tests, the MS&T headline numbers and 264 of 600
runs. At the MS&T level every method gets the same starting data, $100k budget, prices and seeds.

Tests after these changes: `test_noisefix606` (17), `test_fast606` (2) and `test_arms_s0` (24, one new) all pass,
43 of 43 ([`../tests_after_review2.txt`](../tests_after_review2.txt)).

**A third, narrower check (2026-12-31, 04:37-04:43 UTC)**, by an independent agent working from the files and
the data: every number in the MS&T level's new BOFN and SAASBO text, recomputed from the run files. No number was
wrong (BOFN minus Ax at κ = 1: +12.46 points at $100k, 4.61 to 20.30, 14 of 16, p = 0.0018; without seed 8, 8.59; the
T80 and T90 spends; 279 runs; 321 left in 30 jobs, 49.06 CPU-h). The 16 seeds were taken in order and stopped by
elapsed time only, and both methods had the same budget, starting data and seeds. Five wording problems, all fixed
in `msnt606.md`, the plan and the README:

1. The plan listed PR 656's κ = 0 and 0.5 gaps in the wrong order (34.6 points is κ = 0, 17.6 is κ = 0.5).
2. "On seed 8 no starting alloy is any good" implied an explanation the data don't support: seeds 4, 7 and 16 start
   lower and Ax still ends at 71, 41 and 85 % on them.
3. "Agree with the talk ... in the spend to reach 90 %": the talk gives no spend to a target, and its standard BO
   was a hand-written EI, not Ax. Now only the $100k result is said to agree with the talk.
4. PR 656's agreement is not independent: same code, seeds and starting data (its seed 8 has the same gap: Ax
   22.4 %, BOFN 92.9 %). Now said where the agreement is claimed.
5. SAASBO's bound counts were compared with Ax on the same seed without saying so; over Ax's 20 seeds the averages
   are 2.6, 2.5 and 1.9, not 1.4-1.7. Now both are given, and "far more often" is "more often".

The check covered the 16-seed numbers. Seeds 15 and 17-19 then ran here too (04:45-04:58 UTC), and since 05:05 the text gives the 20
seeds' numbers, computed by the analysis and cross-checked with the checker's own script, copied here as
[`check20_bofn.py`](../../msnt/analysis/check20_bofn.py) (its output: [`check20_bofn.txt`](../../msnt/analysis/check20_bofn.txt)).
**The $100k result changed:** on 20 seeds the gap is +7.0 (-2.1 to 16.1) points (better on 16 of 20; p = 0.22), not clear of
zero, because BOFN stalled on seed 15 (32 % of the optimum against Ax's 93 %). Spend to T90 still favors BOFN
($26.2k less; p = 0.007). The report, the plan and the README now say so.
