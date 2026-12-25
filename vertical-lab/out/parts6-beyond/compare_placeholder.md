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
| N1-debris-filter | 19,000 x $4,561 | $7,222k | 19,030 x $7,820 | $1,050k | 0.15 |

The twin's value of a speed-up is months earlier times the value of a month, so every value figure in the tables scales by the ratio above; the campaigns don't read values. Most of the ratio is a change of definition: the placeholder valued a month at a month of sales (PR 580's fallback, volume x price / 12), and thread 1 values it at its benefit a year over twelve. The volumes and prices themselves moved less, except E1's (thread 1 counts every premix burner assembly, not one turbine model's), E2's (first-stage vane segments, not engine sets) and N2's price.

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

## Campaigns: 144 pairs (seeds 0-5, four arms, six parts)

A pair is the same part, arm and seed on both matrices. The discovery gates can differ only after the first first-article verdict: the matrix sets the first article's rows, the qualification lots share the atomizer with discovery, and every verdict draws from the measurement stream that later coupons use.

| Gate | pairs where it changed | median change where both reached (days; real - placeholder) | reached: placeholder / real |
|---|---|---|---|
| D1 | 0/144 | +0 | 144 / 144 |
| D2 | 0/144 | +0 | 133 / 133 |
| D3 | 129/144 | -5 | 128 / 129 |
| G1 | 128/144 | +1 | 127 / 128 |
| G2 | 128/144 | +87 | 127 / 126 |
| G3 | 108/144 | +97 | 105 / 98 |
| G4 | 105/144 | +152 | 103 / 95 |
| G5 | 101/144 | +211 | 100 / 62 |

### By part and arm: median seed over the paired seeds, placeholder → real

| Part | Arm | D1 | D2 | D3 | G1 | G2 | G3 | G4 | G5 |
|---|---|---|---|---|---|---|---|---|---|
| E1-h2-burner | pkgfn | 134 | 541 | 621 → 678 | 636 → 699 | 666 → 813 | 716 → 913 | 845 → 1,101 | 913 → nr |
| E1-h2-burner | bofn | 221 | 607 | 816 → 832 | 832 → 856 | 868 → 989 | 927 → 1,257 | 1,063 → 1,465 | 1,134 → nr |
| E1-h2-burner | gp | 192 | 1,081 | 1,316 → 1,153 | 1,333 → 1,176 | 1,372 → 1,317 | 1,533 → nr | nr | nr |
| E1-h2-burner | conventional | 211 | 1,171 | 1,470 → 1,228 | 1,545 → 1,312 | 1,545 → 1,465 | nr | nr | nr |
| I1-interbody-cage | pkgfn | 117 | 428 | 703 → 498 | 725 → 525 | 784 → 708 | 846 → 1,058 | 938 → 1,241 | 1,159 → 1,433 |
| I1-interbody-cage | bofn | 150 | 348 | 543 → 447 | 569 → 475 | 625 → 650 | 684 → 735 | 772 → 890 | 983 → 1,059 |
| I1-interbody-cage | gp | 113 | 1,002 | 1,070 → 1,138 | 1,085 → 1,165 | 1,121 → 1,331 | 1,159 → 1,525 | 1,222 → 1,737 | 1,404 → nr |
| I1-interbody-cage | conventional | 175 | nr | nr | nr | nr | nr | nr | nr |
| E2-cooled-vane | pkgfn | 258 | 416 | 677 → 615 | 703 → 648 | 725 → 846 | nr | nr | nr |
| E2-cooled-vane | bofn | 337 | 571 | 785 → 887 | 810 → 917 | 836 → 1,122 | nr | nr | nr |
| E2-cooled-vane | gp | 230 | 643 | 1,043 → 1,047 | 1,069 → 1,071 | 1,090 → 1,220 | nr | nr | nr |
| E2-cooled-vane | conventional | 268 | 1,032 | nr | nr | nr | nr | nr | nr |
| N2-irradiation-capsule | pkgfn | 126 | 168 | 283 → 281 | 298 → 302 | 324 → 385 | 339 → 385 | 355 → 457 | 478 → 781 |
| N2-irradiation-capsule | bofn | 159 | 236 | 282 → 278 | 298 → 301 | 333 → 399 | 353 → 399 | 372 → 468 | 496 → 804 |
| N2-irradiation-capsule | gp | 117 | 266 | 307 → 304 | 322 → 326 | 350 → 405 | 366 → 405 | 380 → 487 | 521 → 838 |
| N2-irradiation-capsule | conventional | 193 | 220 | 271 → 269 | 377 → 381 | 377 → 480 | 392 → 480 | 397 → 558 | 530 → 898 |
| I3-patient-specific | pkgfn | 92 | 143 | 346 → 443 | 364 → 469 | 445 → 653 | 463 → 696 | 552 → 792 | 742 → 995 |
| I3-patient-specific | bofn | 128 | 221 | 404 → 314 | 426 → 334 | 499 → 512 | 520 → 556 | 629 → 666 | 824 → 890 |
| I3-patient-specific | gp | 83 | 245 | 483 → 454 | 498 → 476 | 554 → 652 | 570 → 690 | 652 → 772 | 841 → 949 |
| I3-patient-specific | conventional | 175 | 218 | 711 → 509 | 859 → 624 | 859 → 790 | 876 → 829 | 925 → 915 | 1,107 → 1,110 |
| N1-debris-filter | pkgfn | 134 | 278 | 389 → 376 | 408 → 403 | 484 → 612 | 585 → 1,335 | 585 → 1,335 | 826 → nr |
| N1-debris-filter | bofn | 212 | 304 | 380 → 352 | 403 → 378 | 476 → 587 | 571 → 1,349 | 571 → 1,511 | 832 → nr |
| N1-debris-filter | gp | 203 | 455 | 681 → 518 | 700 → 544 | 766 → 690 | 848 → 1,455 | 848 → 1,455 | 1,050 → nr |
| N1-debris-filter | conventional | 211 | 457 | 599 → 514 | 677 → 589 | 688 → 754 | 761 → 1,592 | 761 → 1,592 | 948 → nr |

"nr": the median seed is past the horizon. With 6 seeds a cell, these medians are rough; the grid's 12 seeds are in [`tables.md`](tables.md).
