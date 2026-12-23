# Round 6 plan `r6g_arms_cap`: status after workflow run 51340800102

0 of 32 runs have rows (0 new in this wave); 32 are waiting on a checkpoint and 0 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `51340800102`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 1 | `r6g_vertical_parallel_bofn3_generous_s0_no6c-uncap` | 1057 |
| 1 | `r6g_vertical_parallel_bofn3_generous_s2_no6c-uncap` | 1209 |
| 1 | `r6g_vertical_parallel_pkgfn3_generous_s0_no6c-uncap` | 1063 |
| 1 | `r6g_vertical_parallel_pkgfn3_generous_s2_no6c-uncap` | 1010 |
| 2 | `r6g_vertical_parallel_bofn3_generous_s10_no6c-uncap` | 1041 |
| 2 | `r6g_vertical_parallel_bofn3_generous_s3_no6c-uncap` | 1072 |
| 2 | `r6g_vertical_parallel_pkgfn3_generous_s10_no6c-uncap` | 1050 |
| 2 | `r6g_vertical_parallel_pkgfn3_generous_s3_no6c-uncap` | 1277 |
| 3 | `r6g_vertical_parallel_bofn3_generous_s11_no6c-uncap` | 1063 |
| 3 | `r6g_vertical_parallel_bofn3_generous_s4_no6c-uncap` | 1011 |
| 3 | `r6g_vertical_parallel_pkgfn3_generous_s11_no6c-uncap` | 1083 |
| 3 | `r6g_vertical_parallel_pkgfn3_generous_s4_no6c-uncap` | 933 |
| 4 | `r6g_vertical_parallel_bofn3_generous_s12_no6c-uncap` | 903 |
| 4 | `r6g_vertical_parallel_bofn3_generous_s5_no6c-uncap` | 1026 |
| 4 | `r6g_vertical_parallel_pkgfn3_generous_s12_no6c-uncap` | 899 |
| 4 | `r6g_vertical_parallel_pkgfn3_generous_s5_no6c-uncap` | 1240 |
| 5 | `r6g_vertical_parallel_bofn3_generous_s13_no6c-uncap` | 1048 |
| 5 | `r6g_vertical_parallel_bofn3_generous_s6_no6c-uncap` | 1149 |
| 5 | `r6g_vertical_parallel_pkgfn3_generous_s13_no6c-uncap` | 1053 |
| 5 | `r6g_vertical_parallel_pkgfn3_generous_s6_no6c-uncap` | 1269 |
| 6 | `r6g_vertical_parallel_bofn3_generous_s14_no6c-uncap` | 1001 |
| 6 | `r6g_vertical_parallel_bofn3_generous_s7_no6c-uncap` | 1012 |
| 6 | `r6g_vertical_parallel_pkgfn3_generous_s14_no6c-uncap` | 1123 |
| 6 | `r6g_vertical_parallel_pkgfn3_generous_s7_no6c-uncap` | 1074 |
| 7 | `r6g_vertical_parallel_bofn3_generous_s15_no6c-uncap` | 1004 |
| 7 | `r6g_vertical_parallel_bofn3_generous_s8_no6c-uncap` | 1055 |
| 7 | `r6g_vertical_parallel_pkgfn3_generous_s15_no6c-uncap` | 1037 |
| 7 | `r6g_vertical_parallel_pkgfn3_generous_s8_no6c-uncap` | 1043 |
| 8 | `r6g_vertical_parallel_bofn3_generous_s1_no6c-uncap` | 904 |
| 8 | `r6g_vertical_parallel_bofn3_generous_s9_no6c-uncap` | 1041 |
| 8 | `r6g_vertical_parallel_pkgfn3_generous_s1_no6c-uncap` | 1081 |
| 8 | `r6g_vertical_parallel_pkgfn3_generous_s9_no6c-uncap` | 978 |

## Files

