# Labeled variants beside the grid (issue 588)

**Every number here is simulated.** Two variants asked for by the DAL issue 569 synthesis ([DAL PR 645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/645), `market/cross-field/synthesis/`: README, "What it would take"), beside the 288-campaign grid in [`runs/runs.jsonl`](runs/runs.jsonl) and not replacing it, and the check that the new labels move nothing (C2, C8). Seeds 0-11, paired with the grid's. Every requirement is the grid's, and so are thread 3's matrix (`2b3bc42`) and thread 1's values.

**The grid ran on an AVX-512 runner and these on one without** (an AMD EPYC 7763). The conventional lab draws nothing from the kernels that differ, and its campaigns match the grid's records field for field here. The GP arms' floating point can differ in the last bits, enough to move a near-tie in a ranking (twin/repro.py). So each variant is set against a control run on this runner, and the machine's effect is shown separately.

Code: `ac7c55a` and its runs' tags in the files. Built by `python -m twin.parts6.variants report`.

## Relabeling moves no result

E2's and I3's labels are text the campaigns don't read (the one label the engine reads, `material`'s first word, decides HIP for the titanium and Inconel parts: I3's still begins with "Ti"). To show it, seed 0 of both parts ran in every arm on this commit and on `e64cc79`, the grid's code before the labels changed, on this runner. Every field of the report is compared except the run's tag, CPU and wall time, the sources' labels and pKGFN's new stop counters.

| Part | Arm | Seed | this commit against `e64cc79` | against the grid's record (AVX-512 runner) |
|---|---|---|---|---|

## I1: pKGFN whose acquisition knows a failed tensile stops the set

In the grid, pKGFN's acquisition scored a candidate set by its expected improvement on the best measured margin over the network's samples, and counted improvement in samples where the set fails its tensile screen. Such a set stops after the tensile (`go_on`), gets no measured margin and leaves the best where it was. The variant (`policies.PKGFN_TG`) counts no improvement in those samples. It reads only the lab's own model and its own stop rule. Its streams are pKGFN's, so seed s pairs with pKGFN's seed s.

### Every gate (median seed in bold, 25th-75th percentile; seeds reaching)

| Gate | pKGFN, the grid (AVX-512 runner) | pKGFN, this runner (control; 0 seeds) | variant, this runner (1 seeds) |
|---|---|---|---|
| D1 (print window) | **94** (74-161; 12/12) | - | **217** (217-217; 1/1) |
| D2 (coupon screen) | **not reached** (429-not reached; 6/12) | - | **not reached** (not reached; 0/1) |
| D3 (first article (FT-1)) | **not reached** (504-not reached; 6/12) | - | **not reached** (not reached; 0/1) |
| G1 (feedstock accepted) | **not reached** (534-not reached; 6/12) | - | **not reached** (not reached; 0/1) |
| G2 (process locked) | **not reached** (721-not reached; 6/12) | - | **not reached** (not reached; 0/1) |
| G3 (design values in hand) | **not reached** (1,230-not reached; 4/12) | - | **not reached** (not reached; 0/1) |
| G4 (part qualified) | **not reached** (1,412-not reached; 4/12) | - | **not reached** (not reached; 0/1) |
| G5 (approved for service) | **not reached** (1,604-not reached; 4/12) | - | **not reached** (not reached; 0/1) |

### Paired change, seed by seed

| Gate | variant against the control (the variant's effect) | the control against the grid (the machine's) | variant against the grid |
|---|---|---|---|
| D1 | - | - | 0/1 changed; +0 d (both reached: 1); only here 0, only there 0 |
| D2 | - | - | 1/1 changed; - d (both reached: 0); only here 0, only there 1 |
| D3 | - | - | 1/1 changed; - d (both reached: 0); only here 0, only there 1 |
| G1 | - | - | 1/1 changed; - d (both reached: 0); only here 0, only there 1 |
| G2 | - | - | 1/1 changed; - d (both reached: 0); only here 0, only there 1 |
| G3 | - | - | 1/1 changed; - d (both reached: 0); only here 0, only there 1 |
| G4 | - | - | 1/1 changed; - d (both reached: 0); only here 0, only there 1 |
| G5 | - | - | 1/1 changed; - d (both reached: 0); only here 0, only there 1 |

"Only here" counts the seeds that reach the gate in the first of the two and not the second.

### Failures, and pKGFN's stop rule

| Count, summed over the seeds | pKGFN, the grid (AVX-512 runner) | pKGFN, this runner (control; 0 seeds) | variant, this runner (1 seeds) |
|---|---|---|---|
| seeds | 12 | - | 1 |
| qualification programs started | 11 | - | 0 |
| first articles (failed) | 11 (0) | - | 0 (0) |
| design-value sets failed (G3) | 5 | - | 0 |
| qualification units failed (G4) | 0 | - | 0 |
| bars sets built | 6,087 | - | 675 |
| stopped after the tensile (pKGFN's rule) | 3,232 | - | 658 |
| run through to every check | 2,814 | - | 16 |
| median seed: best true margin of a set run through | +0.066 | - | -0.005 |
| median seed: best measured margin | +0.006 | - | -0.024 |
| median seed: spend | $1.7M | - | $0.7M |

### Seed by seed

| Seed | grid: D2, G4 | control: D2, G4 | variant: D2, G4 | control: stopped / built (clear fail, under 1 %) | variant: stopped / built (clear fail, under 1 %) | variant: best true margin run through | variant: share of samples gated |
|---|---|---|---|---|---|---|---|
| 0 | 472, not reached | - | - | - | - | - | - |
| 1 | 430, 779 | - | - | - | - | - | - |
| 2 | 388, 709 | - | not reached, not reached | - | 658 / 675 (522, 136) | -0.005 | 62% |
| 3 | not reached, not reached | - | - | - | - | - | - |
| 4 | 427, 1,584 | - | - | - | - | - | - |
| 5 | 425, 898 | - | - | - | - | - | - |
| 6 | not reached, not reached | - | - | - | - | - | - |
| 7 | not reached, not reached | - | - | - | - | - | - |
| 8 | not reached, not reached | - | - | - | - | - | - |
| 9 | 1,497, not reached | - | - | - | - | - | - |
| 10 | not reached, not reached | - | - | - | - | - | - |
| 11 | not reached, not reached | - | - | - | - | - | - |

## E2: the same campaigns over ten years

Each campaign runs 3,652 days. It is the five-year campaign until day 1,826 (breakdowns past that day come from each station's own stream, `engine.DRAW_D`), and it keeps the report a five-year run gives (`at_draw_d`). Every requirement is the grid's: rupture life at 900 C and 200 MPa of at least 500 h, as the mean less one standard deviation over three lots with the lot effect, and thread 3's specimen counts and G5 rows.

### Seeds reaching G4 and G5

| Arm | seeds run | G4: the grid, 5 years | G4: day 1,826 here | G4: 10 years | G5: the grid, 5 years | G5: day 1,826 here | G5: 10 years |
|---|---|---|---|---|---|---|---|
| pKGFN | 9 | 1/12 | 1/9 | 2/9 | 1/12 | 1/9 | 2/9 |
| BOFN | 0 | 2/12 | - | - | 0/12 | - | - |
| standard GP | 0 | 0/12 | - | - | 0/12 | - | - |
| conventional lab | 0 | 0/12 | - | - | 0/12 | - | - |

### pKGFN

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (9 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **250** (204-273; 12/12) | **267** (233-288; 9/9) | **267** (233-288; 9/9) |
| D2 (coupon screen) | **382** (361-455; 12/12) | **406** (375-546; 9/9) | **406** (375-546; 9/9) |
| D3 (first article (FT-1)) | **685** (529-845; 12/12) | **740** (533-922; 9/9) | **922** (659-978; 9/9) |
| G1 (feedstock accepted) | **715** (559-867; 12/12) | **769** (563-948; 9/9) | **948** (681-999; 9/9) |
| G2 (process locked) | **878** (761-988; 12/12) | **948** (794-1,095; 9/9) | **1,095** (807-1,207; 9/9) |
| G3 (design values in hand) | **not reached** (1,544-not reached; 4/12) | **not reached** (not reached; 1/9) | **not reached** (2,771-not reached; 3/9) |
| G4 (part qualified) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/9) | **not reached** (not reached; 2/9) |
| G5 (approved for service) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/9) | **not reached** (not reached; 2/9) |

| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) |
|---|---|---|
| D1 | 0/9 changed; +0 d (both reached: 9); only here 0, only there 0 | 0/9 changed; +0 d (both reached: 9); only here 0, only there 0 |
| D2 | 0/9 changed; +0 d (both reached: 9); only here 0, only there 0 | 1/9 changed; +0 d (both reached: 9); only here 0, only there 0 |
| D3 | 2/9 changed; +0 d (both reached: 9); only here 0, only there 0 | 3/9 changed; +0 d (both reached: 9); only here 0, only there 0 |
| G1 | 2/9 changed; +0 d (both reached: 9); only here 0, only there 0 | 3/9 changed; +0 d (both reached: 9); only here 0, only there 0 |
| G2 | 2/9 changed; +0 d (both reached: 9); only here 0, only there 0 | 3/9 changed; +0 d (both reached: 9); only here 0, only there 0 |
| G3 | 2/9 changed; +0 d (both reached: 1); only here 2, only there 0 | 0/9 changed; +0 d (both reached: 1); only here 0, only there 0 |
| G4 | 1/9 changed; +0 d (both reached: 1); only here 1, only there 0 | 0/9 changed; +0 d (both reached: 1); only here 0, only there 0 |
| G5 | 1/9 changed; +0 d (both reached: 1); only here 1, only there 0 | 0/9 changed; +0 d (both reached: 1); only here 0, only there 0 |

| Count, summed over the seeds | the grid, 5 years | day 1,826 here | 10 years |
|---|---|---|---|
| seeds | 12 | 9 | 9 |
| qualification programs started | 28 | 22 | 43 |
| first articles (failed) | 73 (41) | 51 (28) | 107 (62) |
| design-value sets failed (G3) | 17 | 14 | 35 |
| qualification units failed (G4) | 3 | 0 | 1 |
| bars sets built | 2,397 | 1,847 | 3,655 |
| stopped after the tensile (pKGFN's rule) | 807 | 711 | 1,120 |
| run through to every check | 1,512 | 1,084 | 2,475 |
| median seed: best true margin of a set run through | +0.076 | +0.068 | +0.075 |
| median seed: best measured margin | +0.058 | +0.062 | +0.068 |
| median seed: spend | $2.7M | $2.6M | $5.8M |

### BOFN

| Gate | the grid, 5 years (AVX-512 runner) | day 1,826 of the 10-year run (0 seeds) | 10 years |
|---|---|---|---|
| D1 (print window) | **271** (223-357; 12/12) | - | - |
| D2 (coupon screen) | **520** (460-586; 12/12) | - | - |
| D3 (first article (FT-1)) | **745** (624-890; 11/12) | - | - |
| G1 (feedstock accepted) | **769** (658-918; 11/12) | - | - |
| G2 (process locked) | **919** (839-1,081; 11/12) | - | - |
| G3 (design values in hand) | **not reached** (not reached; 2/12) | - | - |
| G4 (part qualified) | **not reached** (not reached; 2/12) | - | - |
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
| qualification programs started | 25 | - | - |
| first articles (failed) | 78 (51) | - | - |
| design-value sets failed (G3) | 16 | - | - |
| qualification units failed (G4) | 0 | - | - |
| bars sets built | 1,900 | - | - |
| stopped after the tensile (pKGFN's rule) | 0 | - | - |
| run through to every check | 1,830 | - | - |
| median seed: best true margin of a set run through | +0.079 | - | - |
| median seed: best measured margin | +0.075 | - | - |
| median seed: spend | $2.2M | - | - |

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
