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

So there were five stuck waves, not four: 50437352752 restored the day-1446 checkpoint as well and failed.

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

To be completed.

## 6. How long the day takes

To be completed.

## 7. What to do, and what it does to the comparison

To be completed.
