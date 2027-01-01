# The pilot on days and dollars to T90: BOFN against standard BO (looked at after the fact; simulated)

Written by `pilot_bofn_t90_s0.py` from the pilot's saved rows (`../../results/runs/`, 120 runs), 2026-12-31. **Looked at after the fact:** the pilot was planned and read on B; this comparison was chosen after its results were seen, so it is a description, not a test. The pilot ran the planners' **old noise handling** (before noisefix606) and the random arms without the mineral-burden cap. Aluminum, T90 (90 % of the seed's oracle), day 365; misses count at day 365 and at the lab's cap (automated $1,400k, conventional $300k). Paired by seed, a minus b, 90 % t-intervals; "faster / slower / tied" counts seeds. Everything is simulated.

| Lab | a minus b | Pairs | Days to T90 [90 %] | a faster / slower / tied | Dollars to T90, $k [90 %] | Reached: a / b | B [90 %] |
|---|---|---|---|---|---|---|---|
| automated | `bofn7` minus `gpbo7` | 8 | -3 [-27, +20] | 6 / 2 / 0 | +36 [-57, +128] | 8 / 8 of 8 | +0.001 [-0.006, +0.008] |
| automated | `bofn7` minus `gpbo7_cal` | 8 | -2 [-31, +28] | 5 / 3 / 0 | +23 [-81, +128] | 8 / 8 of 8 | +0.000 [-0.013, +0.013] |
| automated | `gpbo7_cal` minus `gpbo7` | 8 | -2 [-19, +15] | 5 / 3 / 0 | +13 [-65, +90] | 8 / 8 of 8 | +0.001 [-0.014, +0.016] |
| conventional | `bofn7` minus `gpbo7` | 8 | +11 [-7, +29] | 1 / 2 / 5 | +30 [-6, +65] | 1 / 3 of 8 | -0.043 [-0.080, -0.005] |
| conventional | `bofn7` minus `gpbo7_cal` | 8 | +2 [-2, +6] | 0 / 1 / 7 | +3 [-3, +8] | 1 / 1 of 8 | -0.008 [-0.038, +0.023] |
| conventional | `gpbo7_cal` minus `gpbo7` | 8 | +9 [-11, +29] | 1 / 2 / 5 | +27 [-10, +64] | 1 / 3 of 8 | -0.035 [-0.073, +0.003] |

**Reading.** Automated lab: all three planners reach T90 in all 8 runs, and BOFN against standard BO is -3 days [-27, +20] and +$36k [-57, +128]: BOFN was faster on 6 seeds and slower on 2, by amounts that cancel, and the intervals include zero both ways. Conventional lab: BOFN reached T90 in 1 run of 8 against standard BO's 3; +11 days [-7, +29] and +$30k [-6, +65], intervals that include zero, with 5 of the 8 pairs tied because both missed (both count at day 365 and the cap), and a lower B, -0.043 [-0.080, -0.005]. So the new measure shows no BOFN advantage either, in either lab. With 8 seeds, chosen after the fact and under the old noise handling, this is a description, not a test; stage 2's seeds are sized for it (plan606.md section 7).

