# Round 6c: what each piece of the grid costs

Made by `python out/twin6/checks/r6c/budget.py`. CPU-hours are an EPYC 9V45's (the runner that timed round 6); 'high' prices every day past two years at tier 1's 75th-percentile late rate instead of its median. A wave is one dispatch of the workflow (5.2 h of runs); the automated lab's network runs set the number of waves, since a run can't be split across runners. Wall-clock is the sum of the waves, without the time between dispatches. Nothing was run. Everything is simulated.

| Piece | Runs | CPU-hours (high) | Longest run, h | Jobs | 9V45: waves / wall h | 7763: waves / wall h |
|---|---|---|---|---|---|---|
| arms (5 years) | 96 | 1,463 (1,662) | 46.1 | 8 | 9 / 48 | 19 / 101 |
| decade: the cheap arms | 48 | 102 (102) | 2.6 | 12 | 1 / 3 | 2 / 6 |
| decade: automated pKGFN | 12 | 1,296 (1,544) | 108.0 | 3 | 21 / 113 | 44 / 238 |
| decade: automated BOFN | 12 | 1,225 (1,375) | 102.1 | 3 | 20 / 107 | 42 / 225 |
| tiers 2-5 (two years) | 1056 | 2,905 (2,905) | 9.9 | 35 | 5 / 44 | 9 / 92 |
| tier 2 (two years) | 576 | 1,197 (1,197) | 8.9 | 20 | 3 / 16 | 7 / 33 |
| tier 3 (two years) | 96 | 441 (441) | 8.9 | 16 | 2 / 9 | 4 / 20 |
| tier 4 (two years) | 288 | 926 (926) | 8.9 | 18 | 3 / 14 | 6 / 30 |
| tier 5 (two years) | 96 | 340 (340) | 9.9 | 9 | 2 / 10 | 4 / 22 |
| tiers 2-5 at five years (not in the grid) | 1056 | 19,818 (22,601) | 47.1 | - | - | - |
