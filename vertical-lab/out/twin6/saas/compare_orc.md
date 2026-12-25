# SAASBO against GP-BO on ORC's finished rows, with random search (provisional)

**Random search is in every table** (issue 592): uniform draws from the same constrained space on the same seeds, nothing modeled. **The SAASBO and GP-BO rows are provisional:** their acquisition search was weak (issue 591).

**Provisional while seeds 7 and 10 are missing.** The automated lab's SAASBO seeds 7 and 10 raise `LinAlgError` (a Cholesky factor in `saas6.TinySAAS`) and have no rows; they will be rerun once that is fixed. Also missing so far: automated SAASBO seeds 5 and 8 (still running) and 14 (raises `LinAlgError` from its day-729 checkpoint), automated GP-BO seed 4 (has stopped at day 1667 and times out every 24 h), and conventional SAASBO seeds 4 and 6 (raise `LinAlgError` from day 0). Each table uses only the seeds both planners have finished, so it will change as those land.

T1, T2 and T3 are round 6g's targets (`out/twin6/checks/r6g/table6g.py` on `claude/twin-round6`); within 5 % is 95 % of the oracle's best. A day is the median over the seeds of the first simulated day the campaign's best reached the target, with a seed that never reached it counted as later than any day, so *never* means fewer than half reached it; the number in brackets is how many seeds did. Best y2 / y3 / y5 is the median best utility at the end of years two, three and five.

The ORC rows are from twin tree 8a547b5 (issue 557's branch). The conventional lab's GP-BO rows are round 6f's, from twin tree 619127a on GitHub Actions: issue 557's notes say 8a547b5 gives round 6f's rows below its bound's threshold, and the conventional lab's GPs stay far below it (largest call about 0.04 h), but it is not the same code.

Random search's rows are round 6g's `rand6g` from issue 592's branch: it fits no model and none of the switches that differ between these engines act on it, and that branch checks its rows are the same on round 6c's engine and at either HPC-stream scale (`out/twin6/random/checks/stream_identity.md`).

Made by `python out/twin6/saas/compare_orc.py --r6f-ref e73a3fe --random-ref ca45ec4` (in `vertical-lab/`).

### Automated lab: SAASBO against GP-BO and random search, 10 paired seeds (0, 1, 2, 3, 6, 9, 11, 12, 13, 15)

| Campaign | Planner | T1 day (seeds) | T2 day (seeds) | T3 day (seeds) | Within 5 % day (seeds) | Best y2 / y3 / y5 |
|---|---|---|---|---|---|---|
| aluminum | SAASBO, provisional | 218 (10) | 299 (10) | 397 (9) | never (3) | 0.773 / 0.773 / 0.773 |
| aluminum | GP-BO, provisional | 217 (10) | 224 (10) | 419 (9) | never (4) | 0.756 / 0.760 / 0.763 |
| aluminum | random search | 275 (10) | 526 (10) | never (4) | never (1) | 0.657 / 0.708 / 0.720 |
| copper | SAASBO, provisional | 369 (10) | 398 (10) | 639 (10) | 782 (10) | 0.707 / 0.740 / 0.747 |
| copper | GP-BO, provisional | 368 (10) | 383 (10) | 464 (10) | 525 (10) | 0.741 / 0.744 / 0.758 |
| copper | random search | 366 (10) | 411 (10) | 682 (10) | 940 (8) | 0.709 / 0.723 / 0.731 |

SAASBO switched to the default GP (0.5 h a suggestion): aluminum 10 of 10 (median day 1036, at 898 rows); copper 1 of 10 (median day 1730, at 936 rows). Suggestion time the lab waited, median over the seeds: SAASBO 204.0 h, GP-BO 49.4 h in five years.

Rows: SAASBO from ORC, twin tree 8a547b5 (saas.slice-saas_orc-1.jsonl, saas.slice-saas_orc-2.jsonl, saas.slice-saas_orc-3.jsonl, saas.slice-saas_orc-4.jsonl, saas.slice-saas_orc-5.jsonl, saas.slice-saas_orc-6.jsonl); GP-BO from ORC, twin tree 8a547b5 (saas.slice-saas_orc-3.jsonl, saas.slice-saas_orc-5.jsonl, saas.slice-saas_orc-6.jsonl); random search from Actions, twin tree 9e674b7 (issue 592's branch ca45ec4).

### Conventional lab: SAASBO against GP-BO and random search, 14 paired seeds (0, 1, 2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15)

| Campaign | Planner | T1 day (seeds) | T2 day (seeds) | T3 day (seeds) | Within 5 % day (seeds) | Best y2 / y3 / y5 |
|---|---|---|---|---|---|---|
| aluminum | SAASBO, provisional | 225 (13) | 1200 (10) | never (6) | never (1) | 0.512 / 0.631 / 0.741 |
| aluminum | GP-BO, provisional | 248 (14) | 745 (10) | never (5) | never (0) | 0.589 / 0.696 / 0.740 |
| aluminum | random search | 924 (13) | 1619 (8) | never (1) | never (0) | 0.000 / 0.513 / 0.658 |
| copper | SAASBO, provisional | 1610 (8) | never (5) | never (0) | never (0) | 0.155 / 0.529 / 0.592 |
| copper | GP-BO, provisional | 1268 (12) | 1630 (8) | never (0) | never (0) | 0.333 / 0.508 / 0.673 |
| copper | random search | never (4) | never (2) | never (0) | never (0) | 0.285 / 0.481 / 0.488 |

SAASBO switched to the default GP (0.5 h a suggestion): aluminum 0 of 14; copper 0 of 14. Suggestion time the lab waited, median over the seeds: SAASBO 1.8 h, GP-BO 0.1 h in five years.

Rows: SAASBO from ORC, twin tree 8a547b5 (saas.slice-saas_orc-1.jsonl, saas.slice-saas_orc-2.jsonl, saas.slice-saas_orc-3.jsonl, saas.slice-saas_orc-4.jsonl, saas.slice-saas_orc-5.jsonl, saas.slice-saas_orc-6.jsonl); GP-BO from Actions, twin tree 619127a (claude/twin-round6 e73a3fe); random search from Actions, twin tree 9e674b7 (issue 592's branch ca45ec4).

### Automated lab, SAASBO's threshold at 0.25 h (4 seeds: 0, 1, 3, 11)

| Campaign | Planner | T1 day (seeds) | T2 day (seeds) | T3 day (seeds) | Within 5 % day (seeds) | Best y2 / y3 / y5 |
|---|---|---|---|---|---|---|
| aluminum | SAASBO, 0.25 h, provisional | 218 (4) | 309 (4) | 397 (4) | never (1) | 0.792 / 0.792 / 0.792 |
| aluminum | SAASBO, 0.5 h, provisional | 218 (4) | 309 (4) | 397 (4) | never (1) | 0.792 / 0.792 / 0.792 |
| aluminum | GP-BO, provisional | 241 (4) | 261 (4) | 379 (3) | never (1) | 0.754 / 0.754 / 0.754 |
| aluminum | random search | 195 (4) | 755 (4) | never (2) | never (1) | 0.640 / 0.705 / 0.735 |
| copper | SAASBO, 0.25 h, provisional | 369 (4) | 388 (4) | 689 (4) | 690 (4) | 0.714 / 0.736 / 0.748 |
| copper | SAASBO, 0.5 h, provisional | 369 (4) | 388 (4) | 673 (4) | 674 (4) | 0.714 / 0.734 / 0.741 |
| copper | GP-BO, provisional | 378 (4) | 383 (4) | 416 (4) | 563 (4) | 0.735 / 0.739 / 0.754 |
| copper | random search | 387 (4) | 526 (4) | 682 (4) | never (2) | 0.714 / 0.720 / 0.727 |

