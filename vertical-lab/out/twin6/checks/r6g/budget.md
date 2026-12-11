# Round 6g's compute budget

Made 2026-12-10T00:27:09Z by `out/twin6/checks/r6g/budget.py` from the plans in `out/twin6/slices/`: the Actions plans as round 6f cut them (they run on round 6f's tree), the ORC plans as `slices/cut_r6g.sh` re-cut them on this branch's tree, every GP bounded (notes 18). CPU-hours on the EPYC 9V45; waves and wall-clock as each plan's `expected` (on ORC a wave is one task of `TIME=24:00:00`, the plan's hours of runs). `MEM`: four runs a task saving at once, each run's GPs at its horizon's end in the cost model (`cost6g.json`) at 105 bytes for each output's rows squared plus 0.6 GB, and a quarter more. Round 6f's: the same plan as round 6f cut it, unbounded. Everything is simulated.

| plan | where | runs | CPU-hours (9V45) | round 6f's | jobs | HOURS | waves (9V45 / 7763) | round 6f's | wall-clock h (9V45 / 7763) | a run's peak GB | MEM | twin tree | commit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tier1b | Actions | 64 | 76 | - | 16 | - | 1 / 1 | - | 1.87 / 3.65 | - | - | 619127a | 54b34a1 |
| tier2 | Actions | 352 | 89 | - | 20 | - | 1 / 1 | - | 1.39 / 2.65 | - | - | 619127a | 54b34a1 |
| tier3 | Actions | 32 | 12 | - | 8 | - | 1 / 1 | - | 0.61 / 1.01 | - | - | 619127a | 54b34a1 |
| tier4 | Actions | 160 | 66 | - | 20 | - | 1 / 1 | - | 1.13 / 2.11 | - | - | 619127a | 54b34a1 |
| tier5 | Actions | 64 | 93 | - | 16 | - | 1 / 1 | - | 1.86 / 3.62 | - | - | 619127a | 54b34a1 |
| decade | Actions | 48 | 179 | - | 8 | - | 2 / 3 | - | 6.79 / 13.97 | - | - | 619127a | 54b34a1 |
| saas | Actions | 16 | 20 | - | 4 | - | 1 / 1 | - | 1.53 / 2.93 | - | - | 619127a | 54b34a1 |
| tier1b_orc | ORC | 32 | 6,771 | 27,689 | 8 | 21.0 | 13 / 26 | 53 / 112 | 256.16 / 537.62 | 4.6 | 24G | 8a547b5 | a4d66d4 |
| tier2_orc | ORC | 224 | 9,235 | 11,784 | 21 | 22.0 | 6 / 12 | 8 / 16 | 236.0 / 495.3 | 4.0 | 24G | 8a547b5 | a4d66d4 |
| tier3_orc | ORC | 64 | 2,752 | 3,480 | 16 | 22.0 | 3 / 5 | 4 / 7 | 53.08 / 111.15 | 4.0 | 24G | 8a547b5 | a4d66d4 |
| tier4_orc | ORC | 128 | 5,504 | 6,960 | 16 | 22.0 | 4 / 9 | 5 / 11 | 86.99 / 182.83 | 4.0 | 24G | 8a547b5 | a4d66d4 |
| tier5_orc | ORC | 32 | 1,408 | 1,772 | 8 | 22.0 | 3 / 6 | 4 / 7 | 54.09 / 113.52 | 4.0 | 24G | 8a547b5 | a4d66d4 |
| saas_orc | ORC | 48 | 3,566 | 3,569 | 6 | 22.0 | 8 / 17 | 8 / 17 | 177.1 / 371.96 | 1.0 | 16G | 8a547b5 | a4d66d4 |
| saas_max | ORC | 24 | 5,532 | 5,532 | 4 | 21.0 | 18 / 36 | 18 / 36 | 364.19 / 764.35 | 1.0 | 16G | 8a547b5 | a4d66d4 |
| saas_bofn | ORC | 12 | 1,244 | 1,244 | 3 | 22.0 | 5 / 10 | 5 / 10 | 104.96 / 220.29 | 0.7 | 16G | 8a547b5 | a4d66d4 |
| bound_max | ORC | 24 | 4,331 | - | 6 | 20.0 | 12 / 25 | - | 235.89 / 495.31 | 6.6 | 48G | 8a547b5 | a4d66d4 |
| decade_pkgfn3 | ORC | 12 | 7,824 | 108,590 | 3 | 21.0 | 32 / 66 | 394 / 827 | 660.04 / 1385.78 | 6.0 | 32G | 8a547b5 | a4d66d4 |
| decade_bofn3 | ORC | 12 | 5,252 | 85,253 | 3 | 21.0 | 21 / 44 | 309 / 649 | 442.92 / 930.11 | 6.0 | 32G | 8a547b5 | a4d66d4 |
| **Actions** | | 736 | 536 | | | | | | | | | | |
| **ORC** | | 612 | 53,420 | | | | | | | | | | |
