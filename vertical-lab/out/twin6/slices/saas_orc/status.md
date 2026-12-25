# Round 6 plan `saas_orc`: status after ORC fetch 20261225T022208Z

40 of 48 runs have rows (40 new in this wave); 4 are waiting on a checkpoint and 4 have neither. Everything is simulated.

**To carry on (on ORC):** over the ORC connection, `bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_orc.json`: each job with runs left carries on first the runs it saved in its own worktree (`~/vcl_hpc/twin6/saas_orc/jobs/job-<k>`). Then `bash hpc/byu_rc/orc.sh fetch twin out/twin6/slices/saas_orc.json` from the runner folds the new rows in.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 1 | `r6c_vertical_parallel_saasbo_generous_s14` | 729 |
| 1 | `r6c_vertical_parallel_gpbo_generous_s4` | 1667 |
| 3 | `r6c_vertical_parallel_saasbo_generous_s8` | 1633 |
| 6 | `r6c_vertical_parallel_saasbo_generous_s5` | 1478 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 1 | `r6c_conventional_external_saasbo_generous_s6` | no row, no checkpoint |
| 2 | `r6c_vertical_parallel_saasbo_generous_s7` | no row, no checkpoint |
| 3 | `r6c_vertical_parallel_saasbo_generous_s10` | no row, no checkpoint |
| 5 | `r6c_conventional_external_saasbo_generous_s4` | no row, no checkpoint |

## Files

* rows-saas_orc-1: saas.slice-saas_orc-1.jsonl: 4 new rows (4 in the file)
* rows-saas_orc-2: saas.slice-saas_orc-2.jsonl: 6 new rows (6 in the file)
* rows-saas_orc-3: saas.slice-saas_orc-3.jsonl: 5 new rows (5 in the file)
* rows-saas_orc-4: saas.slice-saas_orc-4.jsonl: 7 new rows (7 in the file)
* rows-saas_orc-5: saas.slice-saas_orc-5.jsonl: 9 new rows (9 in the file)
* rows-saas_orc-6: saas.slice-saas_orc-6.jsonl: 9 new rows (9 in the file)
