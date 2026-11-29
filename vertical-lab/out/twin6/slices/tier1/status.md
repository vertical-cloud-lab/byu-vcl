# Round 6 plan `tier1`: status after workflow run 46231171205

178 of 192 runs have rows (8 new in this wave); 0 are waiting on a checkpoint and 14 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `46231171205`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 4 | `r6_vertical_parallel_bofn3_lean_s11` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
| 8 | `r6_vertical_parallel_bofn3_lean_s15` | the job left no manifest (it failed, was cancelled, or had nothing to do) |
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

## Files

* rows-tier1-11: arms.slice-tier1-11.jsonl: 6 new rows (12 in the file)
* rows-tier1-12: arms.slice-tier1-12.jsonl: 1 new rows (12 in the file)
* rows-tier1-16: arms.slice-tier1-16.jsonl: 1 new rows (12 in the file)
