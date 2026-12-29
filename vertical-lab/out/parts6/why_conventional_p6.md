# The conventional lab on the P6 horn: a late print window, and more design-value failures with fewer checks

**Simulated.** The conventional lab's 24 seeds of P6, traced under both sets of checks on the same engine (`python -m twin.parts6.why_conv`). The conventional arm has no Gaussian process, so its runs repeat bit for bit on any machine; the rows with the checks as reported reproduce 4cd5c94's log, and those with thread 3's reproduce this rerun's.

## Why

**The print window comes late because the lab starts on a composition that cannot print, and its rules leave the composition alone most of the time.** The conventional lab starts every part at the specification midpoint of the design range. For the horn that is Cu 1.75 wt%, whose hot-cracking index is 0.80; the other five parts start at 0.00 to 0.23. At 0.80 no laser setting that densifies the coupon keeps the defect index under 0.12, so the window cannot open until copper comes down. It opens at Cu 0.35 wt%, two cuts of 0.7 wt% later, in 18 of 24 seeds. The rules read a bars set by its worst check. A density or defects verdict re-windows the laser at the same composition, and only an elongation verdict cuts copper (every one of the 46 cuts with the old checks and the 46 with tensile only followed one). Defects is the most common verdict, so the lab spends about 9 judgments of a bars set before D1 (8 with tensile only), most of them re-windowing a composition that cannot print. The other parts' starting compositions print a window at once, so their D1 is the time to make a lot and print a window: day 164 to 204 at the median seed.

**Tensile only brings D1 from day 658 to 441 because each judgment comes sooner, not because there are fewer of them.** With fatigue and conductivity checked, a bars set could not be judged until the outside fatigue lab (7 days to book, 10 to turn round) and the laser flash (5 and 10) were back. The median time from one judgment to the next before D1 was 52 days with those checks and is 28 with tensile only, over about the same number of judgments.

**Design-value failures rise for two reasons: the faster loop sends more candidates to design values, and without fatigue the screen lets weaker ones through.** With tensile only, the lab finishes 103 full bars sets in five years instead of 40 (median seed), passes 10 candidates through its screen instead of 5, and starts 5 qualification programs instead of 3. That makes 103 design-value checks across the 24 seeds instead of 63. In the twin, fatigue strength rises with yield, so the old fatigue check was a second look at yield. The candidates it let through had a median true fatigue margin of +0.071; the ones let through now sit at -0.017. Without that check, more candidates on the yield and elongation boundary get through: the true tensile, density and defects margin is below zero for 99 of the 103 candidates checked, against 54 of 63. So 95 checks fail instead of 51 (92% against 81%). About 79% of the rise (on a log scale) is the number of checks and the rest the rate. The three-bar screen misses these candidates because three bars understate the scatter. In the failed checks the screen's yield standard deviation was 4.9 MPa (5.8 with tensile only) against a true 9.3 (10.3), and twelve specimens show the real scatter.

**Nothing in the twin checks the horn's fatigue strength any more.** Thread 3 tests the horn in vibration at the part level (P6-T06). The twin judges G4 on the part's feature margin and on its tensile, density and defects margin, not on fatigue strength. Against the old 70 MPa stand-in, the conventional lab's candidates at G3 now have a median true fatigue margin of -0.017 (lowest -0.206). If P6-T06 is sensitive to fatigue strength, the twin is optimistic about P6's G4 under thread 3's checks, at least for the conventional lab.

| | as reported at 4cd5c94 (tensile, fatigue, conductivity) | thread 3's (tensile only; this rerun) |
|---|---|---|
| D1 print window, median day (seeds reaching) | 658 (23/24) | 441 (24/24) |
| bars-set judgments before D1 per seed, median (all seeds) | 9 (226) | 8 (215) |
| first judgment of a bars set, median day | 155 | 129 |
| days from one judgment to the next before D1, median (mean) | 52 (62) | 28 (40) |
| copper cuts before D1: seeds with 0 / 1 / 2 | 3 / 3 / 18 | 2 / 4 / 18 |
| first cut in copper, median day | 318 | 234 |
| days from the first copper cut to the second, median (seeds with both before D1) | 132 (18) | 92 (18) |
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
| all design-value checks: median true G3 margin (tensile, density, defects) | -0.027; below zero in 54 of 63 | -0.039; below zero in 99 of 103 |
| all design-value checks: true fatigue / conductivity margin at the candidate, median (lowest) | +0.071 (-0.029) / +0.122 (+0.084) | -0.017 (-0.206) / +0.133 (+0.076) |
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

