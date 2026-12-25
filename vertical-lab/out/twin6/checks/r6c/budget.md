# Round 6c to 6e: what each piece of the grid costs, and where it runs

Made by `python out/twin6/checks/r6c/budget.py`. CPU-hours are an EPYC 9V45's (the runner that timed round 6); 'high' prices every day past two years at tier 1's 75th-percentile late rate instead of its median. On GitHub Actions a wave is one dispatch of the workflow (5.2 h of runs). Round 6d (Sterling, 2026-12-09) sends the automated lab's two network decade plans to BYU's supercomputer (ORC), where a wave is one Slurm task of 24 h (23 h of runs) and the next task carries the runs on from their checkpoints; 7763 stands for its Zen 3 nodes, whose own speed isn't measured. The longest run sets the number of waves, since a run can't be split. Wall-clock is the sum of the waves, without the time between them. Tier 2 no longer has `pre60` (moot with round 6d's consumables, notes 15.3) and has, from round 6e, `nocons` (the grid with the consumables allowed to run out, notes 16.2). The estimates are tier 1b's: round 6e's own CPU factor (notes 16.4) is not applied, as round 6c's and 6d's weren't. Nothing was run. Everything is simulated.

| Piece | Where (a wave) | Runs | CPU-hours (high) | Longest run, h | Jobs | 9V45: waves / wall h | 7763: waves / wall h |
|---|---|---|---|---|---|---|---|
| arms (5 years) | Actions (5.2 h) | 96 | 1,463 (1,662) | 46.1 | 8 | 9 / 48 | 19 / 101 |
| decade: the cheap arms | Actions (5.2 h) | 48 | 102 (102) | 2.6 | 12 | 1 / 3 | 2 / 6 |
| decade: automated pKGFN | ORC (23 h) | 12 | 1,296 (1,544) | 108.0 | 3 | 5 / 109 | 10 / 229 |
| decade: automated BOFN | ORC (23 h) | 12 | 1,225 (1,375) | 102.1 | 3 | 5 / 103 | 10 / 217 |
| tiers 2-5 (two years) | Actions (5.2 h) | 1056 | 2,905 (2,905) | 9.9 | 35 | 5 / 44 | 9 / 92 |
| tier 2 (two years) | Actions (5.2 h) | 576 | 1,197 (1,197) | 8.9 | 20 | 3 / 16 | 7 / 33 |
| tier 3 (two years) | Actions (5.2 h) | 96 | 441 (441) | 8.9 | 16 | 2 / 9 | 4 / 20 |
| tier 4 (two years) | Actions (5.2 h) | 288 | 926 (926) | 8.9 | 18 | 3 / 14 | 6 / 30 |
| tier 5 (two years) | Actions (5.2 h) | 96 | 340 (340) | 9.9 | 9 | 2 / 10 | 4 / 22 |
| tiers 2-5 at five years (not in the grid) | - | 1056 | 19,818 (22,601) | 47.1 | - | - | - |
