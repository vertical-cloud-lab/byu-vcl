# Aluminum's cold-melt trap with the lab learning from cold melts (`cold`)

Made by `python out/twin6/checks/r6e/al_cold.py table` from `al_cold.jsonl` (`al_cold.py run`): the heuristic and funnel, the automated lab, 400 days, each seed with `cold` on (round 6e) and off (round 6d's lab with round 6e's sizing of the consumables). A cold melt is a failed run whose true superheat was below zero (as in `checks/r6d/al_fails.md`). A freeze read is a failed run the lab read as caused by its inputs and then as a cold melt (`round6c.COLD`); after one, the lab melts that alloy and alloys like it at least 75 K hotter than the melt that froze, and pours the lot's next cup hotter. A print needs 30 g of a lot. Everything is simulated.

| Seed | `cold` | Atomizer runs | Failed (cold melts) | Failed share | Freezes read | Melts raised | Hottest melt, degC | Lots | Lots never at 30 g | Prints | New alloys tested | Best (normalized) | Round 6d, same seed: failed share, prints |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | on | 1020 | 64 (6) | 6% | 12 | 1002 | 1,108 | 480 | 10 | 469 | 288 | 0.745 |  |
| 0 | off | 971 | 173 (20) | 18% | 0 | 0 | 811 | 465 | 98 | 367 | 203 | 0.653 | 18%, 367 |
| 1 | on | 1235 | 77 (4) | 6% | 12 | 1207 | 1,108 | 599 | 22 | 577 | 346 | 0.769 |  |
| 1 | off | 1172 | 653 (649) | 56% | 0 | 0 | 813 | 675 | 484 | 191 | 119 | 0.673 | 56%, 191 |
| 2 | on | 1157 | 71 (7) | 6% | 10 | 1069 | 1,033 | 558 | 19 | 539 | 329 | 0.667 |  |
| 2 | off | 953 | 550 (545) | 58% | 0 | 0 | 810 | 556 | 418 | 138 | 88 | 0.000 | 58%, 138 |
| 3 | on | 794 | 57 (4) | 7% | 7 | 248 | 1,033 | 379 | 13 | 363 | 219 | 0.657 |  |
| 3 | off | 938 | 98 (23) | 10% | 0 | 0 | 808 | 458 | 47 | 410 | 229 | 0.737 | 10%, 410 |

More than 40% of aluminum's runs failed in 0 of 4 seeds with `cold` on (seeds none) and in 2 of 4 with it off (seeds 1, 2).

The first freezes each run read (day, design, the melt that froze, degC):

* seed 0: day 50 2984 808, day 51 2984 883, day 51 3231 808, day 56 3231 883, day 58 3233 809, day 59 3231 958, day 99 5899 758, day 176 10964 884 (12 in all)
* seed 1: day 37 2285 808, day 37 2287 808, day 50 2287 883, day 51 3170 958, day 191 12435 806, day 196 12435 882, day 250 16778 1,033, day 258 17368 956 (12 in all)
* seed 2: day 22 1349 808, day 29 1452 808, day 37 2305 883, day 52 2802 958, day 59 3640 883, day 63 3640 958, day 140 8197 752, day 170 10472 748 (10 in all)
* seed 3: day 37 2082 808, day 37 2335 808, day 42 2335 883, day 64 2335 958, day 78 4537 747, day 156 9146 745, day 172 10963 820

Failed runs of each 50 days (runs, failed), by the day the lot was made:

* seed 0, `cold` on: 50: 37/12, 100: 37/2, 150: 36/2, 200: 214/12, 250: 220/12, 300: 231/14, 350: 229/8
* seed 0, `cold` off: 50: 37/17, 100: 38/5, 150: 37/4, 200: 159/25, 250: 288/70, 300: 223/34, 350: 154/14
* seed 1, `cold` on: 0: 2/0, 50: 42/10, 100: 32/0, 150: 178/14, 200: 395/18, 250: 211/8, 300: 172/10, 350: 203/17
* seed 1, `cold` off: 0: 5/1, 50: 40/7, 100: 35/4, 150: 138/75, 200: 406/233, 250: 191/120, 300: 180/112, 350: 177/101
* seed 2, `cold` on: 0: 18/11, 50: 34/3, 100: 35/3, 150: 40/2, 200: 205/10, 250: 383/22, 300: 246/10, 350: 194/10
* seed 2, `cold` off: 0: 17/10, 50: 34/21, 100: 33/21, 150: 36/19, 200: 165/97, 250: 275/168, 300: 169/85, 350: 205/118
* seed 3, `cold` on: 0: 9/8, 50: 36/7, 100: 32/2, 150: 76/9, 200: 267/18, 250: 115/7, 300: 130/4, 350: 127/2
* seed 3, `cold` off: 0: 11/7, 50: 35/17, 100: 38/4, 150: 56/10, 200: 270/20, 250: 138/10, 300: 206/19, 350: 179/10
