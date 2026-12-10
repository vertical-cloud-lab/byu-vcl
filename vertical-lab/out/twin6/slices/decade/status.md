# Round 6 plan `decade`: status after workflow run 48550044179

47 of 48 runs have rows (3 new in this wave); 0 are waiting on a checkpoint and 1 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `48550044179`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 8 | `r6c_conventional_external_pkgfn3_generous_s5_d3652` | no row, no checkpoint |

## Files

* rows-decade-4: decade.slice-decade-4.jsonl: 2 new rows (6 in the file)
* rows-decade-5: decade.slice-decade-5.jsonl: 1 new rows (6 in the file)
* rows-decade-8: decade.slice-decade-8.jsonl: 0 new rows (5 in the file)
