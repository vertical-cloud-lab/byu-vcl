# PR 606 stage 2: the analysis, fixed before any run (2026-12-31; simulated)

Written before any stage-2 run, from the plan's sections 6 and 7 ([`../plan/plan606.md`](../plan/plan606.md)) and its
seed calculation ([`../plan/reach/target606.md`](../plan/reach/target606.md)). Nothing here changes once the first
stage-2 run has started. Three items are marked as Sterling's to confirm before then. Everything is simulated.

## The main measure

**Days and dollars to T90 in the automated lab, at day 365.**

- **T90** is 90 % of each seed's oracle ([`../oracle/oracle606.md`](../oracle/oracle606.md)): the same value in both
  labs and for every method.
- A run reaches T90 with its first new alloy whose **true** utility (the twin's score of the tested part) is at or
  above it. The lab's own reading never counts.
- **Days**: when the result of the test that reached T90 came back.
- **Dollars**: the campaign's direct spend by then, the opening stock included (the row's `spend_to_target`).

**Misses.** A run that hasn't reached T90 by day 365 scores 365 days (the restricted mean) and its lab's cap in dollars.
- **The caps are fixed now:** $1.4M for the automated lab and $0.3M for the conventional one. These are the plan's
  rule (the largest spend at the horizon among all of a lab's runs, rounded up to the next $0.1M) applied to the
  pilot.
- If any stage-2 run spends more than its lab's cap by day 365, the cap rises to that rule's value on stage 2's own
  runs, and both versions are reported. *Sterling to confirm.*

**Reported beside them:** the share of runs that reached T90; the median days and dollars; and the share reached
against days and against dollars.

## The main comparisons in stage 2

Each comparison is paired by seed, as the difference "first minus second".

| # | Comparison | Lab | Measures in stage 2 | Seeds |
|---|---|---|---|---|
| 1 | BOFN with powder reuse minus standard BO | automated | days, dollars (primary); also read for equivalence | 32 |
| 3 | standard BO minus the researcher-led campaign | automated | days, dollars (primary) | 32 |
| 5 | standard BO minus feasible-only random | automated | days, dollars (primary) | 32 |
| 7 | the automated lab with standard BO minus the conventional lab with researchers | both, day 365 | days (primary); dollars exploratory | 32 |
| 2, 4, 6 | the same three pairs as 1, 3, 5 | conventional | B at day 365 here. Their days and dollars are judged at day 1,826 in stage 3, since in year 1 55 of the pilot's 64 conventional runs never reached T90 | 32 |

**The tests.** Stage 2's primary tests are the 7 marked primary above.
- **Each test is a paired t-test on the seeds' differences**, with a simultaneous 90 % interval.
- **The correction is fixed now:** Bonferroni over the plan's whole family of 13 tests (0.77 % each, 99.2 %
  intervals), so that stage 3's six tests can't change stage 2's verdicts.
- Holm over all 13 is applied once stage 3 reports, and it can only add rejections.
- If stage 3 is not run, the family is these 7 (1.43 % each), as the plan says.

**Equivalence for comparison 1.** Two one-sided paired tests at 90 %, with margins of **±30 days and ±$150k**.
*Sterling to confirm the margins* (plan section 6).

**Companions.**
- **B**: the true utility of the best new alloy tested by day 365.
- **R**: the true utility of the alloy recommended at day 365 under part 2's rule.
- Each is reported for comparisons 1 to 7, as its own family of 7: Holm at a 10 % family-wise level, with Bonferroni
  intervals (1.43 % each).
- B is the conventional lab's measure for comparisons 2, 4 and 6 until stage 3 reports.

**Exploratory, labeled as such, plain 90 % paired intervals:**
- days and dollars to T85, T95, T1 (the best reference alloy) and T2;
- the conventional lab's days and dollars at day 365, and comparison 7's dollars;
- the ablations (`gpbo7_cal`, `gpbo7_score`, `gpbo7_ei`, `bofn7_noreuse`), SAASBO, the twin's pKGFN, uniform random
  and `tiered`, against standard BO;
- the share of recommendations that truly fail;
- calibration;
- copper;
- every other pair.

## Seeds

Seeds are fixed now and are not added or dropped after seeing results.
- **Automated lab:** seeds 0 to 31 for the four methods in comparisons 1, 3, 5 and 7 (`gpbo7`, `bofn7`, `expert`,
  `random_filtered`), and 0 to 15 for the rest.
- **Conventional lab:** seeds 0 to 31 for every method.
- Comparison 7 pairs the automated lab's `gpbo7` seed s with the conventional lab's `expert` seed s.

## Missing and failed runs

- **A miss is a result, a failure is not.** A run that doesn't reach T90 scores as above. A run that raises is a
  fault: it is fixed, and every run the fault could have changed is rerun from day 0 (`runs=fresh=...`), so no run is
  dropped for its result.
- If a run still can't be completed after that, a comparison that needs it is reported on the seeds where both of its
  runs finished, with the count of seeds dropped and why. That is labeled, and no value is imputed for it.
- A stage-2 row is used only once its run has finished and its ledger state is `done`.

## What the planned seeds can detect

These figures are for 80 % power, two-sided, with Bonferroni over 13 tests. The paired spreads come from the pilot:
8 seeds, the old noise handling, and uncapped random searches (`../plan/reach/target606.md`).

| Comparison | Paired sd (pilot) | Seeds | Smallest difference detected |
|---|---|---|---|
| automated, any two methods (the pooled spread) | 53 days, $304k | 32 | **35 days, $200k** |
| automated, two strong planners (`bofn7` against `gpbo7`) | 35 days, $138k | 32 | **about 23 days, $91k** |
| automated, a method with 16 seeds | 53 days, $304k | 16 | 53 days, $303k |
| lab against lab (comparison 7) | 70 days | 32 | 46 days |
| conventional, B at day 365 (comparisons 2, 4, 6 in stage 2) | 0.155 | 32 | 0.095 |
| comparison 1, equivalence | 35 days, $138k | 32 | shown within ±19 to ±29 days and ±$73k to ±$163k if the two are equal |

For scale, in the pilot standard BO beat feasible-only random by 51 days and $420k in the automated lab, against an
uncapped random search. Comparison 5 would detect that. BOFN and standard BO differed by −3 days and +$36k, which
32 seeds can't separate. For that pair, equivalence within the margins is the result stage 2 can show.

These spreads are the pilot's. Stage 2's own first 16 seeds will give new estimates, which are reported, but the
seed counts above stand.
