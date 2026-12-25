# gpbo7's acquisition search at equal wall time (issue 591, round 8)

Frozen decision points of the paired gpbo7 run (automated lab, seed 0, aluminum), rebuilt from its trace (`frozen.py`); models and acquisition as round 7's `search_budget.py` built them (cost held at $1000). Log acquisition: exact, on the 0.001 wt% grid. True utility: the twin's truth for seed 0 at the design's own settings (`oracle.true_utility`), mean of 8 noise draws. One thread each, `twin/` at commit e218c76. Everything is simulated.

| Point | Rows: strength, porosity | Designs tested | Lots (failed) | In flight | Best measured utility |
|---|---|---|---|---|---|
| day 214.292, rebuilt / decision log | 13, 31 / 13, 31 | 13 / 13 | 65 (24) / 65 (24) | 14 / 14 | 0.7285 / 0.7285 |
| day 270.458, rebuilt / decision log | 88, 148 / 88, 148 | 88 / 88 | 178 (25) / 178 (25) | 30 / 30 | 0.8674 / 0.8674 |

## Day 214.292

A's mean time 10.2 s sets B's and C's budgets (calibrated on A's first two seeds; the machine was shared, so seconds vary by up to 2x between seeds).

| Search | Log acq. mean (min, max) | Spread | Polish gain | s / search (min-max) | True utility mean (min-max), > 0 | Element sets |
|---|---|---|---|---|---|---|
| gpbo7 now: GA 64 x 25, polish 1 start x 40 | -10.694 (-10.762, -10.659) | 0.103 | +0.094 | 1.5 (1.3-1.8) | 0.000 (0.000-0.000), 0/8 | 4 |
| GA 64 x 50, polish 1 start x 40 | -10.669 (-10.692, -10.650) | 0.043 | +0.021 | 2.0 (1.6-2.4) | 0.000 (0.000-0.000), 0/8 | 2 |
| best of 2 GAs (64 x 25), polish 1 start x 40 | -10.689 (-10.736, -10.676) | 0.060 | +0.068 | 1.2 (1.1-1.6) | 0.000 (0.000-0.000), 0/8 | 3 |
| GA 64 x 100, polish 1 start x 40 | -10.662 (-10.693, -10.642) | 0.051 | +0.009 | 2.7 (2.1-3.3) | 0.000 (0.000-0.000), 0/8 | 1 |
| best of 2 GAs (64 x 50), polish 1 start x 40 | -10.660 (-10.677, -10.640) | 0.037 | +0.019 | 1.8 (1.6-2.0) | 0.000 (0.000-0.000), 0/8 | 2 |
| A: GA 64 x 25, polish 4 x (1 + 3) x 150 | -10.715 (-10.757, -10.661) | 0.096 | +0.073 | 13.7 (8.5-18.1) | 0.000 (0.000-0.000), 0/8 | 4 |
| B1: one GA (64 x 560), polish of the best (1 + 3) x 150 | -10.655 (-10.662, -10.642) | 0.020 | +0.000 | 15.2 (11.4-16.7) | 0.000 (0.000-0.000), 0/8 | 1 |
| B2: best of 2 GAs (64 x 280), polish of the best (1 + 3) x 150 | -10.652 (-10.667, -10.642) | 0.025 | +0.000 | 13.4 (8.5-16.6) | 0.000 (0.000-0.000), 0/8 | 1 |
| B3: best of 3 GAs (64 x 187), polish of the best (1 + 3) x 150 | -10.654 (-10.661, -10.642) | 0.019 | +0.002 | 14.1 (9.7-16.8) | 0.000 (0.000-0.000), 0/8 | 1 |
| C: MixedVariableGA 64 x 10, polish 4 x (1 + 3) x 150 | -10.915 (-11.299, -10.699) | 0.601 | +1.196 | 14.7 (7.6-19.8) | 0.000 (0.000-0.000), 0/8 | 7 |
| GA 64 x 25, no polish | -10.788 (-10.850, -10.723) | 0.126 | -0.000 | 0.6 (0.5-0.8) | 0.000 (0.000-0.000), 0/8 | 4 |
| GA 64 x 50, no polish (gpbo7 from round 8) | -10.691 (-10.730, -10.671) | 0.058 | -0.000 | 1.1 (0.9-1.4) | 0.000 (0.000-0.000), 0/8 | 2 |
| GA 64 x 75, no polish | -10.678 (-10.709, -10.660) | 0.048 | -0.000 | 1.6 (1.3-1.8) | 0.000 (0.000-0.000), 0/8 | 2 |
| GA 64 x 100, no polish | -10.671 (-10.705, -10.660) | 0.045 | -0.000 | 2.1 (1.8-2.4) | 0.000 (0.000-0.000), 0/8 | 1 |

Every pick at this point is infeasible in the truth (density below the bar): true utility 0 for every search and seed.

## Day 270.458

A's mean time 13.7 s sets B's and C's budgets (calibrated on A's first two seeds; the machine was shared, so seconds vary by up to 2x between seeds).

| Search | Log acq. mean (min, max) | Spread | Polish gain | s / search (min-max) | True utility mean (min-max), > 0 | Element sets |
|---|---|---|---|---|---|---|
| gpbo7 now: GA 64 x 25, polish 1 start x 40 | -12.241 (-12.600, -11.537) | 1.062 | +0.327 | 2.4 (1.4-2.9) | 0.319 (0.000-0.728), 4/8 | 6 |
| GA 64 x 50, polish 1 start x 40 | -11.602 (-12.233, -10.752) | 1.481 | +0.301 | 3.4 (2.6-4.0) | 0.426 (0.000-0.770), 5/8 | 4 |
| best of 2 GAs (64 x 25), polish 1 start x 40 | -11.948 (-12.197, -10.933) | 1.264 | +0.286 | 3.0 (2.5-4.0) | 0.617 (0.000-0.771), 7/8 | 4 |
| GA 64 x 100, polish 1 start x 40 | -11.353 (-12.036, -10.721) | 1.315 | +0.052 | 5.3 (3.7-6.2) | 0.357 (0.000-0.774), 4/8 | 4 |
| best of 2 GAs (64 x 50), polish 1 start x 40 | -11.375 (-12.093, -10.844) | 1.249 | +0.423 | 5.1 (4.2-6.4) | 0.368 (0.000-0.775), 4/8 | 5 |
| A: GA 64 x 25, polish 4 x (1 + 3) x 150 | -12.102 (-12.608, -11.348) | 1.260 | +0.466 | 16.2 (7.8-24.5) | 0.366 (0.000-0.749), 4/8 | 7 |
| B1: one GA (64 x 271), polish of the best (1 + 3) x 150 | -11.226 (-12.028, -10.724) | 1.304 | -0.002 | 15.7 (12.0-19.7) | 0.445 (0.000-0.772), 5/8 | 4 |
| B2: best of 2 GAs (64 x 136), polish of the best (1 + 3) x 150 | -10.968 (-11.498, -10.724) | 0.774 | -0.000 | 16.0 (11.2-19.0) | 0.565 (0.000-0.771), 6/8 | 3 |
| B3: best of 3 GAs (64 x 90), polish of the best (1 + 3) x 150 | -11.310 (-12.034, -10.773) | 1.261 | +0.000 | 14.7 (11.3-20.0) | 0.432 (0.000-0.770), 5/8 | 3 |
| C: MixedVariableGA 64 x 15, polish 4 x (1 + 3) x 150 | -12.306 (-12.843, -11.072) | 1.770 | +1.165 | 13.1 (9.8-16.2) | 0.432 (0.000-0.773), 6/8 | 8 |
| GA 64 x 25, no polish | -12.569 (-13.136, -12.160) | 0.975 | -0.000 | 1.3 (1.1-1.5) | 0.357 (0.000-0.731), 4/8 | 6 |
| GA 64 x 50, no polish (gpbo7 from round 8) | -11.903 (-12.765, -10.809) | 1.956 | -0.000 | 2.6 (2.2-2.9) | 0.415 (0.000-0.760), 5/8 | 4 |
| GA 64 x 75, no polish | -11.675 (-12.625, -10.732) | 1.894 | +0.000 | 3.6 (3.2-3.9) | 0.515 (0.000-0.766), 6/8 | 4 |
| GA 64 x 100, no polish | -11.407 (-12.076, -10.739) | 1.337 | -0.002 | 5.0 (4.6-5.5) | 0.353 (0.000-0.768), 4/8 | 4 |

Per seed, log acquisition / true utility:

| Search | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | seed 5 | seed 6 | seed 7 |
|---|---|---|---|---|---|---|---|---|
| cur | -11.54 / 0.00 | -12.41 / 0.48 | -12.39 / 0.00 | -12.60 / 0.69 | -12.12 / 0.73 | -12.39 / 0.00 | -12.43 / 0.65 | -12.05 / 0.00 |
| G50 | -11.45 / 0.00 | -12.23 / 0.73 | -12.01 / 0.00 | -11.17 / 0.68 | -12.04 / 0.00 | -10.75 / 0.77 | -11.27 / 0.66 | -11.90 / 0.56 |
| K2x25 | -11.72 / 0.00 | -12.16 / 0.74 | -12.10 / 0.76 | -12.20 / 0.60 | -12.13 / 0.72 | -12.20 / 0.60 | -10.93 / 0.77 | -12.16 / 0.74 |
| G100 | -11.43 / 0.00 | -12.04 / 0.00 | -11.49 / 0.00 | -11.27 / 0.65 | -10.85 / 0.77 | -10.72 / 0.77 | -11.14 / 0.67 | -11.89 / 0.00 |
| K2x50 | -11.45 / 0.65 | -11.01 / 0.00 | -12.02 / 0.00 | -11.60 / 0.00 | -11.08 / 0.00 | -10.90 / 0.76 | -10.84 / 0.77 | -12.09 / 0.76 |
| A | -11.54 / 0.00 | -12.18 / 0.73 | -12.40 / 0.00 | -12.61 / 0.00 | -12.28 / 0.75 | -12.44 / 0.00 | -12.03 / 0.75 | -11.35 / 0.70 |
| B1 | -11.43 / 0.00 | -12.03 / 0.00 | -11.50 / 0.00 | -11.13 / 0.68 | -10.72 / 0.77 | -10.73 / 0.77 | -11.13 / 0.67 | -11.13 / 0.67 |
| B2 | -11.45 / 0.00 | -10.72 / 0.77 | -11.13 / 0.67 | -11.50 / 0.00 | -10.73 / 0.77 | -10.73 / 0.77 | -10.72 / 0.77 | -10.75 / 0.77 |
| B3 | -11.14 / 0.67 | -11.60 / 0.00 | -11.17 / 0.66 | -11.13 / 0.68 | -10.77 / 0.77 | -11.13 / 0.67 | -11.50 / 0.00 | -12.03 / 0.00 |
| C | -11.07 / 0.77 | -12.37 / 0.76 | -12.84 / 0.00 | -12.36 / 0.73 | -12.46 / 0.35 | -12.46 / 0.60 | -12.46 / 0.24 | -12.43 / 0.00 |
| G25np | -12.16 / 0.00 | -12.63 / 0.72 | -12.79 / 0.00 | -13.14 / 0.00 | -12.29 / 0.73 | -12.63 / 0.00 | -12.69 / 0.72 | -12.21 / 0.68 |
| G50np | -11.61 / 0.00 | -12.34 / 0.69 | -12.10 / 0.00 | -12.77 / 0.67 | -12.09 / 0.00 | -10.81 / 0.76 | -11.57 / 0.64 | -11.95 / 0.55 |
| G75np | -11.49 / 0.00 | -12.24 / 0.73 | -11.59 / 0.00 | -12.62 / 0.68 | -11.66 / 0.73 | -10.73 / 0.77 | -11.15 / 0.67 | -11.90 / 0.56 |
| G100np | -11.45 / 0.00 | -12.08 / 0.00 | -11.53 / 0.00 | -11.49 / 0.63 | -10.93 / 0.76 | -10.74 / 0.77 | -11.14 / 0.67 | -11.90 / 0.00 |

All 112 searches pooled (Spearman 0.39, p = 3e-05):

| Log acquisition of the pick | Picks | True utility mean | Share above 0 |
|---|---|---|---|
| -10.8 < value <= 0 | 12 | 0.769 | 1.00 |
| -11.2 < value <= -10.8 | 21 | 0.640 | 0.90 |
| -11.6 < value <= -11.2 | 21 | 0.187 | 0.29 |
| -12.2 < value <= -11.6 | 30 | 0.318 | 0.47 |
| value <= -12.2 | 28 | 0.415 | 0.64 |

## Profile: one search at day 270.458, gpbo7 as it is

cProfile: 4.1 s profiled; the same search unprofiled, timed by wrappers: 2.7 s (1659 acquisition evaluations; 56 baseline and 23 pending designs kept).

| Part | Share, cProfile | Share, wall timers |
|---|---|---|
| GA (all) | 0.443 | 0.492 |
| GA's acquisition evaluations | 0.339 | 0.412 |
| polish (all) | 0.543 | 0.500 |
| qLogNEI forward (GA + polish) | 0.651 | 0.655 |
|   of which the joint posterior (baseline + pending + candidate) | 0.533 | – |
| backward pass (polish) | 0.105 | 0.153 |
| made model (P(made)) | 0.103 | 0.081 |
| cost line | 0.001 | 0.001 |

Forward pass: 41 ms a GA call of 60 designs (0.68 ms a design); 8.1 ms a polish call of one design, plus 4.7 ms backward.

Top functions by cumulative time (cProfile):

| Cumulative s | Share | Own s | Calls | Function |
|---|---|---|---|---|
| 4.05 | 1.000 | 0.00 | 1 | `twin/opt/acqopt.py:1066(optimize)` |
| 3.07 | 0.757 | 0.01 | 112 | `twin/opt/bo7.py:554(torch_unit)` |
| 2.96 | 0.731 | 0.00 | 869 | `torch/nn/modules/module.py:1783(_wrapped_call_impl)` |
| 2.96 | 0.731 | 0.00 | 869 | `torch/nn/modules/module.py:1791(_call_impl)` |
| 2.64 | 0.651 | 0.00 | 112 | `botorch/utils/transforms.py:396(decorated)` |
| 2.64 | 0.651 | 0.00 | 112 | `botorch/utils/transforms.py:279(decorated)` |
| 2.64 | 0.651 | 0.00 | 112 | `botorch/acquisition/monte_carlo.py:268(forward)` |
| 2.59 | 0.640 | 0.00 | 112 | `botorch/acquisition/monte_carlo.py:292(_non_reduced_forward)` |
| 2.53 | 0.624 | 0.01 | 112 | `botorch/acquisition/logei.py:527(_get_samples_and_objectives)` |
| 2.20 | 0.543 | 0.00 | 1 | `twin/opt/acqopt.py:1019(polish)` |
| 2.17 | 0.534 | 0.00 | 1 | `botorch/optim/optimize.py:618(optimize_acqf)` |
| 2.17 | 0.534 | 0.00 | 1 | `botorch/optim/optimize.py:824(_optimize_acqf)` |
| 2.17 | 0.534 | 0.00 | 1 | `botorch/optim/optimize.py:364(_optimize_acqf_batch)` |
| 2.17 | 0.534 | 0.00 | 1 | `botorch/optim/optimize.py:418(_optimize_batch_candidates)` |
| 2.17 | 0.534 | 0.00 | 1 | `botorch/generation/gen.py:62(gen_candidates_scipy)` |
| 2.16 | 0.533 | 0.00 | 112 | `botorch/models/gpytorch.py:786(posterior)` |
| 2.15 | 0.529 | 0.00 | 1 | `botorch/optim/utils/timeout.py:20(minimize_with_timeout)` |
| 2.14 | 0.529 | 0.00 | 1 | `scipy/optimize/_minimize.py:54(minimize)` |
| 2.14 | 0.529 | 0.00 | 1 | `scipy/optimize/_slsqp_py.py:220(_minimize_slsqp)` |
| 2.12 | 0.523 | 0.00 | 85 | `scipy/optimize/_differentiable_functions.py:360(_update_fun)` |
| 2.12 | 0.523 | 0.00 | 84 | `scipy/_lib/_util.py:541(__call__)` |
| 2.12 | 0.523 | 0.01 | 125 | `scipy/optimize/_optimize.py:71(_compute_if_needed)` |
| 2.12 | 0.522 | 0.00 | 84 | `scipy/optimize/_optimize.py:78(__call__)` |
| 2.10 | 0.519 | 0.00 | 84 | `botorch/generation/gen.py:412(f_np_wrapper)` |
| 2.10 | 0.518 | 0.00 | 84 | `scipy/optimize/_differentiable_functions.py:391(fun)` |

Top functions by own time:

| Own s | Share | Calls | Function |
|---|---|---|---|
| 0.40 | 0.097 | 84 | `~:0(<method 'run_backward' of 'torch._C._EngineBase' objects>)` |
| 0.32 | 0.078 | 1568 | `~:0(<method 'matmul' of 'torch._C.TensorBase' objects>)` |
| 0.23 | 0.058 | 19768 | `torch/_refs/__init__.py:393(_broadcast_shapes)` |
| 0.14 | 0.033 | 448 | `gpytorch/models/exact_prediction_strategies.py:414(exact_predictive_covar)` |
| 0.10 | 0.025 | 493112 | `~:0(<built-in method builtins.isinstance>)` |
| 0.07 | 0.018 | 2915 | `~:0(<built-in method torch.cat>)` |
| 0.06 | 0.014 | 1008 | `gpytorch/kernels/kernel.py:26(sq_dist)` |
| 0.06 | 0.014 | 843 | `~:0(<method 'reshape' of 'torch._C.TensorBase' objects>)` |
| 0.05 | 0.013 | 2240 | `~:0(<method 'div' of 'torch._C.TensorBase' objects>)` |
| 0.05 | 0.012 | 1120 | `~:0(<method 'div_' of 'torch._C.TensorBase' objects>)` |

<!-- notes: hand-written below this line; kept when the report is written again -->

## Notes

- **The rebuild matches the run.** `frozen_point` gives the decision log's counts exactly at both points (rows,
  designs tested, lots and failed lots, designs in flight, best measured utility). The rebuilt acquisition scores the
  run's own first pick at log NEI −4.26 against −4.16 logged (day 270) and −3.80 against −3.49 (day 214): the run's
  models had been conditioned since their last refit, and its sampler seed differed. Rebuilding twice gives the same
  value to the last digit.
- **The restored polish buys nothing.** A runs the same GA as gpbo7 now and then polishes 4 element sets from 4 starts
  each for 150 iterations: −12.10 against −12.24 at day 270, −10.72 against −10.69 at day 214, at 7–9 times the time.
  From the same start, the batched 4-start SLSQP ends no better than the single 40-iteration start.
- **Generations are the lever.** Day 270: −12.24 (25 generations), −11.60 (50), −11.35 (100), −11.23 (271). The
  polish adds +0.33 after 25 generations, +0.05 after 100 and nothing after 136 or more. Two GAs of 50 generations
  equal one of 100 (−11.38 against −11.35). At A's time, two GAs of 136 generations (B2) did best: −10.97, spread
  0.77, 5 of 8 seeds at the same design (−10.72 to −10.75: Al, 3.84 Mn, 0.5 Fe, 0.74 Zr, 0.1 Sn). MixedVariableGA was
  last at both points.
- **The spread changes the true utility at day 270, not at day 214.** At day 214 every pick of every search is
  below the density bar in the truth (0). At day 270, the 27 picks scoring above −11.2 were feasible in 25 cases, mean
  0.68. All 10 above −10.8 scored 0.77, just under T1 (0.772). The 53 picks below −11.2 were feasible in 25 cases,
  mean 0.31. Method means (0.32 for gpbo7 now, 0.57 for B2) are within noise at 8 seeds. The 8 noise draws moved a
  pick's true utility by less than 1e-4.
- **Not tested:** the planner's GA seeds (best designs so far) and its distance rule, as in round 7. The cost line is
  held at $1000. Seconds are on a shared 4-core runner (load 3–5), so a seed's time varies up to 2×.
- Run as `search8.py point DAY --seeds 0-7`, `extra DAY --methods G50,G100,B1` and `--methods K2x25,K2x50`, and
  `profile 270.4583`, with `--twin` pointing at `git archive e218c76 twin`, then `report`.
