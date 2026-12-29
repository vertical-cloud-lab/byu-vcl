# Six twin6 plans stopped on ORC, 25 December 2026, with every save kept

PR 427's ORC session 427-51741765495 (Actions run 51741765495). ORC folder `~/vcl_hpc/runs/427-51741765495/`.
No simulation was submitted. `r6g_arms_orc` stays on hold. Nothing under `vertical-lab/twin/` changed.

**Why:** two planner bugs found on 24 December (issue 591). None of the BO planners optimized its acquisition
function, and GP-BO and SAASBO kept failed designs as pending forever. More compute on these planners isn't worth
it, but their data is worth keeping. Every result from these six plans is affected by the first bug. The GP-BO and
SAASBO arms are affected by both.

Plans stopped: `tier1b_orc`, `bound_max`, `decade_pkgfn3`, `decade_bofn3`, `saas_orc`, `saas_max`.
Left as they were: `saas_bofn`, `tier2_orc`, `tier3_orc`, `tier4_orc`, `tier5_orc` (all finished, see below).

## 1. Crontab

Saved as [`crontab_before_20261225T0704Z.txt`](crontab_before_20261225T0704Z.txt). A copy also stays on ORC, in
the session folder and in `~/vcl_hpc/logs/`. At 07:04 UTC the six plans' lines were commented out: each got a
leading `#OFF ` and a dated comment above it. Nothing else changed. The result is
[`crontab_after_20261225T0704Z.txt`](crontab_after_20261225T0704Z.txt). The other 9 lines are byte-for-byte the
same: `crabnet-v2-full`, two comments, `saas_bofn`, `tier2_orc` to `tier5_orc`, and the `twin6-keep` line, which
keeps running every 10 minutes. Before: 15 lines, sha256 `f8f6deea1217c2cb…`. After: 21 lines, `1521f867cfb70fb7…`.

```
before: 2 * * * * bash -lc '... MEM=192G HOURS=21 ... orc.sh submit twin out/twin6/slices/decade_pkgfn3.json ...' # twin6-decade_pkgfn3
after:  # 20261225T0704Z (PR 427, ORC session 427-51741765495): decade_pkgfn3 stopped for issue 591's planner bugs; its saves are kept (...)
        #OFF 2 * * * * bash -lc '... (unchanged) ...' # twin6-decade_pkgfn3
```

The same change was made to the `decade_bofn3` (:07), `saas_max` (:12), `tier1b_orc` (:17), `bound_max` (:22) and
`saas_orc` (:27) lines.

## 2. Tasks

Nothing was queued, so nothing queued was cancelled. The running tasks were left to stop by themselves. A task runs
`bench6 ids --hours H`, with H from its cron line. Past H hours, each run stops at its next simulated-day boundary,
saves, and the task exits. The task's exit trap and the 10-minute `twin6-keep` cron then keep the save.

One task was cancelled: **`16682062_1`** (saas_orc job 1) at 07:12 UTC, after 21 h 45 min. Its only live run,
`r6c_vertical_parallel_gpbo_generous_s4`, had not saved since 17 December (day 1667, kept as
`keep/ckpt/job-1/r6c_vertical_parallel_gpbo_generous_s4/20261217T015759Z.ckpt.xz`): no task since has reached its
next day boundary in time, so this one couldn't save before its limit either. Before the cancel, that save was checked as a kept hard link, and the wave's `ids.log` and
`gpcheck.json` were checked against their copies in `keep/logs/job-1/20261224T093730Z/`. The job's two other
runs had already failed in that task (`LinAlgError`, recorded in `ids.log`).

When the rest end (task time limit 24 h; "H stop" is when the H-hour mark passes, counted from bench6's start
about 8 minutes into the task):

| Plan | Tasks | Started (UTC) | H | H mark passes (UTC) | Time limit (UTC) |
| --- | --- | --- | --- | --- | --- |
| decade_pkgfn3 | `16682602_1`, `_3` | 24 Dec 10:02 | 21 | 25 Dec 07:10 | 25 Dec 10:02 |
| decade_pkgfn3 | `16683422_2` | 24 Dec 11:02 | 21 | 08:10 | 11:02 |
| decade_bofn3 | `16682643_1`, `_2` | 24 Dec 10:07 | 21 | 07:15 | 10:07 |
| decade_bofn3 | `16683498_3` | 24 Dec 11:07 | 21 | 08:15 | 11:07 |
| tier1b_orc | `16682796_1`, `_2`, `_4`, `_5`, `_6`, `_8` | 24 Dec 10:17 | 21 | 07:25 | 10:17 |
| tier1b_orc | `16683662_3`, `_7` | 24 Dec 11:17 | 21 | 08:25 | 11:17 |
| saas_max | `16685256_1`, `_3` | 24 Dec 13:12 | 21 | 10:20 | 13:12 |
| saas_max | `16687064_2` | 24 Dec 15:12 | 21 | 12:20 | 15:12 |
| saas_max | `16689243_4` | 24 Dec 17:12 | 21 | 14:20 | 17:12 |
| saas_orc | `16690430_3` | 24 Dec 18:27 | 22 | 16:35 | 18:27 |
| saas_orc | `16698873_6` | 25 Dec 00:27 | 22 | 22:35 | 26 Dec 00:27 |
| bound_max | `16700169_3`, `_5` | 25 Dec 01:22 | 20 | 21:30 | 26 Dec 01:22 |
| bound_max | `16701688_1`, `_2`, `_6` | 25 Dec 02:22 | 20 | 22:30 | 26 Dec 02:22 |
| bound_max | `16703292_4` | 25 Dec 03:22 | 20 | 23:30 | 26 Dec 03:22 |

**The last task should end at about 23:30–24:00 UTC on 25 December** (`bound_max` `16703292_4`, once its runs reach
a day boundary after the 20-hour mark), and no later than its time limit, 03:22 UTC on 26 December. `saas_orc` job 5
had no task when cron was stopped (its last one ended at 06:55 UTC), so it ends where it is. A task's `--requeue` can
restart it if ORC preempts it or a node fails; that would carry on from its last save, not from day 0.

At 07:34 UTC, 14 runs in these tasks had stopped and saved, 5 had failed earlier (saas_max job 2's four known
crashers, saas_orc s10) and 84 were still going. [`scripts/stopwatch.py`](scripts/stopwatch.py) prints this per task.

<!-- end-of-session:tasks -->
### At the end of this session (11:43 UTC)

[`scripts/endstate.py`](scripts/endstate.py) read every task's Slurm state and the last attempt in its Slurm log:

| Plan | Task | State | Started (UTC) | Ended (UTC) | Runs | Stopped and saved | Error | Still going | Days saved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decade_pkgfn3 | `16682602_1` | COMPLETED | 24 Dec 10:02 | 25 Dec 07:42 | 4 | 4 | 0 | 0 | 1306, 1581, 1361, 1406 |
| decade_pkgfn3 | `16682602_3` | COMPLETED | 24 Dec 10:02 | 25 Dec 07:43 | 4 | 4 | 0 | 0 | 1676, 1793, 1457, 1434 |
| decade_pkgfn3 | `16683422_2` | COMPLETED | 24 Dec 11:02 | 25 Dec 09:21 | 4 | 4 | 0 | 0 | 1466, 1471, 1476, 1411 |
| decade_bofn3 | `16682643_1` | COMPLETED | 24 Dec 10:07 | 25 Dec 08:05 | 4 | 4 | 0 | 0 | 1290, 1455, 1498, 1399 |
| decade_bofn3 | `16682643_2` | COMPLETED | 24 Dec 10:07 | 25 Dec 07:57 | 4 | 4 | 0 | 0 | 1387, 1306, 1228, 1294 |
| decade_bofn3 | `16683498_3` | COMPLETED | 24 Dec 11:07 | 25 Dec 09:08 | 4 | 4 | 0 | 0 | 1392, 1249, 1430, 1238 |
| tier1b_orc | `16682796_1` | COMPLETED | 24 Dec 10:17 | 25 Dec 08:15 | 4 | 4 | 0 | 0 | 1385, 1582, 1443, 1356 |
| tier1b_orc | `16682796_2` | COMPLETED | 24 Dec 10:17 | 25 Dec 08:18 | 4 | 4 | 0 | 0 | 1443, 1368, 1395, 1315 |
| tier1b_orc | `16682796_4` | COMPLETED | 24 Dec 10:17 | 25 Dec 07:44 | 4 | 4 | 0 | 0 | 1251, 1473, 1308, 1470 |
| tier1b_orc | `16682796_5` | COMPLETED | 24 Dec 10:17 | 25 Dec 07:50 | 4 | 4 | 0 | 0 | 1432, 1479, 1382, 1687 |
| tier1b_orc | `16682796_6` | COMPLETED | 24 Dec 10:17 | 25 Dec 09:05 | 4 | 4 | 0 | 0 | 1357, 1528, 1413, 1228 |
| tier1b_orc | `16682796_8` | COMPLETED | 24 Dec 10:17 | 25 Dec 08:09 | 4 | 4 | 0 | 0 | 1211, 1816, 1505, 1239 |
| tier1b_orc | `16683662_3` | COMPLETED | 24 Dec 11:17 | 25 Dec 08:57 | 4 | 4 | 0 | 0 | 1475, 1224, 1310, 1465 |
| tier1b_orc | `16683662_7` | COMPLETED | 24 Dec 11:17 | 25 Dec 09:02 | 4 | 4 | 0 | 0 | 1485, 1413, 1290, 1295 |
| saas_max | `16685256_1` | COMPLETED | 24 Dec 13:12 | 25 Dec 10:56 | 5 | 4 | 0 | 0 | 1221, 1119, 1274, 1170 |
| saas_max | `16685256_3` | RUNNING | 24 Dec 13:12 |  | 5 | 1 | 0 | 3 | 479 |
| saas_max | `16687064_2` | RUNNING | 24 Dec 15:12 |  | 5 | 0 | 4 | 1 |  |
| saas_max | `16689243_4` | RUNNING | 24 Dec 17:12 |  | 5 | 0 | 0 | 5 |  |
| saas_orc | `16682062_1` | CANCELLED | 24 Dec 09:27 | 25 Dec 07:12 | 3 | 0 | 2 | 1 (task ended) |  |
| saas_orc | `16690430_3` | RUNNING | 24 Dec 18:27 |  | 2 | 0 | 1 | 1 |  |
| saas_orc | `16698873_6` | RUNNING | 25 Dec 00:27 |  | 1 | 0 | 0 | 1 |  |
| bound_max | `16700169_3` | RUNNING | 25 Dec 01:22 |  | 4 | 0 | 0 | 4 |  |
| bound_max | `16700169_5` | RUNNING | 25 Dec 01:22 |  | 4 | 0 | 0 | 4 |  |
| bound_max | `16701688_1` | RUNNING | 25 Dec 02:22 |  | 4 | 0 | 0 | 4 |  |
| bound_max | `16701688_2` | RUNNING | 25 Dec 02:22 |  | 4 | 0 | 0 | 4 |  |
| bound_max | `16701688_6` | RUNNING | 25 Dec 02:22 |  | 4 | 0 | 0 | 4 |  |
| bound_max | `16703292_4` | RUNNING | 25 Dec 03:22 |  | 4 | 0 | 0 | 4 |  |

- **All 14 `tier1b_orc` and `decade_*` tasks ended by themselves** (COMPLETED, 07:42–09:21 UTC), and every one of their
  56 runs stopped at a day boundary and saved. `saas_max` `16685256_1` ended the same way at 10:56 UTC: 4 runs saved,
  and its fifth (`…saasbo_generous_s6_saas_max_h-0.25`) was not started because the task's time was up, so its newest
  save is still the one an earlier task made (kept). Nothing was cancelled after `16682062_1`.
- **Still running at 11:43 UTC:** 11 tasks of `saas_max`, `saas_orc` and `bound_max`, with 35 runs going. Each of
  those runs saved at the end of each of its last three waves ([`scripts/lastsave.py`](scripts/lastsave.py)), so none is
  in `gpbo_s4`'s position, and none was cancelled.
- The 7 errors are all `LinAlgError` (matrix not positive definite) and were known before this session: `saas_max`
  job 2's four and `saas_orc`'s three (two in job 1, one in job 3). "Not started" means the task's time ran out before
  that run's turn; its newest save is kept and a resumed plan carries it on.
- **The last should end at about 23:30–24:00 UTC tonight** (`bound_max` `16703292_4`), and no later than 03:22 UTC on
  26 December. The `twin6-keep` line keeps each final save within 10 minutes; the next session can confirm it with
  `keepcheck.py` and copy those saves (they are not in this session's copies).
- ORC's crontab still matched [`crontab_after_20261225T0704Z.txt`](crontab_after_20261225T0704Z.txt) at 11:43 UTC (sha256
  `1521f867…`, 21 lines).
<!-- /end-of-session:tasks -->

## 3. Every save is kept

[`scripts/keepcheck.py`](scripts/keepcheck.py) walked each plan's `keep/index.tsv` and `keep/moved.tsv` at 07:20 UTC.
It matched every kept save to its simulated day, from the wave's `ids.log` and, where a wave's log copy ended early,
from the Slurm log. It also checked each live checkpoint against the kept copies:

| Plan | Kept saves | GB | Runs with a save | In ORC's archive area | Day from the Slurm log |
| --- | --- | --- | --- | --- | --- |
| tier1b_orc | 413 | 240.5 | 32 of 32 | 108 | 0 |
| bound_max | 336 | 206.9 | 24 of 24 | 109 | 4 |
| decade_pkgfn3 | 156 | 90.0 | 12 of 12 | 108 | 4 |
| decade_bofn3 | 156 | 90.7 | 12 of 12 | 107 | 0 |
| saas_orc | 167 | 3.6 | 26 of 48 | 155 | 3 (6 without a day) |
| saas_max | 174 | 3.0 | 17 of 24 | 135 | 12 (1 without a day) |
| saas_bofn | 10 | 4.1 | 10 of 12 | 10 | 0 |

No size mismatches, no missing files, no log line without its kept file, and no live checkpoint that isn't a kept
inode. A run with no save finished inside one task, so it never needed one. The `twin6-keep` cron line stays on, so
the saves made as the running tasks stop are kept within 10 minutes (sooner through each task's exit trap).

- [`saves_20261225T0720Z.csv`](saves_20261225T0720Z.csv): every kept save: plan, job, run, UTC saved, simulated
  day, bytes, sha256, where it is (`~/` is home, `archive:` is ORC's archive area).
- [`saves_newest_20261225T0720Z.csv`](saves_newest_20261225T0720Z.csv): each run's newest save, with its day, size
  and sha256. The saves made as the tasks stop today will supersede these; a later file here lists them.
- [`keep_20261225T0720Z.json`](keep_20261225T0720Z.json): the same per run.

<!-- end-of-session:keep -->
**Rechecked at 11:43 UTC for all 11 plans** (same script; r6g_arms's one save is in `~/vcl_hpc/runs/427-51694073321/`):

| Plan | Kept saves | GB | Problems |
| --- | --- | --- | --- |
| tier1b_orc | 445 | 260.9 | 0 |
| bound_max | 336 | 206.9 | 0 |
| decade_pkgfn3 | 168 | 97.7 | 0 |
| decade_bofn3 | 168 | 98.9 | 0 |
| saas_orc | 167 | 3.6 | 0 |
| saas_max | 179 | 3.1 | 0 |
| saas_bofn | 10 | 4.1 | 0 |
| tier2_orc | 218 | 85.2 | 0 |
| tier3_orc | 64 | 27.5 | 0 |
| tier4_orc | 165 | 66.7 | 0 |
| tier5_orc | 36 | 15.0 | 0 |
| **total** | 1,956 | 869.7 | |

Every save is still kept, with no size mismatch, no log line without its kept file and no live checkpoint that isn't
a kept inode. The final saves of the 15 tasks that have ended, and the one `saas_max` `16685256_3` has made so far, are among them. [`saves_20261225T1143Z.csv`](saves_20261225T1143Z.csv) lists every kept
save and [`saves_newest_20261225T1143Z.csv`](saves_newest_20261225T1143Z.csv) each run's newest; they supersede the 07:20 files.
<!-- /end-of-session:keep -->

### Resuming a plan

Uncomment its line: in `crontab -e`, delete the `#OFF ` at the start of the plan's line (and the dated comment above
it, if you like). The next hour's run of that line submits the plan's unfinished jobs, and each run carries on from
its newest save. To submit once by hand instead, run the line's own command on ORC, for example:

```
TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=192G HOURS=21 \
  bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier1b_orc.json claude/issue-557-20261209-2227
```

| Plan | MEM | HOURS | Submitted by |
| --- | --- | --- | --- |
| decade_pkgfn3, decade_bofn3, tier1b_orc | 192G | 21 | `orc.sh submit twin out/twin6/slices/<plan>.json claude/issue-557-20261209-2227` |
| bound_max | 192G | 20 | the same |
| saas_max | 16G | 21 | `~/vcl_hpc/runs/427-51705904394/submit_except.sh saas_max` + its four crashing runs (`…saasbo_generous_s7_saas_max_h-0.25`, `…s7…h-1.0`, `…s10…h-0.25`, `…s10…h-1.0`) |
| saas_orc | 16G | 22 | `~/vcl_hpc/runs/427-51705904394/submit_except.sh saas_orc r6c_vertical_parallel_saasbo_generous_s7 r6c_vertical_parallel_saasbo_generous_s10` |

All lines use `TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3`. Resuming
would carry on with the planners that have issue 591's bugs; a fixed planner needs new plans, not these.

## 4. The first three years can be read from a save without simulating further

[`scripts/ckread.py`](scripts/ckread.py) loads a copy of a save and reads the campaign results straight out of the
twin it holds: each campaign's new alloys by day (`curve_new`, as `bench6.simulate` builds it), the day each
target is first reached (T1/T2/T3 from `like6.targets()`, the day within 5/2/1 % of the best), and the day-730 and
day-1096 readouts (`round6c.at_day`, `spend_as_of`). Read-only job `16710307` copied one save per plan to node-local
disk, checked its sha256 against the keep index (all six matched) and ran it in the plan's own worktree and image.

| Plan | Save read (run) | Day of save | Load | Al T1 / T2 / T3 day | Cu T1 / T2 / T3 day | Al best new at day 730 / 1096 | Cu best new at day 730 / 1096 | Check against the finished run's row |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| saas_orc | `r6c_conventional_external_saasbo_generous_s11` | 1167 | 16 s | 574.4 / not by 1167 / not by 1167 | not by 1167 / not by 1167 / not by 1167 | 0.5342 / 0.5889 | 0.3545 / 0.3545 | all 20 values match |
| saas_max | `r6c_vertical_parallel_saasbo_generous_s1_saas_max_h-0.25` | 1181 | 17 s | 223.6 / 400.9 / 457.7 | 356.2 / 356.2 / 500.1 | 0.8061 / 0.8061 | 0.7238 / 0.7391 | all 20 values match |
| tier1b_orc | `r6c_vertical_parallel_pkgfn3_generous_s15` | 1149 | 31 s | 115.7 / 186.7 / 186.7 | 274.8 / 274.8 / not by 1149 | 0.8144 / 0.8144 | 0.6757 / 0.6757 | no row (run unfinished) |
| bound_max | `r6c_vertical_parallel_bofn3_generous_s2_bound_h-0.25` | 1189 | 24 s | 182.7 / 182.7 / 182.7 | 289.0 / 289.0 / 978.1 | 0.8348 / 0.8348 | 0.6776 / 0.7287 | no row (run unfinished) |
| decade_pkgfn3 | `r6c_vertical_parallel_pkgfn3_generous_s10_d3652` | 1134 | 29 s | 193.7 / 196.7 / 205.6 | 296.1 / 309.2 / 313.8 | 0.8547 / 0.8547 | 0.7204 / 0.7204 | no row (run unfinished) |
| decade_bofn3 | `r6c_vertical_parallel_bofn3_generous_s11_d3652` | 1156 | 26 s | 226.4 / 238.4 / 255.7 | 321.4 / 330.3 / 431.1 | 0.8662 / 0.8662 | 0.7531 / 0.7531 | no row (run unfinished) |

Al is `flaime_al` and Cu is `onr_cu`. A save loads in 16–31 s and uses at most 3.0 GB of memory
([`readtest/`](readtest/)). Everything up to the save's day is exact: for the two saves whose runs have since finished,
all 20 compared values (best new alloy and number of new alloys at days 730 and 1096 for both campaigns, campaign
spend, the curve to day 1167 or 1181, and the T1–T3 days) equal the finished run's row. A target not reached by the
save's day reads "not by" that day, because the run could still reach it later. Only the first three years were tested;
nothing was extracted for the other saves yet.

## 5. Plans left as they are

| Plan | Runs with rows | CPU-hours used | Finished | CPU-hours still needed |
| --- | --- | --- | --- | --- |
| saas_bofn | 12 of 12 | 460 | 13 Dec | 0 |
| tier2_orc | 224 of 224 | 7,101 | 15 Dec | 0 |
| tier3_orc | 64 of 64 | 2,910 | 14 Dec | 0 |
| tier4_orc | 128 of 128 | 5,380 | 15 Dec | 0 |
| tier5_orc | 32 of 32 | 1,548 | 13 Dec | 0 |

Their cron lines still run hourly, but find nothing to submit. For comparison, the stopped plans had used:
tier1b_orc 10,372 CPU-hours (0 of 32 rows), bound_max 7,595 (0 of 24), decade_pkgfn3 3,884 (0 of 12),
decade_bofn3 3,887 (0 of 12), saas_orc 7,321 (40 of 48) and saas_max 4,985 (4 of 24)
([`progress_20261225T0707Z.txt`](progress_20261225T0707Z.txt)).

## 6. What these runs never recorded

- **Each decision's candidates, predictions and scores.** The twin can trace every iteration's proposals with their
  acquisition value, EI, predicted mean and SD (`Twin(trace=True)`, `campaign._trace_action`), but the grid runs ran
  with the trace off. None of it was written. It can be recovered only by replaying a run from a save with the trace
  on. The trace was built not to change any random draw, so a replay makes the same decisions.
- **Each fit's hyperparameters.** No fit's kernel hyperparameters or GP state were logged. A save holds the twin with
  its policies' current GP nodes, so each kept save holds the models as they were fitted at that day. With one save
  a wave, that is a fitted model every wave (every 20–60 simulated days in the network plans). Fits in between can only be re-made by replay.
  Only the SAAS arms logged each fit's timing (`saas/timings.d/*.jsonl`).
- **Event logs of unfinished runs.** `bench6` writes a run's event log only when the run finishes. None of the 80
  `tier1b_orc`, `bound_max` and `decade_*` runs finished, so none has one. `tw.event_log()` on a save writes it up to
  that save's day.
- **Each task's node-level resource use beyond Slurm's.** Memory peaks come from `sacct` (in each pack's
  `PROVENANCE.json`). Nothing sampled memory or CPU within a task.

## Files

- `crontab_*.txt`: before and after.
- `saves_*.csv`, `keep_*.json`: the save manifests above (the `T1143Z` ones are the newest).
- `endstate_20261225T1143Z.txt`: every task's state at the end of this session ([`scripts/endstate.py`](scripts/endstate.py)).
- `progress_20261225T0707Z.*`: every plan's progress at 07:07 UTC ([`scripts/progress.py`](scripts/progress.py)).
- `readtest/`: the read test's outputs, its pick list and its Slurm log.
- `stacks/`: one stack sample of r6g_arms job 3 (s10), 07:05 UTC.
- `envlock/`: the twin6 environment lock: conda and pip lists, Python, the image's sha256 and OS. (Named `envlock/` because the repo's `.gitignore` leaves out folders named `env/`.)
- `transfer/`: the copy off ORC: each pack's ledger (`packN.MANIFEST.csv`, with what Box and OneDrive hold), the
  uploader's records, and [`transfer/saves_copy_status.csv`](transfer/saves_copy_status.csv), the list a later session
  resumes from. See [`transfer/README.md`](transfer/README.md).
- `zenodo-batch1/`: the public batch prepared for Zenodo (`MANIFEST.csv`, `README.md`, `REVIEW.json`), the local gate
  on the 13 bundles as uploaded (`gate_local_part*.txt`: 0 pattern hits; it fails only for want of `REVIEW.json`, by
  design), the earlier gate on the per-job bundles (`gate_local_perjob_*`) and the scan summary. The encrypted files are
  this run's artifact `orc-data-51741765495`.
- `scripts/`: everything this session ran on ORC and on the runner (see each file's header).
