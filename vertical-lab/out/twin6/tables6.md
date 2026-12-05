# Round 6: tier 1's numbers (simulated)

Every number on this page is **tier 1's (the baseline: twin tree e3d828c, every Dec 4 switch off, the queue without an end), to be replaced by tier 1b's**. Rows: the experiment `arms_pre` (twin tree e3d828c), 12+ seeds an arm, two years each. Written by `python -m twin.like6`, which reads tier 1b's rows instead, unchanged, once all twelve arms have them.

Money is tracked, not limited. **A campaign's own money** is its stock, consumables, partners and services and scale-up stages; **the lab's money** is its capital (new and used), facility and labour, shared between the campaigns 2 : 1 (aluminium : copper) where a campaign's share is needed. Tier 1's queues had no end and a step is paid when it is booked, so money **to day 730** here is the money booked less the fees of bookings that start after day 730 (`out/twin6/checks/late6.md`); the stock those bookings draw, and the supplies each action is charged when admitted ($25-$120), are still in, since they were paid before day 730.

## Targets

| Target | Aluminium | Copper |
|---|---|---|
| T1: the best existing alloy on this synthetic benchmark | 0.4232 | 0.5559 |
| T2: halfway from it to the best alloy | 0.6393 | 0.6565 |
| T3: three quarters of the way (new; to confirm) | 0.7474 | 0.7069 |

Round 6 changed what limits the labs (money is tracked, not limited) but not the synthetic truths, the search spaces or round 2's oracle, so round 5's two targets keep their meaning and keep round 6 comparable with rounds 3-5: T1, a new alloy that matches the best existing one (the best reference alloy's true utility), and T2, one halfway from there to the best alloy the oracle found. With no budget, a target is reached when the work gets there, and its cost is reported beside it (the campaign's own money on that day, and with the lab's money). T3, three quarters of the way, is new: in tier 1 the automated lab's BOFN and pKGFN reach T2 at most 24 days after T1 (Kaplan-Meier medians), because their first good alloy clears both, and they end at 0.81-0.82 (aluminium) and 0.73-0.74 (copper) against the oracle's 0.855 and 0.757. T1 and T2 can't say how far past that first good alloy a lab gets; T3 can. It was chosen after seeing tier 1, so it is for Sterling to confirm or replace before tier 1b is read.

## 1. Like with like, four ways (days to the target)

The conventional lab's Kaplan-Meier median day over the automated lab's, the same policy in both labs, with a paired bootstrap interval and the seeds that got there (automated vs conventional). `>=` is a lower bound (the conventional lab missed in some seeds). Stocking is not the lab's factor: the mixed pairs show it separately.

### Aluminium

| Target | Policy | both lean | both stocked | automated stocked, conventional lean | automated lean, conventional stocked |
|---|---|---|---|---|---|
| T1 | heuristic | 1.1x (0.8-1.5); 16/16 vs 16/16 | 1.1x (0.7-1.5); 16/16 vs 16/16 | 1.3x (1.0-1.9); 16/16 vs 16/16 | 0.9x (0.5-1.2); 16/16 vs 16/16 |
| T1 | BOFN | 1.9x (1.2-2.1); 16/16 vs 14/16 | 1.2x (1.0-1.6); 16/16 vs 16/16 | 2.6x (1.9-3.2); 16/16 vs 14/16 | 0.8x (0.8-1.0); 16/16 vs 16/16 |
| T1 | pKGFN | 1.5x (1.1-2.0); 16/16 vs 15/16 | 1.1x (0.9-1.5); 16/16 vs 16/16 | 2.1x (1.6-3.2); 16/16 vs 15/16 | 0.8x (0.7-1.0); 16/16 vs 16/16 |
| T2 | heuristic | 1.8x (1.5-∞); 16/16 vs 8/16 | 1.6x (0.8-2.3); 15/16 vs 12/16 | 2.1x (1.9-∞); 15/16 vs 8/16 | 1.4x (0.9-2.0); 16/16 vs 12/16 |
| T2 | BOFN | 1.9x (1.6-2.2); 16/16 vs 12/16 | 1.4x (1.0-2.0); 16/16 vs 16/16 | 2.6x (2.1-3.2); 16/16 vs 12/16 | 1.0x (0.8-1.4); 16/16 vs 16/16 |
| T2 | pKGFN | 1.7x (1.5-∞); 16/16 vs 10/16 | 1.2x (0.9-1.7); 16/16 vs 15/16 | 2.2x (1.8-∞); 16/16 vs 10/16 | 0.9x (0.7-1.3); 16/16 vs 15/16 |
| T3 | heuristic | neither; 0/16 vs 1/16 | neither; 2/16 vs 1/16 | neither; 2/16 vs 1/16 | neither; 0/16 vs 1/16 |
| T3 | BOFN | 1.8x (1.5-∞); 16/16 vs 9/16 | 1.9x (1.5-∞); 16/16 vs 11/16 | 2.3x (1.8-∞); 16/16 vs 9/16 | 1.5x (1.1-∞); 16/16 vs 11/16 |
| T3 | pKGFN | >= 2.3x; 16/16 vs 4/16 | 2.1x (1.4-∞); 16/16 vs 10/16 | >= 2.9x; 16/16 vs 4/16 | 1.7x (1.2-∞); 16/16 vs 10/16 |

### Copper

| Target | Policy | both lean | both stocked | automated stocked, conventional lean | automated lean, conventional stocked |
|---|---|---|---|---|---|
| T1 | funnel | 1.5x (1.2-2.3); 16/16 vs 13/16 | 1.4x (0.8-1.7); 16/16 vs 13/16 | 1.6x (1.3-2.4); 16/16 vs 13/16 | 1.3x (0.7-1.6); 16/16 vs 13/16 |
| T1 | BOFN | 1.2x (1.0-1.6); 16/16 vs 15/16 | 1.1x (0.9-1.5); 16/16 vs 14/16 | 1.4x (1.1-1.9); 16/16 vs 15/16 | 0.9x (0.7-1.3); 16/16 vs 14/16 |
| T1 | pKGFN | 1.2x (1.0-1.7); 16/16 vs 13/16 | 1.0x (0.9-1.5); 16/16 vs 13/16 | 1.4x (1.2-2.0); 16/16 vs 13/16 | 0.9x (0.7-1.2); 16/16 vs 13/16 |
| T2 | funnel | >= 2.4x; 16/16 vs 7/16 | 1.7x (1.0-∞); 16/16 vs 9/16 | >= 2.5x; 16/16 vs 7/16 | 1.7x (1.0-∞); 16/16 vs 9/16 |
| T2 | BOFN | 1.4x (1.1-∞); 16/16 vs 10/16 | 1.3x (0.9-∞); 16/16 vs 10/16 | 1.8x (1.3-∞); 16/16 vs 10/16 | 1.1x (0.7-∞); 16/16 vs 10/16 |
| T2 | pKGFN | 1.4x (1.0-1.9); 16/16 vs 12/16 | 1.4x (0.9-∞); 16/16 vs 10/16 | 1.7x (1.2-2.3); 16/16 vs 12/16 | 1.1x (0.7-∞); 16/16 vs 10/16 |
| T3 | funnel | >= 1.9x; 16/16 vs 1/16 | >= 2.2x; 16/16 vs 3/16 | >= 2.2x; 16/16 vs 1/16 | >= 1.9x; 16/16 vs 3/16 |
| T3 | BOFN | >= 1.7x; 16/16 vs 2/16 | >= 1.3x; 11/16 vs 2/16 | >= 1.3x; 11/16 vs 2/16 | >= 1.7x; 16/16 vs 2/16 |
| T3 | pKGFN | >= 1.5x; 13/16 vs 3/16 | >= 1.4x; 11/16 vs 3/16 | >= 1.4x; 11/16 vs 3/16 | >= 1.5x; 13/16 vs 3/16 |

### Paired differences

Conventional minus automated, in days, over the seeds where both got there (mean ± standard error, and how many seeds), and in how many seeds each lab got there first (automated-conventional; a seed where only one got there counts for it).

| Campaign | Target | Policy | both lean | both stocked |
|---|---|---|---|---|
| Aluminium | T1 | heuristic | +19 ± 21 d (n=16); first 10-6 | +35 ± 31 d (n=16); first 10-6 |
| Aluminium | T1 | BOFN | +172 ± 38 d (n=14); first 13-3 | +68 ± 21 d (n=16); first 12-4 |
| Aluminium | T1 | pKGFN | +165 ± 45 d (n=15); first 13-3 | +63 ± 28 d (n=16); first 10-6 |
| Aluminium | T2 | heuristic | +203 ± 65 d (n=8); first 14-2 | +113 ± 43 d (n=11); first 13-3 |
| Aluminium | T2 | BOFN | +168 ± 46 d (n=12); first 13-3 | +99 ± 29 d (n=16); first 13-3 |
| Aluminium | T2 | pKGFN | +135 ± 51 d (n=10); first 14-2 | +88 ± 38 d (n=15); first 11-5 |
| Aluminium | T3 | heuristic | none both; first 0-1 | +181 d (n=1); first 2-0 |
| Aluminium | T3 | BOFN | +160 ± 41 d (n=9); first 15-1 | +155 ± 40 d (n=11); first 15-1 |
| Aluminium | T3 | pKGFN | +244 ± 73 d (n=4); first 16-0 | +180 ± 56 d (n=10); first 15-1 |
| Copper | T1 | funnel | +148 ± 38 d (n=13); first 14-2 | +35 ± 48 d (n=13); first 9-7 |
| Copper | T1 | BOFN | +98 ± 41 d (n=15); first 12-4 | +43 ± 51 d (n=14); first 10-6 |
| Copper | T1 | pKGFN | +90 ± 39 d (n=13); first 12-4 | +7 ± 31 d (n=13); first 9-7 |
| Copper | T2 | funnel | +144 ± 54 d (n=7); first 15-1 | +42 ± 50 d (n=9); first 12-4 |
| Copper | T2 | BOFN | +88 ± 44 d (n=10); first 15-1 | +16 ± 62 d (n=10); first 12-4 |
| Copper | T2 | pKGFN | +101 ± 38 d (n=12); first 13-3 | -9 ± 69 d (n=10); first 11-5 |
| Copper | T3 | funnel | +344 d (n=1); first 16-0 | +185 ± 56 d (n=3); first 16-0 |
| Copper | T3 | BOFN | -73 ± 139 d (n=2); first 15-1 | -83 d (n=1); first 10-2 |
| Copper | T3 | pKGFN | -59 ± 104 d (n=2); first 12-2 | -76 ± 37 d (n=2); first 9-3 |

### Own money to the target, like with like

The conventional lab's median own money (stock, consumables, partners and services) on the day it first got there, over the automated lab's; the lab's money left out on this basis (section 5 adds it).

| Campaign | Target | Policy | both lean | both stocked |
|---|---|---|---|---|
| Aluminium | T1 | heuristic | 0.9x (0.7-1.5); 16/16 vs 16/16 | 0.9x (0.7-1.1); 16/16 vs 16/16 |
| Aluminium | T1 | BOFN | 0.6x (0.4-0.7); 16/16 vs 14/16 | 0.8x (0.6-1.3); 16/16 vs 16/16 |
| Aluminium | T1 | pKGFN | 0.6x (0.4-0.8); 16/16 vs 15/16 | 0.9x (0.6-1.3); 16/16 vs 16/16 |
| Aluminium | T2 | heuristic | 0.7x (0.5-∞); 16/16 vs 8/16 | 0.6x (0.3-0.8); 15/16 vs 12/16 |
| Aluminium | T2 | BOFN | 0.7x (0.4-0.9); 16/16 vs 12/16 | 0.9x (0.4-1.3); 16/16 vs 16/16 |
| Aluminium | T2 | pKGFN | 0.5x (0.5-∞); 16/16 vs 10/16 | 0.4x (0.3-1.1); 16/16 vs 15/16 |
| Aluminium | T3 | heuristic | neither; 0/16 vs 1/16 | neither; 2/16 vs 1/16 |
| Aluminium | T3 | BOFN | 0.5x (0.3-∞); 16/16 vs 9/16 | 0.5x (0.4-∞); 16/16 vs 11/16 |
| Aluminium | T3 | pKGFN | >= 0.8x; 16/16 vs 4/16 | 0.6x (0.4-∞); 16/16 vs 10/16 |
| Copper | T1 | funnel | 0.5x (0.3-0.7); 16/16 vs 13/16 | 0.3x (0.2-0.4); 16/16 vs 13/16 |
| Copper | T1 | BOFN | 0.1x (0.1-0.1); 16/16 vs 15/16 | 0.1x (0.0-0.2); 16/16 vs 14/16 |
| Copper | T1 | pKGFN | 0.1x (0.1-0.2); 16/16 vs 13/16 | 0.1x (0.1-0.2); 16/16 vs 13/16 |
| Copper | T2 | funnel | >= 0.6x; 16/16 vs 7/16 | 0.3x (0.2-∞); 16/16 vs 9/16 |
| Copper | T2 | BOFN | 0.1x (0.1-∞); 16/16 vs 10/16 | 0.1x (0.0-∞); 16/16 vs 10/16 |
| Copper | T2 | pKGFN | 0.1x (0.1-0.2); 16/16 vs 12/16 | 0.1x (0.1-∞); 16/16 vs 10/16 |
| Copper | T3 | funnel | >= 0.4x; 16/16 vs 1/16 | >= 0.3x; 16/16 vs 3/16 |
| Copper | T3 | BOFN | >= 0.1x; 16/16 vs 2/16 | >= 0.1x; 11/16 vs 2/16 |
| Copper | T3 | pKGFN | >= 0.1x; 13/16 vs 3/16 | >= 0.0x; 11/16 vs 3/16 |

## 2. The arms: days to each target, best new alloy, counters

Kaplan-Meier median day (seeds that got there of all), and the mean best new alloy's true utility ± its standard error.

| Arm | Al T1 | Al T2 | Al T3 | Al best | Cu T1 | Cu T2 | Cu T3 | Cu best |
|---|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | 99 (16/16) | 300 (15/16) | never (2/16) | 0.708 ± 0.009 | 281 (16/16) | 298 (16/16) | 328 (16/16) | 0.734 ± 0.004 |
| automated, heuristic / funnel, lean | 119 (16/16) | 359 (16/16) | never (0/16) | 0.698 ± 0.006 | 292 (16/16) | 298 (16/16) | 379 (16/16) | 0.733 ± 0.004 |
| automated, BOFN, stocked | 197 (16/16) | 197 (16/16) | 239 (16/16) | 0.822 ± 0.005 | 310 (16/16) | 310 (16/16) | 554 (11/16) | 0.725 ± 0.007 |
| automated, BOFN, lean | 275 (16/16) | 275 (16/16) | 303 (16/16) | 0.813 ± 0.005 | 379 (16/16) | 398 (16/16) | 418 (16/16) | 0.745 ± 0.005 |
| automated, pKGFN, stocked | 196 (16/16) | 220 (16/16) | 256 (16/16) | 0.820 ± 0.006 | 310 (16/16) | 312 (16/16) | 541 (11/16) | 0.730 ± 0.007 |
| automated, pKGFN, lean | 280 (16/16) | 282 (16/16) | 322 (16/16) | 0.810 ± 0.005 | 365 (16/16) | 380 (16/16) | 502 (13/16) | 0.733 ± 0.006 |
| conventional, heuristic / funnel, stocked | 105 (16/16) | 486 (12/16) | never (1/16) | 0.662 ± 0.015 | 382 (13/16) | 500 (9/16) | never (3/16) | 0.632 ± 0.026 |
| conventional, heuristic / funnel, lean | 128 (16/16) | 645 (8/16) | never (1/16) | 0.621 ± 0.019 | 446 (13/16) | never (7/16) | never (1/16) | 0.616 ± 0.026 |
| conventional, BOFN, stocked | 232 (16/16) | 268 (16/16) | 452 (11/16) | 0.768 ± 0.009 | 349 (14/16) | 419 (10/16) | never (2/16) | 0.655 ± 0.017 |
| conventional, BOFN, lean | 518 (14/16) | 518 (12/16) | 554 (9/16) | 0.613 ± 0.066 | 442 (15/16) | 553 (10/16) | never (2/16) | 0.649 ± 0.022 |
| conventional, pKGFN, stocked | 218 (16/16) | 262 (15/16) | 532 (10/16) | 0.759 ± 0.014 | 313 (13/16) | 426 (10/16) | never (3/16) | 0.613 ± 0.045 |
| conventional, pKGFN, lean | 422 (15/16) | 487 (10/16) | never (4/16) | 0.661 ± 0.032 | 442 (13/16) | 546 (12/16) | never (3/16) | 0.652 ± 0.024 |

Counters, mean over seeds (round 5's definitions: designed = candidates the HPC stream computed; lots made = powder lots; tested = designs through the full chain, re-made references included, so a little above the new alloys section 5 divides by):

| Arm | Al designed | Al lots | Al alloys made | Al printed | Al tested | Cu designed | Cu lots | Cu alloys made | Cu printed | Cu tested |
|---|---|---|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | 2.99M | 1229 | 820 | 681 | 586 | 2.81M | 491 | 490 | 484 | 301 |
| automated, heuristic / funnel, lean | 2.99M | 1234 | 813 | 661 | 586 | 2.81M | 342 | 341 | 339 | 210 |
| automated, BOFN, stocked | 2.99M | 868 | 868 | 197 | 109 | 2.82M | 579 | 2637 | 2636 | 48 |
| automated, BOFN, lean | 2.99M | 811 | 811 | 202 | 106 | 2.82M | 522 | 2242 | 2242 | 95 |
| automated, pKGFN, stocked | 2.99M | 897 | 897 | 193 | 112 | 2.82M | 536 | 2473 | 2472 | 52 |
| automated, pKGFN, lean | 2.99M | 871 | 871 | 208 | 121 | 2.82M | 486 | 2341 | 2341 | 61 |
| conventional, heuristic / funnel, stocked | 2.99M | 214 | 143 | 115 | 105 | 2.82M | 37 | 37 | 18 | 7 |
| conventional, heuristic / funnel, lean | 2.99M | 167 | 111 | 71 | 67 | 2.82M | 34 | 34 | 16 | 6 |
| conventional, BOFN, stocked | 2.99M | 224 | 224 | 31 | 18 | 2.82M | 15 | 21 | 18 | 5 |
| conventional, BOFN, lean | 2.99M | 162 | 162 | 14 | 7 | 2.82M | 13 | 21 | 18 | 4 |
| conventional, pKGFN, stocked | 2.99M | 231 | 231 | 29 | 22 | 2.82M | 15 | 21 | 18 | 4 |
| conventional, pKGFN, lean | 2.99M | 161 | 161 | 19 | 12 | 2.82M | 13 | 20 | 18 | 4 |

## 3. Within one lab: the policy and the stock rule

Policy: the cheap policy's median day over BOFN's or pKGFN's, same lab, stock rule and seeds (above 1: the optimizer is faster); the seeds that got there are the optimizer's vs the cheap policy's. Stock: lean over stocked, same lab and policy; the seeds are stocked vs lean.

| Lab | Stock | Optimizer | Campaign | T1 | T2 | T3 |
|---|---|---|---|---|---|---|
| automated | stocked | BOFN | Aluminium | 0.5x (0.4-0.8); 16/16 vs 16/16 | 1.5x (1.3-1.8); 16/16 vs 15/16 | >= 3.1x; 16/16 vs 2/16 |
| automated | stocked | BOFN | Copper | 0.9x (0.8-1.1); 16/16 vs 16/16 | 1.0x (0.9-1.1); 16/16 vs 16/16 | 0.6x (0.0-0.7); 11/16 vs 16/16 |
| automated | stocked | pKGFN | Aluminium | 0.5x (0.4-0.7); 16/16 vs 16/16 | 1.4x (1.2-1.7); 16/16 vs 15/16 | >= 2.9x; 16/16 vs 2/16 |
| automated | stocked | pKGFN | Copper | 0.9x (0.8-1.0); 16/16 vs 16/16 | 1.0x (0.8-1.1); 16/16 vs 16/16 | 0.6x (0.0-0.7); 11/16 vs 16/16 |
| automated | lean | BOFN | Aluminium | 0.4x (0.4-0.5); 16/16 vs 16/16 | 1.3x (0.8-1.6); 16/16 vs 16/16 | >= 2.4x; 16/16 vs 0/16 |
| automated | lean | BOFN | Copper | 0.8x (0.7-1.0); 16/16 vs 16/16 | 0.7x (0.7-0.9); 16/16 vs 16/16 | 0.9x (0.7-1.0); 16/16 vs 16/16 |
| automated | lean | pKGFN | Aluminium | 0.4x (0.4-0.6); 16/16 vs 16/16 | 1.3x (0.8-1.6); 16/16 vs 16/16 | >= 2.3x; 16/16 vs 0/16 |
| automated | lean | pKGFN | Copper | 0.8x (0.7-1.0); 16/16 vs 16/16 | 0.8x (0.7-1.0); 16/16 vs 16/16 | 0.8x (0.5-0.9); 13/16 vs 16/16 |
| conventional | stocked | BOFN | Aluminium | 0.5x (0.3-0.7); 16/16 vs 16/16 | 1.8x (0.9-2.9); 16/16 vs 12/16 | >= 1.6x; 11/16 vs 1/16 |
| conventional | stocked | BOFN | Copper | 1.1x (0.6-1.4); 14/16 vs 13/16 | 1.2x (0.0-∞); 10/16 vs 9/16 | neither; 2/16 vs 3/16 |
| conventional | stocked | pKGFN | Aluminium | 0.5x (0.3-0.7); 16/16 vs 16/16 | 1.9x (1.1-3.1); 15/16 vs 12/16 | >= 1.4x; 10/16 vs 1/16 |
| conventional | stocked | pKGFN | Copper | 1.2x (0.6-1.5); 13/16 vs 13/16 | 1.2x (0.0-∞); 10/16 vs 9/16 | neither; 3/16 vs 3/16 |
| conventional | lean | BOFN | Aluminium | 0.2x (0.2-0.4); 14/16 vs 16/16 | 1.2x (1.0-∞); 12/16 vs 8/16 | >= 1.3x; 9/16 vs 1/16 |
| conventional | lean | BOFN | Copper | 1.0x (0.7-1.6); 15/16 vs 13/16 | >= 1.3x; 10/16 vs 7/16 | neither; 2/16 vs 1/16 |
| conventional | lean | pKGFN | Aluminium | 0.3x (0.2-0.4); 15/16 vs 16/16 | 1.3x (0.0-∞); 10/16 vs 8/16 | neither; 4/16 vs 1/16 |
| conventional | lean | pKGFN | Copper | 1.0x (0.7-1.6); 13/16 vs 13/16 | >= 1.3x; 12/16 vs 7/16 | neither; 3/16 vs 1/16 |

| Lab | Policy | Campaign | T1 | T2 | T3 |
|---|---|---|---|---|---|
| automated | heuristic / funnel | Aluminium | 1.2x (0.9-1.6); 16/16 vs 16/16 | 1.2x (0.7-1.5); 15/16 vs 16/16 | neither; 2/16 vs 0/16 |
| automated | heuristic / funnel | Copper | 1.0x (1.0-1.1); 16/16 vs 16/16 | 1.0x (0.9-1.1); 16/16 vs 16/16 | 1.2x (1.0-1.4); 16/16 vs 16/16 |
| automated | BOFN | Aluminium | 1.4x (1.2-1.7); 16/16 vs 16/16 | 1.4x (1.1-1.6); 16/16 vs 16/16 | 1.3x (1.1-1.7); 16/16 vs 16/16 |
| automated | BOFN | Copper | 1.2x (1.0-1.4); 16/16 vs 16/16 | 1.3x (1.1-1.4); 16/16 vs 16/16 | 0.8x (0.0-0.9); 11/16 vs 16/16 |
| automated | pKGFN | Aluminium | 1.4x (1.3-1.6); 16/16 vs 16/16 | 1.3x (1.1-1.6); 16/16 vs 16/16 | 1.3x (1.1-1.9); 16/16 vs 16/16 |
| automated | pKGFN | Copper | 1.2x (1.0-1.4); 16/16 vs 16/16 | 1.2x (1.0-1.5); 16/16 vs 16/16 | 0.9x (0.0-1.1); 11/16 vs 13/16 |
| conventional | heuristic / funnel | Aluminium | 1.2x (0.9-1.7); 16/16 vs 16/16 | 1.3x (0.9-∞); 12/16 vs 8/16 | neither; 1/16 vs 1/16 |
| conventional | heuristic / funnel | Copper | 1.2x (1.0-2.2); 13/16 vs 13/16 | >= 1.5x; 9/16 vs 7/16 | neither; 3/16 vs 1/16 |
| conventional | BOFN | Aluminium | 2.2x (1.5-2.4); 16/16 vs 14/16 | 1.9x (1.2-2.5); 16/16 vs 12/16 | 1.2x (0.0-∞); 11/16 vs 9/16 |
| conventional | BOFN | Copper | 1.3x (1.1-1.6); 14/16 vs 15/16 | 1.3x (0.0-∞); 10/16 vs 10/16 | neither; 2/16 vs 2/16 |
| conventional | pKGFN | Aluminium | 1.9x (1.4-2.6); 16/16 vs 15/16 | 1.9x (1.3-∞); 15/16 vs 10/16 | >= 1.4x; 10/16 vs 4/16 |
| conventional | pKGFN | Copper | 1.4x (1.1-1.9); 13/16 vs 13/16 | 1.3x (0.0-2.0); 10/16 vs 12/16 | neither; 3/16 vs 3/16 |

## 4. Money by category, to day 730

Each campaign's own money to day 730 (median over seeds; late fees out), by category, and the money booked for comparison (late fees in).

| Arm | Campaign | stock | consumables | partners and services | scale-up stages | to day 730 | booked | late fees |
|---|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | Aluminium | $578k | $307k | $52k | $84k | **$1.04M** | $1.04M | $582 |
| automated, heuristic / funnel, stocked | Copper | $1.45M | $236k | $7.6k | $35k | **$1.72M** | $1.72M | $184 |
| automated, heuristic / funnel, lean | Aluminium | $471k | $301k | $20k | $62k | **$867k** | $877k | $7.1k |
| automated, heuristic / funnel, lean | Copper | $942k | $162k | $5.3k | $35k | **$1.13M** | $1.13M | $914 |
| automated, BOFN, stocked | Aluminium | $409k | $61k | $7.5k | $77k | **$576k** | $576k | $45 |
| automated, BOFN, stocked | Copper | $3.46M | $636k | $9.3k | $28k | **$4.15M** | $4.51M | $187k |
| automated, BOFN, lean | Aluminium | $272k | $59k | $2.4k | $107k | **$452k** | $454k | $1.3k |
| automated, BOFN, lean | Copper | $1.72M | $580k | $7.7k | $28k | **$2.33M** | $2.47M | $53k |
| automated, pKGFN, stocked | Aluminium | $432k | $50k | $8.4k | $65k | **$561k** | $565k | $64 |
| automated, pKGFN, stocked | Copper | $3.54M | $611k | $9.1k | $28k | **$4.16M** | $4.41M | $165k |
| automated, pKGFN, lean | Aluminium | $298k | $58k | $2.4k | $79k | **$448k** | $450k | $1.1k |
| automated, pKGFN, lean | Copper | $1.64M | $566k | $7.7k | $28k | **$2.22M** | $2.32M | $84k |
| conventional, heuristic / funnel, stocked | Aluminium | $74k | $20k | $222k | $12k | **$330k** | $333k | $2.1k |
| conventional, heuristic / funnel, stocked | Copper | $120k | $1.9k | $26k | $7.0k | **$166k** | $166k | $36 |
| conventional, heuristic / funnel, lean | Aluminium | $46k | $14k | $148k | $9.4k | **$216k** | $226k | $5.8k |
| conventional, heuristic / funnel, lean | Copper | $99k | $1.5k | $22k | $0 | **$128k** | $130k | $563 |
| conventional, BOFN, stocked | Aluminium | $84k | $2.7k | $42k | $88k | **$218k** | $218k | $131 |
| conventional, BOFN, stocked | Copper | $83k | $2.4k | $29k | $28k | **$130k** | $130k | $24 |
| conventional, BOFN, lean | Aluminium | $52k | $1.1k | $20k | $28k | **$110k** | $111k | $503 |
| conventional, BOFN, lean | Copper | $58k | $2.1k | $26k | $3.0k | **$90k** | $95k | $3.4k |
| conventional, pKGFN, stocked | Aluminium | $86k | $3.2k | $40k | $97k | **$231k** | $231k | $48 |
| conventional, pKGFN, stocked | Copper | $82k | $2.6k | $29k | $21k | **$127k** | $133k | $302 |
| conventional, pKGFN, lean | Aluminium | $51k | $1.8k | $27k | $38k | **$130k** | $132k | $913 |
| conventional, pKGFN, lean | Copper | $59k | $2.1k | $25k | $6.0k | **$92k** | $95k | $4.3k |

The lab's money by day 730 (median over seeds):

| Arm | capital, new | capital, used | facility | labour | total |
|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | $4.16M | $68k | $1.15M | $456k | $5.84M |
| automated, heuristic / funnel, lean | $4.16M | $68k | $1.15M | $408k | $5.79M |
| automated, BOFN, stocked | $4.16M | $68k | $1.15M | $516k | $5.89M |
| automated, BOFN, lean | $4.16M | $68k | $1.15M | $440k | $5.83M |
| automated, pKGFN, stocked | $4.16M | $68k | $1.15M | $511k | $5.89M |
| automated, pKGFN, lean | $4.16M | $68k | $1.15M | $450k | $5.84M |
| conventional, heuristic / funnel, stocked | $0 | $0 | $98k | $138k | $236k |
| conventional, heuristic / funnel, lean | $0 | $0 | $98k | $110k | $208k |
| conventional, BOFN, stocked | $0 | $0 | $98k | $104k | $202k |
| conventional, BOFN, lean | $0 | $0 | $98k | $79k | $177k |
| conventional, pKGFN, stocked | $0 | $0 | $98k | $105k | $204k |
| conventional, pKGFN, lean | $0 | $0 | $98k | $82k | $180k |

### Over time

Cumulative own money at each quarter's end and at the end of the run (median over seeds of each seed's total, as booked: a quarter's figure includes bookings made by then for later work, so tier 1's figures run ahead of the work, most in the automated lab's copper with BOFN and pKGFN; the end column is as booked too, so it is above section 4's money to day 730 by the late fees).

| Arm | Campaign | day 91 | day 182 | day 273 | day 364 | day 455 | day 546 | day 637 | day 728 | end |
|---|---|---|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | Aluminium | $35k | $73k | $277k | $452k | $580k | $714k | $863k | $1.03M | $1.04M |
| automated, heuristic / funnel, stocked | Copper | $93k | $96k | $274k | $694k | $958k | $1.19M | $1.46M | $1.71M | $1.72M |
| automated, heuristic / funnel, lean | Aluminium | $12k | $31k | $141k | $316k | $448k | $587k | $729k | $873k | $877k |
| automated, heuristic / funnel, lean | Copper | $24k | $30k | $143k | $302k | $524k | $739k | $919k | $1.13M | $1.13M |
| automated, BOFN, stocked | Aluminium | $44k | $61k | $237k | $352k | $406k | $442k | $508k | $576k | $576k |
| automated, BOFN, stocked | Copper | $65k | $67k | $532k | $1.73M | $2.16M | $2.71M | $3.97M | $4.51M | $4.51M |
| automated, BOFN, lean | Aluminium | $14k | $24k | $98k | $188k | $245k | $321k | $377k | $452k | $454k |
| automated, BOFN, lean | Copper | $14k | $21k | $254k | $761k | $1.01M | $1.73M | $2.01M | $2.44M | $2.47M |
| automated, pKGFN, stocked | Aluminium | $44k | $60k | $220k | $302k | $364k | $448k | $515k | $560k | $565k |
| automated, pKGFN, stocked | Copper | $65k | $67k | $325k | $1.23M | $1.77M | $2.86M | $3.92M | $4.41M | $4.41M |
| automated, pKGFN, lean | Aluminium | $14k | $24k | $101k | $200k | $262k | $347k | $381k | $450k | $450k |
| automated, pKGFN, lean | Copper | $14k | $21k | $203k | $675k | $997k | $1.70M | $1.95M | $2.28M | $2.32M |
| conventional, heuristic / funnel, stocked | Aluminium | $32k | $66k | $105k | $149k | $197k | $239k | $285k | $331k | $333k |
| conventional, heuristic / funnel, stocked | Copper | $86k | $89k | $93k | $102k | $111k | $123k | $142k | $166k | $166k |
| conventional, heuristic / funnel, lean | Aluminium | $12k | $36k | $63k | $96k | $124k | $155k | $186k | $222k | $226k |
| conventional, heuristic / funnel, lean | Copper | $24k | $31k | $48k | $66k | $76k | $97k | $109k | $128k | $130k |
| conventional, BOFN, stocked | Aluminium | $39k | $50k | $71k | $95k | $125k | $157k | $189k | $218k | $218k |
| conventional, BOFN, stocked | Copper | $55k | $61k | $66k | $76k | $95k | $107k | $118k | $130k | $130k |
| conventional, BOFN, lean | Aluminium | $15k | $26k | $37k | $52k | $61k | $79k | $100k | $109k | $111k |
| conventional, BOFN, lean | Copper | $13k | $24k | $34k | $45k | $56k | $70k | $80k | $95k | $95k |
| conventional, pKGFN, stocked | Aluminium | $39k | $51k | $75k | $109k | $135k | $166k | $201k | $230k | $231k |
| conventional, pKGFN, stocked | Copper | $55k | $60k | $67k | $77k | $92k | $108k | $121k | $133k | $133k |
| conventional, pKGFN, lean | Aluminium | $15k | $27k | $40k | $53k | $64k | $84k | $100k | $131k | $132k |
| conventional, pKGFN, lean | Copper | $13k | $24k | $33k | $45k | $57k | $69k | $77k | $95k | $95k |

The lab's money (capital, facility, labour) at each quarter's end:

| Arm | day 91 | day 182 | day 273 | day 364 | day 455 | day 546 | day 637 | day 728 | end |
|---|---|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | $2.90M | $4.67M | $4.99M | $5.16M | $5.33M | $5.50M | $5.67M | $5.84M | $5.84M |
| automated, heuristic / funnel, lean | $2.90M | $4.65M | $4.97M | $5.14M | $5.30M | $5.47M | $5.62M | $5.79M | $5.79M |
| automated, BOFN, stocked | $2.89M | $4.66M | $4.98M | $5.16M | $5.34M | $5.52M | $5.71M | $5.89M | $5.89M |
| automated, BOFN, lean | $2.89M | $4.65M | $4.96M | $5.14M | $5.32M | $5.48M | $5.66M | $5.82M | $5.83M |
| automated, pKGFN, stocked | $2.89M | $4.66M | $4.98M | $5.15M | $5.34M | $5.52M | $5.70M | $5.88M | $5.89M |
| automated, pKGFN, lean | $2.89M | $4.65M | $4.96M | $5.14M | $5.31M | $5.49M | $5.66M | $5.84M | $5.84M |
| conventional, heuristic / funnel, stocked | $24k | $53k | $82k | $113k | $144k | $174k | $204k | $235k | $236k |
| conventional, heuristic / funnel, lean | $20k | $46k | $72k | $99k | $126k | $153k | $180k | $207k | $208k |
| conventional, BOFN, stocked | $21k | $46k | $71k | $97k | $123k | $148k | $175k | $201k | $202k |
| conventional, BOFN, lean | $19k | $42k | $64k | $86k | $109k | $132k | $155k | $177k | $177k |
| conventional, pKGFN, stocked | $21k | $46k | $72k | $99k | $124k | $150k | $177k | $203k | $204k |
| conventional, pKGFN, lean | $19k | $42k | $65k | $86k | $109k | $133k | $156k | $179k | $180k |

## 5. Money to each target, and per alloy

Own money on the day the campaign first got there (median over the seeds that did): its stock, consumables, partners and services, as the row's `spend_to_target` counts it (the scale-up stages left out); and with its share of the lab's money paid by then (2 : 1, capital at purchase). T1 and T2 are the engine's own figures on the day; T3, which the engine doesn't price, is read off the weekly spend curve (within about 2 % of the daily cash log). A seed that never got there is counted at its money as booked by the end of the run.

| Arm | Campaign | T1 own | T1 with the lab's | T2 own | T2 with the lab's | T3 own | T3 with the lab's |
|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | Aluminium | $40k | $2.16M | $366k (15/16) | $3.77M | $475k (2/16) | $3.94M |
| automated, heuristic / funnel, stocked | Copper | $372k | $2.04M | $441k | $2.15M | $539k | $2.25M |
| automated, heuristic / funnel, lean | Aluminium | $20k | $2.60M | $279k | $3.73M | - (0/16) | - |
| automated, heuristic / funnel, lean | Copper | $192k | $1.87M | $216k | $1.90M | $338k | $2.04M |
| automated, BOFN, stocked | Aluminium | $72k | $3.20M | $72k | $3.29M | $186k | $3.44M |
| automated, BOFN, stocked | Copper | $961k | $2.65M | $1.19M | $2.90M | $2.15M (11/16) | $3.96M |
| automated, BOFN, lean | Aluminium | $104k | $3.42M | $106k | $3.43M | $134k | $3.52M |
| automated, BOFN, lean | Copper | $680k | $2.39M | $798k | $2.55M | $933k | $2.68M |
| automated, pKGFN, stocked | Aluminium | $70k | $3.20M | $151k | $3.41M | $195k | $3.50M |
| automated, pKGFN, stocked | Copper | $820k | $2.50M | $928k | $2.62M | $1.89M (11/16) | $3.65M |
| automated, pKGFN, lean | Aluminium | $103k | $3.43M | $119k | $3.44M | $146k | $3.53M |
| automated, pKGFN, lean | Copper | $549k | $2.27M | $728k | $2.47M | $1.36M (13/16) | $3.17M |
| conventional, heuristic / funnel, stocked | Aluminium | $35k | $52k | $160k (12/16) | $239k | $212k (1/16) | $317k |
| conventional, heuristic / funnel, stocked | Copper | $95k (13/16) | $130k | $97k (9/16) | $130k | $119k (3/16) | $173k |
| conventional, heuristic / funnel, lean | Aluminium | $20k | $41k | $163k (8/16) | $270k | $73k (1/16) | $128k |
| conventional, heuristic / funnel, lean | Copper | $77k (13/16) | $116k | $68k (7/16) | $105k | $105k (1/16) | $165k |
| conventional, BOFN, stocked | Aluminium | $62k | $104k | $66k | $113k | $85k (11/16) | $163k |
| conventional, BOFN, stocked | Copper | $71k (14/16) | $102k | $69k (10/16) | $99k | $71k (2/16) | $100k |
| conventional, BOFN, lean | Aluminium | $55k (14/16) | $133k | $57k (12/16) | $138k | $54k (9/16) | $137k |
| conventional, BOFN, lean | Copper | $64k (15/16) | $98k | $64k (10/16) | $94k | $47k (2/16) | $81k |
| conventional, pKGFN, stocked | Aluminium | $62k | $97k | $63k (15/16) | $109k | $85k (10/16) | $156k |
| conventional, pKGFN, stocked | Copper | $73k (13/16) | $101k | $69k (10/16) | $97k | $75k (3/16) | $109k |
| conventional, pKGFN, lean | Aluminium | $58k (15/16) | $125k | $57k (10/16) | $129k | $65k (4/16) | $154k |
| conventional, pKGFN, lean | Copper | $49k (13/16) | $81k | $62k (12/16) | $101k | $48k (3/16) | $82k |

### Per new alloy tested, with fixed costs from the day each item is online

fixed costs: twin/econ.py's items (depreciation straight line over each item's life, service, electricity, floor space and the building's share), the open floor and the fixed staff, from the day each item is online (the space's open floor from the day the space is ready), an item bought used depreciated at what was paid for it; shared between the campaigns 2 : 1. Plus the hands-on hours booked on people, each campaign's own (by the operators' hours it booked).

Fixed costs a year if everything ran all year: automated $1.18M, conventional $121k. The conventional lab's equipment is all there on day 0, so its two bases agree.

| Arm | Lab's fixed, 2 y (online / day 0) | Campaign | new alloys tested | own per alloy | with fixed, from online | with fixed, from day 0 (round 5) | to T1 with fixed | to T2 with fixed | to T3 with fixed |
|---|---|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | $2.17M / $2.52M | Aluminium | 584 | $1.7k | $4.1k | $4.5k | $88k | $828k (15/16) | $1.08M (2/16) |
| automated, heuristic / funnel, stocked | $2.17M / $2.52M | Copper | 301 | $5.6k | $7.9k | $8.3k | $573k | $683k | $802k |
| automated, heuristic / funnel, lean | $2.11M / $2.47M | Aluminium | 583 | $1.5k | $3.9k | $4.2k | $108k | $886k | - (0/16) |
| automated, heuristic / funnel, lean | $2.11M / $2.47M | Copper | 210 | $5.3k | $8.6k | $9.1k | $421k | $461k | $611k |
| automated, BOFN, stocked | $2.22M / $2.58M | Aluminium | 109 | $5.1k | $19k | $21k | $291k | $291k | $472k |
| automated, BOFN, stocked | $2.22M / $2.58M | Copper | 48 | $85k | $104k | $107k | $1.21M | $1.48M | $2.65M (11/16) |
| automated, BOFN, lean | $2.15M / $2.50M | Aluminium | 106 | $4.4k | $18k | $20k | $471k | $471k | $570k |
| automated, BOFN, lean | $2.15M / $2.50M | Copper | 94 | $25k | $33k | $34k | $1.00M | $1.17M | $1.30M |
| automated, pKGFN, stocked | $2.21M / $2.57M | Aluminium | 111 | $5.5k | $20k | $22k | $281k | $402k | $516k |
| automated, pKGFN, stocked | $2.21M / $2.57M | Copper | 52 | $85k | $105k | $108k | $1.05M | $1.17M | $2.34M (11/16) |
| automated, pKGFN, lean | $2.16M / $2.51M | Aluminium | 120 | $4.1k | $17k | $19k | $481k | $500k | $637k |
| automated, pKGFN, lean | $2.16M / $2.51M | Copper | 61 | $49k | $66k | $69k | $854k | $1.10M | $1.82M (13/16) |
| conventional, heuristic / funnel, stocked | $364k / $364k | Aluminium | 103 | $3.2k | $5.8k | $5.8k | $69k | $288k (12/16) | $384k (1/16) |
| conventional, heuristic / funnel, stocked | $364k / $364k | Copper | 7 | $24k | $39k | $39k | $143k (13/16) | $143k (9/16) | $194k (3/16) |
| conventional, heuristic / funnel, lean | $336k / $336k | Aluminium | 65 | $3.1k | $6.3k | $6.3k | $57k | $342k (8/16) | $166k (1/16) |
| conventional, heuristic / funnel, lean | $336k / $336k | Copper | 6 | $22k | $39k | $39k | $138k (13/16) | $124k (7/16) | $194k (1/16) |
| conventional, BOFN, stocked | $330k / $330k | Aluminium | 17 | $12k | $27k | $27k | $136k | $149k | $222k (11/16) |
| conventional, BOFN, stocked | $330k / $330k | Copper | 5 | $30k | $51k | $51k | $117k (14/16) | $115k (10/16) | $114k (2/16) |
| conventional, BOFN, lean | $305k / $305k | Aluminium | 7 | $17k | $51k | $51k | $194k (14/16) | $196k (12/16) | $195k (9/16) |
| conventional, BOFN, lean | $305k / $305k | Copper | 4 | $27k | $54k | $54k | $122k (15/16) | $118k (10/16) | $102k (2/16) |
| conventional, pKGFN, stocked | $331k / $331k | Aluminium | 21 | $11k | $24k | $24k | $123k | $143k (15/16) | $210k (10/16) |
| conventional, pKGFN, stocked | $331k / $331k | Copper | 4 | $28k | $47k | $47k | $114k (13/16) | $111k (10/16) | $126k (3/16) |
| conventional, pKGFN, lean | $307k / $307k | Aluminium | 11 | $10k | $30k | $30k | $177k (15/16) | $183k (10/16) | $221k (4/16) |
| conventional, pKGFN, lean | $307k / $307k | Copper | 4 | $24k | $48k | $48k | $104k (13/16) | $126k (12/16) | $103k (3/16) |

## 6. The shared station roles

Each role's busiest quarter: its unit-hours used by both campaigns over the hours it offered (the lab's own stations and the outside routes of a role together), mean over seeds; in brackets, its busiest station where that differs and is over 70 % (pooling an in-house station with an idle outside route can hide a full one). **Bold** binds: the role or one of its stations over 70 % in some quarter. A partner capped at so many sessions in so many days (Utah's MIDI and MX-Lab, Mines, Valimet, Ames, 3D Powder Tech) offers those sessions at its hours a session, not its calendar; Ames, one session in 300 days, is taken over the whole run. The conventional lab has 26 roles; the automated lab has the same 26 and its robot cell.

### The automated lab

| Role | heuristic / funnel, stocked | heuristic / funnel, lean | BOFN, stocked | BOFN, lean | pKGFN, stocked | pKGFN, lean | Al share (BOFN, stocked) |
|---|---|---|---|---|---|---|---|
| ames | **80 %** | **74 %** | 59 % | 49 % | 59 % | 51 % | 0 % |
| atomizer | **90 %** | **79 %** | **87 %** | **85 %** | **85 %** | **86 %** | 39 % |
| byu_icpms | 1 % | 1 % | 1 % | 2 % | 1 % | 2 % | 0 % |
| byu_sem | 20 % | 18 % | 22 % | 22 % | 23 % | 22 % | 19 % |
| cubxl | 4 % | 3 % | 21 % | 24 % | 20 % | 23 % | 0 % |
| density | 4 % | 4 % | 1 % | 1 % | 1 % | 1 % | 100 % |
| doser | 26 % | 26 % | 35 % | 36 % | 35 % | 36 % | 35 % |
| edm | 9 % | 8 % | 5 % | 7 % | 5 % | 6 % | 22 % |
| furnace | 4 % | 3 % | 2 % | 2 % | 2 % | 2 % | 49 % |
| hardness | 3 % | 3 % | 6 % | 6 % | 6 % | 6 % | 4 % |
| immersion | **94 %** | **73 %** | 27 % | 56 % | 29 % | 32 % | 0 % |
| lpbf_3dpt | 29 % | 10 % | 7 % | 9 % | 7 % | 6 % | 100 % |
| mines_x2 | 57 % | 32 % | 53 % | 43 % | 57 % | 46 % | 0 % |
| nsl | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| operator | 58 % | 49 % | **80 %** | 64 % | **79 %** | 68 % | 31 % |
| pip | 2 % | 1 % | 9 % | 9 % | 9 % | 10 % | 5 % |
| prep | 17 % | 15 % | 33 % | 32 % | 32 % | 35 % | 8 % |
| psd | 3 % | 3 % | 3 % | 2 % | 3 % | 3 % | 59 % |
| robot | 10 % | 9 % | 13 % | 14 % | 13 % | 14 % | 21 % |
| shop | 23 % | 23 % | 19 % | 21 % | 19 % | 20 % | 44 % |
| sieve | 8 % | 9 % | 8 % | 7 % | 8 % | 8 % | 59 % |
| tensile | 3 % | 3 % | 1 % | 2 % | 1 % | 1 % | 34 % |
| tensile_hot | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | - |
| utah_midi | 48 % | 50 % | 16 % | 15 % | 16 % | 15 % | 100 % |
| utah_mxlab | **76 %** | 70 % | **93 % (the partner's sessions 95 %)** | **91 %** | **93 %** | **91 %** | 0 % |
| valimet | 38 % | 38 % | 27 % | 35 % | 27 % | 27 % | 100 % |
| xrd | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | - |

### The conventional lab

| Role | heuristic / funnel, stocked | heuristic / funnel, lean | BOFN, stocked | BOFN, lean | pKGFN, stocked | pKGFN, lean | Al share (BOFN, stocked) |
|---|---|---|---|---|---|---|---|
| ames | 46 % | 32 % | 50 % | 41 % | 49 % | 46 % | 0 % |
| atomizer | **90 %** | **74 %** | **86 %** | 62 % | **85 %** | 62 % | 75 % |
| byu_icpms | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| byu_sem | 4 % | 3 % | 3 % | 2 % | 3 % | 2 % | 77 % |
| cubxl | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| density | 2 % | 1 % | 0 % | 0 % | 0 % | 0 % | 100 % |
| doser | 13 % | 12 % | 13 % | 10 % | 13 % | 10 % | 82 % |
| edm | 3 % | 2 % | 1 % | 1 % | 1 % | 1 % | 61 % |
| furnace | 2 % | 1 % | 1 % | 0 % | 1 % | 0 % | 84 % |
| hardness | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | 35 % |
| immersion | 2 % | 2 % | 2 % | 1 % | 2 % | 1 % | 0 % |
| lpbf_3dpt | 60 % | 35 % | 10 % | 6 % | 8 % | 8 % | 100 % |
| mines_x2 | **100 %** | **82 %** | **93 %** | **82 %** | **93 %** | **82 %** | 0 % |
| nsl | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| operator | 29 % | 23 % | 21 % | 16 % | 22 % | 16 % | 79 % |
| pip | 0 % | 0 % | 1 % | 0 % | 1 % | 0 % | 44 % |
| prep | 3 % | 2 % | 2 % | 1 % | 2 % | 1 % | 56 % |
| psd | 2 % | 1 % | 2 % | 1 % | 2 % | 1 % | 93 % |
| shop | 11 % | 9 % | 9 % | 7 % | 9 % | 7 % | 81 % |
| sieve | 5 % | 4 % | 5 % | 4 % | 5 % | 4 % | 93 % |
| tensile | 3 % | 2 % | 1 % | 0 % | 1 % | 0 % | 72 % |
| tensile_hot | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | - |
| utah_midi | **72 %** | 50 % | 26 % | 11 % | 23 % | 17 % | 100 % |
| utah_mxlab | **93 %** | **85 %** | **88 %** | **86 %** | **95 %** | **84 %** | 0 % |
| valimet | 34 % | 22 % | 25 % | 14 % | 27 % | 18 % | 100 % |
| xrd | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % | - |

## 7. Idle time by cause

Stretches of a week or more with no start at the pacing stations (the atomizer; the first fabrication step), days a seed, by cause (mean over seeds).

| Arm | Campaign | Station | stretches | idle days | by cause |
|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | Aluminium | atomizer | 9.1 | 129 | WIP limit (lots already waiting for the first fabrication step) 65; capacity (a busy station, person or crucible) 62; the policy waiting for results in flight 2 |
| automated, heuristic / funnel, stocked | Aluminium | first fabrication step | 12.9 | 192 | capacity (a busy station, person or crucible) 121; WIP limit (lots already waiting for the first fabrication step) 69; the policy waiting for results in flight 2; decision time (results waiting for a person) 0 |
| automated, heuristic / funnel, stocked | Copper | atomizer | 11.6 | 196 | capacity (a busy station, person or crucible) 92; sign-off (a person's sign-off on a costly action) 56; WIP limit (lots already waiting for the first fabrication step) 48 |
| automated, heuristic / funnel, stocked | Copper | first fabrication step | 12.7 | 306 | capacity (a busy station, person or crucible) 204; WIP limit (lots already waiting for the first fabrication step) 51; sign-off (a person's sign-off on a costly action) 50 |
| automated, heuristic / funnel, lean | Aluminium | atomizer | 6.2 | 102 | WIP limit (lots already waiting for the first fabrication step) 90; capacity (a busy station, person or crucible) 9; the policy waiting for results in flight 2; decision time (results waiting for a person) 1 |
| automated, heuristic / funnel, lean | Aluminium | first fabrication step | 7.9 | 165 | WIP limit (lots already waiting for the first fabrication step) 91; capacity (a busy station, person or crucible) 72; the policy waiting for results in flight 2; decision time (results waiting for a person) 1 |
| automated, heuristic / funnel, lean | Copper | atomizer | 8.0 | 187 | capacity (a busy station, person or crucible) 73; WIP limit (lots already waiting for the first fabrication step) 59; sign-off (a person's sign-off on a costly action) 55 |
| automated, heuristic / funnel, lean | Copper | first fabrication step | 7.8 | 269 | capacity (a busy station, person or crucible) 176; WIP limit (lots already waiting for the first fabrication step) 61; sign-off (a person's sign-off on a costly action) 32 |
| automated, BOFN, stocked | Aluminium | atomizer | 10.2 | 191 | WIP limit (lots already waiting for the first fabrication step) 110; capacity (a busy station, person or crucible) 78; the policy waiting for results in flight 3 |
| automated, BOFN, stocked | Aluminium | first fabrication step | 20.6 | 422 | capacity (a busy station, person or crucible) 284; WIP limit (lots already waiting for the first fabrication step) 135; the policy waiting for results in flight 3 |
| automated, BOFN, stocked | Copper | atomizer | 8.9 | 217 | capacity (a busy station, person or crucible) 154; sign-off (a person's sign-off on a costly action) 60; the policy waiting for results in flight 3 |
| automated, BOFN, stocked | Copper | first fabrication step | 8.3 | 244 | capacity (a busy station, person or crucible) 233; sign-off (a person's sign-off on a costly action) 9; the policy waiting for results in flight 2 |
| automated, BOFN, lean | Aluminium | atomizer | 10.2 | 178 | WIP limit (lots already waiting for the first fabrication step) 132; capacity (a busy station, person or crucible) 38; the policy waiting for results in flight 9 |
| automated, BOFN, lean | Aluminium | first fabrication step | 14.4 | 345 | capacity (a busy station, person or crucible) 173; WIP limit (lots already waiting for the first fabrication step) 163; the policy waiting for results in flight 9 |
| automated, BOFN, lean | Copper | atomizer | 7.6 | 279 | capacity (a busy station, person or crucible) 196; sign-off (a person's sign-off on a costly action) 74; the policy waiting for results in flight 5; WIP limit (lots already waiting for the first fabrication step) 4 |
| automated, BOFN, lean | Copper | first fabrication step | 7.4 | 248 | capacity (a busy station, person or crucible) 237; sign-off (a person's sign-off on a costly action) 8; the policy waiting for results in flight 3 |
| automated, pKGFN, stocked | Aluminium | atomizer | 10.4 | 187 | WIP limit (lots already waiting for the first fabrication step) 108; capacity (a busy station, person or crucible) 75; the policy waiting for results in flight 4 |
| automated, pKGFN, stocked | Aluminium | first fabrication step | 22.1 | 442 | capacity (a busy station, person or crucible) 299; WIP limit (lots already waiting for the first fabrication step) 139; the policy waiting for results in flight 4 |
| automated, pKGFN, stocked | Copper | atomizer | 8.8 | 215 | capacity (a busy station, person or crucible) 161; sign-off (a person's sign-off on a costly action) 50; the policy waiting for results in flight 4 |
| automated, pKGFN, stocked | Copper | first fabrication step | 8.2 | 244 | capacity (a busy station, person or crucible) 234; sign-off (a person's sign-off on a costly action) 9; the policy waiting for results in flight 2 |
| automated, pKGFN, lean | Aluminium | atomizer | 9.9 | 176 | WIP limit (lots already waiting for the first fabrication step) 133; capacity (a busy station, person or crucible) 34; the policy waiting for results in flight 9 |
| automated, pKGFN, lean | Aluminium | first fabrication step | 14.9 | 356 | WIP limit (lots already waiting for the first fabrication step) 175; capacity (a busy station, person or crucible) 172; the policy waiting for results in flight 9 |
| automated, pKGFN, lean | Copper | atomizer | 7.8 | 277 | capacity (a busy station, person or crucible) 200; sign-off (a person's sign-off on a costly action) 68; the policy waiting for results in flight 7; WIP limit (lots already waiting for the first fabrication step) 2 |
| automated, pKGFN, lean | Copper | first fabrication step | 7.6 | 248 | capacity (a busy station, person or crucible) 237; sign-off (a person's sign-off on a costly action) 8; the policy waiting for results in flight 4 |
| conventional, heuristic / funnel, stocked | Aluminium | atomizer | 6.2 | 119 | WIP limit (lots already waiting for the first fabrication step) 103; capacity (a busy station, person or crucible) 15; the policy waiting for results in flight 1 |
| conventional, heuristic / funnel, stocked | Aluminium | first fabrication step | 13.9 | 220 | capacity (a busy station, person or crucible) 113; WIP limit (lots already waiting for the first fabrication step) 106; the policy waiting for results in flight 1 |
| conventional, heuristic / funnel, stocked | Copper | atomizer | 7.4 | 141 | capacity (a busy station, person or crucible) 98; WIP limit (lots already waiting for the first fabrication step) 43 |
| conventional, heuristic / funnel, stocked | Copper | first fabrication step | 24.8 | 691 | capacity (a busy station, person or crucible) 645; WIP limit (lots already waiting for the first fabrication step) 45; decision time (results waiting for a person) 0 |
| conventional, heuristic / funnel, lean | Aluminium | atomizer | 13.8 | 241 | WIP limit (lots already waiting for the first fabrication step) 183; capacity (a busy station, person or crucible) 55; the policy waiting for results in flight 2; decision time (results waiting for a person) 1 |
| conventional, heuristic / funnel, lean | Aluminium | first fabrication step | 23.8 | 407 | WIP limit (lots already waiting for the first fabrication step) 213; capacity (a busy station, person or crucible) 191; the policy waiting for results in flight 2; decision time (results waiting for a person) 1 |
| conventional, heuristic / funnel, lean | Copper | atomizer | 8.8 | 275 | capacity (a busy station, person or crucible) 213; WIP limit (lots already waiting for the first fabrication step) 62 |
| conventional, heuristic / funnel, lean | Copper | first fabrication step | 21.8 | 701 | capacity (a busy station, person or crucible) 635; WIP limit (lots already waiting for the first fabrication step) 65; the policy waiting for results in flight 1 |
| conventional, BOFN, stocked | Aluminium | atomizer | 5.6 | 138 | WIP limit (lots already waiting for the first fabrication step) 123; capacity (a busy station, person or crucible) 12; the policy waiting for results in flight 3 |
| conventional, BOFN, stocked | Aluminium | first fabrication step | 19.7 | 621 | capacity (a busy station, person or crucible) 456; WIP limit (lots already waiting for the first fabrication step) 162; the policy waiting for results in flight 3; decision time (results waiting for a person) 1 |
| conventional, BOFN, stocked | Copper | atomizer | 12.3 | 390 | capacity (a busy station, person or crucible) 389; the policy waiting for results in flight 2 |
| conventional, BOFN, stocked | Copper | first fabrication step | 25.8 | 694 | capacity (a busy station, person or crucible) 692; the policy waiting for results in flight 2 |
| conventional, BOFN, lean | Aluminium | atomizer | 14.7 | 286 | WIP limit (lots already waiting for the first fabrication step) 265; capacity (a busy station, person or crucible) 17; the policy waiting for results in flight 4 |
| conventional, BOFN, lean | Aluminium | first fabrication step | 12.6 | 690 | WIP limit (lots already waiting for the first fabrication step) 385; capacity (a busy station, person or crucible) 300; the policy waiting for results in flight 5; decision time (results waiting for a person) 1 |
| conventional, BOFN, lean | Copper | atomizer | 10.2 | 471 | capacity (a busy station, person or crucible) 469; the policy waiting for results in flight 1 |
| conventional, BOFN, lean | Copper | first fabrication step | 24.5 | 700 | capacity (a busy station, person or crucible) 698; the policy waiting for results in flight 1 |
| conventional, pKGFN, stocked | Aluminium | atomizer | 4.9 | 120 | WIP limit (lots already waiting for the first fabrication step) 105; capacity (a busy station, person or crucible) 12; the policy waiting for results in flight 3 |
| conventional, pKGFN, stocked | Aluminium | first fabrication step | 19.1 | 625 | capacity (a busy station, person or crucible) 483; WIP limit (lots already waiting for the first fabrication step) 137; the policy waiting for results in flight 3; decision time (results waiting for a person) 1 |
| conventional, pKGFN, stocked | Copper | atomizer | 11.4 | 402 | capacity (a busy station, person or crucible) 400; the policy waiting for results in flight 2 |
| conventional, pKGFN, stocked | Copper | first fabrication step | 26.6 | 696 | capacity (a busy station, person or crucible) 694; the policy waiting for results in flight 2 |
| conventional, pKGFN, lean | Aluminium | atomizer | 14.4 | 284 | WIP limit (lots already waiting for the first fabrication step) 257; capacity (a busy station, person or crucible) 20; the policy waiting for results in flight 6; decision time (results waiting for a person) 1 |
| conventional, pKGFN, lean | Aluminium | first fabrication step | 15.7 | 678 | WIP limit (lots already waiting for the first fabrication step) 375; capacity (a busy station, person or crucible) 295; the policy waiting for results in flight 6; decision time (results waiting for a person) 2 |
| conventional, pKGFN, lean | Copper | atomizer | 10.6 | 475 | capacity (a busy station, person or crucible) 473; the policy waiting for results in flight 1 |
| conventional, pKGFN, lean | Copper | first fabrication step | 23.9 | 698 | capacity (a busy station, person or crucible) 696; the policy waiting for results in flight 1 |

## 8. Decisions

Who decides each campaign (round 5's nominal windows: people batch decisions into reviews and meetings; the automated lab decides by itself hourly except where a person signs off), and the decisions held, medians over seeds.

| Arm | Campaign | decided by | held for a review: n, median days, max | held for a meeting: n, median days, max |
|---|---|---|---|---|
| automated, heuristic / funnel, stocked | Aluminium | human | none | 954, 3.2 d, 7.0 d |
| automated, heuristic / funnel, stocked | Copper | auto | none | none |
| automated, heuristic / funnel, lean | Aluminium | human | none | 940, 3.4 d, 7.0 d |
| automated, heuristic / funnel, lean | Copper | auto | none | none |
| automated, BOFN, stocked | Aluminium | auto | none | none |
| automated, BOFN, stocked | Copper | auto | none | none |
| automated, BOFN, lean | Aluminium | auto | none | none |
| automated, BOFN, lean | Copper | auto | none | none |
| automated, pKGFN, stocked | Aluminium | auto | none | none |
| automated, pKGFN, stocked | Copper | auto | none | none |
| automated, pKGFN, lean | Aluminium | auto | none | none |
| automated, pKGFN, lean | Copper | auto | none | none |
| conventional, heuristic / funnel, stocked | Aluminium | human | 392, 0.8 d, 4.7 d | 168, 3.1 d, 7.0 d |
| conventional, heuristic / funnel, stocked | Copper | human | 370, 0.5 d, 4.7 d | 21, 3.9 d, 7.0 d |
| conventional, heuristic / funnel, lean | Aluminium | human | 285, 0.9 d, 4.7 d | 114, 3.1 d, 7.0 d |
| conventional, heuristic / funnel, lean | Copper | human | 354, 0.5 d, 4.7 d | 18, 3.9 d, 7.0 d |
| conventional, BOFN, stocked | Aluminium | human | 292, 0.9 d, 4.7 d | 17, 2.1 d, 6.9 d |
| conventional, BOFN, stocked | Copper | human | 106, 2.0 d, 4.7 d | 28, 3.9 d, 7.0 d |
| conventional, BOFN, lean | Aluminium | human | 199, 1.1 d, 4.7 d | 7, 2.1 d, 6.9 d |
| conventional, BOFN, lean | Copper | human | 93, 2.0 d, 4.7 d | 25, 3.9 d, 7.0 d |
| conventional, pKGFN, stocked | Aluminium | human | 300, 0.9 d, 4.7 d | 20, 2.1 d, 7.0 d |
| conventional, pKGFN, stocked | Copper | human | 109, 2.0 d, 4.7 d | 30, 3.9 d, 7.0 d |
| conventional, pKGFN, lean | Aluminium | human | 206, 1.1 d, 4.7 d | 11, 2.9 d, 6.9 d |
| conventional, pKGFN, lean | Copper | human | 88, 2.0 d, 4.7 d | 26, 3.9 d, 7.0 d |

## 9. Crucibles

The pre-coated crucible pools (medians over seeds): pool size, the day the pool arrives, the day the derived cycle can start (the automated lab: its cell integrated and the pool in), melts, and runs that waited for a crucible.

| Arm | Campaign | pool | pool arrives (day) | derived cycle from (day) | melts | runs waited | longest wait (h, any seed) |
|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | Aluminium | 8 | 43 | 201 | 2413 | 4 | 2125 |
| automated, heuristic / funnel, stocked | Copper | 6 | 35 | 201 | 1576 | 0 | 1843 |
| automated, heuristic / funnel, lean | Aluminium | 8 | 43 | 201 | 2426 | 2 | 691 |
| automated, heuristic / funnel, lean | Copper | 6 | 35 | 201 | 1120 | 0 | 0 |
| automated, BOFN, stocked | Aluminium | 8 | 43 | 201 | 1726 | 1 | 2016 |
| automated, BOFN, stocked | Copper | 6 | 35 | 201 | 1876 | 0 | 163 |
| automated, BOFN, lean | Aluminium | 8 | 43 | 201 | 1628 | 6 | 835 |
| automated, BOFN, lean | Copper | 6 | 35 | 201 | 1658 | 0 | 0 |
| automated, pKGFN, stocked | Aluminium | 8 | 43 | 201 | 1814 | 1 | 2016 |
| automated, pKGFN, stocked | Copper | 6 | 35 | 201 | 1810 | 0 | 163 |
| automated, pKGFN, lean | Aluminium | 8 | 43 | 201 | 1814 | 6 | 835 |
| automated, pKGFN, lean | Copper | 6 | 35 | 201 | 1552 | 0 | 0 |
| conventional, heuristic / funnel, stocked | Aluminium | 3 | 43 | - | 430 | 2 | 1368 |
| conventional, heuristic / funnel, stocked | Copper | 3 | 35 | - | 140 | 0 | 2520 |
| conventional, heuristic / funnel, lean | Aluminium | 3 | 43 | - | 334 | 4 | 1171 |
| conventional, heuristic / funnel, lean | Copper | 3 | 35 | - | 124 | 0 | 0 |
| conventional, BOFN, stocked | Aluminium | 3 | 43 | - | 454 | 1 | 1963 |
| conventional, BOFN, stocked | Copper | 3 | 35 | - | 86 | 0 | 0 |
| conventional, BOFN, lean | Aluminium | 3 | 43 | - | 326 | 4 | 835 |
| conventional, BOFN, lean | Copper | 3 | 35 | - | 72 | 0 | 0 |
| conventional, pKGFN, stocked | Aluminium | 3 | 43 | - | 462 | 1 | 1963 |
| conventional, pKGFN, stocked | Copper | 3 | 35 | - | 81 | 0 | 0 |
| conventional, pKGFN, lean | Aluminium | 3 | 43 | - | 324 | 4 | 835 |
| conventional, pKGFN, lean | Copper | 3 | 35 | - | 70 | 0 | 0 |

## 10. HPC

The candidate stream runs at full capacity for both years, outside the money and the acquisition's cost (means over seeds).

| Arm | scale | cores | utilization | Al evaluated | Al seen | Cu evaluated | Cu seen | Al / Cu own simulations |
|---|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.81M | 0 / 256 |
| automated, heuristic / funnel, lean | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.81M | 0 / 256 |
| automated, BOFN, stocked | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 51 / 51 |
| automated, BOFN, lean | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 51 / 51 |
| automated, pKGFN, stocked | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 51 / 51 |
| automated, pKGFN, lean | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 51 / 51 |
| conventional, heuristic / funnel, stocked | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 0 / 256 |
| conventional, heuristic / funnel, lean | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 0 / 256 |
| conventional, BOFN, stocked | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 3 / 3 |
| conventional, BOFN, lean | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 3 / 3 |
| conventional, pKGFN, stocked | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 3 / 3 |
| conventional, pKGFN, lean | 64x | 256 | 100 % | 89.7M | 2.99M | 89.7M | 2.82M | 3 / 3 |

## 11. The atomizer's busiest week against the limit of 8

Atomizer runs started each week (the event logs). People run the conventional lab's atomizer always and the automated lab's until its cell is integrated, at most 8 runs a week (`round5.ATOM_MANUAL`); after that the automated cell runs 24/7.

| Arm | busiest week, people (max over seeds) | weeks at 8 (median a seed) | weeks over 8 (all seeds) | busiest week overall (max) | runs in two years (median) |
|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | 8 | 4 | 0 | 76 | 4031 |
| automated, heuristic / funnel, lean | 8 | 4 | 0 | 76 | 3556 |
| automated, BOFN, stocked | 8 | 4 | 0 | 76 | 3609 |
| automated, BOFN, lean | 8 | 1 | 0 | 76 | 3198 |
| automated, pKGFN, stocked | 8 | 4 | 0 | 76 | 3562 |
| automated, pKGFN, lean | 8 | 1 | 0 | 76 | 3274 |
| conventional, heuristic / funnel, stocked | 8 | 16 | 0 | 8 | 571 |
| conventional, heuristic / funnel, lean | 8 | 16 | 0 | 8 | 460 |
| conventional, BOFN, stocked | 8 | 16 | 0 | 8 | 532 |
| conventional, BOFN, lean | 8 | 8 | 0 | 8 | 402 |
| conventional, pKGFN, stocked | 8 | 16 | 0 | 8 | 552 |
| conventional, pKGFN, lean | 8 | 8 | 0 | 8 | 393 |

## 12. Stock and the purchasing look-back

As run (medians over seeds): charges, the share that waited for stock, the days they waited in all, and the money on stock. The look-back (twin/like6.py ``lookback``) is what should have been bought, from what the seeds actually used: an order every 8 weeks, placed a 90 % lead time ahead (never before day 0; the engine's own lead, with the ordering office's delay and a failed channel, though not a commodity shock), for the use until the next order arrives, net of what is on hand. **For every seed** covers the heaviest seed's use, so it avoids every stockout that can be avoided; **90 %** covers nine seeds in ten. Item-weeks short add up, over the items that ran short in any seed, the weeks a seed was short (mean over seeds); the **unavoidable** ones fall before an order placed on day 0 can arrive, and only stock bought before the money arrives, or a faster channel, avoids them.

| Arm | Campaign | charges | waited | days waited | stock bought | for every seed: stock (day-0 prices), left over, item-weeks short (all unavoidable) | 90 %: stock, item-weeks short |
|---|---|---|---|---|---|---|---|
| automated, heuristic / funnel, stocked | Aluminium | 2316 | 39 % | 10969 | $578k | $541k, $102k, 56 (56) | $505k, 124 |
| automated, heuristic / funnel, stocked | Copper | 1446 | 20 % | 3772 | $1.45M | $1.27M, $194k, 86 (86) | $1.15M, 147 |
| automated, heuristic / funnel, lean | Aluminium | 2399 | 100 % | 95109 | $471k | $576k, $111k, 60 (60) | $540k, 148 |
| automated, heuristic / funnel, lean | Copper | 1104 | 68 % | 46487 | $942k | $1.04M, $137k, 86 (86) | $1.00M, 152 |
| automated, BOFN, stocked | Aluminium | 1217 | 46 % | 6448 | $409k | $489k, $209k, 93 (93) | $379k, 178 |
| automated, BOFN, stocked | Copper | 4671 | 67 % | 32028 | $3.46M | $3.23M, $1.18M, 100 (100) | $2.94M, 187 |
| automated, BOFN, lean | Aluminium | 1178 | 100 % | 58219 | $272k | $397k, $124k, 94 (94) | $356k, 178 |
| automated, BOFN, lean | Copper | 3784 | 100 % | 136274 | $1.72M | $2.21M, $489k, 101 (101) | $2.12M, 196 |
| automated, pKGFN, stocked | Aluminium | 1324 | 45 % | 7860 | $432k | $419k, $127k, 93 (93) | $366k, 172 |
| automated, pKGFN, stocked | Copper | 4784 | 67 % | 34990 | $3.54M | $3.28M, $1.12M, 100 (100) | $2.83M, 184 |
| automated, pKGFN, lean | Aluminium | 1254 | 100 % | 60654 | $298k | $442k, $148k, 94 (94) | $397k, 175 |
| automated, pKGFN, lean | Copper | 3702 | 100 % | 128707 | $1.64M | $2.17M, $527k, 101 (101) | $2.04M, 189 |
| conventional, heuristic / funnel, stocked | Aluminium | 396 | 22 % | 1707 | $74k | $68k, $12k, 58 (58) | $62k, 87 |
| conventional, heuristic / funnel, stocked | Copper | 74 | 32 % | 537 | $120k | $100k, $7.3k, 86 (86) | $98k, 123 |
| conventional, heuristic / funnel, lean | Aluminium | 310 | 99 % | 11558 | $46k | $53k, $10k, 59 (59) | $50k, 110 |
| conventional, heuristic / funnel, lean | Copper | 73 | 77 % | 4561 | $99k | $113k, $17k, 86 (86) | $105k, 139 |
| conventional, BOFN, stocked | Aluminium | 260 | 29 % | 2009 | $84k | $82k, $23k, 93 (93) | $67k, 146 |
| conventional, BOFN, stocked | Copper | 44 | 54 % | 700 | $83k | $85k, $25k, 101 (101) | $76k, 170 |
| conventional, BOFN, lean | Aluminium | 196 | 99 % | 10689 | $52k | $68k, $18k, 93 (93) | $64k, 140 |
| conventional, BOFN, lean | Copper | 49 | 97 % | 2430 | $58k | $81k, $24k, 100 (100) | $70k, 190 |
| conventional, pKGFN, stocked | Aluminium | 266 | 24 % | 1748 | $86k | $81k, $20k, 93 (93) | $71k, 140 |
| conventional, pKGFN, stocked | Copper | 46 | 61 % | 787 | $82k | $80k, $21k, 101 (101) | $74k, 177 |
| conventional, pKGFN, lean | Aluminium | 198 | 99 % | 10638 | $51k | $74k, $23k, 93 (93) | $67k, 144 |
| conventional, pKGFN, lean | Copper | 47 | 98 % | 2376 | $59k | $72k, $16k, 100 (100) | $65k, 186 |

### What should have been bought, and when (the stocked arms, BOFN; the schedule for every seed)

**automated, BOFN, stocked, Aluminium.**

| Item | seeds short | 90 % lead (d) | on hand day 0 | first use beyond it (day, median) | first orders (day: qty) | total | at day-0 prices | weeks short, all unavoidable |
|---|---|---|---|---|---|---|---|---|
| Al rod for machined charge cups and plugs (kg) | 16 | 23 | 10 | 133 | 28: 3.51, 84: 4.8, 140: 49, 196: 60.8 ... | 526 | $21k | 0.0 (0.0) |
| Er metal (lab lots) (kg) | 16 | 74 | 0.025 | 231 | 91: 0.0671, 147: 0.0453, 203: 0.076, 259: 0.0615 ... | 0.5499 | $18k | 0.0 (0.0) |
| Mn powder (kg) | 16 | 83 | 0.1 | 24 | 0: 0.399, 28: 0.117, 84: 0.912, 140: 1.64 ... | 11.64 | $4.1k | 8.5 (8.5) |
| Sc metal (lab lots) (kg) | 16 | 74 | 0.005 | 0 | 0: 0.0579, 35: 0.0096, 91: 0.0447, 147: 0.005 ... | 0.1222 | $29k | 10.4 (10.4) |
| Zr powder (water-wet) or Al-10Zr master alloy (kg) | 16 | 101 | 0 | 0 | 0: 0.211, 63: 0.125, 119: 0.422, 175: 0.349 ... | 3.361 | $3.0k | 15.0 (15.0) |
| Argon cylinder (UHP) (cylinder) | 16 | 23 | 3 | 49 | 0: 1, 28: 2.06, 84: 2.23, 140: 50.3 ... | 549 | $49k | 0.0 (0.0) |
| LPBF build plate (55 mm kit) (each) | 16 | 40 | 0 | 52 | 0: 1, 14: 5, 70: 8, 126: 18 ... | 332 | $27k | 2.1 (2.1) |
| Atomizer plate (Mo for Al, W-coated C/C for Cu) (each) | 16 | 129 | 4 | 14 | 0: 22.8, 35: 65.6, 91: 94.8, 147: 44.8 ... | 730 | $256k | 16.4 (16.4) |
| Graphite crucible for the rePOWDER, BN-coated before use (each) | 16 | 57 | 2 | 14 | 0: 6.17, 49: 3, 105: 27.3, 161: 39.5 ... | 303.8 | $61k | 6.1 (6.1) |
| Al-5Li master alloy (kg) | 16 | 75 | 0 | 0 | 0: 1, 35: 1, 91: 1, 147: 11.4 ... | 61.08 | $12k | 10.4 (10.4) |
| Ce metal (ingot pieces) (kg) | 15 | 62 | 0 | 0 | 0: 0.168, 49: 0.05, 105: 0.241, 161: 1.22 ... | 5.324 | $8.0k | 8.2 (8.2) |
| Fe powder (kg) | 15 | 47 | 0 | 0 | 0: 0.25, 287: 0.25, 511: 0.25 | 0.75 | $225 | 6.5 (6.5) |
| Ni powder (kg) | 12 | 47 | 0 | 0 | 0: 0.1, 175: 0.1, 231: 0.1, 567: 0.1 | 0.4 | $220 | 6.2 (6.2) |
| Cu powder (kg) | 12 | 27 | 0 | 0 | 0: 0.45, 308: 0.45, 532: 0.45, 588: 0.45 ... | 2.25 | $450 | 3.1 (3.1) |

**automated, BOFN, stocked, Copper.**

| Item | seeds short | 90 % lead (d) | on hand day 0 | first use beyond it (day, median) | first orders (day: qty) | total | at day-0 prices | weeks short, all unavoidable |
|---|---|---|---|---|---|---|---|---|
| Ni powder (kg) | 16 | 47 | 0 | 0 | 0: 0.51, 119: 6.7, 175: 8.04, 287: 10 ... | 77.94 | $43k | 4.9 (4.9) |
| Al granules 99.7 % (Cu charges) (kg) | 16 | 24 | 0 | 0 | 0: 1.37, 28: 0.45, 84: 0.504, 140: 23.4 ... | 399.7 | $17k | 4.0 (4.0) |
| Argon cylinder (UHP) (cylinder) | 16 | 23 | 2 | 74 | 0: 1, 28: 1, 84: 1, 140: 1.98 ... | 705.8 | $64k | 0.0 (0.0) |
| hBN nozzle and sealing rod (each) | 16 | 114 | 2 | 0 | 0: 25, 49: 12, 105: 633, 161: 259 ... | 3952 | $474k | 17.0 (17.0) |
| Atomizer plate (Mo for Al, W-coated C/C for Cu) (each) | 16 | 129 | 2 | 0 | 0: 25, 35: 12, 91: 633, 147: 259 ... | 3952 | $1.38M | 19.0 (19.0) |
| Graphite crucible for the rePOWDER, BN-coated before use (each) | 16 | 57 | 1 | 0 | 0: 2.5, 49: 1, 105: 2, 161: 106 ... | 658 | $132k | 9.0 (9.0) |
| OFE copper bar C10100 for charge cups (kg) | 16 | 23 | 2 | 0 | 0: 13.7, 28: 6.86, 84: 6.83, 140: 12.6 ... | 4297 | $387k | 4.0 (4.0) |
| Cu powder (kg) | 16 | 27 | 0 | 0 | 0: 11.4, 140: 397, 196: 217, 308: 1.39 ... | 1523 | $305k | 4.0 (4.0) |
| Cast NAB / wrought C71500 plate (repair substrates) (each) | 16 | 23 | 0 | 0 | 0: 11, 140: 365, 196: 206, 308: 113 ... | 1868 | $280k | 4.0 (4.0) |
| Fe powder (kg) | 16 | 47 | 0 | 0 | 0: 0.456, 7: 0.25, 63: 0.25, 119: 2.64 ... | 100.6 | $30k | 7.0 (7.0) |
| Mn powder (kg) | 16 | 83 | 0 | 0 | 0: 0.134, 28: 0.201, 84: 4.74, 140: 3.82 ... | 71.16 | $25k | 12.0 (12.0) |
| Ni rod or pellets (kg) | 16 | 32 | 0 | 0 | 0: 1.66, 21: 0.27, 77: 0.251, 133: 0.981 ... | 202.9 | $89k | 5.0 (5.0) |
| Ti powder (Cu charges) (kg) | 16 | 90 | 0 | 0 | 0: 0.1, 77: 0.525, 133: 0.63, 189: 0.802 ... | 8.877 | $5.8k | 9.8 (9.8) |
| Boron nitride spray (13 oz) (can) | 13 | 25 | 1 | 301 | 196: 1.24, 252: 1, 308: 1.72, 364: 1.06 ... | 12.18 | $646 | 0.0 (0.0) |

**conventional, BOFN, stocked, Aluminium.**

| Item | seeds short | 90 % lead (d) | on hand day 0 | first use beyond it (day, median) | first orders (day: qty) | total | at day-0 prices | weeks short, all unavoidable |
|---|---|---|---|---|---|---|---|---|
| Sc metal (lab lots) (kg) | 16 | 74 | 0.005 | 7 | 0: 0.0416, 35: 0.005, 91: 0.0219, 147: 0.0186 ... | 0.1056 | $25k | 9.9 (9.9) |
| Zr powder (water-wet) or Al-10Zr master alloy (kg) | 16 | 101 | 0 | 0 | 0: 0.1, 7: 0.1, 119: 0.1, 231: 0.1 ... | 0.6 | $540 | 15.0 (15.0) |
| Atomizer plate (Mo for Al, W-coated C/C for Cu) (each) | 16 | 129 | 4 | 14 | 0: 15.2, 35: 8.8, 91: 10.4, 147: 6.4 ... | 96 | $34k | 16.7 (16.7) |
| Al rod for machined charge cups and plugs (kg) | 15 | 23 | 10 | 147 | 28: 2, 84: 2, 140: 5.26, 196: 6.76 ... | 61.57 | $2.5k | 0.0 (0.0) |
| Ce metal (ingot pieces) (kg) | 15 | 62 | 0 | 0 | 0: 0.185, 49: 0.05, 161: 0.0616, 273: 0.125 ... | 0.9032 | $1.4k | 8.4 (8.4) |
| Fe powder (kg) | 15 | 47 | 0 | 0 | 0: 0.25 | 0.25 | $75 | 6.6 (6.6) |
| Argon cylinder (UHP) (cylinder) | 15 | 23 | 3 | 49 | 0: 1, 28: 1.07, 84: 1, 140: 2.59 ... | 27.93 | $2.5k | 0.0 (0.0) |
| Al-5Li master alloy (kg) | 15 | 75 | 0 | 0 | 0: 1, 35: 1, 147: 1, 259: 1 ... | 9.522 | $1.9k | 9.9 (9.9) |
| Mn powder (kg) | 14 | 83 | 0.1 | 18 | 0: 0.373, 28: 0.1, 84: 0.1, 140: 0.201 ... | 2.175 | $761 | 8.9 (8.9) |
| Graphite crucible for the rePOWDER, BN-coated before use (each) | 14 | 57 | 2 | 21 | 0: 4.83, 49: 1.17, 105: 3.67, 161: 4.33 ... | 39.67 | $7.9k | 5.8 (5.8) |
| Ni powder (kg) | 13 | 47 | 0 | 0 | 0: 0.1 | 0.1 | $55 | 6.6 (6.6) |
| Cu powder (kg) | 10 | 27 | 0 | 0 | 0: 0.45 | 0.45 | $90 | 3.4 (3.4) |
| LPBF build plate (55 mm kit) (each) | 9 | 40 | 0 | 66 | 0: 1, 14: 3, 70: 5, 126: 7 ... | 49 | $3.9k | 1.9 (1.9) |
| Er metal (lab lots) (kg) | 2 | 74 | 0.025 | 556 | 203: 0.025, 595: 0.025 | 0.05 | $1.6k | 0.0 (0.0) |

**conventional, BOFN, stocked, Copper.**

| Item | seeds short | 90 % lead (d) | on hand day 0 | first use beyond it (day, median) | first orders (day: qty) | total | at day-0 prices | weeks short, all unavoidable |
|---|---|---|---|---|---|---|---|---|
| Ni powder (kg) | 16 | 47 | 0 | 0 | 0: 0.186, 343: 0.1, 567: 0.1 | 0.3862 | $212 | 5.4 (5.4) |
| Al granules 99.7 % (Cu charges) (kg) | 16 | 24 | 0 | 0 | 0: 1.13, 28: 0.571, 84: 1.13, 140: 0.886 ... | 11.08 | $477 | 4.0 (4.0) |
| Argon cylinder (UHP) (cylinder) | 16 | 23 | 2 | 80 | 0: 1, 28: 1, 84: 1.91, 140: 1.07 ... | 18.95 | $1.7k | 0.0 (0.0) |
| hBN nozzle and sealing rod (each) | 16 | 114 | 2 | 0 | 0: 31, 49: 6, 105: 12, 161: 6 ... | 115 | $14k | 17.0 (17.0) |
| Atomizer plate (Mo for Al, W-coated C/C for Cu) (each) | 16 | 129 | 2 | 0 | 0: 31, 35: 6, 91: 12, 147: 6 ... | 115 | $40k | 19.0 (19.0) |
| Graphite crucible for the rePOWDER, BN-coated before use (each) | 16 | 57 | 1 | 0 | 0: 2.5, 49: 2, 105: 1, 161: 2 ... | 18.5 | $3.7k | 9.0 (9.0) |
| OFE copper bar C10100 for charge cups (kg) | 16 | 23 | 2 | 0 | 0: 13.7, 28: 6.84, 84: 13.6, 140: 5.36 ... | 127.7 | $11k | 4.0 (4.0) |
| Cu powder (kg) | 16 | 27 | 0 | 0 | 0: 4.12, 476: 3.68, 532: 13.9 | 21.68 | $4.3k | 4.0 (4.0) |
| Cast NAB / wrought C71500 plate (repair substrates) (each) | 16 | 23 | 0 | 0 | 0: 4, 84: 1, 140: 1, 196: 1 ... | 27.5 | $4.1k | 4.0 (4.0) |
| Fe powder (kg) | 16 | 47 | 0 | 0 | 0: 0.355, 7: 0.25, 63: 0.25, 119: 0.25 ... | 3.909 | $1.2k | 7.0 (7.0) |
| Mn powder (kg) | 16 | 83 | 0 | 0 | 0: 0.152, 28: 0.183, 140: 0.1, 196: 0.1 ... | 1.023 | $358 | 12.0 (12.0) |
| Ni rod or pellets (kg) | 16 | 32 | 0 | 0 | 0: 1.7, 21: 0.25, 77: 0.375, 133: 0.592 ... | 7.393 | $3.3k | 5.0 (5.0) |
| Ti powder (Cu charges) (kg) | 15 | 90 | 0 | 0 | 0: 0.1, 133: 0.1, 301: 0.1, 525: 0.1 | 0.4 | $260 | 10.6 (10.6) |

## 13. Used equipment

From the market survey (`out/twin6/market/summary.csv`, issue 424): what the automated lab bought used, over its arms' seeds. The rule decides before the campaigns start, so arms with the same seeds buy the same.

| Arms | Item | seeds | faulty | paid | saved | days saved, median (min) | later than new | expected days saved |
|---|---|---|---|---|---|---|---|---|
| all six | FANUC ROBOCUT wire EDM | 16 | 5 | $47k | $183k | 41 (-14) | 2 | 32.0 |
| all six | Instron 68FM-100 floor frame with grips and extensometer | 16 | 2 | $21k | $154k | 21 (-10) | 3 | 21.5 |

The survey's verdict on every station the automated lab buys:

| Station | used market | used allowed | lead (weeks) | expected days saved | bought used |
|---|---|---|---|---|---|
| cameras | n/a (new only) | False | 2.0 | 0.0 | False |
| carvera | none | False | 2.0 | -3.5 | False |
| chamber | thin | False | 2.5 | 28.5 | False |
| couplings | yes | True | 2.0 | 0.0 | False |
| doser | yes (balance, pump) | True | 14.0 | -12.7 | False |
| ebsd | thin | False | 5.0 | 21.5 | False |
| edm | yes | True | 3.0 | 32.0 | True |
| eds | thin | False | 2.5 | -10.5 | False |
| floor_unit | yes (mir, arm, vacuum) | True | 12.0 | -21.8 | False |
| furnaces | yes | True | 2.0 | -3.5 | False |
| glovebox | yes | True | 2.5 | -3.0 | False |
| hardness | yes | True | 2.0 | -3.5 | False |
| hoods | yes (hood) | True | 2.5 | -7.0 | False |
| icpms | yes (instrument) | True | 12.0 | -24.5 | False |
| instron | yes | True | 3.0 | 21.5 | True |
| machining | yes (lathe, bar_feeder, robot_arm) | True | 20.0 | -39.2 | False |
| mastersizer | yes | True | 2.5 | -10.5 | False |
| midi | none | False | 2.0 | 4.0 | False |
| mxlab | none | False | 2.0 | 60.0 | False |
| nanoindenter | thin | False | 2.5 | 21.5 | False |
| pip | none | False | 2.0 | 0.5 | False |
| polish | yes (polisher, press, saw) | True | 2.0 | -3.5 | False |
| sem | yes | True | 3.5 | -10.5 | False |
| shuttle | thin | False | 9.0 | -3.2 | False |
| sieve_cell | yes (shaker) | True | 10.0 | -8.9 | False |
| units | yes (mir, arm) | True | 12.0 | -16.2 | False |
| ups | n/a (new only) | False | 2.0 | 0.0 | False |
| vhx | yes (microscope) | True | 4.0 | -3.5 | False |
| xrd | yes | True | 2.5 | -10.5 | False |
| xrf | yes | True | 2.5 | -6.5 | False |
| zwick | yes | True | 3.0 | -3.5 | False |

## 14. The replay seed

The replay seed: the one seed near the median for both labs and both campaigns together. For each lab (the replayed arm, and the conventional lab's arm with the same policy and stock rule), each campaign and targets T1 and T2, a seed's distance is how far its day to the target (730 if never) is from that arm's median, in interquartile ranges over seeds (at least 7 days). The seed whose largest distance of the eight is smallest is picked; ties go to the lower seed. Round 5 used the automated arm alone. A replay never changes seed: both labs and both campaigns are replayed on this one.

For the replayed arm (`r6_vertical_parallel_bofn3_reorder` beside `r6_conventional_external_bofn3_reorder`), the pick is **seed 6** (largest distance 0.27 interquartile ranges). Every seed's eight distances (automated / conventional, aluminium / copper, T1 / T2), smallest largest-distance first:

| Seed | largest | A Al T1 | A Al T2 | A Cu T1 | A Cu T2 | C Al T1 | C Al T2 | C Cu T1 | C Cu T2 |
|---|---|---|---|---|---|---|---|---|---|
| 6 | 0.27 | 0.05 | 0.04 | 0.00 | 0.00 | 0.08 | 0.12 | 0.24 | 0.27 |
| 9 | 0.44 | 0.34 | 0.26 | 0.00 | 0.01 | 0.44 | 0.02 | 0.43 | 0.36 |
| 1 | 0.71 | 0.37 | 0.23 | 0.07 | 0.15 | 0.19 | 0.29 | 0.44 | 0.71 |
| 15 | 1.02 | 0.61 | 0.18 | 0.23 | 0.13 | 0.01 | 1.02 | 0.35 | 0.02 |
| 13 | 1.09 | 0.48 | 0.36 | 0.66 | 0.71 | 1.09 | 0.42 | 0.44 | 0.36 |
| 11 | 1.16 | 0.45 | 0.68 | 1.06 | 1.16 | 0.19 | 0.29 | 0.06 | 0.71 |
| 12 | 1.17 | 0.33 | 0.25 | 0.47 | 0.50 | 1.17 | 0.73 | 0.17 | 0.07 |
| 5 | 1.23 | 0.76 | 0.40 | 0.46 | 0.49 | 0.51 | 0.44 | 1.23 | 0.71 |
| 10 | 1.39 | 1.24 | 0.95 | 1.19 | 0.39 | 0.07 | 0.18 | 1.39 | 0.71 |
| 0 | 1.66 | 0.05 | 0.04 | 1.55 | 1.66 | 0.01 | 0.02 | 0.54 | 0.41 |
| 3 | 1.78 | 1.00 | 0.38 | 0.31 | 0.24 | 0.56 | 0.04 | 1.78 | 0.71 |
| 8 | 1.78 | 0.53 | 0.65 | 0.37 | 0.39 | 0.26 | 0.32 | 1.78 | 0.71 |
| 7 | 1.87 | 0.83 | 0.64 | 0.00 | 0.00 | 1.87 | 0.78 | 0.28 | 0.02 |
| 4 | 1.90 | 0.35 | 1.14 | 1.38 | 1.90 | 1.49 | 0.75 | 0.21 | 0.26 |
| 14 | 2.02 | 0.35 | 0.63 | 0.54 | 0.58 | 2.02 | 0.69 | 0.06 | 0.58 |
| 2 | 2.57 | 0.89 | 0.68 | 2.09 | 2.31 | 2.57 | 1.80 | 0.50 | 0.40 |

Each arm's own pick by the same rule (both labs, both campaigns):

| Arm | seed | largest distance |
|---|---|---|
| automated, heuristic / funnel, stocked | 13 | 0.74 |
| automated, heuristic / funnel, lean | 9 | 0.62 |
| automated, BOFN, stocked | 6 | 0.27 |
| automated, BOFN, lean | 2 | 0.86 |
| automated, pKGFN, stocked | 6 | 0.47 |
| automated, pKGFN, lean | 2 | 0.61 |

