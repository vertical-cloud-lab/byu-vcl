# Round 7 of issue 591: GP-BO and SAASBO on BoTorch's own models, with failures handled

Draft, in progress. Everything here is simulated, in the digital twin. No ORC or batch jobs were started.
`claude/twin-round6` was not touched.

## 1. Why designs fail

`trace_row.py` reruns a paired row (round 6c, generous stock, `bench6.simulate`). At the end of the run it walks the
engine's own records design by design: every atomizer run, the powder made, each build's part at the bars' settings,
the test, and the lot and part truth. `failures.py` assigns each started design to the step that ended it. It names
a cause by counterfactual on the noise-free truth:

- **composition:** the same alloy also fails at the default settings (`policies.AL_PROC`);
- **settings:** it would not have failed at the defaults;
- **scatter:** the true part was sound and the measurement put it below the bar;
- **chance:** the atomizer's failure chance at the picked settings was no higher than at the defaults.

Automated lab, seed 0, one year: the same seed as the README's paired row (one seed each: a check).

| Step that ended it | Cause | random | old `gpbo` | `gpbo_ga` |
|---|---|---|---|---|
| powder: less than 30 g in the 20–63 µm cut | settings | 194 | 155 | (running) |
| print: density bar (bars part < 0.98) | settings | 52 | 39 | |
| print: density and cracks | composition | 22 | 30 | |
| atomizing (every run failed) | composition | 18 | 26 | |
| print: density | composition | 14 | 23 | |
| print: cracks (≥ 0.3 mm/mm²) | composition | 16 | 7 | |
| print: density | part scatter | 11 | 14 | |
| atomizing / powder | chance | 14 | 12 | |
| other | | 7 | 5 | |
| **failed / started** | | **348 / 404** | **311 / 475** | |
| results (scored) | | 49 | 162 | |

Where the failures sit (medians of the failed designs' settings):

- Powder failures are coarse powder: pour pressure 314–319 mbar and amplitude 0.54–0.56, against 180–288 mbar and
  0.82–0.95 for the designs that gave results.
- Atomizer failures come at 346–350 mbar, in the flooding term.
- Print failures are keyholing (57–66 designs) and lack of fusion (46–52) by the truth's own pore types, at a
  median 240–250 W and 520–590 mm/s.
- The share of a design's eight settings within 5 % of a bound is 0.11–0.18 for every outcome, results included. In
  these two planners the failures are **not** a boundary effect. They are a region inside the box: high pour
  pressure with low amplitude. `gpbo_ga`, with 80 % of its settings at a bound, is the case to check (its trace is
  still running).

**Cited basis or artifact?** The direction of every failure law has a source. Most of the sizes are assumed:

| Law (file) | Basis | Assumed |
|---|---|---|
| Droplet size, `physics.lang_d50_um` | Lang (1962): d = 0.34 (8πσ/ρf²)^(1/3), about 62 µm for Al at 40 kHz | – |
| Coarsening with pour pressure and amplitude, `physics.atomize` | Direction: more flow or less amplitude gives coarser droplets (ultrasonic atomization literature) | All three coefficients (1.55, 0.55, 0.45). **This drives most powder failures.** |
| Run failure: cold melt | "the Oct 8 Al 6063 run dripped" (the lab's own run) | The logistic's centre and width (70 K, 14 K) |
| Run failure: flooding above 340 mbar | none | All of it |
| Usable fraction falls at low superheat | none | All of it |
| LPBF porosity: lack of fusion (h/W)² + (t/D)², keyholing by normalised enthalpy against πT_b/T_m (`truth_al`) | Tang, Pistorius and Beuth (2017); King et al. (2014) | The coefficients |
| Part scatter doubles at a setting's limit (round 6c `hetero`) | Direction: LPBF process maps (spread grows at the window's edges) | The size (twice at a limit); the lab's runs (DAL PR 286) span only the middle |
| Scatter of a part taken from **its design's first registered settings**, not its own (round 6c) | – | **An artifact.** `a7.edge` fixes it behind a switch |

The twin's failures at the limits are therefore partly assumed. Above all, the powder yield at high pour pressure and
low amplitude rests on unsourced coefficients. Calibrating them against the lab's atomizer runs (DAL PR 286 spans only
the middle of the window) is the measurement that would settle it. Until then, a planner that learns to avoid the
region is learning the twin's assumption.

## 2. `gpbo7`: models of what the lab measures

[`twin/opt/bo7.py`](../../../../../twin/opt/bo7.py):

- One `SingleTaskGP` per measured quantity in a `ModelListGP`: yield strength, log elongation, log porosity
  (1 − the reported density) and log crack density. Copper adds the log corrosion rate.
- Each model is trained on the planner's own noisy readings of every part that has one. Inputs are the composition,
  the lot's atomizer settings and the part's own print or deposit settings.
- The planner's utility is a `GenericMCObjective` on posterior samples.
- The density bar and the crack-free rule are `constraints=` of `qLogNoisyExpectedImprovement`.
- Designs in flight are `X_pending` (`incremental=True`). The baseline and pending points are pruned together with
  `prune_inferior_points`.
- "Could it be made" is a GP classifier (`SingleTaskVariationalGP` + `BernoulliLikelihood`) on every lot, made or not.
- The acquisition is log qLogNEI + log P(made) − log cost.
- Failures with no measurement train the classifier only. A build that missed the density gate is a row of the
  density and crack models, but not of strength.
- The mineral-burden cap is an exact linear limit of the search.

Hand-written pieces, one line each:

- the cost line (`acqopt.CostModel`): the twin's prices, not a library's;
- the copper long-term-rate fit (`cu_rate_inf`): two unknowns of the lab's film law, solved with `scipy.optimize.lsq_linear`;
- the data routing (`data_al`, `data_cu`): the twin's records.

**The conventional planner no longer sees only zeros.** In round 6 it held three results, all scored 0, and
`gpbo_ga` never left the old start. `gpbo7` on day 203 had 3 tests, all 0, but 20 density rows. Its log NEI ranged
from −2.6 to −3.8 rather than flat, and it predicted 272–278 MPa (sd 83–94 MPa) at its picks.

## 3–8

To come: SAASBO, the search comparison, fit cost, copper's objective, the audit switches, and the paired check.
Interim numbers are in the tracking comment on PR 604.
