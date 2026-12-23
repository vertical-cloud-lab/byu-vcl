# Labeled variants beside the grid (issue 588)

**Every number here is simulated.** Two variants asked for by the DAL issue 569 synthesis ([DAL PR 645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/645), `market/cross-field/synthesis/`: README, "What it would take"), beside the 288-campaign grid in [`runs/runs.jsonl`](runs/runs.jsonl) and not replacing it, and the check that the new labels move nothing (C2, C8). Seeds 0-11, paired with the grid's. Every requirement is the grid's, and so are thread 3's matrix (`2b3bc42`) and thread 1's values.

**The grid ran on an AVX-512 runner and these on one without** (an AMD EPYC 7763). The conventional lab draws nothing from the kernels that differ, and its campaigns match the grid's records field for field here. The GP arms' floating point can differ in the last bits, enough to move a near-tie in a ranking (twin/repro.py). So each variant is set against a control run on this runner, and the machine's effect is shown separately.

Code: `add8a84` and its runs' tags in the files. Built by `python -m twin.parts6.variants report`.

## Relabeling moves no result

E2's and I3's labels are text the campaigns don't read (the one label the engine reads, `material`'s first word, decides HIP for the titanium and Inconel parts: I3's still begins with "Ti"). To show it, seed 0 of both parts ran in every arm on this commit and on `e64cc79`, the grid's code before the labels changed, on this runner. Every field of the report is compared except the run's tag, CPU and wall time, the sources' labels and pKGFN's new stop counters.

| Part | Arm | Seed | this commit against `e64cc79` | against the grid's record (AVX-512 runner) |
|---|---|---|---|---|
| I3-patient-specific | pKGFN | 0 | identical | differs: gates_d, gates_usd, gates_first_d, gates_first_usd, processes, gates_counts (gates moved: D3, G1, G2, G3, G4, G5) |

## I1: pKGFN whose acquisition knows a failed tensile stops the set

In the grid, pKGFN's acquisition scored a candidate set by its expected improvement on the best measured margin over the network's samples, and counted improvement in samples where the set fails its tensile screen. Such a set stops after the tensile (`go_on`), gets no measured margin and leaves the best where it was. The variant (`policies.PKGFN_TG`) counts no improvement in those samples. It reads only the lab's own model and its own stop rule. Its streams are pKGFN's, so seed s pairs with pKGFN's seed s.

### Every gate (median seed in bold, 25th-75th percentile; seeds reaching)

| Gate | pKGFN, the grid (AVX-512 runner) | pKGFN, this runner (control; 6 seeds) | variant, this runner (6 seeds) |
|---|---|---|---|
| D1 (print window) | **94** (74-161; 12/12) | **151** (90-205; 6/6) | **151** (90-205; 6/6) |
| D2 (coupon screen) | **not reached** (429-not reached; 6/12) | **984** (438-not reached; 4/6) | **560** (477-734; 5/6) |
| D3 (first article (FT-1)) | **not reached** (504-not reached; 6/12) | **1,016** (484-not reached; 4/6) | **601** (516-783; 5/6) |
| G1 (feedstock accepted) | **not reached** (534-not reached; 6/12) | **1,042** (509-not reached; 4/6) | **636** (540-817; 5/6) |
| G2 (process locked) | **not reached** (721-not reached; 6/12) | **1,235** (669-not reached; 4/6) | **833** (707-997; 5/6) |
| G3 (design values in hand) | **not reached** (1,230-not reached; 4/12) | **not reached** (not reached; 2/6) | **866** (737-1,028; 5/6) |
| G4 (part qualified) | **not reached** (1,412-not reached; 4/12) | **not reached** (not reached; 2/6) | **1,075** (921-1,217; 5/6) |
| G5 (approved for service) | **not reached** (1,604-not reached; 4/12) | **not reached** (not reached; 2/6) | **1,289** (1,114-1,415; 5/6) |

### Paired change, seed by seed

| Gate | variant against the control (the variant's effect) | the control against the grid (the machine's) | variant against the grid |
|---|---|---|---|
| D1 | 1/6 changed; +0 d (both reached: 6); only here 0, only there 0 | 0/6 changed; +0 d (both reached: 6); only here 0, only there 0 | 1/6 changed; +0 d (both reached: 6); only here 0, only there 0 |
| D2 | 6/6 changed; +5 d (both reached: 3); only here 2, only there 1 | 1/6 changed; +0 d (both reached: 4); only here 0, only there 0 | 6/6 changed; +5 d (both reached: 3); only here 2, only there 1 |
| D3 | 6/6 changed; -8 d (both reached: 3); only here 2, only there 1 | 2/6 changed; +0 d (both reached: 4); only here 0, only there 0 | 6/6 changed; -578 d (both reached: 3); only here 2, only there 1 |
| G1 | 6/6 changed; -7 d (both reached: 3); only here 2, only there 1 | 2/6 changed; +0 d (both reached: 4); only here 0, only there 0 | 6/6 changed; -573 d (both reached: 3); only here 2, only there 1 |
| G2 | 6/6 changed; -7 d (both reached: 3); only here 2, only there 1 | 2/6 changed; +0 d (both reached: 4); only here 0, only there 0 | 6/6 changed; -573 d (both reached: 3); only here 2, only there 1 |
| G3 | 6/6 changed; -7 d (both reached: 1); only here 4, only there 1 | 2/6 changed; +20 d (both reached: 2); only here 0, only there 1 | 6/6 changed; -290 d (both reached: 2); only here 3, only there 1 |
| G4 | 6/6 changed; -7 d (both reached: 1); only here 4, only there 1 | 2/6 changed; +20 d (both reached: 2); only here 0, only there 1 | 6/6 changed; -290 d (both reached: 2); only here 3, only there 1 |
| G5 | 6/6 changed; -7 d (both reached: 1); only here 4, only there 1 | 2/6 changed; +20 d (both reached: 2); only here 0, only there 1 | 6/6 changed; -290 d (both reached: 2); only here 3, only there 1 |

"Only here" counts the seeds that reach the gate in the first of the two and not the second.

### Failures, and pKGFN's stop rule

| Count, summed over the seeds | pKGFN, the grid (AVX-512 runner) | pKGFN, this runner (control; 6 seeds) | variant, this runner (6 seeds) |
|---|---|---|---|
| seeds | 12 | 6 | 6 |
| qualification programs started | 11 | 8 | 5 |
| first articles (failed) | 11 (0) | 9 (0) | 5 (0) |
| design-value sets failed (G3) | 5 | 5 | 0 |
| qualification units failed (G4) | 0 | 0 | 0 |
| bars sets built | 6,087 | 3,254 | 2,557 |
| stopped after the tensile (pKGFN's rule) | 3,232 | 1,571 | 983 |
| run through to every check | 2,814 | 1,658 | 1,554 |
| median seed: best true margin of a set run through | +0.066 | +0.074 | +0.080 |
| median seed: best measured margin | +0.006 | +0.044 | +0.032 |
| median seed: spend | $1.7M | $2.0M | $2.2M |

### Seed by seed

| Seed | grid: D2, G4 | control: D2, G4 | variant: D2, G4 | control: stopped / built (clear fail, under 1 %) | variant: stopped / built (clear fail, under 1 %) | variant: best true margin run through | variant: share of samples gated |
|---|---|---|---|---|---|---|---|
| 0 | 472, not reached | - | - | - | - | - | - |
| 1 | 430, 779 | - | - | - | - | - | - |
| 2 | 388, 709 | 471, 749 | not reached, not reached | 74 / 546 (57, 17) | 658 / 675 (522, 136) | -0.005 | 62% |
| 3 | not reached, not reached | - | - | - | - | - | - |
| 4 | 427, 1,584 | 427, not reached | 555, 1,010 | 51 / 488 (41, 10) | 25 / 293 (23, 2) | +0.063 | 42% |
| 5 | 425, 898 | 425, 898 | 430, 891 | 51 / 428 (40, 11) | 34 / 261 (26, 8) | +0.085 | 51% |
| 6 | not reached, not reached | - | - | - | - | - | - |
| 7 | not reached, not reached | - | - | - | - | - | - |
| 8 | not reached, not reached | not reached, not reached | 451, 792 | 787 / 805 (612, 175) | 82 / 518 (54, 28) | +0.088 | 54% |
| 9 | 1,497, not reached | 1,497, not reached | 565, 1,140 | 512 / 637 (338, 174) | 86 / 481 (65, 21) | +0.075 | 49% |
| 10 | not reached, not reached | not reached, not reached | 791, 1,243 | 96 / 350 (57, 39) | 98 / 329 (80, 18) | +0.086 | 48% |
| 11 | not reached, not reached | - | - | - | - | - | - |

## E2: the same campaigns over ten years

Each campaign runs 3,652 days. It is the five-year campaign until day 1,826 (breakdowns past that day come from each station's own stream, `engine.DRAW_D`), and it keeps the report a five-year run gives (`at_draw_d`). Every requirement is the grid's: rupture life at 900 C and 200 MPa of at least 500 h, as the mean less one standard deviation over three lots with the lot effect, and thread 3's specimen counts and G5 rows.

### Seeds reaching G4 and G5

| Arm | seeds run | G4: the grid, 5 years | G4: day 1,826 here | G4: 10 years | G5: the grid, 5 years | G5: day 1,826 here | G5: 10 years |
|---|---|---|---|---|---|---|---|
| pKGFN | 12 | 1/12 | 2/12 | 4/12 | 1/12 | 2/12 | 4/12 |
| BOFN | 7 | 2/12 | 1/7 | 3/7 | 0/12 | 0/7 | 3/7 |
| standard GP | 0 | 0/12 | - | - | 0/12 | - | - |
| conventional lab | 0 | 0/12 | - | - | 0/12 | - | - |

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

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) |
|---|---|---|
| D1 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D2 | 0/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 1/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| D3 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| G1 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| G2 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 | 4/12 changed; +0 d (both reached: 12); only here 0, only there 0 |
| G3 | 4/12 changed; +0 d (both reached: 3); only here 3, only there 0 | 1/12 changed; +0 d (both reached: 3); only here 0, only there 1 |
| G4 | 2/12 changed; +0 d (both reached: 2); only here 2, only there 0 | 1/12 changed; +0 d (both reached: 1); only here 1, only there 0 |
| G5 | 2/12 changed; +0 d (both reached: 2); only here 2, only there 0 | 1/12 changed; +0 d (both reached: 1); only here 1, only there 0 |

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

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (7 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **271** (223-357; 12/12) | **322** (259-382; 7/7) | **322** (259-382; 7/7) |
| D2 (coupon screen) | **520** (460-586; 12/12) | **568** (468-617; 7/7) | **568** (468-617; 7/7) |
| D3 (first article (FT-1)) | **745** (624-890; 11/12) | **822** (745-936; 6/7) | **1,027** (794-2,356; 6/7) |
| G1 (feedstock accepted) | **769** (658-918; 11/12) | **853** (769-966; 6/7) | **1,062** (819-2,379; 6/7) |
| G2 (process locked) | **919** (839-1,081; 11/12) | **980** (919-1,153; 6/7) | **1,297** (978-2,503; 6/7) |
| G3 (design values in hand) | **not reached** (not reached; 2/12) | **not reached** (not reached; 1/7) | **not reached** (2,709-not reached; 3/7) |
| G4 (part qualified) | **not reached** (not reached; 2/12) | **not reached** (not reached; 1/7) | **not reached** (2,709-not reached; 3/7) |
| G5 (approved for service) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/7) | **not reached** (3,253-not reached; 3/7) |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) |
|---|---|---|
| D1 | 0/7 changed; +0 d (both reached: 7); only here 0, only there 0 | 0/7 changed; +0 d (both reached: 7); only here 0, only there 0 |
| D2 | 0/7 changed; +0 d (both reached: 7); only here 0, only there 0 | 0/7 changed; +0 d (both reached: 7); only here 0, only there 0 |
| D3 | 2/7 changed; +0 d (both reached: 6); only here 0, only there 0 | 0/7 changed; +0 d (both reached: 6); only here 0, only there 0 |
| G1 | 2/7 changed; +0 d (both reached: 6); only here 0, only there 0 | 0/7 changed; +0 d (both reached: 6); only here 0, only there 0 |
| G2 | 2/7 changed; +0 d (both reached: 6); only here 0, only there 0 | 0/7 changed; +0 d (both reached: 6); only here 0, only there 0 |
| G3 | 2/7 changed; +0 d (both reached: 1); only here 2, only there 0 | 0/7 changed; +0 d (both reached: 1); only here 0, only there 0 |
| G4 | 2/7 changed; +0 d (both reached: 1); only here 2, only there 0 | 0/7 changed; +0 d (both reached: 1); only here 0, only there 0 |
| G5 | 3/7 changed; - d (both reached: 0); only here 3, only there 0 | 0/7 changed; - d (both reached: 0); only here 0, only there 0 |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | 7 | 7 |
| qualification programs started | 25 | 12 | 22 |
| first articles (failed) | 78 (51) | 47 (34) | 93 (70) |
| design-value sets failed (G3) | 16 | 7 | 16 |
| qualification units failed (G4) | 0 | 0 | 1 |
| bars sets built | 1,900 | 1,028 | 2,054 |
| stopped after the tensile (pKGFN's rule) | 0 | 0 | 0 |
| run through to every check | 1,830 | 988 | 2,025 |
| median seed: best true margin of a set run through | +0.079 | +0.081 | +0.086 |
| median seed: best measured margin | +0.075 | +0.084 | +0.089 |
| median seed: spend | $2.2M | $2.2M | $5.2M |

### standard GP

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (0 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **309** (240-329; 12/12) | - | - |
| D2 (coupon screen) | **811** (610-1,056; 12/12) | - | - |
| D3 (first article (FT-1)) | **1,062** (801-1,172; 11/12) | - | - |
| G1 (feedstock accepted) | **1,087** (827-1,194; 11/12) | - | - |
| G2 (process locked) | **1,255** (997-1,367; 11/12) | - | - |
| G3 (design values in hand) | **not reached** (not reached; 0/12) | - | - |
| G4 (part qualified) | **not reached** (not reached; 0/12) | - | - |
| G5 (approved for service) | **not reached** (not reached; 0/12) | - | - |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) |
|---|---|---|
| D1 | - | - |
| D2 | - | - |
| D3 | - | - |
| G1 | - | - |
| G2 | - | - |
| G3 | - | - |
| G4 | - | - |
| G5 | - | - |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | - | - |
| qualification programs started | 24 | - | - |
| first articles (failed) | 36 (12) | - | - |
| design-value sets failed (G3) | 14 | - | - |
| qualification units failed (G4) | 0 | - | - |
| bars sets built | 2,534 | - | - |
| stopped after the tensile (pKGFN's rule) | 0 | - | - |
| run through to every check | 2,441 | - | - |
| median seed: best true margin of a set run through | +0.062 | - | - |
| median seed: best measured margin | +0.050 | - | - |
| median seed: spend | $2.1M | - | - |

### conventional lab

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (0 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **272** (246-290; 12/12) | - | - |
| D2 (coupon screen) | **995** (878-1,441; 10/12) | - | - |
| D3 (first article (FT-1)) | **not reached** (1,537-not reached; 6/12) | - | - |
| G1 (feedstock accepted) | **not reached** (1,657-not reached; 5/12) | - | - |
| G2 (process locked) | **not reached** (not reached; 3/12) | - | - |
| G3 (design values in hand) | **not reached** (not reached; 0/12) | - | - |
| G4 (part qualified) | **not reached** (not reached; 0/12) | - | - |
| G5 (approved for service) | **not reached** (not reached; 0/12) | - | - |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) |
|---|---|---|
| D1 | - | - |
| D2 | - | - |
| D3 | - | - |
| G1 | - | - |
| G2 | - | - |
| G3 | - | - |
| G4 | - | - |
| G5 | - | - |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | - | - |
| qualification programs started | 6 | - | - |
| first articles (failed) | 21 (14) | - | - |
| design-value sets failed (G3) | 1 | - | - |
| qualification units failed (G4) | 0 | - | - |
| bars sets built | 177 | - | - |
| stopped after the tensile (pKGFN's rule) | 0 | - | - |
| run through to every check | 165 | - | - |
| median seed: best true margin of a set run through | +0.018 | - | - |
| median seed: best measured margin | +0.054 | - | - |
| median seed: spend | $0.1M | - | - |
