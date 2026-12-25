"""Issue 591 step 6: does copper's planner utility rank alloys as the reported score does?

For random copper designs (at the standard settings and at random settings), the twin's noise-free part gives the
reported score (``campaign._cu_check``: the long-term corrosion rate against C71500's, true strength and Ni). The
planner's utility is computed from simulated readings of the same part, two ways:

* ``r30``: the old planners' rule, the 30-day reading against 9.0 um/yr;
* ``r30_own``: the 30-day reading against the planner's own DED C71500 deposit's (standard settings);
* ``rinf``: the long-term rate fitted to the coupon's own day 1, 3, 7, 14 and 30 readings (``bo7.cu_rate_inf``),
  against the planner's own C71500 deposit, fitted the same way;
* ``rinf_stated``: gpbo7's rule (``bo7.cu_reference``), the fitted long-term rate against the score's stated
  reference (wrought C71500's long-term rate, ``bo7.CU_REF_STATED``).

Readings are simulated as the campaign makes them (``campaign._interim``; the instrument's film constant varies by
coupon), noise-free and with the measurement scatter. Strength, elongation, Ni and feasibility are the noise-free
values in both, so the comparison isolates the corrosion term. Spearman's rho against the reported score, over the
designs that pass the density and crack rules, and over those whose reported score is above 0; and how often the
planner's best of 10 random designs is the reported best. Everything is simulated.

    python out/twin6/checks/acqopt591/round7/cu_objective.py --out out/twin6/checks/acqopt591/round7/cu_objective
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[5]))

from twin import campaign as C, oracle, policies as P1, spaces  # noqa: E402
from twin.instruments.corrosion import _r30  # noqa: E402
from twin.opt import bo7  # noqa: E402

IMM_DAYS = C.Campaign.IMM_DAYS
C71500 = {"Ni": 30.0, "Fe": 0.6, "Mn": 0.6}             # spaces.REFERENCE, one of the planners' seeds
RULES = dict(r30="the 30-day reading against 9.0 (the old planners)",
             r30_own="the 30-day reading against the planner's own DED C71500's",
             rinf="the fitted long-term rate against the planner's own DED C71500's, fitted the same way",
             rinf_stated="the fitted long-term rate against the score's stated reference, wrought C71500's "
                         "long-term rate (gpbo7)")


def readings(c, rng, noisy):
    """A coupon's day-30 reading and interim readings, as ``campaign._interim`` makes them."""
    tau = c["film_days"] * (math.exp(rng.normal(0, 0.1)) if noisy else 1.0)
    r30 = _r30(c["rate_um_yr"], c["early_rate_um_yr"], tau, 30.0)
    m30 = r30 * (math.exp(rng.normal(0, 0.07)) if noisy else 1.0)
    f = (m30 / r30) ** 0.8
    bias = 0.75 * (math.exp(rng.normal(0, 0.1)) if noisy else 1.0)
    out = {}
    for d in IMM_DAYS:
        rb = _r30(c["rate_um_yr"], c["early_rate_um_yr"], tau, float(d))
        w_mg = rb * 1e-4 * 8.9 / 8766.0 * 5.8 * d * 24.0 * 1000.0
        sig = math.hypot(0.06, 0.1 / max(w_mg, 1e-3))
        out[d] = dict(rate_um_yr=rb * f * bias * (math.exp(rng.normal(0, sig)) if noisy else 1.0), day=d,
                      mass_change_mg=w_mg * bias)
    return dict(rate30_um_yr=m30), out


def parts(camp, n, rng, random_proc):
    sp, t = camp.space, camp.truth
    out = []
    designs = sp.sample(n, seed=int(rng.integers(1 << 30)))
    procs = oracle.proc_grid("onr_cu", n, rng) if random_proc else [dict(P1.CU_PROC)] * n
    for des, proc in zip(designs, procs):
        comp = sp.composition(des)
        p = dict(des); p.update(proc)
        run = t.atomize(comp, {k: p[k] for k in ("superheat_K", "pour_mbar", "amplitude")},
                        t.thermo(comp)["liquidus_C"], rng)
        lot = dict(composition=run["composition"], oxygen_ppm=run["oxygen_ppm"], satellite_frac=run["satellite_frac"],
                   carbon_ppm=run.get("carbon_ppm", 30.0))
        part = t.deposit(lot, p, "blown_large", rng)
        out.append((des, part, t.strength(part), t.corrosion(part)))
    return out


def reported(camp, part, s, c):
    ref = camp._cu_ref_rate()
    ni = part["composition"].get("Ni", 0.0)
    feas = part["rel_density"] >= 0.99 and part["crack_free"]
    d = [C._desir(s["ys_MPa"], 100, 400), C._desir(s["el_pct"], 5, 35),
         C._desir(3.0 * ref - c["rate_um_yr"], 0, 2.5 * ref), C._desir(30 - ni, 0, 30)]
    return float(np.prod(d) ** 0.25) * (1.0 if feas else 0.0), feas


def main(argv):
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path(".")
    out.mkdir(parents=True, exist_ok=True)
    camp = oracle._camp("onr_cu", 0)
    rng = np.random.default_rng(591)
    # the planner's own C71500 deposit at the standard settings
    ref_des = dict({e: C71500.get(e, 0.0) for e in camp.space.elements}, **P1.CU_PROC)
    sp, t = camp.space, camp.truth
    comp = sp.composition(ref_des)
    run = t.atomize(comp, {k: ref_des[k] for k in ("superheat_K", "pour_mbar", "amplitude")},
                    t.thermo(comp)["liquidus_C"], rng)
    lot = dict(composition=run["composition"], oxygen_ppm=run["oxygen_ppm"], satellite_frac=run["satellite_frac"],
               carbon_ppm=run.get("carbon_ppm", 30.0))
    rp = t.deposit(lot, ref_des, "blown_large", rng)
    rc = t.corrosion(rp)
    res = dict(ref_true=camp._cu_ref_rate(), ref_part_rate_inf=rc["rate_um_yr"], rows={})
    for random_proc in (False, True):
        P = parts(camp, 600, rng, random_proc)
        for noisy in (False, True):
            key = f"{'random settings' if random_proc else 'standard settings'}, {'noisy' if noisy else 'noise-free'}"
            ri, rint = readings(rc, rng, noisy)
            ref_inf = bo7.cu_rate_inf(ri, rint)
            U, Uo, Un, F = [], [], [], []
            Us, Uw = [], []
            err = []
            for des, part, s, c in P:
                u, feas = reported(camp, part, s, c)
                imm, interim = readings(c, rng, noisy)
                ni = des.get("Ni", 0.0)
                dense, cf = part["rel_density"], part["crack_free"]
                uo = P1.cu_obs_utility(s["ys_MPa"], s["el_pct"], imm["rate30_um_yr"], ni, dense, cf, ref_rate=9.0)
                rinf = bo7.cu_rate_inf(imm, interim)
                un = P1.cu_obs_utility(s["ys_MPa"], s["el_pct"], rinf, ni, dense, cf, ref_rate=ref_inf)
                Us.append(P1.cu_obs_utility(s["ys_MPa"], s["el_pct"], rinf, ni, dense, cf, ref_rate=bo7.CU_REF_STATED))
                Uw.append(P1.cu_obs_utility(s["ys_MPa"], s["el_pct"], imm["rate30_um_yr"], ni, dense, cf,
                                            ref_rate=ri["rate30_um_yr"]))
                err.append(math.log(rinf / c["rate_um_yr"]))
                U.append(u); Uo.append(uo); Un.append(un); F.append(feas)
            U, Uo, Un, F, Us, Uw = map(np.array, (U, Uo, Un, F, Us, Uw))
            pos = U > 0
            row = dict(n=len(U), n_feasible=int(F.sum()), n_pos=int(pos.sum()), ref_estimate=ref_inf,
                       rate_inf_log_err_median=float(np.median(err)), rate_inf_log_err_sd=float(np.std(err)))
            for name, V in (("r30", Uo), ("rinf", Un), ("rinf_stated", Us), ("r30_own", Uw)):
                row[f"rho_feasible_{name}"] = float(spearmanr(U[F], V[F]).statistic)
                row[f"rho_pos_{name}"] = float(spearmanr(U[pos], V[pos]).statistic)
                hits = []
                r2 = np.random.default_rng(7)
                idx = np.flatnonzero(F)
                for _ in range(2000):
                    k = r2.choice(idx, 10, replace=False)
                    hits.append(int(np.argmax(V[k]) == np.argmax(U[k])))
                row[f"best_of_10_{name}"] = float(np.mean(hits))
            res["rows"][key] = row
            print(key, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}))
    (out / "cu_objective.json").write_text(json.dumps(res, indent=1))
    V = ("r30", "r30_own", "rinf", "rinf_stated")
    lines = ["Rules: " + "; ".join(f"`{v}`: {RULES[v]}" for v in V) + ".", "",
             "| Designs | Readings | Feasible / above 0 | Spearman, feasible | Spearman, above 0 "
             "| Planner's best of 10 is the reported best |", "|---|---|---|---|---|---|"]
    lines.append("| | | | " + " / ".join(V) + " | " + " / ".join(V) + " | " + " / ".join(V) + " |")
    for k, r in res["rows"].items():
        a, b = k.split(", ")
        lines.append(f"| {a} | {b} | {r['n_feasible']} / {r['n_pos']} | "
                     + " / ".join(f"{r['rho_feasible_' + v]:.2f}" for v in V) + " | "
                     + " / ".join(f"{r['rho_pos_' + v]:.2f}" for v in V) + " | "
                     + " / ".join(f"{r['best_of_10_' + v]:.2f}" for v in V) + " |")
    (out / "cu_objective.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
