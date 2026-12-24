# Why `r6g_conventional_external_pkgfn3_generous_s10` never finishes (plan `r6g_arms`, job 3)

Diagnosis only (PR 427, 2026-12-24). Nothing under `vertical-lab/twin/` was changed; no batch or cluster run was
started; the checkpoint is not committed. Everything is simulated.

**Work in progress.** This file is committed early and updated as the runs below go on.

Every finding is marked **[measured]** (read off a run, a log, a checkpoint or a row) or **[inferred]** (worked out
from measured numbers and the code, not observed directly).

## 1. The stuck waves

The run was saved once, at simulated day 1446, by the plan's first wave. Every later wave restored that same
checkpoint and was killed by the slice step's 325-minute timeout before it saved again. **[measured]**: the job logs
and the artifacts.

| Wave (workflow run) | Job | Runner CPU | `--hours` | Restored | Slice started (UTC) | Killed (UTC) |
|---|---|---|---|---|---|---|
| 50393888486 (first wave) | 155479410142 | AMD EPYC 9V45 | 5.2 | nothing: all six of the job's runs from day 0, four at a time | 2026-12-18 21:48 | not killed: saved at day 1446 at 03:01:48, 18,489 CPU-s in |
| 50437352752 | 155625601372 | AMD EPYC 7763 | 5.2 | the day-1446 checkpoint | 2026-12-19 03:37 | 09:02 |
| 51223794131 | 158220936126 | AMD EPYC 9V74 | 5.2 | the same (382,328,264-byte artifact) | 2026-12-23 02:12 | 07:37 |
| 51278550181 | 158400903946 | Intel Xeon Platinum 8573C | 5.2 | the same | 2026-12-23 07:53 | 13:18 |
| 51342959216 | 158619541520 | AMD EPYC 9V45 | 4.4 | the same | 2026-12-23 13:32 | 18:57 |
| 51414486147 | 158868065122 | AMD EPYC 9V45 | 4.4 | the same | 2026-12-23 19:14 | 2026-12-24 00:39 |
| 51476124881 | 159077727162 | AMD EPYC 9V74 | 4.4 | the same | 2026-12-24 00:57 | cancelled at 02:42, 1 h 46 min in |

So six waves after the first made nothing, not four: 50437352752 restored the day-1446 checkpoint too and ran into
the timeout like the four in the request, and 51476124881 was cancelled after 1 h 46 min. Its fold commit
(`74366ccb`) changed only `status.md` and `job-3/gpcheck.json`.

`bench6 ids` prints a line only when a run ends or is saved, so the slice log says nothing after
`1 to run (1 carried on from a checkpoint)` whatever the run is doing. A run stops only at the first simulated
day's boundary after `--hours` has passed (`twin/bench6.py` `simulate`, `_stop`; `twin/round6.py` `run_async`
checks it before each simulated hour). A step that is still computing when the 325-minute timeout comes is killed
with nothing saved, and the next wave starts again from day 1446.

## 2. The checkpoint

`ckpt-r6g_arms-3` of run 51414486147: `r6g_conventional_external_pkgfn3_generous_s10.ckpt.xz`, 382,328,044 bytes,
sha256 `836c15da0bbd38b834d6dd44b7023e91b1c62037c281064ed9327c033491ca3c`. **[measured]**

- Run `r6g_conventional_external_pkgfn3_generous_s10`, 1,826 days; the loop at hour 34,704, **day 1446.0**.
- One segment: days 0-1446 on an AMD EPYC 9V45, 18,489 CPU-s (18,739 s wall); 178 GP hyperparameter fits so far,
  12,521 s of them.
- Aluminum's policy (pKGFN, `PKGFN6`: S = 24 draws, F = 6 fantasies, KG for the top 4 of each stage) and its GP
  nodes, all uncapped (`uncap`):

| Node | Rows | Rows at its last hyperparameter fit | Next fit due at | Inputs |
|---|---|---|---|---|
| atomize | 445 | 323 | 453 | 20 |
| **print** (2 outputs) | **3,150** | **2,916** | **4,083** | 24 |
| section (2) | 204 | 164 | 230 | 17 |
| pip (3) | 202 | 167 | 234 | 19 |
| test (2) | 193 | 152 | 213 | 7 |

  A node's hyperparameters are refit when its rows reach max(last + `refit_every`, ⌈1.4 × last⌉)
  (`twin/opt/gp.py` `Node.fit`, `twin/opt/net3.py` `GROWTH = 1.4`; print's `refit_every` is 24). In between, the GP
  is rebuilt on the new rows with the old hyperparameters.
- Copper's nodes are small: the largest (DED) has 148 rows.

## 3. Resumed here

To be completed.

## 4. Stack samples

To be completed.

## 5. Compared with finished campaigns

**pKGFN seed 7 (job 2), the closest finished pKGFN seed in size.** **[measured]** from its day-1471 checkpoint
(artifact 17288136663 of the first wave, made on an Intel Xeon Platinum 8573C) and its row. At day 1471 its print
nodes had 2,979 rows, last fitted at 2,898, with the next fit due at 4,058. It ended at day 1826 with 3,825 rows,
233 short of that fit, so it never made it. Its days 1471-1826 took 3,852.9 CPU-s on an AMD EPYC 7763, this runner's
CPU. Seed 10 had 3,150 rows at day 1446, 171 more than seed 7 had 25 days later, and its next fit is due at 4,083.

**Every finished network row of the plan** (pKGFN's 15 and BOFN's 16, conventional lab). The largest node, the
longest charged call and the timing are **[measured]** from each row (`r6.r6c.r6f.campaigns.flaime_al`, `timing`).
The refit column is **[inferred]**. A call that refits both print nodes is charged
2 × 199 × 0.644431 × (n/1000)³ s on the reference CPU (`twin/opt/think6.py` `map_fit_s`) plus a few minutes of
acquisition, so the longest call gives the largest refit to within about 10 rows. For pKGFN seed 7 it gives 2,906,
and its own checkpoint says 2,898. The next refit is ⌈1.4 n⌉.

| Policy | Seed | Largest node at day 1826 | Longest charged call (h) | Refit it implies (rows) | Next refit due | Rows short of it | GP fits, measured s | Segments (CPU, days, CPU-s) |
|---|---|---|---|---|---|---|---|---|
| bofn3 | 4 | 3,726 | 3.22 | 3,563 | 4,988 | 1,262 | 190, 13,147 | Xeon 6975P-C 0-1760 18,716; 9V45 1760-1826 442 |
| bofn3 | 9 | 3,483 | 2.78 | 3,392 | 4,749 | 1,266 | 187, 13,630 | Xeon 6975P-C 0-1754 18,774; 9V74 1754-1826 517 |
| bofn3 | 14 | 3,402 | 2.67 | 3,347 | 4,686 | 1,284 | 189, 14,256 | 9V45 0-1800 19,177; 9V74 1800-1826 186 |
| pkgfn3 | 9 | 3,663 | 1.95 | 3,014 | 4,220 | 557 | 195, 10,965 | 9V74 0-1826 18,215 |
| bofn3 | 8 | 3,807 | 1.75 | 2,906 | 4,069 | 262 | 187, 11,748 | 7763 0-1472 19,105; 7763 1472-1826 4,456 |
| pkgfn3 | 7 | 3,825 | 1.75 | 2,906 | 4,069 | 244 | 193, 10,927 | Xeon 8573C 0-1471 18,551; 7763 1471-1826 3,853 |
| bofn3 | 10 | 3,852 | 1.73 | 2,897 | 4,056 | 204 | 192, 15,670 | 7763 0-1306 18,157; Xeon 6975P-C 1306-1826 10,651 |
| pkgfn3 | 2 | 2,871 | 1.68 | 2,870 | 4,018 | 1,147 | 183, 9,241 | Xeon 8573C 0-1826 15,544 |
| bofn3 | 0 | 3,375 | 1.67 | 2,861 | 4,006 | 631 | 200, 10,448 | 7763 0-1696 18,702; 9V45 1696-1826 872 |
| bofn3 | 5 | 3,483 | 1.67 | 2,861 | 4,006 | 523 | 182, 11,669 | 9V74 0-1536 18,629; Xeon 6975P-C 1536-1826 1,649 |
| pkgfn3 | 0 | 3,681 | 1.56 | 2,798 | 3,918 | 237 | 191, 6,151 | Xeon 6975P-C 0-1826 13,476 |
| bofn3 | 15 | 3,735 | 1.56 | 2,798 | 3,918 | 183 | 201, 9,107 | 7763 0-1696 18,691; 9V74 1696-1826 1,489 |
| pkgfn3 | 3 | 3,672 | 1.55 | 2,789 | 3,905 | 233 | 183, 7,131 | Xeon 6973P-C 0-1826 14,370 |
| pkgfn3 | 8 | 3,672 | 1.53 | 2,780 | 3,892 | 220 | 191, 6,952 | 9V45 0-1826 15,332 |
| bofn3 | 2 | 3,177 | 1.53 | 2,780 | 3,892 | 715 | 192, 9,815 | 9V45 0-1826 14,786 |
| bofn3 | 11 | 3,402 | 1.53 | 2,780 | 3,892 | 490 | 178, 12,338 | 9V74 0-1527 18,730; Xeon 6975P-C 1527-1826 1,471 |
| pkgfn3 | 6 | 2,772 | 1.52 | 2,771 | 3,880 | 1,108 | 187, 7,642 | Xeon 6975P-C 0-1826 14,141 |
| pkgfn3 | 4 | 2,943 | 1.35 | 2,663 | 3,729 | 786 | 194, 11,408 | 9V45 0-1699 18,407; 7763 1699-1826 1,606 |
| bofn3 | 1 | 3,186 | 1.01 | 2,420 | 3,389 | 203 | 196, 6,415 | 9V45 0-1826 12,966 |
| bofn3 | 13 | 3,321 | 0.98 | 2,393 | 3,351 | 30 | 184, 8,868 | 7763 0-1373 18,158; Xeon 6973P-C 1373-1826 2,506 |
| pkgfn3 | 1 | 3,015 | 0.98 | 2,393 | 3,351 | 336 | 193, 7,306 | Xeon 8573C 0-1826 16,076 |
| pkgfn3 | 12 | 2,970 | 0.98 | 2,393 | 3,351 | 381 | 193, 7,484 | Xeon 8573C 0-1823 18,524; 7763 1823-1826 34 |
| pkgfn3 | 13 | 3,276 | 0.98 | 2,393 | 3,351 | 75 | 185, 7,161 | 9V45 0-1826 13,448 |
| bofn3 | 3 | 2,835 | 0.66 | 2,105 | 2,948 | 113 | 188, 3,665 | 9V45 0-1826 10,376 |
| pkgfn3 | 14 | 2,394 | 0.61 | 2,042 | 2,860 | 466 | 178, 6,872 | 7763 0-1634 18,128; Xeon 6975P-C 1634-1826 1,010 |
| bofn3 | 7 | 2,628 | 0.56 | 1,989 | 2,785 | 157 | 177, 7,000 | 7763 0-1699 18,167; Xeon 6973P-C 1699-1826 811 |
| bofn3 | 6 | 2,097 | 0.55 | 1,980 | 2,772 | 675 | 175, 4,295 | Xeon 8573C 0-1826 13,606 |
| pkgfn3 | 5 | 2,268 | 0.55 | 1,979 | 2,772 | 504 | 176, 7,609 | 7763 0-1598 18,113; 7763 1598-1826 1,795 |
| bofn3 | 12 | 2,556 | 0.49 | 1,899 | 2,659 | 103 | 180, 4,420 | Xeon 8573C 0-1826 14,387 |
| pkgfn3 | 11 | 1,818 | 0.23 | 1,485 | 2,079 | 261 | 178, 2,043 | 9V74 0-1826 9,704 |
| pkgfn3 | 15 | 1,962 | 0.23 | 1,485 | 2,079 | 117 | 179, 1,919 | 9V74 0-1826 10,261 |

- **[inferred]** No finished row of the plan refit a node above about 3,563 rows (BOFN seed 4, in its first wave on
  a Xeon 6975P-C). Seed 10's next fit, at 4,083 rows, would be the largest in the plan. One marginal-likelihood
  evaluation there costs (4,083/3,563)³ = 1.50 times what it cost at BOFN seed 4's largest fit, and
  (4,083/2,916)³ = 2.75 times what it cost at seed 10's own fit before day 1446.
- **[inferred]** Ending a run just short of the next refit is common. The 31 rows ended 30 to 1,284 rows short of
  theirs, six of them fewer than 160 short (BOFN seed 13 by 30, pKGFN seed 13 by 75). Whether a campaign meets a large
  refit before day 1826 depends on where its last refit fell and how fast its print nodes grow afterwards.
- **[measured]** BOFN seed 14 (job 11), whose largest refit was about 3,347 rows near day 1799 **[inferred]**, hit
  the same wall in a milder form. It ran from day 0 in waves 51223794131 and 51278550181 (`--hours 5.2`, 13 minutes
  of slack before the timeout) and saved nothing either time. In 51342959216 (`--hours 4.4`) it stopped at day 1800,
  after that refit, and 51414486147 finished it in 204 s. That is why the last two waves used `--hours 4.4`. Seed
  10's fit at 4,083 rows costs (4,083/3,347)³ = 1.8 times as much per evaluation.

## 6. How long the day takes

To be completed.

## 7. What to do, and what it does to the comparison

### 7c. Reporting the arm on 15 seeds would not be neutral

**Seed 10 is not a random seed to lose.** **[measured]** from the rows and, for pKGFN's seed 10, the day-1446
checkpoint (`s10_partial.py`). The best new alloy by two, three and five years for seed 10, its rank among the arm's
16 seeds, and the median of the arm's other seeds:

| Arm | Campaign | Seed 10 at 2 y | rank | median | Seed 10 at 3 y | rank | median | Seed 10 at 5 y | rank | median |
|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (stuck arm) | Al | 0.8665 | 1/16 | 0.8075 | 0.8665 | 1/16 | 0.8311 | ≥ 0.8665 (day 1446) | 1/16 | 0.8323 (15 seeds) |
| pKGFN (stuck arm) | Cu | 0.4835 | 15/16 | 0.6800 | 0.6177 | 15/16 | 0.6815 | ≥ 0.6177 (day 1446) | 1-15/16 | 0.6854 (15 seeds) |
| BOFN | Al | 0.8632 | 1/16 | 0.8134 | 0.8632 | 1/16 | 0.8292 | 0.9175 | 1/16 | 0.8446 |
| BOFN | Cu | 0.0000 | 15/16 | 0.6809 | 0.0000 | 16/16 | 0.6812 | 0.5819 | 16/16 | 0.6923 |
| expert | Al | 0.7389 | 10/16 | 0.7574 | 0.7389 | 12/16 | 0.7665 | 0.7389 | 12/16 | 0.7665 |
| expert | Cu | 0.6293 | 3/16 | 0.6037 | 0.6293 | 4/16 | 0.6066 | 0.6293 | 8/16 | 0.6293 |
| expert, automated lab | Al | 0.7143 | 15/16 | 0.7601 | 0.7143 | 15/16 | 0.7601 | 0.7143 | 15/16 | 0.7601 |
| expert, automated lab | Cu | 0.4631 | 15/16 | 0.7152 | 0.4631 | 15/16 | 0.7152 | 0.4631 | 15/16 | 0.7152 |

pKGFN's medians are over its 15 other seeds. At five years pKGFN's seed 10 is a lower bound, because a best-so-far only
rises. Its aluminum rank is still known: 0.8665 by day 1446 already beats every other seed's five-year best
(0.8045-0.8384).

- On aluminum, seed 10 is the stuck arm's best seed at every readout. On copper it is its second worst at two and
  three years.
- **[inferred]** Seed 10 favors aluminum more than it favors this policy. BOFN's seed 10 is also its best
  aluminum seed and its worst copper seed (no new copper alloy by day 1096). The expert's seed 10 is middling or poor
  on aluminum. So in seed 10's world the network policies do well on aluminum and badly on copper.
- **[inferred]** The missing row is tied to what the campaign did, so it isn't missing at random. Every seed's
  aluminum print nodes grow with how much it prints. A seed that prints more meets larger refits sooner, and the
  largest finished refits are all in the network arms' busiest aluminum seeds (the table in section 5).

**What dropping it from every arm does to the paired comparisons.** **[measured]** at two and three years, where
seed 10's values are exact (the checkpoint is at day 1446). Each cell shows 16 seeds → 15, for pKGFN minus the
other arm, seed by seed:

| Campaign, readout | vs BOFN: mean | median | pKGFN ahead | vs expert: mean | median | pKGFN ahead |
|---|---|---|---|---|---|---|
| Al, 2 y | -0.0066 → -0.0072 | -0.0068 → -0.0125 | 7/16 → 6/15 | +0.0669 → +0.0629 | +0.0511 → +0.0431 | 16/16 → 15/15 |
| Al, 3 y | -0.0019 → -0.0023 | +0.0025 → +0.0018 | 9/16 → 8/15 | +0.0635 → +0.0592 | +0.0647 → +0.0613 | 16/16 → 15/15 |
| Cu, 2 y | +0.0916 → +0.0655 | -0.0006 → -0.0012 | 5/16 → 4/15 | +0.0948 → +0.1108 | +0.0829 → +0.0894 | 14/16 → 14/15 |
| Cu, 3 y | +0.0120 → -0.0284 | -0.0006 → -0.0012 | 6/16 → 5/15 | +0.0947 → +0.1018 | +0.0844 → +0.0885 | 14/16 → 14/15 |

- The medians, which `checks/r6g/table6g.py` reports, barely move: by at most 0.008, on aluminum against the expert
  at two years. The arm's own aluminum median drops from 0.8094 to 0.8075 at two years.
- The means move more. **Copper at three years against BOFN changes sign**, +0.0120 → −0.0284: seed 10 is the pair
  where pKGFN leads BOFN by the most (0.6177 against BOFN's 0.0000).
- **[inferred]** Most of seed 10's part in the comparison is already fixed by the checkpoint. That covers its two-
  and three-year readouts (`round6c.readouts` reads each one "exactly as a run that ended that day reports it") and
  every target it reached by day 1446: aluminum's T1-T3 and W5 (days 102.4, 224.4, 331.5 and 499.4) and copper's T1
  (day 844.6). What needs the rest of the run is the five-year readout and copper's T2, T3 and W5 (not reached by day
  1446, so censored there). If the arm is reported without finishing seed 10, the two- and three-year comparisons
  can keep all 16 seeds from the checkpoint. A rank-based five-year comparison can keep its aluminum (rank 1 either
  way). Only its five-year copper is missing.


