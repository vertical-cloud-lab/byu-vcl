# Round 6 plan `r6g_arms`: status after workflow run 51278550181

61 of 64 runs have rows (0 new in this wave); 2 are waiting on a checkpoint and 1 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `51278550181`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 3 | `r6g_conventional_external_pkgfn3_generous_s10` |  |
| 12 | `r6g_conventional_external_bofn3_generous_s9` | 1754 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 11 | `r6g_conventional_external_bofn3_generous_s14` | no row, no checkpoint |

## Files

* rows-r6g_arms-11: g_arms.slice-r6g_arms-11.jsonl: 0 new rows (4 in the file)
* rows-r6g_arms-12: g_arms.slice-r6g_arms-12.jsonl: 0 new rows (4 in the file)
* rows-r6g_arms-3: g_arms.slice-r6g_arms-3.jsonl: 0 new rows (5 in the file)
