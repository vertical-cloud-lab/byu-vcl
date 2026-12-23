# Labeled variants beside the grid (issue 588)

**Every number here is simulated.** Two variants asked for by the DAL issue 569 synthesis ([DAL PR 645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/645), `market/cross-field/synthesis/`: README, "What it would take"), beside the 288-campaign grid in [`runs/runs.jsonl`](runs/runs.jsonl) and not replacing it, and the check that the new labels move nothing (C2, C8). Seeds 0-11, paired with the grid's. Every requirement is the grid's, and so are thread 3's matrix (`2b3bc42`) and thread 1's values.

**The grid ran on an AVX-512 runner and these on one without** (an AMD EPYC 7763, [`runs/env_variants.json`](runs/env_variants.json)). Here the grid's code gives the conventional lab's and the standard GP's campaigns field for field, and BOFN's in all but two of E2's twelve. pKGFN's differ: its Monte Carlo uses numpy kernels that numpy picks by CPU, and a last-bit difference can move a near-tie in a ranking (twin/repro.py). So I1's variant is set against a control run on this runner, E2's ten years against each campaign's own report at day 1,826, and the machine's effect is shown separately. The findings are in the README's section "Variants from the issue 569 synthesis".

Code: `30cdcc9` and its runs' tags in the files. Built by `python -m twin.parts6.variants report`.

## Relabeling moves no result

E2's and I3's labels are text the campaigns don't read (the one label the engine reads, `material`'s first word, decides HIP for the titanium and Inconel parts: I3's still begins with "Ti"). To show it, seed 0 of both parts ran in every arm on this commit and on `e64cc79`, the grid's code before the labels changed, on this runner. Every field of the report is compared except the run's tag, CPU and wall time, the sources' labels and pKGFN's new stop counters.

| Part | Arm | Seed | this commit against `e64cc79` | against the grid's record (AVX-512 runner) |
|---|---|---|---|---|
| E2-cooled-vane | pKGFN | 0 | identical | differs: gates_usd, gates_first_usd, processes, gates_counts, spend_usd, spend_total (gates moved: none) |
| E2-cooled-vane | BOFN | 0 | identical | identical |
| E2-cooled-vane | standard GP | 0 | identical | identical |
| E2-cooled-vane | conventional lab | 0 | identical | identical |
| I3-patient-specific | pKGFN | 0 | identical | differs: gates_d, gates_usd, gates_first_d, gates_first_usd, processes, gates_counts (gates moved: D3, G1, G2, G3, G4, G5) |
| I3-patient-specific | BOFN | 0 | identical | identical |
| I3-patient-specific | standard GP | 0 | identical | identical |
| I3-patient-specific | conventional lab | 0 | identical | identical |

## I1: pKGFN whose acquisition knows a failed tensile stops the set

In the grid, pKGFN's acquisition scored a candidate set by its expected improvement on the best measured margin over the network's samples, and counted improvement in samples where the set fails its tensile screen. Such a set stops after the tensile (`go_on`), gets no measured margin and leaves the best where it was. The variant (`policies.PKGFN_TG`) counts no improvement in those samples. It reads only the lab's own model and its own stop rule. Its streams are pKGFN's, so seed s pairs with pKGFN's seed s.

### Every gate (median seed in bold, 25th-75th percentile; seeds reaching)

| Gate | pKGFN, the grid (AVX-512 runner) | pKGFN, this runner (control; 12 seeds) | variant, this runner (12 seeds) |
|---|---|---|---|
| D1 (print window) | **94** (74-161; 12/12) | **94** (74-161; 12/12) | **94** (74-161; 12/12) |
| D2 (coupon screen) | **not reached** (429-not reached; 6/12) | **not reached** (461-not reached; 6/12) | **638** (459-not reached; 9/12) |
| D3 (first article (FT-1)) | **not reached** (504-not reached; 6/12) | **not reached** (496-not reached; 6/12) | **724** (511-not reached; 9/12) |
| G1 (feedstock accepted) | **not reached** (534-not reached; 6/12) | **not reached** (515-not reached; 6/12) | **759** (537-not reached; 9/12) |
| G2 (process locked) | **not reached** (721-not reached; 6/12) | **not reached** (678-not reached; 6/12) | **953** (699-not reached; 9/12) |
| G3 (design values in hand) | **not reached** (1,230-not reached; 4/12) | **not reached** (not reached; 3/12) | **1,377** (885-not reached; 7/12) |
| G4 (part qualified) | **not reached** (1,412-not reached; 4/12) | **not reached** (not reached; 3/12) | **1,517** (1,107-not reached; 7/12) |
| G5 (approved for service) | **not reached** (1,604-not reached; 4/12) | **not reached** (not reached; 3/12) | **not reached** (1,333-not reached; 6/12) |

### Paired change, seed by seed

| Gate | variant against the control (the variant's effect) | the control against the grid (the machine's) | variant against the grid |
|---|---|---|---|
| D1 | 1/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 1/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D2 | 11/12 changed; +67 d (both reached: 4); only here 5, only there 2 | 1/12 changed; +0 d (both reached: 6); only here 0, only there 0 | 11/12 changed; +67 d (both reached: 4); only here 5, only there 2 |
| D3 | 11/12 changed; +63 d (both reached: 4); only here 5, only there 2 | 2/12 changed; +0 d (both reached: 6); only here 0, only there 0 | 11/12 changed; -293 d (both reached: 4); only here 5, only there 2 |
| G1 | 11/12 changed; +64 d (both reached: 4); only here 5, only there 2 | 2/12 changed; +0 d (both reached: 6); only here 0, only there 0 | 11/12 changed; -290 d (both reached: 4); only here 5, only there 2 |
| G2 | 11/12 changed; +64 d (both reached: 4); only here 5, only there 2 | 2/12 changed; +0 d (both reached: 6); only here 0, only there 0 | 11/12 changed; -290 d (both reached: 4); only here 5, only there 2 |
| G3 | 8/12 changed; +454 d (both reached: 2); only here 5, only there 1 | 2/12 changed; +0 d (both reached: 3); only here 0, only there 1 | 8/12 changed; -7 d (both reached: 3); only here 4, only there 1 |
| G4 | 8/12 changed; +454 d (both reached: 2); only here 5, only there 1 | 2/12 changed; +0 d (both reached: 3); only here 0, only there 1 | 8/12 changed; -7 d (both reached: 3); only here 4, only there 1 |
| G5 | 8/12 changed; -7 d (both reached: 1); only here 5, only there 2 | 2/12 changed; +0 d (both reached: 3); only here 0, only there 1 | 8/12 changed; -290 d (both reached: 2); only here 4, only there 2 |

"Only here" counts the seeds that reach the gate in the first of the two and not the second.

### Failures, and pKGFN's stop rule

| Count, summed over the seeds | pKGFN, the grid (AVX-512 runner) | pKGFN, this runner (control; 12 seeds) | variant, this runner (12 seeds) |
|---|---|---|---|
| seeds | 12 | 12 | 12 |
| qualification programs started | 11 | 14 | 19 |
| first articles (failed) | 11 (0) | 15 (0) | 19 (0) |
| design-value sets failed (G3) | 5 | 9 | 10 |
| qualification units failed (G4) | 0 | 0 | 0 |
| bars sets built | 6,087 | 6,000 | 5,209 |
| stopped after the tensile (pKGFN's rule) | 3,232 | 3,218 | 2,185 |
| run through to every check | 2,814 | 2,737 | 2,983 |
| median seed: best true margin of a set run through | +0.066 | +0.067 | +0.068 |
| median seed: best measured margin | +0.006 | +0.018 | +0.027 |
| median seed: spend | $1.7M | $1.5M | $2.2M |

### Seed by seed

| Seed | grid: D2, G4 | control: D2, G4 | variant: D2, G4 | control: stopped / built (clear fail, under 1 %) | variant: stopped / built (clear fail, under 1 %) | variant: share of samples gated | control: short of G4 because | variant: short of G4 because |
|---|---|---|---|---|---|---|---|---|
| 0 | 472, not reached | 472, not reached | not reached, not reached | 40 / 402 (36, 4) | 42 / 200 (39, 3) | 51% | design values failed 4 times | screen short: best true margin +0.072, measured -0.086; pickup estimate 0.0070 against the truth's 0.0056 wt% a reuse |
| 1 | 430, 779 | 430, 779 | 1,363, 1,694 | 47 / 298 (41, 6) | 131 / 407 (83, 48) | 48% | qualified | qualified |
| 2 | 388, 709 | 471, 749 | not reached, not reached | 74 / 546 (57, 17) | 658 / 675 (522, 136) | 62% | qualified | stop rule: 658 of 675 sets stop after the tensile |
| 3 | not reached, not reached | not reached, not reached | 398, not reached | 720 / 737 (563, 157) | 132 / 520 (111, 21) | 51% | stop rule: 720 of 737 sets stop after the tensile | design values failed 4 times |
| 4 | 427, 1,584 | 427, not reached | 555, 1,010 | 51 / 488 (41, 10) | 25 / 293 (23, 2) | 42% | design values failed 5 times | qualified |
| 5 | 425, 898 | 425, 898 | 430, 891 | 51 / 428 (40, 11) | 34 / 261 (26, 8) | 51% | qualified | qualified |
| 6 | not reached, not reached | not reached, not reached | not reached, not reached | 694 / 714 (579, 115) | 723 / 741 (590, 133) | 59% | stop rule: 694 of 714 sets stop after the tensile | stop rule: 723 of 741 sets stop after the tensile |
| 7 | not reached, not reached | not reached, not reached | 461, not reached | 95 / 369 (90, 5) | 67 / 355 (52, 15) | 46% | screen short: best true margin +0.032, measured -0.034; pickup estimate 0.0064 against the truth's 0.0062 wt% a reuse | design values failed 5 times |
| 8 | not reached, not reached | not reached, not reached | 451, 792 | 787 / 805 (612, 175) | 82 / 518 (54, 28) | 54% | stop rule: 787 of 805 sets stop after the tensile | qualified |
| 9 | 1,497, not reached | 1,497, not reached | 565, 1,140 | 512 / 637 (338, 174) | 86 / 481 (65, 21) | 49% | time: still in qualification at the horizon | qualified |
| 10 | not reached, not reached | not reached, not reached | 791, 1,243 | 96 / 350 (57, 39) | 98 / 329 (80, 18) | 48% | screen short: best true margin +0.070, measured -0.010; pickup estimate 0.0065 against the truth's 0.0052 wt% a reuse | qualified |
| 11 | not reached, not reached | not reached, not reached | 711, 1,339 | 51 / 226 (41, 10) | 107 / 429 (72, 35) | 53% | screen short: best true margin +0.060, measured -0.007; pickup estimate 0.0062 against the truth's 0.0058 wt% a reuse | qualified |

| Short of G4 because | grid | control | variant |
|---|---|---|---|
| qualified | 4 | 3 | 7 |
| stop rule | 3 | 3 | 2 |
| screen short | 3 | 3 | 1 |
| no set with | 0 | 0 | 0 |
| design values | 1 | 2 | 2 |
| first article | 0 | 0 | 0 |
| time | 1 | 1 | 0 |

### Is it the powder? Replays of eight campaigns

pKGFN's tensile node reads a lot's oxygen as measured when the lot was made; the truth's tensile reads the build's, which rises with every reuse of the powder. If that gap drove the stalls, the sets that stop after their tensile would be on powder reused many times. `python -m twin.parts6.variants diag` replays four campaigns of each version (three that stall, one that qualifies) and reads every bars set (the replays give the same gate days as the runs above):

| Version | Seed | G4 | sets stopped after the tensile | of them on fresh powder | mean reuses | build's oxygen over the lot's (wt%) | their elongation margin (median) | sets run through | of them on fresh powder | their elongation margin (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| control | 3 | not reached | 716 | 52% | 0.55 | +0.0032 | -0.29 | 16 | 31% | +0.36 |
| control | 6 | not reached | 688 | 53% | 0.53 | +0.0024 | -0.32 | 16 | 62% | +0.36 |
| control | 8 | not reached | 782 | 50% | 0.60 | +0.0018 | -0.30 | 16 | 38% | +0.30 |
| control | 5 | 898 | 53 | 79% | 0.28 | -0.0057 | -0.28 | 373 | 72% | +0.08 |
| variant | 2 | not reached | 654 | 53% | 0.55 | +0.0009 | -0.30 | 16 | 38% | +0.17 |
| variant | 6 | not reached | 722 | 52% | 0.57 | +0.0016 | -0.33 | 15 | 47% | +0.28 |
| variant | 8 | 792 | 90 | 44% | 0.71 | +0.0019 | -0.13 | 428 | 43% | +0.09 |
| variant | 5 | 891 | 34 | 74% | 0.41 | +0.0004 | -0.27 | 227 | 75% | +0.10 |

## E2: the same campaigns over ten years

Each campaign runs 3,652 days. It is the five-year campaign until day 1,826 (breakdowns past that day come from each station's own stream, `engine.DRAW_D`), and it keeps the report a five-year run gives (`at_draw_d`). Every requirement is the grid's: rupture life at 900 C and 200 MPa of at least 500 h, as the mean less one standard deviation over three lots with the lot effect, and thread 3's specimen counts and G5 rows. As in the grid, a campaign reports D1 and D2 when first reached and every later gate from the one process that got furthest (`engine.gates_of_furthest`), so where a process locked after year five gets further than the earlier ones, its D3-G2 days replace theirs: that is why those gates "change" between day 1,826 and ten years.

**Check of the mechanism:** the ten-year run's report at day 1,826 against a five-year run of the same code on this runner (the relabel check's seed 0): pKGFN seed 0: identical; BOFN seed 0: identical; conventional lab seed 0: identical; standard GP seed 0: identical.

### Seeds reaching G4 and G5

| Arm | seeds run | G4: the grid, 5 years | G4: day 1,826 here | G4: 10 years | G5: the grid, 5 years | G5: day 1,826 here | G5: 10 years |
|---|---|---|---|---|---|---|---|
| pKGFN | 12 | 1/12 | 2/12 | 4/12 | 1/12 | 2/12 | 4/12 |
| BOFN | 12 | 2/12 | 2/12 | 6/12 | 0/12 | 0/12 | 4/12 |
| standard GP | 12 | 0/12 | 0/12 | 3/12 | 0/12 | 0/12 | 2/12 |
| conventional lab | 12 | 0/12 | 0/12 | 2/12 | 0/12 | 0/12 | 0/12 |

### Seed by seed: G4 and G5 within ten years

| Arm | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | seed 5 | seed 6 | seed 7 | seed 8 | seed 9 | seed 10 | seed 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN | G4 2,333, G5 3,193 | stops at G2 | stops at G2 | stops at G2 | stops at G2 | stops at G2 | stops at G3 | G4 2,771, G5 3,384 | G4 1,018, G5 1,572 | stops at G3 | G4 1,047, G5 1,787 | stops at G2 |
| BOFN | G4 1,188, G5 2,048 | G4 2,830, G5 3,364 | stops at D2 | stops at G2 | G4 1,688, G5 2,460 | stops at G2 | stops at G2 | stops at G2 | G4 2,588, G5 3,142 | stops at G2 | G4 3,052 | G4 3,497 |
| standard GP | stops at G2 | stops at G2 | stops at G2 | stops at G2 | stops at G2 | G4 3,536 | stops at G3 | stops at G2 | G4 2,405, G5 2,959 | stops at G2 | stops at G2 | G4 2,080, G5 2,728 |
| conventional lab | G4 3,389 | stops at G2 | stops at G2 | stops at G2 | G4 3,466 | stops at G2 | stops at D2 | stops at G2 | stops at G2 | stops at G3 | stops at D2 | stops at G2 |

A cell is the gate day; "stops at" names the last gate a campaign reaches in ten years.

**Where day 1,826 here differs from the grid, it is the machine:** five-year runs on this runner ([`runs/e2_five_years_runner.jsonl`](runs/e2_five_years_runner.jsonl)) of four campaigns whose day-1,826 report differs from the grid's give that report exactly (BOFN seed 1: identical; BOFN seed 11: identical; pKGFN seed 2: identical; pKGFN seed 3: identical).

### pKGFN

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (12 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **250** (204-273; 12/12) | **250** (204-273; 12/12) | **250** (204-273; 12/12) |
| D2 (coupon screen) | **382** (361-455; 12/12) | **382** (361-455; 12/12) | **382** (361-455; 12/12) |
| D3 (first article (FT-1)) | **685** (529-845; 12/12) | **699** (529-860; 12/12) | **930** (638-1,457; 12/12) |
| G1 (feedstock accepted) | **715** (559-867; 12/12) | **725** (559-885; 12/12) | **960** (661-1,489; 12/12) |
| G2 (process locked) | **878** (761-988; 12/12) | **837** (761-1,026; 12/12) | **1,098** (797-1,711; 12/12) |
| G3 (design values in hand) | **not reached** (1,544-not reached; 4/12) | **not reached** (not reached; 3/12) | **not reached** (2,245-not reached; 6/12) |
| G4 (part qualified) | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (2,662-not reached; 4/12) |
| G5 (approved for service) | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (3,336-not reached; 4/12) |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) | 10 years against the grid |
|---|---|---|---|
| D1 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D2 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 1/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 1/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D3 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 7/12 changed; +81 d (both reached: 12); only here 0, only there 0 |
| G1 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 7/12 changed; +81 d (both reached: 12); only here 0, only there 0 |
| G2 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 7/12 changed; +81 d (both reached: 12); only here 0, only there 0 |
| G3 | 4/12 changed; +0 d (both reached: 3); only here 3, only there 0 | 1/12 changed; +0 d (both reached: 3); only here 0, only there 1 | 4/12 changed; +312 d (both reached: 4); only here 2, only there 0 |
| G4 | 2/12 changed; +0 d (both reached: 2); only here 2, only there 0 | 1/12 changed; +0 d (both reached: 1); only here 1, only there 0 | 3/12 changed; +0 d (both reached: 1); only here 3, only there 0 |
| G5 | 2/12 changed; +0 d (both reached: 2); only here 2, only there 0 | 1/12 changed; +0 d (both reached: 1); only here 1, only there 0 | 3/12 changed; +0 d (both reached: 1); only here 3, only there 0 |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | 12 | 12 |
| qualification programs started | 28 | 29 | 55 |
| first articles (failed) | 73 (41) | 72 (42) | 136 (79) |
| design-value sets failed (G3) | 17 | 17 | 42 |
| qualification units failed (G4) | 3 | 1 | 3 |
| bars sets built | 2,397 | 2,499 | 5,026 |
| stopped after the tensile (pKGFN's rule) | 807 | 900 | 1,510 |
| run through to every check | 1,512 | 1,523 | 3,433 |
| median seed: best true margin of a set run through | +0.076 | +0.076 | +0.079 |
| median seed: best measured margin | +0.058 | +0.066 | +0.079 |
| median seed: spend | $2.7M | $2.6M | $5.8M |

### BOFN

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (12 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **271** (223-357; 12/12) | **271** (223-357; 12/12) | **271** (223-357; 12/12) |
| D2 (coupon screen) | **520** (460-586; 12/12) | **520** (460-586; 12/12) | **520** (460-586; 12/12) |
| D3 (first article (FT-1)) | **745** (624-890; 11/12) | **745** (624-890; 11/12) | **1,112** (725-2,507; 11/12) |
| G1 (feedstock accepted) | **769** (658-918; 11/12) | **769** (658-918; 11/12) | **1,142** (747-2,530; 11/12) |
| G2 (process locked) | **919** (839-1,081; 11/12) | **919** (839-1,081; 11/12) | **1,347** (926-2,664; 11/12) |
| G3 (design values in hand) | **not reached** (not reached; 2/12) | **not reached** (not reached; 2/12) | **not reached** (2,769-not reached; 6/12) |
| G4 (part qualified) | **not reached** (not reached; 2/12) | **not reached** (not reached; 2/12) | **not reached** (2,769-not reached; 6/12) |
| G5 (approved for service) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (3,308-not reached; 4/12) |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) | 10 years against the grid |
|---|---|---|---|
| D1 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D2 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D3 | 4/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 11); only here 0, only there 0 |
| G1 | 4/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 11); only here 0, only there 0 |
| G2 | 4/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 11); only here 0, only there 0 |
| G3 | 4/12 changed; +0 d (both reached: 2); only here 4, only there 0 | 0/12 changed; +0 d (both reached: 2); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 2); only here 4, only there 0 |
| G4 | 4/12 changed; +0 d (both reached: 2); only here 4, only there 0 | 0/12 changed; +0 d (both reached: 2); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 2); only here 4, only there 0 |
| G5 | 4/12 changed; - d (both reached: 0); only here 4, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 4/12 changed; - d (both reached: 0); only here 4, only there 0 |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | 12 | 12 |
| qualification programs started | 25 | 25 | 45 |
| first articles (failed) | 78 (51) | 78 (51) | 165 (118) |
| design-value sets failed (G3) | 16 | 16 | 34 |
| qualification units failed (G4) | 0 | 0 | 2 |
| bars sets built | 1,900 | 1,914 | 3,695 |
| stopped after the tensile (pKGFN's rule) | 0 | 0 | 0 |
| run through to every check | 1,830 | 1,840 | 3,638 |
| median seed: best true margin of a set run through | +0.079 | +0.079 | +0.083 |
| median seed: best measured margin | +0.075 | +0.074 | +0.082 |
| median seed: spend | $2.2M | $2.2M | $5.2M |

### standard GP

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (12 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **309** (240-329; 12/12) | **309** (240-329; 12/12) | **309** (240-329; 12/12) |
| D2 (coupon screen) | **811** (610-1,056; 12/12) | **811** (610-1,056; 12/12) | **811** (610-1,056; 12/12) |
| D3 (first article (FT-1)) | **1,062** (801-1,172; 11/12) | **1,062** (801-1,172; 11/12) | **1,169** (1,050-1,762; 12/12) |
| G1 (feedstock accepted) | **1,087** (827-1,194; 11/12) | **1,087** (827-1,194; 11/12) | **1,198** (1,076-1,783; 12/12) |
| G2 (process locked) | **1,255** (997-1,367; 11/12) | **1,255** (997-1,367; 11/12) | **1,397** (1,215-1,925; 12/12) |
| G3 (design values in hand) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (3,253-not reached; 4/12) |
| G4 (part qualified) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 3/12) |
| G5 (approved for service) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 2/12) |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) | 10 years against the grid |
|---|---|---|---|
| D1 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D2 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D3 | 5/12 changed; +0 d (both reached: 11); only here 1, only there 0 | 0/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 5/12 changed; +0 d (both reached: 11); only here 1, only there 0 |
| G1 | 5/12 changed; +0 d (both reached: 11); only here 1, only there 0 | 0/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 5/12 changed; +0 d (both reached: 11); only here 1, only there 0 |
| G2 | 5/12 changed; +0 d (both reached: 11); only here 1, only there 0 | 0/12 changed; +0 d (both reached: 11); only here 0, only there 0 | 5/12 changed; +0 d (both reached: 11); only here 1, only there 0 |
| G3 | 4/12 changed; - d (both reached: 0); only here 4, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 4/12 changed; - d (both reached: 0); only here 4, only there 0 |
| G4 | 3/12 changed; - d (both reached: 0); only here 3, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 3/12 changed; - d (both reached: 0); only here 3, only there 0 |
| G5 | 2/12 changed; - d (both reached: 0); only here 2, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 2/12 changed; - d (both reached: 0); only here 2, only there 0 |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | 12 | 12 |
| qualification programs started | 24 | 24 | 46 |
| first articles (failed) | 36 (12) | 36 (12) | 73 (26) |
| design-value sets failed (G3) | 14 | 14 | 37 |
| qualification units failed (G4) | 0 | 0 | 2 |
| bars sets built | 2,534 | 2,534 | 5,846 |
| stopped after the tensile (pKGFN's rule) | 0 | 0 | 0 |
| run through to every check | 2,441 | 2,441 | 5,753 |
| median seed: best true margin of a set run through | +0.062 | +0.062 | +0.065 |
| median seed: best measured margin | +0.050 | +0.050 | +0.052 |
| median seed: spend | $2.1M | $2.1M | $5.1M |

### conventional lab

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (12 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **272** (246-290; 12/12) | **272** (246-290; 12/12) | **272** (246-290; 12/12) |
| D2 (coupon screen) | **995** (878-1,441; 10/12) | **995** (878-1,441; 10/12) | **995** (878-1,441; 12/12) |
| D3 (first article (FT-1)) | **not reached** (1,537-not reached; 6/12) | **not reached** (1,537-not reached; 6/12) | **2,803** (1,738-3,214; 10/12) |
| G1 (feedstock accepted) | **not reached** (1,657-not reached; 5/12) | **not reached** (1,657-not reached; 5/12) | **2,934** (1,860-3,345; 10/12) |
| G2 (process locked) | **not reached** (not reached; 3/12) | **not reached** (not reached; 3/12) | **3,119** (2,002-3,526; 10/12) |
| G3 (design values in hand) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 3/12) |
| G4 (part qualified) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 2/12) |
| G5 (approved for service) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) | 10 years against the grid |
|---|---|---|---|
| D1 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D2 | 2/12 changed; +0 d (both reached: 10); only here 2, only there 0 | 0/12 changed; +0 d (both reached: 10); only here 0, only there 0 | 2/12 changed; +0 d (both reached: 10); only here 2, only there 0 |
| D3 | 6/12 changed; +0 d (both reached: 6); only here 4, only there 0 | 0/12 changed; +0 d (both reached: 6); only here 0, only there 0 | 6/12 changed; +0 d (both reached: 6); only here 4, only there 0 |
| G1 | 7/12 changed; +0 d (both reached: 5); only here 5, only there 0 | 0/12 changed; +0 d (both reached: 5); only here 0, only there 0 | 7/12 changed; +0 d (both reached: 5); only here 5, only there 0 |
| G2 | 8/12 changed; +0 d (both reached: 3); only here 7, only there 0 | 0/12 changed; +0 d (both reached: 3); only here 0, only there 0 | 8/12 changed; +0 d (both reached: 3); only here 7, only there 0 |
| G3 | 3/12 changed; - d (both reached: 0); only here 3, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 3/12 changed; - d (both reached: 0); only here 3, only there 0 |
| G4 | 2/12 changed; - d (both reached: 0); only here 2, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 2/12 changed; - d (both reached: 0); only here 2, only there 0 |
| G5 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 | 0/12 changed; - d (both reached: 0); only here 0, only there 0 |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | 12 | 12 |
| qualification programs started | 6 | 6 | 24 |
| first articles (failed) | 21 (14) | 21 (14) | 50 (26) |
| design-value sets failed (G3) | 1 | 1 | 15 |
| qualification units failed (G4) | 0 | 0 | 1 |
| bars sets built | 177 | 177 | 373 |
| stopped after the tensile (pKGFN's rule) | 0 | 0 | 0 |
| run through to every check | 165 | 165 | 363 |
| median seed: best true margin of a set run through | +0.018 | +0.018 | +0.063 |
| median seed: best measured margin | +0.054 | +0.054 | +0.060 |
| median seed: spend | $0.1M | $0.1M | $1.2M |
