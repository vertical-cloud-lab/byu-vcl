# Round 6 plan `r6g_arms`: status after workflow run 50393888486

43 of 64 runs have rows (43 new in this wave); 11 are waiting on a checkpoint and 10 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `50393888486`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 2 | `r6g_conventional_external_pkgfn3_generous_s7` | 1471 |
| 3 | `r6g_conventional_external_pkgfn3_generous_s10` | 1446 |
| 5 | `r6g_conventional_external_pkgfn3_generous_s12` | 1823 |
| 7 | `r6g_conventional_external_pkgfn3_generous_s14` | 1634 |
| 7 | `r6g_conventional_external_bofn3_generous_s10` | 1306 |
| 8 | `r6g_conventional_external_bofn3_generous_s11` | 1527 |
| 8 | `r6g_conventional_external_bofn3_generous_s5` | 1536 |
| 10 | `r6g_conventional_external_bofn3_generous_s13` | 1373 |
| 10 | `r6g_conventional_external_bofn3_generous_s7` | 1699 |
| 11 | `r6g_conventional_external_pkgfn3_generous_s4` | 1699 |
| 12 | `r6g_conventional_external_pkgfn3_generous_s5` | 1598 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 4 | `r6g_conventional_external_pkgfn3_generous_s9` | no row, no checkpoint |
| 5 | `r6g_conventional_external_bofn3_generous_s0` | no row, no checkpoint |
| 5 | `r6g_conventional_external_bofn3_generous_s2` | no row, no checkpoint |
| 7 | `r6g_conventional_external_bofn3_generous_s4` | no row, no checkpoint |
| 9 | `r6g_conventional_external_pkgfn3_generous_s2` | no row, no checkpoint |
| 10 | `r6g_conventional_external_pkgfn3_generous_s3` | no row, no checkpoint |
| 11 | `r6g_conventional_external_bofn3_generous_s14` | no row, no checkpoint |
| 11 | `r6g_conventional_external_bofn3_generous_s8` | no row, no checkpoint |
| 12 | `r6g_conventional_external_bofn3_generous_s15` | no row, no checkpoint |
| 12 | `r6g_conventional_external_bofn3_generous_s9` | no row, no checkpoint |

## Files

* rows-r6g_arms-1: g_arms.slice-r6g_arms-1.jsonl: 6 new rows (6 in the file)
* rows-r6g_arms-10: g_arms.slice-r6g_arms-10.jsonl: 2 new rows (2 in the file)
* rows-r6g_arms-11: g_arms.slice-r6g_arms-11.jsonl: 2 new rows (2 in the file)
* rows-r6g_arms-12: g_arms.slice-r6g_arms-12.jsonl: 2 new rows (2 in the file)
* rows-r6g_arms-2: g_arms.slice-r6g_arms-2.jsonl: 5 new rows (5 in the file)
* rows-r6g_arms-3: g_arms.slice-r6g_arms-3.jsonl: 5 new rows (5 in the file)
* rows-r6g_arms-4: g_arms.slice-r6g_arms-4.jsonl: 5 new rows (5 in the file)
* rows-r6g_arms-5: g_arms.slice-r6g_arms-5.jsonl: 2 new rows (2 in the file)
* rows-r6g_arms-6: g_arms.slice-r6g_arms-6.jsonl: 5 new rows (5 in the file)
* rows-r6g_arms-7: g_arms.slice-r6g_arms-7.jsonl: 2 new rows (2 in the file)
* rows-r6g_arms-8: g_arms.slice-r6g_arms-8.jsonl: 3 new rows (3 in the file)
* rows-r6g_arms-9: g_arms.slice-r6g_arms-9.jsonl: 4 new rows (4 in the file)
