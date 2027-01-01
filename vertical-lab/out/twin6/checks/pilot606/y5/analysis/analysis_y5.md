# PR 606, five years: what to measure, fixed before any five-year run (2027-01-01; simulated)

**Status.** Written on 2027-01-01, after the pilot and stage 0 were seen. Every choice here was made knowing their
year-1 results. It is fixed before any five-year run of the benchmark (the profiles in [`../prof/`](../prof/) time
single decisions; they are not runs). Nothing here changes once the first five-year run has started. Items marked
*Sterling to confirm* are collected in section 9. Everything is simulated.

**The design.** Sterling, 2027-01-01: "Go beyond a year (ideally closer to 3-5) and don't restrict budget." The
benchmark is now one campaign per lab, method and seed, from day 0 to day 1,826. It is read at years 1, 2, 3 and 5
(days 365, 730, 1,096 and 1,826) from the same runs. This replaces stages 2 to 4. Money is not limited (it never
was in this engine: section 8, item 1). Wall time is the limit, since each run is one chain of decisions.

**Supporting files** (this folder; read only, no twin was run for them):

- [`history_y5.md`](history_y5.md) ([`history_y5.py`](history_y5.py), `history_y5.json`): what the runs so far say
  about years 2 to 5. The pilot's year 1 by quarter, and the older five-year grid year by year (`out/twin6/runs/`:
  `arms.slice-*.jsonl`, `g_arms.slice-*.jsonl`, `saas.slice-*.jsonl`, `decade.slice-*.jsonl`).
- [`seeds_y5.md`](seeds_y5.md) ([`seeds_y5.py`](seeds_y5.py), `seeds_y5.json`): the caps, and every detectable
  difference quoted here, with more groups than this page shows.

## 1. Year 1 stays exactly as written

- Year 1's analysis, [`../../stage2/analysis_s2.md`](../../stage2/analysis_s2.md), is applied unchanged to each
  five-year run as it stood on day 365. That covers its main measure (days and dollars to T90 in the automated lab),
  its comparisons, its tests and correction (Bonferroni over the family of 13, 0.77 % each), the equivalence margins
  for comparison 1, the companions B and R, the caps ($1.4M automated, $0.3M conventional) and the seeds (0 to 31).
- The plan now runs 32 seeds for every method in both labs. The automated lab's seeds 16 to 31 of the methods outside
  comparisons 1, 3, 5 and 7 only add to exploratory comparisons at day 365.
- Stage 3's six tests are now read from the same runs at day 1,826: comparisons 2, 4 and 6, days and dollars to T90
  in the conventional lab. They complete year 1's family of 13, as analysis_s2.md planned. Holm over all 13 is
  applied then, and it can only add rejections.

## 2. Targets and measures past year 1

**Targets.** All come from each seed's oracle ([`../../oracle/oracle606.md`](../../oracle/oracle606.md)). Each is one
value per seed and campaign, the same in both labs and for every method.

| Target | Value | Role past year 1 |
|---|---|---|
| T90 | 90 % of the oracle | Conventional lab: primary at day 1,826. Automated lab: reported; settled by day 365 for most runs |
| T95 | 95 % of the oracle | Automated lab: primary at day 1,826 |
| T98 | 98 % of the oracle | Exploratory, days 1,096 and 1,826 |
| T85, T1 (the best reference alloy), T2 (halfway from T1 to the oracle) | as year 1 | Exploratory |

**Why T95 in the automated lab.**
- In the pilot, all 24 automated runs of `bofn7`, `gpbo7` and `gpbo7_cal` reached T90 in year 1, on mean days 256 to
  259 ([`seeds_y5.md`](seeds_y5.md) section 5).
- A run's days and dollars to a target never change after it has reached it. So for the strong automated methods, T90
  is settled in year 1. Four more years add nothing to it.
- T95 was reached by 16 of those 24 runs in year 1 (mean days 276 to 298 among them). It still has room to separate
  methods after day 365, and it is the hardest target whose year-1 spread can set the seed count.
- T98 was reached by 4 of the 24 (best up to 0.994 of the oracle, `vertical_bofn7_s6`; `history_y5.json`). That is
  too few to plan on, so T98 is reported beside T95, not tested.

**Why T90 stays in the conventional lab.** In year 1, 55 of the pilot's 64 conventional runs never reached T90. In
the older grid, the conventional lab's network planners came within 5 % of the best (about T91 here) in 7 to 12 of
15 or 16 runs by year 5 ([`history_y5.md`](history_y5.md) section 2). T90 is the conventional lab's target through
year 5, as stage 3 planned.

**The oracle does not move.** If a run's best beats its seed's oracle, that is reported (the gap to the oracle turns
negative), and the targets stay as they are.

**Oracles for seeds 8 to 31 are needed before any scoring.** `oracle606.json` holds seeds 0 to 7 only. Run the same
search (`oracle606.py`, about 30 to 140 CPU-seconds per seed and campaign) for seeds 8 to 31, and 32 to 63 if more
seeds are added (section 5). Do it before the first five-year run, with no five-year run's designs among the search's
starts, so the targets are fixed blind to the runs.

**Measures** (year 1's definitions, unchanged):

- **Days and dollars to a target**: the first new alloy whose true utility is at or above it. Days: when that test's
  result came back. Dollars: the campaign's direct spend by then, the opening stock included. A miss scores the
  readout day and the readout's cap (section 4).
- **B**: the true utility of the best new alloy tested by the readout. Also reported as a share of the oracle.
- **R**: the true utility of the alloy recommended on the readout day, under part 2's rule (aluminum).
- Beside them: the share of runs that reached each target by each readout, and median days and dollars among those.

## 3. What is primary at each readout

| Readout | Primary tests | Family and level | Companions | Also reported (exploratory, 90 % intervals) |
|---|---|---|---|---|
| Year 1, day 365 | Exactly analysis_s2.md: automated lab, days and dollars to T90 (comparisons 1, 3, 5); days to T90 (comparison 7) | Year 1's family of 13 (Bonferroni, 0.77 % each) | B and R, each a family of 7; conventional B for 2, 4, 6 | As analysis_s2.md |
| Year 2, day 730 | None | – | – | Automated: days and dollars to T95. Conventional: days and dollars to T90. B, R, share reaching T90 and T95. Comparisons 1 to 7 |
| Year 3, day 1,096 | None (the fallback horizon, below) | – | – | As year 2, and T98 |
| Year 5, day 1,826 | **(i)** Conventional lab: days and dollars to T90 (comparisons 2, 4, 6). **(ii)** Automated lab: days and dollars to T95 (comparisons 1, 3, 5), and days to T90 for comparison 7 | (i) completes year 1's family of 13 (0.77 % each; Holm over all 13). (ii) a new family of 7: Holm at 10 %, with Bonferroni intervals (1.43 % each) | B and R at day 1,826, each a family of 7 (Holm at 10 %, 1.43 % intervals) | T85; T90 in the automated lab; T95 in the conventional lab; T98; T1; T2; B as a share of the oracle; R against days; dollars with and without stock on the shelf; comparison 7's dollars; every other pair; copper |

**The main comparisons** are the plan's seven, each paired by seed as "first minus second":

| # | Comparison | Lab |
|---|---|---|
| 1 | BOFN with powder reuse (`bofn7`) minus standard BO (`gpbo7`) | automated |
| 2 | the same | conventional |
| 3 | standard BO minus the researcher-led campaign (`expert`) | automated |
| 4 | the same | conventional |
| 5 | standard BO minus feasible-only random (`random_filtered`) | automated |
| 6 | the same | conventional |
| 7 | the automated lab with standard BO minus the conventional lab with researchers (seed s with seed s) | both |

**Why the year-5 automated tests are a new family.** Year 1's family of 13 was fixed with its level. Adding tests to
it would change year 1's verdicts. So the year-5 automated tests form their own family at 10 %, the way B and R are
families of their own in year 1. Across year 1's family and this one, the chance of at least one false claim is at
most 20 %.

**Comparison 7 at day 1,826** is days to T90, misses at 1,826 days. In the older grid, the conventional lab's
researcher-led planner came within 5 % of the best in 1 of 16 runs by year 5. So most conventional runs will likely
score 1,826 days, and the difference then means "at least this many days sooner". It is reported with the share of
each lab's runs that reached T90.

**Equivalence for comparison 1 at day 1,826 (T95).** Two one-sided paired tests at 90 %, with year 1's margins of
**±30 days and ±$150k**. *Sterling to confirm.* If the spread stays as in year 1, 32 seeds show equivalence within
±12 days and ±$136k when the two methods are truly equal. If it grows as in the older grid, they can't (±325 days,
±$1.6M).

**Readouts never stop a run.** Every run goes to day 1,826, whatever years 2 and 3 show. Nothing is re-planned from
them.

**If the runs can't all reach day 1,826.** Sterling sets a closing date in advance. If on that date any run of a
year-5 family hasn't reached day 1,826, that family is tested at the latest readout (1,096, else 730) that all of its
runs have reached, with that readout's caps, and the report says so. The choice depends only on how far the runs have
got, never on their results.

**Misses and failures** are handled as in year 1. A miss is a result. A run that raises is a fault: it is fixed, and
every run the fault could have changed is rerun. A rerun may start from a checkpoint saved before the fault only if
the fix cannot change anything before it (as stage 0's fault 3); otherwise it starts from day 0. A comparison that
lacks a run is reported on the seeds where both runs finished, with the count dropped and why.

## 4. Caps for misses

**The rule.** At readout H, **cap(H) = year 1's cap + r x (H − 365) / 365**, rounded up to the next $0.1M. Here r is
the largest annualized direct spend over the last quarter of year 1 (days 273.75 to 365), among all of the lab's pilot
runs, every method pooled. A miss also scores the readout day.

The rule uses only the horizon and the lab's pace of spending. Like year 1's caps, it pools every method, so it
doesn't look at which method it favors.

**Why the last quarter.** The labs speed up through year 1. The automated lab's mean tests of new aluminum alloys per
quarter were 1, 10, 125 and 232; copper's were 0, 0, 3 and 30 ([`history_y5.md`](history_y5.md) section 1). The end of
year 1 is the best guide to years 2 to 5. Two rules were considered and not chosen (their values are in
[`seeds_y5.md`](seeds_y5.md) section 1). The last half-year's pace averages in the ramp, so it comes out lower. Caps in
proportion to the horizon would multiply the day-0 opening stock by five, which for copper in the automated lab is
$1.34M.

| Lab | Campaign | r, a year | Day 365 (year 1's) | Day 730 | Day 1,096 | Day 1,826 |
|---|---|---|---|---|---|---|
| automated | aluminum | $2.04M | $1.4M | **$3.5M** | **$5.5M** | **$9.6M** |
| conventional | aluminum | $0.24M | $0.3M | **$0.6M** | **$0.8M** | **$1.3M** |
| automated | copper (exploratory) | $0.71M | $1.6M | $2.4M | $3.1M | $4.5M |
| conventional | copper (exploratory) | $0.21M | $0.3M | $0.6M | $0.8M | $1.2M |

Lab against lab scores both labs' misses at the automated lab's cap, as year 1 does.

**If a run spends more than its cap.** As in year 1, that readout's cap rises to year 1's rule applied to the
five-year runs themselves: the largest spend at that readout among all of the lab's runs, every method pooled,
rounded up to the next $0.1M. Both versions are reported. *Sterling to confirm* (the same valve as year 1's).

**What to expect.**
- For aluminum, the caps sit above what the runs so far suggest. In the pilot's last quarter the automated lab's
  methods spent at a mean of $0.95M a year (`bofn7` $1.11M, `gpbo7` $0.83M). Kept up, that is about $4M to $6M by
  day 1,826, and about $7M for the fastest model-based run. The older grid's largest was $2.9M.
- For copper, the valve will probably apply. Copper starts late in the automated lab's year 1 (first model decision on
  day 271, median). In the older grid the automated lab's copper reached $3.0M, $4.4M and $6.9M by days 730, 1,096
  and 1,826, above the caps. Copper is exploratory, so no verdict rests on its cap.

## 5. Seeds, and what they can detect

**Seeds.** 0 to 31 for every method in both labs, as planned. Comparison 7 pairs the automated lab's seed s with the
conventional lab's seed s. Seeds are fixed now, and none are added or dropped after seeing results. Extra seeds for
`bofn7` and `gpbo7` (below) can only be added before the first five-year run.

**Year 1's paired spreads** (sd of the seeds' paired differences). Pilot: 8 seeds, the old noise handling, and the
random searches uncapped. In brackets, stage 0 with the new noise handling, where it has the pair (8 seeds
conventional, 4 automated). Misses score 365 days and the year-1 cap.

| Group | T90 days | T90 dollars | T95 days | T95 dollars | B | R |
|---|---|---|---|---|---|---|
| Automated, any two methods | 53 (45) | $304k ($347k) | 47 | $278k | 0.029 (0.041) | 0.049 (0.049) |
| Automated, `bofn7` − `gpbo7` (1) | 35 | $138k | 23 | $256k | 0.011 | 0.042 |
| Automated, `gpbo7` − `random_filtered` (5) | 50 (20) | $381k ($216k) | 56 | $345k | 0.033 (0.036) | 0.045 (0.045) |
| Conventional, any two methods | 54 (63) | $52k ($65k) | 37 | $32k | 0.155 (0.198) | 0.372 (0.244) |
| Conventional, `bofn7` − `gpbo7` (2) | 27 (70) | $53k ($98k) | 0 | $0 | 0.056 (0.173) | 0.391 (0.080) |
| Lab against lab (7; stand-in: `gpbo7` in both labs) | 70 | $597k | 56 | $345k | 0.063 | 0.287 |

**What is assumed past year 1, and why.** No run of PR 606's planners goes past day 365 yet. So the spread at a later
readout is assumed, two ways:

- **(a) As in year 1.** This holds if the runs that missed by day 365 reach the target soon after, or if both methods
  of a pair never reach it. It is the likely case for comparison 1 in the automated lab: `bofn7` and `gpbo7` reached
  T90 in all 16 of their pilot runs and T95 in 10 of them.
- **(b) As in the older grid.** There, the paired spread of days to within 5 % of the best grew from 56 days at day
  365 to 178, 301 and 567 days at days 730, 1,096 and 1,826 in the conventional lab. About half the runs were still
  short of it at day 1,826, the worst case for a restricted mean. (b) takes the grid's spread as a share of the
  horizon (days) or of its cap (dollars), times PR 606's horizon or cap. It is the likely case for the conventional
  lab, and for any pair with a weak method (the researcher-led campaign, random search). There, though, the
  difference itself will also be large.
- For B, (b) shrinks year 1's spread as the grid's did (to about a sixth in the conventional lab by day 1,826). R
  keeps year 1's spread in both, since the grid has no recommendation rule.
- The grid's planners and engine are older. It is a guide to how spreads grow, not to PR 606's values.

The pilot's and stage 0's spreads broadly agree for the automated lab. In the conventional lab, stage 0's spread of
days to T90 for `bofn7` − `gpbo7` was 70 days against the pilot's 27. So the pilot's conventional spreads may run low.
That matters little, since the conventional lab's year-5 power is set by (b).

**What 32 seeds detect**, with 80 % power, two-sided, at each measure's level at that readout (0.77 %: year 1's family
of 13; 1.43 %: the new year-5 family and the companions; 90 %: an exploratory interval). Each cell is (a) / (b); one
value means the two agree. Bold: a primary test. Lab against lab uses the stand-in's spread, since the pilot had no
researcher-led runs.

| Group | Measure | Day 365 | Day 730 | Day 1,096 | Day 1,826 |
|---|---|---|---|---|---|
| Automated, any two methods | T90 days | **35 d** (0.77 %) | 24 d / 57 d (90 %) | 24 d / 129 d (90 %) | 24 d / 275 d (90 %) |
| Automated, any two methods | T90 dollars | **$200k** (0.77 %) | $137k / $333k (90 %) | $137k / $626k (90 %) | $137k / $1.35M (90 %) |
| Automated, any two methods | T95 days | 21 d (90 %) | 21 d / 57 d (90 %) | 21 d / 129 d (90 %) | **29 d / 375 d** (1.43 %) |
| Automated, any two methods | T95 dollars | $125k (90 %) | $125k / $333k (90 %) | $125k / $626k (90 %) | **$170k / $1.84M** (1.43 %) |
| Automated, any two methods | B | 0.018 (1.43 %) | 0.013 / 0.009 (90 %) | 0.013 / 0.008 (90 %) | 0.018 / 0.009 (1.43 %) |
| Automated, any two methods | R | 0.030 (1.43 %) | 0.022 (90 %) | 0.022 (90 %) | 0.030 (1.43 %) |
| Automated, `bofn7` − `gpbo7` (1) | T90 days | **23 d** (0.77 %) | 16 d / 57 d (90 %) | 16 d / 129 d (90 %) | 16 d / 275 d (90 %) |
| Automated, `bofn7` − `gpbo7` (1) | T90 dollars | **$91k** (0.77 %) | $62k / $333k (90 %) | $62k / $626k (90 %) | $62k / $1.35M (90 %) |
| Automated, `bofn7` − `gpbo7` (1) | T95 days | 10 d (90 %) | 10 d / 57 d (90 %) | 10 d / 129 d (90 %) | **14 d / 375 d** (1.43 %) |
| Automated, `bofn7` − `gpbo7` (1) | T95 dollars | $115k (90 %) | $115k / $333k (90 %) | $115k / $626k (90 %) | **$156k / $1.84M** (1.43 %) |
| Automated, `bofn7` − `gpbo7` (1) | B | 0.007 (1.43 %) | 0.005 / 0.003 (90 %) | 0.005 / 0.003 (90 %) | 0.007 / 0.003 (1.43 %) |
| Automated, `bofn7` − `gpbo7` (1) | R | 0.026 (1.43 %) | 0.019 (90 %) | 0.019 (90 %) | 0.026 (1.43 %) |
| Conventional, any two methods | T90 days | 24 d (90 %) | 24 d / 80 d (90 %) | 24 d / 135 d (90 %) | **36 d / 373 d** (0.77 %) |
| Conventional, any two methods | T90 dollars | $23k (90 %) | $23k / $75k (90 %) | $23k / $112k (90 %) | **$34k / $290k** (0.77 %) |
| Conventional, any two methods | T95 days | 16 d (90 %) | 16 d / 45 d (90 %) | 16 d / 94 d (90 %) | 16 d / 215 d (90 %) |
| Conventional, any two methods | T95 dollars | $14k (90 %) | $14k / $44k (90 %) | $14k / $83k (90 %) | $14k / $183k (90 %) |
| Conventional, any two methods | B | 0.095 (1.43 %) | 0.070 / 0.019 (90 %) | 0.070 / 0.015 (90 %) | 0.095 / 0.017 (1.43 %) |
| Conventional, any two methods | R | 0.227 (1.43 %) | 0.167 (90 %) | 0.167 (90 %) | 0.227 (1.43 %) |
| Lab against lab (7) | T90 days | **46 d** (0.77 %) | 31 d / 38 d (90 %) | 31 d / 90 d (90 %) | **43 d / 272 d** (1.43 %) |
| Lab against lab (7) | T90 dollars | $268k (90 %) | $268k / $226k (90 %) | $268k / $547k (90 %) | $268k / $1.20M (90 %) |
| Lab against lab (7) | T95 days | 25 d (90 %) | 25 d / 38 d (90 %) | 25 d / 90 d (90 %) | 25 d / 200 d (90 %) |
| Lab against lab (7) | T95 dollars | $155k (90 %) | $155k / $226k (90 %) | $155k / $547k (90 %) | $155k / $1.20M (90 %) |
| Lab against lab (7) | B | 0.039 (1.43 %) | 0.028 / 0.016 (90 %) | 0.028 / 0.012 (90 %) | 0.039 / 0.018 (1.43 %) |
| Lab against lab (7) | R | 0.175 (1.43 %) | 0.129 (90 %) | 0.129 (90 %) | 0.175 (1.43 %) |

Per comparison (2 and 6, 5, and each primary test with its own spread), see [`seeds_y5.md`](seeds_y5.md)
sections 3 and 4. At day 1,826 the conventional primary tests detect 18 to 46 days and $34k to $47k under (a), or 373
days and $290k under (b). For comparisons 3 and 5 at day 1,826, (b)'s spreads matter less than it seems. If `expert`
or `random_filtered` never reaches T95, each such seed scores 1,826 days and $9.6M. Against `gpbo7` reaching it around
day 280 to 700, that gives differences of 1,100 days or more, far beyond what (b) can detect.

### BOFN against standard BO: what 48 or 64 seeds would buy

The smallest difference detected with 80 % power (Detects), and the equivalence margin shown with 80 % power when the
two are truly equal (Equivalence). Each cell is 32 / 48 / 64 seeds. The pilot's difference is at day 365 over 8 seeds;
"Seeds needed" is how many would detect one that size, with year 1's spread.

| Lab | Readout, measure (level) | Pilot's difference | Detects (a) | Detects (b) | Equivalence (a) | Equivalence (b) | Seeds needed |
|---|---|---|---|---|---|---|---|
| automated | 365, T90 days (0.77 %) | −3 d | 23 / 18 / 16 d | same | 19 / 15 / 13 d | same | 1,255 |
| automated | 365, T90 dollars (0.77 %) | +$36k | $91k / $73k / $62k | same | $73k / $59k / $51k | same | 189 |
| automated | 1,826, T95 days (1.43 %) | −24 d | 14 / 11 / 10 d | 375 / 301 / 258 d | 12 / 10 / 8 d | 325 / 263 / 227 d | 13 |
| automated | 1,826, T95 dollars (1.43 %) | −$136k | $156k / $126k / $108k | $1.84M / $1.47M / $1.27M | $136k / $110k / $95k | $1.60M / $1.29M / $1.11M | 42 |
| automated | B (1.43 %) | +0.001 | 0.007 / 0.005 / 0.005 | at day 1,826: 0.003 / 0.003 / 0.002 | – | – | 1,976 |
| automated | R (1.43 %) | −0.002 | 0.026 / 0.021 / 0.018 | same | – | – | 4,861 |
| conventional | 1,826, T90 days (0.77 %) | +11 d | 18 / 14 / 12 d | 373 / 298 / 256 d | 14 / 12 / 10 d | 301 / 243 / 210 d | 75 |
| conventional | 1,826, T90 dollars (0.77 %) | +$30k | $35k / $28k / $24k | $290k / $232k / $199k | $28k / $23k / $20k | $234k / $189k / $163k | 43 |
| conventional | 365, B (1.43 %) | −0.043 | 0.035 / 0.028 / 0.024 | at day 1,826: 0.006 / 0.005 / 0.004 | – | – | 23 |

What the extra seeds buy:

- **Everything narrows by the square root of the seed count.** 48 seeds detect differences about 18 % smaller than
  32 do, and 64 about 29 % smaller.
- **At day 365 no seed count in reach shows the pilot's difference.** It was −3 days and +$36k, which would take about
  1,255 and 189 seeds. Extra seeds would only tighten equivalence, from ±19 days and ±$73k at 32 seeds to ±13 days and
  ±$51k at 64. Both are already inside year 1's ±30 days and ±$150k. Year 1's tests stay on seeds 0 to 31 in any case
  (section 1).
- **At day 1,826 on T95, extra seeds matter if the spread stays near year 1's.** In year 1, BOFN reached T95 sooner
  and cheaper: −24 days and −$136k over 8 seeds, with the misses at day 365. A difference that size would take about
  13 seeds to detect in days and about 42 in dollars. So 32 seeds cover the days, and 48 would cover the dollars. 64
  adds little beyond 48. If the spread grows as in (b), no count up to 64 detects less than about 260 days or $1.3M.
- **In the conventional lab**, comparison 2's year-5 power is set by (b). 64 seeds bring the detectable difference
  from 373 days to 256, still large.
- **Cost**: 16 or 32 more five-year runs per method and lab, and oracles for seeds 32 to 47 or 32 to 63.
- **Recommendation**: 48 seeds (32 to 47) for `bofn7` and `gpbo7` in the automated lab, used for comparison 1's
  year-5 tests, if Sterling wants its dollars at T95 powered against a difference the size the pilot saw. Otherwise
  stay at 32. At day 365 the extra seeds would be reported beside year 1's tests, as exploratory. *Sterling to decide
  before the first five-year run.*

## 6. Confirmation and recommendation dates

Year 1's rule, repeated before each later readout. The job script already does this (`pilot606.py` lines 141 to 156,
commit af9cf62):

| Readout | Automated lab: repeats of the top three (65 and 35 days before) | Conventional lab: repeats (95 and 65 days before) | Recommendations |
|---|---|---|---|
| Day 365 | days 300, 330 (year 1's) | days 270, 300 (year 1's) | year 1's: days 120, 150, …, 330 and 365 |
| Day 730 | 665, 695 | 635, 665 | every 30 days from day 395 (395, 425, …, 1,805), and on each readout day (730, 1,096 and 1,826) |
| Day 1,096 | 1,031, 1,061 | 1,001, 1,031 | as above |
| Day 1,826 | 1,761, 1,791 | 1,731, 1,761 | as above |

- Each repeat date sends the top three alloys not already confirmed (`confirm606`'s rule).
- Copper has no confirmation step, as in year 1 (`twin/confirm606.py` lines 36 to 38). Its recommendations are
  reported by both rules without one.
- **Nothing before day 365 changes.** The added repeat dates start at day 635 and the added recommendation dates at
  day 395 (`pilot606.py` lines 147 to 156). The recommendation fits save and restore every random state, so they
  leave the run's draws untouched (`confirm606.py` lines 41 to 42). The engine readout added at day 365 only reports:
  it counts think time by readout (`twin/round6.py` lines 912 to 917; `twin/round6c.py` line 1405). The world is the
  same too: every run draws ten years of market and breakdowns whatever its length, and every campaign keeps the same
  ten-year horizon (`round6c.py` lines 127 and 1391 to 1396).
- The horizon check ([`../horizon/horizon_y5.py`](../horizon/horizon_y5.py)) compares a 365-day and a 1,826-day run
  of one seed up to the same hour. It must find no difference before the five-year runs are used. A difference would
  mean the horizon leaks into what the lab does in year 1.

## 7. Two views of the same runs

1. **Keep going for five years.** No lab stops (section 8, item 8). At each readout, per method: B and B as a share of
   the oracle, R, tests of new alloys, and the campaign's direct spend. That spend includes stock still on the shelf,
   which the readouts record (`metal_left_usd`, `cons_left_usd`). Also the lab's own costs (capital, facility, labor),
   outside the benchmark's dollars, and what was spent and tested after each target was first reached. Curves of B and
   R against days and against dollars, as a mean and a 90 % band per method.
2. **Time and money to each target.** As if the lab had stopped at the target: days and dollars to T85, T90, T95,
   T98, T1 and T2, restricted at each readout with its caps. Also the share that reached, medians among those that
   did, and the share reached against days and against dollars. And the first day, and the dollars, at which R
   reached T90 and T95. R is read on the recommendation dates, so that is to within 30 days.

Both views are exploratory, apart from the primary tests in section 3.

## 8. Does the twin still make sense past year 1?

Read from the engine's code and the runs so far. Paths are under `vertical-lab/`.

1. **Money never binds.** `Campaign6.budget_left` and `Campaign6.plan` return infinity (`twin/round6.py:550-554`):
   "Money isn't limited for either lab; it's tracked" (`round6.py:6`). Round 6c's campaigns inherit this
   (`twin/round6c.py:879`, `twin/round6b.py:256`). The base spending plan (`twin/campaign.py:384-393`: 15 % of the
   budget at day 0, all of it by 75 % of the horizon) is never consulted. With the ten-year horizon it would have
   allowed 26 % of the budget by day 365 and 72 % by day 1,826. Stock is reordered at its reorder point with no money
   rule and no trimming to the horizon (`round6.py:634-647`). So spending in years 2 to 5 follows the lab's pace, not
   a plan.
2. **The campaigns plan for ten years.** Every campaign is made with a ten-year horizon, and every run draws ten
   years of market and breakdowns (`round6c.py:127`, `1391-1396`; `twin/round5.py:1015`, `1019`). A five-year run is
   the first half of a ten-year one. At each readout some stock bought for later work is on the shelf. It counts in
   the dollars, as in year 1, and the readouts record it (`round6c.py:1491-1492`, `1622-1623`).
3. **Prices.** In the "historical" market every run uses (`round6c.py:1388`), services and consumables without a
   commodity get 3 % dearer each year (`twin/supply.py:202`, `291`, `318`), about 16 % by year 5. Metals follow a
   random walk with no drift, at USGS volatility, with a 2022-type shock about once every 6 to 7 years per metal.
   Scandium falls 10 % a year (`supply.py:209-214`). The market is drawn per seed (`round5.py:1015`), so every method
   at a seed sees the same prices, in both labs. Paired differences carry no market luck.
4. **Labor, facility and staffing are flat.** The lab's labor and facility are booked weekly at constant dollars a
   year (`round6.py:1081-1094`): no raises, no turnover, no drift. Staffing never changes: one technician and a
   quarter of a research engineer in the automated lab, a tenth of a technician in the conventional one
   (`twin/econ.py:94-99`). Capital is the build-out's payments only, and nothing is bought again
   (`round6.py:1056-1064`). These are the lab's own costs, outside the benchmark's dollars. In the older grid they
   ran about $0.68M a year after year 1 in the automated lab, and $0.11M to $0.13M in the conventional one
   ([`history_y5.md`](history_y5.md) section 2).
5. **Wear and upkeep are flat.** Breakdowns come at constant rates (`twin/facility.py:322-327`), so machines don't
   age. Equipment lasts 5 to 20 years (`econ.py:110`, `142-301`). Upkeep due every few years (catalyst modules about
   every 3 years, the glovebox purifier every 3, SEM pumps every 3 to 5) is "not booked by the model"
   (`upkeep.py:442-460`). The twin carries upkeep only as the technician's fixed 31 hours a week (`econ.py:95-96`;
   `twin/cloud.py:213`). So years 2 to 5 have no extra downtime or cost from aging. That is a limit to state beside
   the results, not a reason to change the runs.
6. **Expected pace and money in years 2 to 5.**
   - The automated lab sped up through year 1. At its last quarter's pace a method tests about 1,000 aluminum alloys
     a year (`bofn7` about 1,330, `gpbo7` about 990) and spends $0.8M to $1.1M a year on them
     ([`history_y5.md`](history_y5.md) section 1).
   - The conventional lab tests about 75 a year, at about $0.18M.
   - In the older grid, the automated lab's aluminum pace after year 1 held at its late-year-1 level (about 560 to
     580 a year). So the pilot's last quarter is a fair guide.
   - Days and dollars partly reflect pace. BOFN tests about a third more alloys a day than standard BO, and spends
     faster. That is why both days and dollars are measured.
7. **Copper barely starts in year 1.**
   - In the automated lab, copper's first model decision came on day 271 (median; range 226 to 362). It tested 34
     copper alloys on average, and 3 of 56 runs tested none ([`history_y5.md`](history_y5.md) section 1). Stage 0
     agrees (first decisions on days 233 to 360).
   - In the older grid the automated lab tested about 280 copper alloys a year in years 2 to 5, at $1.2M to $1.3M a
     year. So copper becomes a real second campaign from year 2, sharing the lab's stations with aluminum.
   - The conventional lab's copper stays nearly idle: 1.5 tests in year 1, 1 to 6 a year in the grid.
   - Copper stays exploratory at every readout.
8. **No stopping rule, and the planners keep going.** No lab stops (`round6c.py:60`, decision 5). The BO planners
   pick the largest expected improvement per dollar (`twin/opt/bo7.py:26-27`). There is no threshold below which
   they stop: near the best alloy the expected improvements shrink, but the best of them is still tested. The random
   searches never stop. So after a near-best alloy is found, tests and spending go on at the lab's pace to day
   1,826. Section 7's first view reports that.
9. **The researcher-led planner runs out of moves.**
   - PR 606's `expert` is round 6g's (`twin/opt/arms_s0.py:449-451`). It tries one factor at a time around the best
     alloy, then smaller steps, then the next known system, then up to 400 random two-factor moves. When all are used
     or screened out it returns nothing (`twin/opt/expert6.py:170-202`), and its meeting chooses no new alloy
     (`expert6.py:216-255`).
   - In the older grid, the automated lab's `expert` tested 128, 118, 12, 0 and 0 aluminum alloys in years 1 to 5.
     The conventional lab's tested 86, 98, 46, 11 and 2 ([`history_y5.md`](history_y5.md) section 2).
   - In stage 0, the automated lab's `expert` copper campaign was already on random two-factor moves in year 1: 2,357
     of them, 40 copper compositions chosen, one tested by day 365 (`vertical_expert_s0`'s row, `policy_counts`).
   - So from about year 2, comparisons 3, 4 and 7 compare against a group that has stopped.
   - *Sterling to decide before the first five-year run.* Either keep `expert` as it is and report each run's last
     new composition day (recommended: it is the planner year 1 uses, and running out of ideas is a real outcome), or
     give it a way to continue, which must then act only after day 365 so that year 1 is unchanged.
10. **Computing time past 2,000 rows is extrapolated.** Each planner's computing is charged as simulated time (the
    job turns this on: `round6c`'s `think`, set by `r6c=True` in `pilot606.py:392`). The laws behind it were fitted up
    to 2,000 rows: "Past n = 2,000 every law is extrapolated" (`twin/opt/think6.py:51`). A MAP fit costs about
    128 s x (n/1000)^3 on the reference machine (`think6.py:53`, `78-81`): 17 minutes at 2,000 rows, 3.2 hours at
    4,500. Fits are redone when the rows grow 10 % (`bo7.py:796`; porosity 5 %, `pilot606.py:159`).
    - At the automated lab's pace, aluminum passes 2,000 rows around days 770 to 950 and reaches about 4,000 to 6,000
      by year 5. So think time in years 3 to 5 rests on extrapolated laws.
    - It stays small against the calendar (hours at a time, every few months), so results shouldn't hinge on it. The
      report should still give each run's think time by readout, which the engine records (`round6.py:912-917`).
    - Plan item 8, a capped GP past year 1, is still open. If adopted, it must be fixed before the first five-year run
      and apply to every GP method alike.
11. **Scale-up stages.** When the lab's own reading of an alloy reaches round 4's second target, the alloy enters the
    scale-up stages: a gas-atomized lot, the validation network, then an application test. One alloy at a time per
    campaign goes through, alongside discovery (`twin/round4.py:255-270`, `1127-1150`).
    - Their money is a line of its own, outside the benchmark's dollars. It goes to `scale_usd` and the category
      report, never to the campaign's spend (`round4.py:1146-1148`; `round6.py:612-615`, `1019-1026`;
      `campaign.py:187-189`).
    - They do use the lab's stations (the in-house printer, 8 hours per alloy). There will be more of them in years 2
      to 5, and more for methods that find good alloys sooner. The effect is small; report their count.
12. **The engine's own readouts use an older oracle.** Round 6c's `within` readouts use bench2's oracle
    (`round6c.py:1590-1594`), not PR 606's per-seed one. PR 606's targets must come from `oracle606.json`, computed by
    the analysis script, as `target606.py` did for year 1.

## 9. For Sterling to confirm or decide, before the first five-year run

1. The caps' valve (section 4): the same as year 1's.
2. The equivalence margins for comparison 1 on T95 at day 1,826: ±30 days and ±$150k (section 3).
3. The researcher-led planner: keep it as it is (recommended), or let it continue after day 365 (section 8, item 9).
4. 48 seeds for `bofn7` and `gpbo7` in the automated lab, or stay at 32 (section 5).
5. A closing date for the fallback (section 3).
6. Plan item 8, a capped GP past year 1 (section 8, item 10).

One thing must be done regardless: the oracles for seeds 8 to 31 (section 2).

## 10. Files

In this folder: `analysis_y5.md` (this file); `history_y5.py`, `history_y5.json`, `history_y5.md`; `seeds_y5.py`,
`seeds_y5.json`, `seeds_y5.md`. To regenerate, from `vertical-lab/`:

```
python out/twin6/checks/pilot606/y5/analysis/history_y5.py pilot    # then grid, then report; one at a time
python out/twin6/checks/pilot606/y5/analysis/seeds_y5.py
```
