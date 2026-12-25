# Round 8 of issue 591: what stood between `gpbo7` and the full rerun

Everything here is simulated, in the digital twin. No ORC or batch jobs were started, and `claude/twin-round6` was not
touched. Engine fixes went first, in small commits, each behind an `a7` switch that is off unless given; `bo7.py`'s
interfaces did not change (new switches are optional arguments and class attributes whose defaults keep the old
behaviour).

## Results first: does `gpbo7` still beat random search and filtered random search?

**On the best alloy tested in the automated lab, yes, on every paired seed.** On aluminum, `gpbo7`'s best alloy beat:

- random search's by **+0.18** in true utility (+0.10, +0.30, +0.14 on seeds 0, 2 and 3);
- filtered random search's by **+0.05** (+0.085, +0.049, +0.029);
- old `gpbo`'s by +0.22.

Most of the gap to random search is avoiding failures. Filtered random search, which is random search behind
`gpbo7`'s own "made", porosity and crack models, recovers +0.125 of the +0.18 on the same seeds. `gpbo7` gets the
remaining +0.05 by choosing better alloys, and it wins that part on every seed.

**On copper, no better than old `gpbo`.** `gpbo7` found a copper alloy that passes the truth's rules on 2 of 3 seeds
(0.28 and 0.73). The 0.28 on seed 2 is the same alloy old `gpbo` found, from the start the two share. Old `gpbo` found
one on 3 of 4 seeds (0.62, 0.28, 0.70). Random and filtered random search found none on any of their 8 runs.

**On the alloy each arm would recommend, the margin is not reliable.** The one rule for every arm is fooled by noise
(section 4). At day 365 the recommended aluminum alloy scored 0 in truth on:

- `gpbo7`: 2 of 3 seeds;
- filtered random search: 4 of 4;
- random search: 2 of 4;
- old `gpbo`: none of 4.

In each of these runs the arm's own models rated the alloy 0.64 to 0.84. Averaged over days 270 to 365, `gpbo7`'s
recommendation is ahead of random search by +0.41 (2 of 3 seeds) and of filtered random search by +0.41 (3 of 3), but
the spread across seeds is wide.

**In the conventional lab (seeds 0 and 1) `gpbo7` leads by more on aluminum and trails on copper.**

- **Aluminum, best alloy tested:** `gpbo7` 0.77, filtered random 0.58, old `gpbo` 0.09 and random 0.00. Random search tested only 11 alloys a year there, and none passed. `gpbo7` is ahead of each arm on both seeds: by +0.18 over filtered random search, +0.68 over old `gpbo` and +0.77 over random search.
- **Copper:** every arm tests 0 to 3 alloys a year. Random search and filtered random search each found one passing alloy on seed 1 (0.42 and 0.38). `gpbo7`, which tested 0 and 2, found none.

One simulated year. Every `a7` switch was on, so the same object gets the same draws in every arm. Seeds and runs:

- automated lab: seeds 0 to 3 for every arm except `gpbo7`, whose seed 1 was stopped for time at day 286
  (section 7);
- conventional lab: seeds 0 and 1.

Values are true utilities from the twin's truth, which no planner sees; ± is the sd over seeds.

| Automated lab, aluminum | Seeds | Best alloy tested | `gpbo7` minus this arm, best tested (ahead / seeds) | Recommended, day 365 | Recommended, days 270–365 | Alloys tested | Failed designs per alloy tested | CPU-h a run |
|---|---|---|---|---|---|---|---|---|
| `gpbo7` | 3 | 0.843 ± 0.009 | – | 0.270 | 0.658 | 383 ± 19 | 0.27 ± 0.08 | 1.84 |
| filtered random | 4 | 0.788 ± 0.021 | +0.054 (3 / 3) | 0.000 | 0.186 | 332 ± 52 | 0.52 ± 0.08 | 0.55 |
| old `gpbo` | 4 | 0.627 ± 0.079 | +0.217 (3 / 3) | 0.583 | 0.573 | 252 ± 91 | 1.13 ± 0.46 | 0.24 |
| random | 4 | 0.686 ± 0.101 | +0.179 (3 / 3) | 0.341 | 0.327 | 70 ± 21 | 7.09 ± 0.99 | 0.24 |

**Cost of a seed-year in the automated lab:** `gpbo7` 1.84 CPU-h, against 0.24 for random search, 0.24 for old
`gpbo` and 0.55 for filtered random search. Projected to five years at 16 seeds, `gpbo7` needs about 1,700 CPU-h, or
about 1,200 with warm-started picks (section 7).

## 1. The engine's shared id counter: `a7.ids` and `a7.keyed`

Issue 592 found that the HPC stream and the lab drew design ids from one counter, and that the engine's random draws
were sequential: two planners at the same seed met different luck as soon as they did anything differently, and the
stream's scale changed the lab's ids. Two switches fix it ([935c9fa](https://github.com/vertical-cloud-lab/byu-vcl/commit/935c9fa),
[b3d565b](https://github.com/vertical-cloud-lab/byu-vcl/commit/b3d565b)):

- **`a7.ids`**: the HPC stream numbers its designs on its own counter (from 1,000,000,000) and keeps its own index of
  them. The lab looks up and registers designs only in its own index, so a composition the stream calculated first
  still takes the lab's next id when the lab makes it. (A first version shared the index: copper's sparse
  compositions, already drawn by the 64x stream, then took no lab id, and the lab's ids shifted from day 63. The
  event logs below found it.)
- **`a7.keyed`** ([`twin/keyed7.py`](../../../../../twin/keyed7.py)): every engine draw is keyed to the object it is
  about. During an action, every generator the engine draws from (the campaign's four and the facility's and market's)
  is swapped for one seeded by the run's seed and the action's key: its kind, the content of its target (a lot or part
  by the action that made it, a design by its composition to 0.001 wt % and its settings), its other inputs, and how
  many times the same action was taken before. A result is keyed by its action, an order by the item and how many
  orders of it came before, a provenance visit by its station, stage work by its day. Draws outside every key are
  counted (`keyed7.loose`), and a 365-day run makes none.

Checks (tests in [`twin/tests/test_round8.py`](../../../../../twin/tests/test_round8.py)):

- **Off, nothing changes.** Random search, 365 days at 1x, gives the same lots, builds, tests and deposits as the
  code before round 8 (fingerprints `f1a11c509ddc07a3` aluminum, `2bd199cd3d525147` copper, at e218c76 and here).
- **On, the stream's scale no longer matters.** Random search's event log is identical at 1x and 64x stream: every
  submit and release over 240 days (9,728 events). The 200-day fingerprint test
  (`test_a7_random_search_is_the_same_campaign_at_1x_and_64x_stream`, `TWIN_SLOW=1`, 5 minutes) passes.
- **The same design gets the same draws from two planners.** Random search and old `gpbo` at the same seed submit
  the same design at the same hour after different histories: the lot's draws are equal with `a7.keyed`, different
  without; a repeat lot of the same design draws differently.

The round 8 runs use `a7=edge,lots,targets,ids,keyed,routes`.

## 2. The stalled copper deposits: an engine bug, fixed by `a7.routes`

`gpbo7` built 4 large copper deposits in the year on seed 0 of round 7's paired check; old `gpbo` built 41 on the
same seed. Tracing the 16 designs that passed the small screen and never got a large deposit
([`item2/`](item2/): `waiting.py`, `probe_queue.py`):

- They passed the small screen on days 314–332, and each still had at least 1,182 g of powder. They were not short of
  powder and not refused by money.
- Every one was refused by round 6b's queue rule as "capacity": 20,764 refusals in the run, against 0 for old `gpbo`
  on the same seed and 13 for `gpbo7` on seed 3.
- The rule (`Campaign6b.gate_ok`) judged the wait on the route a kind of action **had taken before**
  (`_kind_st["large_ded"]`). For copper's large deposits that record still held Mines' X2 after the in-house MX-Lab
  came online on day 312.9. Mines' X2 opens one session every 52 days, and a floor-rule redo kept its wait above 28
  days, so the rule turned away every large deposit — including those the idle in-house MX-Lab would have made. The
  MX-Lab sat idle from day 332.
- `gpbo7` was hit and old `gpbo` was not because of timing: `gpbo7` had a Mines deposit booked across the MX-Lab's
  start, and old `gpbo` did not.

**Verdict: the engine, not the planner and not a real resource limit.** Two planner habits made it worse, in old
`gpbo` as much as in `gpbo7`: refused steps go back to the front of the to-do list (`policies3.py:153`) and a call takes
at most 24 of them (`bo7.py`), so after day 331 no new copper design was proposed; and refused top-ups are dropped
(`policies3.py:148-152`), which hit 2 designs. Both are left as they are, so that old rows stay reproducible.

**Fix** ([b3d565b](https://github.com/vertical-cloud-lab/byu-vcl/commit/b3d565b)): `a7.routes` keys the rule's record
by the route the action takes now (its gating role, `Campaign6c._queue_key`), not by the kind alone. Tests in
[`twin/tests/test_round8_routes.py`](../../../../../twin/tests/test_round8_routes.py): without the switch the old
rule refuses large deposits at an idle in-house MX-Lab; with it they go in house while Mines is booked out; the rule
still guards the route taken.

## 3. The search late in the year

At round 7's day 214 and day 270 points (rebuilt from the paired run's trace: [`search/frozen.py`](search/frozen.py),
matching the decision log's rows, designs and lots exactly), 8 search seeds each, log acquisition on the exact
acquisition and true utility of the pick from the twin's truth ([`search/search.md`](search/search.md)):

| Search | Day 214: log acq. (s) | Day 270: log acq. (s) | Day 270: spread | Day 270: true utility, picks > 0 |
|---|---|---|---|---|
| round 7's `gpbo7`: GA 64 x 25 + 40-step polish | −10.694 (1.5) | −12.24 (2.4) | 1.06 | 0.32, 4/8 |
| (a) the polish budget restored (4 element sets x 4 starts x 150 steps) | −10.715 (13.7) | −12.10 (16.2) | 1.26 | 0.37, 4/8 |
| (b) best of 2 GAs of 136–280 generations + polish | −10.652 (13.4) | −10.97 (16.0) | 0.77 | 0.57, 6/8 |
| (c) pymoo's `MixedVariableGA` + the same polish | −10.915 (14.7) | −12.31 (13.1) | 1.77 | 0.43, 6/8 |
| GA 64 x 50 + 40-step polish | −10.669 (2.0) | −11.60 (3.4) | 1.48 | 0.43, 5/8 |
| GA 64 x 100 + 40-step polish | −10.662 (2.7) | −11.35 (5.3) | 1.32 | 0.36, 4/8 |
| **GA 64 x 50, no polish (`gpbo7` from round 8)** | **−10.691 (1.1)** | **−11.90 (2.6)** | 1.96 | 0.42, 5/8 |
| GA 64 x 100, no polish | −10.671 (2.1) | −11.41 (5.0) | 1.34 | 0.35, 4/8 |

- **Restoring the polish budget buys nothing** at 7–9 times the time, and pymoo's `MixedVariableGA` came last at both
  points.
- **The GA's length is the lever.** The 40-step polish adds 0.3 after 25 or 50 generations and costs as much as 25
  more generations, which add 0.64; after 100 generations it adds 0.05.
- **Kept: the simpler search.** `gpbo7` now runs one GA of 64 x 50 with no polish
  ([574708d](https://github.com/vertical-cloud-lab/byu-vcl/commit/574708d)). At day 214 it equals round 7's search
  (−10.691 against −10.694) in less time; at day 270 it is 0.34 better at the same time (2.6 s against 2.4 s).
  Best-of-2 at large budgets did best (−10.97) but at 6 times the time.
- **The spread between seeds remains**: 1–2 in log acquisition at day 270 for every search, including best-of-2
  (0.77); at day 214, 0.06 for any GA of 50 or more generations.
- **It changes the true utility of the picks at day 270, not at day 214.** At day 214 every pick of every search is
  below the density bar in the truth (true utility 0). At day 270, the picks scoring above −11.2 were feasible in 25 of
  27 cases (mean true utility 0.68; all 10 above −10.8 scored 0.77, just under T1 = 0.772); below −11.2, in 25 of 53
  (mean 0.31). Between searches the means are within noise at 8 seeds.

- **A search's later picks can start from the last population** (item 7's cost cut, below): at the day 214, 270 and
  330 points, warm-started second and third picks with 25 generations score the same or better than fresh 50-generation
  GAs at half their CPU ([`warm/warm8.md`](warm/warm8.md)).

## 4. What gets reported: the recommended alloy

Every arm, random search included, now reports beside the best alloy it tested the true utility of the alloy it would
recommend, by one rule for all arms ([b703c21](https://github.com/vertical-cloud-lab/byu-vcl/commit/b703c21),
`bo7.recommend`; [`run8.py`](run8.py)'s hook at days 120, 150, ..., 330 and 365): the largest posterior mean of the
utility, constraints included (the mean over 512 QMC draws of the utility times every constraint met), under the same
models (`bo7.Fit`, a MAP `SingleTaskGP` per measured quantity, refitted on the day) fitted to that arm's own data, over
the new alloys it has tested. The hook saves and restores every random state and is timed apart, so it changes
nothing in the run.

**In the paired year** ([`paired/paired8.md`](paired/paired8.md), "The recommended alloy"; [`rec8.png`](paired/rec8.png)).
The table gives the mean true utility over seeds, as recommended / best tested, at four of the nine dates:

| Lab, campaign | Planner | Seeds | day 210 | day 270 | day 330 | day 365 |
|---|---|---|---|---|---|---|
| automated lab, aluminum | `gpbo7` | 3 | 0.42 / 0.63 | 0.77 / 0.81 | 0.79 / 0.82 | 0.27 / 0.84 |
| automated lab, aluminum | filtered random | 4 | 0.18 / 0.18 | 0.37 / 0.74 | 0.18 / 0.75 | 0.00 / 0.79 |
| automated lab, aluminum | old `gpbo` | 4 | 0.31 / 0.32 | 0.55 / 0.59 | 0.59 / 0.63 | 0.58 / 0.63 |
| automated lab, aluminum | random | 4 | 0.13 / 0.56 | 0.29 / 0.64 | 0.34 / 0.69 | 0.34 / 0.69 |
| automated lab, copper | `gpbo7` | 3 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.24 | 0.17 / 0.34 |
| automated lab, copper | filtered random | 4 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| automated lab, copper | old `gpbo` | 4 | 0.00 / 0.00 | 0.04 / 0.04 | 0.16 / 0.26 | 0.32 / 0.40 |
| automated lab, copper | random | 4 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| conventional lab, aluminum | `gpbo7` | 2 | 0.34 / 0.61 | 0.34 / 0.73 | 0.36 / 0.76 | 0.36 / 0.77 |
| conventional lab, aluminum | filtered random | 2 | 0.00 / 0.21 | 0.00 / 0.33 | 0.00 / 0.33 | 0.00 / 0.58 |
| conventional lab, aluminum | old `gpbo` | 2 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.07 | 0.00 / 0.09 |
| conventional lab, aluminum | random | 2 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |

![The recommended alloy and the best tested, by arm](paired/rec8.png)

**The rule is often fooled by noise.**

- **How often.** At day 365 the recommended aluminum alloy had a true utility of 0 in:
  - `gpbo7`: 2 of 3 seeds;
  - filtered random search: 4 of 4;
  - random search: 2 of 4;
  - old `gpbo`: none of 4.

  In each of these runs the arm's own models rated the alloy 0.64 to 0.84 (posterior mean, constraints included), so
  the models judged it feasible.
- **Why (likely).** The truth scores a tested alloy 0 unless the printed part reaches 99.5 % density, is crack-free
  and stays under the mineral-burden cap. Every one of these alloys had a single test, and the models rated it as
  passing. Among hundreds of tested alloys with near-equal posteriors, the largest posterior mean goes to the one
  whose readings were luckiest: the winner's curse.
- **The models make it worse.** On new designs they are overconfident (section 6: z sd about 1.45), so a design that
  passed on one build is rated as more likely feasible than it is.
- **Which arms.** `gpbo7` and filtered random search, which both aim at alloys the models expect to pass, tested 270
  to 400 alloys in the year; random search tested 50 to 100.
- **In the automated lab old `gpbo` was never fooled,** though it tested 160 to 360. Its recommendations scored 0.50 to 0.63 at day 365,
  within 0.08 of its best tested. So the number tested alone doesn't explain it. Where an arm's alloys sit relative to
  the bar probably does, but that wasn't checked alloy by alloy.
- **One date is fragile.** `gpbo7`'s recommendation was within 0.05 of its best tested from day 270 to day 330, then
  fell to 0 at day 365 on two seeds, each time to an alloy with a single test. Averaged over days 270 to 365, the paired
  differences are steadier (section 7). They are still wide.

**For the rerun:** keep this rule as the common yardstick, but add a guard on the recommendation and report both. Two
options:

- recommend by a low quantile of the posterior utility (for example its 10th percentile) instead of its mean;
- confirm the top three with a repeat build before naming one.

Either way the model's overconfidence on new designs needs fixing first (section 6). Neither guard was run here.

## 5. Where the gain comes from

**At frozen points** ([`ablate/ablate.md`](ablate/ablate.md); switches on `bo7.Acq`, off by default:
`use_made=False`, `constraints=False`, `models={bo7.SCORE: m}`, `incumbent="best_f"`). Round 7's paired run, seed 0,
aluminum, days 214, 270 and 330, 8 search seeds each, gpbo7's search; each pick scored by its own true utility and by
whether the truth's atomizer makes its lots:

| Variant | Picks | True utility, mean | Feasible in truth | Lots made in truth | Paired with gpbo7: change, better / worse | CPU s a search |
|---|---|---|---|---|---|---|
| `gpbo7` as it is | 24 | 0.138 | 5/24 | 0.99 | – | 4.8 |
| (a) no "made" classifier | 24 | 0.180 | 6/24 | 0.49 | +0.042, 5 / 2 | 5.0 |
| (b) no density or crack constraints | 24 | 0.254 | 8/24 | 1.00 | +0.116, 8 / 5 | 5.2 |
| (c) one GP of the score, no quantity models | 24 | 0.517 | 18/24 | 1.00 | +0.379, 18 / 1 | 1.5 |
| (c′) the same, tested builds only | 24 | 0.312 | 11/24 | 0.98 | +0.173, 8 / 3 | 1.6 |
| (d) qLogEI at the best observed utility | 24 | 0.360 | 12/24 | 1.00 | +0.221, 11 / 3 | 2.7 |

- **The "made" classifier keeps lots being made**, not alloys good: without it the picks move to high pour pressure
  and low amplitude, and the truth makes none of their lots at day 214 and 54 % at day 330.
- **The density constraint cuts both ways.** At day 270 it is decisive (without it all 8 picks are infeasible in the
  truth: Fe-Mn at slow scans, where the strength model overshoots by about 250 MPa); at day 214 it hurt, because the
  porosity model (31 builds) had the trend backwards at the fastest scans.
- **One GP of the score picked feasible alloys most often** (18 of 24) at a third of the CPU; it needs the zero rows
  (builds that missed the bar) early on.
- **qLogEI at the best observed** was worse at day 270 and much better at day 330, where every `gpbo7` pick had only a
  5–15 % predicted chance of meeting the density bar.
- **Caveat.** A pick's own true utility is not what expected improvement maximizes, and these are three points of one
  run. `gpbo7`'s full acquisition picked the fewest feasible designs (5 of 24; none at days 214 and 330). This is a
  reason to run (c) and (d) as planners in the paired setting, not a verdict on them.

**In campaigns:** filtered random search (random search behind `gpbo7`'s own "made", porosity and crack models, each
P >= 0.5) runs in the paired year beside plain random search (section 7). The gap between the two is what avoiding
failures is worth; the gap between filtered random search and `gpbo7` is what choosing better alloys is worth.

**In the paired year** (automated lab, aluminum; [`paired/paired8.md`](paired/paired8.md)):

| Automated lab, aluminum | Seeds | Best true utility | New alloys tested | Failed designs per alloy tested | Powder lots per alloy tested |
|---|---|---|---|---|---|
| random | 4 | 0.686 ± 0.101 | 70 ± 21 | 7.09 ± 0.99 | 8.10 ± 0.99 |
| filtered random | 4 | 0.788 ± 0.021 | 332 ± 52 | 0.52 ± 0.08 | 1.53 ± 0.08 |
| `gpbo7` | 3 | 0.843 ± 0.009 | 383 ± 19 | 0.27 ± 0.08 | 1.28 ± 0.08 |

- **Avoiding failures is most of `gpbo7`'s gain over random search.** Filtered random search cuts failed designs per
  alloy tested from 7.1 to 0.52 (`gpbo7`: 0.27). The same lab and money then test 4.7 times as many alloys (332
  against 70). Its best alloy beats random search's on all 4 seeds, by +0.10 on average (+0.02 to +0.25).
- **Choosing better alloys is the rest, and it is consistent.** With about as many alloys tested and a similar failure
  rate, `gpbo7` is +0.054 above filtered random search, ahead on all 3 paired seeds. On those seeds, `gpbo7`'s +0.179
  over random search splits into +0.125 from avoiding failures and +0.054 from choosing better alloys.
- **Seed 2 weighs heavily.** There random search's best was only 0.54. Leaving seed 2 out, the split is closer to
  half and half: +0.064 and +0.057.
- **Copper:** filtered random search tested 32 copper alloys a run on average and found none that pass the truth's
  rules. Copper's true utility is 0 unless density and cracks pass and the corrosion rate is under three times the
  reference, with strength, elongation and nickel content in range. The filters screen only for being made, porosity
  and cracks.
- **Old `gpbo`'s settings**, by contrast, avoid only some failures (1.13 failed designs per alloy tested). Its best
  aluminum alloy is below random search's on 3 of 4 seeds and level on the fourth (−0.06 on average).

## 6. Calibration and the copper reference

[`calib/calib.md`](calib/calib.md): round 7's paired run (seed 0) replayed at its own 254 decision days, refitting
porosity at 10 % and at 5 % growth (the replay at 10 % refitted, conditioned or held at exactly the run's decisions):

| Porosity, mean over 238 decisions | 10 % | 5 % |
|---|---|---|
| Leave-one-out z sd | 1.04 | 0.99 |
| Leave-one-out coverage, 68 % / 95 % | 0.73 / 0.93 | 0.75 / 0.94 |
| Leave-one-out log predictive density | −1.34 | −1.30 |
| The next 30 days' rows: log predictive density | −2.25 | −2.14 |
| Refits in the year (fit CPU s) | 32 (53) | 57 (91) |

- **5 % helps a little, and only while the model is small** (to about 250 rows, day 300 here); after that the two
  differ by less than 0.02. It is a switch, off by default: `bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}`.
- **Leave-one-family-out parity** (a family is an alloy's element set; 171 families in 480 rows) is calibrated at
  either growth from day 240: z sd 0.86–1.03, R² 0.47–0.61.
- **The real miscalibration is on new designs**: on the rows the next 30 days bring (the planner's own picks), z sd is
  1.44–1.46 and 95 % coverage only 0.82–0.83, at either growth and for a refit on the day. A model problem, not a
  refit-schedule problem. Crack density gains nothing from 5 %.
- **Copper's 6.65 µm/yr has no published counterpart with an uncertainty.** It is the twin's own assumed long-run rate
  of its film model for wrought C71500. Published C71500 seawater rates have no stated uncertainty and other time
  scales: 12.7 µm/yr after 6 months (Reinhart 1969, NCEL TN-1023), 20 µm/yr after 1 year in flowing water (Tuthill
  1987, *Materials Performance* 26(9)), 0.8–2.0 µm/yr after 14 years (Efird and Anderson 1975, *Materials Performance*
  14(11)). Using one would change the objective, not source it, so no constant was added. Measuring a reference
  coupon needs a new engine action (immersion works only on the campaign's own large deposits); `calib.md` sets out
  what it takes. Not built.

## 7. The paired year, and the cost

**What ran** ([`run8.py`](run8.py), [`queue8.py`](queue8.py); every log in [`paired/logs/`](paired/logs/)):

- **Length and labs:** one simulated year (365 days) of both campaigns, aluminum and copper, run together as in the
  lab, in the automated lab (`vertical`, the parallel plan) and the conventional lab.
- **Engine:** every `a7` switch on (`edge`, `lots`, `targets`, `ids`, `keyed`, `routes`). The HPC stream ran at 64x on
  its own ids, and every engine draw was keyed to its object, so two arms at the same seed face the same luck for the
  same design.
- **Arms:**
  - `gpbo7` as changed in this round (GA 64 × 50 with no polish; `WARM_GENS` and the liquidus cap off);
  - old `gpbo`;
  - filtered random search;
  - random search.
- **Seeds:** 0–3 in the automated lab, 0–1 in the conventional lab.
- **How:** one thread a run (`OMP`, `OpenBLAS` and `MKL` at 1 thread) under a 3.5 GB memory cap, at most four at a time
  on this 4-vCPU runner. All runs came from a frozen worktree of
  [04ae6f8](https://github.com/vertical-cloud-lab/byu-vcl/commit/04ae6f8), whose `twin/` equals 574708d's, and every
  row records a clean tree.
- **A false start, kept in the logs:** the first start, at 16:33 UTC, ran every job with four BLAS threads. It
  oversubscribed the machine and was restarted at 16:53 ([`paired/logs/aborted_threads/`](paired/logs/aborted_threads/)).

**Stopped for time:** `gpbo7`, automated lab, seed 1, at day 286 (19:05 UTC). By then it had tested 339 aluminum
alloys, more than any other seed, and its searches were taking about 230 s of CPU per simulated day. The rest of the
year would have needed about 6 more hours. It is left out of the means and the pairs. Its partial record (measured
best 0.946, 213 searches) is in `paired8.md` and [`paired/logs/stopped.json`](paired/logs/stopped.json).

| Lab | Campaign | Planner | Seeds | Best true utility | New alloys tested | Failed designs per alloy tested | Powder lots per alloy tested | T1 hits (own seed's) | CPU-h a run (hook apart) |
|---|---|---|---|---|---|---|---|---|---|
| automated lab | aluminum | `gpbo7` | 3 | 0.843 ± 0.009 | 383 ± 19 | 0.27 ± 0.08 | 1.28 ± 0.08 | 3 of 3 | 1.84 |
| automated lab | aluminum | filtered random | 4 | 0.788 ± 0.021 | 332 ± 52 | 0.52 ± 0.08 | 1.53 ± 0.08 | 2 of 4 | 0.55 |
| automated lab | aluminum | old `gpbo` | 4 | 0.627 ± 0.079 | 252 ± 91 | 1.13 ± 0.46 | 2.15 ± 0.45 | 0 of 4 | 0.24 |
| automated lab | aluminum | random | 4 | 0.686 ± 0.101 | 70 ± 21 | 7.09 ± 0.99 | 8.10 ± 0.99 | 1 of 4 | 0.24 |
| automated lab | copper | `gpbo7` | 3 | 0.339 ± 0.371 | 18 ± 25 | 2.93 ± 2.85 | 11.04 ± 8.49 | 1 of 3 | 1.84 |
| automated lab | copper | filtered random | 4 | 0.000 ± 0.000 | 32 ± 26 | 2.67 ± 4.89 | 18.74 ± 32.85 | 0 of 4 | 0.55 |
| automated lab | copper | old `gpbo` | 4 | 0.401 ± 0.324 | 20 ± 18 | 1.98 ± 1.48 | 9.98 ± 11.32 | 2 of 4 | 0.24 |
| automated lab | copper | random | 4 | 0.000 ± 0.000 | 20 ± 18 | 2.58 ± 3.29 | 9.26 ± 10.72 | 0 of 4 | 0.24 |
| conventional lab | aluminum | `gpbo7` | 2 | 0.767 ± 0.025 | 60 ± 1 | 0.59 ± 0.14 | 1.72 ± 0.11 | 2 of 2 | 0.40 |
| conventional lab | aluminum | filtered random | 2 | 0.583 ± 0.116 | 31 ± 4 | 2.22 ± 0.65 | 3.39 ± 0.71 | 0 of 2 | 0.27 |
| conventional lab | aluminum | old `gpbo` | 2 | 0.088 ± 0.124 | 24 ± 8 | 3.54 ± 1.28 | 4.71 ± 1.43 | 0 of 2 | 0.18 |
| conventional lab | aluminum | random | 2 | 0.000 ± 0.000 | 11 ± 1 | 8.42 ± 0.82 | 9.47 ± 0.90 | 0 of 2 | 0.20 |
| conventional lab | copper | `gpbo7` | 2 | 0.000 ± 0.000 | 1 ± 1 | 3.50 | 9.50 | 0 of 2 | 0.40 |
| conventional lab | copper | filtered random | 2 | 0.191 ± 0.270 | 2 ± 1 | 4.67 ± 1.89 | 14.50 ± 9.19 | 0 of 2 | 0.27 |
| conventional lab | copper | old `gpbo` | 2 | 0.000 ± 0.000 | 2 ± 2 | 2.33 | 6.67 | 0 of 2 | 0.18 |
| conventional lab | copper | random | 2 | 0.211 ± 0.298 | 2 ± 1 | 5.17 ± 4.01 | 13.50 ± 9.19 | 0 of 2 | 0.20 |

**Paired differences** (same lab, campaign and seed; true utility; the full table, with old `gpbo` and every measure,
is in [`paired/paired8.md`](paired/paired8.md)):

| Lab | Campaign | Comparison | Best tested: mean (ahead / seeds) | Per seed | Recommended, days 270–365: mean (ahead / seeds) |
|---|---|---|---|---|---|
| automated lab | aluminum | `gpbo7` − random | +0.179 (3 / 3) | +0.102, +0.296, +0.139 | +0.410 (2 / 3) |
| automated lab | aluminum | `gpbo7` − filtered random | +0.054 (3 / 3) | +0.085, +0.049, +0.029 | +0.411 (3 / 3) |
| automated lab | aluminum | filtered random − random | +0.102 (4 / 4) | +0.017, +0.034, +0.247, +0.111 | -0.142 (2 / 4) |
| automated lab | aluminum | `gpbo7` − old `gpbo` | +0.217 (3 / 3) | +0.196, +0.315, +0.139 | +0.089 (2 / 3) |
| automated lab | aluminum | old `gpbo` − random | -0.059 (0 / 4) | -0.094, -0.122, -0.018, -0.000 | +0.245 (4 / 4) |
| automated lab | copper | `gpbo7` − random | +0.339 (2 / 3) | +0.000, +0.281, +0.735 | +0.044 (1 / 3) |
| automated lab | copper | `gpbo7` − filtered random | +0.339 (2 / 3) | +0.000, +0.281, +0.735 | +0.044 (1 / 3) |
| automated lab | copper | filtered random − random | +0.000 (0 / 4) | +0.000, +0.000, +0.000, +0.000 | +0.000 (0 / 4) |
| automated lab | copper | `gpbo7` − old `gpbo` | +0.010 (1 / 3) | +0.000, +0.000, +0.030 | -0.079 (0 / 3) |
| automated lab | copper | old `gpbo` − random | +0.401 (3 / 4) | +0.000, +0.618, +0.281, +0.704 | +0.128 (2 / 4) |
| conventional lab | aluminum | `gpbo7` − random | +0.767 (2 / 2) | +0.784, +0.749 | +0.357 (1 / 2) |
| conventional lab | aluminum | `gpbo7` − filtered random | +0.183 (2 / 2) | +0.119, +0.248 | +0.357 (1 / 2) |
| conventional lab | aluminum | filtered random − random | +0.583 (2 / 2) | +0.665, +0.502 | +0.000 (0 / 2) |
| conventional lab | aluminum | `gpbo7` − old `gpbo` | +0.679 (2 / 2) | +0.784, +0.574 | +0.357 (1 / 2) |
| conventional lab | aluminum | old `gpbo` − random | +0.088 (1 / 2) | +0.000, +0.176 | +0.000 (0 / 2) |
| conventional lab | copper | `gpbo7` − random | -0.211 (0 / 2) | +0.000, -0.421 | -0.053 (0 / 2) |
| conventional lab | copper | `gpbo7` − filtered random | -0.191 (0 / 2) | +0.000, -0.382 | +0.000 (0 / 2) |
| conventional lab | copper | filtered random − random | -0.019 (0 / 2) | +0.000, -0.039 | -0.053 (0 / 2) |
| conventional lab | copper | `gpbo7` − old `gpbo` | +0.000 (0 / 2) | +0.000, +0.000 | +0.000 (0 / 2) |
| conventional lab | copper | old `gpbo` − random | -0.211 (0 / 2) | +0.000, -0.421 | -0.053 (0 / 2) |

![Paired check, aluminum](paired/paired8.png)

![Paired check, copper](paired/paired8_cu.png)

- **`gpbo7` against random search, aluminum:** +0.179 on the best tested, ahead on all 3 paired seeds. `gpbo7`
  reached its own seed's T1 on 3 of 3 seeds; random search reached it on 1 of 4.
- **Failures:** `gpbo7`'s failure rate is 0.27 failed designs per alloy tested, against random search's
  7.1. It tests 5.5 times as many alloys in the same year (383 against 70).
- **Old `gpbo`:** below random search on aluminum (−0.06 on average, behind or level on all 4 seeds), though it
  tests 3.6 times as many alloys (252 against 70) at 1.13 failed designs per alloy tested. `gpbo7` beats it by +0.22,
  on all 3 paired seeds.
- **Copper:** `gpbo7` found a copper alloy that passes the truth's rules on 2 of 3 seeds. The first, 0.28 on seed 2,
  is the alloy old `gpbo` also found, from the start the two share. The second, 0.73 on seed 3, came from its own
  searches between days 300 and 330. Old `gpbo` found one on 3 of 4 seeds (0.62, 0.28, 0.70). Random and filtered
  random search found none on any of their 8 runs, though they tested 20 and 32 copper alloys a run.
- **Conventional lab:** seeds 0 and 1.
  - Aluminum, best alloy tested: `gpbo7` 0.767 ± 0.025, filtered random 0.583 ± 0.116, old `gpbo` 0.088 ± 0.124 and random 0.000. Random search tested 11 alloys a year and none passed.
  - `gpbo7` is ahead of each arm on both seeds: +0.77 over random, +0.18 over filtered random, +0.68 over old `gpbo`.
  - Copper barely moves in this lab: every arm tests 0 to 3 alloys a year. Random search and filtered random search each found one passing alloy on seed 1 (0.42 and 0.38); `gpbo7` and old `gpbo` found none.

### Cost

[`cost8.py`](cost8.py) → [`paired/cost8.md`](paired/cost8.md). **Measured** is one year of this round's paired
runs: each run's own CPU (engine, HPC stream at 64x, and planner), one thread, on this runner. The recommendation hook
is timed apart and left out.

| Lab | Planner | Seeds | CPU-h a run | Mean | 12 seeds | 16 seeds | Hook, CPU-h a run |
|---|---|---|---|---|---|---|---|
| automated lab | gpbo7 | 0, 2, 3 | 1.98, 1.54, 1.99 | 1.84 | 22.0 | 29.4 | 0.02, 0.02, 0.02 |
| automated lab | old gpbo | 0, 1, 2, 3 | 0.23, 0.26, 0.22, 0.25 | 0.24 | 2.9 | 3.9 | 0.01, 0.02, 0.01, 0.02 |
| automated lab | filtered random | 0, 1, 2, 3 | 0.54, 0.63, 0.51, 0.51 | 0.55 | 6.5 | 8.7 | 0.02, 0.04, 0.02, 0.03 |
| automated lab | random | 0, 1, 2, 3 | 0.24, 0.25, 0.24, 0.24 | 0.24 | 2.9 | 3.8 | 0.01, 0.02, 0.01, 0.02 |
| conventional lab | gpbo7 | 0, 1 | 0.40, 0.40 | 0.40 | 4.8 | 6.4 | 0.01, 0.01 |
| conventional lab | old gpbo | 0, 1 | 0.19, 0.16 | 0.18 | 2.1 | 2.8 | 0.00, 0.01 |
| conventional lab | filtered random | 0, 1 | 0.27, 0.28 | 0.27 | 3.3 | 4.4 | 0.01, 0.01 |
| conventional lab | random | 0, 1 | 0.20, 0.19 | 0.20 | 2.4 | 3.2 | 0.01, 0.01 |

**Projected to three and five years** from the measured year. These are projections, not measurements: nothing here
ran past day 365. The method is round 7's:

- the engine (random search's CPU on the same seed and lab) is the same every year;
- `gpbo7`'s searches continue at the rate of the year's last 60 days, with a search's CPU growing with rows as fitted
  on year 1's searches;
- hyperparameter refits run at every 10 % growth;
- the other planners' own work grows linearly with rows.

`gpbo7`, warm: the same projection with its later picks warm-started (`WARM_GENS = 25`; a search's GA CPU × 0.66, from
`warm/warm8.md`).

| Lab | Planner | Seeds | 3 years, a seed | 12 seeds | 16 seeds | 5 years, a seed | 12 seeds | 16 seeds |
|---|---|---|---|---|---|---|---|---|
| automated lab | gpbo7 | 0, 2, 3 | 36.4 | 437 | 583 | 107.4 | 1289 | 1718 |
| automated lab | gpbo7, warm | 0, 2, 3 | 25.6 | 307 | 410 | 76.7 | 920 | 1227 |
| automated lab | old gpbo | 0, 1, 2, 3 | 0.8 | 9 | 12 | 1.3 | 16 | 21 |
| automated lab | filtered random | 0, 1, 2, 3 | 2.6 | 31 | 41 | 5.8 | 69 | 92 |
| automated lab | random | 0, 1, 2, 3 | 0.7 | 9 | 12 | 1.2 | 14 | 19 |
| conventional lab | gpbo7 | 0, 1 | 1.7 | 20 | 27 | 3.3 | 39 | 52 |
| conventional lab | gpbo7, warm | 0, 1 | 1.4 | 16 | 22 | 2.6 | 31 | 41 |
| conventional lab | old gpbo | 0, 1 | 0.6 | 7 | 10 | 1.0 | 12 | 16 |
| conventional lab | filtered random | 0, 1 | 1.1 | 13 | 17 | 2.1 | 26 | 34 |
| conventional lab | random | 0, 1 | 0.6 | 7 | 10 | 1.0 | 12 | 16 |

- **Year 1:** `gpbo7` costs 7.7 times what random search does (1.84 against 0.24 CPU-h a seed). Its searches grow
  with rows, so the ratio widens every year.
- **Five years at 16 seeds:** about 1,720 CPU-h cold, or about 1,230 with warm-started picks, in the automated lab.
  That is a batch job, not a runner job.
- **Old `gpbo` and filtered random search:** old `gpbo` costs about what random search does (0.24 CPU-h a seed-year).
  Filtered random search costs 2.3 times as much, for its model fits. Both need at most 6 CPU-h a seed over five years.
- **Against round 7's projection.** Round 7 projected 137–170 CPU-h a seed for five years. This round's search (64 × 50
  with no polish) projects about 107, or about 77 with warm-started picks. Those are projections from one measured
  year, not measurements.

**Where `gpbo7`'s CPU goes.** Searches are about nine tenths of a year (round 7: 1.90 of 2.13 CPU-h; this round in
the table above). Within a search at day 270 ([`search/search.md`](search/search.md), profile): qLogNEI's forward
pass is two thirds, and most of that is the joint posterior over the kept baseline and pending designs plus the
candidate, recomputed for every candidate batch; the "made" classifier 8 %; the cost line nothing. With the polish
gone, the GA's batched evaluations are the whole search. A search's CPU grows about linearly with rows, so late
searches dominate and years 2–5 cost far more than year 1.

**The cut: warm-started later picks** ([`warm/warm8.md`](warm/warm8.md), `bo7._BO7.WARM_GENS`, off by default,
[26277f3](https://github.com/vertical-cloud-lab/byu-vcl/commit/26277f3)). A search takes 3 picks, each a GA on an
acquisition that differs from the last by one pending design. Starting picks 2 and 3 from the previous pick's last
population (its best 60, and 4 new draws) with 25 generations instead of 50:

| Point | Picks 2–3, CPU s: fresh / warm | Pick 2, log acq.: warm − fresh | Pick 3: warm − fresh | True utility of picks 2–3: fresh / warm |
|---|---|---|---|---|
| day 214 | 2.4 / 1.2 | −0.04 | +0.06 | 0.00 / 0.16 |
| day 270 | 5.9 / 2.9 | +0.46 | −0.08 | 0.32 / 0.53 |
| day 330 | 21.4 / 10.2 | +0.16 | +0.31 | 0.32 / 0.52 |

The same or better picks at half their CPU: a search costs about a third less (day 330: 21 s against 32 s for the
three picks). 15 generations save more and lose a little at day 214 (−0.13). Not used in this round's paired runs
(they started first); for the rerun, `WARM_GENS = 25`.

## 8. The remaining partial items

All in [`twin/tests/test_round8.py`](../../../../../twin/tests/test_round8.py), each behind a switch that is off
unless set ([5e11dc1](https://github.com/vertical-cloud-lab/byu-vcl/commit/5e11dc1),
[b703c21](https://github.com/vertical-cloud-lab/byu-vcl/commit/b703c21)):

- **A toy-problem check against `optimize_acqf`** (`test_gpbo7_search_reaches_optimize_acqf_on_a_toy_problem`).
  - Set-up: four elements, every one allowed, one linear cap, two settings, BoTorch's `LogExpectedImprovement` on a
    `SingleTaskGP` of 12 points.
  - `gpbo7`'s search (64 x 50, no polish) comes within 0.01 in log acquisition of `optimize_acqf` (SLSQP, 16 restarts
    from 1,024 draws) on the same box and cap.
  - Measured gaps: 0.00001–0.0013 over six seeds; 0.0015–0.0051 on a copper-sized toy (8 elements, 6 settings)
    against 32 restarts.
- **Copper's interim readings as censored rows** (`bo7._BO7.CU_CENSORED`).
  - `gpbo7` never stops a coupon, so the censored rows are coupons still in immersion with readings back. The latest
    reading (uncleaned) bounds the long-term rate from above, under the lab's film law.
  - Each such row enters only the acquisition's rate model, at E[y | y ≤ bound] under the model's own posterior. This
    is single imputation, redone at every decision, with BoTorch's `condition_on_observations`; the fitted model and
    its refits keep exact rows only.
  - **Recommended off.** Checked against the truth for analysis only: the bound's premise (early rate at or above the
    long-term rate) fails for 4–31 % of copper designs, rising with porosity; the noisy day-14 bound is below the true
    rate for 4–29 % of coupons; the bound is loose (a median 0.17–0.45 log units); and the exact day-30 row comes 16–29
    days later anyway. The risk is an optimistic bias for little gain.
- **No swallowed fit errors in the classifier** (`test_made_classifier_records_a_failed_fit_and_never_uses_an_unfitted_model`).
  A failed fit is logged and counted (`made_fit_error`). The previous model is kept, or P(made) is 1 if there is none,
  so an unfitted model is never used.
- **Copper's 1,250 °C liquidus cap in the search** (`gpbo_ga._Opt.CU_LIQUIDUS_CAP`, shared by `gpbo7`, `saasbo7` and
  both random arms; `test_copper_liquidus_cap_in_the_search`).
  - The screen's liquidus is the open CALPHAD node's (`thermo.CuThermo("open")`): a function of the composition alone,
    the same in every seed, not the hidden truth. The search applies it to the design rounded as the lab makes it, and
    matches the screen to 2e-11 °C.
  - About 24 % of uniform copper designs are above it. With it on, every pick of a full `gpbo7` copper decision is
    under 1,250 °C; without it, the same decision picked one at 1,297 °C.
  - **Recommended on for the rerun, for every arm together.** Every seed's copper oracle sits at 1,101–1,117 °C, so no
    target is cut off.
  - It doesn't reach `gpbo7`'s old start (old `gpbo`'s pool before three tested deposits). Round 7's "never score" was
    too strong: above the cap a design can still score, but it fails the atomizer more often above a 1,300 °C melt.
- **The fairness table** is generated from the paired runs ([`paired/paired8.md`](paired/paired8.md), "Fairness").
- **Found on the way, not changed:** `data_cu` adds a copper deposit's strength and elongation rows only once its
  day-30 immersion is back, so tensile results reach the model up to 30 days late.

**Switches for the rerun** (all off in this round's paired runs):

| Switch | Recommended | Why |
|---|---|---|
| `bo7._BO7.WARM_GENS = 25` | on | The same or better picks, a search a third cheaper (section 7) |
| `gpbo_ga._Opt.CU_LIQUIDUS_CAP = True` | on, every arm | No copper design the screen must reject |
| `bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}` | either | A little better below 250 rows, 25 more refits a year |
| `bo7._BO7.CU_CENSORED = True` | off | Optimistic bias for little gain |

## Files

- [`run8.py`](run8.py), [`queue8.py`](queue8.py): the paired runs (one thread a run, from a frozen worktree of
  [04ae6f8](https://github.com/vertical-cloud-lab/byu-vcl/commit/04ae6f8), whose `twin/` equals 574708d's), with the
  recommendation hook; [`trace8.py`](trace8.py): round 7's trace, importable.
- [`paired8.py`](paired8.py) → [`paired/paired8.md`](paired/paired8.md), `paired8.json`, `paired8.png`,
  `paired8_cu.png`, `rec8.png`; [`cost8.py`](cost8.py) → [`paired/cost8.md`](paired/cost8.md).
- [`collect8.py`](collect8.py) → `paired/runs/` and `paired/logs/`, the full logs, losslessly compressed:
  - `paired/runs/`: every run's row, trace (with the thinking-time report and `keyed7`) and recommendations.
  - `paired/logs/`: every run's console log; the queues' state and console logs; and `stopped.json`.
  - `paired/logs/decisions/NAME/`: `gpbo7`'s decision log, one record per search (`*.decisions.jsonl.xz`), and the
    model inputs of every search (`*.snapshots.tar.xz`, the `dNNNNN.npz` files re-saved uncompressed into one tar.xz;
    bit-identical, checked on every file).
  - `paired/logs/aborted_threads/`: the false start with four BLAS threads a run.
- [`search/`](search/), [`warm/`](warm/), [`ablate/`](ablate/), [`calib/`](calib/), [`item2/`](item2/): items 3, 7,
  5, 6 and 2.
