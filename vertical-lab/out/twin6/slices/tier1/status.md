# Round 6 plan `tier1`: status after workflow run 46178092443

114 of 192 runs have rows (44 new in this wave); 10 are waiting on a checkpoint and 68 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `46178092443`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 1 | `r6_vertical_parallel_bofn3_lean_s0` | 677 |
| 11 | `r6_vertical_parallel_pkgfn3_lean_s4` | 590 |
| 11 | `r6_vertical_parallel_pkgfn3_reorder_s4` | 700 |
| 11 | `r6_vertical_parallel_bofn3_lean_s4` | 515 |
| 11 | `r6_vertical_parallel_bofn3_reorder_s4` | 654 |
| 12 | `r6_vertical_parallel_pkgfn3_lean_s5` | 694 |
| 12 | `r6_vertical_parallel_bofn3_lean_s5` | 572 |
| 12 | `r6_vertical_parallel_bofn3_reorder_s5` | 656 |
| 12 | `r6_conventional_external_pkgfn3_reorder_s5` | 367 |
| 16 | `r6_vertical_parallel_bofn3_lean_s9` | 607 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 2 | `r6_vertical_parallel_pkgfn3_lean_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_vertical_parallel_bofn3_lean_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_vertical_parallel_bofn3_reorder_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_conventional_external_pkgfn3_lean_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_conventional_external_pkgfn3_reorder_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_conventional_external_bofn3_lean_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_conventional_external_bofn3_reorder_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_vertical_parallel_fast_lean_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_vertical_parallel_fast_reorder_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_conventional_external_fast_lean_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_conventional_external_fast_reorder_s1` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 3 | `r6_vertical_parallel_pkgfn3_lean_s10` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 3 | `r6_vertical_parallel_bofn3_lean_s10` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 3 | `r6_conventional_external_fast_lean_s10` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 3 | `r6_conventional_external_fast_reorder_s10` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 4 | `r6_vertical_parallel_bofn3_lean_s11` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 4 | `r6_conventional_external_fast_lean_s11` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 4 | `r6_conventional_external_fast_reorder_s11` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 5 | `r6_vertical_parallel_pkgfn3_lean_s12` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 5 | `r6_vertical_parallel_bofn3_lean_s12` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 5 | `r6_vertical_parallel_fast_reorder_s12` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 5 | `r6_conventional_external_fast_lean_s12` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 5 | `r6_conventional_external_fast_reorder_s12` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 6 | `r6_vertical_parallel_bofn3_lean_s13` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 7 | `r6_vertical_parallel_bofn3_lean_s14` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 7 | `r6_vertical_parallel_bofn3_reorder_s14` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 7 | `r6_vertical_parallel_fast_reorder_s14` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 7 | `r6_conventional_external_fast_lean_s14` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 7 | `r6_conventional_external_fast_reorder_s14` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_vertical_parallel_pkgfn3_reorder_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_vertical_parallel_bofn3_lean_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_vertical_parallel_bofn3_reorder_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_conventional_external_pkgfn3_lean_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_conventional_external_pkgfn3_reorder_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_conventional_external_bofn3_lean_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_conventional_external_bofn3_reorder_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_vertical_parallel_fast_lean_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_vertical_parallel_fast_reorder_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_conventional_external_fast_lean_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_conventional_external_fast_reorder_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 10 | `r6_vertical_parallel_bofn3_lean_s3` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_conventional_external_pkgfn3_lean_s4` | not started |
| 11 | `r6_conventional_external_pkgfn3_reorder_s4` | not started |
| 11 | `r6_conventional_external_bofn3_lean_s4` | not started |
| 11 | `r6_conventional_external_bofn3_reorder_s4` | not started |
| 11 | `r6_vertical_parallel_fast_lean_s4` | not started |
| 11 | `r6_vertical_parallel_fast_reorder_s4` | not started |
| 11 | `r6_conventional_external_fast_lean_s4` | not started |
| 11 | `r6_conventional_external_fast_reorder_s4` | not started |
| 12 | `r6_conventional_external_bofn3_lean_s5` | not started |
| 12 | `r6_conventional_external_bofn3_reorder_s5` | not started |
| 12 | `r6_vertical_parallel_fast_lean_s5` | not started |
| 12 | `r6_vertical_parallel_fast_reorder_s5` | not started |
| 12 | `r6_conventional_external_fast_lean_s5` | not started |
| 12 | `r6_conventional_external_fast_reorder_s5` | not started |
| 14 | `r6_vertical_parallel_pkgfn3_lean_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_vertical_parallel_pkgfn3_reorder_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_vertical_parallel_bofn3_lean_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_vertical_parallel_bofn3_reorder_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_pkgfn3_lean_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_pkgfn3_reorder_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_bofn3_lean_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_bofn3_reorder_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_vertical_parallel_fast_lean_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_vertical_parallel_fast_reorder_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_fast_lean_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_fast_reorder_s7` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 15 | `r6_vertical_parallel_bofn3_lean_s8` | the job left no manifest (it failed, was cancelled, or had nothing to do) |

## Files

* rows-tier1-1: arms.slice-tier1-1.jsonl: 11 new rows (11 in the file)
* rows-tier1-12: arms.slice-tier1-12.jsonl: 2 new rows (2 in the file)
* rows-tier1-13: arms.slice-tier1-13.jsonl: 12 new rows (12 in the file)
* rows-tier1-16: arms.slice-tier1-16.jsonl: 10 new rows (11 in the file)
* rows-tier1-9: arms.slice-tier1-9.jsonl: 9 new rows (12 in the file)
