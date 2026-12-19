# Round 6 plan `r6g_arms`: status after workflow run 50437352752

56 of 64 runs have rows (13 new in this wave); 5 are waiting on a checkpoint and 3 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `50437352752`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 3 | `r6g_conventional_external_pkgfn3_generous_s10` |  |
| 5 | `r6g_conventional_external_bofn3_generous_s0` | 1696 |
| 7 | `r6g_conventional_external_bofn3_generous_s4` | 1760 |
| 11 | `r6g_conventional_external_bofn3_generous_s8` | 1472 |
| 12 | `r6g_conventional_external_bofn3_generous_s15` | 1696 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 5 | `r6g_conventional_external_bofn3_generous_s2` | no row, no checkpoint |
| 11 | `r6g_conventional_external_bofn3_generous_s14` | no row, no checkpoint |
| 12 | `r6g_conventional_external_bofn3_generous_s9` | no row, no checkpoint |

## Files

* rows-r6g_arms-10: g_arms.slice-r6g_arms-10.jsonl: 3 new rows (5 in the file)
* rows-r6g_arms-11: g_arms.slice-r6g_arms-11.jsonl: 1 new rows (3 in the file)
* rows-r6g_arms-12: g_arms.slice-r6g_arms-12.jsonl: 1 new rows (3 in the file)
* rows-r6g_arms-2: g_arms.slice-r6g_arms-2.jsonl: 1 new rows (6 in the file)
* rows-r6g_arms-3: g_arms.slice-r6g_arms-3.jsonl: 0 new rows (5 in the file)
* rows-r6g_arms-4: g_arms.slice-r6g_arms-4.jsonl: 1 new rows (6 in the file)
* rows-r6g_arms-5: g_arms.slice-r6g_arms-5.jsonl: 1 new rows (3 in the file)
* rows-r6g_arms-7: g_arms.slice-r6g_arms-7.jsonl: 2 new rows (4 in the file)
* rows-r6g_arms-8: g_arms.slice-r6g_arms-8.jsonl: 2 new rows (5 in the file)
* rows-r6g_arms-9: g_arms.slice-r6g_arms-9.jsonl: 1 new rows (5 in the file)
