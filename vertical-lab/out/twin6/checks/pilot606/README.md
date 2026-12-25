# PR 606: the pilot that chooses the full rerun's arms, prepared and not dispatched

Sterling's request on [PR 606](https://github.com/vertical-cloud-lab/byu-vcl/pull/606) (issue 605) was to prepare a
pilot (one simulated year, both labs, 8 paired seeds) whose results decide which planners go into the full rerun. The
pilot is prepared and has **not** been dispatched. No ORC job has been started. Everything here is simulated.

**Status: work in progress.** This file is filled in as the checks finish. Section 7's decision rule is written before
any pilot job runs; the commit that adds it is the record of that.

## 7. The decision rule, written before the pilot runs

### What is measured

For each pilot run (one lab, arm and seed), in the aluminum campaign:

- **R, the confirmed recommendation.** This is the true utility of the alloy recommended at day 365. The
  recommendation is the new alloy with the largest posterior mean utility under the common models (constraints
  included), after the lab has rebuilt and retested its top candidates on days 300 and 330 (section 4,
  `confirm606.recommend`, field `rec`).
- **B, the best tested alloy.** This is the true utility of the best new alloy tested by day 365.

These are reported next to R and B but are not used to decide:

- the recommendation by the 10th percentile of the same posterior (`rec_q`);
- how often each rule recommends an alloy whose true utility is 0;
- alloys tested, failed designs per alloy tested, and CPU-hours;
- copper. In one year the conventional lab tests 0–3 copper alloys per arm (round 8), which is too few to separate
  arms.

### How arms are compared

Arms are compared by paired differences: the same lab and seed, and the same measure. Both labs are pooled, which gives
16 pairs per comparison (`saasbo7` has 8, conventional lab only). Each difference is reported as a mean with a 90 %
t-interval. "Shown worse" means that the whole 90 % interval lies below 0.

### The rule

1. **Both random arms always go.** `random_uniform` and `random_filtered` go to the full rerun in both labs, whatever
   the pilot shows. Every result is shown against them, and each costs at most about 6 CPU-h per seed for five years.
2. **The leader goes.** The leader is the model-based arm with the highest mean R (ties broken by mean B).
3. **Other model-based arms go unless shown worse.** An arm goes if it is not shown worse than the leader on R or on B,
   pooled over both labs. An arm shown worse than the leader in one lab (8 pairs) is dropped from that lab only.
4. **`gpbo7` always stays in the conventional lab.** It is the reference for rounds 6–8 and costs about 3 CPU-h per
   seed for five years there. In the automated lab it goes only by rules 2 and 3.
5. **Cost cap in the automated lab.** At most three model-based arms go there besides the two random arms, chosen by
   mean R and then by mean B. `saasbo7` is judged against the leader in the conventional lab only, and goes to that lab
   only: round 7 projected about 60 CPU-h per seed for one automated-lab year.
6. **`gpbo7_cal` must earn its place before the pilot.** It is added only if step 3 finds a fix that improves the next
   30 days' log predictive density and coverage over the default fit (section 3). It is then judged like the others.

### Seeds for the full rerun

The full rerun uses the larger of the seed counts that B and R need. Each count is the number of paired seeds giving
80 % power at a two-sided 5 % level against a paired difference of 0.05, using the pilot's pooled paired standard
deviation among the arms that go. The count is capped at 16.

If R would need more than 16 seeds for 0.05, the rerun uses 16 and reports the smallest difference in R it can detect
at 16 seeds.

**The spread seen so far** ([`decision606.md`](decision606.md); round 8 and issue 605, aluminum, true utility):

| Measure, comparison | Pooled paired sd | Seeds for 0.05 | Seeds for 0.10 |
|---|---|---|---|
| B, model-based arm against a model-based or filtered arm (`gpbo7` − filtered, `bofn7` − `gpbo7`) | 0.051 | 11 | 5 |
| B, any arm against uniform random search | 0.141 | 65 | 18 |
| Recommended at day 365, round 8's rule without confirmation | 0.457 | 658 | 166 |
| Recommended, mean of days 270–365, round 8's rule without confirmation | 0.366 | 424 | 108 |

On B, 11 seeds separate model-based arms 0.05 apart. Arms against uniform random search differ by far more than 0.05
(0.13–0.77 so far), so the 65 in that row is not the binding count. A recommendation without confirmation would need
hundreds of seeds, which is why the confirmation step was added (step 4). The pilot measures how much confirmation
reduces that spread.
