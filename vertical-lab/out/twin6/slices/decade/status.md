# Round 6 plan `decade`: status after workflow run 48447868325

25 of 48 runs have rows (25 new in this wave); 14 are waiting on a checkpoint and 9 have neither. Everything is simulated.

**To carry on:** dispatch the workflow again with the same branch and plan and `resume_run_id` = `48447868325`: each job restores its checkpoints from this run's `ckpt-...` artifacts and carries those runs on first.

## Waiting on a checkpoint

| Job | Run | Stopped at day |
|---|---|---|
| 1 | `r6c_conventional_external_pkgfn3_generous_s0_d3652` | 3178 |
| 3 | `r6c_conventional_external_pkgfn3_generous_s11_d3652` | 2829 |
| 3 | `r6c_conventional_external_pkgfn3_generous_s8_d3652` | 3015 |
| 3 | `r6c_conventional_external_bofn3_generous_s8_d3652` | 3182 |
| 3 | `r6c_conventional_external_fast_generous_s11_d3652` | 462 |
| 4 | `r6c_conventional_external_pkgfn3_generous_s9_d3652` | 3222 |
| 4 | `r6c_conventional_external_fast_generous_s1_d3652` | 466 |
| 5 | `r6c_conventional_external_pkgfn3_generous_s2_d3652` | 2648 |
| 5 | `r6c_vertical_parallel_fast_generous_s6_d3652` | 1621 |
| 7 | `r6c_conventional_external_pkgfn3_generous_s4_d3652` | 3457 |
| 7 | `r6c_conventional_external_bofn3_generous_s11_d3652` | 3182 |
| 7 | `r6c_conventional_external_bofn3_generous_s4_d3652` | 3316 |
| 7 | `r6c_vertical_parallel_fast_generous_s8_d3652` | 2116 |
| 8 | `r6c_conventional_external_fast_generous_s5_d3652` | 2650 |

## No row and no checkpoint

| Job | Run | Why |
|---|---|---|
| 3 | `r6c_conventional_external_fast_generous_s8_d3652` | not started |
| 4 | `r6c_conventional_external_pkgfn3_generous_s1_d3652` | no row, no checkpoint |
| 4 | `r6c_conventional_external_bofn3_generous_s9_d3652` | no row, no checkpoint |
| 4 | `r6c_conventional_external_fast_generous_s9_d3652` | not started |
| 5 | `r6c_conventional_external_bofn3_generous_s0_d3652` | no row, no checkpoint |
| 5 | `r6c_conventional_external_bofn3_generous_s2_d3652` | no row, no checkpoint |
| 5 | `r6c_conventional_external_fast_generous_s2_d3652` | not started |
| 7 | `r6c_conventional_external_fast_generous_s4_d3652` | not started |
| 8 | `r6c_conventional_external_pkgfn3_generous_s5_d3652` | no row, no checkpoint |

## Files

* rows-decade-1: decade.slice-decade-1.jsonl: 5 new rows (5 in the file)
* rows-decade-2: decade.slice-decade-2.jsonl: 6 new rows (6 in the file)
* rows-decade-3: decade.slice-decade-3.jsonl: 1 new rows (1 in the file)
* rows-decade-4: decade.slice-decade-4.jsonl: 1 new rows (1 in the file)
* rows-decade-5: decade.slice-decade-5.jsonl: 1 new rows (1 in the file)
* rows-decade-6: decade.slice-decade-6.jsonl: 6 new rows (6 in the file)
* rows-decade-7: decade.slice-decade-7.jsonl: 1 new rows (1 in the file)
* rows-decade-8: decade.slice-decade-8.jsonl: 4 new rows (4 in the file)
