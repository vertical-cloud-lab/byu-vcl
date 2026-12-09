# Round 6e's planning rates for the consumables

Made by `python out/twin6/checks/r6e/cons_use.py` from round 6d's pilot (`../r6c/pilot_6d/`, the two five-year `main` runs of each lab, seeds 0 and 1). Units a day: argon cylinders, plates, hBN nozzles, BN spray cans, coated crucibles. The planning rate (`twin/round6c.py` `CONS_USE`) is the most used in any 52 weeks, the larger seed; equal to `CONS_USE`: yes. Everything is simulated.

| Lab | Campaign | Item | Busiest 52 weeks (round 6e's rate) | Five-year mean | Round 6d's rate | Round 6e / 6d |
|---|---|---|---|---|---|---|
| automated | flaime_al | argon | 2.0915 | 1.5802 | 6.5684 | 0.32 |
| automated | flaime_al | cc_plate | 1.0143 | 0.8009 | 3.2594 | 0.31 |
| automated | flaime_al | crucible_coated | 0.4226 | 0.3337 | 1.6964 | 0.25 |
| automated | onr_cu | argon | 0.8144 | 0.6752 | 2.2125 | 0.37 |
| automated | onr_cu | bn_nozzle | 4.5495 | 3.7716 | 10.7239 | 0.42 |
| automated | onr_cu | bn_spray | 0.0152 | 0.0126 | 0.1000 | 0.15 |
| automated | onr_cu | cc_plate | 4.5495 | 3.7716 | 10.7239 | 0.42 |
| automated | onr_cu | crucible_coated | 0.7582 | 0.6286 | 2.7803 | 0.27 |
| conventional | flaime_al | argon | 0.0464 | 0.0409 | 0.3500 | 0.13 |
| conventional | flaime_al | cc_plate | 0.1500 | 0.1321 | 0.3429 | 0.44 |
| conventional | flaime_al | crucible_coated | 0.0625 | 0.0550 | 0.1429 | 0.44 |
| conventional | onr_cu | argon | 0.0477 | 0.0414 | 0.3500 | 0.14 |
| conventional | onr_cu | bn_nozzle | 0.2665 | 0.2311 | 1.2322 | 0.22 |
| conventional | onr_cu | bn_spray | 0.0009 | 0.0008 | 0.0700 | 0.01 |
| conventional | onr_cu | cc_plate | 0.2665 | 0.2311 | 1.2322 | 0.22 |
| conventional | onr_cu | crucible_coated | 0.0444 | 0.0385 | 0.2054 | 0.22 |
