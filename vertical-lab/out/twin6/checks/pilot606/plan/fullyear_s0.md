# The full-year cost check, against the pilot (PR 606, 2026-12-31; simulated)

Written by `fullyear_s0.py`, which gives the method. Stage 0's `fullyear` group ran one automated `gpbo7_cal` and one `bofn7` from day 0 to 365, seed 0, with the code stage 2 would run (runs 52954277432 and 52993682767, code `84f9393`). Everything is simulated.

## 1. Against the pilot's seed 0

| Planner | Run | CPU | CPU-h to day 120 | to 240 | to 300 | to 365 |
|---|---|---|---|---|---|---|
| `gpbo7_cal` | stage 0, seed 0 | AMD EPYC 9V74 80-Core Processor | 0.05 | 0.27 | 0.70 | 1.82 |
| `gpbo7_cal` | the pilot, seed 0 | (cpu606.json) | 0.07 | 0.68 | 4.62 | 25.81 |
| `gpbo7_cal` | ratio | | 0.685 | 0.406 | 0.151 | 0.070 |
| `bofn7` | stage 0, seed 0 | AMD EPYC 7763 64-Core Processor, AMD EPYC 9V74 80-Core Processor | 0.05 | 0.52 | 1.79 | 8.89 |
| `bofn7` | the pilot, seed 0 | (cpu606.json) | 0.04 | 0.35 | 1.26 | 12.54 |
| `bofn7` | ratio | | 1.208 | 1.455 | 1.419 | 0.709 |

Days 241 to 365 against the pilot's seed 0: `gpbo7_cal` x0.061, `bofn7` x0.687. `gpbo7_cal` has the speed cut, whose saving grows with the data; `bofn7` has none, so its ratio is the rest of what changed (the noise fixes' picks, the engine since the pilot, the CPUs).

## 2. The ratio varies by seed (stage 0's day-240 runs against the pilot's same seeds)

| Planner | Seed | Stage 0 to day 240, CPU-h | The pilot to day 240 | Ratio |
|---|---|---|---|---|
| `gpbo7_cal` | 0 | 0.43 | 0.68 | 0.63 |
| `gpbo7_cal` | 1 | 0.50 | 2.24 | 0.22 |
| `gpbo7_cal` | 2 | 0.42 | 0.68 | 0.62 |
| `gpbo7_cal` | 3 | 0.30 | 0.98 | 0.30 |
| `bofn7` | 0 | 0.25 | 0.35 | 0.72 |
| `bofn7` | 1 | 0.89 | 2.00 | 0.44 |
| `bofn7` | 2 | 0.72 | 0.59 | 1.21 |
| `bofn7` | 3 | 0.49 | 0.73 | 0.66 |

Two draws of one seed can differ by a factor of 2: the full-year `bofn7` run's own first 240 days cost 0.52 CPU-h against 0.25 for stage 0's day-240 run of seed 0 (`gpbo7_cal`: 0.27 against 0.43), on other CPUs and on trajectories that parted by day 160.

The pilot's costly seeds are not costly in proportion under the new code (seed 1: x0.22 for `gpbo7_cal`, x0.44 for `bofn7`), so scaling seed 0's ratio to the pilot's mean, as the price does, leans high rather than low.

## 3. What the two runs did (a fault check, not a ranking)

| Run | New alloys tested | B | R | Reached T90 | Days to T90 | $k to T90 | Peak address space, MB |
|---|---|---|---|---|---|---|---|
| `vertical_gpbo7_cal_s0` | 404 | 0.825 | 0.817 | yes | 282 | 734 | 4887.8 |
| `vertical_bofn7_s0` | 395 | 0.821 | 0.756 | yes | 294 | 744 | 2731.1 |

Both reached the year's end with no error and under their address-space caps (8 GB).

## 4. Fit against search in a `gpbo7_cal` decision (SAASBO's basis)

From the run's aluminum decision log (artifact `stage0-vertical_gpbo7_cal_s0`, not in git): 256 decisions, 0.49 h of model fits in 1.39 h of decisions (35%); after day 240, 0.42 of 1.25 h. A porosity refit (NUTS, about 460 rows) took about 127 s. SAASBO fits all four models that way, so with the cut in place its fits could cost up to about four times `gpbo7_cal`'s, and its searches more than `gpbo7_cal`'s: priced at 2.5 times `gpbo7_cal` (1.6, the conventional lab's measured ratio, to 4), an estimate until stage 2's first wave measures it.

## 5. The price of an automated year (CPU-h a run)

| Planner | Stage 0, seed 0 | The pilot, seed 0 | Ratio | The pilot's mean (8 seeds) [90 %] | **Price** | Range of the mean | A run, high end |
|---|---|---|---|---|---|---|---|
| `gpbo7_cal` | 1.82 | 25.81 | 0.070 | 35.8 [25.3, 46.2] | **2.5** | 1.8 to 4.1 | 5.3 |
| `bofn7` | 8.89 | 12.54 | 0.709 | 23.9 [16.1, 31.7] | **16.9** | 8.9 to 28.1 | 37.0 |

Before this check (`costs_s0.md` of 2026-12-31 10:40 UTC) the prices were 11.3 (6.4 to 20.3) for `gpbo7_cal` and 16.8 (7.6 to 25.2) for `bofn7`. **`gpbo7_cal`'s old range lay wholly above both this seed's measured year and the new price**: its low end assumed the speed cut leaves about 0.17 of the late days' CPU, a ratio across seeds; this seed's own late days came out at about 0.06. `bofn7`'s price stands: seed 0 is a cheap seed (8.9 against the pilot's 12.5 for it), and scaled to the pilot's mean it lands where the extrapolation did.

