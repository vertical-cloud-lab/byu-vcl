# Issue 591: planners that optimize their acquisition

The twin's Bayesian-optimization planners used to pick their next alloy from a random list:

- `gpbo` and `saasbo` took the best of 384 designs from `pool`;
- `bofn3` and `pkgfn3` took at most 384 from the random stream of simulated compositions;
- process settings came from 64 or 128 random tries.

This directory checks the replacements. They are new, separately named planners, so finished rows reproduce:

- `gpbo_ga`, `saasbo_ga` ([`twin/opt/gpbo_ga.py`](../../../../twin/opt/gpbo_ga.py));
- `bofn3_ga`, `pkgfn3_ga` ([`twin/opt/net_ga.py`](../../../../twin/opt/net_ga.py)).

Both are built on [`twin/opt/acqopt.py`](../../../../twin/opt/acqopt.py). Everything is simulated.

## What the search is

- **Variables.** One variable per element (an absent element is an exact 0 in its own variable, never a slot) plus
  every process setting: 23 for aluminum, 14 for copper. The base metal is the remainder, so amounts sum to 100%
  exactly.
- **Limits, all checked exactly** (`Domain.check_exact`, in `Fraction` arithmetic):
  - bounds;
  - the 0.05 wt% floor on an element that is present;
  - the number of elements (2–8 aluminum, 1–6 copper), which `Space.check` never checked;
  - the linear caps (minimum base metal; Mg+Zn+Li, Cu+Mg, Sc+Zr);
  - copper's conditional rules.

  Every pick is also put on the lab's 0.001 wt% grid (`Domain.to_grid`; `Campaign.design_id` rounds compositions to
  three decimals), with every limit still exact.
- **Space-filling and starting points** are uniform on the constrained region (`Domain.sample_uniform`): k uniform in
  the element range, which elements uniform, amounts uniform on the polytope by rejection. They are not drawn and
  then scaled down, which biases samples (facebook/Ax 903).
- **The GA** (pymoo 0.6.2) works on the whole vector. Crossover swaps elements and blends amounts. Mutation adds,
  drops or swaps an element and moves amounts and settings. Limits are handled by feasibility ranking (an invalid
  design is ranked by how far it breaks the limits, never scaled into range). The GA is seeded with the best results
  so far and the soundest parts, plus a uniform sample. It returns the exact design it scored.
- **The gradient polish.** Once the GA has chosen the elements, BoTorch's `optimize_acqf` (L-BFGS-B or SLSQP)
  polishes the amounts and settings. It works on the convex piece that holds the GA's design: absent elements fixed
  at 0, the caps and copper's active rule sides as linear constraints, several restarts, the acquisition in log form
  (`_log_ei_helper`). A polished design is kept only if it scores higher and still meets every limit exactly.
- **What each planner maximizes:**
  - GP-BO and SAASBO: log EI per dollar, the old acquisition in log form.
  - The networks, for new designs: the value `_cands_new` ranks them by, network EI × chance of usable powder per
    bottleneck-hour. The CALPHAD features come from a GP emulator inside the GA, and the 16 best designs go to the
    real (charged) calculation.
  - Their settings searches: polished by gradients from the old trials.

## Files

| File | What |
|---|---|
| `snap.py` | Runs a planner in the twin and saves its decision points: the fitted posterior, the designs in flight, the data, the cost line, the old list and picks (`<campaign>_<lab>_<policy>_s<seed>_dNNNN.pkl.xz`, every second fresh decision), and the run's row at the end |
| `study.py` | The fixed-model study: at each saved decision point, the same acquisition maximized by the old list, a 65,536-design list, the GA, GA + polish, and gradients alone without the element limit, five repeats each. `study.jsonl` (one row per method and repeat), `study.md`, `study_methods.png`, `study_points.png`, `logs/` (every generation's population, values and violations for repeat 0) |
| `paired.py` | Short paired campaigns, old search against new (a check: one seed a pair). `paired/` |
| `snaps/` | The decision points the study used |

## How to remake

From `vertical-lab/`, with the round 6 requirements (`out/twin6/requirements.txt`) and pymoo 0.6.2:

```bash
# decision points (each run is deterministic on one CPU model; these were made on an AMD EPYC 7763)
TWIN6_OUT=/tmp/t6 python out/twin6/checks/acqopt591/snap.py vertical gpbo 0 730 2 /tmp/snaps     # stopped at day 308
TWIN6_OUT=/tmp/t6 python out/twin6/checks/acqopt591/snap.py vertical gpbo 1 365 2 /tmp/snaps     # stopped at day 285
TWIN6_OUT=/tmp/t6 python out/twin6/checks/acqopt591/snap.py vertical saasbo 0 365 2 /tmp/snaps   # stopped at day 245
# the study (six decision points a run, evenly spaced over those with at least six results that differ)
python out/twin6/checks/acqopt591/study.py run /tmp/snaps --per-run 6 --reps 5
python out/twin6/checks/acqopt591/study.py report
# paired campaigns: rows of bench6.simulate, then the comparison
python -m twin.bench6 one conventional external gpbo_ga generous 0 r6c=true     # TWIN6_DAYS=730
python out/twin6/checks/acqopt591/paired.py OLD_ROW NEW_ROW [...]
```

With `TWIN_ACQOPT_LOG=<dir>`, the new planners log every decision under `<dir>/<campaign>_<policy>_s<seed>/`:

- GP-BO and SAASBO, per decision: the data, the fitted posterior, the cost line, the GA's seeds, each generation's
  best, median and number of valid designs, the polish restarts, the picks, the seeds, the versions and the timings.
- The networks, per GA run: the generations, the finalists and their values.
- `TWIN_ACQOPT_LOG_FULL=1` adds every generation's whole population.
