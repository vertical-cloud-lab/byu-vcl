# Round 6f's compute budget: the plans as cut

Made by `python out/twin6/checks/r6f/budget.py` from the plans (twin tree `619127a`, commit `54b34a1`). CPU-hours on the EPYC 9V45; waves on Actions are workflow dispatches of 5.2 h of runs, on ORC Slurm tasks of the plan's hours (`HOURS`); wall-clock is a plan's waves back to back, its jobs side by side, the gaps between waves not counted. Everything is simulated.

| Plan | Where | Runs | CPU-hours | Jobs | Hours a wave or task | Waves or tasks (9V45 / 7763) | Wall-clock h (9V45 / 7763) | `MEM` a task |
|---|---|---|---|---|---|---|---|---|
| `tier1b.json` | Actions | 64 | 76 | 16 | 5.2 | 1 / 1 | 2 / 4 | - |
| `tier2.json` | Actions | 352 | 89 | 20 | 5.2 | 1 / 1 | 1 / 3 | - |
| `tier3.json` | Actions | 32 | 12 | 8 | 5.2 | 1 / 1 | 1 / 1 | - |
| `tier4.json` | Actions | 160 | 66 | 20 | 5.2 | 1 / 1 | 1 / 2 | - |
| `tier5.json` | Actions | 64 | 93 | 16 | 5.2 | 1 / 1 | 2 / 4 | - |
| `decade.json` | Actions | 48 | 179 | 8 | 5.2 | 2 / 3 | 7 / 14 | - |
| `saas.json` | Actions | 16 | 20 | 4 | 5.2 | 1 / 1 | 2 / 3 | - |
| `tier1b_orc.json` | ORC | 32 | 27,689 | 8 | 19 | 53 / 112 | 1,018 / 2,138 | 192G |
| `tier2_orc.json` | ORC | 224 | 11,784 | 20 | 22 | 8 / 16 | 169 / 354 | 48G |
| `tier3_orc.json` | ORC | 64 | 3,480 | 16 | 22 | 4 / 7 | 69 / 144 | 48G |
| `tier4_orc.json` | ORC | 128 | 6,960 | 16 | 22 | 5 / 11 | 110 / 231 | 48G |
| `tier5_orc.json` | ORC | 32 | 1,772 | 8 | 22 | 4 / 7 | 70 / 146 | 48G |
| `saas_orc.json` | ORC | 48 | 3,569 | 6 | 22 | 8 / 17 | 177 / 372 | 16G |
| `saas_max.json` | ORC | 24 | 5,532 | 4 | 21 | 18 / 36 | 364 / 764 | 16G |
| `saas_bofn.json` | ORC | 12 | 1,244 | 3 | 22 | 5 / 10 | 105 / 220 | 16G |
| `decade_pkgfn3.json` | ORC, not runnable as cut | 12 | 108,590 | 3 | 23 | 394 / 827 | 9,148 / 19,210 | - |
| `decade_bofn3.json` | ORC, not runnable as cut | 12 | 85,253 | 3 | 23 | 309 / 649 | 7,182 / 15,082 | - |

| | Plans | Runs | CPU-hours | Jobs |
|---|---|---|---|---|
| Actions | 7 | 736 | 536 | 92 |
| ORC | 8 | 564 | 62,031 | 81 |
| ORC, not runnable as cut | 2 | 24 | 193,843 | 6 |
