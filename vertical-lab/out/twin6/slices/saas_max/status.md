# Round 6 plan `saas_max`: status after ORC fetch 20261225T022208Z

4 of 24 runs have rows (4 new in this wave); 13 are waiting on a checkpoint and 7 have neither. Everything is simulated.

**To carry on (on ORC):** over the ORC connection, `bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_max.json`: each job with runs left carries on first the runs it saved in its own worktree (`~/vcl_hpc/twin6/saas_max/jobs/job-<k>`). Then `bash hpc/byu_rc/orc.sh fetch twin out/twin6/slices/saas_max.json` from the runner folds the new rows in.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 1 | `r6c_vertical_parallel_saasbo_generous_s0_saas_max_h-1.0` | 1101 |
| 1 | `r6c_vertical_parallel_saasbo_generous_s2_saas_max_h-1.0` | 1259 |
| 1 | `r6c_vertical_parallel_saasbo_generous_s6_saas_max_h-1.0` | 1146 |
| 1 | `r6c_vertical_parallel_saasbo_generous_s2_saas_max_h-0.25` | 808 |
| 2 | `r6c_vertical_parallel_saasbo_generous_s3_saas_max_h-1.0` | 810 |
| 3 | `r6c_vertical_parallel_saasbo_generous_s11_saas_max_h-1.0` | 736 |
| 3 | `r6c_vertical_parallel_saasbo_generous_s4_saas_max_h-1.0` | 729 |
| 3 | `r6c_vertical_parallel_saasbo_generous_s8_saas_max_h-1.0` | 709 |
| 3 | `r6c_vertical_parallel_saasbo_generous_s4_saas_max_h-0.25` | 452 |
| 4 | `r6c_vertical_parallel_saasbo_generous_s1_saas_max_h-1.0` | 941 |
| 4 | `r6c_vertical_parallel_saasbo_generous_s5_saas_max_h-1.0` | 702 |
| 4 | `r6c_vertical_parallel_saasbo_generous_s9_saas_max_h-1.0` | 936 |
| 4 | `r6c_vertical_parallel_saasbo_generous_s5_saas_max_h-0.25` | 1267 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 1 | `r6c_vertical_parallel_saasbo_generous_s6_saas_max_h-0.25` | no row, no checkpoint |
| 2 | `r6c_vertical_parallel_saasbo_generous_s10_saas_max_h-1.0` | no row, no checkpoint |
| 2 | `r6c_vertical_parallel_saasbo_generous_s7_saas_max_h-1.0` | no row, no checkpoint |
| 2 | `r6c_vertical_parallel_saasbo_generous_s10_saas_max_h-0.25` | no row, no checkpoint |
| 2 | `r6c_vertical_parallel_saasbo_generous_s7_saas_max_h-0.25` | no row, no checkpoint |
| 3 | `r6c_vertical_parallel_saasbo_generous_s8_saas_max_h-0.25` | no row, no checkpoint |
| 4 | `r6c_vertical_parallel_saasbo_generous_s9_saas_max_h-0.25` | no row, no checkpoint |

## Files

* rows-saas_max-1: saas_max.slice-saas_max-1.jsonl: 1 new rows (1 in the file)
* rows-saas_max-2: saas_max.slice-saas_max-2.jsonl: 1 new rows (1 in the file)
* rows-saas_max-3: saas_max.slice-saas_max-3.jsonl: 1 new rows (1 in the file)
* rows-saas_max-4: saas_max.slice-saas_max-4.jsonl: 1 new rows (1 in the file)
