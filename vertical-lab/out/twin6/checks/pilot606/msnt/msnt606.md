# PR 606, MS&T level: the talk's benchmark with every method (complete: 600 of 600 runs)

**Status (2026-12-31, about 09:45 UTC): complete.** All 600 runs (10 methods, 20 seeds, κ = 0, 0.5 and 1): 283 run
in the 05:05 session and 317 on GitHub-hosted runners (run 52905971763, 600 of 600; collected in 72d57f9 with
`../stage0/results/fetch_s0.py`). Every number in this block was recomputed by `analyze_msnt606.py` from the 600
committed run files (`results/k*/`); `analysis/tables.md`, `analysis/summary.json` and the three figures are
regenerated. The runs' own CPU over all 600 is 32.0 CPU-hours. The authors' pKGFN is not run. Everything is
simulated, and every comparison is exploratory (rules below; paired against standard BO on the same 20 seeds, 90 %
intervals, exact sign-flip p-values).

**In brief, all 600 runs.**

- **Spend to T90, the plan's main measure since the pilot: BOFN with powder reuse is ahead of standard BO at every
  κ.** This level's own rule 1 (below) names B, the talk's measure, and its summary led with B until review 2 (the
  earlier status block says so), so read spend to T90 here as chosen after some of these runs were seen. It reaches T90
  by $100k in 17, 11 and 15 of 20 seeds at κ = 0, 0.5 and 1, against Ax's 0, 6 and 10, and its restricted mean spend
  to T90 is lower by $29.4k (21.2 to 37.6; p = 1.5e-5), $20.7k (11.4 to 30.1; p = 0.0015) and $26.2k (11.5 to 41.0;
  p = 0.007).
- **B at $100k, the talk's measure:** BOFN with reuse 93.0, 85.7 and 90.2 % of the optimum against Ax's 64.3, 74.4
  and 83.2 %; paired, +28.8 points (22.1 to 35.4), +11.3 (0.6 to 22.0; p = 0.084) and +7.0 (-2.1 to 16.1; p = 0.22).
  The gap narrows as κ grows, where the CALPHAD screen misses more of the cracking.
- **Reuse matters where the screen is informative.** BOFN without reuse (ablation) reaches T90 in 12, 7 and 15 of 20
  (with reuse 17, 11 and 15) and is $19.2k, $9.6k and $25.8k ahead of Ax on spend to T90 (intervals clear of zero
  at every κ). Directly, reuse minus no reuse, paired by seed: spend to T90 -$10.2k (-18.8 to -1.6; p = 0.055),
  -$11.1k (-18.1 to -4.1; p = 0.013) and -$0.4k (-5.6 to +4.8; p = 0.90) at κ = 0, 0.5 and 1, and B at $100k +10.0,
  +7.9 and +1.7 points ([`analysis/reuse_t90.txt`](analysis/reuse_t90.txt), added after the independent review). So
  reuse helps at κ = 0 and 0.5 and makes no difference at κ = 1.
- **The other model-based methods are not ahead of Ax.** Plain EI (ablation) is within $5k of Ax on spend to T90 at
  every κ. SAASBO is behind on B at $100k by 9.5, 15.7 and 18.4 points. The hand-written pKGFN stand-in (not the
  authors' method) is level to behind: -5.4, -4.7 and -0.1 points, T90 in 2, 2 and 5 of 20.
- **The screen-bound methods follow the screen.** Tiered CALPHAD screening is 14.3 points ahead of Ax at κ = 0 (the
  screen exactly right), 2.6 behind at 0.5 and 19.0 behind at 1. The researcher-led method leads by 42 points at $25k
  at κ = 0, is level by $100k, and is behind at κ = 0.5 and 1. Uniform and feasible-only random are behind at every κ.

*Earlier status (05:05 UTC, 283 runs; superseded by the block above, kept for the record):*


**Status then (2026-12-31, about 05:05 UTC): partial; the rest was a workflow ready to dispatch.** Run here: all 60 runs
(20 seeds at κ = 0, 0.5 and 1) of uniform random, feasible-only random, the researcher-led method and standard BO
(Ax); all 20 seeds of BOFN with powder reuse at κ = 1; 11 seeds of plain EI at κ = 1; and seed 0 of
every other method at every κ that fit (tiered screening, plain EI, SAASBO and BOFN without reuse at all three; the
pKGFN stand-in at κ = 1 only). That is 283 of the 600 runs, 5.7 CPU-hours of runs and about 6.6 with everything else
this session ran at this level. The other 317 runs, about 48 CPU-hours expected, are 29 jobs of a workflow
([below](#the-workflow-for-the-rest)), which brings the level to about 55 of the ~85 CPU-hours approved. The plan
allowed about 8 CPU-hours here; until about 02:10 UTC three other workers on this runner held this session's two
slots to about 2 (wall time ran 2-2.5 times CPU time). The authors' pKGFN
is not run ([below](#not-run-the-authors-pkgfn): 850-2,700 CPU-hours, ORC). Figures and tables mark a method
"partial" until it has 20 seeds at every κ.

**In brief.**

- **Spend to T90, the plan's primary measure for this level (plan section 6), separates methods only where some
  reach it.** By $100k, Ax reaches T90 (90 % of the optimum) in 0, 6 and 10 of 20 seeds at κ = 0, 0.5 and 1;
  uniform random, feasible-only random and the researcher-led method in at most 1 of 20 at any κ. At κ = 1 that
  puts each of the three $14.8k behind Ax in restricted mean spend (90 % interval 6.9 to 22.8; p = 0.002), and BOFN
  with powder reuse $26.2k ahead of it (next point). At
  κ = 0 almost every run counts as a miss at $100k, so the measure says nothing there. B at $100k, the talk's
  measure, is the companion in the rest of this summary. (Added on 2026-12-31 after review 2: this summary first
  led with B.)
- **The benchmark is the talk's problem exactly:** uniform random repeats PR 656's 44 runs and the talk's 20 purchase
  for purchase, and standard BO (Ax, 20 seeds at each κ) ends close to PR 656's: 64, 74 and 83 % of the optimum at
  $100k at κ = 0, 0.5 and 1, against PR 656's 57, 73 and 82 % (12, 12 and 20 seeds).
- **BOFN with powder reuse against standard BO at κ = 1, 20 paired seeds** (κ = 0 and 0.5 are the workflow's).
  On spend to T90, the main measure, BOFN is clearly ahead: it reaches T90 in 15 of the 20 seeds against Ax's 10, with
  a restricted mean spend $26.2k lower (11.5 to 41.0; p = 0.007), as in PR 656 ($25k; p = 0.005). It also leads at $25k
  and $50k (12.0 and 12.8 points of the optimum; p = 0.01 and 0.002). At $100k, the talk's measure, the means
  are where the talk and PR 656 had them (BOFN 90 %, Ax 83 %; the talk 90 and 84 %, PR 656 91 and 82 %), but
  the paired gap, 7.0 points (-2.1 to 16.1; better on 16 of 20 seeds; p = 0.22), is not clear of zero here,
  unlike PR 656's 8.8 (1.3 to 16.4; p = 0.044). Two seeds on which one method stalled pull it both ways: seed 8
  (Ax 22 % of the optimum, BOFN 93 %) and seed 15 (Ax 93 %, BOFN 32 %; in PR 656, 93 and 69 %). PR 656's runs are
  not independent of these (same code, seeds and starting data). (Added 04:35 UTC on 16 seeds, when the $100k gap
  was 12.5 points, 4.6 to 20.3; brought from 16 to 20 seeds at 05:05 UTC.)
- **Against Ax, 20 paired seeds (comparisons planned before the runs; see the rules below):** uniform random ends 27, 21 and 15 points behind at κ = 0, 0.5 and
  1 (every p < 0.01); feasible-only random 11, 24 and 31 behind; the researcher-led method is level at κ = 0 (+1.6,
  p = 0.76) after leading by 42 points at $25k, and 11 and 26 behind at κ = 0.5 and 1.
- **Both screen-bound methods follow the screen.** Feasible-only random gains 16 points over uniform random when the
  screen is right (κ = 0) and loses 16 when it misses the nucleant's effect (κ = 1), like tiered screening in the PRs.
- **SAASBO** (one seed per κ, re-run on 2026-12-31 with each NUTS fit's own random key; review 2, finding 9f) ended
  at 76, 78 and 67 % of the optimum, below Ax on the same seed at every κ (by 5, 11 and 18 points). The runs it
  replaces, with key 0 at every fit, ended at 71, 83 and 62 %. Its proposals sat on the box's bounds more often
  than Ax's on the same seed (3.0-4.0 of 7 coordinates a step, against 1.4-1.7; Ax's 20 seeds average 1.9-2.6):
  with this few points its sparsity prior keeps the model smooth across the box.

Everything here is simulated. The problem is the MS&T talk's benchmark in
[vertical-cloud-lab/digital-alloy-lab](https://github.com/vertical-cloud-lab/digital-alloy-lab)
(`benchmarks/bofn-prelim/bofn_alloy.py`), copied with PR 652's and PR 656's code (see [SOURCES.md](SOURCES.md) for
commits, paths and the one change). Seven inputs (four composition fractions, the atomizer setting, laser power and
scan speed), a CALPHAD → atomize → print → tensile network, and an objective of strength less 0.3 times a known
critical-mineral burden. A stage costs $10 (CALPHAD), $1,500 (atomize), $2,500 (print) or $200 (tensile test): a new
alloy through all four is $4,210, a new powder lot of a simulated composition $4,200, a reprint of an existing lot
and its test $2,700. κ is how strongly the nucleant suppresses hot cracking in printing, which the CALPHAD screen
can't see (κ = 0: the screen is exactly right; κ = 1: it misses the full effect). Every method starts each seed from
the same data (CALPHAD on 32 compositions and five alloys made and tested, sunk) and has $100k of new spend. There is
no noise, so the best alloy found is the best true value.

## Rules set before the results

Written into [`analyze_msnt606.py`](analyze_msnt606.py) before it first ran, and not changed after. The script was
committed with the results (commit `110e185`), so the order can't be checked from the history (review 2):

1. *B*, the measure: the true objective of the best alloy printed and tensile-tested so far, as a percentage of each
   κ's known optimum ([`optimum606.json`](optimum606.json): 0.4848, 0.5307 and 0.6937 at κ = 0, 0.5 and 1, the
   normalizer PRs 652 and 656 use), against new spend from $0 to $100k on a $250 grid. The starting data are sunk.
2. The figure: per κ, every method's mean over seeds with a 90 % t-interval of the mean. A method with fewer than 20
   seeds is labeled "partial".
3. Targets: T80 and T90, 80 % and 90 % of each κ's optimum. Not 95 %: in PRs 652 and 656 almost no method's mean
   reaches 95 % by $100k, so a 95 % target would say little about spend.
4. Spend to a target, per run: the new spend at which its best tested alloy first reaches the target (0 if the
   starting data already do). A run that never reaches it counts at $100k: the restricted mean spend to $100k, given
   with the share of runs that reach the target.
5. Paired differences against standard BO (Ax), on the seeds both have: B at $25k, $50k and $100k and the restricted
   mean spend to T80 and T90, each with a 90 % paired t-interval, the share of seeds won and lost, and a two-sided
   exact sign-flip permutation p-value. All exploratory: the plan's correction for multiple comparisons is for the
   twin's seven named comparisons, not this level.

Two things were not blind, and are said here so they can be weighed:

- **The researcher-led rules were revised after their first results were seen.** The first version took the best
  starting alloy as its base whether or not the screen passed it. The best starting alloy fails the screen in 18-19
  of the 20 seeds at each κ, and a one-factor step from a screen-failing composition nearly always fails it too, so
  in most seeds the first version never left its starting composition and only tuned the process (κ = 0 seeds 1-5:
  23-36 compositions screened out, no new alloy made). Its mean B at $100k was 28 %, 48 % and 72 % at κ = 0, 0.5 and 1. The
  revision ([`planners_new.py`](src/msnt606/planners_new.py), `run_researcher`) starts from the best tested alloy the
  screen passes and works through known screen-passing systems first, as round 6g's `expert` does. It was written to
  fix that fault, not tuned on results, but it was adopted after they were seen. Only the revision's runs are kept.
- **T80 and T90 were chosen after reading the PRs' tables** (rule 3), though before any model-based run here.

**Nothing here tests the planners for truth reads.** As in the PRs' code, every planner is handed the truth object
with its starting data (`initial()`), and none reads it to decide (checked by reading, review 2); unlike the
twin, this level has no test that would fail if one did.

## Methods and where each stands

| Method (file name) | Code | Required | Run here: seeds at κ = 0 / 0.5 / 1 | Left for the workflow: jobs, runs, expected CPU-h |
|---|---|---|---|---|
| Uniform random (`random`) | PR 656 `random_stored.py` (the stored `policies.run('random')`) | required | 20 / 20 / 20 | none (all 60 done here) |
| Feasible-only random (`random_feasible`) | new (`planners_new.py`) | required | 20 / 20 / 20 | none (all 60 done here) |
| Tiered CALPHAD screening (`tiered`) | PR 656 `tiered_lib.py` | no | 1 / 1 / 1 | 3 jobs, 57 runs, 1.8 CPU-h |
| Researcher-led, one factor at a time (`researcher`) | new (`planners_new.py`) | no | 20 / 20 / 20 | none (all 60 done here) |
| Standard BO (Ax 1.4.0 defaults) (`ax_bo`) | PR 656 `ax_standard_bo.py` | required | 20 / 20 / 20 | none (all 60 done here) |
| Plain EI (`ei`) | PR 652 `policies_opt.py`, `ei_nofloor` | no | 1 / 1 / 11 | 3 jobs, 47 runs, 0.3 CPU-h |
| SAASBO (`saasbo`) | new (`planners_new.py`) | required | 1 / 1 / 1 | 3 jobs, 57 runs, 7.4 CPU-h |
| BOFN without reuse (full pipeline) (`eifn`) | PR 656 `bofn_reuse.py`, `reuse=False` | no | 1 / 1 / 1 | 3 jobs, 57 runs, 1.4 CPU-h |
| BOFN with powder reuse (`bofn_reuse`) | PR 656 `bofn_reuse.py` | no | 0 / 0 / 20 | 4 jobs, 40 runs, 9.5 CPU-h |
| pKGFN, the twin's hand-written stand-in (not the authors') (`pkgfn_twin`) | PR 652 `policies_opt.py`, `pkgfn` | no | 0 / 0 / 1 | 13 jobs, 59 runs, 27.7 CPU-h |
| pKGFN, the authors' code | PR 656 `pkgfn_authors.py` + `frazier-lab/partial_kgfn` `501924b` | no | not run | not in the workflow: 850-2,700 CPU-h for 60 runs (ORC) |

"Required" marks the methods the brief said must be present. Code and commits for each are in
[SOURCES.md](SOURCES.md); the new planners' rules are in the docstring of
[`src/msnt606/planners_new.py`](src/msnt606/planners_new.py).

## Results so far

*(2026-12-31, 09:45 UTC: the figure is regenerated from all 600 runs; the table below is from the 283 runs of
05:05 UTC. `analysis/tables.md` has every method at 20 seeds and every κ, from the committed files.)*

![Best alloy against new spend, every method, one panel per kappa](analysis/fig_best_vs_spend.png)

*Best alloy printed and tested so far, as % of each κ's optimum, against new spend. Lines are means over seeds, bands
90 % t-intervals of the mean (none for a single seed). The legend gives each method's seeds at κ = 0 / 0.5 / 1; a
method with fewer than 20 at any κ is marked "partial". Dotted lines: T80 and T90. Below zero: no alloy yet better
than a failed one (a failed alloy's utility is negative).*

B, the best alloy tested so far, as % of the optimum: mean over seeds (90 % t-interval):

| Method | κ | Seeds | B at $25k | B at $50k | B at $100k | Reach T80 / T90 by $100k |
|---|---|---|---|---|---|---|
| Uniform random | 0 | 20 | 20 (9-30) | 25 (15-35) | 37 (29-46) | 0 % / 0 % |
| Uniform random | 0.5 | 20 | 37 (26-48) | 44 (35-53) | 53 (45-62) | 10 % / 0 % |
| Uniform random | 1 | 20 | 52 (43-62) | 61 (54-68) | 68 (65-72) | 15 % / 0 % |
| Feasible-only random | 0 | 20 | 22 (11-33) | 34 (24-45) | 53 (45-62) | 5 % / 0 % |
| Feasible-only random | 0.5 | 20 | 25 (14-36) | 35 (25-45) | 51 (43-59) | 0 % / 0 % |
| Feasible-only random | 1 | 20 | 40 (28-51) | 44 (34-54) | 52 (44-60) | 10 % / 0 % |
| Tiered CALPHAD screening | 0 | 1 | 42 | 86 | 86 | 100 % / 0 % |
| Tiered CALPHAD screening | 0.5 | 1 | 85 | 85 | 85 | 100 % / 0 % |
| Tiered CALPHAD screening | 1 | 1 | 33 | 66 | 66 | 0 % / 0 % |
| Researcher-led | 0 | 20 | 51 (44-59) | 62 (55-70) | 66 (59-73) | 25 % / 5 % |
| Researcher-led | 0.5 | 20 | 49 (42-56) | 59 (53-66) | 63 (57-70) | 15 % / 0 % |
| Researcher-led | 1 | 20 | 51 (43-58) | 55 (48-62) | 57 (51-63) | 10 % / 0 % |
| Standard BO (Ax) | 0 | 20 | 9 (2-16) | 33 (23-43) | 64 (57-71) | 30 % / 0 % |
| Standard BO (Ax) | 0.5 | 20 | 30 (19-40) | 49 (39-60) | 74 (66-83) | 60 % / 30 % |
| Standard BO (Ax) | 1 | 20 | 48 (36-60) | 64 (54-74) | 83 (76-91) | 80 % / 50 % |
| Plain EI | 0 | 1 | 29 | 83 | 93 | 100 % / 100 % |
| Plain EI | 0.5 | 1 | 59 | 77 | 86 | 100 % / 0 % |
| Plain EI | 1 | 11 | 47 (30-64) | 60 (42-78) | 73 (56-89) | 64 % / 45 % |
| SAASBO | 0 | 1 | 29 | 44 | 76 | 0 % / 0 % |
| SAASBO | 0.5 | 1 | 38 | 38 | 78 | 0 % / 0 % |
| SAASBO | 1 | 1 | 33 | 33 | 67 | 0 % / 0 % |
| BOFN without reuse | 0 | 1 | 59 | 87 | 97 | 100 % / 100 % |
| BOFN without reuse | 0.5 | 1 | 47 | 73 | 88 | 100 % / 0 % |
| BOFN without reuse | 1 | 1 | 39 | 91 | 97 | 100 % / 100 % |
| BOFN with powder reuse | 1 | 20 | 60 (49-72) | 77 (67-87) | 90 (83-97) | 85 % / 75 % |
| pKGFN stand-in (not the authors') | 1 | 1 | 78 | 78 | 85 | 100 % / 0 % |

Full tables (spend to T80 and T90, every κ) are in [`analysis/tables.md`](analysis/tables.md).

![Share of seeds that have reached T80 and T90 against new spend](analysis/fig_reach_vs_spend.png)

*Spend to the target: for each method, the share of its seeds whose best tested alloy has reached T80 (top) or T90
(bottom) by each new spend. A run that never reaches the target by $100k keeps its line below 100 %. Methods marked
"partial" have fewer than 20 seeds (one, for most of them).*

**Paired against standard BO (Ax), the planned comparison.** There are 20 pairs at every κ for uniform
random, feasible-only random and the researcher-led method, 20 at κ = 1 for BOFN with powder reuse, and 11 at κ = 1
for plain EI. Method minus Ax, B at $100k
in points of the optimum (90 % paired t-interval; share of seeds better / worse; sign-flip p), from
[`analysis/tables.md`](analysis/tables.md):

| Method | κ = 0 | κ = 0.5 | κ = 1 |
|---|---|---|---|
| Uniform random | -27.2 (-37.8 to -16.7); 10 / 90 %; p = 0.0005 | -21.2 (-31.9 to -10.5); 15 / 85 %; p = 0.003 | -14.8 (-23.4 to -6.2); 15 / 85 %; p = 0.009 |
| Feasible-only random | -10.8 (-22.6 to 1.0); 35 / 65 %; p = 0.13 | -23.5 (-36.0 to -10.9); 20 / 80 %; p = 0.005 | -31.1 (-42.0 to -20.1); 10 / 90 %; p = 0.0002 |
| Researcher-led | +1.6 (-7.1 to 10.2); 50 / 50 %; p = 0.76 | -11.2 (-20.3 to -2.0); 30 / 70 %; p = 0.05 | -26.3 (-34.1 to -18.5); 5 / 95 %; p < 0.0001 |
| Plain EI | (1 pair) | (1 pair) | -3.3 (-10.1 to 3.4), 11 pairs; 45 / 55 %; p = 0.38 |
| BOFN with powder reuse | (none yet) | (none yet) | +7.0 (-2.1 to 16.1), 20 pairs; 80 / 20 %; p = 0.22 |

The researcher-led method leads Ax early wherever the screen is anywhere near right: by 42.2 points at $25k at κ = 0
(34.6 to 49.8) and 19.4 at κ = 0.5 (10.7 to 28.1); Ax overtakes it by $100k. Every other method has one pair so far,
which the figure below shows but which tests nothing.

![Paired differences against Ax at $100k](analysis/fig_paired_vs_ax.png)

*Method minus Ax at $100k on the seeds both have, points of the optimum, with a 90 % paired t-interval (exploratory).
A dot without a bar is a single pair.*

## Compared with the talk's figure and PRs 652 and 656

**Same code, same problem.** Uniform random repeats PR 656's re-run and the talk's stored runs purchase for purchase
(PR 656: 12, 12 and 20 runs at κ = 0, 0.5 and 1; the talk: 20 at κ = 1; all identical, [`analysis/repro606.md`](analysis/repro606.md)),
so the copied benchmark, its starting data and its seeds are the ones the talk and the PRs used. The model-based
methods don't repeat seed for seed across machines: of 61 model-based runs compared with a committed run of the same code and
seed, one is identical (an Ax run at κ = 0). The others depart from the committed run somewhere between their 1st
and 12th purchase: BOFN with reuse at κ = 1, seed 0 makes the same six purchases, then its seventh alloy scores 0.5335 against 0.5343, and the two
runs end at 99.9 % and 97.4 % of the optimum. Both sides used one thread. The package versions are the same (PR 656's
runs record them); they don't record their CPU, and the likeliest cause is floating-point differences between
processors, which BO amplifies once two proposals differ in the fourth decimal. So this level is comparable with the
PRs as distributions over seeds, not run by run.

**At $100k, % of the optimum (mean over seeds; seeds in parentheses).** "Talk" is the talk's stored, hand-written
planners; "PRs" is the same code as here, run by PR 652 or 656 (scored by this level's rules in
[`analysis/ref_tables.md`](analysis/ref_tables.md)); "here" is this level so far.

| Method | Talk: κ = 0 / 0.5 / 1 | PRs, same code: κ = 0 / 0.5 / 1 | Here: κ = 0 / 0.5 / 1 |
|---|---|---|---|
| Uniform random | – / – / 68 (20) | 36 (12) / 52 (12) / 68 (20) | 37 (20) / 53 (20) / 68 (20) |
| Feasible-only random | – / – / – | – / – / – | 53 (20) / 51 (20) / 52 (20) |
| Tiered CALPHAD screening | 85 (12) / 78 (12) / 63 (20) | 79 (12) / 72 (12) / 65 (20) | 86 (1) / 85 (1) / 66 (1) |
| Researcher-led | – / – / – | – / – / – | 66 (20) / 63 (20) / 57 (20) |
| Standard BO (Ax) | 71 (12) / 78 (12) / 84 (20) | 57 (12) / 73 (12) / 82 (20) | 64 (20) / 74 (20) / 83 (20) |
| Plain EI | – / – / – | 74 (4) / – / 80 (20) | 93 (1) / 86 (1) / 73 (11) |
| SAASBO | – / – / – | – / – / – | 76 (1) / 78 (1) / 67 (1) |
| BOFN without reuse | 79 (12) / 87 (12) / 86 (20) | – / – / – | 97 (1) / 88 (1) / 97 (1) |
| BOFN with powder reuse | 86 (8) / 87 (8) / 90 (20) | 92 (9) / 95 (8) / 91 (20) | – / – / 90 (20) |
| pKGFN stand-in (not the authors') | 57 (12) / 66 (12) / 84 (20) | 54 (8) / – / 84 (20) | – / – / 85 (1) |

Talk: the stored runs behind the MS&T talk's figure and its README's tables. Its "standard BO" was the hand-written EI
(with the output-scale floor), its "BOFN, full pipeline" and pKGFN the hand-written planners, so those cells are the
nearest method rather than the same code. PRs: PR 656's library code for Ax, tiered, BOFN with reuse and random; PR
652's optimized hand-written searches for plain EI (`ei_nofloor`) and the pKGFN stand-in. PR 652's hand-written
full-pipeline BOFN (`eifn`, other code than here) ended at 89 % (12 seeds) and 88 % (20) at κ = 0 and 1.

**The talk's figure.** Its κ = 1 means at $100k were BOFN with powder reuse 90 %, BOFN full pipeline 86 %, pKGFN 84 %,
standard BO 84 %, random 68 % and tiered screening 63 % (20 seeds). Its standard BO was the hand-written EI; Ax's
defaults give 82 % (PR 656) and PR 652's optimized EI 80 % without its output-scale floor (73 % with it), so the
talk's 84 % was not low. The ordering BOFN with reuse > standard BO ≈ pKGFN stand-in > random > tiered at κ = 1 holds in
every version so far. Here, with 20 seeds, uniform random (68 %) and Ax (83 %) at κ = 1 sit where
the talk's random and standard BO did, and BOFN with reuse's 20 seeds (90 %) sit at the talk's 90 % and
PR 656's 91 %. Tiered screening's one seed (66 %) is at PR 652's ceiling for it (63.5 % on average, 57-68.5 % by
seed). The single seeds of BOFN without reuse (97 %) and the pKGFN stand-in (85 %) are in the range of the talk's
means, and say nothing about their order.

**BOFN against standard BO.** At κ = 1, on 20 paired seeds here (seeds 0-14 and 16 ran first, 15 and 17-19 last,
when time allowed; none was chosen by result), BOFN with powder reuse is ahead of Ax early: 12.0 points of the
optimum at $25k (90 % paired interval 4.8 to 19.2; p = 0.01) and 12.8 at $50k (6.8 to 18.8; p = 0.002). It needs
$12.5k less to reach T80 (1.4 to 23.6; p = 0.065) and $26.2k less to reach T90 (11.5 to 41.0; p = 0.007), reaching T90 by $100k in
15 of the 20 seeds against Ax's 10 (T80: 17 against 16). By $100k Ax has narrowed the gap to 7.0 points
(-2.1 to 16.1; better on 16 of 20 seeds, worse on 4; p = 0.22): the means, BOFN 90 % and Ax 83 % of the
optimum, are where the talk and PR 656 had them, but the paired interval includes zero. Two seeds on which one
method stalled pull the $100k mean both ways: on seed 8 Ax ends at 22 % against BOFN's 93 %, and on seed 15 BOFN
ends at 32 % against Ax's 93 %. The median gap is 6.6 points. (On 16 seeds, before 15 and 17-19 ran, the gap at
$100k was 12.5 points, 4.6 to 20.3, p = 0.002, and this report said BOFN was ahead at every spend; seed 15 changed
that.) The same code's runs in PR 656, scored by this level's rules: 8.8 points at $100k at κ = 1 (1.3 to 16.4;
better on 15 of 20 seeds; p = 0.044) and $25k less to T90 (p = 0.005), and also 17.6 points at κ = 0.5 (8 pairs;
2.0 to 33.3; p = 0.039) and 34.6 at κ = 0 (9 pairs; 21.4 to 47.8; 9 of 9; p = 0.004). PR 656's runs are not
independent of these: same code, seeds and starting data (its seed 8 has the same gap, Ax 22.4 % and BOFN 92.9 %,
and its seed 15 a smaller one the same way, 93.4 and 68.7 %), run on other machines, where model-based runs don't
repeat purchase for purchase. The talk's figure had BOFN with reuse 6 points above its standard BO at κ = 1 (90 %
against 84 %, not paired; its standard BO was a hand-written EI, not Ax, and it gives no spend to a target). So, at
κ = 1: on the main measure, spend to T90, the runs here agree with PR 656 that BOFN with powder reuse gets there for
about $25k less; at $100k they agree with the talk and PR 656 on the means but can't separate the two methods in a
paired test. κ = 0 and 0.5 are not tested here until the workflow runs them, and none of this is corrected for multiple
comparisons (rule 5: exploratory). BOFN without reuse has one seed per κ here (97, 88 and 97 %, against Ax's 80, 89
and 85 % on those seeds); PR 656 had none of it in the library version. The pKGFN stand-in (PR 652, 20 seeds at κ = 1) starts faster than Ax
(16.1 points ahead at $25k; 8.0 to 24.3) and ends level (1.7 at $100k; -6.6 to 9.9; p = 0.73). Tiered screening is
17.3 points behind Ax at κ = 1 (p = 0.002) and 21.7 ahead at κ = 0 (12 pairs; p = 0.044), where its screen is right:
PR 652 showed its shortlist caps it at 63.5 % of the optimum at κ = 1 (82.1 % at κ = 0.5, 87.3 % at κ = 0). The
best design the screen itself passes reaches 70.3, 90.7 and 99.2 % ([`analysis/screen_cap606.txt`](analysis/screen_cap606.txt);
corrected 2026-12-31, review 2: this report and the plan had given 63.5 % as the screen's cap).

**The new methods.** Their pairing with Ax is above. One more pairing, exploratory and not planned, is with
uniform random on the same seeds and starting data (20 pairs; B at $100k, points of the optimum, 90 % paired
t-interval, sign-flip p):

| Method minus uniform random | κ = 0 | κ = 0.5 | κ = 1 |
|---|---|---|---|
| Feasible-only random | +16.4 (5.9 to 27.0), p = 0.014 | -2.3 (-12.3 to 7.7), p = 0.7 | -16.3 (-22.3 to -10.3), worse on 14 of 20 and tied on 6, p = 0.0001 |
| Researcher-led | +28.8 (18.1 to 39.5), better on 18 of 20, p = 0.0002 | +10.0 (-0.6 to 20.7), p = 0.12 | -11.5 (-18.9 to -4.1), p = 0.012 |

Both follow the screen. Restricting random search to what the screen passes helps when the screen is right (κ = 0)
and costs 16 points when it misses the nucleant's effect (κ = 1), where the best alloys are among those it rejects:
the screen's own cap (the best design it passes reaches 70.3 % of the optimum at κ = 1). The researcher-led method is the fastest starter when the screen
is right: at $25k it is 42.2 points ahead of Ax at κ = 0 (34.6 to 49.8) and level with PR 656's runs of BOFN with reuse
on the same seeds (+4.7; -7.2 to 16.6; 9 pairs), but by $100k Ax has caught up (+1.6) and those BOFN runs are 31.5
points ahead (9 of 9). At κ = 1 it ends below uniform random. SAASBO, with one seed per κ (re-run with each NUTS
fit's own random key), ended at 76, 78 and 67 % of the optimum, 5, 11 and 18 points below Ax on the same seeds; the
runs with key 0 at every fit had ended at 71, 83 and 62 % (kept in `results/superseded_key0/`, not analyzed). Its
proposals sat on the box's bounds more often than Ax's (4.0, 3.9 and 3.0 of 7 coordinates a step on average at
κ = 0, 0.5 and 1, against 1.4, 1.4 and 1.7 for Ax on the same seed and 2.6, 2.5 and 1.9 over Ax's 20 seeds; 3.0,
3.8 and 4.2 in the key-0 runs). In the key-0 runs its fitted
inverse length scales stayed between 0.2 and 4.2 on inputs scaled to [0, 1] (length scales of 0.24 and longer), so
its model is smooth across the box and the acquisition's maximum often lands on a face or a corner. With 5 to 28
points in 7 dimensions that is what its sparsity prior does, not a fault found in the code, but it may make SAASBO a
poor fit for this budget; 20 seeds will say.

## CPU per run

CPU seconds of one run: `time.process_time()` of the run's process for that run alone (one thread), on this
session's runner (AMD EPYC 7763, 4 vCPUs, 16 GB). Until about 02:10 UTC the runner was shared with three other
workers (load average 12-13), so wall time ran 2-2.5 times CPU time; after that the load fell to about 4 and wall
time equaled CPU time. The PRs' column is wall seconds per run on their own runners, for comparison. Where a method was not
timed at a κ here the workflow plans with an estimate, marked "est" (the basis is in `jobs_msnt606.py`).

| Method | κ | Runs here | CPU s per run here: mean (min-max) | Wall s here: mean | Process's peak resident MB | PR's wall s per run: median (runs; source) | Workflow plans with (CPU s) |
|---|---|---|---|---|---|---|---|
| Uniform random | 0 | 20 | 12 (10-14) | 23 | 751 | 20 (12; PR 656 `random_stored`) | 12 |
| Uniform random | 0.5 | 20 | 12 (11-14) | 29 | 752 | 16 (12; PR 656 `random_stored`) | 12 |
| Uniform random | 1 | 20 | 12 (11-15) | 36 | 752 | 14 (20; PR 656 `random_stored`) | 12 |
| Feasible-only random | 0 | 20 | 0 (0-0) | 0 | 752 | – | 1 |
| Feasible-only random | 0.5 | 20 | 0 (0-0) | 0 | 752 | – | 1 |
| Feasible-only random | 1 | 20 | 0 (0-0) | 0 | 752 | – | 1 |
| Researcher-led | 0 | 20 | 0 (0-0) | 0 | 677 | – | 1 |
| Researcher-led | 0.5 | 20 | 0 (0-0) | 0 | 677 | – | 1 |
| Researcher-led | 1 | 20 | 0 (0-0) | 0 | 677 | – | 1 |
| Standard BO (Ax) | 0 | 20 | 26 (20-33) | 51 | 718 | 38 (12; PR 656 `ax_ei`) | 26 |
| Standard BO (Ax) | 0.5 | 20 | 25 (17-31) | 35 | 722 | 41 (12; PR 656 `ax_ei`) | 25 |
| Standard BO (Ax) | 1 | 20 | 23 (13-31) | 24 | 725 | 29 (20; PR 656 `ax_ei`) | 23 |
| Tiered CALPHAD screening | 0 | 1 | 115 | 261 | 719 | 134 (12; PR 656 `tiered_lib`) | 115 |
| Tiered CALPHAD screening | 0.5 | 1 | 114 | 264 | 718 | 104 (12; PR 656 `tiered_lib`) | 114 |
| Tiered CALPHAD screening | 1 | 1 | 107 | 179 | 718 | 109 (20; PR 656 `tiered_lib`) | 107 |
| Plain EI | 0 | 1 | 21 | 26 | 710 | 15 (4; PR 652 `ei_nofloor`) | 21 |
| Plain EI | 0.5 | 1 | 23 | 38 | 709 | – | 23 |
| Plain EI | 1 | 11 | 23 (18-27) | 52 | 732 | 41 (20; PR 652 `ei_nofloor`) | 23 |
| SAASBO | 0 | 1 | 468 | 1067 | 4592 | – | 478 |
| SAASBO | 0.5 | 1 | 415 | 381 | 4654 | – | 453 |
| SAASBO | 1 | 1 | 227 | 179 | 5029 (after the κ = 0.5 run in the same process) | – | 463 |
| BOFN without reuse | 0 | 1 | 85 | 89 | 910 | 65 (12; PR 652 `eifn`, other code) | 85 |
| BOFN without reuse | 0.5 | 1 | 91 | 97 | 906 | – | 91 |
| BOFN without reuse | 1 | 1 | 95 | 184 | 891 | 125 (20; PR 652 `eifn`, other code) | 96 |
| BOFN with powder reuse | 0 | 0 | – | – | – | 765 (9; PR 656 `bofn_reuse_lib`) | 854 (est) |
| BOFN with powder reuse | 0.5 | 0 | – | – | – | 799 (8; PR 656 `bofn_reuse_lib`) | 854 (est) |
| BOFN with powder reuse | 1 | 20 | 725 (521-1012) | 850 | 1001 | 785 (20; PR 656 `bofn_reuse_lib`) | 854 |
| pKGFN stand-in (not the authors') | 0 | 0 | – | – | – | 2063 (8; PR 652 `pkgfn`) | 1175 (est) |
| pKGFN stand-in (not the authors') | 0.5 | 0 | – | – | – | – | 1958 (est) |
| pKGFN stand-in (not the authors') | 1 | 1 | 1957 | 4693 | 842 | 3438 (20; PR 652 `pkgfn`) | 1958 |

- **pKGFN stand-in:** 1,958 CPU-s (33 CPU-minutes) at κ = 1, inside PR 652's 25-40 CPU-minutes a run. It is the
  costliest method in the workflow (28 of its 53 CPU-hours).
- **BOFN with reuse costs about 7.6 times BOFN without it** (725 CPU-s a run over 20 seeds, 521-1,012, against 96
  at κ = 1): the reuse option searches each existing powder lot separately (`optimize_acqf_mixed`, one fixed-feature
  set per lot), and the lots accumulate. The workflow still plans it at seed 0's 854 CPU-s at every κ, a little
  above the 20 seeds' mean. Its timing at κ = 0 and 0.5 and the pKGFN stand-in's are estimates: the runs that would
  have measured them didn't fit before this session's deadline. PR 656's wall times for BOFN with reuse are the same
  at every κ (765-799 s).
- **SAASBO** took 453-478 CPU-s a run with key 0 at every fit and 227-468 with each fit's own key, nearly all of it
  the NUTS fit (6-22 CPU-s a step). Its peak resident memory was 4.5-4.7 GB for a run in a fresh process, and it
  stays under its 8 GB address-space cap only with `MALLOC_ARENA_MAX=2` ([ENV.md](ENV.md)). **Its memory grows from
  run to run in one process:** the re-runs' first process ran κ = 0 under a 6 GB cap and then ran out of memory in
  its second and third runs, and in a second process under 8 GB the second run's address space reached 6.2 GB. So
  since 2026-12-31 the workflow starts each run in a process of its own (`run_msnt.py --process-per-run`).
- `eifn`'s log lines say `bofn_reuse`: it is the same code (`bofn_reuse.py` with `reuse=False`), whose log names
  itself; its result files say `eifn`.

## The workflow for the rest

[`vertical-lab/ci/msnt606.yml`](../../../../../ci/msnt606.yml), modeled on `ci/pilot606.yml`: started by hand only
(`workflow_dispatch`), plain GitHub-hosted runners (`ubuntu-latest`), no secrets beyond `GITHUB_TOKEN`. **A person has
to copy it to `.github/workflows/msnt606.yml` first** (the Claude app can't write there), and this directory's
results must be committed on the branch, since the workflow skips the runs it finds there.

- `plan` lists the jobs with runs still to do ([`jobs_msnt606.py`](jobs_msnt606.py) `list`) and writes the job table
  to the run's summary.
- `run` is a matrix, one job per method, κ and chunk of seeds, each sized so that it plans at most 4 CPU-hours at 1.5
  times the CPU per run measured here (so at the measured rate it needs at most 2.7). It installs the pinned
  environment (Python 3.14.4, `torch==2.16.0+cpu` from PyTorch's CPU index, then `requirements.txt`), restores the
  runs a previous dispatch finished if `resume_run_id` is set, and runs `src/msnt606/run_msnt.py` over its seeds,
  each run in a single-threaded process of its own (`--process-per-run`, added 2026-12-31: SAASBO's memory grows from
  run to run in one process) under an address-space cap (4 GB; 8 GB with `MALLOC_ARENA_MAX=2` for SAASBO). Each run's
  JSON is written when that run ends; no run starts after 5 hours less 1.5 runs; finished runs are skipped. It
  uploads its new runs and every console log as `msnt606-<job>`, kept 90 days, and fails if a run raised.
- `collect` merges the committed, restored and new runs, writes `status.json` and `collected.json`, runs
  `analyze_msnt606.py`, and uploads all of it as `msnt606-collected`. Nothing is committed: a later session
  fetches the artifacts and commits them.

Dispatch:

```bash
gh workflow run msnt606.yml -R vertical-cloud-lab/byu-vcl -f branch=claude/issue-605-20261225-1556
# if any job stopped early, carry on from that dispatch (its finished runs are restored and skipped):
gh workflow run msnt606.yml -R vertical-cloud-lab/byu-vcl -f branch=claude/issue-605-20261225-1556 -f resume_run_id=<run id>
```

| Input | Default | What it does |
|---|---|---|
| `branch` | `claude/issue-605-20261225-1556` | the branch whose `msnt/` code and committed results are used |
| `methods` | empty: all ten | a comma-separated subset of `random, random_feasible, researcher, ax_bo, tiered, ei, saasbo, eifn, bofn_reuse, pkgfn_twin` |
| `kappas` | `0,0.5,1` | |
| `seeds` | `0-19` | a job runs only these of its seeds |
| `only` | empty | named jobs only, e.g. `saasbo_k1_s0-19` |
| `resume_run_id` | empty | a previous dispatch's run id: its finished runs are restored and skipped |
| `max_parallel` | empty: GitHub's limit | most jobs at once |

The jobs a full dispatch runs now (`jobs_msnt606.py table --results msnt/results`, 2026-12-31 05:05 UTC), with the runs committed here skipped:

| Job | Method | kappa | Seeds | Runs left | Expected CPU-h (left) | Plan CPU-h with the safety factor |
|---|---|---|---|---|---|---|
| `tiered_k0_s0-19` | tiered | 0 | 0-19 | 19 | 0.61 | 0.91 |
| `tiered_k0.5_s0-19` | tiered | 0.5 | 0-19 | 19 | 0.60 | 0.90 |
| `tiered_k1_s0-19` | tiered | 1 | 0-19 | 19 | 0.56 | 0.85 |
| `ei_k0_s0-19` | ei | 0 | 0-19 | 19 | 0.11 | 0.17 |
| `ei_k0.5_s0-19` | ei | 0.5 | 0-19 | 19 | 0.12 | 0.18 |
| `ei_k1_s0-19` | ei | 1 | 0-19 | 9 | 0.06 | 0.09 |
| `saasbo_k0_s0-19` | saasbo | 0 | 0-19 | 19 | 2.52 | 3.78 |
| `saasbo_k0.5_s0-19` | saasbo | 0.5 | 0-19 | 19 | 2.39 | 3.59 |
| `saasbo_k1_s0-19` | saasbo | 1 | 0-19 | 19 | 2.44 | 3.67 |
| `eifn_k0_s0-19` | eifn | 0 | 0-19 | 19 | 0.45 | 0.67 |
| `eifn_k0.5_s0-19` | eifn | 0.5 | 0-19 | 19 | 0.48 | 0.72 |
| `eifn_k1_s0-19` | eifn | 1 | 0-19 | 19 | 0.51 | 0.76 |
| `bofn_reuse_k0_s0-10` | bofn_reuse | 0 | 0-10 | 11 | 2.61 | 3.91 |
| `bofn_reuse_k0_s11-19` | bofn_reuse | 0 | 11-19 | 9 | 2.13 | 3.20 |
| `bofn_reuse_k0.5_s0-10` | bofn_reuse | 0.5 | 0-10 | 11 | 2.61 | 3.91 |
| `bofn_reuse_k0.5_s11-19` | bofn_reuse | 0.5 | 11-19 | 9 | 2.13 | 3.20 |
| `pkgfn_twin_k0_s0-7` | pkgfn_twin | 0 | 0-7 | 8 | 2.61 | 3.92 |
| `pkgfn_twin_k0_s8-15` | pkgfn_twin | 0 | 8-15 | 8 | 2.61 | 3.92 |
| `pkgfn_twin_k0_s16-19` | pkgfn_twin | 0 | 16-19 | 4 | 1.31 | 1.96 |
| `pkgfn_twin_k0.5_s0-3` | pkgfn_twin | 0.5 | 0-3 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k0.5_s4-7` | pkgfn_twin | 0.5 | 4-7 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k0.5_s8-11` | pkgfn_twin | 0.5 | 8-11 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k0.5_s12-15` | pkgfn_twin | 0.5 | 12-15 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k0.5_s16-19` | pkgfn_twin | 0.5 | 16-19 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k1_s0-3` | pkgfn_twin | 1 | 0-3 | 3 | 1.63 | 2.45 |
| `pkgfn_twin_k1_s4-7` | pkgfn_twin | 1 | 4-7 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k1_s8-11` | pkgfn_twin | 1 | 8-11 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k1_s12-15` | pkgfn_twin | 1 | 12-15 | 4 | 2.18 | 3.26 |
| `pkgfn_twin_k1_s16-19` | pkgfn_twin | 1 | 16-19 | 4 | 2.18 | 3.26 |
| **total** | | | | | **48.1** | 72.1 |

29 jobs.

Expected: **48.1 CPU-hours** for 317 runs in 29 jobs, each job at most 2.6 CPU-hours at the measured rate (at most
3.9 at 1.5 times it, inside a hosted job's 6 hours). The pKGFN stand-in is more than half of it (27.8 CPU-hours, 13
jobs), BOFN with reuse 9.5 (4 jobs, κ = 0 and 0.5; planned at seed 0's 854 CPU-s a run, above the 20 seeds'
mean of 725) and SAASBO 7.4. With this session's 6.6 the level comes to about 55 of the ~85 CPU-hours
approved, so every method fits; if the hosted runners turn out 1.5 times slower, about 79. Each job also spends a
few minutes installing the environment (about 2 runner-hours over the 29 jobs), and since `--process-per-run` each
run also starts its own Python (a few CPU-seconds a run, under half a CPU-hour over 317 runs).
(Updated 05:05 UTC: 336 runs and 52.6 CPU-hours in 31 jobs before this session's 19 more BOFN runs were committed.)

**Tested here end to end on a one-run grid** ([`src/msnt606/test_workflow_local.py`](src/msnt606/test_workflow_local.py);
logs in [`logs/workflow_test/`](logs/workflow_test/)). Each step's own script ran with the workflow's environment
variables on a copy of this directory, for the job `saasbo_k0_s0-19` with `seeds` = 1 and a $9k budget
(`MSNT_EXTRA_ARGS="--budget 9000"`: a short run never counts as finished, and the analysis leaves it out). The first
dispatch planned that one job, ran SAASBO's seed 1 under the job's 8 GB cap (34.3 CPU-s), put the run's JSON and both
console logs in the artifact, and the collect step gathered the 264 runs committed here and that one into
`collected.json`, `status.json` (264 of 600 finished) and the analysis, which leaves the short run out. A second dispatch resuming from the first one's artifact restored that run, skipped it (0 new runs; the
artifact held the console log only) and collected again. What the test could not cover are the steps that are
GitHub's own actions (checkout, setup-python, artifact upload and download, mimicked by copying directories) and the
install (`torch==2.16.0+cpu` from PyTorch's CPU index, then `requirements.txt`, which pins every package this
session's environment has).

**Tested again after `--process-per-run` was added** (2026-12-31 04:22 UTC; logs in
[`logs/workflow_test_ppr/`](logs/workflow_test_ppr/)): the same job with `seeds` = 1-2 and a $9k budget. The run
step started each run in its own process under the 8 GB cap (35.9 and 35.2 CPU-s), exited 0 and put both runs and
their logs in the artifact; the dispatch resuming from it restored both, skipped both and collected again.

## Not run: the authors' pKGFN

The authors' code (`frazier-lab/partial_kgfn` at `501924b9568f834920e9e5502135107d3be85a02` through PR 656's
`library-reference/pkgfn_authors.py` and `upstream.patch`) was not copied or run. It needs its own Python 3.9
environment (BoTorch 0.8.4), and by PR 656's measurement takes about 326 CPU-s a step with its search cut to 2
restarts from 16 raw samples: 14-44 CPU-hours a run, about 850-2,700 CPU-hours for the 60 runs (20 seeds at three
κ), and at the authors' own search settings at least 310 CPU-hours a run. That is ORC's scale, not a hosted runner's:
a hosted job stops at 6 hours, so one run would need 3-8 chained jobs with a checkpoint between them, which PR 656's
adapter doesn't have. In PR 656 its three κ = 1 runs stopped at $30.5k, $4.7k and $8.8k of the $100k. The
`pkgfn_twin` method here is the twin's own hand-written stand-in (PR 652's search on `bofn_alloy.Network`), which PR
656 found computes the value of a step differently; it is labeled as such everywhere and is not evidence about the
authors' method.

## CPU-hours used here

About **6.6 CPU-hours**, all on this session's runner (updated 05:05 UTC; it was 2.3 at 03:00):

| What | CPU-h |
|---|---|
| The 283 runs kept in `results/` (sum of their `cpu_s`; 4.03 of it the 20 BOFN runs with reuse) | 5.74 |
| SAASBO's three seed-0 runs with key 0 at every fit, replaced (`results/superseded_key0/`) | 0.39 |
| The re-runs' two attempts that ran out of memory under a 6 GB cap (κ = 0.5 after 6 minutes, κ = 1 after 40 s) | about 0.1 |
| The smoke test of all ten methods at a $12k budget | 0.07 |
| SAASBO's failed first run at κ = 1 (9 steps, out of memory under the 6 GB cap) and the SAAS memory tests | about 0.1 |
| The researcher-led method's first version (60 runs) and the revision's test | under 0.01 |
| The workflow's local test, run three times (one or two SAASBO runs at $9k, two dispatches, two analyses each) | 0.05 |
| Analyses, checks, process start-ups the queue skipped through, the environment's install | about 0.15 |

Nothing ran anywhere else: no workflow was dispatched and no ORC or HPC job started.

## Files

| Path (under `msnt/` unless shown) | What |
|---|---|
| `msnt606.md` | this report |
| [`SOURCES.md`](SOURCES.md) | where the copied code comes from (repository, both PRs' head commits, paths, git blobs), the one change, which code each method runs |
| [`ENV.md`](ENV.md), [`requirements.txt`](requirements.txt) | the separate environment's exact versions, and what cost time building it |
| `src/bofn-prelim/` | the copied benchmark and planners (PRs 652 and 656) |
| `src/msnt606/planners_new.py` | the new planners: feasible-only random, researcher-led, SAASBO |
| `src/msnt606/run_msnt.py` | the runner (one JSON per run, resumable, CPU seconds per run) |
| `src/msnt606/run_here.sh`, `run_queue_here.sh`, `queue_here.txt` | what this session ran, in what order (timeline in `run_here.sh`) |
| `results/k<kappa>/<method>_s<seed>.json` | one file per finished run: every purchase, the best tested alloy after it, CPU and wall seconds, versions, source commits |
| `results/superseded_key0/` | SAASBO's first seed-0 runs, with NumPyro key 0 at every fit (replaced by the re-runs; not analyzed). Their logs are `logs/saasbo_k<kappa>_s0_key0.txt` |
| `src/msnt606/run_saas0_review2.sh` | the launcher of the SAASBO seed-0 re-runs (κ = 0.5 and 1; κ = 0 ran under the first version, with a 6 GB cap) |
| `src/msnt606/run_bofn_k1_here.sh` | the launcher of BOFN with reuse at κ = 1, seeds 1-19: two processes, then one each for seeds 15, 17, 18 and 19 (how it was called is in its header) |
| `logs/` | every run's console log (`<method>_k<kappa>_s<seed>.txt`; `saasbo_k1_s0.txt` and `ax_bo_k0_s0.txt` also hold the failed and the discarded attempt), the two slots' consoles (`console_slotA.txt`, `console_slotB.txt`), the environment's install log (`venv_install.txt`), the workflow test's logs (`workflow_test/`, and `workflow_test_ppr/` after `--process-per-run`), the BOFN runs' consoles (`console_main_bofn_odd.txt`, `console_main_bofn_even.txt`) and the SAASBO re-runs' (`console_saasbo_s0_rerun_first.txt`, `console_saasbo_s0_rerun.txt`). Logs are `.txt` because the repository ignores `*.log` |
| `analysis/` | `fig_best_vs_spend.png`, `fig_reach_vs_spend.png`, `fig_paired_vs_ax.png`, `tables.md`, `summary.json` (this level's runs); `screen_cap606.py` and `.txt` (the best design the screen passes); `ref_tables.md`, `ref_summary.json` (PRs 652 and 656's runs by the same rules); `repro606.md` |
| [`analyze_msnt606.py`](analyze_msnt606.py) | figures and tables; the rules are in its docstring |
| [`check_repro_msnt606.py`](check_repro_msnt606.py), [`fetch_ref_msnt606.py`](fetch_ref_msnt606.py) | the reproduction check against the PRs' committed runs, and the script that reads those runs from a digital-alloy-lab clone |
| [`jobs_msnt606.py`](jobs_msnt606.py) | the workflow's job list, a job's spec, status, collection |
| [`optimum606.json`](optimum606.json) | each κ's optimum |
| [`vertical-lab/ci/msnt606.yml`](../../../../../ci/msnt606.yml) | the workflow (to be copied to `.github/workflows/` by a person) |
