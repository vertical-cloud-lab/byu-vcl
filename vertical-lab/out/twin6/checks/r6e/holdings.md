# What each lab holds of the consumables at t = 0: round 6e's sizing and round 6d's

Made by `python out/twin6/checks/r6e/holdings.py`: each lab's twin built at t = 0 (seed 0, every round 6e switch on), each consumable's rule (planning rate a day, the lead's 99th percentile, reorder point, order-up-to level) and its opening stock, everything ordered at t = 0 and on the shelf then (for the crucibles, the pool in rotation included). 'fast' is the heuristic on aluminum and the funnel on copper. Everything is simulated.

## The opening stock's value, all consumables

| Lab | Policy | Aluminum: round 6e / 6d | Copper: round 6e / 6d | Both: round 6e / 6d | 6e / 6d |
|---|---|---|---|---|---|
| automated | fast | $157k / $378k | $559k / $1,347k | $717k / $1,725k | 0.42 |
| automated | bofn3 | $153k / $378k | $892k / $1,347k | $1,045k / $1,725k | 0.61 |
| automated | pkgfn3 | $130k / $378k | $883k / $1,347k | $1,013k / $1,725k | 0.59 |
| conventional | fast | $22k / $35k | $53k / $152k | $75k / $186k | 0.40 |
| conventional | bofn3 | $22k / $35k | $53k / $152k | $75k / $186k | 0.40 |
| conventional | pkgfn3 | $22k / $35k | $53k / $152k | $75k / $186k | 0.40 |

## Each consumable

| Lab | Policy | Campaign | Item | Round 6e: rate a day / reorder point / opening stock (units, $) | Round 6d: the same | Lead99, d |
|---|---|---|---|---|---|---|
| automated | fast | Al | argon (cylinders) | 3.01 / 129 / 216 ($19.5k) | 6.57 / 282 / 476 ($42.8k) | 43 |
| automated | fast | Al | plates | 1.39 / 316 / 354 ($123.8k) | 3.26 / 744 / 838 ($293.2k) | 228 |
| automated | fast | Al | crucibles | 0.577 / 55 / 71 ($14.1k) | 1.7 / 163 / 211 ($42.3k) | 96 |
| automated | fast | Cu | argon (cylinders) | 0.814 / 35 / 57 ($5.2k) | 2.21 / 95 / 159 ($14.3k) | 43 |
| automated | fast | Cu | hBN nozzles | 4.55 / 902 / 1,037 ($124.4k) | 10.7 / 2,127 / 2,447 ($293.6k) | 198 |
| automated | fast | Cu | BN spray (cans) | 0.1 / 5 / 7 ($0.4k) | 0.1 / 5 / 7 ($0.4k) | 46 |
| automated | fast | Cu | plates | 4.55 / 1,038 / 1,173 ($410.5k) | 10.7 / 2,448 / 2,767 ($968.6k) | 228 |
| automated | fast | Cu | crucibles | 0.758 / 73 / 94 ($18.9k) | 2.78 / 266 / 349 ($69.8k) | 96 |
| automated | bofn3 | Al | argon (cylinders) | 1.11 / 48 / 78 ($7.0k) | 6.57 / 282 / 476 ($42.8k) | 43 |
| automated | bofn3 | Al | plates | 1.46 / 334 / 373 ($130.7k) | 3.26 / 744 / 838 ($293.2k) | 228 |
| automated | bofn3 | Al | crucibles | 0.609 / 58 / 75 ($14.9k) | 1.7 / 163 / 211 ($42.3k) | 96 |
| automated | bofn3 | Cu | argon (cylinders) | 1.47 / 63 / 106 ($9.5k) | 2.21 / 95 / 159 ($14.3k) | 43 |
| automated | bofn3 | Cu | hBN nozzles | 7.15 / 1,418 / 1,631 ($195.7k) | 10.7 / 2,127 / 2,447 ($293.6k) | 198 |
| automated | bofn3 | Cu | BN spray (cans) | 0.1 / 5 / 7 ($0.4k) | 0.1 / 5 / 7 ($0.4k) | 46 |
| automated | bofn3 | Cu | plates | 7.15 / 1,632 / 1,844 ($645.5k) | 10.7 / 2,448 / 2,767 ($968.6k) | 228 |
| automated | bofn3 | Cu | crucibles | 1.65 / 158 / 207 ($41.3k) | 2.78 / 266 / 349 ($69.8k) | 96 |
| automated | pkgfn3 | Al | argon (cylinders) | 1.18 / 50 / 83 ($7.4k) | 6.57 / 282 / 476 ($42.8k) | 43 |
| automated | pkgfn3 | Al | plates | 1.23 / 281 / 314 ($109.8k) | 3.26 / 744 / 838 ($293.2k) | 228 |
| automated | pkgfn3 | Al | crucibles | 0.513 / 49 / 63 ($12.5k) | 1.7 / 163 / 211 ($42.3k) | 96 |
| automated | pkgfn3 | Cu | argon (cylinders) | 1.4 / 60 / 100 ($9.0k) | 2.21 / 95 / 159 ($14.3k) | 43 |
| automated | pkgfn3 | Cu | hBN nozzles | 7.15 / 1,418 / 1,631 ($195.7k) | 10.7 / 2,127 / 2,447 ($293.6k) | 198 |
| automated | pkgfn3 | Cu | BN spray (cans) | 0.1 / 5 / 7 ($0.4k) | 0.1 / 5 / 7 ($0.4k) | 46 |
| automated | pkgfn3 | Cu | plates | 7.15 / 1,632 / 1,844 ($645.5k) | 10.7 / 2,448 / 2,767 ($968.6k) | 228 |
| automated | pkgfn3 | Cu | crucibles | 1.31 / 125 / 163 ($32.7k) | 2.78 / 266 / 349 ($69.8k) | 96 |
| conventional | fast | Al | argon (cylinders) | 0.35 / 15 / 23 ($2.0k) | 0.35 / 15 / 23 ($2.0k) | 43 |
| conventional | fast | Al | plates | 0.21 / 48 / 50 ($17.6k) | 0.343 / 78 / 85 ($29.6k) | 228 |
| conventional | fast | Al | crucibles | 0.105 / 10 / 11 ($2.2k) | 0.143 / 14 / 16 ($3.2k) | 96 |
| conventional | fast | Cu | argon (cylinders) | 0.35 / 15 / 24 ($2.1k) | 0.35 / 15 / 24 ($2.1k) | 43 |
| conventional | fast | Cu | hBN nozzles | 0.42 / 83 / 94 ($11.3k) | 1.23 / 244 / 279 ($33.5k) | 198 |
| conventional | fast | Cu | BN spray (cans) | 0.07 / 3 / 4 ($0.3k) | 0.07 / 3 / 4 ($0.3k) | 46 |
| conventional | fast | Cu | plates | 0.42 / 96 / 106 ($37.3k) | 1.23 / 281 / 316 ($110.7k) | 228 |
| conventional | fast | Cu | crucibles | 0.105 / 10 / 12 ($2.4k) | 0.205 / 20 / 25 ($5.0k) | 96 |
| conventional | bofn3 | Al | argon (cylinders) | 0.35 / 15 / 23 ($2.0k) | 0.35 / 15 / 23 ($2.0k) | 43 |
| conventional | bofn3 | Al | plates | 0.21 / 48 / 50 ($17.6k) | 0.343 / 78 / 85 ($29.6k) | 228 |
| conventional | bofn3 | Al | crucibles | 0.105 / 10 / 11 ($2.2k) | 0.143 / 14 / 16 ($3.2k) | 96 |
| conventional | bofn3 | Cu | argon (cylinders) | 0.35 / 15 / 24 ($2.1k) | 0.35 / 15 / 24 ($2.1k) | 43 |
| conventional | bofn3 | Cu | hBN nozzles | 0.42 / 83 / 94 ($11.3k) | 1.23 / 244 / 279 ($33.5k) | 198 |
| conventional | bofn3 | Cu | BN spray (cans) | 0.07 / 3 / 4 ($0.3k) | 0.07 / 3 / 4 ($0.3k) | 46 |
| conventional | bofn3 | Cu | plates | 0.42 / 96 / 106 ($37.3k) | 1.23 / 281 / 316 ($110.7k) | 228 |
| conventional | bofn3 | Cu | crucibles | 0.105 / 10 / 12 ($2.4k) | 0.205 / 20 / 25 ($5.0k) | 96 |
| conventional | pkgfn3 | Al | argon (cylinders) | 0.35 / 15 / 23 ($2.0k) | 0.35 / 15 / 23 ($2.0k) | 43 |
| conventional | pkgfn3 | Al | plates | 0.21 / 48 / 50 ($17.6k) | 0.343 / 78 / 85 ($29.6k) | 228 |
| conventional | pkgfn3 | Al | crucibles | 0.105 / 10 / 11 ($2.2k) | 0.143 / 14 / 16 ($3.2k) | 96 |
| conventional | pkgfn3 | Cu | argon (cylinders) | 0.35 / 15 / 24 ($2.1k) | 0.35 / 15 / 24 ($2.1k) | 43 |
| conventional | pkgfn3 | Cu | hBN nozzles | 0.42 / 83 / 94 ($11.3k) | 1.23 / 244 / 279 ($33.5k) | 198 |
| conventional | pkgfn3 | Cu | BN spray (cans) | 0.07 / 3 / 4 ($0.3k) | 0.07 / 3 / 4 ($0.3k) | 46 |
| conventional | pkgfn3 | Cu | plates | 0.42 / 96 / 106 ($37.3k) | 1.23 / 281 / 316 ($110.7k) | 228 |
| conventional | pkgfn3 | Cu | crucibles | 0.105 / 10 / 12 ($2.4k) | 0.205 / 20 / 25 ($5.0k) | 96 |
