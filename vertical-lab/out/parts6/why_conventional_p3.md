# The conventional lab on the P3 fuel nozzle: a screen it no longer passes

**Simulated.** The conventional lab's 24 seeds of P3, traced with the truth and checks as at 4cd5c94 and as in this rerun (`python -m twin.parts6.why_conv`). With the old truth restored, D1 and D2 repeat 4cd5c94's log in 24 of 24 seeds; what follows the screen differs, because G1 now makes 10 lots where it made 5, so this trace stops at the screen.

## Why

Thread 3 tests the nozzle's fatigue at temperature (P3-M05) and its yield at 650 and 870 C (P3-M03). The twin now takes fatigue at 650 C as 0.90 of room temperature's and yield at 870 C as 0.36 of room temperature's (0.40 at 760 C before), all against the same 300 MPa: stand-in factors. At the conventional lab's starting composition (the specification midpoint) and handbook heat treatment, the best laser setting on a 21 x 21 x 21 grid had a fatigue allowable (mean less one standard deviation) +0.047 above the minimum, relative, at the median seed. It is now -0.058, so three bars pass the fatigue check only when their scatter flatters them. The lab's rules answer a fatigue verdict on cobalt-chrome by re-windowing the laser at the same composition and heat treatment (the rule that raises the heat treatment toward HIP is for Ti-6Al-4V and IN625), and a laser setting cannot lift the alloy's strength. Before the screen, 54% of its judgments are now fatigue verdicts, against 29% before. It passes the screen in 10 of 24 seeds, against 24, and in this rerun's benchmark it qualifies the part in 0 of 24. The optimizers can move composition and heat treatment, so they still find the smaller feasible region, later.

| | as reported at 4cd5c94 (fatigue at room temperature, yield at 760 C) | thread 3's (fatigue at 650 C, yield at 870 and 650 C; this rerun) |
|---|---|---|
| best laser setting at the start: true network margin, median seed | +0.128 | +0.015 |
| share of laser settings at the start that pass the truth, median seed | 15.4% | 3.5% |
| fatigue allowable margin (mean less one sd) at that setting, median seed (best on the grid) | +0.047 (+0.047) | -0.058 (-0.058) |
| D1 print window, median day (seeds) | 204 (24/24) | 204 (24/24) |
| judgments of a bars set before D2 (or in five years), by their worst check | defects 62, fatigue 25 | fatigue 313, defects 239, density 19, thermal 4 |
| D2 coupon screen, median day (seeds) | 372 (24/24) | not reached (10/24) |

