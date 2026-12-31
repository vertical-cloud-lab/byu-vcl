# PR 606's pilot: the results

<!-- uncapped606 -->
> **Marked on 2026-12-31:** the pilot's random searches (`random_filtered`, `random_uniform`) drew their designs from a region without aluminum's mineral-burden cap, which every other arm's region has (stage 0's fault 2, [`faults_s0.md`](../stage0/faults/faults_s0.md)). They were not rerun. Wherever this report's tables show them, they are marked † *uncapped*; stage 0's and stage 2's random searches have the cap. Text written before this note refers to the uncapped versions too.


The pilot ran 120 runs: one simulated year each, both labs, 8 paired seeds, round 8's engine with every switch on, from
commit `c061f9c`. **All 120 have finished.** The 120th, `vertical_gpbo7_cal_s6`, stuck at day 359 in the pilot's own
jobs, was carried on from its day-358 save in stage 0 with the speed cut and reached day 365 on 2026-12-31
([`../stage0/finish/`](../stage0/finish/)): every decision the pilot's attempts had logged came out with the same picks.

**Updated on 2026-12-31 with the 120th run.** [`analyze606.py`](analyze606.py) was rerun, so `results606.json`,
[`table_arms606.md`](table_arms606.md) and the figures cover all 120 runs. The text below was written on 119 and its
numbers are those, except where marked. What the 120th run changes:

- automated `gpbo7_cal` now has 8 seeds: R at day 365 0.729 [0.532, 0.927] (was 0.713 on 7), B 0.853 (was 0.852).
  Seed 6's own: B 0.856, from 504 tested builds.
- **The rule's outcome changes for one arm.** `gpbo7_ei`'s pooled interval on B against the leader now ends at
  +0.001 (−0.027 [−0.055, +0.001], 16 pairs), so it is no longer shown worse pooled: the rule now keeps it in the
  conventional lab and still drops it in the automated lab, where it is shown worse on B within the lab (−0.018
  [−0.034, −0.003], 8 pairs). Point 2 below was a hair's breadth on 119 runs, and the hair went the other way. The
  plan runs `gpbo7_ei` as an ablation in every stage either way, so no price changes.
- Plain `gpbo7` is still shown worse on R pooled (−0.235 [−0.409, −0.061], 16 pairs).
- Seeds: R's pooled paired sd is 0.388 (475 seeds for 0.05); B's 0.085 (25 seeds for 0.05).

The noise replay ([`noise/noise606.md`](noise/noise606.md)) and the model checks were made on the 119 runs and were
not redone. Everything here is simulated. The truth is read
only for scoring.

Files:

- [`fetch606.py`](fetch606.py) fetches the runs.
- [`analyze606.py`](analyze606.py) makes every number, table and figure here.
- [`results606.json`](results606.json) holds every run and summary.
- [`table_arms606.md`](table_arms606.md) holds the generated tables.

## Where the data are

| What | Where |
|---|---|
| Each finished run's row, recommendations and confirmations, status, restarts, console logs, memory log, and the trace's tested designs (19 MB) | in git, [`runs/<job>/`](runs/) |
| Which artifact each run came from: run id, artifact id, size, expiry | in git, [`artifacts606.json`](artifacts606.json) |
| The full traces (164 MB; every proposal, about 95 % never made) and the planners' decision logs (`logs_NAME/`, 1.5 GB) | GitHub artifacts `pilot606-<job>` only |

Each finished run's directory is the artifact `pilot606-<job>` in the newest `pilot606.yml` run where its `status.json`
calls it done. Every job finished in exactly one run:

- 102 jobs in run 51904188544;
- 14 in rounds 2–10;
- 3 in the later one-at-a-time runs (52285982837, 52400051714 and 52492499588).

**The artifacts expire 90 days after upload, from 2027-03-26 to 2027-03-29** (`artifacts606.json` has each date). Fetch
anything else you want from them before then. `fetch606.py download DIR` does it again. In all, 217 jobs ran 508.7 CPU-h
on hosted runners with seven CPU models; 479 CPU-h of that was the automated lab's.

## Each arm

R is the true utility of the alloy recommended at day 365 by section 7's posterior-mean rule (`rec`), after the
lab's repeats. B is the true utility of the best new alloy tested by day 365. Both are for aluminum. Every
recommendation named an alloy (no `rec` was None).

| Lab | Arm | Runs | R mean [90 % CI] | B mean [90 % CI] | R = 0 | R on one test | `rec_q` mean | `rec_conf` mean | New alloys tested | Copper B | CPU-h a run, mean (min–max) | Jobs a run, mean (max) | Memory restarts | Peak address space, GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| automated | `gpbo7` | 8 | 0.524 [0.233, 0.815] | 0.852 [0.840, 0.864] | 3 | 7 | 0.525 | 0.702 | 394 | 0.454 | 3.6 (0.9–5.6) | 1.2 (2) | 7 | 2.4 |
| automated | `gpbo7_cal` | 7 | 0.713 [0.481, 0.944] | 0.852 [0.836, 0.869] | 1 | 5 | 0.709 | 0.699 | 437 | 0.532 | 33.5 (16.9–59.8) | 8.9 (15) | 35 | 6.0 |
| automated | `gpbo7_score` | 8 | 0.723 [0.702, 0.745] | 0.781 [0.770, 0.792] | 0 | 5 | 0.724 | 0.644 | 348 | 0.368 | 1.2 (0.5–2.1) | 1.0 (1) | 0 | 1.7 |
| automated | `gpbo7_ei` | 8 | 0.707 [0.513, 0.900] | 0.834 [0.815, 0.853] | 1 | 7 | 0.602 | 0.480 | 403 | 0.413 | 1.0 (0.5–1.4) | 1.0 (1) | 2 | 2.2 |
| automated | `bofn7` | 8 | 0.723 [0.526, 0.920] | 0.853 [0.838, 0.868] | 1 | 4 | 0.723 | 0.819 | 417 | 0.402 | 23.9 (11.8–41.9) | 6.1 (11) | 0 | 2.6 |
| automated | `random_filtered` † | 8 | 0.729 [0.695, 0.763] | 0.793 [0.769, 0.817] | 0 | 2 | 0.735 | 0.539 | 365 | 0.000 | 0.7 (0.4–1.1) | 1.0 (1) | 7 | 2.1 |
| automated | `random_uniform` † | 8 | 0.071 [-0.064, 0.207] | 0.616 [0.540, 0.692] | 7 | 4 | 0.142 | 0.071 | 67 | 0.054 | 0.2 (0.1–0.3) | 1.0 (1) | 0 | 1.4 |
| conventional | `gpbo7` | 8 | 0.285 [0.020, 0.551] | 0.789 [0.756, 0.822] | 5 | 7 | 0.286 | 0.470 | 47 | 0.112 | 0.3 (0.2–0.4) | 1.0 (1) | 0 | 1.4 |
| conventional | `gpbo7_cal` | 8 | 0.549 [0.318, 0.781] | 0.754 [0.708, 0.799] | 2 | 6 | 0.555 | 0.537 | 44 | 0.000 | 0.7 (0.4–1.0) | 1.0 (1) | 15 | 4.9 |
| conventional | `gpbo7_score` | 8 | 0.435 [0.239, 0.631] | 0.534 [0.371, 0.697] | 2 | 6 | 0.430 | 0.334 | 37 | 0.062 | 0.2 (0.1–0.3) | 1.0 (1) | 0 | 1.3 |
| conventional | `gpbo7_ei` | 8 | 0.341 [0.095, 0.587] | 0.718 [0.664, 0.773] | 4 | 3 | 0.305 | 0.380 | 42 | 0.046 | 0.3 (0.2–0.4) | 1.0 (1) | 0 | 1.3 |
| conventional | `bofn7` | 8 | 0.455 [0.252, 0.657] | 0.746 [0.691, 0.802] | 2 | 4 | 0.684 | 0.383 | 43 | 0.021 | 0.6 (0.4–0.9) | 1.0 (1) | 0 | 1.4 |
| conventional | `saasbo7` | 8 | 0.765 [0.732, 0.799] | 0.794 [0.768, 0.821] | 0 | 7 | 0.587 | 0.534 | 49 | 0.166 | 1.2 (0.6–1.6) | 1.0 (1) | 33 | 5.1 |
| conventional | `random_filtered` † | 8 | 0.559 [0.390, 0.728] | 0.658 [0.591, 0.726] | 1 | 5 | 0.559 | 0.402 | 33 | 0.109 | 0.3 (0.2–0.3) | 1.0 (1) | 0 | 1.3 |
| conventional | `random_uniform` † | 8 | 0.081 [-0.073, 0.235] | 0.166 [-0.040, 0.372] | 7 | 4 | 0.081 | 0.166 | 12 | 0.186 | 0.2 (0.1–0.2) | 1.0 (1) | 0 | 1.3 |

`rec_q` is the 10th-percentile rule and `rec_conf` the best posterior mean among alloys tested twice; every run had
an alloy tested twice by day 365. A t-interval can reach below 0 although a utility cannot.

**Your numbers match mine exactly** for all nine you gave (mean R / mean B):

- conventional `gpbo7` 0.285/0.789, `gpbo7_cal` 0.549/0.754, `bofn7` 0.455/0.746, `saasbo7` 0.765/0.794 and
  `random_filtered` 0.559/0.658;
- automated `gpbo7` 0.524/0.852, `gpbo7_cal` 0.713/0.852 (7 seeds), `bofn7` 0.723/0.853 and `random_filtered`
  0.729/0.793.

![R and B for every run](fig_R_B606.png)

**R is close to pass or fail.**

- 36 of the 119 recommendations have a true utility of 0. The other 83 average 0.73 (sd 0.11).
- So an arm's mean R is mostly its share of failed recommendations. That is why R's paired spread is so wide (below).
- The failures come from the recommendation step, not from what the arms found. B is 0.72–0.85 for every model-based
  arm except `gpbo7_score`.
- Part 2 takes the failures apart.

**Late repeats can make R worse.** Automated `gpbo7` averages 0.806 at day 300 and 0.524 at day 365. In seven of its
eight runs, the day-365 recommendation rests on one test. The repeats confirm earlier candidates, but new alloys with
one lucky test then overtake them. Mean R at every recorded date is in [`table_arms606.md`](table_arms606.md).

## Section 7's rule, applied as written

The rule was committed in [`c22ef97`](https://github.com/vertical-cloud-lab/byu-vcl/commit/c22ef97) before any pilot
job. Its working is in `results606.json` under `rule7`.

**The leader** is `gpbo7_cal`. It has the highest pooled mean R of the arms run in both labs: 0.625 over 15 runs.

| Arm | Pooled mean R | Pooled mean B |
|---|---|---|
| `gpbo7_cal` | 0.625 | 0.800 |
| `bofn7` | 0.589 | 0.800 |
| `gpbo7_score` | 0.579 | 0.658 |
| `gpbo7_ei` | 0.524 | 0.776 |
| `gpbo7` | 0.405 | 0.820 |

**The rule leaves one point open.** Can `saasbo7`, run in the conventional lab only, be the leader? Its mean R there
is 0.765.

- I read it as no. Rule 5 says `saasbo7` "is judged against the leader in the conventional lab only", which only makes
  sense if it is not the leader.
- The other reading makes `saasbo7` the leader and compares every arm with it on 8 conventional-lab pairs.

**Each arm against the leader**, paired by lab and seed, with a 90 % t-interval. "Shown worse" means the whole
interval lies below 0. Pairs are in brackets.

| Arm | Measure | Pooled | Automated lab | Conventional lab |
|---|---|---|---|---|
| `gpbo7` | R | −0.253 [−0.437, −0.069] (15) **shown worse** | −0.241 [−0.530, +0.048] (7) | −0.264 [−0.558, +0.031] (8) |
| `gpbo7` | B | +0.016 [−0.005, +0.037] (15) | −0.005 [−0.020, +0.009] (7) | +0.035 [−0.003, +0.073] (8) |
| `gpbo7_score` | R | −0.053 [−0.217, +0.110] (15) | +0.016 [−0.225, +0.256] (7) | −0.114 [−0.379, +0.151] (8) |
| `gpbo7_score` | B | −0.149 [−0.233, −0.064] (15) **shown worse** | −0.067 [−0.088, −0.047] (7) **shown worse** | −0.220 [−0.379, −0.061] (8) **shown worse** |
| `gpbo7_ei` | R | −0.124 [−0.314, +0.066] (15) | −0.028 [−0.385, +0.328] (7) | −0.208 [−0.449, +0.032] (8) |
| `gpbo7_ei` | B | −0.030 [−0.059, −0.0003] (15) **shown worse** | −0.023 [−0.038, −0.008] (7) **shown worse** | −0.036 [−0.095, +0.024] (8) |
| `bofn7` | R | −0.056 [−0.275, +0.163] (15) | −0.012 [−0.366, +0.342] (7) | −0.095 [−0.437, +0.248] (8) |
| `bofn7` | B | −0.006 [−0.021, +0.009] (15) | −0.005 [−0.016, +0.007] (7) | −0.008 [−0.038, +0.023] (8) |
| `saasbo7` | R | – | – | +0.216 [−0.007, +0.440] (8) |
| `saasbo7` | B | – | – | +0.041 [−0.003, +0.085] (8) |

![Paired differences from the leader](fig_paired606.png)

**What the rule, as written, sends to the full rerun:**

| Lab | Goes | Dropped |
|---|---|---|
| automated | `gpbo7_cal` (leader), `bofn7`, `random_filtered` †, `random_uniform` † | `gpbo7` (shown worse on R, pooled), `gpbo7_score` (on B), `gpbo7_ei` (on B) |
| conventional | `gpbo7` (rule 4 keeps it), `gpbo7_cal`, `bofn7`, `saasbo7`, `random_filtered` †, `random_uniform` † | `gpbo7_score` (on B), `gpbo7_ei` (on B) |

Rule 5's cap of three model-based arms in the automated lab does not bind: two pass there.

**Three things about this outcome:**

1. **Plain `gpbo7` leaves the automated lab on R alone.** On B it is level with the leader (+0.016 pooled). Its R
   deficit comes from 5 of 15 pairs in which its day-365 recommendation failed: −0.75 to −0.84 each. The other 10
   differ by at most 0.14. R is the measure the noise work in part 2 is meant to fix. So this drop says more about the
   recommendation rule than about `gpbo7`'s search.
2. **`gpbo7_ei` is dropped by a hair.** Its pooled interval on B ends at −0.0003. *(With the 120th run it ends at
   +0.001, and the rule keeps it in the conventional lab: see the update at the top.)*
3. **Seeds.** Among the arms that go, R's pooled paired sd is 0.401. At that spread R would need 508 seeds to detect
   0.05, and 16 seeds detect about 0.30. B's sd is 0.083, so B needs 24 seeds for 0.05, and 16 seeds detect 0.062.
   By the rule the full rerun would take the cap, 16 seeds.

| Measure | Pooled paired sd | df | Seeds for 0.05 | Seeds for 0.10 | Detectable at 16 seeds | at 20 |
|---|---|---|---|---|---|---|
| R | 0.401 | 89 | 508 | 129 | 0.301 | 0.265 |
| B | 0.083 | 89 | 24 | 8 | 0.062 | 0.055 |

## A change to the rule, made after seeing the pilot (2026-12-29)

**Made after the pilot's results were seen**, at Sterling's request on PR 606 (2026-12-29). **The pilot no longer
decides which methods are benchmarked. It is used to find and fix faults.**

The outcome above stays on record as what the rule gave. It is not used. Which methods are benchmarked is now set by the
benchmark plan (part 3), which keeps plain `gpbo7` in both labs and marks the variants as ablations. The same note is in
the README's section 7, next to the rule.

## Cost: what the pilot measured

Each run below is one simulated year, on one thread. The pre-pilot budget (`cost606.json`) is the larger of every
basis, at the largest seed.

| Lab | Arm | CPU-h a run, mean (max) | Pre-pilot budget, year 1 | Jobs a run, mean (max) |
|---|---|---|---|---|
| automated | `gpbo7_cal` | 33.5 (59.8), 7 runs | 3.4 | 8.9 (15) |
| automated | `bofn7` | 23.9 (41.9) | 6.3 | 6.1 (11) |
| automated | `gpbo7` | 3.6 (5.6) | 2.0 | 1.2 (2) |
| conventional | `saasbo7` | 1.2 (1.6) | 4.2 | 1 |

- The automated lab's `gpbo7_cal` cost about 10 times its pre-pilot budget, and its `bofn7` about 4 times. Its
  `gpbo7` cost 1.8 times. The conventional lab's `saasbo7` cost less than budgeted. Part 3's costs use these measured
  figures.
- Runs restarted for memory 99 times in all, and no run was lost. The fully Bayesian arms account for 83 restarts. The
  other 16 are automated-lab MAP runs: `gpbo7` 7, `random_filtered` 7 and `gpbo7_ei` 2.
- Every run finished on hosted runners, carried across up to 15 jobs. None needed ORC.

![Best tested alloy against spend](fig_best_vs_spend606.png)

![Best tested alloy against days](fig_best_vs_day606.png)

Both figures show the best new alloy tested (true utility): each arm's mean over seeds, its 90 % t-band, and filtered
random search's mean (dashed gray) for reference. The lab's spend includes the stock bought at the start, about $470k
in the automated lab and $90k in the conventional one. The spend axis stops at the smallest final spend among the lab's
runs, so every run has data across it.
