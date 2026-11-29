# Round 6 plan `tier1`: status after workflow run 46205450954

154 of 192 runs have rows (40 new in this wave); 6 are waiting on a checkpoint and 32 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `46205450954`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 4 | `r6_vertical_parallel_bofn3_lean_s11` | 714 |
| 8 | `r6_vertical_parallel_bofn3_lean_s15` | 691 |
| 14 | `r6_vertical_parallel_pkgfn3_lean_s7` | 722 |
| 14 | `r6_vertical_parallel_pkgfn3_reorder_s7` | 701 |
| 14 | `r6_vertical_parallel_bofn3_lean_s7` | 647 |
| 14 | `r6_vertical_parallel_bofn3_reorder_s7` | 675 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 1 | `r6_vertical_parallel_bofn3_lean_s0` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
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
| 12 | `r6_vertical_parallel_bofn3_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_bofn3_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_pkgfn3_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_bofn3_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_bofn3_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_fast_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_vertical_parallel_fast_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_fast_lean_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 12 | `r6_conventional_external_fast_reorder_s5` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 14 | `r6_conventional_external_pkgfn3_lean_s7` | not started |
| 14 | `r6_conventional_external_pkgfn3_reorder_s7` | not started |
| 14 | `r6_conventional_external_bofn3_lean_s7` | not started |
| 14 | `r6_conventional_external_bofn3_reorder_s7` | not started |
| 14 | `r6_vertical_parallel_fast_lean_s7` | not started |
| 14 | `r6_vertical_parallel_fast_reorder_s7` | not started |
| 14 | `r6_conventional_external_fast_lean_s7` | not started |
| 14 | `r6_conventional_external_fast_reorder_s7` | not started |
| 16 | `r6_vertical_parallel_bofn3_lean_s9` | the job left no manifest (it failed, was cancelled, or had nothing to do) |

## Files

* rows-tier1-10: arms.slice-tier1-10.jsonl: 1 new rows (12 in the file)
* rows-tier1-15: arms.slice-tier1-15.jsonl: 1 new rows (12 in the file)
* rows-tier1-2: arms.slice-tier1-2.jsonl: 11 new rows (12 in the file)
* rows-tier1-3: arms.slice-tier1-3.jsonl: 4 new rows (12 in the file)
* rows-tier1-4: arms.slice-tier1-4.jsonl: 2 new rows (11 in the file)
* rows-tier1-5: arms.slice-tier1-5.jsonl: 5 new rows (12 in the file)
* rows-tier1-6: arms.slice-tier1-6.jsonl: 1 new rows (12 in the file)
* rows-tier1-7: arms.slice-tier1-7.jsonl: 5 new rows (12 in the file)
* rows-tier1-8: arms.slice-tier1-8.jsonl: 10 new rows (11 in the file)
