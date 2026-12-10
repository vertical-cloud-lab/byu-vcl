# Round 6 plan `decade`: status after workflow run 48493290231

44 of 48 runs have rows (19 new in this wave); 3 are waiting on a checkpoint and 1 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `48493290231`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 4 | `r6c_conventional_external_pkgfn3_generous_s1_d3652` | 2979 |
| 4 | `r6c_conventional_external_bofn3_generous_s9_d3652` | 3054 |
| 5 | `r6c_conventional_external_bofn3_generous_s2_d3652` | 3286 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 8 | `r6c_conventional_external_pkgfn3_generous_s5_d3652` | no row, no checkpoint |

## Files

* rows-decade-1: decade.slice-decade-1.jsonl: 1 new rows (6 in the file)
* rows-decade-3: decade.slice-decade-3.jsonl: 5 new rows (6 in the file)
* rows-decade-4: decade.slice-decade-4.jsonl: 3 new rows (4 in the file)
* rows-decade-5: decade.slice-decade-5.jsonl: 4 new rows (5 in the file)
* rows-decade-7: decade.slice-decade-7.jsonl: 5 new rows (6 in the file)
* rows-decade-8: decade.slice-decade-8.jsonl: 1 new rows (5 in the file)
