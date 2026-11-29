# Round 6 plan `tier1`: status after workflow run 46229886718

190 of 192 runs have rows (12 new in this wave); 2 are waiting on a checkpoint and 0 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `46229886718`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 14 | `r6_vertical_parallel_bofn3_lean_s7` | 690 |
| 14 | `r6_vertical_parallel_bofn3_reorder_s7` | 730 |

## Files

* rows-tier1-14: arms.slice-tier1-14.jsonl: 10 new rows (10 in the file)
* rows-tier1-4: arms.slice-tier1-4.jsonl: 1 new rows (12 in the file)
* rows-tier1-8: arms.slice-tier1-8.jsonl: 1 new rows (12 in the file)
