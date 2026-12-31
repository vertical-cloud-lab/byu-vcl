# PR 606: stage 2 re-priced from stage 0's measured CPU (2026-12-31; simulated)

Written by `reprice_s0.py`. **Re-priced on 2026-12-31, evening, after the checks of the fixes** (the full-year check, `fullyear_s0.md`, prices the automated lab's `gpbo7_cal` and `bofn7`; the capped reruns price both random searches). It supersedes the morning's version of this file and the year-1 column of `costs606.md`, which came from the pilot. Later years are still the pilot's projections. The basis of each price is in the table; the script's docstring gives the rules. *Estimated* marks a price from another method's, not measured for its own method in this lab. Everything is simulated.

| Method | Lab | Year 1, CPU-h a run | Range of the mean | A run, high end | Links of 4.5 h at the high end | Basis |
|---|---|---|---|---|---|---|
| uniform random (`random_uniform`) | automated | 0.23 | 0.14 to 0.33 | 0.4 | 1 | *estimated* for the cap: the pilot, 8 runs (not in stage 0), x1.29 (the cap's measured cost in `random_filtered`, this lab; range x1 to x1.49) |
| uniform random (`random_uniform`) | conventional | 0.23 | 0.13 to 0.26 | 0.3 | 1 | *estimated* for the cap: the pilot, 8 runs (not in stage 0), x1.49 (the cap's measured cost in `random_filtered`, this lab; range x1 to x1.49) |
| feasible-only random (`random_filtered`) | automated | 0.71 | 0.52 to 0.90 | 0.8 | 1 | stage 0, 4 runs |
| feasible-only random (`random_filtered`) | conventional | 0.36 | 0.29 to 0.42 | 0.5 | 1 | stage 0, 8 runs |
| tiered CALPHAD screening (`tiered`) | automated | 0.18 | 0.09 to 0.37 | 0.2 | 1 | stage 0, 1 run |
| tiered CALPHAD screening (`tiered`) | conventional | 0.17 | 0.09 to 0.35 | 0.2 | 1 | stage 0, 1 run |
| researcher-led campaign (`expert`) | automated | 0.17 | 0.09 to 0.35 | 0.2 | 1 | stage 0, 1 run |
| researcher-led campaign (`expert`) | conventional | 0.16 | 0.08 to 0.32 | 0.2 | 1 | stage 0, 1 run |
| standard BO (`gpbo7`) | automated | 1.54 | 1.27 to 2.10 | 2.0 | 1 | stage 0, 4 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO (`gpbo7`) | conventional | 0.34 | 0.28 to 0.47 | 0.6 | 1 | stage 0, 8 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO, calibrated (fully Bayesian porosity) (`gpbo7_cal`) | automated | 2.52 | 1.78 to 4.07 | 5.3 | 2 | the full-year check (`fullyear_s0.md`): seed 0's year 1.82 CPU-h is x0.070 the pilot's seed 0, times the pilot's mean of 35.8; range: seed 0 itself or that ratio on the pilot mean's 90 % interval, the high end x1.25 for a slower CPU |
| standard BO, calibrated (fully Bayesian porosity) (`gpbo7_cal`) | conventional | 0.43 | 0.34 to 0.51 | 0.6 | 1 | stage 0, 8 runs |
| standard BO, score only (`gpbo7_score`) | automated | 0.67 | 0.51 to 0.97 | 1.0 | 1 | stage 0, 4 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO, score only (`gpbo7_score`) | conventional | 0.21 | 0.16 to 0.30 | 0.4 | 1 | stage 0, 8 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO, EI (`gpbo7_ei`) | automated | 0.86 | 0.67 to 1.05 | 1.0 | 1 | stage 0, 4 runs |
| standard BO, EI (`gpbo7_ei`) | conventional | 0.29 | 0.23 to 0.34 | 0.4 | 1 | stage 0, 8 runs |
| SAASBO (`saasbo7`) | automated | 6.30 | 2.85 to 16.27 | 21.0 | 5 | *estimated*: `gpbo7_cal` x2.5 (x1.6 to x4): it fits all four models fully Bayesian, and fits were 35 % of a `gpbo7_cal` decision with the cut (`fullyear_s0.md` section 4); never run here |
| SAASBO (`saasbo7`) | conventional | 0.68 | 0.53 to 0.83 | 1.0 | 1 | stage 0, 8 runs |
| BOFN with powder reuse (`bofn7`) | automated | 16.92 | 8.89 to 28.07 | 37.0 | 9 | the full-year check (`fullyear_s0.md`): seed 0's year 8.89 CPU-h is x0.709 the pilot's seed 0, times the pilot's mean of 23.9; range: seed 0 itself or that ratio on the pilot mean's 90 % interval, the high end x1.25 for a slower CPU |
| BOFN with powder reuse (`bofn7`) | conventional | 0.60 | 0.49 to 0.71 | 0.8 | 1 | stage 0, 8 runs |
| BOFN without powder reuse (`bofn7_noreuse`) | automated | 9.09 | 4.78 to 28.07 | 37.0 | 9 | *estimated*: `bofn7`'s price x0.54, its one run's CPU to day 240 over `bofn7`'s mean there (4 runs); range `bofn7`'s, x0.54 at the low end |
| BOFN without powder reuse (`bofn7_noreuse`) | conventional | 0.37 | 0.19 to 0.74 | 0.4 | 1 | stage 0, 1 run |
| pKGFN (the twin's own, network KG) (`pkgfn3_ga`) | automated | 16.92 | 6.00 to 56.14 | 74.1 | 17 | *estimated*: `bofn7`'s price; fault 1's check run reached day 240 in 0.40 CPU-h, x0.67 `bofn7`'s, and round 6f put pKGFN at 1.4-1.5x BOFN late in the year; range x0.67 `bofn7`'s low to x2 its high |
| pKGFN (the twin's own, network KG) (`pkgfn3_ga`) | conventional | 0.66 | 0.49 to 1.42 | 1.5 | 1 | fault 1's check run (1 run, fixed code, 0.66 CPU-h); range `bofn7`'s low to twice its high |

**Stage 2 (year 1), re-priced.** The authors' pKGFN is not in these totals (its own line, plan606.md section 9). CPU-hours; the range sums each method's range of the mean over its runs.

| Version | Stage | Runs | CPU-h | Range | Longest run, CPU-h (high end) |
|---|---|---|---|---|---|
| Full | 2. twin, year 1, both labs (not the authors' pKGFN, priced on its own line) | 384 | 970 | 494 to 2,326 | 74.1 |
| Full | 2b. twin, conventional lab's year 1 at 16 more seeds (32 in all; seeds606.py) | 192 | 72 | 53 to 107 | 1.5 |
| Full | 2c. twin, automated lab's year 1 at 16 more seeds for the four methods in comparisons 1, 3, 5 and 7 (32 in all; changed 2026-12-31) | 64 | 310 | 172 to 503 | 37.0 |
| **Full, all of stage 2** | | **640** | **1,351** | **719 to 2,935** | 74.1 |
| Cheaper | 2. twin, year 1, both labs (core methods) | 224 | 458 | 252 to 828 | 37.0 |
| Cheaper | 2b. twin, conventional lab's year 1 at 16 more seeds (core methods; 32 in all) | 112 | 41 | 30 to 54 | 1.0 |
| Cheaper | 2c. twin, automated lab's year 1 at 16 more seeds for the four methods in comparisons 1, 3, 5 and 7 (32 in all; changed 2026-12-31) | 64 | 310 | 172 to 503 | 37.0 |
| **Cheaper, all of stage 2** | | **400** | **808** | **454 to 1,384** | 37.0 |

**Wall time on GitHub-hosted runners alone** (no ORC). Every run fits: the longest is a chain of 4.5-hour links, each saving a checkpoint the next one resumes, and stage 2's workflow (`vertical-lab/ci/stage2_606.yml`, input `chain`) re-dispatches itself until nothing is left or a dispatch makes no progress. Assumed: 20 or 40 jobs at once (stage 0 reached 57; other work shares the organization's runners), two runs a job, 1 CPU-hour a run per hour, 0.15 h of set-up a job and 0.25 h between dispatches, at most 256 jobs a dispatch, the runs with the most left first. *At the prices*: every run at its method's price, but one run a method and lab at a run's high end; *at the high ends*: every run at the high end of its price's range, the same tail. Simulated dispatch by dispatch (`simulate`); queue waits, lost runners and reruns come on top.

| Version | CPU-h | 20 jobs at once: at the prices | at the high ends | 40 jobs at once: at the prices | at the high ends | Longest run (high end) |
|---|---|---|---|---|---|---|
| Full | 1,351 (719 to 2,935) | 4.4 days (17 dispatches) | 5.1 days (17 dispatches) | 3.6 days (17 dispatches) | 3.7 days (17 dispatches) | 74 CPU-h, 17 links |
| Cheaper | 808 (454 to 1,384) | 2.0 days (9 dispatches) | 2.5 days (9 dispatches) | 1.7 days (9 dispatches) | 1.8 days (9 dispatches) | 37 CPU-h, 9 links |

ORC is no longer needed for stage 2. On ORC, one batch job a run, it would take the longest run, about 74 h (3.1 days) at its high end, plus the queue. Hosted runners cost nothing for a public repository; the limits are jobs at once, 6 hours a job and 256 jobs a dispatch.

**CPU-hours used so far, against the 285 approved** (2026-12-31, evening). Two ways to count, as in the morning: the runs' own CPU, as Sterling counts the rows, or the hosted runners' time (a job holds a runner of 4 vCPUs on 2 cores, so twice its hours), which takes in tests, set-up and idle time.

| What | The runs' CPU | Runner time, core-hours | Source |
|---|---|---|---|
| Stage 0's five hosted dispatches, as Sterling counts them (the rows' CPU, 93.2 over 180 runs, the replaced rows included, and the MS&T level's 26.2, plus his allowance) | about 145 | 160 (80.2 runner-hours, 138 jobs) | his note on PR 606; `jobs_s0/` |
| The three dispatches that checked the fixes (52954273732; 52954277432 and 52993682767, the full year), 27 runs | 22.8 | 32.7 (16.35 runner-hours, 22 jobs) | `../stage0/results/runs/` (`dispatch.txt`); `jobs_s0/` |
| Earlier sessions' runners (to 05:05 UTC, and 06:30) | 18.8 | at least 18.8 (their busy CPU) | plan606.md section 9 |
| The morning session's checks of faults 1 to 3 | about 5.5 | 4.6 | `../stage0/faults/` |
| This session (collecting, re-pricing, stage 2's files and their tests) | not yet recorded | not yet recorded | this runner (`/proc/stat`, uptime) |
| **Total** | **about 192 of 285** (about 93 left) | **at least about 217 of 285** (at most about 68 left) | |

