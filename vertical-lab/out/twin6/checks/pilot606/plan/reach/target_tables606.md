† uncapped: the pilot's random searches drew from a region without aluminum's mineral-burden cap, which every other arm's region has (fault 2, found by stage 0 and fixed on 2026-12-31; stage 0's and stage 2's random searches have the cap). Not rerun, so not like for like with the other arms.

### The targets, per seed (aluminum; from oracle606.json only)

| Seed | Oracle | T85 | **T90** | T95 | T1, best reference (share of the oracle) | T2 (share) | T90 above T1? |
|---|---|---|---|---|---|---|---|
| 0 | 0.8977 | 0.7630 | **0.8079** | 0.8528 | 0.7779 (0.867) | 0.8378 (0.933) | yes |
| 1 | 0.8896 | 0.7562 | **0.8006** | 0.8451 | 0.7425 (0.835) | 0.8160 (0.917) | yes |
| 2 | 0.8830 | 0.7505 | **0.7947** | 0.8388 | 0.7621 (0.863) | 0.8225 (0.931) | yes |
| 3 | 0.8998 | 0.7648 | **0.8098** | 0.8548 | 0.8420 (0.936) | 0.8709 (0.968) | **no** |
| 4 | 0.8775 | 0.7459 | **0.7897** | 0.8336 | 0.7819 (0.891) | 0.8297 (0.946) | yes |
| 5 | 0.9142 | 0.7771 | **0.8228** | 0.8685 | 0.7505 (0.821) | 0.8323 (0.910) | yes |
| 6 | 0.8933 | 0.7593 | **0.8040** | 0.8486 | 0.8209 (0.919) | 0.8571 (0.959) | **no** |
| 7 | 0.8895 | 0.7561 | **0.8005** | 0.8450 | 0.7613 (0.856) | 0.8254 (0.928) | yes |

### Days and dollars to T90, by lab and arm (aluminum, day 365; dollar caps: automated $1.4M, conventional $0.3M)

| Lab | Arm | Runs | Reached by day 365 | Restricted mean days [90 % CI] | Median days [90 % CI] | Restricted mean dollars, $k [90 % CI] | Median dollars, $k [90 % CI] | B, mean (companion) |
|---|---|---|---|---|---|---|---|---|
| automated | `gpbo7` | 8 | 8/8 | 259 [233, 285] | 240 [217, 291] | 648 [585, 712] | 619 [574, 706] | 0.852 |
| automated | `gpbo7_cal` | 8 | 8/8 | 257 [225, 290] | 239 [227, 279] | 661 [563, 759] | 611 [515, 791] | 0.853 |
| automated | `gpbo7_score` | 8 | 1/8 (censoring dominates) | 360 [350, 370] | never [never, never] | 1316 [1157, 1475] | never [never, never] | 0.781 |
| automated | `gpbo7_ei` | 8 | 7/8 | 291 [250, 331] | 290 [220, 341] | 806 [625, 988] | 706 [605, 932] | 0.834 |
| automated | `bofn7` | 8 | 8/8 | 256 [216, 295] | 237 [228, 307] | 684 [610, 758] | 654 [626, 765] | 0.853 |
| automated | `random_filtered` † | 8 | 4/8 | 310 [270, 351] | 280 [240, never] | 1068 [815, 1322] | 945 [590, never] | 0.793 |
| automated | `random_uniform` † | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 1400 [1400, 1400] | never [never, never] | 0.616 |
| conventional | `gpbo7` | 8 | 3/8 | 327 [280, 374] | never [296, never] | 250 [202, 298] | never [175, never] | 0.789 |
| conventional | `gpbo7_cal` | 8 | 1/8 (censoring dominates) | 336 [282, 391] | never [never, never] | 277 [233, 321] | never [never, never] | 0.754 |
| conventional | `gpbo7_score` | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 300 [300, 300] | never [never, never] | 0.534 |
| conventional | `gpbo7_ei` | 8 | 1/8 (censoring dominates) | 362 [356, 368] | never [never, never] | 291 [275, 308] | never [never, never] | 0.718 |
| conventional | `bofn7` | 8 | 1/8 (censoring dominates) | 338 [287, 389] | never [never, never] | 280 [241, 318] | never [never, never] | 0.746 |
| conventional | `saasbo7` | 8 | 3/8 | 340 [299, 380] | never [343, never] | 260 [220, 300] | never [207, never] | 0.794 |
| conventional | `random_filtered` † | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 300 [300, 300] | never [never, never] | 0.658 |
| conventional | `random_uniform` † | 8 | 0/8 (censoring dominates) | 365 [365, 365] | never [never, never] | 300 [300, 300] | never [never, never] | 0.166 |

Median: the day (or dollars) by which half the runs had reached T90, where the curve crosses 50 %. Its interval is distribution-free, from order statistics (8 runs: the 2nd and 7th, 93 % coverage; 7 runs: the 1st and 7th, 98 %). "never": not reached by day 365. Restricted means: 90 % t-intervals, which can pass the horizon or the cap.

### Paired sd and the smallest difference detectable at 80 % power (aluminum, T90, day 365)

Unadjusted: two-sided 5 %. Main: Bonferroni over the 7 main comparisons at a 10 % family-wise level (1.43 % each). Proposed: over the 13 primary tests (days for all seven comparisons, dollars for the six within a lab; 0.77 % each). Holm is never less powerful.

| Measure | Scope | Paired sd | Pairs (with no difference at all) | 8 seeds | 16: unadj. / 7 / 13 | 24: unadj. / 7 / 13 | 32: unadj. / 7 / 13 |
|---|---|---|---|---|---|---|---|
| days to T90 | automated | 53 d | 15 (0) | 62 d | 40 d / 49 d / 53 d | 32 d / 38 d / 41 d | 27 d / 33 d / 35 d |
| days to T90 | conventional | 54 d | 21 (1) | 63 d | 41 d / 50 d / 54 d | 32 d / 39 d / 42 d | 28 d / 33 d / 36 d |
| days to T90 | lab against lab | 70 d | 1 (gpbo7) | 80 d | 52 d / 64 d / 69 d | 42 d / 50 d / 54 d | 36 d / 43 d / 46 d |
| dollars to T90 | automated | $304k | 15 (0) | $352k | $228k / $279k / $303k | $182k / $219k / $236k | $156k / $186k / $200k |
| dollars to T90 | conventional | $52k | 21 (1) | $60k | $39k / $48k / $52k | $31k / $37k / $40k | $27k / $32k / $34k |
| dollars to T90 | lab against lab | $597k | 1 (gpbo7) | $690k | $448k / $547k / $595k | $357k / $430k / $464k | $305k / $365k / $393k |
| reached T90 (0/1) | automated | 42 pp | 15 (3) | 49 pp | 31 pp / 38 pp / 42 pp | 25 pp / 30 pp / 33 pp | 21 pp / 26 pp / 28 pp |
| reached T90 (0/1) | conventional | 42 pp | 21 (4) | 48 pp | 31 pp / 38 pp / 42 pp | 25 pp / 30 pp / 33 pp | 21 pp / 26 pp / 28 pp |
| reached T90 (0/1) | lab against lab | 52 pp | 1 (gpbo7) | 60 pp | 39 pp / 47 pp / 52 pp | 31 pp / 37 pp / 40 pp | 26 pp / 32 pp / 34 pp |
| B (companion) | automated | 0.029 | 15 (0) | 0.033 | 0.022 / 0.026 / 0.029 | 0.017 / 0.021 / 0.022 | 0.015 / 0.018 / 0.019 |
| B (companion) | conventional | 0.155 | 21 (0) | 0.179 | 0.116 / 0.142 / 0.154 | 0.092 / 0.111 / 0.120 | 0.079 / 0.095 / 0.102 |
| B (companion) | lab against lab | 0.063 | 1 (gpbo7) | 0.073 | 0.047 / 0.058 / 0.063 | 0.038 / 0.045 / 0.049 | 0.032 / 0.039 / 0.041 |

Dollars in the lab-against-lab row use the common cap ($1.4M) and are exploratory in the proposal.

### The pilot's paired differences (a minus b, 8 seeds unless stated, 90 % t-interval; aluminum, T90)

Seeds: how many paired seeds a two-sided t-test needs for 80 % power against the pilot's own mean difference with that pair's own sd (in brackets after each interval), unadjusted / over 7 / over 13. For scale only: 8 seeds make both the mean and the sd rough. Equivalence: the margin a paired TOST at 90 % would establish with 80 % power at 32 seeds if the true difference were 0, with that pair's sd.

| Comparison | Lab | a minus b | Days [90 % CI] (sd) | Seeds | Equivalence at 32 seeds | Dollars, $k [90 % CI] (sd) | Seeds | Reached (pp) | B [90 % CI] (sd) | Seeds (B) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | automated | `bofn7` minus `gpbo7` | -3 [-27, +20] (35) | 801 / 1106 / 1255 | ±19 d | +36 [-57, +128] (138) | 120 / 166 / 189 | +0 [+0, +0] | +0.001 [-0.006, +0.008] (0.011) | 1456 / >2000 / >2000 |
| 2 | conventional | `bofn7` minus `gpbo7` | +11 [-7, +29] (27) | 48 / 66 / 75 | ±14 d | +30 [-6, +65] (53) | 27 / 38 / 43 | -25 [-56, +6] | -0.043 [-0.080, -0.005] (0.056) | 16 / 23 / 26 |
| 5 | automated | `gpbo7` minus `random_filtered` | -51 [-85, -18] (50) | 10 / 14 / 16 | ±27 d | -420 [-675, -165] (381) | 9 / 13 / 14 | +50 [+14, +86] | +0.059 [+0.037, +0.081] (0.033) | 5 / 7 / 8 |
| 6 | conventional | `gpbo7` minus `random_filtered` | -38 [-85, +9] (70) | 29 / 40 / 46 | ±37 d | -50 [-98, -2] (72) | 18 / 26 / 29 | +38 [+3, +72] | +0.131 [+0.042, +0.219] (0.133) | 11 / 15 / 17 |
| expl. | automated | `gpbo7_cal` minus `gpbo7` | -2 [-19, +15] (25) | 1313 / 1812 / >2000 | ±13 d | +13 [-65, +90] (116) | 669 / 923 / 1048 | +0 [+0, +0] | +0.001 [-0.014, +0.016] (0.022) | >2000 / >2000 / >2000 |
| expl. | automated | `bofn7` minus `gpbo7_cal` | -2 [-31, +28] (44) | >2000 / >2000 / >2000 | ±23 d | +23 [-81, +128] (156) | 361 / 498 / 566 | +0 [+0, +0] | +0.000 [-0.013, +0.013] (0.020) | – / – / – |
| expl. | conventional | `gpbo7_cal` minus `gpbo7` | +9 [-11, +29] (30) | 83 / 115 / 131 | ±16 d | +27 [-10, +64] (55) | 35 / 48 / 55 | -25 [-56, +6] | -0.035 [-0.073, +0.003] (0.057) | 23 / 32 / 36 |
| expl. | conventional | `saasbo7` minus `gpbo7` | +13 [-7, +32] (29) | 44 / 60 / 68 | ±15 d | +10 [-40, +61] (75) | 432 / 596 / 677 | +0 [-51, +51] | +0.006 [-0.014, +0.025] (0.029) | 216 / 298 / 339 |
| 7 (stand-in) | both | `automated gpbo7` minus `conventional gpbo7` | -68 [-114, -21] (70) | 11 / 15 / 17 | ±37 d | -289 [-689, +111] (597) | 36 / 50 / 57 | +62 [+28, +97] | +0.063 [+0.021, +0.105] (0.063) | 10 / 14 / 16 |

### The other targets (exploratory): share reaching, and the difference detectable at 16 / 32 seeds after the correction over the 13 primary tests

| Target | Lab | Runs reaching by day 365 (all arms) | Arms reaching in at most 2 runs | Days: paired sd | 16 / 32 seeds | Dollars: paired sd | 16 / 32 seeds |
|---|---|---|---|---|---|---|---|
| T90 (main) | automated | 36/56 | `gpbo7_score`, `random_uniform` † | 53 d | 53 / 35 d | $304k | $303k / $200k |
| T90 (main) | conventional | 9/64 | `gpbo7_cal`, `gpbo7_score`, `gpbo7_ei`, `bofn7`, `random_filtered` †, `random_uniform` † | 54 d | 54 / 36 d | $52k | $52k / $34k |
| T85 | automated | 44/56 | `random_uniform` † | 43 d | 43 / 28 d | $271k | $270k / $179k |
| T85 | conventional | 25/64 | `gpbo7_score`, `gpbo7_ei`, `random_filtered` †, `random_uniform` † | 79 d | 78 / 52 d | $73k | $73k / $48k |
| T95 | automated | 19/56 | `gpbo7_score`, `random_filtered` †, `random_uniform` † | 47 d | 47 / 31 d | $278k | $277k / $183k |
| T95 | conventional | 1/64 | `gpbo7`, `gpbo7_cal`, `gpbo7_score`, `gpbo7_ei`, `bofn7`, `saasbo7`, `random_filtered` †, `random_uniform` † | 37 d | 36 / 24 d | $32k | $32k / $21k |
| T1 | automated | 40/56 | `random_uniform` † | 63 d | 62 / 41 d | $301k | $300k / $198k |
| T1 | conventional | 23/64 | `gpbo7_score`, `random_filtered` †, `random_uniform` † | 73 d | 73 / 48 d | $69k | $69k / $46k |
| T2 | automated | 23/56 | `gpbo7_score`, `random_filtered` †, `random_uniform` † | 51 d | 51 / 34 d | $300k | $299k / $197k |
| T2 | conventional | 4/64 | `gpbo7`, `gpbo7_cal`, `gpbo7_score`, `gpbo7_ei`, `bofn7`, `saasbo7`, `random_filtered` †, `random_uniform` † | 37 d | 36 / 24 d | $40k | $40k / $26k |

### Had the lab's own readings been used (aluminum, T90; the trace's observed utility of each test)

| Lab | Runs | Same day | Readings earlier (median, max days early) | Readings later | Readings only (truth never) | Truth only (readings never) | Neither |
|---|---|---|---|---|---|---|---|
| automated | 56 | 0 | 30 (20, 143) | 5 | 8 | 1 | 12 |
| conventional | 64 | 0 | 7 (35, 70) | 2 | 14 | 0 | 41 |

### Copper (exploratory): runs reaching each target by day 365

| Lab | Arm | T85 | T90 | T95 | T1 | T2 |
|---|---|---|---|---|---|---|
| automated | `gpbo7` | 3/8 | 2/8 | 1/8 | 4/8 | 2/8 |
| automated | `gpbo7_cal` | 4/8 | 2/8 | 1/8 | 5/8 | 2/8 |
| automated | `gpbo7_score` | 1/8 | 1/8 | 0/8 | 4/8 | 1/8 |
| automated | `gpbo7_ei` | 3/8 | 1/8 | 0/8 | 4/8 | 1/8 |
| automated | `bofn7` | 2/8 | 1/8 | 0/8 | 5/8 | 1/8 |
| automated | `random_filtered` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| automated | `random_uniform` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7_cal` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7_score` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `gpbo7_ei` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `bofn7` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `saasbo7` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `random_filtered` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
| conventional | `random_uniform` † | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |
