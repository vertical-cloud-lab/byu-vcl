# PR 606 plan, section 8's model checks, tried on the pilot's saved data

The plan's stage 0 starts with the method checks. This tries two of them on the pilot's saved data, so stage 0 starts
from working code with baseline numbers. Nothing was launched. Everything is simulated.

- [`checks606.py`](checks606.py) → [`rows/`](rows/) (one file a run), [`checks606.json`](checks606.json) and
  [`checks606_tables.md`](checks606_tables.md). The run log is in [`logs/`](logs/).
- **What is checked.** Every finished pilot run is checked at days 120, 240 and 365: 306 run-dates. The other 51, all
  at day 120, had fewer than 3 alloys. The recommendation's four quantity models are fitted as the recorded rule fits
  them, and part 2's crack model is fitted beside them.
- **How each build is held out**, in closed form at the fitted hyperparameters:
  - leave-one-out (LOO), each build predicted from all the others;
  - leave-one-alloy-out, every build of an alloy predicted from the other alloys. This is the case a recommendation
    faces.
- **Checked against brute force:** the closed form matches a direct computation to about 1e-15.
- **What each prediction is scored against:**
  - the lab's own reading, which a real lab can do;
  - for porosity and cracks, also the build's true value. This separates the model's error at a new alloy from the
    reading's. The truth is read only to score.
- **Cost:** 0.85 CPU-h of fitting for all 306 run-dates, and 11 CPU s for the checks themselves.

## What it shows

**Against the lab's readings, every model's stated uncertainty is about right by day 365.** Its 90 % intervals hold
0.88–0.95 of held-out readings, for each quantity, in both labs, whether one build or a whole alloy is held out. Early
in the year they are too wide: 0.96–0.98 at day 120, when the models have 5–12 rows.

**Against the truth, the crack model is confidently wrong, and grows more so as data accumulate.** The true crack
density lies inside its 90 % interval for an unseen alloy in only these shares of builds:

| Lab | Day | Recorded crack model: inside the 90 % interval | mean z (truth above the prediction if > 0) | Part 2's crack model: inside | mean z |
|---|---|---|---|---|---|
| automated | 120 | 0.82 | +0.60 | 0.95 | +0.01 |
| automated | 240 | 0.72 | +1.03 | 0.86 | +0.27 |
| automated | 365 | **0.51** | **+1.82** | 0.83 | +0.41 |
| conventional | 120 | 0.85 | +0.55 | 0.93 | +0.08 |
| conventional | 240 | 0.77 | +0.89 | 0.88 | +0.21 |
| conventional | 365 | 0.75 | +0.90 | 0.86 | +0.26 |

The model learns from readings that miss sparse cracks (part 2, section 2), so it predicts fewer cracks than there
are. More data narrows its interval around the wrong value: the reading's bias, not the model's form, is the
problem. Part 2's model, the nine cubes' mean with its known variance, removes most of the bias. What remains is
likely the sections that read 0: a mean of readings that miss cracks still reads low.

**Porosity is close.** Inside its interval: 0.90 in the conventional lab at day 365, 0.77 in the automated lab (mean
z +0.66). The reading's small bias on the log scale (part 2, section 2) shows once about 460 builds have shrunk the
model's own uncertainty.

**One build or a whole alloy held out gives nearly the same answer here.** By day 365 the automated lab has 1.06
builds an alloy, so the two checks differ only for the few alloys with repeats. The benchmark's confirmations add
repeats, and the leave-one-alloy-out check is the one to report.

**The feature importances are physically sensible, and nearly the same in both labs** (inverse ARD lengthscales at day 365;
[`checks606_tables.md`](checks606_tables.md)):

| Model | Top inputs |
|---|---|
| crack density | Si first, then Cu, Ce and Mg |
| porosity | laser power, scan speed and hatch spacing, then layer thickness; Zn ranks third in the automated lab and `pour_mbar` fourth in the conventional lab |
| yield strength | Sc, Mn, Cu, Si |
| elongation | Mn, then Cu, Si and Cr |

![held-out calibration](fig_checks_calibration606.png)

![leave-one-alloy-out parity at day 365](fig_checks_parity606.png)

## What it means for the plan

- **Report every model's held-out calibration against the truth, not only against the readings.** The twin can, a
  real lab can't, and it is the check that finds this fault. Against the readings the crack model looks fine.
- **The crack reading's bias is the main thing to fix**, in the lab (more sections, CT) or in the models (part 2's
  nine-cube mean). Putting part 2's model into the planners, not only into the recommendation, needs new campaigns
  (part 2, section 5).
- **Still for stage 0:**
  - the same checks on the planners' own models (`gpbo7_cal`'s fully Bayesian porosity, BOFN's nodes, SAASBO), which
    need each planner's saved state;
  - refitting a sample of folds, to bound the fixed-hyperparameter shortcut;
  - permutation importances on held-out predictions;
  - the acquisition search check.
