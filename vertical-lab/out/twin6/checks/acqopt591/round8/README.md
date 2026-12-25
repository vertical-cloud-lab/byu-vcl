# Round 8 of issue 591: what stood between `gpbo7` and the full rerun

Everything here is simulated, in the digital twin. No ORC or batch jobs were started, and `claude/twin-round6` was not
touched. Engine fixes went first, in small commits, each behind an `a7` switch that is off unless given; `bo7.py`'s
interfaces did not change (new switches are optional arguments and class attributes whose defaults keep the old
behaviour).

RESULTS_LEAD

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

ITEM4_TO_8
