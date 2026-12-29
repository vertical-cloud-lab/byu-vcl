# The uniform sampler against the old `Space.sample` (issue 592)

Made by `python -m twin.uniform6 compare` (twin/uniform6.py). 20,000 designs from each sampler and campaign, seed 0. The new sampler is the random-search arms' (`random6`, `sobol6`); the old one is what every planner's candidate list draws from and what `random6_old` uses. Everything is simulated.

## flaime_al (Al base)

Elements present: new 2-8 (FLAIME's ternary to 9-component subsystems (DAL consolidation-2, flaime-genesis-proposal.tex, Activity 1); a real constraint (Sterling, issue 591)); old `k_range` 2-8. The new sampler accepted 51.0% of its draws.

| | new (uniform) | old (`Space.sample`) |
|---|---|---|
| mean elements present | 6.30 | 4.99 |
| mean total solute, wt% | 8.59 | 7.78 |
| designs exactly on a cap or rule plane | 0.0% | 15.2% |
| ... on Al at its minimum (85 %) | 0.0% | 10.3% |
| ... on Cu + Mg = 5 | 0.0% | 3.4% |
| ... on Mg + Zn + Li = 10 | 0.0% | 0.7% |
| ... on Sc + Zr = 1.5 | 0.0% | 0.8% |
| old designs outside the new limits | | 0.0% |

Elements present, share of designs:

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| new | 0.0% | 0.7% | 2.4% | 7.8% | 15.9% | 23.8% | 26.9% | 22.4% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| old | 0.0% | 14.2% | 14.5% | 14.1% | 14.2% | 14.6% | 14.9% | 13.5% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

Each element: how often present, its mean amount when present (wt%), and the two-sample Kolmogorov-Smirnov distance between the samplers' amounts (0: the same distribution, 1: disjoint):

| element | bound | present, new | present, old | mean if present, new | mean if present, old | KS |
|---|---|---|---|---|---|---|
| Mn | 5 | 41.2% | 32.4% | 2.392 | 2.436 | 0.088 |
| Cr | 3 | 43.4% | 33.6% | 1.465 | 1.476 | 0.098 |
| Zr | 1 | 43.5% | 33.1% | 0.513 | 0.514 | 0.104 |
| Mg | 5 | 36.9% | 33.4% | 2.145 | 2.307 | 0.034 |
| Si | 12 | 34.0% | 33.0% | 4.556 | 5.517 | 0.047 |
| Cu | 4 | 38.6% | 32.8% | 1.834 | 1.861 | 0.059 |
| Ti | 0.5 | 45.3% | 33.4% | 0.273 | 0.271 | 0.120 |
| Fe | 0.5 | 44.8% | 33.8% | 0.273 | 0.271 | 0.110 |
| Ni | 0.5 | 45.0% | 33.6% | 0.274 | 0.268 | 0.114 |
| Ce | 6 | 41.3% | 33.6% | 2.856 | 2.924 | 0.077 |
| Sc | 0.8 | 44.0% | 33.0% | 0.414 | 0.416 | 0.110 |
| Li | 2 | 43.6% | 33.7% | 1.012 | 1.004 | 0.099 |
| Er | 0.5 | 44.4% | 33.3% | 0.272 | 0.271 | 0.111 |
| Zn | 8 | 38.9% | 33.6% | 3.525 | 3.815 | 0.054 |
| Sn | 0.1 | 45.1% | 32.8% | 0.075 | 0.075 | 0.122 |
| total solute | | | | | | 0.149 |
| elements present | | | | | | 0.319 |

## onr_cu (Cu base)

Elements present: new 1-8 (no cap: the ONR proposal searches all eight elements (DAL PR 117, Table tab:space) and sets none (Sterling, issue 591); at least one alloying element); old `k_range` 1-6. The new sampler accepted 43.3% of its draws.

| | new (uniform) | old (`Space.sample`) |
|---|---|---|
| mean elements present | 3.60 | 3.08 |
| mean total solute, wt% | 10.64 | 10.72 |
| designs exactly on a cap or rule plane | 0.0% | 29.2% |
| ... on Cu at its minimum (65 %) | 0.0% | 1.8% |
| ... on Fe = 2.3 (below 1.5 % Al) | 0.0% | 13.0% |
| ... on Ni = Fe (above 7 % Al) | 0.0% | 2.9% |
| ... on Si = 0.1 (without Nb) | 0.0% | 14.2% |
| old designs outside the new limits | | 0.0% |

Elements present, share of designs:

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| new | 5.9% | 16.6% | 26.2% | 25.6% | 16.5% | 7.1% | 1.8% | 0.2% |
| old | 19.1% | 20.1% | 22.2% | 19.0% | 11.7% | 7.9% | 0.0% | 0.0% |

Each element: how often present, its mean amount when present (wt%), and the two-sample Kolmogorov-Smirnov distance between the samplers' amounts (0: the same distribution, 1: disjoint):

| element | bound | present, new | present, old | mean if present, new | mean if present, old | KS |
|---|---|---|---|---|---|---|
| Ni | 30 | 51.0% | 46.3% | 14.780 | 14.107 | 0.065 |
| Al | 9.5 | 33.1% | 43.5% | 2.707 | 4.724 | 0.219 |
| Fe | 4.5 | 36.9% | 44.0% | 1.483 | 1.950 | 0.167 |
| Mn | 4 | 50.4% | 43.4% | 2.003 | 2.012 | 0.070 |
| Cr | 0.7 | 46.7% | 29.4% | 0.378 | 0.376 | 0.172 |
| Si | 0.5 | 32.6% | 29.1% | 0.257 | 0.177 | 0.147 |
| Nb | 0.8 | 58.9% | 28.6% | 0.424 | 0.424 | 0.303 |
| Ti | 0.5 | 50.1% | 43.4% | 0.274 | 0.275 | 0.067 |
| total solute | | | | | | 0.068 |
| elements present | | | | | | 0.167 |

