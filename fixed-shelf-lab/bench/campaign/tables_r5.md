# Fixed shelves against the VLM and flat layouts: round 5's two-year campaigns (issue #505)

Written by `python3 report.py` from `results_r5.json.xz`. Simulated: round 5's two-year logs of the automated lab (PR 405 at 4bb91b1, r5_vertical_parallel_fast_reorder_s*), its own instruments only, outside jobs from the day its first instrument opens, as PR 410's run5. The grid was cut short in priority order (shared CPU); in each timing and load every layout uses the same logs (60 %: s0-s3; 30 % and 0 %: s0-s2), and B3 one pair per load (s0 with s4). Medians over the logs, 10th-90th percentile in brackets. Upkeep visits (PR 318's) are in every layout. 'Units' are the MiR250 + UR12e mobile manipulators (in the fixed layouts they serve the floor machines and the handoff shelf only). B3 is two labs in one facility, sharing one travelling portal and one truck: its outside jobs a day and technician hours are per lab.

## Timing: the twin's timing (a load and an unload a step)

| Outside load | Layout | Units busy | Busiest gantry busy | Busiest opening busy | Internal steps end later than the twin's, mean (h) | Atomizer runs off their slot (sum) | Outside jobs served | Outside jobs a day (a lab) | Outside turnaround (h) | Outside turnaround, 95th pct (h) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 % | VLM + 2 units | 1 % | - | 3 % | 0.18 (0.14-0.24) | 78; 3 of 3 logs | - | - | - | - |
| 0 % | flat + 2 units | 1 % | - | - | -0.04 | 0; 0 of 3 logs | - | - | - | - |
| 0 % | A + 2 floor units | 1 % | 1 % | - | -0.00 (-0.01-0.00) | 47; 3 of 3 logs | - | - | - | - |
| 0 % | A3 + 2 floor units | 1 % | 1 % | - | -0.00 (-0.01-0.02) | 47; 3 of 3 logs | - | - | - | - |
| 0 % | B + 2 floor units | 1 % | 1 % | - | 0.03 (0.00-0.04) | 61; 3 of 3 logs | - | - | - | - |
| 30 % | VLM + 2 units | 17 % (17-18 %) | - | 19 % (18-19 %) | 0.20 (0.17-0.27) | 106; 3 of 3 logs | 100.0 % | 112 | 2.1 (2.0-2.1) | 5.4 |
| 30 % | flat + 2 units | 19 % (18-19 %) | - | - | -0.02 | 0; 0 of 3 logs | 100.0 % | 112 | 1.5 (1.4-1.5) | 3.9 |
| 30 % | A + 2 floor units | 4 % | 11 % | - | 0.01 (0.00-0.01) | 51; 3 of 3 logs | 100.0 % | 112 | 1.5 (1.3-1.5) | 4.0 |
| 30 % | A3 + 2 floor units | 4 % | 20 % (19-20 %) | - | 0.02 (0.01-0.04) | 54; 3 of 3 logs | 100.0 % | 112 | 1.5 (1.4-1.5) | 4.0 |
| 30 % | B + 2 floor units | 4 % | 19 % | - | 0.04 (0.02-0.06) | 58; 3 of 3 logs | 100.0 % | 112 | 1.5 (1.4-1.6) | 4.1 |
| 30 % | B3 (two labs) + 2 units a lab | 4 % | 41 % | - | 0.14 | 108; 1 of 1 logs | 100.0 % | 112 | 1.6 | 4.3 |
| 60 % | VLM + 1 unit | 59 % (58-60 %) | - | 26 % | 0.70 (0.62-0.80) | 847; 3 of 3 logs | 87.6 % | 196 | 14.2 (13.9-14.2) | 33.0 |
| 60 % | VLM + 2 units | 29 % | - | 26 % | 0.19 (0.14-0.27) | 62; 3 of 4 logs | 93.8 % | 210 | 8.3 (8.2-8.3) | 25.5 |
| 60 % | flat + 1 unit | 68 % (67-69 %) | - | - | 1.35 (1.09-1.37) | 1457; 3 of 3 logs | 91.0 % | 204 | 14.5 (14.4-14.6) | 22.5 |
| 60 % | flat + 2 units | 34 % (34-35 %) | - | - | 0.00 (-0.00-0.02) | 7; 1 of 4 logs | 99.9 % | 223 | 2.4 | 5.9 |
| 60 % | A + 1 floor unit | 14 % | 22 % | - | 0.04 (0.04-0.06) | 82; 3 of 3 logs | 99.9 % | 224 | 2.3 | 5.9 |
| 60 % | A + 2 floor units | 7 % | 22 % | - | 0.01 (-0.00-0.01) | 70; 4 of 4 logs | 99.9 % | 223 | 2.3 (2.2-2.3) | 5.9 |
| 60 % | A3 + 2 floor units | 7 % | 38 % (37-38 %) | - | 0.02 (0.00-0.05) | 55; 4 of 4 logs | 99.9 % | 223 | 2.4 (2.3-2.4) | 6.1 |
| 60 % | B + 2 floor units | 7 % | 37 % (36-37 %) | - | 0.07 (0.03-0.14) | 160; 4 of 4 logs | 99.9 % | 223 | 2.5 (2.4-2.5) | 6.2 |
| 60 % | B3 (two labs) + 2 units a lab | 8 % | 79 % | - | 0.18 | 101; 1 of 1 logs | 99.7 % | 224 | 4.0 | 10.5 |

Upkeep, gantries and the truck:

| Outside load | Layout | Upkeep visits a year (a lab) | Visit's wait for its resources, mean (h) | Gantry lockout, busiest gantry (h a year) | Gantry down for its own upkeep (h a year) | Truck busy | Technician hours at height a year (a lab) | Gantry tasks a day (a lab) | Relays a day, units / gantries (a lab) | Gantry's busy time spent moving |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 % | VLM + 2 units | 537 | 0.12 (0.11-0.18) | - | - | - | - | - | - | - |
| 0 % | flat + 2 units | 484 | 0.01 | - | - | - | - | - | - | - |
| 0 % | A + 2 floor units | 527 | 0.09 (0.06-0.14) | 194 (190-195) | 32 | 3 % | 25.3 | 7 | 1.5 / 1.6 | 8 % |
| 0 % | A3 + 2 floor units | 508 | 0.10 (0.06-0.15) | 305 (304-307) | 33 | 3 % | 25.3 | 7 | 1.5 / 1.3 | 11 % |
| 0 % | B + 2 floor units | 508 | 0.10 (0.06-0.15) | 304 (303-308) | 32 | 3 % | 25.3 | 7 | 1.5 / 1.3 | 7 % |
| 30 % | VLM + 2 units | 537 | 0.33 (0.31-0.35) | - | - | - | - | - | - | - |
| 30 % | flat + 2 units | 484 | 0.05 (0.05-0.06) | - | - | - | - | - | - | - |
| 30 % | A + 2 floor units | 527 | 0.12 (0.10-0.19) | 194 (190-195) | 32 | 3 % | 25.3 | 190 | 1.4 / 1.6 | 4 % |
| 30 % | A3 + 2 floor units | 508 | 0.13 (0.10-0.19) | 305 (304-307) | 33 | 3 % | 25.3 | 188 | 1.4 / 1.2 | 7 % |
| 30 % | B + 2 floor units | 508 | 0.14 (0.10-0.19) | 304 (303-308) | 32 | 3 % | 25.3 | 187 | 1.4 / 1.2 | 4 % |
| 30 % | B3 (two labs) + 2 units a lab | 496 | 0.25 | 618 | 27 | 6 % | 26.1 | 184 | 1.4 / 1.2 | 13 % |
| 60 % | VLM + 1 unit | 537 | 0.43 (0.41-0.47) | - | - | - | - | - | - | - |
| 60 % | VLM + 2 units | 537 | 0.43 (0.39-0.46) | - | - | - | - | - | - | - |
| 60 % | flat + 1 unit | 484 | 0.13 (0.12-0.13) | - | - | - | - | - | - | - |
| 60 % | flat + 2 units | 485 | 0.09 (0.08-0.10) | - | - | - | - | - | - | - |
| 60 % | A + 1 floor unit | 527 | 0.14 (0.14-0.23) | 194 (190-195) | 32 | 3 % | 25.3 | 364 | 1.3 / 1.5 | 3 % |
| 60 % | A + 2 floor units | 526 | 0.16 (0.14-0.23) | 192 (189-195) | 30 | 3 % | 25.4 | 363 | 1.3 / 1.5 | 3 % |
| 60 % | A3 + 2 floor units | 509 | 0.17 (0.15-0.23) | 305 (304-307) | 32 | 3 % | 25.4 | 360 | 1.4 / 1.2 | 7 % |
| 60 % | B + 2 floor units | 509 | 0.18 (0.15-0.23) | 304 (303-307) | 34 | 3 % | 25.5 | 359 | 1.4 / 1.2 | 4 % |
| 60 % | B3 (two labs) + 2 units a lab | 496 | 0.30 | 618 | 27 | 6 % | 26.1 | 349 | 1.5 / 1.3 | 13 % |

## Timing: PR 332's attended time (the arm stays for its share of each step; the powder line in a cell)

| Outside load | Layout | Units busy | Busiest gantry busy | Busiest opening busy | Internal steps end later than the twin's, mean (h) | Atomizer runs off their slot (sum) | Outside jobs served | Outside jobs a day (a lab) | Outside turnaround (h) | Outside turnaround, 95th pct (h) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 % | VLM + 2 units | 2 % | - | 3 % | 0.18 (0.14-0.19) | 30; 3 of 3 logs | - | - | - | - |
| 0 % | flat + 2 units | 2 % | - | - | -0.02 (-0.03--0.02) | 7; 1 of 3 logs | - | - | - | - |
| 0 % | A + 2 floor units | 1 % | 2 % | - | -0.02 (-0.03--0.02) | 3; 2 of 3 logs | - | - | - | - |
| 0 % | A3 + 2 floor units | 1 % | 2 % | - | -0.02 (-0.02-0.01) | 11; 3 of 3 logs | - | - | - | - |
| 0 % | B + 2 floor units | 1 % | 2 % | - | -0.01 (-0.02-0.00) | 9; 3 of 3 logs | - | - | - | - |
| 30 % | VLM + 2 units | 59 % (58-60 %) | - | 54 % (53-55 %) | 0.54 (0.51-0.55) | 115; 3 of 3 logs | 99.7 % | 111 | 4.4 (4.2-4.6) | 15.1 |
| 30 % | flat + 2 units | 60 % (59-61 %) | - | - | 0.34 (0.32-0.34) | 78; 3 of 3 logs | 100.0 % | 112 | 2.3 (2.2-2.3) | 5.9 |
| 30 % | A + 2 floor units | 15 % | 48 % (47-49 %) | - | 0.16 (0.14-0.17) | 22; 3 of 3 logs | 100.0 % | 112 | 1.7 (1.5-1.7) | 4.3 |
| 30 % | A3 + 2 floor units | 20 % | 72 % (71-73 %) | - | 0.27 (0.25-0.31) | 50; 3 of 3 logs | 100.0 % | 112 | 2.1 (1.9-2.1) | 5.0 |
| 30 % | B + 2 floor units | 20 % | 71 % (70-72 %) | - | 0.28 (0.26-0.31) | 42; 3 of 3 logs | 100.0 % | 112 | 2.1 (2.0-2.2) | 5.3 |
| 30 % | B3 (two labs) + 2 units a lab | 25 % | 87 % | - | 0.51 | 66; 1 of 1 logs | 75.6 % | 85 | 38.1 | 75.8 |
| 60 % | VLM + 1 unit | 73 % (71-73 %) | - | 38 % (38-39 %) | 1.86 (1.70-2.41) | 505; 3 of 3 logs | 29.7 % | 67 | 82.0 (81.8-82.0) | 98.7 |
| 60 % | VLM + 2 units | 72 % (71-73 %) | - | 59 % (58-60 %) | 0.65 (0.56-0.88) | 171; 4 of 4 logs | 61.3 % | 137 | 33.6 (33.4-33.7) | 56.4 |
| 60 % | flat + 1 unit | 72 % (71-73 %) | - | - | 1.26 (1.23-1.35) | 384; 3 of 3 logs | 28.8 % | 65 | 84.8 (84.6-84.8) | 105.3 |
| 60 % | flat + 2 units | 72 % (71-73 %) | - | - | 0.47 (0.42-0.49) | 137; 4 of 4 logs | 60.4 % | 135 | 34.3 (34.2-34.4) | 40.7 |
| 60 % | A + 1 floor unit | 61 % (60-62 %) | 86 % (84-87 %) | - | 0.83 (0.82-0.97) | 253; 3 of 3 logs | 94.7 % | 212 | 10.8 (10.8-11.1) | 25.6 |
| 60 % | A + 2 floor units | 33 % (32-33 %) | 86 % (85-87 %) | - | 0.37 (0.30-0.40) | 49; 3 of 4 logs | 94.8 % | 212 | 10.4 (10.3-10.5) | 25.4 |
| 60 % | A3 + 2 floor units | 41 % (40-41 %) | 87 % (85-88 %) | - | 0.38 (0.32-0.41) | 74; 4 of 4 logs | 72.7 % | 163 | 23.3 (23.2-23.3) | 35.7 |
| 60 % | B + 2 floor units | 41 % (40-41 %) | 85 % (83-86 %) | - | 0.39 (0.35-0.42) | 57; 4 of 4 logs | 72.1 % | 161 | 23.5 (23.5-23.6) | 36.3 |
| 60 % | B3 (two labs) + 2 units a lab | 41 % | 87 % | - | 0.62 | 101; 1 of 1 logs | 48.3 % | 108 | 39.8 | 83.0 |

Upkeep, gantries and the truck:

| Outside load | Layout | Upkeep visits a year (a lab) | Visit's wait for its resources, mean (h) | Gantry lockout, busiest gantry (h a year) | Gantry down for its own upkeep (h a year) | Truck busy | Technician hours at height a year (a lab) | Gantry tasks a day (a lab) | Relays a day, units / gantries (a lab) | Gantry's busy time spent moving |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 % | VLM + 2 units | 481 | 0.14 (0.12-0.16) | - | - | - | - | - | - | - |
| 0 % | flat + 2 units | 429 | 0.00 | - | - | - | - | - | - | - |
| 0 % | A + 2 floor units | 470 | 0.09 (0.05-0.11) | 164 (160-164) | 32 | 3 % | 25.3 | 6 | 1.3 / 1.3 | 2 % |
| 0 % | A3 + 2 floor units | 453 | 0.10 (0.05-0.11) | 274 (274-276) | 33 | 3 % | 25.3 | 6 | 1.3 / 0.9 | 3 % |
| 0 % | B + 2 floor units | 452 | 0.11 (0.05-0.12) | 274 (273-276) | 32 | 3 % | 25.3 | 6 | 1.3 / 0.9 | 2 % |
| 30 % | VLM + 2 units | 481 | 0.41 (0.37-0.42) | - | - | - | - | - | - | - |
| 30 % | flat + 2 units | 429 | 0.05 (0.05-0.06) | - | - | - | - | - | - | - |
| 30 % | A + 2 floor units | 470 | 0.19 (0.16-0.24) | 164 (160-164) | 32 | 3 % | 25.3 | 188 | 1.2 / 1.3 | 1 % |
| 30 % | A3 + 2 floor units | 453 | 0.25 (0.20-0.29) | 274 (274-276) | 33 | 3 % | 25.3 | 175 | 1.3 / 0.9 | 2 % |
| 30 % | B + 2 floor units | 452 | 0.25 (0.19-0.28) | 274 (273-276) | 32 | 3 % | 25.3 | 175 | 1.3 / 0.9 | 1 % |
| 30 % | B3 (two labs) + 2 units a lab | 441 | 0.36 | 557 | 27 | 6 % | 26.1 | 107 | 1.4 / 1.0 | 4 % |
| 60 % | VLM + 1 unit | 481 | 0.42 (0.41-0.43) | - | - | - | - | - | - | - |
| 60 % | VLM + 2 units | 481 | 0.50 | - | - | - | - | - | - | - |
| 60 % | flat + 1 unit | 429 | 0.06 (0.06-0.08) | - | - | - | - | - | - | - |
| 60 % | flat + 2 units | 429 | 0.09 (0.09-0.10) | - | - | - | - | - | - | - |
| 60 % | A + 1 floor unit | 470 | 0.30 (0.23-0.34) | 164 (160-164) | 32 | 3 % | 25.3 | 344 | 1.2 / 1.2 | 1 % |
| 60 % | A + 2 floor units | 469 | 0.28 (0.24-0.30) | 161 (158-164) | 30 | 3 % | 25.4 | 337 | 1.2 / 1.2 | 1 % |
| 60 % | A3 + 2 floor units | 453 | 0.30 (0.27-0.34) | 274 (273-276) | 32 | 3 % | 25.4 | 216 | 1.3 / 0.9 | 2 % |
| 60 % | B + 2 floor units | 453 | 0.28 (0.23-0.33) | 273 (272-276) | 34 | 3 % | 25.5 | 214 | 1.3 / 0.9 | 1 % |
| 60 % | B3 (two labs) + 2 units a lab | 441 | 0.40 | 557 | 27 | 6 % | 26.1 | 107 | 1.4 / 1.0 | 4 % |

