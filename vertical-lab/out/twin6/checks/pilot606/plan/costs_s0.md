# PR 606: stage 2 re-priced from stage 0's measured CPU (2026-12-31; simulated)

Written by `reprice_s0.py`. **Re-priced on 2026-12-31 from stage 0's measured CPU** (its committed rows, the code stage 2 would run, two runs a hosted runner); this supersedes the year-1 column of `costs606.md`, which came from the pilot. Later years are still the pilot's projections (`costs606.md`). The basis of each price is in the table; the script's docstring gives the rules. Everything is simulated.

| Method | Lab | Year 1, CPU-h a run | Range of the mean | A run, high end | Where (a run over 20 CPU-h goes to ORC) | Basis |
|---|---|---|---|---|---|---|
| uniform random (`random_uniform`) | automated | 0.38 | 0.14 to 0.73 | 0.9 | hosted | the pilot, 8 runs (not in stage 0); x2.1 for the cap (fault 2's check runs, x3.3 on a runner 1.56 times slower; range x1 to x3.3) |
| uniform random (`random_uniform`) | conventional | 0.32 | 0.13 to 0.58 | 0.7 | hosted | the pilot, 8 runs (not in stage 0); x2.1 for the cap (fault 2's check runs, x3.3 on a runner 1.56 times slower; range x1 to x3.3) |
| feasible-only random (`random_filtered`) | automated | 1.24 | 0.56 to 2.01 | 2.0 | hosted | stage 0, 4 runs; x2.1 for the cap (fault 2's check runs, x3.3 on a runner 1.56 times slower; range x1 to x3.3) |
| feasible-only random (`random_filtered`) | conventional | 0.51 | 0.22 to 0.88 | 1.0 | hosted | stage 0, 8 runs; x2.1 for the cap (fault 2's check runs, x3.3 on a runner 1.56 times slower; range x1 to x3.3) |
| tiered CALPHAD screening (`tiered`) | automated | 0.18 | 0.09 to 0.37 | 0.2 | hosted | stage 0, 1 run |
| tiered CALPHAD screening (`tiered`) | conventional | 0.17 | 0.09 to 0.35 | 0.2 | hosted | stage 0, 1 run |
| researcher-led campaign (`expert`) | automated | 0.17 | 0.09 to 0.35 | 0.2 | hosted | stage 0, 1 run |
| researcher-led campaign (`expert`) | conventional | 0.16 | 0.08 to 0.32 | 0.2 | hosted | stage 0, 1 run |
| standard BO (`gpbo7`) | automated | 1.54 | 1.27 to 2.10 | 2.0 | hosted | stage 0, 4 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO (`gpbo7`) | conventional | 0.34 | 0.28 to 0.47 | 0.6 | hosted | stage 0, 8 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO, calibrated (fully Bayesian porosity) (`gpbo7_cal`) | automated | 11.32 | 6.39 to 20.32 | 33.9 | ORC | stage 0 to day 240 (4 runs), then the pilot's days 241-365 (8 seeds, 34.9 CPU-h) x0.31; range x0.17 (the cut late, across seeds) to x0.57 (the cut's saving to day 240 only) |
| standard BO, calibrated (fully Bayesian porosity) (`gpbo7_cal`) | conventional | 0.43 | 0.34 to 0.51 | 0.6 | hosted | stage 0, 8 runs |
| standard BO, score only (`gpbo7_score`) | automated | 0.67 | 0.51 to 0.97 | 1.0 | hosted | stage 0, 4 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO, score only (`gpbo7_score`) | conventional | 0.21 | 0.16 to 0.30 | 0.4 | hosted | stage 0, 8 runs, less the cut's fallback (/1.16, one automated `gpbo7` pair; high end not) |
| standard BO, EI (`gpbo7_ei`) | automated | 0.86 | 0.67 to 1.05 | 1.0 | hosted | stage 0, 4 runs |
| standard BO, EI (`gpbo7_ei`) | conventional | 0.29 | 0.23 to 0.34 | 0.4 | hosted | stage 0, 8 runs |
| SAASBO (`saasbo7`) | automated | 22.64 | 10.22 to 40.64 | 67.8 | ORC | estimated: `gpbo7_cal` x2.0 (x1.6 to x2.0); never run here |
| SAASBO (`saasbo7`) | conventional | 0.68 | 0.53 to 0.83 | 1.0 | hosted | stage 0, 8 runs |
| BOFN with powder reuse (`bofn7`) | automated | 16.83 | 7.62 to 25.17 | 44.1 | ORC | stage 0 to day 240 (4 runs), then the pilot's days 241-365 (23.0 CPU-h) x0.71, stage 0 over the pilot to day 240; range x0.31 to x1.07 (its lowest and highest runs, and at least x1, the pilot's late days: the drop not lasting) |
| BOFN with powder reuse (`bofn7`) | conventional | 0.60 | 0.49 to 0.71 | 0.8 | hosted | stage 0, 8 runs |
| BOFN without powder reuse (`bofn7_noreuse`) | automated | 9.04 | 7.35 to 24.90 | 43.6 | ORC | stage 0 to day 240 (1 run), then the pilot's `bofn7` days 241-365 x0.38; range `bofn7`'s lowest ratio, x0.31, to x1.07 (its highest, or the pilot's late days) |
| BOFN without powder reuse (`bofn7_noreuse`) | conventional | 0.37 | 0.19 to 0.74 | 0.4 | hosted | stage 0, 1 run |
| pKGFN (the twin's own, network KG) (`pkgfn3_ga`) | automated | 16.83 | 5.14 to 50.33 | 88.1 | ORC | `bofn7`'s price: fault 1's check run reached day 240 in 0.40 CPU-h, x0.67 `bofn7`'s, and round 6f put pKGFN at 1.4-1.5x BOFN late in the year; range x0.67 `bofn7`'s low to x2 its high |
| pKGFN (the twin's own, network KG) (`pkgfn3_ga`) | conventional | 0.66 | 0.49 to 1.42 | 1.5 | hosted | fault 1's check run (1 run, fixed code, 0.66 CPU-h); range `bofn7`'s low to twice its high |

**Stage 2 (year 1), re-priced.** The authors' pKGFN is not in these totals (its own line, plan606.md section 9). CPU-hours; the range sums each method's range of the mean over its runs (the extrapolations and estimates dominate it). Hosted and ORC: where each run would go by its high end.

| Version | Stage | Runs | CPU-h | Range | Hosted / ORC | Longest run, CPU-h (high end) |
|---|---|---|---|---|---|---|
| Full | 2. twin, year 1, both labs (the authors' pKGFN in the conventional lab only) | 384 | 1,383 | 692 to 2,822 | 157 / 1,227 | 88.1 |
| Full | 2b. twin, conventional lab's year 1 at 16 more seeds (32 in all; seeds606.py) | 192 | 76 | 52 to 119 | 76 / 0 | 1.5 |
| Full | 2c. twin, automated lab's year 1 at 16 more seeds for the four methods in comparisons 1, 3, 5 and 7 (32 in all; changed 2026-12-31) | 64 | 317 | 153 to 474 | 47 / 269 | 44.1 |
| **Full, all of stage 2** | | **640** | **1,776** | **896 to 3,415** | 280 / 1,496 | 88.1 |
| Cheaper | 2. twin, year 1, both labs (core methods) | 224 | 732 | 349 to 1,208 | 101 / 631 | 67.8 |
| Cheaper | 2b. twin, conventional lab's year 1 at 16 more seeds (core methods; 32 in all) | 112 | 45 | 29 to 66 | 45 / 0 | 1.0 |
| Cheaper | 2c. twin, automated lab's year 1 at 16 more seeds for the four methods in comparisons 1, 3, 5 and 7 (32 in all; changed 2026-12-31) | 64 | 317 | 153 to 474 | 47 / 269 | 44.1 |
| **Cheaper, all of stage 2** | | **400** | **1,094** | **530 to 1,748** | 193 / 901 | 67.8 |

**Wall time.** Hosted runners: the CPU over the run slots (2 runs a job x 40 to 57 jobs at once, as stage 0 saw), but never less than the longest run, which runs as a chain of 5-hour jobs, each link a re-dispatch (a person, or a scheduled dispatch, has to start it). ORC: one batch job a run; if all start at once, the longest run, plus the queue. The long runs are the automated lab's model-based planners with fully Bayesian or network models (`gpbo7_cal`, SAASBO, BOFN, pKGFN).

| Version | CPU-h | Hosted only: wall time | Hosted, with runs over 20 CPU-h on ORC | ORC only, all at once |
|---|---|---|---|---|
| Full | 1,776 (896 to 3,415) | the bulk in 16 to 22 h; the longest run 88 CPU-h, 18 links of 5 h: about 5 to 8 days | hosted: its own 280 CPU-h in about 3 h, its longest run 2 CPU-h (1 link): about 1 day; ORC's longest about 88 h plus the queue | about 88 h (3.7 days) plus the queue |
| Cheaper | 1,094 (530 to 1,748) | the bulk in 10 to 14 h; the longest run 68 CPU-h, 14 links of 5 h: about 4 to 6 days | hosted: its own 193 CPU-h in about 2 h, its longest run 2 CPU-h (1 link): about 1 day; ORC's longest about 68 h plus the queue | about 68 h (2.8 days) plus the queue |

**Stage 0's own CPU** (every run, the crash to its last record): 93.2 CPU-h over 180 runs. **Hosted jobs' time**, the five dispatches (`jobs_s0/`, the MS&T level's included): 80.2 runner-hours over 141 jobs, each a runner of 4 vCPUs on 2 cores (160 core-hours).

