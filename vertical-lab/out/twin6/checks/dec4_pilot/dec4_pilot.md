# Round 6b's Dec 4 pilot: what each note changes (heuristic and funnel, HPC scale 1)

The runs: the heuristic (aluminium) and funnel (copper), both labs, both stock rules, **one year** (not two: each run is cheap enough for the job that made it), at HPC scale 1 (round 5's candidate stream, not the grid's 64x), seeds 0-1 with the notes off (round 6 as tier 1 ran it) and on (all five switches), and seed 0 of the automated lab, stocked, with one switch on at a time (EBSD left out: these policies never section a part). A preview, not the grid: two seeds, the cheap policies only, and the queue rule matters most for BOFN and pKGFN, which these runs don't use. Everything is simulated.      python run_batch.py pilot.jsonl 2 LAB:STOCK:fast:SEED:365:1:DEC4 ...    # the runs (run_one.py, one each)

Medians over the seeds named. T1/T2: the first day the campaign's best new alloy reached the target (`>365`: not in the year; the count is the seeds that reached it). Spent: the campaign's own money (stock, consumables, partners and services) over the year. Lots: powder lots made. CPU: seconds a run.

| Lab | Stock | Notes | Seeds | Al best | Al T1 day (seeds) | Cu best | Cu T1 day (seeds) | Al new alloys | Cu new alloys | Al lots | Cu lots | Al spent | Cu spent | CPU s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| automated | lean | off | 0,1 | 0.584 | 162 (2) | 0.519 | 354 (1) | 214 | 6 | 531 | 26 | $371,177 | $232,120 | 84 |
| automated | lean | all on | 0,1 | 0.691 | 167 (2) | 0.326 | 342 (1) | 174 | 6 | 472 | 30 | $357,125 | $284,597 | 80 |
| automated | reorder | off | 0,1 | 0.638 | 99 (2) | 0.691 | 340 (2) | 276 | 15 | 568 | 80 | $522,325 | $538,635 | 79 |
| automated | reorder | all on | 0,1 | 0.596 | 158 (2) | 0.524 | 328 (1) | 244 | 19 | 508 | 80 | $525,526 | $644,589 | 81 |
| automated | reorder | failures only | 0 | 0.703 | 84 (1) | 0.589 | 361 (1) | 224 | 6 | 472 | 57 | $465,144 | $358,583 | 67 |
| automated | reorder | seeding only | 0 | 0.622 | 136 (1) | 0.420 | >365 (0) | 216 | 3 | 455 | 47 | $410,321 | $400,440 | 46 |
| automated | reorder | noise only | 0 | 0.614 | 57 (1) | 0.690 | 358 (1) | 219 | 9 | 534 | 49 | $472,559 | $653,235 | 49 |
| automated | reorder | queue only | 0 | 0.561 | 57 (1) | 0.413 | >365 (0) | 218 | 3 | 499 | 63 | $496,567 | $386,820 | 56 |
| conventional | lean | off | 0,1 | 0.523 | 148 (2) | 0.183 | >365 (0) | 36 | 2 | 85 | 16 | $104,431 | $67,891 | 28 |
| conventional | lean | all on | 0,1 | 0.519 | 213 (2) | 0.260 | >365 (0) | 22 | 2 | 68 | 14 | $84,400 | $66,251 | 28 |
| conventional | reorder | off | 0,1 | 0.682 | 161 (2) | 0.335 | >365 (0) | 50 | 3 | 110 | 18 | $154,067 | $95,662 | 32 |
| conventional | reorder | all on | 0,1 | 0.540 | 160 (2) | 0.475 | >365 (0) | 44 | 2 | 96 | 17 | $160,919 | $84,935 | 29 |

**What the switches did** (each run with all five on): the literature searches' ends (day), the atomizer's failed runs, redos and stopped lots, the jobs the failure floor redid, the actions the queue rule turned away, and the bookings that start after the year.

| Lab | Stock | Seed | Search ends Al / Cu | Atomizer failed Al / Cu | Redos | Lots stopped | Floor redos | Queue: turned away | Bookings past the end |
|---|---|---|---|---|---|---|---|---|---|
| automated | lean | 0 | 44.64 / 61.8 | 125 / 16 | 71 | 70 | 352 | 22 | 6,392 |
| automated | lean | 1 | 30.8 / 19.82 | 91 / 26 | 64 | 53 | 466 | 4 | 5,406 |
| automated | reorder | 0 | 44.64 / 61.8 | 125 / 12 | 68 | 69 | 459 | 586 | 1,384 |
| automated | reorder | 1 | 30.8 / 19.82 | 103 / 45 | 77 | 71 | 618 | 26 | 282 |
| conventional | lean | 0 | 44.64 / 61.8 | 40 / 8 | 19 | 29 | 72 | 19 | 550 |
| conventional | lean | 1 | 30.8 / 19.82 | 35 / 10 | 21 | 24 | 61 | 128 | 578 |
| conventional | reorder | 0 | 44.64 / 61.8 | 40 / 3 | 21 | 22 | 100 | 0 | 42 |
| conventional | reorder | 1 | 30.8 / 19.82 | 20 / 10 | 14 | 16 | 87 | 0 | 110 |

**Run time.** CPU seconds with all five switches over the same run without them (paired by seed): conventional lab 0.92 (n=4), automated lab 1.02 (n=4).

