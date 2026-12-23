# Round 6 plan `r6g_arms`: status after workflow run 51223794131

61 of 64 runs have rows (5 new in this wave); 1 are waiting on a checkpoint and 2 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `51223794131`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 3 | `r6g_conventional_external_pkgfn3_generous_s10` |  |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 11 | `r6g_conventional_external_bofn3_generous_s14` | no row, no checkpoint |
| 12 | `r6g_conventional_external_bofn3_generous_s9` | no row, no checkpoint |

## Files

* rows-r6g_arms-11: g_arms.slice-r6g_arms-11.jsonl: 1 new rows (4 in the file)
* rows-r6g_arms-12: g_arms.slice-r6g_arms-12.jsonl: 1 new rows (4 in the file)
* rows-r6g_arms-3: g_arms.slice-r6g_arms-3.jsonl: 0 new rows (5 in the file)
* rows-r6g_arms-5: g_arms.slice-r6g_arms-5.jsonl: 2 new rows (5 in the file)
* rows-r6g_arms-7: g_arms.slice-r6g_arms-7.jsonl: 1 new rows (5 in the file)
