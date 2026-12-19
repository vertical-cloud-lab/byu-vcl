# Round 6 plan `r6g_arms_cap`: status after workflow run 50437355666

0 of 32 runs have rows (0 new in this wave); 32 are waiting on a checkpoint and 0 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `50437355666`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 1 | `r6g_vertical_parallel_bofn3_generous_s0_no6c-uncap` | 834 |
| 1 | `r6g_vertical_parallel_bofn3_generous_s2_no6c-uncap` | 835 |
| 1 | `r6g_vertical_parallel_pkgfn3_generous_s0_no6c-uncap` | 860 |
| 1 | `r6g_vertical_parallel_pkgfn3_generous_s2_no6c-uncap` | 849 |
| 2 | `r6g_vertical_parallel_bofn3_generous_s10_no6c-uncap` | 735 |
| 2 | `r6g_vertical_parallel_bofn3_generous_s3_no6c-uncap` | 756 |
| 2 | `r6g_vertical_parallel_pkgfn3_generous_s10_no6c-uncap` | 739 |
| 2 | `r6g_vertical_parallel_pkgfn3_generous_s3_no6c-uncap` | 837 |
| 3 | `r6g_vertical_parallel_bofn3_generous_s11_no6c-uncap` | 692 |
| 3 | `r6g_vertical_parallel_bofn3_generous_s4_no6c-uncap` | 681 |
| 3 | `r6g_vertical_parallel_pkgfn3_generous_s11_no6c-uncap` | 710 |
| 3 | `r6g_vertical_parallel_pkgfn3_generous_s4_no6c-uncap` | 607 |
| 4 | `r6g_vertical_parallel_bofn3_generous_s12_no6c-uncap` | 691 |
| 4 | `r6g_vertical_parallel_bofn3_generous_s5_no6c-uncap` | 685 |
| 4 | `r6g_vertical_parallel_pkgfn3_generous_s12_no6c-uncap` | 688 |
| 4 | `r6g_vertical_parallel_pkgfn3_generous_s5_no6c-uncap` | 773 |
| 5 | `r6g_vertical_parallel_bofn3_generous_s13_no6c-uncap` | 615 |
| 5 | `r6g_vertical_parallel_bofn3_generous_s6_no6c-uncap` | 792 |
| 5 | `r6g_vertical_parallel_pkgfn3_generous_s13_no6c-uncap` | 678 |
| 5 | `r6g_vertical_parallel_pkgfn3_generous_s6_no6c-uncap` | 765 |
| 6 | `r6g_vertical_parallel_bofn3_generous_s14_no6c-uncap` | 735 |
| 6 | `r6g_vertical_parallel_bofn3_generous_s7_no6c-uncap` | 733 |
| 6 | `r6g_vertical_parallel_pkgfn3_generous_s14_no6c-uncap` | 780 |
| 6 | `r6g_vertical_parallel_pkgfn3_generous_s7_no6c-uncap` | 762 |
| 7 | `r6g_vertical_parallel_bofn3_generous_s15_no6c-uncap` | 685 |
| 7 | `r6g_vertical_parallel_bofn3_generous_s8_no6c-uncap` | 748 |
| 7 | `r6g_vertical_parallel_pkgfn3_generous_s15_no6c-uncap` | 704 |
| 7 | `r6g_vertical_parallel_pkgfn3_generous_s8_no6c-uncap` | 752 |
| 8 | `r6g_vertical_parallel_bofn3_generous_s1_no6c-uncap` | 692 |
| 8 | `r6g_vertical_parallel_bofn3_generous_s9_no6c-uncap` | 738 |
| 8 | `r6g_vertical_parallel_pkgfn3_generous_s1_no6c-uncap` | 703 |
| 8 | `r6g_vertical_parallel_pkgfn3_generous_s9_no6c-uncap` | 778 |

## Files

