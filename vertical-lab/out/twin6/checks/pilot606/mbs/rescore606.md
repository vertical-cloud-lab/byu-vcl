# The recorded recommendations, scored again by the fixed rule (PR 606)

<!-- uncapped606 -->
> **Marked on 2026-12-31:** the pilot's random searches (`random_filtered`, `random_uniform`) drew their designs from a region without aluminum's mineral-burden cap, which every other arm's region has (stage 0's fault 2, [`faults_s0.md`](../stage0/faults/faults_s0.md)). They were not rerun. Wherever this report's tables show them, they are marked † *uncapped*; stage 0's and stage 2's random searches have the cap. Text written before this note refers to the uncapped versions too.


Every recommendation (posterior mean `rec`, 10th percentile `rec_q`, tested twice `rec_conf`) and confirmation recorded for aluminum in the pilot-preparation runs, against the mineral-burden cap (MBS 0.174, `confirm606.over_cap`). A recommendation under the cap stands exactly as recorded under the fixed rule (see `rescore606.py`). Everything is simulated.

| Run | Status | Dates | Recommendations above the cap (any rule) | Top-five entries above the cap | Confirmations sent | above the cap |
|---|---|---|---|---|---|---|
| `measure/conventional_bofn7_s0/conventional_bofn7_s0` | done 365 | 9 | 0 | 0 | 6 | 0 |
| `measure/conventional_bofn7_s0_d175/conventional_bofn7_s0` | done 175 | 0 | 0 | 0 | 0 | 0 |
| `measure/conventional_gpbo7_ei_s0/conventional_gpbo7_ei_s0` | done 365 | 9 | 0 | 0 | 6 | 0 |
| `measure/conventional_gpbo7_s0/conventional_gpbo7_s0` | done 365 | 9 | 0 | 0 | 6 | 0 |
| `measure/conventional_gpbo7_score_s0/conventional_gpbo7_score_s0` | done 365 | 9 | 0 | 0 | 6 | 0 |
| `measure/conventional_random_filtered_s0/conventional_random_filtered_s0` | done 365 | 9 | 5 | 10 | 6 | 2 |
| `measure/conventional_random_uniform_s0/conventional_random_uniform_s0` | done 365 | 8 | 4 | 18 | 6 | 1 |
| `resume_test/A/conventional_gpbo7_s0` | done 175 | 2 | 0 | 0 | 5 | 0 |
| `resume_test/B/conventional_gpbo7_s0` | done 175 | 2 | 0 | 0 | 5 | 0 |
| `step1/conventional_bofn7_s0` | None None | 7 | 3 | 10 | 0 | 0 |
| `step1/diag/conventional_bofn7_s0` | None None | 1 | 1 | 1 | 0 | 0 |
| `step1/diag2/conventional_bofn7_s0` | None None | 1 | 1 | 1 | 0 | 0 |
| `step1/diag3/conventional_bofn7_s0` | None None | 0 | 0 | 0 | 0 | 0 |
| `step1/diag4/conventional_gpbo7_s0` | None None | 0 | 0 | 0 | 0 | 0 |
| `step1/diag5/conventional_bofn7_s0` | None None | 5 | 0 | 0 | 0 | 0 |
| `step1/mem_cal/conventional_gpbo7_cal_s0` | done 124 | 1 | 0 | 0 | 0 | 0 |
| `step1/mem_cal_2/conventional_gpbo7_cal_s0` | done 124 | 1 | 0 | 0 | 0 | 0 |
| `step1/mmap2/vertical_bofn7_s0` | None None | 4 | 0 | 1 | 0 | 0 |

**Recommendations that change: 14** of 77 dates in 18 runs. Confirmations sent for an alloy above the cap: 3 of 46.
- `measure/conventional_random_filtered_s0/conventional_random_filtered_s0` day 210.0: rec 99 (MBS 0.45224, true 0.0) -> 22; rec_q 99 (MBS 0.45224, true 0.0) -> not in the record
- `measure/conventional_random_filtered_s0/conventional_random_filtered_s0` day 240.0: rec 99 (MBS 0.45224, true 0.0) -> 120; rec_q 99 (MBS 0.45224, true 0.0) -> not in the record
- `measure/conventional_random_filtered_s0/conventional_random_filtered_s0` day 270.0: rec 99 (MBS 0.45224, true 0.0) -> 120; rec_q 99 (MBS 0.45224, true 0.0) -> not in the record
- `measure/conventional_random_filtered_s0/conventional_random_filtered_s0` day 300.0: rec 99 (MBS 0.45224, true 0.0) -> 120; rec_q 99 (MBS 0.45224, true 0.0) -> not in the record
- `measure/conventional_random_filtered_s0/conventional_random_filtered_s0` day 365.0: rec 99 (MBS 0.45224, true 0.0) -> 120; rec_q 99 (MBS 0.45224, true 0.0) -> not in the record
- `measure/conventional_random_uniform_s0/conventional_random_uniform_s0` day 150.0: rec 32 (MBS 1.50229, true 0.0) -> 35; rec_q 32 (MBS 1.50229, true 0.0) -> not in the record
- `measure/conventional_random_uniform_s0/conventional_random_uniform_s0` day 180.0: rec 32 (MBS 1.50229, true 0.0) -> 35; rec_q 32 (MBS 1.50229, true 0.0) -> not in the record
- `measure/conventional_random_uniform_s0/conventional_random_uniform_s0` day 210.0: rec 32 (MBS 1.50229, true 0.0) -> 35; rec_q 32 (MBS 1.50229, true 0.0) -> not in the record
- `measure/conventional_random_uniform_s0/conventional_random_uniform_s0` day 240.0: rec 32 (MBS 1.50229, true 0.0) -> 35; rec_q 32 (MBS 1.50229, true 0.0) -> not in the record
- `step1/conventional_bofn7_s0` day 180.0: rec 85 (MBS 0.8319, true 0.0) -> not in the record
- `step1/conventional_bofn7_s0` day 210.0: rec 85 (MBS 0.8319, true 0.0) -> not in the record
- `step1/conventional_bofn7_s0` day 240.0: rec 85 (MBS 0.8319, true 0.0) -> not in the record
- `step1/diag/conventional_bofn7_s0` day 180.0: rec 85 (MBS 0.8319, true 0.0) -> not in the record
- `step1/diag2/conventional_bofn7_s0` day 180.0: rec 85 (MBS 0.8319, true 0.0) -> not in the record
