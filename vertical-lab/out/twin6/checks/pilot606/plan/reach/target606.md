# PR 606 plan: days and dollars to a fixed target as the main measure

<!-- uncapped606 -->
> **Marked on 2026-12-31:** the pilot's random searches (`random_filtered`, `random_uniform`) drew their designs from a region without aluminum's mineral-burden cap, which every other arm's region has (stage 0's fault 2, [`faults_s0.md`](../../stage0/faults/faults_s0.md)). They were not rerun. Wherever this report's tables show them, they are marked † *uncapped*; stage 0's and stage 2's random searches have the cap. Text written before this note refers to the uncapped versions too.


**Updated on 2026-12-31: the pilot's 120th run is in.** `vertical_gpbo7_cal_s6` finished in stage 0 ([`../../stage0/finish/`](../../stage0/finish/)), and
[`target606.py`](target606.py) was rerun, so its tables ([`target_tables606.md`](target_tables606.md)), `target606.json` and the figure now
cover all 120 runs. The text below quotes the 119-run numbers; the changes are small. In the automated lab: T90 is
reached in 36 of 56 run-campaigns (was 35 of 55); the paired sd of days to T90 is 53 days (was 54) and of dollars $304k
(was $307k); the smallest detectable difference at 32 seeds, corrected, is still 35 days and now $200k (was $202k). The
seed recommendation doesn't change. Everything is simulated.

**Changed on 2026-12-31, after seeing the pilot.** Sterling asked for time and money to reach a target to be a main
measure of the benchmark, since B at one year can't separate the leading planners in the automated lab, and the talk's
claim was about reaching a good alloy for less. This note fixes the target first (section 1), then measures days and
dollars to it in the pilot's 119 finished runs, re-estimates the seeds, and proposes new text for the plan's sections
6 and 7 ([section 9](#9-drop-in-text-for-plan606md-sections-6-and-7), delimited). Everything is simulated. The truth
is read only for scoring.

Files, all in this directory:

- [`target606.py`](target606.py) makes every number, table and the figure here (`cd vertical-lab && python
  out/twin6/checks/pilot606/plan/reach/target606.py`, about 47 CPU-s);
- [`target606.json`](target606.json) has every run's day and dollars to every target, the summaries and the power
  figures;
- [`target_tables606.md`](target_tables606.md) has the generated tables, pasted below as they are;
- [`fig_target_reach606.png`](fig_target_reach606.png) is the figure.

## 1. The target rule, fixed before any method's days or dollars

**What I looked at before fixing it, and nothing more.** [`oracle606.json`](../../oracle/oracle606.json) (each seed's
oracle, best reference alloy and T2), and for each lab how many of its runs together, every method pooled and never
split by method, reach each candidate by day 365. I had also read the pilot's B at day 365 by method
([`results606.md`](../../results/results606.md)), as Sterling had. No candidate was added or dropped after the
per-method numbers below were computed.

| Candidate | Automated lab: runs reaching it, all methods pooled | Conventional lab |
|---|---|---|
| T85, 85 % of the oracle | 43 of 55 | 25 of 64 |
| **T90, 90 % of the oracle** | **35 of 55** | **9 of 64** |
| T95, 95 % of the oracle | 18 of 55 | 1 of 64 |
| T1, the best reference alloy at its best settings | 39 of 55 | 23 of 64 |
| T2, halfway from T1 to the oracle | 23 of 55 | 4 of 64 |

**The rule.**

- **Main target, T90: 90 % of the seed's oracle**, step 5's strengthened oracle, which no run reaches (the largest
  best/oracle of 100 run-campaigns is 0.970). One value per seed and campaign, the same in both labs and for every
  method. T85, T95, T1 and T2 are reported beside it as exploratory.
- **Reaching.** A run reaches a target with the first test result of a new alloy (not a reference alloy: the row's
  `ref` flag, as for B) whose **true** utility is at or above it. The true utility is `Campaign.demonstrated`'s `u`,
  the twin's score of that tested part as the row stores it (4 decimals). The lab's reading never counts, so a misread
  test can't reach a target. A lucky part barely can: step 5 re-scored 55 runs' best parts the oracle's way and found
  each within 0.0006 of what the run recorded.
- **Days**: the day that test's result came back (its release, `t_h`).
- **Dollars**: the campaign's cumulative direct spend at that moment: stock, consumables, partners and services, the
  definition of the row's own `spend_to_target`. It includes the opening stock bought on day 0 (automated $449k–491k,
  mean $467k; conventional $75k–93k, mean $83k). That is the same for every method at a seed, so paired differences
  don't depend on it. The lab's fixed costs (capital, facility, labor) are not in it.
- **Runs that never reach it.** On days, a run that hasn't reached the target by day 365 scores 365 (the restricted
  mean). On dollars it scores the lab's **cap**: the largest year-end spend among all that lab's runs, every method
  pooled, rounded up to the next $0.1M. That is $1.4M in the automated lab (largest $1.317M), $0.3M in the
  conventional lab (largest $0.267M), and $1.4M when the labs are compared. A run that reaches the target scores
  min(dollars, cap).
- **Why a common cap, not each run's own year-end spend.** Censoring at a run's own spend would score a run that
  never got there at whatever it happened to spend, so a planner that spent little and found nothing would look cheap.
  A common cap scores every miss alike, at no less than any run spent in the year. The restricted means are then the
  areas above the share-reached curves: up to day 365 on days, up to the cap on dollars.

**Why T90, on the rule's own merits:**

- *Even difficulty.* T90 is the same share of the best possible alloy in every seed. T1 runs from 0.82 to 0.94 of the
  oracle, with how good the seed's reference alloys happen to be, and T2 from 0.91 to 0.97. Seed 3's T2, at 0.968, is
  at the edge of the best any run has ever reached (0.970). A target tied to the references partly measures the seed's
  luck.
- *A discovery.* T90 is above the best reference alloy in 6 of the 8 seeds (not in seeds 3 and 6, whose references
  are unusually good), so reaching it means beating what is known in most seeds. T85 is above it in only 2 of 8.
- *Reachable.* 35 of the 55 automated runs reach T90 within the year, so it can separate methods there. T95, reached by
  18 of 55, would be mostly censored even in the automated lab.
- *Its cost, known before choosing.* In the conventional lab only 9 of 64 runs reach T90 in year 1. Even T1, the
  lowest target that is a discovery in every seed, is reached by only 23 of 64 there. That comes from a year of about
  50 tests, not from any method, and it is why the proposal judges the conventional lab at its five-year horizon
  (section 8).

### The targets, per seed (aluminum; from oracle606.json only)

| Seed | Oracle | T85 | **T90** | T95 | T1, best reference (share of the oracle) | T2 (share) | T90 above T1? |
|---|---|---|---|---|---|---|---|
| 0 | 0.8977 | 0.7630 | **0.8079** | 0.8528 | 0.7779 (0.867) | 0.8378 (0.933) | yes |
| 1 | 0.8896 | 0.7562 | **0.8006** | 0.8451 | 0.7425 (0.835) | 0.8160 (0.917) | yes |
| 2 | 0.8830 | 0.7505 | **0.7947** | 0.8388 | 0.7621 (0.863) | 0.8225 (0.931) | yes |
| 3 | 0.8998 | 0.7648 | **0.8098** | 0.8548 | 0.8420 (0.936) | 0.8709 (0.968) | **no** |
| 4 | 0.8775 | 0.7459 | **0.7897** | 0.8336 | 0.7819 (0.891) | 0.8297 (0.946) | yes |
| 5 | 0.9142 | 0.7771 | **0.8228** | 0.8685 | 0.7505 (0.821) | 0.8323 (0.910) | yes |
| 6 | 0.8933 | 0.7593 | **0.8040** | 0.8486 | 0.8209 (0.919) | 0.8571 (0.959) | **no** |
| 7 | 0.8895 | 0.7561 | **0.8005** | 0.8450 | 0.7613 (0.856) | 0.8254 (0.928) | yes |

**The pilot's rows recorded days and dollars to round 7's targets, not these.** Their `spend_to_target` used
`targets7` (the `a7` switch `targets`). On seeds 0–3, whose round 7 values `oracle606.json` keeps, all 120 of the rows'
T1 and T2 days are exactly where the tests first cross round 7's values. Step 5's T1 gives a different day in 14 of
the 119 runs. So `results606.md`'s counts of runs reaching T1 and T2 are on round 7's targets. Everything here
recomputes every target from the tests, and a spot check of 20 runs against the trace's own true values agrees to the
rows' rounding.

## 2. In short

- **The automated lab.** `gpbo7` (8 of 8 runs), `gpbo7_cal` (7 of 7) and `bofn7` (8 of 8) all reach T90 within the
  year, at a restricted mean of 259, 260 and 256 days and $648k, $653k and $684k (after the opening stock: $181k,
  $190k and $217k). **Days and dollars don't separate the three either.** `bofn7` minus `gpbo7` is −3 days [−27, +20]
  and +$36k [−57, +128]; `gpbo7_cal` minus `gpbo7` is −3 days and −$2k. They do separate the weaker methods:
  `gpbo7_ei` 291 days, feasible-only random 310 (4 of 8 reach T90), `gpbo7_score` 360 (1 of 8), uniform random never.
- **The conventional lab.** In a year of about 50 tests only 9 of 64 runs reach T90, and six of its eight methods reach
  it in at most 1 of 8 runs. At year 1 the measure is mostly "never", so there it is too censored to be primary. It
  needs the five-year horizon (stage 3).
- **Noise.** The paired sd is 54 days and $307k in the automated lab. After a correction over 13 primary tests, 16
  seeds detect 53 days and $306k, and 32 seeds 35 days and $202k. Two strong planners vary less (`bofn7` against
  `gpbo7`: 35 days, $138k).
- **Against B.** For every main comparison the pilot can stand in for, B needs as few seeds as days or dollars, or
  fewer. For automated standard BO against feasible-only random it is 5 seeds on B, 10 on days and 9 on dollars
  (unadjusted). Days and dollars answer the talk's question; they don't buy power.
- **The proposal** (sections 8 and 9). Days and dollars to T90 are primary: 13 tests, Holm at 10 %. B and R become
  companions. The seven comparisons stay, with the conventional lab's three judged at day 1,826. The four methods in
  the automated lab's comparisons 1, 3, 5 and 7 get 32 seeds (about 450 CPU-h more). Comparison 1 is also read for
  equivalence.
- **Why the truth.** Had the lab's own readings been used, 29 of 55 automated runs would have been credited with T90
  earlier than the truth (by a median of 22 days, up to 143), and 8 with an alloy that never truly reached it. In the
  conventional lab it would have been 7 and 14 of 64.

## 3. Days and dollars to T90, by lab and method

### Days and dollars to T90, by lab and arm (aluminum, day 365; dollar caps: automated $1.4M, conventional $0.3M)

| Lab | Arm | Runs | Reached by day 365 | Restricted mean days [90 % CI] | Median days [90 % CI] | Restricted mean dollars, $k [90 % CI] | Median dollars, $k [90 % CI] | B, mean (companion) |
|---|---|---|---|---|---|---|---|---|
| automated | `gpbo7` | 8 | 8/8 | 259 [233, 285] | 240 [217, 291] | 648 [585, 712] | 619 [574, 706] | 0.852 |
| automated | `gpbo7_cal` | 7 | 7/7 | 260 [222, 297] | 239 [205, 361] | 653 [538, 769] | 611 [502, 922] | 0.852 |
| automated | `gpbo7_score` | 8 | 1/8 (censoring dominates) | 360 [350, 370] | never [never, never] | 1316 [1157, 1475] | never [never, never] | 0.781 |
| automated | `gpbo7_ei` | 8 | 7/8 | 291 [250, 331] | 290 [220, 341] | 806 [625, 988] | 706 [605, 932] | 0.834 |
| automated | `bofn7` | 8 | 8/8 | 256 [216, 295] | 237 [228, 307] | 684 [610, 758] | 654 [626, 765] | 0.853 |
| automated | `random_filtered` † | 8 | 4/8 | 310 [270, 351] | 280 [240, never] | 1068 [815, 1322] | 945 [590, never] | 0.793 |
| automated | `random_uniform` † | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 1400 [1400, 1400] | never [never, never] | 0.616 |
| conventional | `gpbo7` | 8 | 3/8 | 327 [280, 374] | never [296, never] | 250 [202, 298] | never [175, never] | 0.789 |
| conventional | `gpbo7_cal` | 8 | 1/8 (censoring dominates) | 336 [282, 391] | never [never, never] | 277 [233, 321] | never [never, never] | 0.754 |
| conventional | `gpbo7_score` | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 300 [300, 300] | never [never, never] | 0.534 |
| conventional | `gpbo7_ei` | 8 | 1/8 (censoring dominates) | 362 [356, 368] | never [never, never] | 291 [275, 308] | never [never, never] | 0.718 |
| conventional | `bofn7` | 8 | 1/8 (censoring dominates) | 338 [287, 389] | never [never, never] | 280 [241, 318] | never [never, never] | 0.746 |
| conventional | `saasbo7` | 8 | 3/8 | 340 [299, 380] | never [343, never] | 260 [220, 300] | never [207, never] | 0.794 |
| conventional | `random_filtered` † | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 300 [300, 300] | never [never, never] | 0.658 |
| conventional | `random_uniform` † | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 300 [300, 300] | never [never, never] | 0.166 |

Median: the day (or dollars) by which half the runs had reached T90, where the curve crosses 50 %. Its interval is distribution-free, from order statistics (8 runs: the 2nd and 7th, 93 % coverage; 7 runs: the 1st and 7th, 98 %). "never": not reached by day 365. Restricted means: 90 % t-intervals, which can pass the horizon or the cap.

![Share of runs that reached T90 against days and against dollars, every method, each lab (pilot, 8 seeds,
simulated)](fig_target_reach606.png)

- **The automated lab's three leaders cross together.** Half of the `gpbo7`, `gpbo7_cal` and `bofn7` runs had reached
  T90 by days 240, 239 and 237, and every run by day 362. The first crossing in the lab is on day 161. On dollars the
  three overlap the same way, from about $500k (just above the opening stock) to $920k.
- **Dollars are the noisier of the two.** The stock is bought in lumps (single orders of $70k–80k), and a miss scores
  the cap, $1.4M, against about $650k for a hit. In the automated lab the dollar sd is about half of what the leaders
  spend in all (and more than they spend after day 0); the day sd is about a fifth of the days they take.
- **Where censoring dominates** (at most 2 of 8 runs reach T90 by day 365). Automated: `random_uniform` (0 of 8) and
  `gpbo7_score` (1 of 8); feasible-only random reaches it in half its runs. Conventional, year 1: every method but
  `gpbo7` and `saasbo7` (3 of 8 each). Comparisons involving these mostly compare the share that got there. Copper is
  censored nearly everywhere (section 7).

## 4. Paired comparisons and seeds

### Paired sd and the smallest difference detectable at 80 % power (aluminum, T90, day 365)

Unadjusted: two-sided 5 %. Main: Bonferroni over the 7 main comparisons at a 10 % family-wise level (1.43 % each). Proposed: over the 13 primary tests (days for all seven comparisons, dollars for the six within a lab; 0.77 % each). Holm is never less powerful.

| Measure | Scope | Paired sd | Pairs (with no difference at all) | 8 seeds | 16: unadj. / 7 / 13 | 24: unadj. / 7 / 13 | 32: unadj. / 7 / 13 |
|---|---|---|---|---|---|---|---|
| days to T90 | automated | 54 d | 15 (0) | 62 d | 40 d / 49 d / 53 d | 32 d / 39 d / 42 d | 27 d / 33 d / 35 d |
| days to T90 | conventional | 54 d | 21 (1) | 63 d | 41 d / 50 d / 54 d | 32 d / 39 d / 42 d | 28 d / 33 d / 36 d |
| days to T90 | lab against lab | 70 d | 1 (gpbo7) | 80 d | 52 d / 64 d / 69 d | 42 d / 50 d / 54 d | 36 d / 43 d / 46 d |
| dollars to T90 | automated | $307k | 15 (0) | $355k | $230k / $281k / $306k | $183k / $221k / $239k | $157k / $188k / $202k |
| dollars to T90 | conventional | $52k | 21 (1) | $60k | $39k / $48k / $52k | $31k / $37k / $40k | $27k / $32k / $34k |
| dollars to T90 | lab against lab | $597k | 1 (gpbo7) | $690k | $448k / $547k / $595k | $357k / $430k / $464k | $305k / $365k / $393k |
| reached T90 (0/1) | automated | 42 pp | 15 (3) | 49 pp | 32 pp / 39 pp / 42 pp | 25 pp / 30 pp / 33 pp | 22 pp / 26 pp / 28 pp |
| reached T90 (0/1) | conventional | 42 pp | 21 (4) | 48 pp | 31 pp / 38 pp / 42 pp | 25 pp / 30 pp / 33 pp | 21 pp / 26 pp / 28 pp |
| reached T90 (0/1) | lab against lab | 52 pp | 1 (gpbo7) | 60 pp | 39 pp / 47 pp / 52 pp | 31 pp / 37 pp / 40 pp | 26 pp / 32 pp / 34 pp |
| B (companion) | automated | 0.029 | 15 (0) | 0.033 | 0.021 / 0.026 / 0.029 | 0.017 / 0.021 / 0.022 | 0.015 / 0.017 / 0.019 |
| B (companion) | conventional | 0.155 | 21 (0) | 0.179 | 0.116 / 0.142 / 0.154 | 0.092 / 0.111 / 0.120 | 0.079 / 0.095 / 0.102 |
| B (companion) | lab against lab | 0.063 | 1 (gpbo7) | 0.073 | 0.047 / 0.058 / 0.063 | 0.038 / 0.045 / 0.049 | 0.032 / 0.039 / 0.041 |

Dollars in the lab-against-lab row use the common cap ($1.4M) and are exploratory in the proposal.

- **B's rows reproduce [`seeds606.md`](../seeds606.md) exactly** (0.029, 0.155, 0.063), so the two analyses read the
  same runs the same way.
- **The conventional lab's sd of 54 days at year 1 says little.** It comes from the few runs that reach T90 and
  whether they fall on the same seeds; a pair of methods that never reach it shows no difference at all.
- **The sd pooled over all pairs is larger than between two strong planners.** Pairs with a method that misses often
  differ by its timing plus the miss. Between `bofn7` and `gpbo7` the sd is 35 days and $138k, so 32 seeds detect
  about 23 days and $91k between them.

### The pilot's paired differences (a minus b, 8 seeds unless stated, 90 % t-interval; aluminum, T90)

Seeds: how many paired seeds a two-sided t-test needs for 80 % power against the pilot's own mean difference with that pair's own sd (in brackets after each interval), unadjusted / over 7 / over 13. For scale only: 8 seeds make both the mean and the sd rough. Equivalence: the margin a paired TOST at 90 % would establish with 80 % power at 32 seeds if the true difference were 0, with that pair's sd.

| Comparison | Lab | a minus b | Days [90 % CI] (sd) | Seeds | Equivalence at 32 seeds | Dollars, $k [90 % CI] (sd) | Seeds | Reached (pp) | B [90 % CI] (sd) | Seeds (B) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | automated | `bofn7` minus `gpbo7` | -3 [-27, +20] (35) | 801 / 1106 / 1255 | ±19 d | +36 [-57, +128] (138) | 120 / 166 / 189 | +0 [+0, +0] | +0.001 [-0.006, +0.008] (0.011) | 1456 / >2000 / >2000 |
| 2 | conventional | `bofn7` minus `gpbo7` | +11 [-7, +29] (27) | 48 / 66 / 75 | ±14 d | +30 [-6, +65] (53) | 27 / 38 / 43 | -25 [-56, +6] | -0.043 [-0.080, -0.005] (0.056) | 16 / 23 / 26 |
| 5 | automated | `gpbo7` minus `random_filtered` † | -51 [-85, -18] (50) | 10 / 14 / 16 | ±27 d | -420 [-675, -165] (381) | 9 / 13 / 14 | +50 [+14, +86] | +0.059 [+0.037, +0.081] (0.033) | 5 / 7 / 8 |
| 6 | conventional | `gpbo7` minus `random_filtered` † | -38 [-85, +9] (70) | 29 / 40 / 46 | ±37 d | -50 [-98, -2] (72) | 18 / 26 / 29 | +38 [+3, +72] | +0.131 [+0.042, +0.219] (0.133) | 11 / 15 / 17 |
| expl. | automated | `gpbo7_cal` minus `gpbo7` (n 7) | -3 [-23, +16] (27) | 479 / 662 / 751 | ±14 d | -2 [-88, +85] (118) | >2000 / >2000 / >2000 | +0 [+0, +0] | +0.005 [-0.009, +0.019] (0.019) | 104 / 143 / 162 |
| expl. | automated | `bofn7` minus `gpbo7_cal` (n 7) | +0 [-34, +35] (47) | >2000 / >2000 / >2000 | ±25 d | +35 [-86, +156] (165) | 176 / 243 / 276 | +0 [+0, +0] | -0.005 [-0.016, +0.007] (0.016) | 100 / 139 / 157 |
| expl. | conventional | `gpbo7_cal` minus `gpbo7` | +9 [-11, +29] (30) | 83 / 115 / 131 | ±16 d | +27 [-10, +64] (55) | 35 / 48 / 55 | -25 [-56, +6] | -0.035 [-0.073, +0.003] (0.057) | 23 / 32 / 36 |
| expl. | conventional | `saasbo7` minus `gpbo7` | +13 [-7, +32] (29) | 44 / 60 / 68 | ±15 d | +10 [-40, +61] (75) | 432 / 596 / 677 | +0 [-51, +51] | +0.006 [-0.014, +0.025] (0.029) | 216 / 298 / 339 |
| 7 (stand-in) | both | `automated gpbo7` minus `conventional gpbo7` | -68 [-114, -21] (70) | 11 / 15 / 17 | ±37 d | -289 [-689, +111] (597) | 36 / 50 / 57 | +62 [+28, +97] | +0.063 [+0.021, +0.105] (0.063) | 10 / 14 / 16 |

What the pilot says, comparison by comparison:

- **1, the automated lab, BOFN against standard BO.** No difference on any measure: −3 days, +$36k, the same share
  reaching (8 of 8 each), +0.001 in B. With that pair's sd, a true gap of 3 days would need 800 seeds or more; the
  question it can answer is equivalence. At 32 seeds a paired two one-sided test at 90 % shows equivalence within ±19
  days (±29 with the pooled sd) and ±$73k (±$163k) with 80 % power if the two are equal.
- **5, the automated lab, standard BO against feasible-only random.** 51 days and $420k sooner, and 50 points more
  runs reach T90. Detectable at 16 seeds after the correction over 13 (16 seeds needed on days, 14 on dollars); B
  needs 7 after its own correction over 7.
- **2 and 6, the conventional lab at year 1.** BOFN is 11 days slower and $30k dearer than standard BO, and reaches
  T90 in 2 fewer runs of 8; B says the same more clearly (−0.043 [−0.080, −0.005]). Standard BO beats feasible-only
  random by 38 days [−85, +9] and $50k. With most runs never reaching T90, these are mostly differences in the share
  that got there.
- **7, the lab against lab (`gpbo7` in both labs, standing in for the researchers).** The automated lab is 68 days
  sooner [−114, −21], and 62 points more runs reach T90. Days detect this about as well as B (11 against 10 seeds
  unadjusted). Dollars don't (36 seeds): the automated lab spends about $650k to get there, while the conventional
  lab's misses score the $1.4M cap.

## 5. The other targets (exploratory)

### The other targets (exploratory): share reaching, and the difference detectable at 16 / 32 seeds after the correction over the 13 primary tests

| Target | Lab | Runs reaching by day 365 (all arms) | Arms reaching in at most 2 runs | Days: paired sd | 16 / 32 seeds | Dollars: paired sd | 16 / 32 seeds |
|---|---|---|---|---|---|---|---|
| T90 (main) | automated | 35/55 | `gpbo7_score`, `random_uniform` † | 54 d | 53 / 35 d | $307k | $306k / $202k |
| T90 (main) | conventional | 9/64 | `gpbo7_cal`, `gpbo7_score`, `gpbo7_ei`, `bofn7`, `random_filtered` †, `random_uniform` † | 54 d | 54 / 36 d | $52k | $52k / $34k |
| T85 | automated | 43/55 | `random_uniform` † | 43 d | 43 / 28 d | $272k | $271k / $179k |
| T85 | conventional | 25/64 | `gpbo7_score`, `gpbo7_ei`, `random_filtered` †, `random_uniform` † | 79 d | 78 / 52 d | $73k | $73k / $48k |
| T95 | automated | 18/55 | `gpbo7_score`, `random_filtered` †, `random_uniform` † | 46 d | 46 / 31 d | $281k | $280k / $185k |
| T95 | conventional | 1/64 | `gpbo7`, `gpbo7_cal`, `gpbo7_score`, `gpbo7_ei`, `bofn7`, `saasbo7`, `random_filtered` †, `random_uniform` † | 37 d | 36 / 24 d | $32k | $32k / $21k |
| T1 | automated | 39/55 | `random_uniform` † | 63 d | 63 / 41 d | $301k | $300k / $198k |
| T1 | conventional | 23/64 | `gpbo7_score`, `random_filtered` †, `random_uniform` † | 73 d | 73 / 48 d | $69k | $69k / $46k |
| T2 | automated | 23/55 | `gpbo7_score`, `random_filtered` †, `random_uniform` † | 49 d | 49 / 32 d | $284k | $283k / $187k |
| T2 | conventional | 4/64 | `gpbo7`, `gpbo7_cal`, `gpbo7_score`, `gpbo7_ei`, `bofn7`, `saasbo7`, `random_filtered` †, `random_uniform` † | 37 d | 36 / 24 d | $40k | $40k / $26k |

The other targets don't change the picture. T85 and T1 are reached more often in the conventional lab (25 and 23 of
64), but T85 is not a discovery in 6 of the 8 seeds, and T1's difficulty varies with the seed. T95 and T2 are almost
never reached there, and in the automated lab they lose the methods that miss. For T1 the same comparisons are in
`target606.json` (`comparisons`, `flaime_al|T1`).

## 6. Why the truth, not the lab's readings

### Had the lab's own readings been used (aluminum, T90; the trace's observed utility of each test)

| Lab | Runs | Same day | Readings earlier (median, max days early) | Readings later | Readings only (truth never) | Truth only (readings never) | Neither |
|---|---|---|---|---|---|---|---|
| automated | 55 | 0 | 29 (22, 143) | 5 | 8 | 1 | 12 |
| conventional | 64 | 0 | 7 (35, 70) | 2 | 14 | 0 | 41 |

The observed utility is the one the planners see (`Base2.observed`, the trace's `obs`), test by test. Every crossing
differs from the truth's: no run crosses on the same day under both. In 37 of the 55 automated runs and 21 of the 64
conventional runs, the readings would have credited T90 early or with an alloy whose true utility never reached it.
The lab's readings are what a lab would believe; the benchmark scores what is true.

## 7. Copper (exploratory)

### Copper (exploratory): runs reaching each target by day 365

| Lab | Arm | T85 | T90 | T95 | T1 | T2 |
|---|---|---|---|---|---|---|
| automated | `gpbo7` | 3/8 | 2/8 | 1/8 | 4/8 | 2/8 |
| automated | `gpbo7_cal` | 4/7 | 2/7 | 1/7 | 5/7 | 2/7 |
| automated | `gpbo7_score` | 1/8 | 1/8 | 0/8 | 4/8 | 1/8 |
| automated | `gpbo7_ei` | 3/8 | 1/8 | 0/8 | 4/8 | 1/8 |
| automated | `bofn7` | 2/8 | 1/8 | 0/8 | 5/8 | 1/8 |
| automated | `random_filtered` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| automated | `random_uniform` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7_cal` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7_score` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7_ei` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `bofn7` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `saasbo7` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `random_filtered` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `random_uniform` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |

Copper is the secondary campaign, with few tests in a year. In the automated lab 7 of 55 runs reach T90 and 22 of 55
reach T1; in the conventional lab no run reaches any target. Its days and dollars are reported, exploratory, at the
longer horizons.

## 8. The proposal

**Days and dollars to T90 are primary; B and R are companions; the seven comparisons stay; the conventional lab is
judged on days and dollars at year 5.** The full text is in section 9. The reasoning:

- **Both days and dollars are at the center.** Days for all seven comparisons, dollars for the six within a lab: 13
  tests, with Holm at a 10 % family-wise level over all of them. Comparison 7's dollars are exploratory. Direct
  dollars leave out the automated lab's capital, its opening stock (about $470k) is a stocking choice, and the cap
  would score a conventional run that misses T90 at more than five times what that lab spends in a year.
- **The conventional lab is judged at day 1,826.** That is the horizon at which it has run about as many tests as the
  automated lab runs in a year (plan section 3); at day 365 its measure is mostly "never". B at day 365 (32 seeds)
  stays its year-1 result and companion. Comparison 7 stays at day 365 in both labs: what each lab has after a year.
- **B and R stay, as companions.** Each is reported for the same seven comparisons as a family of its own. B is the
  more sensitive measure wherever the pilot shows a difference (section 4), so dropping it would lose information.
- **Comparison 1 is read for equivalence too.** The pilot's BOFN and standard BO reach T90 at the same time and cost,
  so the benchmark's likely answer is "no real difference". A margin fixed now (±30 days and ±$150k would fit) lets
  it say so.
- **Seeds.** In the automated lab, 32 for standard BO, BOFN, the researchers and feasible-only random (comparisons 1,
  3, 5 and 7): 35 days and $202k after the correction, 23 days and $91k between two strong planners. That costs about
  450 CPU-h more, mostly BOFN's 24 a run, on ORC. The other automated methods stay at 16. In the conventional lab,
  32 seeds at year 1 as before, and 16 to year 5. Stage 3's first 16 seeds set whether seeds 16–31 of the four
  methods in comparisons 2, 4 and 6 go to year 5 too (about 1,800 CPU-h more, mostly BOFN's 81 a run).
- **Comparisons 3 and 4 have no pilot data.** The pilot ran no researcher-led campaign, so their power assumes the
  pooled sd. If the researchers miss T90 more often than standard BO, as feasible-only random does, those comparisons
  turn mostly on the share that gets there.

**Elsewhere in plan606.md, to match** (not drafted here): the "In short" bullets *How it's judged* and *Seeds*;
section 3's *Reported* paragraph (days and dollars to T90 are now primary, T1 and T2 exploratory); section 9's
stages (stage 2: 32 automated seeds for four methods, about 450 CPU-h more; stage 3 now carries the conventional
lab's main comparisons); section 11, item 2; and section 12.

## 9. Drop-in text for plan606.md sections 6 and 7

Replace everything from `## 6. Measures, fixed before the benchmark runs` up to, but not including,
`## 8. Checks on the methods`, with the text between the two markers. Its links are relative to `plan/`.

<!-- ===================== BEGIN drop-in: plan606.md sections 6 and 7 (target606, 2026-12-31) ===================== -->

## 6. Measures, fixed before the benchmark runs

**Changed on 2026-12-31, after seeing the pilot** ([`reach/target606.md`](reach/target606.md)). The primary measure
was B. By day 365 in the automated lab `gpbo7`, `gpbo7_cal` and `bofn7` all have a mean B of about 0.85, so B at one
year can't separate them, and the talk's claim was about reaching a good alloy for less. The target below was fixed
from each seed's oracle and reference alloys before any method's days or dollars were computed.

**The target, T90: 90 % of each seed's oracle** (step 5's, [`../oracle/oracle606.md`](../oracle/oracle606.md); no run
reaches it). It is the same value in both labs and for every method. It is the same share of the best possible alloy
in every seed, and above the best reference alloy in 6 of the pilot's 8. A run reaches T90 with the first new alloy
whose **true** utility, the twin's score of the tested part, is at or above it. The lab's reading never counts: in the
pilot it would have credited 37 of 55 automated runs earlier than the truth did, or with an alloy that never truly
reached T90.

**Primary measures: days and dollars to T90.**

- **Days**: when the result of the test that reached T90 came back. A run that hasn't reached T90 by the horizon scores
  the horizon (the restricted mean).
- **Dollars**: the campaign's direct spend by then (stock, consumables, partners and services, the opening stock
  included; the row's `spend_to_target` definition). A run that hasn't reached T90 by the horizon scores the lab's cap.
  The cap is the largest spend at the horizon among all that lab's runs, every method pooled, rounded up to the next
  $0.1M: in the pilot's year 1, $1.4M automated and $0.3M conventional. (Each run's own spend would make a method that
  spends little and finds nothing look cheap.)
- **Horizons**: day 365 in the automated lab. Day 1,826 in the conventional lab (stage 3): it takes about five years
  to run the automated lab's year of tests (section 3), and in its first year 55 of the pilot's 64 runs never reached
  T90. If stage 3 is not run, comparisons 2, 4 and 6 are judged on B at day 365 instead, and the primary family is the
  seven tests left.
- Reported beside each: the share of runs that reached T90, the median days and dollars, and the share reached
  against days and against dollars.
- **At the MS&T level**, which has no time, the same rule gives the new spend to reach 90 % of the problem's optimum,
  with a run that never gets there within the $100k scoring $100k, and the best design found within the $100k as its
  companion. That level's target was not checked against data here.

**Companions: B and R.** B is the true utility of the best new alloy tested by day 365; a run that tests none scores
0. R is the true utility of the alloy recommended at day 365 under part 2's rule (V1 + V2 + V3;
[`../results/noise/noise606.md`](../results/noise/noise606.md)); a date with no recommendation scores 0. Each is
reported for the same seven comparisons, as a family of its own with the same correction. B is the conventional lab's
measure at year 1, and its main result until stage 3 reports.

**The main comparisons**, each paired by seed:

1. and 2. BOFN with powder reuse against standard BO, in each lab (the talk's claim);
3. and 4. standard BO against the researcher-led campaign, in each lab;
5. and 6. standard BO against feasible-only random, in each lab (does modeling beat a smart random search?);
7. the automated lab with standard BO against the conventional lab with researchers (the lab's case), at day 365 in
   both labs.

Days for all seven and dollars for the six within a lab make 13 tests. Each gets a Holm-adjusted p-value at a 10 %
family-wise level and a simultaneous 90 % interval (Bonferroni: 99.2 % each). Comparison 7's dollars are exploratory:
direct dollars leave out the automated lab's capital, its opening stock (about $470k) is a stocking choice, and the cap
would score a conventional run that misses T90 at more than five times what that lab spends in a year.

**Comparison 1 is also read for equivalence.** In the pilot `bofn7` reached T90 3 days sooner than `gpbo7` on average
(90 % interval: 27 days sooner to 20 days later), for $36k more (−$57k to +$128k). At 32 seeds a paired two one-sided
test at 90 % shows equivalence within ±19 to ±29 days and ±$73k to ±$163k with 80 % power, if the two are truly equal.
Sterling fixes the margins before stage 2; ±30 days and ±$150k would fit.

**Everything else is exploratory**, reported with plain 90 % paired intervals and labeled exploratory:

- days and dollars to T85, T95, T1 (the best reference alloy) and T2 (halfway from T1 to the oracle);
- days and dollars to T90 at the other horizons (the conventional lab's day 365, the automated lab's day 730);
- dollars with the lab's fixed costs (capital, facility, labor), and comparison 7's dollars;
- B and R at the longer horizons, and the best and recommended alloys against days and dollars;
- the share of recommendations that truly fail;
- calibration (stated against actual pass rate);
- the ablations, the screen cases, copper (in the pilot's year, 7 of 55 automated runs and none of 64 conventional runs
  reached T90), and every other method pair.

## 7. Seeds

**Re-estimated on 2026-12-31 for the new measure** ([`reach/target606.py`](reach/target606.py) →
[`reach/target606.md`](reach/target606.md)), the way [`seeds606.py`](seeds606.py) estimated B's: the paired sd in
each lab over every pair of arms but `random_uniform`. The table gives the smallest paired difference detectable at 80
% power. "Corrected" is Bonferroni over the 13 primary tests at a 10 % family-wise level (0.77 % each); for B and R it
is over their own seven (1.43 % each). Holm is never less powerful. The lab-against-lab row is the automated against
the conventional lab's `gpbo7`, the nearest the pilot has to comparison 7.

| Measure | Lab | Paired sd | 16 seeds: unadjusted / corrected | 24 seeds | 32 seeds |
|---|---|---|---|---|---|
| **days to T90** | automated | 54 d | 40 / **53** d | 32 / 42 d | 27 / **35** d |
| **dollars to T90** | automated | $307k | $230k / **$306k** | $183k / $239k | $157k / **$202k** |
| **days to T90** | lab against lab, day 365 | 70 d | 52 / 69 d | 42 / 54 d | 36 / **46** d |
| days to T90, year 1 (too censored) | conventional | 54 d | 41 / 54 d | 32 / 42 d | 28 / 36 d |
| dollars to T90, year 1 (too censored) | conventional | $52k | $39k / $52k | $31k / $40k | $27k / $34k |
| B (companion) | automated | 0.029 | 0.021 / 0.026 | 0.017 / 0.021 | 0.015 / 0.017 |
| B (companion) | conventional | 0.155 | 0.116 / 0.142 | 0.092 / 0.111 | 0.079 / 0.095 |
| B (companion) | lab against lab | 0.063 | 0.047 / 0.058 | 0.038 / 0.045 | 0.032 / 0.039 |
| R, part 2's rule (companion) | automated | 0.049 | 0.037 / 0.045 | 0.029 / 0.035 | 0.025 / 0.030 |
| R, part 2's rule (companion) | conventional | 0.372 | 0.279 / 0.341 | 0.222 / 0.267 | 0.190 / 0.227 |

For scale, the pilot's own paired differences in days and dollars to T90 (8 seeds, 90 % t-interval):

- automated, `bofn7` minus `gpbo7`: −3 days [−27, +20] and +$36k [−57, +128] (B: +0.001);
- automated, `gpbo7` minus `random_filtered`: −51 days [−85, −18] and −$420k [−675, −165] (B: +0.059);
- lab against lab, `gpbo7`: −68 days [−114, −21] (B: +0.063);
- conventional, year 1: `bofn7` minus `gpbo7` +11 days [−7, +29]; `gpbo7` minus `random_filtered` −38 days [−85, +9]
  (B: −0.043 and +0.131).

**Recommended: in the automated lab, 32 seeds for the four methods in comparisons 1, 3, 5 and 7, and 16 for the
others. In the conventional lab, 32 seeds at year 1 as before, and 16 to year 5, topped up to 32 if stage 3's first
seeds call for it.**

- **The automated lab.** 32 seeds detect 35 days and $202k after the correction. In the pilot, standard BO beat
  feasible-only random by 51 days and $420k. Two strong planners vary less (`bofn7` against `gpbo7`: sd 35 days and
  $138k), so between them 32 seeds detect about 23 days and $91k. At 16 seeds the figures are 53 days and $306k. The
  16 extra seeds of standard BO, BOFN, the researchers and feasible-only random cost about 450 CPU-h, mostly
  BOFN's (24 a run, ORC).
- **The conventional lab.** In a year there, days and dollars to T90 are too censored to be primary: only 9 of the
  pilot's 64 runs reached T90, and six of its eight methods did so in at most one of eight runs. So comparisons 2, 4
  and 6 are judged at day 1,826, with stage 3's 16 seeds. The pilot can't estimate the spread there. If the
  conventional lab's fifth year looks like the automated lab's first, as their test counts suggest, 16 seeds would
  detect about 265 days and 32 about 175 (15 % and 10 % of the horizon, as in the automated lab). Re-estimate after
  stage 3's first 16 seeds, from the pooled paired sd, which doesn't say which method leads. If needed, carry seeds
  16–31 of the four methods in comparisons 2, 4 and 6 to year 5: about 1,800 CPU-h more, mostly BOFN's 81 a run. Year
  1 keeps 32 seeds (stage 2b), for B and for comparison 7.
- **The lab against lab.** Comparison 7 pairs 32 seeds: standard BO's 32 in the automated lab against the
  researchers' 32 in the conventional lab's year 1. That detects 46 days after the correction. In the pilot, the
  automated lab's `gpbo7` reached T90 68 days before the conventional lab's.
- **Days and dollars answer the talk's question; they don't buy power.** For every main comparison the pilot can
  stand in for, B needs as few seeds as days or dollars, or fewer. To detect the pilot's own difference at 5 %,
  standard BO against feasible-only random takes 5 seeds on B against 10 on days and 9 on dollars in the automated
  lab, and 11 against 29 and 18 in the conventional lab's year 1. The lab against lab takes 10 on B and 11 on days.
  **Nor do days and dollars separate the three planners B couldn't**: `bofn7` and `gpbo7_cal` each reached T90 within
  3 days and $36k of `gpbo7` on average. What they add is the answer in days and dollars and, at 32 seeds, equivalence
  within about a month.

<!-- ====================== END drop-in: plan606.md sections 6 and 7 (target606, 2026-12-31) ====================== -->

## 10. Reproducing it, and what it cost

`cd vertical-lab && python out/twin6/checks/pilot606/plan/reach/target606.py` reads the 119 finished runs in
[`../../results/runs/`](../../results/runs/): each row's `campaigns.<campaign>.demonstrated` and `spend_curve`, and,
for section 6 only, each trace's `obs`. It writes `target606.json`, `target_tables606.md` and
`fig_target_reach606.png`. One run takes about 47 CPU-s and 0.43 GB on one core; this whole session, with eight runs
of it, used about 7 CPU-minutes. It imports `analyze606` for its t-intervals, power functions and palette, and `twin` only to unpickle the
rows. Everything is simulated.
