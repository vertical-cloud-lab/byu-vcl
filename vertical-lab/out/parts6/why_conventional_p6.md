# The conventional lab on the P6 horn: a late print window, and more design-value failures with fewer checks

**Simulated.** The conventional lab's 24 seeds of P6, traced under both sets of checks on the same engine (`python -m twin.parts6.why_conv`). The conventional arm has no Gaussian process, so its runs repeat bit for bit on any machine; the rows with the checks as reported reproduce 4cd5c94's log, and those with thread 3's reproduce this rerun's.

| | as reported at 4cd5c94 (tensile, fatigue, conductivity) | thread 3's (tensile only; this rerun) |
|---|---|---|
| D1 print window, median day (seeds reaching) | 658 (23/24) | 441 (24/24) |
| first cut in copper, median day | 318 | 234 |
| judgments of a bars set before D1, by their worst check | defects 109, el 51, density 49, fatigue 17 | defects 114, density 51, el 50 |
| copper cuts, by the worst check of the judgment that made them | el 46 | el 46 |
| Cu (wt%) of the coupon that opened D1: seeds | 0.35: 18, 1.05: 3, 1.75: 2 | 0.35: 18, 1.05: 4, 1.75: 2 |
| D1 opened by a coupon that truly passes | 13 of 23 | 9 of 24 |
| D2 coupon screen, median day (seeds) | 1,073 (23/24) | 620 (21/24) |
| full bars sets in five years, median | 40 | 103 |
| screen passes (candidates), median | 5 | 10 |
| first articles, median | 3.5 | 7.5 |
| qualification programs started, median | 3 | 5 |
| design-value checks (G3), all seeds | 63 | 103 |
| of which failed | 51 (81%) | 95 (92%) |
| design values failed per campaign, median | 2 | 4 |
| failed: the true G3 margin is also below zero | 49 | 92 |
| failed: true binding check (yield / elongation) | 29 / 22 | 49 / 46 |
| failed: median true G3 margin | -0.030 | -0.039 |
| failed: yield's standard deviation, three-bar screen against the truth (median, MPa) | 4.9 against 9.3 | 5.8 against 10.3 |
| G3 design values in hand (seeds) | not reached (12/24) | not reached (7/24) |
| G5 approved (seeds) | not reached (10/24) | not reached (6/24) |

**The conventional lab's starting composition and its hot-cracking index** (the twin's CALPHAD node; the print window needs a defect index below 0.12, and the defect index is about 0.85 x the crack index at the window's top energy):

| Part | Start (the specification midpoint of the design range) | Crack index |
|---|---|---|
| P1-injector | Nb 3.65, C 0.055, Si 0.275 | 0.23 |
| P2-tank | Al 6.12, V 4, O 0.13 | 0.00 |
| P3-fuelnozzle | Cr 28.5, Mo 6, C 0.185 | 0.20 |
| P4-pylonbracket | Al 6.12, V 4, O 0.13 | 0.00 |
| P5-kickbracket | Al 6.12, V 4, O 0.13 | 0.00 |
| P6-horn | Si 8.5, Mg 0.325, Cu 1.75 | 0.80 |

