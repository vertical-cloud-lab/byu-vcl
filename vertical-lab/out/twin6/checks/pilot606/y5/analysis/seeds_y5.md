# PR 606, five years: caps, what the seeds can detect, and BOFN's extra seeds (generated; simulated)

Written by [`seeds_y5.py`](seeds_y5.py) on 2027-01-01, after the pilot and stage 0 were seen and before any five-year run. The rules are in [`analysis_y5.md`](analysis_y5.md); this file holds their numbers. Everything is simulated.

## 1. Caps for misses

cap(H) = year 1's cap + r x (H - 365)/365, rounded up to the next $0.1M. r: the largest annualized direct spend in the last quarter of year 1 among all of the lab's pilot runs, every method pooled ([`history_y5.md`](history_y5.md) section 1). Day 365 keeps year 1's caps.

| Lab | Campaign | r, $k a year | Day 365 | Day 730 | Day 1,096 | Day 1,826 | Not chosen: last half-year's rate (730 / 1,096 / 1,826) | Not chosen: in proportion to the horizon |
|---|---|---|---|---|---|---|---|---|
| automated | flaime_al | 2,040 | $1.4M | $3.5M | $5.5M | $9.6M | $3.1M / $4.7M / $7.9M | $2.8M / $4.3M / $7.1M |
| conventional | flaime_al | 240 | $0.3M | $0.6M | $0.8M | $1.3M | $0.6M / $0.8M / $1.2M | $0.6M / $1.0M / $1.6M |
| automated | onr_cu | 714 | $1.6M | $2.4M | $3.1M | $4.5M | $2.0M / $2.4M / $3.2M | $3.2M / $4.9M / $8.1M |
| conventional | onr_cu | 205 | $0.3M | $0.6M | $0.8M | $1.2M | $0.5M / $0.7M / $1.0M | $0.6M / $1.0M / $1.6M |

Misses score the readout day (730, 1,096 or 1,826) and that cap. Lab against lab scores both labs' misses at the automated lab's cap, as year 1 does.

## 2. Year 1's paired spreads (sd of the seeds' paired differences)

Pilot: 8 seeds, the old noise handling, random searches uncapped. Stage 0: the new noise handling, day 365 (8 seeds conventional; 4 automated, and no automated `bofn7` at day 365). Any two methods: root mean square over every pair of methods but uniform random. Misses: 365 days and the year-1 cap.

| Group | T90 days | T90 $ | T95 days | T95 $ | B | R |
|---|---|---|---|---|---|---|
| automated, any two methods | 53 d (stage 0: 45 d) | $304k (stage 0: $347k) | 47 d | $278k | 0.029 (stage 0: 0.041) | 0.049 (stage 0: 0.049) |
| automated, bofn7 - gpbo7 (comparison 1) | 35 d | $138k | 23 d | $256k | 0.011 | 0.042 |
| automated, gpbo7 - random_filtered (comparison 5) | 50 d (stage 0: 20 d) | $381k (stage 0: $216k) | 56 d | $345k | 0.033 (stage 0: 0.036) | 0.045 (stage 0: 0.045) |
| conventional, any two methods | 54 d (stage 0: 63 d) | $52k (stage 0: $65k) | 37 d | $32k | 0.155 (stage 0: 0.198) | 0.372 (stage 0: 0.244) |
| conventional, bofn7 - gpbo7 (comparison 2) | 27 d (stage 0: 70 d) | $53k (stage 0: $98k) | 0 d | $0k | 0.056 (stage 0: 0.173) | 0.391 (stage 0: 0.080) |
| conventional, gpbo7 - random_filtered (comparison 6) | 70 d (stage 0: 72 d) | $72k (stage 0: $71k) | 0 d | $0k | 0.133 (stage 0: 0.086) | 0.319 (stage 0: 0.296) |
| lab against lab (comparison 7; stand-in: gpbo7 in both labs) | 70 d | $597k | 56 d | $345k | 0.063 | 0.287 |

Year 1's reach in the pilot (runs reaching T90 / T95 of 8): automated `bofn7` 8 / 6, `gpbo7` 8 / 4, `gpbo7_cal` 8 / 6, `gpbo7_ei` 7 / 3, `gpbo7_score` 1 / 0, `random_filtered` 4 / 0, `random_uniform` 0 / 0; conventional `bofn7` 1 / 0, `gpbo7` 3 / 0, `gpbo7_cal` 1 / 1, `gpbo7_ei` 1 / 0, `gpbo7_score` 0 / 0, `random_filtered` 0 / 0, `random_uniform` 0 / 0, `saasbo7` 3 / 0.

## 3. The primary tests and what 32 seeds detect

80 % power, two-sided paired t-test at the family's level. (a): the paired sd stays as in year 1. (b): it grows as in the older grid (about half the runs still short of the target at the readout). At day 365 the two are the same, year 1's.

| Readout | Family | Comparison | Measure | Level | Spread from | sd (a) | Detects (a) | sd (b) | Detects (b) |
|---|---|---|---|---|---|---|---|---|---|
| 365 | year 1's 13 (analysis_s2.md) | 1 bofn7 - gpbo7 | T90 days | 0.77 % | automated, bofn7 - gpbo7 (comparison 1) | 35 d | **23 d** | 35 d | **23 d** |
| 365 | year 1's 13 (analysis_s2.md) | 1 bofn7 - gpbo7 | T90 $ | 0.77 % | automated, bofn7 - gpbo7 (comparison 1) | $138k | **$91k** | $138k | **$91k** |
| 365 | year 1's 13 (analysis_s2.md) | 3 gpbo7 - expert | T90 days | 0.77 % | automated, any two methods | 53 d | **35 d** | 53 d | **35 d** |
| 365 | year 1's 13 (analysis_s2.md) | 3 gpbo7 - expert | T90 $ | 0.77 % | automated, any two methods | $304k | **$200k** | $304k | **$200k** |
| 365 | year 1's 13 (analysis_s2.md) | 5 gpbo7 - random_filtered | T90 days | 0.77 % | automated, gpbo7 - random_filtered (comparison 5) | 50 d | **33 d** | 50 d | **33 d** |
| 365 | year 1's 13 (analysis_s2.md) | 5 gpbo7 - random_filtered | T90 $ | 0.77 % | automated, gpbo7 - random_filtered (comparison 5) | $381k | **$251k** | $381k | **$251k** |
| 365 | year 1's 13 (analysis_s2.md) | 7 automated gpbo7 - conventional expert | T90 days | 0.77 % | lab against lab (comparison 7; stand-in: gpbo7 in both labs) | 70 d | **46 d** | 70 d | **46 d** |
| 1,826 | year 1's 13, completed | 2 bofn7 - gpbo7 | T90 days | 0.77 % | conventional, bofn7 - gpbo7 (comparison 2) | 27 d | **18 d** | 567 d | **373 d** |
| 1,826 | year 1's 13, completed | 2 bofn7 - gpbo7 | T90 $ | 0.77 % | conventional, bofn7 - gpbo7 (comparison 2) | $53k | **$35k** | $440k | **$290k** |
| 1,826 | year 1's 13, completed | 4 gpbo7 - expert | T90 days | 0.77 % | conventional, any two methods | 54 d | **36 d** | 567 d | **373 d** |
| 1,826 | year 1's 13, completed | 4 gpbo7 - expert | T90 $ | 0.77 % | conventional, any two methods | $52k | **$34k** | $440k | **$290k** |
| 1,826 | year 1's 13, completed | 6 gpbo7 - random_filtered | T90 days | 0.77 % | conventional, gpbo7 - random_filtered (comparison 6) | 70 d | **46 d** | 567 d | **373 d** |
| 1,826 | year 1's 13, completed | 6 gpbo7 - random_filtered | T90 $ | 0.77 % | conventional, gpbo7 - random_filtered (comparison 6) | $72k | **$47k** | $440k | **$290k** |
| 1,826 | year 5's 7 (new) | 1 bofn7 - gpbo7 | T95 days | 1.43 % | automated, bofn7 - gpbo7 (comparison 1) | 23 d | **14 d** | 612 d | **375 d** |
| 1,826 | year 5's 7 (new) | 1 bofn7 - gpbo7 | T95 $ | 1.43 % | automated, bofn7 - gpbo7 (comparison 1) | $256k | **$156k** | $3.00M | **$1.84M** |
| 1,826 | year 5's 7 (new) | 3 gpbo7 - expert | T95 days | 1.43 % | automated, any two methods | 47 d | **29 d** | 612 d | **375 d** |
| 1,826 | year 5's 7 (new) | 3 gpbo7 - expert | T95 $ | 1.43 % | automated, any two methods | $278k | **$170k** | $3.00M | **$1.84M** |
| 1,826 | year 5's 7 (new) | 5 gpbo7 - random_filtered | T95 days | 1.43 % | automated, gpbo7 - random_filtered (comparison 5) | 56 d | **34 d** | 612 d | **375 d** |
| 1,826 | year 5's 7 (new) | 5 gpbo7 - random_filtered | T95 $ | 1.43 % | automated, gpbo7 - random_filtered (comparison 5) | $345k | **$211k** | $3.00M | **$1.84M** |
| 1,826 | year 5's 7 (new) | 7 automated gpbo7 - conventional expert | T90 days | 1.43 % | lab against lab (comparison 7; stand-in: gpbo7 in both labs) | 70 d | **43 d** | 445 d | **272 d** |

## 4. Every lab, readout and measure at 32 seeds

The smallest paired difference detected with 80 % power at 32 seeds, (a) / (b), at the level the measure has at that readout: **0.77 %** (year 1's family of 13), **1.43 %** (the new year-5 family, and the companions B and R at days 365 and 1,826), otherwise a plain 90 % interval (exploratory; every readout at days 730 and 1,096). Bold: a primary test. –: year 1 gives no spread (every run of both methods missed T95 in year 1).

| Group | Measure | Day 365 | Day 730 | Day 1,096 | Day 1,826 |
|---|---|---|---|---|---|
| automated, any two methods | T90 days | **35 d** (0.77 %) | 24 d / 57 d (90 %) | 24 d / 129 d (90 %) | 24 d / 275 d (90 %) |
| automated, any two methods | T90 $ | **$200k** (0.77 %) | $137k / $333k (90 %) | $137k / $626k (90 %) | $137k / $1.35M (90 %) |
| automated, any two methods | T95 days | 21 d (90 %) | 21 d / 57 d (90 %) | 21 d / 129 d (90 %) | **29 d / 375 d** (1.43 %) |
| automated, any two methods | T95 $ | $125k (90 %) | $125k / $333k (90 %) | $125k / $626k (90 %) | **$170k / $1.84M** (1.43 %) |
| automated, any two methods | B | 0.018 (1.43 %) | 0.013 / 0.009 (90 %) | 0.013 / 0.008 (90 %) | 0.018 / 0.009 (1.43 %) |
| automated, any two methods | R | 0.030 (1.43 %) | 0.022 (90 %) | 0.022 (90 %) | 0.030 (1.43 %) |
| automated, bofn7 - gpbo7 (comparison 1) | T90 days | **23 d** (0.77 %) | 16 d / 57 d (90 %) | 16 d / 129 d (90 %) | 16 d / 275 d (90 %) |
| automated, bofn7 - gpbo7 (comparison 1) | T90 $ | **$91k** (0.77 %) | $62k / $333k (90 %) | $62k / $626k (90 %) | $62k / $1.35M (90 %) |
| automated, bofn7 - gpbo7 (comparison 1) | T95 days | 10 d (90 %) | 10 d / 57 d (90 %) | 10 d / 129 d (90 %) | **14 d / 375 d** (1.43 %) |
| automated, bofn7 - gpbo7 (comparison 1) | T95 $ | $115k (90 %) | $115k / $333k (90 %) | $115k / $626k (90 %) | **$156k / $1.84M** (1.43 %) |
| automated, bofn7 - gpbo7 (comparison 1) | B | 0.007 (1.43 %) | 0.005 / 0.003 (90 %) | 0.005 / 0.003 (90 %) | 0.007 / 0.003 (1.43 %) |
| automated, bofn7 - gpbo7 (comparison 1) | R | 0.026 (1.43 %) | 0.019 (90 %) | 0.019 (90 %) | 0.026 (1.43 %) |
| conventional, any two methods | T90 days | 24 d (90 %) | 24 d / 80 d (90 %) | 24 d / 135 d (90 %) | **36 d / 373 d** (0.77 %) |
| conventional, any two methods | T90 $ | $23k (90 %) | $23k / $75k (90 %) | $23k / $112k (90 %) | **$34k / $290k** (0.77 %) |
| conventional, any two methods | T95 days | 16 d (90 %) | 16 d / 45 d (90 %) | 16 d / 94 d (90 %) | 16 d / 215 d (90 %) |
| conventional, any two methods | T95 $ | $14k (90 %) | $14k / $44k (90 %) | $14k / $83k (90 %) | $14k / $183k (90 %) |
| conventional, any two methods | B | 0.095 (1.43 %) | 0.070 / 0.019 (90 %) | 0.070 / 0.015 (90 %) | 0.095 / 0.017 (1.43 %) |
| conventional, any two methods | R | 0.227 (1.43 %) | 0.167 (90 %) | 0.167 (90 %) | 0.227 (1.43 %) |
| conventional, bofn7 - gpbo7 (comparison 2) | T90 days | 12 d (90 %) | 12 d / 80 d (90 %) | 12 d / 135 d (90 %) | **18 d / 373 d** (0.77 %) |
| conventional, bofn7 - gpbo7 (comparison 2) | T90 $ | $24k (90 %) | $24k / $75k (90 %) | $24k / $112k (90 %) | **$35k / $290k** (0.77 %) |
| conventional, bofn7 - gpbo7 (comparison 2) | T95 days | – (90 %) | – / 45 d (90 %) | – / 94 d (90 %) | – / 215 d (90 %) |
| conventional, bofn7 - gpbo7 (comparison 2) | T95 $ | – (90 %) | – / $44k (90 %) | – / $83k (90 %) | – / $183k (90 %) |
| conventional, bofn7 - gpbo7 (comparison 2) | B | 0.035 (1.43 %) | 0.025 / 0.007 (90 %) | 0.025 / 0.005 (90 %) | 0.035 / 0.006 (1.43 %) |
| conventional, bofn7 - gpbo7 (comparison 2) | R | 0.239 (1.43 %) | 0.176 (90 %) | 0.176 (90 %) | 0.239 (1.43 %) |
| lab against lab (comparison 7; stand-in: gpbo7 in both labs) | T90 days | **46 d** (0.77 %) | 31 d / 38 d (90 %) | 31 d / 90 d (90 %) | **43 d / 272 d** (1.43 %) |
| lab against lab (comparison 7; stand-in: gpbo7 in both labs) | T90 $ | $268k (90 %) | $268k / $226k (90 %) | $268k / $547k (90 %) | $268k / $1.20M (90 %) |
| lab against lab (comparison 7; stand-in: gpbo7 in both labs) | T95 days | 25 d (90 %) | 25 d / 38 d (90 %) | 25 d / 90 d (90 %) | 25 d / 200 d (90 %) |
| lab against lab (comparison 7; stand-in: gpbo7 in both labs) | T95 $ | $155k (90 %) | $155k / $226k (90 %) | $155k / $547k (90 %) | $155k / $1.20M (90 %) |
| lab against lab (comparison 7; stand-in: gpbo7 in both labs) | B | 0.039 (1.43 %) | 0.028 / 0.016 (90 %) | 0.028 / 0.012 (90 %) | 0.039 / 0.018 (1.43 %) |
| lab against lab (comparison 7; stand-in: gpbo7 in both labs) | R | 0.175 (1.43 %) | 0.129 (90 %) | 0.129 (90 %) | 0.175 (1.43 %) |

## 5. BOFN against standard BO: what 48 or 64 seeds would buy

Detects: the smallest difference found with 80 % power. Equivalence: the margin a 90 % interval falls inside with 80 % power when the two are truly equal. (a) / (b) as above. Seeds for the pilot's difference: how many seeds would detect a difference of the size the pilot saw, with 80 % power (year 1's spread).

| Group | Readout | Measure | Level | Pilot's difference (8 seeds) | Detects at 32 / 48 / 64 (a) | (b) | Equivalence at 32 / 48 / 64 (a) | (b) | Seeds for the pilot's difference |
|---|---|---|---|---|---|---|---|---|---|
| automated, bofn7 - gpbo7 (comparison 1) | 365 | T90 days | 0.77 % | −3 d (year 1) | 23 d / 18 d / 16 d | 23 d / 18 d / 16 d | 19 d / 15 d / 13 d | 19 d / 15 d / 13 d | 1,255 |
| automated, bofn7 - gpbo7 (comparison 1) | 365 | T90 $ | 0.77 % | +$36k (year 1) | $91k / $73k / $62k | $91k / $73k / $62k | $73k / $59k / $51k | $73k / $59k / $51k | 189 |
| automated, bofn7 - gpbo7 (comparison 1) | 365 | B | 1.43 % | +0.001 (year 1) | 0.007 / 0.005 / 0.005 | 0.007 / 0.005 / 0.005 | – | – | 1,976 |
| automated, bofn7 - gpbo7 (comparison 1) | 365 | R | 1.43 % | −0.002 (year 1) | 0.026 / 0.021 / 0.018 | 0.026 / 0.021 / 0.018 | – | – | 4,861 |
| automated, bofn7 - gpbo7 (comparison 1) | 1,826 | T95 days | 1.43 % | −24 d (year 1) | 14 d / 11 d / 10 d | 375 d / 301 d / 258 d | 12 d / 10 d / 8 d | 325 d / 263 d / 227 d | 13 |
| automated, bofn7 - gpbo7 (comparison 1) | 1,826 | T95 $ | 1.43 % | −$136k (year 1) | $156k / $126k / $108k | $1.84M / $1.47M / $1.27M | $136k / $110k / $95k | $1.60M / $1.29M / $1.11M | 42 |
| automated, bofn7 - gpbo7 (comparison 1) | 1,826 | B | 1.43 % | +0.001 (year 1) | 0.007 / 0.005 / 0.005 | 0.003 / 0.003 / 0.002 | – | – | 1,976 |
| automated, bofn7 - gpbo7 (comparison 1) | 1,826 | R | 1.43 % | −0.002 (year 1) | 0.026 / 0.021 / 0.018 | 0.026 / 0.021 / 0.018 | – | – | 4,861 |
| conventional, bofn7 - gpbo7 (comparison 2) | 365 | B | 1.43 % | −0.043 (year 1) | 0.035 / 0.028 / 0.024 | 0.035 / 0.028 / 0.024 | – | – | 23 |
| conventional, bofn7 - gpbo7 (comparison 2) | 365 | R | 1.43 % | −0.035 (year 1) | 0.239 / 0.192 / 0.165 | 0.239 / 0.192 / 0.165 | – | – | 1,336 |
| conventional, bofn7 - gpbo7 (comparison 2) | 1,826 | T90 days | 0.77 % | +11 d (year 1) | 18 d / 14 d / 12 d | 373 d / 298 d / 256 d | 14 d / 12 d / 10 d | 301 d / 243 d / 210 d | 75 |
| conventional, bofn7 - gpbo7 (comparison 2) | 1,826 | T90 $ | 0.77 % | +$30k (year 1) | $35k / $28k / $24k | $290k / $232k / $199k | $28k / $23k / $20k | $234k / $189k / $163k | 43 |
| conventional, bofn7 - gpbo7 (comparison 2) | 1,826 | B | 1.43 % | −0.043 (year 1) | 0.035 / 0.028 / 0.024 | 0.006 / 0.005 / 0.004 | – | – | 23 |
| conventional, bofn7 - gpbo7 (comparison 2) | 1,826 | R | 1.43 % | −0.035 (year 1) | 0.239 / 0.192 / 0.165 | 0.239 / 0.192 / 0.165 | – | – | 1,336 |

The pilot's automated runs that reached, mean day (runs): `bofn7` T90 256 (8), T95 276 (6); `gpbo7` T90 259 (8), T95 279 (4); `gpbo7_cal` T90 257 (8), T95 298 (6).

