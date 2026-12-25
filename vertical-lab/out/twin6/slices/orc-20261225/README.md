# ORC session 427-51705904394 (2026-12-25): issue 557's plans

Started from PR 427 at sgbaird's request. Times are UTC. The work was done from the session folder
`~/vcl_hpc/runs/427-51705904394` on ORC. Nothing was submitted and nothing was deleted.

## The six SAASBO runs that raise `LinAlgError`

These are `r6c_vertical_parallel_saasbo_generous_s7` and `_s10` in `saas_orc`, and the same two seeds at 0.25 h and 1 h in
`saas_max`. Each one raises `LinAlgError: Matrix is not positive definite` in `saas6.TinySAAS._factor`
(`np.linalg.cholesky`, `saas6.py:590`, reached from `propose` at `saas6.py:673`). None of them has a checkpoint, so each
starts again from day 0 every time it is resubmitted.

| Task | What it was working on (rows, checkpoints, `ids.log`) | Action |
|---|---|---|
| saas_orc job 2, `16700321_2` | Only `_s7` was left (6 of 7 rows), from day 0, with 34 errors recorded | Cancelled at 02:17:08 |
| saas_orc job 3, `16690430_3` | `_s8` from its day-1633 checkpoint; `_s10` had already raised in this task (21:36) | Left running |
| saas_max job 2, `16687064_2` | `_s3_saas_max_h-1.0` from its day-810 checkpoint; all four crashing runs had already raised in this task (00:15) | Left running |

**Cron:** the two lines tagged `# twin6-saas_orc` and `# twin6-saas_max` now call
[`submit_except.sh`](submit_except.sh) instead of `orc.sh submit twin`, with the six run ids. Each line has a dated
comment line above it. The rest of the crontab is unchanged: compare
[`crontab_before_20261225T0216Z.txt`](crontab_before_20261225T0216Z.txt) and
[`crontab_new_20261225T0216Z.txt`](crontab_new_20261225T0216Z.txt) (installed 02:16:44; made by
[`cron_edit.py`](cron_edit.py)). `submit_except.sh` does what `orc.sh submit twin` does for one plan: the same sbatch
line, `sif` file and hours. The difference is that it leaves out any job whose only runs left are the named ones. Its
first run, at 02:27, printed `saas_orc: nothing to submit (queued: 5,6,3,1; left out, only named runs left: jobs 2)`.

**What still happens:** while saas_orc job 3 or saas_max job 2 has another run left, a resubmitted task runs the
whole run list of its job, crashing runs included. Once that other run has its row, the job is no longer resubmitted.

**Also crashing, but not among the six (left alone):**

- saas_orc job 1: `r6c_vertical_parallel_saasbo_generous_s14` raises from its day-729 checkpoint (saved 2026-12-12), and
  `r6c_conventional_external_saasbo_generous_s6` raises from day 0.
- saas_orc job 5: `r6c_conventional_external_saasbo_generous_s4` raises from day 0. It is the only run task `16698873_5`
  is working on.
- saas_orc job 1: `r6c_vertical_parallel_gpbo_generous_s4` doesn't crash, but it has saved nothing since 2026-12-17 01:57
  (day 1667). Every task since then has hit the 24 h limit before reaching a save.

## Progress of the older plans (read-only, 02:37 UTC)

Made by [`progress.py`](progress.py). Its output is in [`progress_20261225.txt`](progress_20261225.txt) and
[`progress_20261225.json`](progress_20261225.json). Dates are 2027 unless they say otherwise.

| Plan | Runs with rows | Unfinished runs: smallest / median / largest day (of) | Days gained in the last wave, median (range) | CPU-h so far (plan's estimate) | Expected finish: last wave's pace / gains still falling |
|---|---|---|---|---|---|
| tier1b_orc | 0 of 32 | 1181 / 1368 / 1762 (1826) | 37 (19-58) | 10,229 (6,771) | Jan 18 / Feb 2 |
| bound_max | 0 of 24 | 1114 / 1366 / 1583 (1826) | 32 (23-52) | 7,489 (4,331) | Jan 21 / Feb 11 |
| decade_pkgfn3 | 0 of 12 | 1278 / 1402 / 1745 (3652) | 41 (30-54) | 3,830 (7,824) | Mar 5 / 3 of 12 runs take over a year, the rest by Nov 24 |
| decade_bofn3 | 0 of 12 | 1194 / 1310 / 1463 (3652) | 30 (28-39) | 3,834 (5,252) | Mar 12 / 2 of 12 runs take over a year, the rest by Dec 22 |
| saas_orc | 40 of 48 | 0 / 364 / 1667 (1826) | 21 and 196 (2 runs still advancing) | 7,253 (3,566) | s5 by Dec 26-27, 2026; s8 by Jan 3-5. The other 6 never as things stand (see above) |
| saas_max | 4 of 24 | 0 / 719 / 1267 (1826) | 21 (8-243) | 4,914 (5,532) | May 8 / 4 of 13 runs take over a year, the rest by Aug 26. Plus 3 runs not yet started and the 4 that were left out |
| saas_bofn | 12 of 12 | - | - | 460 (1,245) | Finished Dec 13, 2026 |
| tier2_orc | 224 of 224 | - | - | 7,101 (9,235) | Finished Dec 15, 2026 |
| tier3_orc | 64 of 64 | - | - | 2,910 (2,752) | Finished Dec 14, 2026 |
| tier4_orc | 128 of 128 | - | - | 5,380 (5,504) | Finished Dec 15, 2026 |
| tier5_orc | 32 of 32 | - | - | 1,548 (1,408) | Finished Dec 13, 2026 |

What the numbers rest on:

- **Rows:** a run counts as finished when its row is in its job's worktree (`twin_slices.done_ids`).
- **Days:** the last `stopped at day N and saved` line for each run, read from every kept `ids.log` (`keep/logs/job-k/`)
  and from the current one. A run with no checkpoint is at day 0, whether it raises from day 0 or hasn't started yet
  (3 in saas_max, which are waiting for a free slot in their jobs). Horizons come from the run id: `_d<N>`, otherwise
  1826.
- **Days gained:** the difference between each advancing run's last two saves.
- **CPU-h:** allocated core-hours (elapsed time × CPUs) of every task with the plan's job name since it started on
  2026-12-11, from `sacct`. This includes failed, out-of-memory, timed-out and cancelled tasks. The figure in brackets
  is the plan's own `cpu_hours`.
- **Expected finish, last wave's pace:** each advancing run keeps its last gain, and does one wave per measured spacing
  of its job's waves (22 h for the 21 h plans: the simulation, then the save, then the next hourly cron run). If a run
  hasn't saved in the current wave yet, that wave counts as its first. A plan finishes with its slowest run. This is
  optimistic, because gains have fallen in nearly every wave.
- **Expected finish, gains still falling:** each run's last gain shrinks as a power of its simulated day. The exponent
  is the median over the plan's runs of a fit to each run's last five waves: 2.0 for tier1b_orc, 2.0 for bound_max,
  2.75 for decade_pkgfn3, 2.24 for decade_bofn3 and 2.68 for saas_max. "Over a year" means more than 400 waves. This
  is pessimistic if the cost of a simulated day levels off.
- Both estimates assume the cron line keeps resubmitting within the hour and that the queue doesn't hold tasks back.
  So far the waves have been 22 h apart.
- **saas_max:** the 1 h runs set the finish. In the last wave they gained 8 to 48 days (median 16), against 32 to 243 for
  the 0.25 h runs.

## Files

All of these are byte-identical to the copies on ORC in `~/vcl_hpc/runs/427-51705904394/`.

| File | What |
|---|---|
| `submit_except.sh` | What the two cron lines call now. Usage: `bash submit_except.sh PLAN RUN_ID [RUN_ID ...]`; `DRY=1` prints the sbatch line instead of submitting |
| `cron_edit.py` | Rewrites the two tagged cron lines |
| `crontab_before_20261225T0216Z.txt`, `crontab_new_20261225T0216Z.txt` | The crontab before and after. A second copy of the first is in `~/vcl_hpc/logs/crontab_before_20261225T0216Z_pr427.txt` |
| `progress.py`, `progress_20261225.txt`, `progress_20261225.json` | The progress report above |
| `pack_saas.py` | Packs the finished SAASBO rows from the job worktrees, read-only, for [`out/twin6/runs/`](../../runs/) |
| `jobstate.py`, `errs.py`, `stagecheck.py`, `peek.sh` | The read-only checks used for the cancel decision, and the py-spy sampler for s10 |
