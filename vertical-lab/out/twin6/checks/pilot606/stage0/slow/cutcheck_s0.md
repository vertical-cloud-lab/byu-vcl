# Stage 0's cut check: fast606's cuts on against off, one CPU model a pair (simulated)

Written by `cutcheck_s0.py` from the committed rows (`../results/runs/`), 2026-12-31. Each pair ran in one job, so both runs of a pair ran on the same CPU model at the same time, one per physical core (`jobs_s0.py`, `cutcheck`). One seed a planner: a measurement, not an interval. Everything is simulated.

| Planner | Days | CPU model | CPU-h with the cuts / without | Ratio | B: with / without | R: with / without | Tested designs the same, in order | fast606 calls: cut / fell back / BoTorch's path run beside it (first calls and checks) / checked |
|---|---|---|---|---|---|---|---|---|
| `gpbo7` | 365 | INTEL(R) XEON(R) PLATINUM 8573C | 1.49 / 1.28 | 1.16 | 0.8385 / 0.8385 | 0.8025 / 0.8025 | yes (420 / 420) | 0 / 30,736 / 846 / 0 |
| `gpbo7_cal` | 240 | AMD EPYC 7763 64-Core Processor | 0.44 / 0.77 | 0.57 | 0.7564 / 0.7564 | 0.6846 / 0.6846 | yes (52 / 52) | 9,156 / 0 / 252 / 0 |

**By segment** (CPU seconds, with the cuts / without; days as each run's segments fell):

- `gpbo7`: 0-222 / 0-222: 831 / 600; 222-242 / 222-242: 370 / 234; 242-290 / 242-291: 623 / 463; 290-304 / 291-304: 389 / 293; 304-309 / 304-309: 172 / 143; 309-313 / 309-313: 162 / 141; 313-318 / 313-318: 158 / 144; 318-323 / 318-323: 146 / 133; 323-329 / 323-329: 174 / 162; 329-333 / 329-332: 250 / 173; 333-337 / 332-335: 207 / 165; 337-341 / 335-338: 182 / 168; 341-344 / 338-342: 268 / 156; 344-348 / 342-344: 159 / 173; 348-351 / 344-348: 194 / 132; 351-355 / 348-351: 251 / 178; 355-358 / 351-355: 235 / 236; 358-361 / 355-358: 228 / 238; 361-365 / 358-362: 365 / 339; 365-365 / 362-365: 0 / 350
- `gpbo7_cal`: 0-189 / 0-189: 717 / 995; 189-220 / 189-220: 450 / 1058; 220-240 / 220-240: 422 / 727

**Reading.** Within each pair the CPU model is the same, so the runners' differing CPUs do not explain the difference. `gpbo7_cal` (a fully Bayesian porosity model) takes the cut on every call and saves 43% of its CPU to day 240, the pair's length, with the same tested designs, B and R; days 241 to 365, where most of its CPU falls in a year, were not checked. `gpbo7` (MAP models only) never takes it: every call raised inside the cut and fell back to BoTorch's own path, 8 candidates a call instead of the 256 it is scored in without the cuts, so the cut cost it 16% more CPU in this one pair, with the same designs, B and R over the year. The fallback scores 8 candidates a call instead of 256, which can move the last bits, so other runs' picks are not guaranteed to match exactly, only to come from the same method. The same held across stage 0: `gpbo7` and `gpbo7_score` took the cut on 0 calls in every run, `gpbo7_cal` and `saasbo7` on every call (`saasbo7`'s checks sent 20 acquisitions BoTorch's way). Fixed on 2026-12-31: the cut is now given only to acquisitions with a fully Bayesian model (`fast606.has_ensemble`), so `gpbo7` and `gpbo7_score` with `fast=1` run exactly as with `fast=0`. Keep the cuts on for the fully Bayesian planners.

