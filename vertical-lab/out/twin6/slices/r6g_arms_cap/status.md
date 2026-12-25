# Round 6 plan `r6g_arms_cap`: status after workflow run 51727788992

1 of 32 runs have rows (1 new in this wave); 31 are waiting on a checkpoint and 0 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `51727788992`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 1 | `r6g_vertical_parallel_bofn3_generous_s0_no6c-uncap` | 1548 |
| 1 | `r6g_vertical_parallel_bofn3_generous_s2_no6c-uncap` | 1653 |
| 1 | `r6g_vertical_parallel_pkgfn3_generous_s0_no6c-uncap` | 1637 |
| 1 | `r6g_vertical_parallel_pkgfn3_generous_s2_no6c-uncap` | 1328 |
| 2 | `r6g_vertical_parallel_bofn3_generous_s10_no6c-uncap` | 1476 |
| 2 | `r6g_vertical_parallel_bofn3_generous_s3_no6c-uncap` | 1421 |
| 2 | `r6g_vertical_parallel_pkgfn3_generous_s10_no6c-uncap` | 1381 |
| 3 | `r6g_vertical_parallel_bofn3_generous_s11_no6c-uncap` | 1399 |
| 3 | `r6g_vertical_parallel_bofn3_generous_s4_no6c-uncap` | 1439 |
| 3 | `r6g_vertical_parallel_pkgfn3_generous_s11_no6c-uncap` | 1621 |
| 3 | `r6g_vertical_parallel_pkgfn3_generous_s4_no6c-uncap` | 1373 |
| 4 | `r6g_vertical_parallel_bofn3_generous_s12_no6c-uncap` | 1440 |
| 4 | `r6g_vertical_parallel_bofn3_generous_s5_no6c-uncap` | 1523 |
| 4 | `r6g_vertical_parallel_pkgfn3_generous_s12_no6c-uncap` | 1171 |
| 4 | `r6g_vertical_parallel_pkgfn3_generous_s5_no6c-uncap` | 1769 |
| 5 | `r6g_vertical_parallel_bofn3_generous_s13_no6c-uncap` | 1529 |
| 5 | `r6g_vertical_parallel_bofn3_generous_s6_no6c-uncap` | 1634 |
| 5 | `r6g_vertical_parallel_pkgfn3_generous_s13_no6c-uncap` | 1644 |
| 5 | `r6g_vertical_parallel_pkgfn3_generous_s6_no6c-uncap` | 1522 |
| 6 | `r6g_vertical_parallel_bofn3_generous_s14_no6c-uncap` | 1451 |
| 6 | `r6g_vertical_parallel_bofn3_generous_s7_no6c-uncap` | 1446 |
| 6 | `r6g_vertical_parallel_pkgfn3_generous_s14_no6c-uncap` | 1619 |
| 6 | `r6g_vertical_parallel_pkgfn3_generous_s7_no6c-uncap` | 1603 |
| 7 | `r6g_vertical_parallel_bofn3_generous_s15_no6c-uncap` | 1368 |
| 7 | `r6g_vertical_parallel_bofn3_generous_s8_no6c-uncap` | 1487 |
| 7 | `r6g_vertical_parallel_pkgfn3_generous_s15_no6c-uncap` | 1421 |
| 7 | `r6g_vertical_parallel_pkgfn3_generous_s8_no6c-uncap` | 1606 |
| 8 | `r6g_vertical_parallel_bofn3_generous_s1_no6c-uncap` | 1306 |
| 8 | `r6g_vertical_parallel_bofn3_generous_s9_no6c-uncap` | 1559 |
| 8 | `r6g_vertical_parallel_pkgfn3_generous_s1_no6c-uncap` | 1548 |
| 8 | `r6g_vertical_parallel_pkgfn3_generous_s9_no6c-uncap` | 1418 |

## Files

* rows-r6g_arms_cap-2: g_arms_cap.slice-r6g_arms_cap-2.jsonl: 1 new rows (1 in the file)
