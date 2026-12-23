# Round 6 plan `r6g_arms`: status after workflow run 51342959216

62 of 64 runs have rows (1 new in this wave); 2 are waiting on a checkpoint and 0 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `51342959216`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 3 | `r6g_conventional_external_pkgfn3_generous_s10` |  |
| 11 | `r6g_conventional_external_bofn3_generous_s14` | 1800 |

## Files

* rows-r6g_arms-11: g_arms.slice-r6g_arms-11.jsonl: 0 new rows (4 in the file)
* rows-r6g_arms-12: g_arms.slice-r6g_arms-12.jsonl: 1 new rows (5 in the file)
* rows-r6g_arms-3: g_arms.slice-r6g_arms-3.jsonl: 0 new rows (5 in the file)
