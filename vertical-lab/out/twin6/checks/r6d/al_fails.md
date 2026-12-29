# Aluminium's failed melts in the automated lab, with and without `consum`

Made by `python out/twin6/checks/r6d/al_fails.py table` from `al_fails.jsonl` (`al_fails.py run`): the heuristic and funnel, the automated lab, 400 days, each seed with `consum` on (round 6d) and off (round 6c to the event). A cold melt is a failed run whose melt was set below the alloy's true liquidus (true superheat below zero): the heuristic sets the melt by the open database's liquidus. A print needs 30 g of a lot. Everything is simulated.

| Seed | `consum` | Atomizer runs | Failed (cold melts) | Failed share | Runs with Zr: failed share | Lots | Lots never at 30 g | Prints | New alloys tested | Atomizer h, Al / Cu |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | on | 971 | 173 (20) | 18% | 46% of 295 | 465 | 98 | 367 | 203 | 2,189 / 1,581 |
| 0 | off | 986 | 135 (61) | 14% | 15% of 861 | 486 | 66 | 420 | 234 | 2,249 / 1,016 |
| 1 | on | 1172 | 653 (649) | 56% | 59% of 1111 | 675 | 484 | 191 | 119 | 2,732 / 2,309 |
| 1 | off | 1272 | 121 (19) | 10% | 52% of 88 | 574 | 50 | 522 | 305 | 2,684 / 1,921 |
| 2 | on | 953 | 550 (545) | 58% | 58% of 947 | 556 | 418 | 138 | 88 | 2,202 / 1,578 |
| 2 | off | 1150 | 124 (21) | 11% | 65% of 74 | 540 | 70 | 456 | 277 | 2,532 / 1,218 |
| 3 | on | 938 | 98 (23) | 10% | 50% of 86 | 458 | 47 | 410 | 229 | 2,205 / 2,325 |
| 3 | off | 953 | 105 (9) | 11% | 61% of 54 | 463 | 46 | 416 | 232 | 2,222 / 1,912 |

**Reading it.** More than 40 % of aluminium's runs failed in 2 of 4 seeds with `consum` on (seeds 1, 2) and in 0 of 4 with it off. Nearly all of those failures are cold melts: the heuristic sets the melt by the open database's liquidus, which for these alloys is below their own (a failed run's true superheat was -70 K in seed 1, with zirconium left undissolved), so the run fails, the lot stays under the 30 g a print takes, and the campaign prints and tests a third as much. The heuristic searches around its best alloy so far and doesn't learn from a cold melt, so once a melt of such an alloy succeeds and becomes the best, it keeps choosing its neighbours: in seed 2 with `consum` on, 382 of the 385 alloys it atomized in 400 days had 0.8 wt% zirconium (the space allows up to 1) and most had 0.12 wt% scandium; with `consum` off, 37 of 359 had any zirconium (a diagnosis run, not kept). The liquidus came from the open database in every run either way. With `consum` on the lab melts more alloys early, without waiting for argon, plates or crucibles, which gives such a melt more chances to succeed early. Whether that makes the trap likelier or only moves it between seeds, four seeds can't say; in the pilot, seed 1 with `consum` on and any one other switch off stayed out of it. The trap belongs to the heuristic and the open database, not to the stock rule. Everything is simulated.

Failed runs of each 50 days (runs, failed), by the day the lot was made:

* seed 0, `consum` on: 50: 37/17, 100: 38/5, 150: 37/4, 200: 159/25, 250: 288/70, 300: 223/34, 350: 154/14
* seed 0, `consum` off: 50: 14/10, 100: 37/7, 150: 35/3, 200: 162/30, 250: 286/42, 300: 205/21, 350: 247/22
* seed 1, `consum` on: 0: 5/1, 50: 40/7, 100: 35/4, 150: 138/75, 200: 406/233, 250: 191/120, 300: 180/112, 350: 177/101
* seed 1, `consum` off: 0: 9/5, 50: 19/11, 100: 37/7, 150: 182/18, 200: 186/14, 250: 361/26, 300: 214/20, 350: 171/13
* seed 2, `consum` on: 0: 17/10, 50: 34/21, 100: 33/21, 150: 36/19, 200: 165/97, 250: 275/168, 300: 169/85, 350: 205/118
* seed 2, `consum` off: 0: 10/6, 50: 7/4, 100: 34/16, 150: 38/5, 200: 173/15, 250: 352/33, 300: 260/26, 350: 232/15
* seed 3, `consum` on: 0: 11/7, 50: 35/17, 100: 38/4, 150: 56/10, 200: 270/20, 250: 138/10, 300: 206/19, 350: 179/10
* seed 3, `consum` off: 0: 6/6, 50: 12/3, 100: 40/10, 150: 44/7, 200: 204/14, 250: 282/35, 300: 209/14, 350: 156/16
