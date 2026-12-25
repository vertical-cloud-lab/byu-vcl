# SAASBO before the reruns: the finished seeds, and how far the missing ones could move it

Made by `python out/twin6/checks/chol557/survivors.py` (in `vertical-lab/`) from ORC's saas_orc rows as fetched on 25 December (`claude/issue-557-saas-rows-20261225` at b74588b) and the conventional lab's GP-BO from round 6f (`claude/twin-round6` at e73a3fe). A day is the first simulated day a new alloy reached the target; *never* sorts after every day. **Paired** is the median over the seeds both planners have finished. **SAASBO, 16 seeds** is the range its median over all 16 seeds can still take: the missing seeds at the best case (day 0, or the oracle's best) and the worst (never, or nothing found). Everything is simulated.

## Automated lab

SAASBO (0.5 h) has 11 of 16 seeds; missing: 5 (still running (day 1478)); 7 (raises LinAlgError (day 600.7)); 8 (still running (day 1633)); 10 (raises LinAlgError (day 442.5)); 14 (raises LinAlgError (from its day-729 save, about day 734.6)). GP-BO has 15. Paired: 10 seeds (0, 1, 2, 3, 6, 9, 11, 12, 13, 15).

| Campaign | Target | SAASBO, paired | GP-BO, paired | SAASBO earlier / later / level | SAASBO, 16 seeds | GP-BO, all its seeds |
|---|---|---:|---:|---:|---:|---:|
| aluminum | T1 day | 217.8 | 216.9 | 5 / 4 / 1 | 191.9 to 247.5 | 207.4 |
| aluminum | T2 day | 299.5 | 224.3 | 3 / 6 / 1 | 220 to 395.4 | 226.4 |
| aluminum | T3 day | 397.4 | 419.5 | 5 / 5 / 0 | 296.6 to 765 | 415.3 |
| aluminum | W5 day | never | never | 2 / 3 / 5 | 494.5 to never | never |
| aluminum | best by y2 | 0.773 | 0.756 | higher 7 / lower 3 | 0.754 to 0.836 | 0.760 |
| aluminum | best by y3 | 0.773 | 0.760 | higher 8 / lower 2 | 0.761 to 0.836 | 0.773 |
| aluminum | best by y5 | 0.773 | 0.763 | higher 8 / lower 2 | 0.765 to 0.836 | 0.773 |
| copper | T1 day | 368.9 | 367.7 | 6 / 4 / 0 | 311.3 to 386.5 | 355.5 |
| copper | T2 day | 398.4 | 382.8 | 4 / 6 / 0 | 350.3 to 425.2 | 362.8 |
| copper | T3 day | 639.4 | 464 | 2 / 8 / 0 | 479.4 to 837.7 | 499.7 |
| copper | W5 day | 782.2 | 524.9 | 2 / 8 / 0 | 504.8 to 848.7 | 540.1 |
| copper | best by y2 | 0.707 | 0.741 | higher 1 / lower 9 | 0.700 to 0.730 | 0.739 |
| copper | best by y3 | 0.740 | 0.744 | higher 3 / lower 7 | 0.723 to 0.754 | 0.743 |
| copper | best by y5 | 0.747 | 0.758 | higher 5 / lower 5 | 0.744 to 0.757 | 0.753 |

## Conventional lab

SAASBO (0.5 h) has 14 of 16 seeds; missing: 4 (raises LinAlgError (before its first save)); 6 (raises LinAlgError (before its first save)). GP-BO has 16. Paired: 14 seeds (0, 1, 2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15).

| Campaign | Target | SAASBO, paired | GP-BO, paired | SAASBO earlier / later / level | SAASBO, 16 seeds | GP-BO, all its seeds |
|---|---|---:|---:|---:|---:|---:|
| aluminum | T1 day | 224.9 | 248 | 2 / 8 / 4 | 191.5 to 415.4 | 264.5 |
| aluminum | T2 day | 1199.6 | 744.9 | 6 / 5 / 3 | 803.6 to 1345.5 | 744.9 |
| aluminum | T3 day | never | never | 5 / 5 / 4 | never to never | never |
| aluminum | W5 day | never | never | 1 / 0 / 13 | never to never | never |
| aluminum | best by y2 | 0.512 | 0.589 | higher 7 / lower 5 | 0.476 to 0.633 | 0.613 |
| aluminum | best by y3 | 0.631 | 0.696 | higher 7 / lower 7 | 0.548 to 0.706 | 0.696 |
| aluminum | best by y5 | 0.741 | 0.740 | higher 9 / lower 5 | 0.711 to 0.753 | 0.740 |
| copper | T1 day | 1610.4 | 1267.7 | 4 / 9 / 1 | 1344 to never | 1173.5 |
| copper | T2 day | never | 1630.4 | 4 / 8 / 2 | never to never | 1551.8 |
| copper | T3 day | never | never | 0 / 0 / 14 | never to never | never |
| copper | W5 day | never | never | 0 / 0 / 14 | never to never | never |
| copper | best by y2 | 0.154 | 0.333 | higher 3 / lower 7 | 0.000 to 0.332 | 0.333 |
| copper | best by y3 | 0.529 | 0.508 | higher 7 / lower 6 | 0.486 to 0.541 | 0.543 |
| copper | best by y5 | 0.592 | 0.673 | higher 4 / lower 10 | 0.568 to 0.619 | 0.678 |

