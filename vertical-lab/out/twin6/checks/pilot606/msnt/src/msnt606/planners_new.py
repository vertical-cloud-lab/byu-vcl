"""New planners for the MS&T level of PR 606 (byu-vcl), on the bofn-prelim problem.

Everything about the problem comes from the copied benchmark unchanged (`../bofn-prelim/`): the truth, the
costs, the shared starting data of each seed (`policies.initial_data`: CALPHAD on 32 compositions and five
alloys made, printed and tested), the $100k budget of new spend, the lab's rules (`bofn_alloy.Lab`) and the
scoring (`best_validated`, the best alloy printed and tensile-tested). The problem is noise-free, so the best
found is the best true value.

Three planners are new here, each a few dozen lines:

* `run_random_feasible`: uniform random among the designs the CALPHAD screen passes. The draws are the stored
  random search's own stream (`torch.rand(7)` from a generator seeded 3000 + seed); each draw's composition is
  run on CALPHAD ($10, paid) and kept only if its freezing-range index is at most the screen's 0.25
  (`policies.F_SAFE`), the same criterion tiered screening uses. A kept draw is atomized, printed and tested.
  The screen is the only check a planner can run before building, so this is the whole filter. It is not the
  only way to fail: density also depends on a window of laser settings the screen doesn't see
  (`bofn_alloy.py`, node `rho`), so a kept draw can still print poorly (review 2, 2026-12-31).
* `run_researcher`: one factor at a time, with the screen. The rules are round 6g's `expert` (byu-vcl
  `twin/opt/expert6.py`) without time, inside what the screen passes: known systems first (the tested starting
  alloys the screen passes, then the strongest screen-passing compositions already simulated, ranked as the funnel
  ranks them, made at the process settings of the best alloy tested so far), one factor up or down by a step of 0.2
  of its range around the best tested alloy the screen passes, the best becomes the new base (coordinate ascent,
  step reset), the step halves when a base's moves run out (down to 0.05), then the next known system, then two
  factors at once. A new composition is run on CALPHAD ($10) and dropped if the screen fails it. Process factors
  come first because they reuse the base's powder: laser power and scan speed are reprints ($2,700), the atomizer
  setting a new lot ($4,200), a composition a new alloy ($4,210). Without time there are no meetings or batches:
  one experiment at a time, each decided on everything measured so far. (A first version took the best starting
  alloy as its base whether or not the screen passed it; one-factor steps from a screen-failing alloy nearly always
  fail the screen too, so in most seeds it never left its starting composition. It was replaced for that fault
  after its results had been looked at; see msnt606.md.)
* `run_saasbo`: SAASBO from BoTorch's own functions, `SaasFullyBayesianSingleTaskGP` on every tested design
  (BoTorch's `Standardize` outcome transform, inferred noise; inputs are already on [0, 1]), fitted by NUTS
  (`fit_fully_bayesian_model_nuts`: 512 warmup steps, 256 samples, thinning 16, as in BoTorch's SAASBO
  tutorial and Ax's SAASBO), `qLogNoisyExpectedImprovement`, and `optimize_acqf` with Ax's defaults (20
  restarts from 1,024 raw samples), every new alloy through all four stages ($4,210) like Ax's standard BO.

Full-pipeline BOFN (`eifn`) is the copied `bofn_reuse.run(..., reuse=False)`: the same network model,
acquisition and search as BOFN with powder reuse, with the reprint option switched off (the library version
PR 656's README names for `eifn`).
"""

from __future__ import annotations

import math
import time

import torch

from common import at_bound, initial, run_record, versions  # library-reference/common.py (puts bofn-prelim on the path)

import policies  # noqa: E402
from bofn_alloy import COMP, COSTS, D, IA, IPV, LAMBDA, burden, design_of_build, sobol  # noqa: E402

COST_FULL = COSTS["C"] + COSTS["A"] + COSTS["L"] + COSTS["T"]  # $4,210, a new alloy through all four stages
COST_LOT = COSTS["A"] + COSTS["L"] + COSTS["T"]  # $4,200, a new lot of a simulated composition
COST_REPRINT = COSTS["L"] + COSTS["T"]  # $2,700, a reprint of an existing lot plus its test
F_SAFE = policies.F_SAFE  # the screen's freezing-range index threshold (0.25)


def _end_row(rec, d):
    """A closing row so the record's last spend is the run's real spend (screen calls after the last test)."""
    if rec.rows and abs(rec.rows[-1]["spent"] - d.spent) > 1e-9:
        rec.add("end")


# --------------------------------------------------------------------------- feasible-only random
def run_random_feasible(kappa, seed, budget=100_000.0, log=print):
    torch.manual_seed(seed)
    truth, d, lab = initial(kappa, seed)
    rec = run_record(d)
    rec.add("init")
    g = torch.Generator().manual_seed(3000 + seed)  # the stored random search's stream
    n_draws = n_rejected = 0
    while budget - d.spent >= COST_FULL:
        x = torch.rand(D, generator=g)
        n_draws += 1
        cal = lab.calphad(x[COMP])  # $10 for a composition not simulated before
        if cal["f"] > F_SAFE:
            n_rejected += 1
            continue
        lab.full_eval(x)  # CALPHAD is cached, so this pays atomize + print + test
        rec.add("full", x=x, extra={"draws_so_far": n_draws, "screened_out_so_far": n_rejected, "f": cal["f"]})
        log(f"random_feasible k{kappa:g} s{seed} ${d.spent:7.0f} y {d.full[-1][1]:.4f} best {rec.rows[-1]['best_validated']:.4f} draws {n_draws} rejected {n_rejected}")
    _end_row(rec, d)
    out = rec.result("random_feasible", kappa, seed, budget)
    out["screen"] = {"draws": n_draws, "screened_out": n_rejected, "f_safe": F_SAFE}
    out["versions"] = versions()
    return out


# --------------------------------------------------------------------------- researcher-led, one factor at a time
RESEARCHER = dict(step=0.2, step_min=0.05, max_tries=5000, n_known=4, screen_batch=32, screen_max=256,
                  order=[5, 6, 4, 0, 1, 2, 3])  # power, speed (reprints), atomizer (new lot), then Zn+Mg, Cu, Zr, Sc


def run_researcher(kappa, seed, budget=100_000.0, log=print):
    """One factor at a time inside what the screen passes (round 6g's `expert` without time).

    Known systems first: the tested starting alloys whose composition the screen passes (best first), then the
    strongest screen-passing compositions already simulated (CALPHAD's strength net of the mineral burden, the
    funnel's ranking), at most `n_known` of them, each made at the process settings of the best alloy tested so far
    (the group's standard settings). If no simulated composition passes, more are screened from the funnel's own
    Sobol stream, 32 at a time ($10 each), up to the funnel's 256. The base is the best tested alloy that passes the
    screen (an alloy CALPHAD says will crack is never a base); moves are one factor up or down by `step`, process
    first (power and speed reprint the base's powder, the atomizer setting makes a new lot), then composition (a new
    alloy, screened first and dropped if it fails). A better alloy than any so far becomes the base and the step
    resets; when a base's moves run out the step halves down to `step_min`, then the group moves to the next known
    system, then two factors at once. One experiment at a time, each decided on everything measured so far.
    """
    torch.manual_seed(seed)
    E = dict(RESEARCHER)
    truth, d, lab = initial(kappa, seed)
    rec = run_record(d)
    rec.add("init")
    gen = torch.Generator().manual_seed(7000 + seed)
    counts = dict(screened_out=0, extra_screened=0, bases=0, refines=0, families=0, pairs=0, reprints=0, new_lots=0,
                  new_alloys=0, known_systems_made=0, skipped_unaffordable=0)

    def key(x):
        return tuple(round(float(v), 6) for v in x)

    def ckey(c):
        return tuple(round(float(v), 6) for v in c)

    def passes(c):  # the screen (CALPHAD's freezing-range index), $10 for a composition not simulated before
        return lab.calphad(c)["f"] <= F_SAFE

    def lot_of(x):
        for j in range(len(d.builds)):
            if torch.allclose(design_of_build(d, j), x, atol=1e-9):
                return d.builds[j]["lot"]
        return None

    def fom(c):  # the funnel's ranking: CALPHAD's strength net of the mineral burden
        cal = d.calphad[ckey(c)]
        return cal["s"] - LAMBDA * float(burden(torch.cat([c, torch.zeros(D - len(COMP))])))

    tried = {key(x) for x, _ in d.full}
    passing_tested = sorted([(x.clone(), v) for x, v in d.full if d.calphad[ckey(x[COMP])]["f"] <= F_SAFE], key=lambda t: -t[1])
    sim = [torch.tensor(k, dtype=torch.double) for k, v in d.calphad.items() if v["f"] <= F_SAFE]
    if not sim and not passing_tested:  # screen more compositions, as the funnel would, until one passes
        extra = sobol(policies.SCREEN_N, len(COMP), seed=4000 + seed)[: policies.SCREEN_N - policies.N_CALPHAD0]
        for i in range(0, extra.shape[0], E["screen_batch"]):
            for c in extra[i:i + E["screen_batch"]]:
                if d.spent + COSTS["C"] <= budget:
                    passes(c)
                    counts["extra_screened"] += 1
            sim = [torch.tensor(k, dtype=torch.double) for k, v in d.calphad.items() if v["f"] <= F_SAFE]
            if sim:
                break
    tested_c = {ckey(x[COMP]) for x, _ in d.full}
    known = sorted([c for c in sim if ckey(c) not in tested_c], key=lambda c: -fom(c))[: E["n_known"]]
    # families: ("tested", x, value) or ("known", composition)
    fams = [("tested", x, v) for x, v in passing_tested] + [("known", c, None) for c in known]
    best_u = passing_tested[0][1] if passing_tested else -math.inf
    st = {"base": None, "base_lot": None, "step": E["step"], "moves": []}

    def moves():
        out = []
        for j in E["order"]:
            out += [((j, 1),), ((j, -1),)]
        return out

    def standard_process():
        xb = max(d.full, key=lambda t: t[1])[0]
        return xb[[IA] + IPV]

    def set_base(x):
        st.update(base=x.clone(), base_lot=lot_of(x), step=E["step"], moves=moves())
        counts["bases"] += 1

    def next_family():
        """Switch to the next known system: a tested one becomes the base now; an untested one is returned as the
        next experiment (made at the standard process settings)."""
        while fams:
            kind, a, _ = fams.pop(0)
            counts["families"] += 1
            if kind == "tested":
                set_base(a)
                return None
            x = torch.cat([a, standard_process()])
            if key(x) in tried:
                continue
            return x
        return None

    def candidate(js):
        x = st["base"].clone()
        for j, s in js:
            x[j] = float(min(1.0, max(0.0, float(x[j]) + s * st["step"])))
        return None if torch.equal(x, st["base"]) else x

    pending_family = None
    if fams and fams[0][0] == "tested":
        next_family()
    else:
        pending_family = next_family()

    def next_candidate():
        nonlocal pending_family
        for _ in range(E["max_tries"]):
            if pending_family is not None:
                x, pending_family = pending_family, None
                if COST_LOT <= budget - d.spent:
                    return x, (("family", 0),), True, True, True
                counts["skipped_unaffordable"] += 1
                continue
            if st["base"] is None:
                return None
            if st["moves"]:
                js = st["moves"].pop(0)
            elif st["step"] / 2.0 >= E["step_min"] - 1e-12:
                st["step"] /= 2.0
                st["moves"] = moves()
                counts["refines"] += 1
                continue
            elif fams:
                pending_family = next_family()
                continue
            else:  # a small factorial: two factors at once around the base
                j1, j2 = torch.randperm(D, generator=gen)[:2].tolist()
                s1, s2 = (1 if float(torch.rand(1, generator=gen)) < 0.5 else -1 for _ in range(2))
                js = ((j1, s1), (j2, s2))
                counts["pairs"] += 1
            x = candidate(js)
            if x is None or key(x) in tried:
                continue
            new_comp = not torch.equal(x[COMP], st["base"][COMP])
            new_lot = new_comp or float(x[IA]) != float(st["base"][IA])
            cost = COST_FULL if new_comp else (COST_LOT if new_lot else COST_REPRINT)
            if cost > budget - d.spent:
                counts["skipped_unaffordable"] += 1
                tried.add(key(x))
                continue
            if new_comp and not passes(x[COMP]):  # the screen while deciding
                counts["screened_out"] += 1
                tried.add(key(x))
                continue
            return x, js, new_comp, new_lot, False
        return None

    while budget - d.spent >= COST_REPRINT:
        nxt = next_candidate()
        if nxt is None:
            break
        x, js, new_comp, new_lot, is_family = nxt
        tried.add(key(x))
        if new_comp:
            lab.full_eval(x)  # CALPHAD already run (the screen), so this pays atomize + print + test
            kind = "known_system" if is_family else "full"
            counts["known_systems_made" if is_family else "new_alloys"] += 1
        elif new_lot:
            lot = lab.atomize(x[COMP], x[IA])
            lab.tensile(lab.print_(lot, x[IPV]))
            kind = "new_lot"
            counts["new_lots"] += 1
        else:
            lab.tensile(lab.print_(st["base_lot"], x[IPV]))
            kind = "reprint"
            counts["reprints"] += 1
        y = d.full[-1][1]
        moved = False
        if is_family:  # a known system is the base while the group works on it (round 6g: base_u = -inf)
            set_base(x)
            moved = True
        if y > best_u + 1e-12:  # a better alloy than any so far: the next base, step reset
            best_u = y
            if not is_family:
                set_base(x)
            moved = True
        rec.add(kind, x=x, extra={"factors": [[str(j), int(s)] for j, s in js], "step": st["step"], "new_base": moved})
        log(f"researcher k{kappa:g} s{seed} {kind:12s} ${d.spent:7.0f} y {y:.4f} best {rec.rows[-1]['best_validated']:.4f} factors {js} step {st['step']:.3f}{' NEW BASE' if moved else ''}")
    _end_row(rec, d)
    out = rec.result("researcher", kappa, seed, budget)
    out["researcher_counts"] = counts
    out["settings"] = {k: v for k, v in E.items()}
    out["versions"] = versions()
    return out


# --------------------------------------------------------------------------- SAASBO
SAAS = dict(warmup_steps=512, num_samples=256, thinning=16, num_restarts=20, raw_samples=1024, init_batch_limit=128)


def run_saasbo(kappa, seed, budget=100_000.0, log=print):
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    from botorch.fit import fit_fully_bayesian_model_nuts
    from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
    from botorch.models.transforms import Standardize
    from botorch.optim import optimize_acqf

    torch.manual_seed(seed)
    truth, d, lab = initial(kappa, seed)
    rec = run_record(d)
    rec.add("init")
    bounds = torch.stack([torch.zeros(D), torch.ones(D)]).double()
    it = 0
    while d.spent + COST_FULL <= budget:
        it += 1
        t0 = time.process_time()
        X = torch.stack([x for x, _ in d.full]).double()
        Y = torch.tensor([v for _, v in d.full]).double().unsqueeze(-1)
        torch.manual_seed(100_000 * seed + it)
        gp = SaasFullyBayesianSingleTaskGP(train_X=X, train_Y=Y, outcome_transform=Standardize(m=1))
        # BoTorch 0.19 samples with NumPyro, which ignores torch's seed and uses its own (default 0, the same key at
        # every fit and in every seed); pass this fit's own (review 2, finding 9f; seed 0 re-run after the fix)
        fit_fully_bayesian_model_nuts(gp, warmup_steps=SAAS["warmup_steps"], num_samples=SAAS["num_samples"],
                                      thinning=SAAS["thinning"], disable_progbar=True, seed=100_000 * seed + it)
        t_fit = time.process_time() - t0
        acq = qLogNoisyExpectedImprovement(model=gp, X_baseline=X, prune_baseline=True)
        x, v = optimize_acqf(acq, bounds=bounds, q=1, num_restarts=SAAS["num_restarts"], raw_samples=SAAS["raw_samples"],
                             options={"init_batch_limit": SAAS["init_batch_limit"]})
        x = x.reshape(-1).detach()
        t_acq = time.process_time() - t0 - t_fit
        try:  # median inverse lengthscale per input over the MCMC samples (which inputs SAAS keeps)
            ls = gp.median_lengthscale.detach().reshape(-1)
            inv_ls = [round(float(1 / v), 4) for v in ls]
        except Exception:
            inv_ls = None
        lab.full_eval(x)
        y = d.full[-1][1]
        rec.add("full", x=x, extra={"log_nei": float(v), "at_bound": at_bound(x), "t_fit_cpu_s": round(t_fit, 2),
                                     "t_acq_cpu_s": round(t_acq, 2), "inv_median_lengthscale": inv_ls})
        log(f"saasbo k{kappa:g} s{seed} it {it:2d} ${d.spent:7.0f} y {y:.4f} best {rec.rows[-1]['best_validated']:.4f} logNEI {float(v):.2f} bound {at_bound(x)} fit {t_fit:.1f}s acq {t_acq:.1f}s")
    out = rec.result("saasbo", kappa, seed, budget)
    out["settings"] = {"model": "SaasFullyBayesianSingleTaskGP (Standardize, inferred noise)", "fit": "fit_fully_bayesian_model_nuts",
                       "acqf": "qLogNoisyExpectedImprovement", **SAAS}
    out["versions"] = versions()
    return out
