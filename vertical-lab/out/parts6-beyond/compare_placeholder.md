# What the real files changed against the placeholders

Every number here is simulated. Thread 1's and thread 3's cross-field files (DAL PRs 643 and 642) landed at minute 50 of this session, before the grid started, so the grid ran on them from the start. To say what they changed, the same campaigns were also run on the labeled placeholder matrix: same code, same seeds, same arms, paired campaign by campaign.

## Values: the placeholder's month of sales against thread 1's value of a month earlier

| Part | placeholder: units a year x price (PR 630, geometric means) | its month of sales | thread 1: units a year x price | thread 1's value of a month earlier | ratio |
|---|---|---|---|---|---|
| E1-h2-burner | 5,916 x $20,000 | $9,860k | 20,920 x $17,600 | $1,262k | 0.13 |
| I1-interbody-cage | 335,410 x $3,162 | $88,381k | 330,000 x $3,000 | $612k | 0.01 |
| E2-cooled-vane | 418 x $1,732,051 | $60,333k | 33,800 x $51,300 | $2,400k | 0.04 |
| N2-irradiation-capsule | 346 x $1,225 | $35k | 455 x $8,020 | $200k | 5.66 |
| I3-patient-specific | 2,000 x $15,811 | $2,635k | 2,250 x $8,330 | $281k | 0.11 |
| N1-debris-filter | 19,000 x $4,561 | $7,222k | 19,030 x $7,820 | $1,200k | 0.17 |

The twin's value of a speed-up is months earlier times the value of a month, so every value figure in the tables scales by the ratio above; the campaigns don't read values.

## Gates: the placeholder matrix against thread 3's

Per gate, the longest path through its own rows at the low and the high case (days), the number of rows, and the inputs the twin reads from the matrix (powder lots at G1, design-value specimens at G3, the first article's rows).

| Part | matrix | rows | G1 days | G2 days | G3 days | G4 days | G5 days | G1 lots | G3 specimens | first article (days, $) |
|---|---|---|---|---|---|---|---|---|---|---|
| E1-h2-burner | placeholder | 12 | 5-20 | 25-80 | 30-90 | 98-300 | 30-120 | 3 | 20 | 8 d, $3,800 |
| I1-interbody-cage | placeholder | 14 | 5-20 | 40-120 | 30-90 | 80-215 | 120-300 | 3 | 15 | 20 d, $16,800 |
| E2-cooled-vane | placeholder | 11 | 10-30 | 30-90 | 420-900 | 115-345 | 60-180 | 5 | 30 | 25 d, $15,000 |
| N2-irradiation-capsule | placeholder | 9 | 5-20 | 25-75 | 10-30 | 15-65 | 60-180 | 2 | 12 | 15 d, $8,000 |
| I3-patient-specific | placeholder | 9 | 5-20 | 45-135 | 10-30 | 63-190 | 120-300 | 3 | 15 | 33 d, $21,500 |
| N1-debris-filter | placeholder | 10 | 5-20 | 45-135 | 60-120 | 35-110 | 120-365 | 3 | 20 | 35 d, $41,800 |
| E1-h2-burner | thread 3 | 26 | 10-30 | 70-200 | 60-150 | 139-407 | 425-940 | 3 | 60 | 14 d, $8,200 |
| I1-interbody-cage | thread 3 | 30 | 10-30 | 95-255 | 45-120 | 110-320 | 112-270 | 3 | 30 | 17 d, $4,600 |
| E2-cooled-vane | thread 3 | 24 | 10-30 | 90-270 | 150-450 | 62-176 | 455-1,370 | 3 | 20 | 12 d, $1,800 |
| N2-irradiation-capsule | thread 3 | 20 | 10-30 | 45-140 | 20-45 | 31-105 | 135-540 | 2 | 6 | 13 d, $4,000 |
| I3-patient-specific | thread 3 | 18 | 10-30 | 100-270 | 45-120 | 75-220 | 117-285 | 2 | 30 | 13 d, $3,100 |
| N1-debris-filter | thread 3 | 25 | 10-30 | 95-285 | 365-900 | 198-595 | 750-2,185 | 3 | 20 | 25 d, $11,400 |

The placeholder campaigns have not run yet.
