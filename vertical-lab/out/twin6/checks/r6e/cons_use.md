# Round 6e's planning rates for the consumables: each lab's own use, by policy

Made by `python out/twin6/checks/r6e/cons_use.py`. Units a day: argon cylinders, plates, hBN nozzles, BN spray cans, coated crucibles. Each rate (`twin/round6c.py` `CONS_USE`) is the most the campaign used in any 52 weeks of every run measured with that policy (tier 1's 32 two-year runs; for the heuristic and the funnel also round 6d's two five-year pilot runs), never above the full rate (the atomizer running that campaign every cycle). Equal to `CONS_USE`: yes. Everything is simulated.

| Lab | Campaign | Item | Policy | Tier 1's busiest year (most of 32 runs) | Round 6d's pilot | Full rate | Round 6e's rate | Round 6d's rate | 6e / 6d |
|---|---|---|---|---|---|---|---|---|---|
| conventional | flaime_al | argon | heuristic | 0.0438 | 0.0464 | 4.077 | 0.0464 | 0.35 | 0.13 |
| conventional | flaime_al | argon | bofn3 | 0.0489 | - | 4.077 | 0.0489 | 0.35 | 0.14 |
| conventional | flaime_al | argon | pkgfn3 | 0.0489 | - | 4.077 | 0.0489 | 0.35 | 0.14 |
| conventional | flaime_al | argon | any other | - | - | - | 0.0489 | 0.35 | 0.14 |
| conventional | flaime_al | cc_plate | heuristic | 0.1418 | 0.15 | 0.2286 | 0.15 | 0.3429 | 0.44 |
| conventional | flaime_al | cc_plate | bofn3 | 0.1582 | - | 0.2286 | 0.1582 | 0.3429 | 0.46 |
| conventional | flaime_al | cc_plate | pkgfn3 | 0.1582 | - | 0.2286 | 0.1582 | 0.3429 | 0.46 |
| conventional | flaime_al | cc_plate | any other | - | - | - | 0.1582 | 0.3429 | 0.46 |
| conventional | flaime_al | crucible_coated | heuristic | 0.0591 | 0.0625 | 0.1481 | 0.0625 | 0.1429 | 0.44 |
| conventional | flaime_al | crucible_coated | bofn3 | 0.0659 | - | 0.1481 | 0.0659 | 0.1429 | 0.46 |
| conventional | flaime_al | crucible_coated | pkgfn3 | 0.0659 | - | 0.1481 | 0.0659 | 0.1429 | 0.46 |
| conventional | flaime_al | crucible_coated | any other | - | - | - | 0.0659 | 0.1429 | 0.46 |
| conventional | onr_cu | argon | tiered | 0.0502 | 0.0477 | 0.2358 | 0.0502 | 0.35 | 0.14 |
| conventional | onr_cu | argon | bofn3 | 0.0359 | - | 0.2358 | 0.0359 | 0.35 | 0.10 |
| conventional | onr_cu | argon | pkgfn3 | 0.0334 | - | 0.2358 | 0.0334 | 0.35 | 0.10 |
| conventional | onr_cu | argon | any other | - | - | - | 0.0502 | 0.35 | 0.14 |
| conventional | onr_cu | bn_nozzle | tiered | 0.2802 | 0.2665 | 1.1429 | 0.2802 | 1.2322 | 0.23 |
| conventional | onr_cu | bn_nozzle | bofn3 | 0.2005 | - | 1.1429 | 0.2005 | 1.2322 | 0.16 |
| conventional | onr_cu | bn_nozzle | pkgfn3 | 0.1868 | - | 1.1429 | 0.1868 | 1.2322 | 0.15 |
| conventional | onr_cu | bn_nozzle | any other | - | - | - | 0.2802 | 1.2322 | 0.23 |
| conventional | onr_cu | bn_spray | tiered | 0.0009 | 0.0009 | 0.0038 | 0.0009 | 0.07 | 0.01 |
| conventional | onr_cu | bn_spray | bofn3 | 0.0007 | - | 0.0038 | 0.0007 | 0.07 | 0.01 |
| conventional | onr_cu | bn_spray | pkgfn3 | 0.0006 | - | 0.0038 | 0.0006 | 0.07 | 0.01 |
| conventional | onr_cu | bn_spray | any other | - | - | - | 0.0009 | 0.07 | 0.01 |
| conventional | onr_cu | cc_plate | tiered | 0.2802 | 0.2665 | 1.1429 | 0.2802 | 1.2322 | 0.23 |
| conventional | onr_cu | cc_plate | bofn3 | 0.2005 | - | 1.1429 | 0.2005 | 1.2322 | 0.16 |
| conventional | onr_cu | cc_plate | pkgfn3 | 0.1868 | - | 1.1429 | 0.1868 | 1.2322 | 0.15 |
| conventional | onr_cu | cc_plate | any other | - | - | - | 0.2802 | 1.2322 | 0.23 |
| conventional | onr_cu | crucible_coated | tiered | 0.0467 | 0.0444 | 0.2963 | 0.0467 | 0.2054 | 0.23 |
| conventional | onr_cu | crucible_coated | bofn3 | 0.0334 | - | 0.2963 | 0.0334 | 0.2054 | 0.16 |
| conventional | onr_cu | crucible_coated | pkgfn3 | 0.0311 | - | 0.2963 | 0.0311 | 0.2054 | 0.15 |
| conventional | onr_cu | crucible_coated | any other | - | - | - | 0.0467 | 0.2054 | 0.23 |
| automated | flaime_al | argon | heuristic | 3.0108 | 2.0915 | 4.7321 | 3.0108 | 6.5684 | 0.46 |
| automated | flaime_al | argon | bofn3 | 1.1088 | - | 4.7321 | 1.1088 | 6.5684 | 0.17 |
| automated | flaime_al | argon | pkgfn3 | 1.1764 | - | 4.7321 | 1.1764 | 6.5684 | 0.18 |
| automated | flaime_al | argon | any other | - | - | - | 3.0108 | 6.5684 | 0.46 |
| automated | flaime_al | cc_plate | heuristic | 1.3857 | 1.0143 | 2.1729 | 1.3857 | 3.2594 | 0.43 |
| automated | flaime_al | cc_plate | bofn3 | 1.4615 | - | 2.1729 | 1.4615 | 3.2594 | 0.45 |
| automated | flaime_al | cc_plate | pkgfn3 | 1.2308 | - | 2.1729 | 1.2308 | 3.2594 | 0.38 |
| automated | flaime_al | cc_plate | any other | - | - | - | 1.4615 | 3.2594 | 0.45 |
| automated | flaime_al | crucible_coated | heuristic | 0.5774 | 0.4226 | 1.4084 | 0.5774 | 1.6964 | 0.34 |
| automated | flaime_al | crucible_coated | bofn3 | 0.609 | - | 1.4084 | 0.609 | 1.6964 | 0.36 |
| automated | flaime_al | crucible_coated | pkgfn3 | 0.5128 | - | 1.4084 | 0.5128 | 1.6964 | 0.30 |
| automated | flaime_al | crucible_coated | any other | - | - | - | 0.609 | 1.6964 | 0.36 |
| automated | onr_cu | argon | tiered | 0.7003 | 0.8144 | 1.475 | 0.8144 | 2.2125 | 0.37 |
| automated | onr_cu | argon | bofn3 | 1.7735 | - | 1.475 | 1.475 | 2.2125 | 0.67 |
| automated | onr_cu | argon | pkgfn3 | 1.4031 | - | 1.475 | 1.4031 | 2.2125 | 0.63 |
| automated | onr_cu | argon | any other | - | - | - | 1.475 | 2.2125 | 0.67 |
| automated | onr_cu | bn_nozzle | tiered | 3.9121 | 4.5495 | 7.1492 | 4.5495 | 10.7239 | 0.42 |
| automated | onr_cu | bn_nozzle | bofn3 | 9.9066 | - | 7.1492 | 7.1492 | 10.7239 | 0.67 |
| automated | onr_cu | bn_nozzle | pkgfn3 | 7.8379 | - | 7.1492 | 7.1492 | 10.7239 | 0.67 |
| automated | onr_cu | bn_nozzle | any other | - | - | - | 7.1492 | 10.7239 | 0.67 |
| automated | onr_cu | bn_spray | tiered | 0.013 | 0.0152 | 0.0238 | 0.0152 | 0.1 | 0.15 |
| automated | onr_cu | bn_spray | bofn3 | 0.033 | - | 0.0238 | 0.0238 | 0.1 | 0.24 |
| automated | onr_cu | bn_spray | pkgfn3 | 0.0261 | - | 0.0238 | 0.0238 | 0.1 | 0.24 |
| automated | onr_cu | bn_spray | any other | - | - | - | 0.0238 | 0.1 | 0.24 |
| automated | onr_cu | cc_plate | tiered | 3.9121 | 4.5495 | 7.1492 | 4.5495 | 10.7239 | 0.42 |
| automated | onr_cu | cc_plate | bofn3 | 9.9066 | - | 7.1492 | 7.1492 | 10.7239 | 0.67 |
| automated | onr_cu | cc_plate | pkgfn3 | 7.8379 | - | 7.1492 | 7.1492 | 10.7239 | 0.67 |
| automated | onr_cu | cc_plate | any other | - | - | - | 7.1492 | 10.7239 | 0.67 |
| automated | onr_cu | crucible_coated | tiered | 0.652 | 0.7582 | 1.8535 | 0.7582 | 2.7803 | 0.27 |
| automated | onr_cu | crucible_coated | bofn3 | 1.6511 | - | 1.8535 | 1.6511 | 2.7803 | 0.59 |
| automated | onr_cu | crucible_coated | pkgfn3 | 1.3063 | - | 1.8535 | 1.3063 | 2.7803 | 0.47 |
| automated | onr_cu | crucible_coated | any other | - | - | - | 1.6511 | 2.7803 | 0.59 |
