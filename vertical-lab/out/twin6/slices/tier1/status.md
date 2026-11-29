# Round 6 plan `tier1`: status after workflow run 46178223108

70 of 192 runs have rows (64 new in this wave); 30 are waiting on a checkpoint and 92 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `46178223108`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 2 | `r6_vertical_parallel_pkgfn3_lean_s1` | 655 |
| 2 | `r6_vertical_parallel_bofn3_lean_s1` | 568 |
| 2 | `r6_vertical_parallel_bofn3_reorder_s1` | 651 |
| 2 | `r6_conventional_external_pkgfn3_lean_s1` | 33 |
| 3 | `r6_vertical_parallel_pkgfn3_lean_s10` | 632 |
| 3 | `r6_vertical_parallel_bofn3_lean_s10` | 627 |
| 3 | `r6_conventional_external_fast_lean_s10` | 427 |
| 3 | `r6_conventional_external_fast_reorder_s10` | 135 |
| 4 | `r6_vertical_parallel_bofn3_lean_s11` | 594 |
| 4 | `r6_conventional_external_fast_lean_s11` | 618 |
| 4 | `r6_conventional_external_fast_reorder_s11` | 468 |
| 5 | `r6_vertical_parallel_pkgfn3_lean_s12` | 723 |
| 5 | `r6_vertical_parallel_bofn3_lean_s12` | 625 |
| 5 | `r6_vertical_parallel_fast_reorder_s12` | 605 |
| 5 | `r6_conventional_external_fast_lean_s12` | 292 |
| 6 | `r6_vertical_parallel_bofn3_lean_s13` | 634 |
| 7 | `r6_vertical_parallel_bofn3_lean_s14` | 603 |
| 7 | `r6_vertical_parallel_bofn3_reorder_s14` | 652 |
| 7 | `r6_vertical_parallel_fast_reorder_s14` | 179 |
| 7 | `r6_conventional_external_fast_lean_s14` | 165 |
| 8 | `r6_vertical_parallel_pkgfn3_reorder_s15` | 720 |
| 8 | `r6_vertical_parallel_bofn3_lean_s15` | 542 |
| 8 | `r6_vertical_parallel_bofn3_reorder_s15` | 651 |
| 8 | `r6_conventional_external_pkgfn3_lean_s15` | 404 |
| 10 | `r6_vertical_parallel_bofn3_lean_s3` | 617 |
| 14 | `r6_vertical_parallel_pkgfn3_lean_s7` | 669 |
| 14 | `r6_vertical_parallel_pkgfn3_reorder_s7` | 645 |
| 14 | `r6_vertical_parallel_bofn3_lean_s7` | 608 |
| 14 | `r6_vertical_parallel_bofn3_reorder_s7` | 644 |
| 15 | `r6_vertical_parallel_bofn3_lean_s8` | 709 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 1 | `r6_vertical_parallel_pkgfn3_lean_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_vertical_parallel_pkgfn3_reorder_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_vertical_parallel_bofn3_lean_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_vertical_parallel_bofn3_reorder_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_conventional_external_pkgfn3_lean_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_conventional_external_pkgfn3_reorder_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_conventional_external_bofn3_lean_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_conventional_external_bofn3_reorder_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_vertical_parallel_fast_lean_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_vertical_parallel_fast_reorder_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_conventional_external_fast_lean_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 1 | `r6_conventional_external_fast_reorder_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 2 | `r6_conventional_external_pkgfn3_reorder_s1` | not started |
| 2 | `r6_conventional_external_bofn3_lean_s1` | not started |
| 2 | `r6_conventional_external_bofn3_reorder_s1` | not started |
| 2 | `r6_vertical_parallel_fast_lean_s1` | not started |
| 2 | `r6_vertical_parallel_fast_reorder_s1` | not started |
| 2 | `r6_conventional_external_fast_lean_s1` | not started |
| 2 | `r6_conventional_external_fast_reorder_s1` | not started |
| 5 | `r6_conventional_external_fast_reorder_s12` | not started |
| 7 | `r6_conventional_external_fast_reorder_s14` | not started |
| 8 | `r6_conventional_external_pkgfn3_reorder_s15` | not started |
| 8 | `r6_conventional_external_bofn3_lean_s15` | not started |
| 8 | `r6_conventional_external_bofn3_reorder_s15` | not started |
| 8 | `r6_vertical_parallel_fast_lean_s15` | not started |
| 8 | `r6_vertical_parallel_fast_reorder_s15` | not started |
| 8 | `r6_conventional_external_fast_lean_s15` | not started |
| 8 | `r6_conventional_external_fast_reorder_s15` | not started |
| 9 | `r6_vertical_parallel_pkgfn3_lean_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_vertical_parallel_bofn3_lean_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_vertical_parallel_bofn3_reorder_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_conventional_external_bofn3_lean_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_conventional_external_bofn3_reorder_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_vertical_parallel_fast_lean_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_vertical_parallel_fast_reorder_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_conventional_external_fast_lean_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 9 | `r6_conventional_external_fast_reorder_s2` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_vertical_parallel_pkgfn3_lean_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_vertical_parallel_pkgfn3_reorder_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_vertical_parallel_bofn3_lean_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_vertical_parallel_bofn3_reorder_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_conventional_external_pkgfn3_lean_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_conventional_external_pkgfn3_reorder_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_conventional_external_bofn3_lean_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_conventional_external_bofn3_reorder_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_vertical_parallel_fast_lean_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_vertical_parallel_fast_reorder_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_conventional_external_fast_lean_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 11 | `r6_conventional_external_fast_reorder_s4` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_pkgfn3_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_pkgfn3_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_bofn3_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_bofn3_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_pkgfn3_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_pkgfn3_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_bofn3_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_bofn3_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_fast_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_fast_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_fast_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_fast_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_vertical_parallel_pkgfn3_lean_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_vertical_parallel_pkgfn3_reorder_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_vertical_parallel_bofn3_lean_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_vertical_parallel_bofn3_reorder_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_conventional_external_pkgfn3_lean_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_conventional_external_pkgfn3_reorder_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_conventional_external_bofn3_lean_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_conventional_external_bofn3_reorder_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_vertical_parallel_fast_lean_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_vertical_parallel_fast_reorder_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_conventional_external_fast_lean_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 13 | `r6_conventional_external_fast_reorder_s6` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_pkgfn3_lean_s7` | not started |
| 14 | `r6_conventional_external_pkgfn3_reorder_s7` | not started |
| 14 | `r6_conventional_external_bofn3_lean_s7` | not started |
| 14 | `r6_conventional_external_bofn3_reorder_s7` | not started |
| 14 | `r6_vertical_parallel_fast_lean_s7` | not started |
| 14 | `r6_vertical_parallel_fast_reorder_s7` | not started |
| 14 | `r6_conventional_external_fast_lean_s7` | not started |
| 14 | `r6_conventional_external_fast_reorder_s7` | not started |
| 16 | `r6_vertical_parallel_pkgfn3_lean_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_vertical_parallel_bofn3_lean_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_vertical_parallel_bofn3_reorder_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_conventional_external_pkgfn3_lean_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_conventional_external_pkgfn3_reorder_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_conventional_external_bofn3_lean_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_conventional_external_bofn3_reorder_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_vertical_parallel_fast_lean_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_vertical_parallel_fast_reorder_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_conventional_external_fast_lean_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 16 | `r6_conventional_external_fast_reorder_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |

## Files

* rows-tier1-10: arms.slice-tier1-10.jsonl: 11 new rows (11 in the file)
* rows-tier1-15: arms.slice-tier1-15.jsonl: 9 new rows (11 in the file)
* rows-tier1-2: arms.slice-tier1-2.jsonl: 1 new rows (1 in the file)
* rows-tier1-3: arms.slice-tier1-3.jsonl: 8 new rows (8 in the file)
* rows-tier1-4: arms.slice-tier1-4.jsonl: 9 new rows (9 in the file)
* rows-tier1-5: arms.slice-tier1-5.jsonl: 7 new rows (7 in the file)
* rows-tier1-6: arms.slice-tier1-6.jsonl: 11 new rows (11 in the file)
* rows-tier1-7: arms.slice-tier1-7.jsonl: 7 new rows (7 in the file)
* rows-tier1-8: arms.slice-tier1-8.jsonl: 1 new rows (1 in the file)
