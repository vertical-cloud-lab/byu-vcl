"""Effect estimate: the copper planners' utility (ref 9.0 on the 30-day rate) vs the score the twin reports
(ref = CuTruth(0)'s CuNi 70/30 long-term rate on the long-term rate). Noise-free measurements, so any difference
is the objective, not noise."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np
from scipy.stats import spearmanr
from twin import oracle as O, campaign as C, policies as P1
from twin.instruments.corrosion import _r30

camp = O._camp("onr_cu")
sp, t = camp.space, camp.truth
ref = camp._cu_ref_rate()
rng = np.random.default_rng(0)
base = dict(P1.CU_PROC)
designs = sp.sample(600, seed=1, kind="sobol")
rows = []
for d in designs:
    comp = sp.composition(d)
    TL = t.thermo(comp)["liquidus_C"]
    p = dict(d); p.update(base)
    run = t.atomize(comp, {k: p[k] for k in ("superheat_K", "pour_mbar", "amplitude")}, TL, rng)
    lot = dict(composition=run["composition"], oxygen_ppm=run["oxygen_ppm"], satellite_frac=run["satellite_frac"],
               carbon_ppm=run.get("carbon_ppm", 30.0))
    part = t.deposit(lot, p, "blown_large", rng)
    s, c = t.strength(part), t.corrosion(part)
    ni = part["composition"].get("Ni", 0.0)
    feas = part["rel_density"] >= 0.99 and part["crack_free"]
    dd = [C._desir(s["ys_MPa"], 100, 400), C._desir(s["el_pct"], 5, 35),
          C._desir(3.0 * ref - c["rate_um_yr"], 0, 2.5 * ref), C._desir(30 - ni, 0, 30)]
    u_true = float(np.prod(dd) ** 0.25) * (1.0 if feas else 0.0)
    r30 = _r30(c["rate_um_yr"], c["early_rate_um_yr"], c["film_days"], 30.0)
    u_plan = P1.cu_obs_utility(s["ys_MPa"], s["el_pct"], r30, comp.get("Ni", 0.0), part["rel_density"],
                               part.get("crack_density", 0.0) < 0.05 if "crack_density" in part else part["crack_free"])
    rows.append((u_true, u_plan, feas))
u = np.array([(a, b) for a, b, f in rows if f])
print("ref (score) =", round(ref, 3), "| reference alloy's own 30-day rate =",
      round(_r30(ref, 15.909, 12.0, 30.0), 3), "| planner's ref = 9.0")
print("feasible designs:", len(u), "of", len(rows))
print("Spearman(u_true, u_planner) on feasible:", round(spearmanr(u[:, 0], u[:, 1]).statistic, 4))
# how often the planner's pick from a batch of k differs from the true best, and the true-utility regret
for k in (5, 20, 100):
    diffs, reg = 0, []
    R = np.random.default_rng(7)
    for _ in range(2000):
        idx = R.choice(len(u), k, replace=False)
        a = idx[np.argmax(u[idx, 1])]; b = idx[np.argmax(u[idx, 0])]
        diffs += a != b
        reg.append(u[b, 0] - u[a, 0])
    print(f"batch {k}: planner's pick != true best in {diffs/2000:.1%}; mean true-utility regret {np.mean(reg):.4f}"
          f" (max {np.max(reg):.4f}); true-utility spread (sd) {u[:,0].std():.4f}")
