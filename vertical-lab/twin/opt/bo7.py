"""Round 7 of GP-BO and SAASBO (issue 591): BoTorch's own models of what the lab measures, with failures handled.

``gpbo_ga`` (issue 591's first pass) searched the whole design space exactly, but its model was the old one: one GP
from the design to the planner's own score, a score that is 0 below the 0.995 density bar, so in the automated lab's
first year most rows were 0, failed designs entered as 0 as well, and EI peaked where the GP knew least, at the
settings' limits. ``gpbo7`` and ``saasbo7`` keep ``gpbo_ga``'s search (``acqopt.optimize``: the GA and the gradient
polish, every limit exact, the lab's 0.001 wt% grid, net3's distances) and change the model and the acquisition:

* **The measured quantities, one model each** (BoTorch ``SingleTaskGP``s in a ``ModelListGP``): for aluminum the
  tensile yield strength, log elongation, log porosity (1 - the reported density, the lower of Archimedes and the
  section) and log crack density; for copper the same and the log 30-day corrosion rate. Each is trained on the
  planner's own measurements of every part that has one, at the composition, the lot's atomizer settings and the
  part's own print or deposit settings. A build that missed the density gate has no tensile result, but it has a
  density, so it teaches the density model where parts come out porous. The score's other terms (the mineral
  burden, Ni) are known functions of the composition and are computed, not modelled.
* **The score is a BoTorch objective** (``GenericMCObjective``: the planner's own utility, ``policies.al_obs_utility``
  or ``cu_obs_utility``, evaluated on posterior samples), and **the density bar and crack-free rule are outcome
  constraints** of ``qLogNoisyExpectedImprovement`` (``constraints=``), so the zeros below the bar never enter a
  model: the bar is a constraint on a quantity the models learn smoothly. The incumbent is qLogNEI's own noisy one
  over the designs tested, and designs in flight are ``X_pending`` (``incremental=True``: they join the baseline, so
  a candidate is valued by what it adds to them).
* **Could it be made at all** is a separate model: a GP classifier (BoTorch ``SingleTaskVariationalGP`` with
  gpytorch's ``BernoulliLikelihood``) on every lot, labelled made if it gave the powder its next step needs (a print
  for aluminum, a screening deposit for copper), on the composition and the atomizer settings. A failure with no
  measurement (every atomizer run failed, too little powder) goes there and nowhere else. The acquisition is
  ``log qLogNEI + log P(made) - log cost``: expected improvement with unknown constraints (Gelbart, Snoek and Adams
  2014; Gardner et al. 2014), per dollar (the cost line of ``acqopt.CostModel``, the only custom piece).
* **The mineral-burden cap** (``MBS_CAP``): the planner's utility is 0 above MBS 0.174 by a rule the lab knows
  (USGS prices and import reliance), and MBS is linear in the amounts, so it is a linear limit of the search, exact
  like the others. Since PR 606 the objective is 0 above it too (``Acq.MBS_ZERO``), so a tested design above the cap
  (a reference such as Scalmalloy, the old start's, or random search's) is worth 0 to the incumbent and to the
  recommendation, as in the planner's score; before, it counted at its uncapped utility.
* **Refits at growing intervals** (``REFIT_GROWTH``): a model's hyperparameters are refitted when its rows have
  grown by 10 % since the last fit (and at the first ``REFIT_MIN`` rows); in between, new rows are added with
  ``condition_on_observations``, which keeps the hyperparameters and updates the posterior. The old planners refitted
  every four rows, the cost that made issue 591's estimate of 14,000 to 48,000 hours a run.

Round 8 adds two copper switches, both off by default (round 7's planner):

* ``CU_CENSORED``: a coupon with interim corrosion readings and no day-30 result (still in immersion, or stopped) is an
  upper-censored row of the rate model. On the lab's film law the mean rate so far falls toward the long-term rate, so
  the latest reading, corrected for the uncleaned coupon, bounds the long-term rate (and the 30-day rate) above
  (``cu_interim_bound``). The row enters the acquisition's rate model at its expected value under the model's own
  posterior truncated at that bound, with the bound's noise (single imputation, recomputed at every decision), by
  ``condition_on_observations``; the fitted model, its hyperparameters and its refit schedule keep the exact rows only
  (``censored_model``, ``_BO7.acq_models``).
* ``CU_LIQUIDUS_CAP`` (on ``gpbo_ga._Opt``, so random search can share it): copper's 1,250 degC calculated-liquidus
  cap, which the funnel's screen applies, as a limit of the search (``acqopt.add_cu_liquidus_cap``). The liquidus is the
  open CALPHAD node's (``sim_open``), a function of the composition alone, not the truth.

``saasbo7`` is the same with each quantity model a ``SaasFullyBayesianSingleTaskGP`` fitted by
``fit_fully_bayesian_model_nuts`` (BoTorch's defaults), so it differs from ``gpbo7`` only in the model. Between NUTS
refits its new rows are added with ``condition_on_observations``, which conditions every draw.

Everything else is ``gpbo_ga``'s (``gpbo_ga._Opt``): the old planner's start until the models can rank designs,
pending work and failures from the engine by design id, the batch of three picks a decision (each pick joins
``X_pending`` before the next, BoTorch's sequential greedy batch), net3's distances, thinking time from a law.
Everything is simulated.
"""
from __future__ import annotations

import math
import os
import time
import warnings

import numpy as np

from twin import policies as P1
from twin import usgs
from twin.opt import acqopt as AO
from twin.opt import gpbo_ga as GG
from twin.opt import policies2 as P2
from twin.opt import policies3 as P3

POLICIES = ("gpbo7", "saasbo7", "random_filtered")
WHY = "qLogNEI on the measured quantities (density bar and cracks as constraints) x P(made) per $"

# measured quantities: (name, how the planner's reading becomes the model's output)
LOG_POR_FLOOR = 1e-4            # log(max(1 - density, 1e-4)): Archimedes' floor reading is 1.0
CRACK_OFF = 0.01                # log(crack + 0.01): the section reports 0 below 0.02 mm/mm^2
EL_FLOOR = 0.05
AL_OUT = ("ys", "log_el", "log_por", "log_crack")
CU_OUT = ("ys", "log_el", "log_rate", "log_por", "log_crack")
AL_DENSE, CU_DENSE = 0.995, 0.99        # the planners' density bars (policies.al_obs_utility, cu_obs_utility)
CRACK_FREE = 0.05                       # crack-free: crack density below 0.05 (policies2.Base2.observed)
AL_MBS_MAX = 0.174                      # policies.al_obs_utility: 0 above this mineral-burden score
# PR 606: ``Acq``'s objective is 0 above AL_MBS_MAX too. The search's own limit is checked in exact arithmetic
# (``Domain.check_exact``), so a design the search keeps can sit on the limit, and summed in another order its MBS can
# read a few 1e-17 above 0.174; this margin keeps such a design inside, as the search does. 1e-12 is far above the
# round-off (under 1e-15 for 15 elements) and far below the distances that occur: of 4,332 aluminum designs tested in
# 39 traces of round 8 and PR 606, the closest to the cap is 1.45e-6 from it (out/twin6/checks/pilot606/mbs/)
AL_MBS_TOL = 1e-12
PRINT_G, SCREEN_G = 30.0, 450.0         # powder a lot needs for its next step (policies2.Base2.advance2)

# copper's corrosion term (issue 591 step 6). The reported score compares the long-term rate with wrought C71500's
# (``campaign._cu_check``); the old planners compared the 30-day reading with 9.0 um/yr, which ranks good alloys
# differently (issues 593 and 594). gpbo7 estimates each coupon's long-term rate from its own readings and compares it
# with the score's stated reference. Checked in out/twin6/checks/acqopt591/round7/cu_objective.md.
CU_TAU_D = 12.0                 # the film's time constant (days) the lab's immersion model states (instruments/corrosion.py)
CU_UNCLEANED = 0.75             # an uncleaned coupon's interim mass change reads about 25 % low (campaign._interim)
CU_SD30, CU_SD_BIAS = 0.07, 0.10        # the day-30 reading's scatter; the uncleaned bias's scatter (log units)
CU_REF_PRIOR = 9.0              # the old planners' constant, on the 30-day scale (``CU_RATE="r30"``)
CU_REF_STATED = 6.65            # the score's reference, wrought C71500's long-term rate (campaign._cu_ref_rate): a constant
                                # of the objective, the same in every seed, stated to the planner like the 0.995 bar.
                                # The planner's own DED C71500 is not that material (its porosity raises the rate about
                                # 1.5x) and ranks worse as a reference (cu_objective.md)


def _gfilm(d, tau=CU_TAU_D):
    return tau / d * (1.0 - math.exp(-d / tau))


def cu_rate_inf(imm, interim=None, tau=CU_TAU_D):
    """The long-term corrosion rate (um/yr) from one coupon's own readings: the cleaned coupon's day-30 rate and the
    uncleaned one's interim rates (days 1, 3, 7, 14; corrected by ``CU_UNCLEANED``), fitted to the film-growth law the
    lab's immersion model states, mean rate to day d = r_inf + (r_1h - r_inf) tau/d (1 - exp(-d/tau)), which is
    linear in r_inf and r_1h for a fixed tau: weighted least squares with bounds (``scipy.optimize.lsq_linear``) on
    relative errors (the balance's 0.1 mg and the bias's scatter for the interim readings). Hand-written because no
    library fits this law; it is two unknowns. Without interim readings, the day-30 reading alone cannot separate the
    two rates, and ``None`` is returned."""
    from scipy.optimize import lsq_linear
    r30 = float(imm["rate30_um_yr"]) if isinstance(imm, dict) and imm.get("rate30_um_yr") is not None else None
    rows, ys, ws = [], [], []
    if r30 is not None:
        g = _gfilm(30.0, tau)
        rows.append((1.0 - g, g)); ys.append(r30); ws.append(1.0 / (CU_SD30 * max(r30, 1e-6)))
    for d, m in sorted((interim or {}).items(), key=lambda kv: float(kv[0])):
        d = float(d)
        r = float(m.get("rate_um_yr", 0.0)) / CU_UNCLEANED
        if not (r > 0 and d > 0):
            continue
        w_mg = float(m.get("mass_change_mg") or 0.0) / CU_UNCLEANED
        sd = math.sqrt(0.06 ** 2 + CU_SD_BIAS ** 2 + (0.1 / max(w_mg, 1e-3)) ** 2)
        g = _gfilm(d, tau)
        rows.append((1.0 - g, g)); ys.append(r); ws.append(1.0 / (sd * r))
    if r30 is None or len(rows) < 2:
        return None
    A = np.array(rows) * np.array(ws)[:, None]
    b = np.array(ys) * np.array(ws)
    sol = lsq_linear(A, b, bounds=([0.01, 0.01], [np.inf, np.inf]))
    return float(sol.x[0])


def cu_reference(v):
    """Copper's reference rate and the scale it is on, ``(scale, ref, k)``: the score's stated reference on the long-term
    scale, and ``k``, the planner's own median ratio of fitted long-term to 30-day rate over its coupons with interim
    readings (for a coupon without them)."""
    ks = []
    for Dp in v["deposits"].values():
        if Dp.get("mode") != "blown_large" or not isinstance(Dp.get("immersion"), dict):
            continue
        r = cu_rate_inf(Dp["immersion"], Dp.get("imm_interim"))
        if r is not None:
            ks.append(r / max(float(Dp["immersion"]["rate30_um_yr"]), 1e-6))
    return "rinf", CU_REF_STATED, float(np.median(ks)) if ks else 1.0


def cu_rate(Dp, ref):
    """A tested large deposit's corrosion rate on the reference's scale (``ref``, from ``cu_reference``). A coupon
    with no interim readings (a stopped or synchronous immersion) has its day-30 reading scaled by ``k``."""
    scale, _, k = ref
    r30 = float(Dp["immersion"]["rate30_um_yr"])
    if scale == "rinf":
        r = cu_rate_inf(Dp["immersion"], Dp.get("imm_interim"))
        return r if r is not None else r30 * k
    return r30


def _t():
    import torch
    return torch


def mbs_row(dom) -> np.ndarray:
    """MBS_lin as a row over the domain's amounts (wt%): sum_i NIR_i (c_i / c_base) w_i / 100 (``usgs.mineral_burden``,
    linear in the amounts; elements without a USGS price count 0, as there)."""
    base = dom.space.balance
    cb = usgs.price(base, "2024")
    r = np.zeros(dom.E)
    for i, e in enumerate(dom.elements):
        c = usgs.price(e, "2024")
        if c is None or cb is None:
            continue
        r[i] = usgs.nir(e, "2025") * (c / cb) / 100.0
    return r


def cmdri_row(dom) -> np.ndarray:
    base = dom.space.balance
    cb = usgs.price(base, "2024")
    r = np.zeros(dom.E)
    for i, e in enumerate(dom.elements):
        c = usgs.price(e, "2024")
        if c is None or cb is None:
            continue
        r[i] = usgs.nir(e, "2025") * math.log10(1.0 + c / cb) / 100.0
    return r


def add_cap(dom, row, cap: float, label: str):
    """A linear limit ``row . w <= cap`` on the amounts (wt%), checked exactly like the others (``Domain``'s caps)."""
    dom.A = np.vstack([dom.A, np.asarray(row, float)[None]])
    dom.b = np.append(dom.b, float(cap))
    dom.cap_labels = list(dom.cap_labels) + [label]
    dom.labels = ["bounds", "floor", "k_range"] + dom.cap_labels + (dom.cu_rules if dom.cu else []) + ["process"] + \
        [lab for lab, _ in getattr(dom, "bb", [])]          # black-box limits stay last (``Domain.add_bb``)
    dom.m = len(dom.labels)
    return dom


# ================================================================================================== the data
class Data:
    """What the planner has measured, as model rows (unit coordinates: amounts over bounds and settings on their unit
    range, alphabetical, ``Domain.to_unit``). ``q[name]``: (X, Y) per measured quantity; ``made``: (X, y) per lot on
    the composition and the atomizer settings; ``base``: the designs tested (each at the settings its result was made
    at), qLogNEI's baseline; ``obs``: the planner's own utilities of those, for the log."""

    def __init__(self, names):
        self.q = {k: ([], []) for k in names}
        self.made = ([], [])
        self.base = []
        self.obs = []
        self.lot_ids = []


def _z(dom, design, proc=None):
    z = dom.from_design(design)
    if proc:
        for j, v in enumerate(dom.proc):
            if proc.get(v.name) is not None:
                z[dom.E + j] = float(proc[v.name])
    return z


def data_al(pol, v, dom, nine: bool | None = None) -> Data:
    """Aluminum's rows. ``nine`` (stage 0, ``noisefix606``; None: the planner's own mode, or the module's): the crack
    rows are each build's nine-cube mean (V2) with its known variance in ``D.yvar["log_crack"]`` (V3), and a build's
    pass (``D.obs``) reads that mean; off, the bars cube alone, as the pilot ran."""
    from twin.opt import noisefix606 as NF
    if nine is None:
        nine = NF.fixed(pol)
    D = Data(AL_OUT)
    D.nine = bool(nine)
    D.yvar = {"log_crack": []} if nine else {}
    lots = v["lots"]
    for lid, L in lots.items():
        if L.get("gas"):
            continue
        z = _z(dom, v["design_inputs"][L["design"]], L.get("proc"))
        D.made[0].append(dom.to_unit(z)[0])
        D.made[1].append(1.0 if float(L["measured"].get("cut_g") or 0.0) >= PRINT_G else 0.0)
        D.lot_ids.append(lid)
    tested = {t["build"]: t for t in v["tests"] if t.get("build") is not None}
    for bid, B in v["builds"].items():
        L = lots.get(B["lot"]) or {}
        des = v["design_inputs"][B["design"]]
        i = int(B.get("bars_at", 0))
        m = B["measured"][i]
        proc = dict(L.get("proc") or {})
        proc.update({k: x for k, x in (m.get("params") or {}).items() if k not in proc})
        z = _z(dom, des, proc)
        x = dom.to_unit(z)[0]
        rho = float(m["rel_density"])
        D.q["log_por"][0].append(x)
        D.q["log_por"][1].append(math.log(max(1.0 - rho, LOG_POR_FLOOR)))
        D.q["log_crack"][0].append(x)
        if nine:
            c9 = NF.nine_cubes(B)
            D.q["log_crack"][1].append(c9["y"])
            D.yvar["log_crack"].append(c9["var"])
            crack = c9["mean"]
        else:
            D.q["log_crack"][1].append(math.log(max(float(m["crack_density"]), 0.0) + CRACK_OFF))
            crack = float(m["crack_density"])
        t = tested.get(bid)
        if t is not None:
            tm = t["measured"]
            D.q["ys"][0].append(x)
            D.q["ys"][1].append(float(tm["ys_MPa"]))
            D.q["log_el"][0].append(x)
            D.q["log_el"][1].append(math.log(max(float(tm["el_pct"]), EL_FLOOR)))
            D.base.append(x)
            D.obs.append(P1.al_obs_utility(tm["ys_MPa"], tm["el_pct"], v["designs"][B["design"]], rho,
                                           crack < CRACK_FREE))
    return D


def data_cu(pol, v, dom) -> Data:
    D = Data(CU_OUT)
    cref = pol.cu_ref_rate(v) if pol is not None and hasattr(pol, "cu_ref_rate") else ("r30", CU_REF_PRIOR, 1.0)
    lots = v["lots"]
    for lid, L in lots.items():
        if L.get("gas"):
            continue
        z = _z(dom, v["design_inputs"][L["design"]], L.get("proc"))
        D.made[0].append(dom.to_unit(z)[0])
        cut = float(L["measured"].get("cut_g") or 0.0)
        D.made[1].append(1.0 if cut >= SCREEN_G or L.get("_stage") not in (None, "new") else 0.0)
        D.lot_ids.append(lid)
    for did, Dp in v["deposits"].items():
        if Dp.get("lot") is None:
            continue
        L = lots.get(Dp["lot"]) or {}
        des = v["design_inputs"][Dp["design"]]
        for j, m in enumerate(Dp["measured"]):
            proc = dict(L.get("proc") or {})
            proc.update({k: x for k, x in (m.get("params") or {}).items() if k not in proc})
            x = dom.to_unit(_z(dom, des, proc))[0]
            D.q["log_por"][0].append(x)
            D.q["log_por"][1].append(math.log(max(1.0 - float(m["rel_density"]), LOG_POR_FLOOR)))
            D.q["log_crack"][0].append(x)
            D.q["log_crack"][1].append(math.log(max(float(m["crack_density"]), 0.0) + CRACK_OFF))
        if Dp["mode"] == "blown_large" and isinstance(Dp.get("tensile"), dict) and isinstance(Dp.get("immersion"), dict):
            m = Dp["measured"][0]
            proc = dict(L.get("proc") or {})
            proc.update({k: x for k, x in (m.get("params") or {}).items() if k not in proc})
            x = dom.to_unit(_z(dom, des, proc))[0]
            T, I = Dp["tensile"], Dp["immersion"]
            D.q["ys"][0].append(x)
            D.q["ys"][1].append(float(T["ys_MPa"]))
            D.q["log_el"][0].append(x)
            D.q["log_el"][1].append(math.log(max(float(T["el_pct"]), EL_FLOOR)))
            rate = cu_rate(Dp, cref)
            D.q["log_rate"][0].append(x)
            D.q["log_rate"][1].append(math.log(max(rate, 0.01)))
            D.base.append(x)
            comp = v["designs"][Dp["design"]]
            D.obs.append(P1.cu_obs_utility(T["ys_MPa"], T["el_pct"], rate, comp.get("Ni", 0),
                                           float(m["rel_density"]), float(m["crack_density"]) < CRACK_FREE,
                                           ref_rate=cref[1]))
    D.cu_ref = cref
    D.cens = dict(log_rate=cu_censored_rows(v, dom))     # used only with ``CU_CENSORED`` (round 8)
    return D


def cu_interim_bound(interim):
    """The upper bound one coupon's interim readings put on its long-term corrosion rate, ``(log bound, its log sd,
    day)``, or None without a reading. The lab's immersion law has the mean rate to day d fall from the early rate to
    the long-term one, r(d) = r_inf + (r_1h - r_inf) tau/d (1 - exp(-d/tau)) with r_1h >= r_inf, so every interim
    reading (corrected for the uncleaned coupon, ``CU_UNCLEANED``) is at least r_inf, and so at least the 30-day rate;
    the latest is the tightest and the most precise. Its sd is the reading's own (the scatter, the bias's scatter and
    the balance's 0.1 mg, as ``cu_rate_inf`` weighs it)."""
    best = None
    for d, m in (interim or {}).items():
        r = float(m.get("rate_um_yr", 0.0)) / CU_UNCLEANED
        if not (r > 0 and float(d) > 0) or (best is not None and float(d) <= best[2]):
            continue
        w_mg = float(m.get("mass_change_mg") or 0.0) / CU_UNCLEANED
        sd = math.sqrt(0.06 ** 2 + CU_SD_BIAS ** 2 + (0.1 / max(w_mg, 1e-3)) ** 2)
        best = (math.log(max(r, 0.01)), sd, float(d))
    return best


def cu_censored_rows(v, dom):
    """Copper's censored rows of the rate model (round 8): each large deposit whose coupon has interim readings but no
    day-30 result (still in immersion, or stopped), at the composition, the lot's atomizer settings and the deposit's
    own settings (the row its result would have), with the bound of ``cu_interim_bound``. ``(X, bound, sd, ids)``."""
    X, c, s, ids = [], [], [], []
    lots = v["lots"]
    for did, Dp in v["deposits"].items():
        if Dp.get("mode") != "blown_large" or Dp.get("lot") is None or isinstance(Dp.get("immersion"), dict):
            continue
        b = cu_interim_bound(Dp.get("imm_interim"))
        if b is None or not Dp.get("measured"):
            continue
        L = lots.get(Dp["lot"]) or {}
        m = Dp["measured"][0]
        proc = dict(L.get("proc") or {})
        proc.update({k: x for k, x in (m.get("params") or {}).items() if k not in proc})
        X.append(dom.to_unit(_z(dom, v["design_inputs"][Dp["design"]], proc))[0])
        c.append(b[0])
        s.append(b[1])
        ids.append(did)
    return X, c, s, ids


def censored_model(model, X, bound, sd):
    """The model with upper-censored rows added (round 8): each row's value is its expected value under the model's own
    posterior truncated at its bound, E[y | y <= bound] (single imputation, the E-step of a Tobit model), with the
    bound's own noise ``sd`` (so the event is y <= bound + e, e ~ N(0, sd^2): the mean of a Gaussian tilted by a probit,
    mu - s^2 / sqrt(s^2 + sd^2) lambda(a), a = (bound - mu) / sqrt(s^2 + sd^2), lambda the inverse Mills ratio), y the
    model's noisy observation; then added with BoTorch's ``condition_on_observations``, which keeps the hyperparameters
    the exact rows were fitted to. Imputed from the marginals, all at once. Returns (model, info)."""
    torch = _t()
    X = torch.as_tensor(np.asarray(X, float), dtype=torch.double).reshape(len(bound), -1)
    c = torch.as_tensor(np.asarray(bound, float), dtype=torch.double)
    sc = torch.as_tensor(np.asarray(sd, float), dtype=torch.double)
    from botorch.utils.transforms import is_ensemble
    with torch.no_grad(), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        post = model.posterior(X, observation_noise=True)
        mu, var = post.mean[..., 0], post.variance[..., 0]
        if is_ensemble(model):                        # a fully Bayesian model: the mixture over its draws
            m0 = mu.mean(0)
            var, mu = (var + mu ** 2).mean(0) - m0 ** 2, m0
        mu, var = mu.reshape(-1), var.reshape(-1).clamp_min(1e-12)
        tot = torch.sqrt(var + sc ** 2)
        a = (c - mu) / tot
        lam = torch.exp(torch.distributions.Normal(0.0, 1.0).log_prob(a) - torch.special.log_ndtr(a))
        y = mu - var / tot * lam
        model.posterior(X[:1])                        # the prediction caches conditioning needs
        mc = model.condition_on_observations(X, y.reshape(-1, 1))
    mc.eval()
    info = dict(n=int(len(y)), mu=mu.tolist(), sd=var.sqrt().tolist(), bound=c.tolist(), imputed=y.tolist(),
                p_above=(1.0 - torch.special.ndtr(a)).tolist())
    return mc, info


# ================================================================================================== the models

SAAS_SEEDED = False     # saasbo7's NUTS key: False, JAX key 0 at every fit (the pilot); True (stage 0's arms_s0.install),
#                         seed*7919 + n_fit, the fit's own


class Fit:
    """One measured quantity's model, refitted at growing intervals and conditioned on new rows in between.

    ``kind='gp'``: BoTorch's ``SingleTaskGP`` (its default kernel and priors, ``Standardize``), fitted by
    ``fit_gpytorch_mll``; new rows by ``condition_on_observations``. ``kind='saas'``: ``SaasFullyBayesianSingleTaskGP``
    fitted by ``fit_fully_bayesian_model_nuts`` at BoTorch's defaults; new rows by ``condition_on_observations`` (every
    draw conditioned). A refit when the rows have grown by ``growth`` since the last (and always below
    ``n_min`` rows); ``growth=0`` refits at every new row."""

    def __init__(self, name, kind="gp", growth=0.10, n_min=8, seed=0):
        self.name, self.kind, self.growth, self.n_min, self.seed = name, kind, float(growth), int(n_min), int(seed)
        self.model = None
        self.X = self.Y = None
        self.n_fit = 0
        self.log = []                 # (rows, what, seconds)
        self.mcmc = None

    def _new(self, X, Y):
        torch = _t()
        from botorch.models.transforms import Normalize, Standardize
        d = X.shape[1]
        bounds = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
        if self.kind == "saas":
            from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
            return SaasFullyBayesianSingleTaskGP(X, Y, input_transform=Normalize(d, bounds=bounds),
                                                 outcome_transform=Standardize(1))
        from botorch.models import SingleTaskGP
        return SingleTaskGP(X, Y, input_transform=Normalize(d, bounds=bounds), outcome_transform=Standardize(1))

    def _fit(self, X, Y):
        torch = _t()
        t0 = time.perf_counter()
        torch.manual_seed(self.seed * 7919 + self.n_fit)
        m = self._new(X, Y)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if self.kind == "saas":
                from botorch.fit import fit_fully_bayesian_model_nuts
                # NUTS runs in NumPyro, which ignores torch's seed above: without ``seed`` every chain, in every run,
                # starts from JAX key 0 (the pilot's saasbo7). Stage 0 (``arms_s0.install``) sets SAAS_SEEDED, so each
                # chain gets this fit's own key, as gpbo7_cal's do (calib606._FitNUTS); review 2, 2026-12-31.
                kw = dict(seed=int(self.seed * 7919 + self.n_fit) % (1 << 31)) if SAAS_SEEDED else {}
                fit_fully_bayesian_model_nuts(m, disable_progbar=True, **kw)
            else:
                from botorch.fit import fit_gpytorch_mll
                from gpytorch.mlls import ExactMarginalLogLikelihood
                fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
        m.eval()
        self.n_fit_rows = len(X)
        self.n_fit += 1
        self.log.append((len(X), "fit", round(time.perf_counter() - t0, 4)))
        return m

    def _rebuild(self, X, Y):
        """All rows, the last fit's hyperparameters kept (a fallback if conditioning fails; a SAAS model is refitted)."""
        if self.kind == "saas":
            return self._fit(X, Y)
        t0 = time.perf_counter()
        m = self._new(X, Y)
        m.load_state_dict(self.model.state_dict(), strict=False)
        m.eval()
        self.log.append((len(X), "rebuild", round(time.perf_counter() - t0, 4)))
        return m

    def update(self, X, Y):
        """The model for rows (X, Y): refit, condition or keep. Returns what was done ('fit', 'cond', 'rebuild',
        'same')."""
        torch = _t()
        X = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
        Y = torch.as_tensor(np.asarray(Y, float), dtype=torch.double).reshape(-1, 1)
        n = len(X)
        prev = self.X
        append = prev is not None and n >= len(prev) and torch.equal(X[:len(prev)], prev) and \
            torch.equal(Y[:len(prev)], self.Y)
        if self.model is not None and append and n == len(prev):
            return "same"
        need = self.model is None or not append or n < self.n_min or \
            n >= math.ceil(self.n_fit_rows * (1.0 + self.growth)) or self.growth <= 0
        if need:
            self.model = self._fit(X, Y)
            what = "fit"
        else:
            t0 = time.perf_counter()
            Xn, Yn = X[len(prev):], Y[len(prev):]
            try:
                with torch.no_grad():
                    self.model.posterior(Xn[:1])             # the prediction caches conditioning needs
                    m = self.model.condition_on_observations(Xn, Yn)
                m.eval()
                self.model = m
                what = "cond"
                self.log.append((n, "cond", round(time.perf_counter() - t0, 4)))
            except Exception:                                 # noqa: BLE001 (a failed update: rebuild with the same hyperparameters)
                self.model = self._rebuild(X, Y)
                what = "rebuild"
        self.X, self.Y = X, Y
        return what

    def hyper(self) -> dict:
        m = self.model
        out = dict(n=int(len(self.X)), n_fit_rows=int(getattr(self, "n_fit_rows", 0)))
        try:
            ls = m.covar_module.lengthscale if hasattr(m.covar_module, "lengthscale") else \
                m.covar_module.base_kernel.lengthscale
            out["ls"] = ls.detach().reshape(-1, ls.shape[-1]).median(0).values.tolist()
            out["noise"] = float(m.likelihood.noise.detach().reshape(-1).median())
        except Exception:                                     # noqa: BLE001
            pass
        return out


class MadeModel:
    """P(the lot gives the powder its next step needs | composition, atomizer settings): a GP classifier, BoTorch's
    ``SingleTaskVariationalGP`` with gpytorch's ``BernoulliLikelihood`` (probit), every training row an inducing point
    up to ``M``, fitted by ``fit_gpytorch_mll`` on the variational ELBO. Refitted when its rows have grown by
    ``growth`` (or at a first failure); between refits new rows are not yet in it (a variational GP has no exact
    conditioning). Before the first failure there is nothing to learn: P = 1."""

    M = 128

    def __init__(self, cols, growth=0.10, seed=0):
        self.cols, self.growth, self.seed = list(cols), float(growth), int(seed)
        self.model = None
        self.n_fit_rows = 0
        self.n_fail_fit = 0
        self.log = []
        self.errors = []              # (rows, failures, the error) of each fit that raised (round 8)

    def update(self, X, y):
        torch = _t()
        X = np.asarray(X, float)
        y = np.asarray(y, float)
        n, nf = len(y), int((y < 0.5).sum())
        if nf == 0:
            self.model = None
            return "none"
        if self.model is not None and n < math.ceil(self.n_fit_rows * (1 + self.growth)) and \
                not (self.n_fail_fit == 0 and nf > 0):
            return "same"
        from botorch.fit import fit_gpytorch_mll
        from botorch.models import SingleTaskVariationalGP
        from botorch.models.transforms import Normalize
        from gpytorch.likelihoods import BernoulliLikelihood
        from gpytorch.mlls import VariationalELBO
        t0 = time.perf_counter()
        torch.manual_seed(self.seed * 104729 + n)
        Xt = torch.as_tensor(X[:, self.cols], dtype=torch.double)
        yt = torch.as_tensor(y, dtype=torch.double).reshape(-1, 1)
        d = Xt.shape[1]
        bounds = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
        m = SingleTaskVariationalGP(Xt, yt, likelihood=BernoulliLikelihood(), num_outputs=1,
                                    inducing_points=min(n, self.M), input_transform=Normalize(d, bounds=bounds))
        mll = VariationalELBO(m.likelihood, m.model, num_data=n)
        err = None
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                fit_gpytorch_mll(mll)
            except Exception as e:                             # noqa: BLE001 (recorded below, never swallowed)
                err = f"{type(e).__name__}: {e}"[:400]
        if err is not None:
            # round 8 (issue 593's item 4): a failed fit is recorded and its unfitted model is never used. The last
            # good fit stays (or P = 1 if there is none), and the next row tries again
            if not hasattr(self, "errors"):
                self.errors = []
            self.errors.append((n, nf, err))
            self.log.append((n, nf, round(time.perf_counter() - t0, 4), "error"))
            if self.model is None:
                self.n_fit_rows, self.n_fail_fit = 0, 0
            return "error"
        m.eval()
        self.model, self.n_fit_rows, self.n_fail_fit = m, n, nf
        self.log.append((n, nf, round(time.perf_counter() - t0, 4)))
        return "fit"

    def log_p(self, X):
        """log P(made) at unit rows X (N, d), differentiable."""
        torch = _t()
        if self.model is None:
            return torch.zeros(X.shape[0], dtype=X.dtype)
        post = self.model.posterior(X[:, self.cols])
        mu = post.mean.reshape(-1)
        var = post.variance.reshape(-1)
        return torch.special.log_ndtr(mu / torch.sqrt(1.0 + var))


# ================================================================================================== the acquisition
def _desir_t(x, lo, hi):
    return ((x - lo) / (hi - lo)).clamp(0.0, 1.0)


SCORE = "u"                     # round 8's ablation (c): ``Acq(models={SCORE: model})``, a GP of the utility itself


class Acq:
    """The acquisition ``acqopt.optimize`` maximizes: log qLogNEI(x | baseline, pending) + log P(made | x) - log cost(x),
    qLogNEI (BoTorch, ``incremental=True``) on the quantity models, the planner's utility as the objective and the
    density bar and crack-free rule as constraints (``eta`` = 1e-3 of each constraint's scale, BoTorch's default
    temperature). Exact values for designs in their own units (``__call__``), differentiable ones in alphabetical unit
    coordinates (``torch_unit``).

    Round 8's ablations (item 5, ``out/twin6/checks/acqopt591/round8/ablate/``), each off by default, so that without
    them the acquisition is the one above exactly: ``use_made=False`` drops log P(made) (the classifier is still fitted
    and ``parts`` still reports it); ``constraints=False`` drops the density bar and crack-free constraints (the
    utility is valued as if every part met them; the porosity and crack models stay in the model list, unused, so the
    other outputs' samples are the same); ``models={SCORE: model}``: one model of the planner's utility itself in place
    of the quantity models, the objective that output and no constraints (the bar is inside the score);
    ``incumbent="best_f"``: BoTorch's ``qLogExpectedImprovement`` at ``best_f`` (the best observed utility) in place of
    qLogNEI's noisy incumbent, with the same objective, constraints, sampler and designs in flight (``X_pending``).

    **The mineral-burden cap** (``MBS_ZERO``, PR 606): for aluminum the objective is 0 wherever the design's
    mineral-burden score is above ``AL_MBS_MAX``, the rule of the planner's own score (``policies.al_obs_utility``)
    and of the truth, computed from the amounts in X by ``usgs.mineral_burden``'s formula (``mbs_row``). The objective
    is evaluated on every row BoTorch passes it, so the cap applies alike to the baseline (qLogNEI's incumbent), the
    designs in flight (``X_pending``), the candidates, ``bofn7``'s reprints (its objective is this one) and the
    recommendation rule (``recommend``, ``confirm606``), and with either set of models (the quantity models or the score
    model ``SCORE``, which can smooth over the zeros its rows hold). Before it, a tested design above the cap counted at
    its uncapped utility. ``MBS_ZERO = False`` only reproduces the runs made before the fix."""

    kind = "qlognei_made_per_usd"
    MC = 64
    PRUNE_PENDING = True
    MBS_ZERO = True

    def __init__(self, campaign, models, base, pending, made, cost, dom, seed=0, ref_rate=9.0, mc=None,
                 use_made=True, constraints=True, incumbent="noisy", best_f=None, scatter=False):
        torch = _t()
        from botorch.acquisition.logei import qLogNoisyExpectedImprovement
        from botorch.acquisition.objective import GenericMCObjective
        from botorch.models.model_list_gp_regression import ModelListGP
        from botorch.sampling import SobolQMCNormalSampler
        if incumbent not in ("noisy", "best_f"):
            raise ValueError(f"incumbent must be 'noisy' or 'best_f', not {incumbent!r}")
        if incumbent == "best_f" and best_f is None:
            raise ValueError("incumbent='best_f' needs best_f (the best observed utility)")
        self.dom, self.cost, self.made, self.campaign = dom, cost, made, campaign
        self.use_made, self.incumbent = bool(use_made), incumbent
        self.n_eval = 0
        al = campaign == "flaime_al"
        score = SCORE in models
        names = (SCORE,) if score else (AL_OUT if al else CU_OUT)
        ix = {k: i for i, k in enumerate(names)}
        hi = torch.as_tensor(dom.hi, dtype=torch.double)
        crow = torch.as_tensor(cmdri_row(dom), dtype=torch.double)
        mrow = torch.as_tensor(mbs_row(dom), dtype=torch.double)
        cap = al and bool(self.MBS_ZERO)
        ni = dom.ix.get("Ni")
        ref_c = usgs.mineral_burden({"Al": 89.65, "Si": 10.0, "Mg": 0.35})["cmdri_log"]

        def over_cap(X):
            """Rows of X (unit coordinates, (..., d)) above the mineral-burden cap: MBS_lin = sum_i NIR_i (c_i / c_Al)
            w_i / 100 > ``AL_MBS_MAX`` (``policies.al_obs_utility``'s rule; ``AL_MBS_TOL`` for round-off). (...)"""
            return ((X[..., :dom.E] * hi) * mrow).sum(-1) > AL_MBS_MAX + AL_MBS_TOL

        def objective(Z, X=None):
            # a fully Bayesian model's samples carry its MCMC draws as a batch dimension just before q (``MCMC_DIM``),
            # which X does not: the terms computed from X get that dimension too (saasbo7, and gpbo7_cal's porosity)
            xb = (lambda t: t.unsqueeze(-2)) if (X is not None and Z.dim() == X.dim() + 2) else (lambda t: t)
            if score:
                u = Z[..., 0]
            else:
                ys = Z[..., ix["ys"]]
                el = torch.exp(Z[..., ix["log_el"]])
                if al:
                    w = X[..., :dom.E] * hi
                    cm = (w * crow).sum(-1)
                    dc = xb(_desir_t(1.5 * ref_c - cm, 0.0, 1.5 * ref_c))
                    u = (_desir_t(ys, 150.0, 400.0) * _desir_t(el, 2.0, 15.0) * dc).clamp_min(0.0) ** (1.0 / 3.0)
                else:
                    rate = torch.exp(Z[..., ix["log_rate"]])
                    w_ni = xb(X[..., ni] * hi[ni])
                    u = (_desir_t(ys, 100.0, 400.0) * _desir_t(el, 5.0, 35.0)
                         * _desir_t(3.0 * ref_rate - rate, 0.0, 2.5 * ref_rate)
                         * _desir_t(30.0 - w_ni, 0.0, 30.0)).clamp_min(0.0) ** 0.25
            if cap:
                # PR 606: 0 above the cap, as the planner's score and the truth give (``MBS_ZERO``). Rows under it keep
                # their value bit for bit, so a decision with no row above the cap is the one made before the fix
                if X is None:
                    raise ValueError("the mineral-burden cap is computed from the designs: the objective needs X")
                u = torch.where(xb(over_cap(X)), torch.zeros((), dtype=u.dtype), u)
            return u

        lp = math.log(1.0 - (AL_DENSE if al else CU_DENSE))
        lc = math.log(CRACK_FREE + CRACK_OFF)
        cons = [lambda Z: Z[..., ix["log_por"]] - lp, lambda Z: Z[..., ix["log_crack"]] - lc] \
            if (constraints and not score) else []
        if cons and scatter:
            # stage 0 (``noisefix606``, V1): the bars apply to a new build, the latent sample plus a draw of the model's
            # noise (the porosity model's, the crack model's learned extra), from fixed draws shared by every candidate
            from twin.opt import noisefix606 as NF
            cons = NF.scatter_cons(al, models, ix, seed=int(seed) % (1 << 30))
        self.scatter = NF.scatter_info(cons) if (cons and scatter) else None
        self.objective_fn, self.cons = objective, cons          # round 8: the recommendation rule (``recommend``)
        self.over_cap = over_cap if cap else None               # PR 606: the cap's rule on unit rows (None: off)
        self.model = ModelListGP(*[models[k] for k in names])
        Xb = torch.as_tensor(np.asarray(base, float), dtype=torch.double).reshape(-1, dom.d)
        Xp = torch.as_tensor(np.asarray(pending, float), dtype=torch.double).reshape(-1, dom.d)
        obj = GenericMCObjective(objective)
        from botorch.posteriors.fully_bayesian import MCMC_DIM
        from botorch.utils.transforms import is_ensemble
        mdim = MCMC_DIM if is_ensemble(self.model) else None        # as BoTorch prunes for fully Bayesian models
        self.n_base, self.n_pend0 = int(len(Xb)), int(len(Xp))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if len(Xp) and self.PRUNE_PENDING:
                # designs in flight that are (almost) never the best of the baseline and the designs in flight under
                # the posterior add nothing to the incumbent: BoTorch's own pruning (``prune_inferior_points``, as
                # ``prune_baseline`` does for the baseline), on both sets together, before they become X_pending
                from botorch.acquisition.utils import prune_inferior_points
                both = torch.cat([Xb, Xp])
                torch.manual_seed(int(seed) % (1 << 31))
                kept = prune_inferior_points(model=self.model, X=both, objective=obj, constraints=cons or None,
                                             marginalize_dim=mdim)
                keep = (kept.unsqueeze(1) == Xp.unsqueeze(0)).all(-1).any(0)
                Xp = Xp[keep]
            self.sampler = SobolQMCNormalSampler(sample_shape=torch.Size([int(mc or self.MC)]), seed=int(seed))
            if incumbent == "best_f":                       # round 8's ablation (d): EI at the best observed utility
                from botorch.acquisition.logei import qLogExpectedImprovement
                self.acqf = qLogExpectedImprovement(model=self.model, best_f=float(best_f), sampler=self.sampler,
                                                    objective=obj, constraints=cons or None, eta=1e-3,
                                                    X_pending=Xp if len(Xp) else None)
            else:
                self.acqf = qLogNoisyExpectedImprovement(model=self.model, X_baseline=Xb, sampler=self.sampler,
                                                         objective=obj, constraints=cons or None, eta=1e-3,
                                                         X_pending=Xp if len(Xp) else None, prune_baseline=True,
                                                         cache_root=True, incremental=True, marginalize_dim=mdim)
        self.n_pend = int(len(Xp))
        self.n_base_kept = int(self.acqf.X_baseline.shape[-2]) if hasattr(self.acqf, "X_baseline") else None
        self.chunk = 8 if mdim is not None else 256

    def torch_unit(self, X):
        torch = _t()
        self.n_eval += len(X)
        hi = torch.as_tensor(self.dom.hi, dtype=X.dtype)
        v = self.acqf(X.unsqueeze(-2))
        if getattr(self, "use_made", True):
            v = v + self.made.log_p(X)
        return v - torch.log(self.cost.torch(X[:, :self.dom.E] * hi))

    def __call__(self, Z, chunk: int | None = None) -> np.ndarray:
        torch = _t()
        # a fully Bayesian model holds every candidate's joint posterior with the baseline once per MCMC draw: 64 at
        # once took saasbo7 past 3 GB at 88-148 rows (round 7), so it scores 8 at a time
        chunk = chunk or self.chunk
        Z = np.atleast_2d(np.asarray(Z, float))
        U = self.dom.to_unit(Z)
        out = np.empty(len(Z))
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for i in range(0, len(Z), chunk):
                X = torch.as_tensor(U[i:i + chunk], dtype=torch.double)
                out[i:i + chunk] = self.torch_unit(X).numpy()
        return out

    def parts(self, Z) -> dict:
        torch = _t()
        Z = np.atleast_2d(np.asarray(Z, float))
        X = torch.as_tensor(self.dom.to_unit(Z), dtype=torch.double)
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            nei = self.acqf(X.unsqueeze(-2)).numpy()
            lpm = self.made.log_p(X).numpy()
            post = self.model.posterior(X)
            mu = post.mean.numpy()
            sd = post.variance.clamp_min(0).sqrt().numpy()
        return dict(log_nei=nei, log_p_made=lpm, cost=self.cost(Z), mu=mu, sd=sd,
                    log_ei=nei)


# ================================================================================================== the planners
class _BO7(GG._Opt):
    """``gpbo_ga._Opt``'s search with this module's models and acquisition (see the module docstring)."""

    KIND = "gp"                       # the quantity models: 'gp' (SingleTaskGP) or 'saas' (SAAS, NUTS)
    # the search: gpbo_ga's GA, 64 designs for 50 generations, and no polish (round 8, item 3: at the day 214 and 270
    # points of round 7's paired run, the GA's length is what helps; the 40-step polish added 0.3 in log acquisition
    # after 25 or 50 generations at half the search's time, 0.05 after 100; this matches round 7's 25 generations
    # plus polish at day 214 and beats it by 0.34 at day 270, at the same time; out/twin6/checks/acqopt591/round8/
    # search/). Round 7's search: dict(pop=64, gens=25, n_seed=12, polish_top=1, polish_rand=0, polish_iter=40)
    GA = dict(pop=64, gens=50, n_seed=12, polish_top=0, polish_rand=0, polish_iter=40)
    REFIT_GROWTH = 0.10               # refit a model's hyperparameters when its rows have grown by this share
    REFIT_GROWTH_BY = None            # per quantity, e.g. {"log_por": 0.05}; None: REFIT_GROWTH for every model (round 8,
                                      # item 6: out/twin6/checks/acqopt591/round8/calib/calib.md)
    REFIT_MIN = 8                     # and at every new row below this many
    MBS_CAP = True                    # aluminum: the mineral-burden limit as a linear limit of the search
    N_MIN_TESTS = 3                   # designs tested before the models rank designs (the old start until then)
    WARM_GENS = 0                     # > 0: a search's later picks start from the previous pick's last population
                                      # (its best pop - 4, and 4 new draws) and run this many generations instead of
                                      # GA["gens"] (round 8, item 7: at 25, half those picks' CPU and no loss at the
                                      # day 214, 270 and 330 points; out/twin6/checks/acqopt591/round8/warm/). Off: as
                                      # round 8's paired runs
    REPLAN_H = 24.0                   # search at most once a simulated day, sooner when its picks run out (0: every
                                      # time the work in flight changes, which in the automated lab is 4-8 times a day)
    MC = 128

    def _setup_opt(self):
        first = getattr(self, "dom", None) is None
        super()._setup_opt()
        if first:
            if self.al and self.MBS_CAP:
                add_cap(self.dom, mbs_row(self.dom), AL_MBS_MAX, f"MBS <= {AL_MBS_MAX}")
            names = AL_OUT if self.al else CU_OUT
            from twin.opt import noisefix606 as NF
            self.noise_mode = NF.MODE                         # stage 0: read once, kept (and checkpointed)
            self.fits = {k: Fit(k, self.KIND, (self.REFIT_GROWTH_BY or {}).get(k, self.REFIT_GROWTH), self.REFIT_MIN,
                                seed=int(self.seed) * 31 + i) for i, k in enumerate(names)}
            if self.al and NF.fixed(self) and self.KIND == "gp":
                # V2 + V3: the crack model on each build's nine-cube mean with its known variance and a learned extra
                # (a fully Bayesian SAAS model can't take both; saasbo7 keeps its own learned noise on V2's rows)
                f = self.fits["log_crack"]
                self.fits["log_crack"] = NF.FixedNoiseFit(f.name, "gp", f.growth, f.n_min, seed=f.seed)
            self.made_m = MadeModel(list(range(self.dom.E + 3)), self.REFIT_GROWTH, seed=int(self.seed))
            self.counts.update(fit=0, cond=0, rebuild=0, made_fit=0)
        self.node = getattr(self, "node", None)
        if self.node is not None:
            self.node.max_n = None

    def _informative(self, v):
        """Whether the models can rank designs: at least ``N_MIN_TESTS`` designs tested (their measured quantities;
        the score may still be 0 everywhere), the initial designs made."""
        if self.init is None or self.init:
            return False
        n = len(v["tests"]) if self.al else sum(
            1 for D in v["deposits"].values() if D["mode"] == "blown_large" and isinstance(D.get("tensile"), dict)
            and isinstance(D.get("immersion"), dict))
        return n >= self.N_MIN_TESTS

    def data(self, v) -> Data:
        return data_al(self, v, self.dom) if self.al else data_cu(self, v, self.dom)

    def scatter_on(self) -> bool:
        """Stage 0's V1: the acquisition's bars apply to a new build (``noisefix606``)."""
        from twin.opt import noisefix606 as NF
        return NF.fixed(self)

    def update_models(self, D: Data):
        what = {}
        for k, f in self.fits.items():
            X, Y = D.q[k]
            if not len(X):
                return None
            if (getattr(D, "yvar", None) or {}).get(k) is not None and hasattr(f, "V"):
                w = f.update(np.array(X), np.array(Y), np.array(D.yvar[k]))      # V3: each row's known variance
            else:
                w = f.update(np.array(X), np.array(Y))
            what[k] = w
            if w in ("fit", "cond", "rebuild"):
                self.counts[w] += 1
                self._charge_fit(w, len(X))
        mw = self.made_m.update(np.array(D.made[0]) if D.made[0] else np.zeros((0, self.dom.d)),
                                np.array(D.made[1]))
        if mw == "fit":
            self.counts["made_fit"] += 1
        elif mw == "error":
            self.counts["made_fit_error"] = self.counts.get("made_fit_error", 0) + 1
        what["made"] = mw
        return what

    def acq_draws(self) -> int:
        """Hyperparameter draws the acquisition carries, for its thinking time: 16 for saasbo7's fully Bayesian models
        (NUTS at BoTorch's defaults keeps 16), 1 for MAP models. A hook so that an arm with one fully Bayesian model
        among MAP ones (``arms606.GPBO7Cal``) is charged for the ensemble its acquisition becomes."""
        return 16 if self.KIND == "saas" else 1

    def _charge_fit(self, what, n):
        led = getattr(self, "think", None)
        if led is None:
            return
        from twin.opt import think6
        d = self.dom.d
        if what == "fit":
            think6.charge(led, "fit", think6.nuts_s(n, d) if self.KIND == "saas" else think6.map_fit_s(n, d))
        else:
            think6.charge(led, "rebuild", think6.rebuild_s(n, d))

    CU_RATE = "rinf"                  # copper's corrosion term: "rinf" (step 6) or "r30" (the old planners' rule)
    # round 8 (issue 593's item 4): copper's interim corrosion readings as upper-censored rows of the rate model in
    # the acquisition (``cu_censored_rows``, ``censored_model``). Off: round 7's rows (a coupon's rate is a row only
    # once its day-30 result is back)
    CU_CENSORED = False

    def acq_models(self, D) -> dict:
        """The quantity models the acquisition uses: the fitted ones, and with ``CU_CENSORED`` copper's rate model
        with the censored rows of ``D`` added (``censored_model``; the fitted model itself keeps only exact rows, so
        its refit schedule is unchanged)."""
        models = {k: f.model for k, f in self.fits.items()}
        cz = (getattr(D, "cens", None) or {}).get("log_rate") if (self.CU_CENSORED and not self.al) else None
        if self.CU_CENSORED and not self.al:
            self.last_cens = None
        if cz and len(cz[0]):
            models["log_rate"], info = censored_model(models["log_rate"], cz[0], cz[1], cz[2])
            self.counts["cens_rows"] = self.counts.get("cens_rows", 0) + info["n"]
            self.last_cens = dict(info, ids=[int(i) if isinstance(i, (int, np.integer)) else str(i) for i in cz[3]])
        return models

    def acq_kw(self, D) -> dict:
        """Extra keyword arguments of every ``Acq`` a decision builds (PR 606: ``arms606.GPBO7EI`` passes round 8's
        ablation (d), ``incumbent="best_f"``). None for ``gpbo7``, so its acquisition is unchanged."""
        return {}

    def cu_ref_rate(self, v):
        """Copper's reference rate and its scale (``cu_reference``); ``CU_RATE="r30"`` keeps the old rule."""
        return cu_reference(v) if self.CU_RATE == "rinf" else ("r30", CU_REF_PRIOR, 1.0)

    def propose(self, v, n):
        self._setup_opt()
        if self.OLD_START and not self._informative(v):
            self.counts["old_start"] = self.counts.get("old_start", 0) + 1
            return P3.GPBO3.propose(self, v, n)
        self.advance2(v)
        acts = self.take(n)
        if len(acts) >= n or not self.can_start_new(v):
            return acts[:n]
        obs = self.observed(v)
        inflight, failed = self.work_state(v, obs, acts)
        self.counts["failed"], self.counts["inflight"] = len(failed), len(inflight)
        state = (len(obs), len(v["builds"]) if self.al else len(v["deposits"]), len(v["lots"]), tuple(inflight))
        if getattr(self, "_cache_state", None) == state and self._cache:
            return acts + [dict(a) for a in self._cache[:n - len(acts)]]
        if self.REPLAN_H and getattr(self, "_cache", None) and v["now_h"] - getattr(self, "_cache_t", -1e9) < self.REPLAN_H:
            # a daily plan (``REPLAN_H``): within a day of the last search, offer what is left of its picks, less any
            # that are now started (made, failed or in flight: net3's distance from them); re-plan when none is left
            started = sorted({L["design"] for L in v["lots"].values()} | set(inflight) | {d for d, _ in obs}, key=str)
            left = self._cache
            if started:
                U = self.dom.comp_u(np.array([self.dom.from_design(v["design_inputs"][d]) for d in started]))
                g = self.dom.taboo_g(np.array([self.dom.from_design(a["design"]) for a in left]), [(U, self.D_TAKEN)])
                left = [a for a, gi in zip(left, g) if not np.any(gi > 0)]
            if left:
                self.counts["replan_held"] = self.counts.get("replan_held", 0) + 1
                self._cache_state, self._cache = state, [dict(a) for a in left]
                return acts + [dict(a) for a in left[:n - len(acts)]]
        t0 = time.perf_counter()
        D = self.data(v)
        what = self.update_models(D)
        if what is None:
            return P3.GPBO3.propose(self, v, n)
        t_fit = time.perf_counter() - t0
        dom = self.dom
        Zp = [dom.from_design(v["design_inputs"][d]) for d in inflight]
        Xp = dom.to_unit(np.array(Zp)) if Zp else np.zeros((0, dom.d))
        cost = AO.CostModel.from_view(self, v, dom, self.opt_rng)
        # net3's distances from every design started (made, failed or in flight) and from the decision's picks
        started = sorted({L["design"] for L in v["lots"].values()} | set(inflight) | {d for d, _ in obs}, key=str)
        U_made = dom.comp_u(np.array([dom.from_design(v["design_inputs"][d]) for d in started])) if started else \
            np.zeros((0, dom.E))
        seedZ = self._seeds(v, obs)
        n0 = len(acts)
        picked, picks = [], []
        n_eval = n_ga = n_pol = n_search = 0
        pend = list(Xp)
        last_pop = None
        models = self.acq_models(D)
        for i in range(self.N_PICK):
            acq = Acq(self.key, models, D.base, np.array(pend), self.made_m, cost,
                      dom, seed=int(self.opt_rng.integers(1 << 30)), ref_rate=getattr(D, 'cu_ref', (None, 9.0))[1], mc=self.MC,
                      scatter=self.scatter_on(), **self.acq_kw(D))
            gseed = int(self.opt_rng.integers(1 << 30))
            taboo = [(U_made, self.D_TAKEN), (dom.comp_u(np.array(picked)) if picked else np.zeros((0, dom.E)),
                                              self.D_BATCH)]
            cfg, seeds_i = self.cfg, seedZ
            if self.WARM_GENS and last_pop is not None and len(last_pop):
                n_w = min(len(last_pop), self.cfg.pop - 4)
                cfg = AO.GAConfig(**dict(self.GA, gens=int(self.WARM_GENS), n_seed=n_w))
                seeds_i = last_pop[:n_w]
                self.counts["warm"] = self.counts.get("warm", 0) + 1
            res = AO.optimize(acq, dom, seeds_i, seed=gseed, cfg=cfg, exclude=np.array(picked) if picked else None,
                              taboo=taboo)
            last_pop = res.get("pop")
            self._last_scatter = getattr(acq, "scatter", None)
            n_eval += acq.n_eval
            n_search += 1
            n_ga += res.get("ga_acq_evals", 0)
            n_pol += acq.n_eval - res.get("ga_acq_evals", 0)
            z = res["z"]
            if z is None:
                self.counts["none"] += 1
                break
            self.counts["polished" if res["source"] == "ga+polish" else "ga_only"] += 1
            zg = dom.to_grid(z)
            if zg is not None and np.any(dom.taboo_g(zg[None], taboo) > 0):
                zg = None
            if zg is None:
                self.counts["off_grid"] += 1
            else:
                z = zg
                res["value"] = float(acq(z[None])[0])
            parts = acq.parts(z[None])
            a = P2._ann(self.powder_action(dom.to_design(z), v=v), WHY, float(np.exp(res["value"])),
                        log_acq=float(res["value"]), log_nei=float(parts["log_nei"][0]),
                        p_made=float(np.exp(parts["log_p_made"][0])), cost=float(parts["cost"][0]))
            acts.append(a)
            picks.append(dict(z=z.tolist(), value=res["value"], source=res["source"], ga_value=res.get("ga_value"),
                              log_nei=float(parts["log_nei"][0]), log_p_made=float(parts["log_p_made"][0]),
                              cost=float(parts["cost"][0]), mu=parts["mu"][0].tolist(), sd=parts["sd"][0].tolist(),
                              k=int(dom.counts(z)[0]), edge=float(_edge_share(dom, z))))
            picked.append(z)
            pend.append(dom.to_unit(z)[0])
        self.counts["decisions"] += 1
        self.counts["picks"] += len(picks)
        self.counts["evals"] += n_eval
        self._cache_state, self._cache = state, [dict(a) for a in acts[n0:]]
        self._cache_t = v["now_h"]
        led = getattr(self, "think", None)
        if led is not None:
            from twin.opt import think6
            nrow = sum(len(D.q[k][0]) for k in D.q) // max(len(D.q), 1) + len(pend)
            think6.charge(led, "acq", GG.opt_acq_s(nrow, n_ga, n_pol, self.acq_draws(), n_search))
        wall = time.perf_counter() - t0
        self._log7(v, D, Xp, what, picks, t_fit, wall)
        self.n_dec += 1
        return acts[:n]

    def _log7(self, v, D, Xp, what, picks, t_fit, wall):
        self.last_decision = dict(day=round(v["now_h"] / 24.0, 4), n_base=len(D.base), n_q={k: len(D.q[k][0]) for k in D.q},
                                  n_lots=len(D.made[1]), n_fail_lots=int(sum(1 for y in D.made[1] if y < 0.5)),
                                  pending=int(len(Xp)), what=what, picks=picks, fit_s=round(t_fit, 4),
                                  wall_s=round(wall, 4), cu_ref=getattr(D, "cu_ref", None),
                                  noise=getattr(self, "noise_mode", "pilot"), scatter=getattr(self, "_last_scatter", None))
        if self.CU_CENSORED and not self.al:                  # round 8: the censored rows this decision used
            self.last_decision["cens"] = getattr(self, "last_cens", None)
        if not self.log.on:
            return
        rec = dict(campaign=self.key, policy=self.name, seed=int(self.seed), **self.last_decision,
                   best_obs=max(D.obs) if D.obs else None,
                   hyper={k: f.hyper() for k, f in self.fits.items()}, made_log=self.made_m.log[-1:] or None,
                   fit_log={k: f.log[-1:] for k, f in self.fits.items()}, versions=GG._versions())
        arr = dict(made_X=np.array(D.made[0]), made_y=np.array(D.made[1]), base=np.array(D.base), Xp=np.asarray(Xp),
                   obs=np.array(D.obs))
        for k in D.q:
            arr[f"{k}_X"] = np.array(D.q[k][0])
            arr[f"{k}_Y"] = np.array(D.q[k][1])
        self.log.write(rec, arr)


def _edge_share(dom, z, tol=0.05) -> float:
    """The share of a design's process settings within ``tol`` of a bound (on the unit scale, log where the variable
    is)."""
    u = dom.to_unit(np.asarray(z, float))[0, dom.E:]
    return float(np.mean((u <= tol) | (u >= 1 - tol)))


class GPBO7(_BO7, P3.GPBO3):
    name = "gpbo7"


def _saas_cls():
    from twin.opt import saas6

    class SAASBO7(_BO7, saas6._saasbo_cls()):
        """``gpbo7`` with each quantity model a SAAS GP fitted by NUTS (``KIND = 'saas'``); the old SAASBO's start."""
        name = "saasbo7"
        KIND = "saas"

    return SAASBO7


class RandomFiltered(GG.RandomUniform):
    """Random search with gpbo7's two failure filters (round 8 of issue 591, item 5): random search's uniform draws
    (``RandomUniform``: the same constrained region, the same grid, the same steps after the powder), of which only
    those the planner's own models expect to work are proposed: P(made) from gpbo7's "made" classifier
    (``MadeModel``) and P(density bar met) and P(crack-free) from gpbo7's porosity and crack models (``Fit``: BoTorch
    ``SingleTaskGP``s, refitted at the same growth), each at least ``P_MIN``. If fewer than a call needs pass, the most
    likely to pass of the rest fill the call. No utility model: this arm shows how much of gpbo7's gain is avoiding
    failures and how much is choosing better alloys. The constraint probabilities are the posterior's, Phi((bar -
    mu) / sd), as qLogNEI's constraints weigh them."""
    name = "random_filtered"
    N_CAND = 256
    P_MIN = 0.5
    REFIT_GROWTH, REFIT_MIN, REFIT_GROWTH_BY = _BO7.REFIT_GROWTH, _BO7.REFIT_MIN, _BO7.REFIT_GROWTH_BY

    def _setup_opt(self):
        first = getattr(self, "dom", None) is None
        super()._setup_opt()
        if first:
            from twin.opt import noisefix606 as NF
            self.noise_mode = NF.MODE                         # stage 0: read once, kept
            self.fits = {k: Fit(k, "gp", (self.REFIT_GROWTH_BY or {}).get(k, self.REFIT_GROWTH), self.REFIT_MIN,
                                seed=int(self.seed) * 31 + i) for i, k in enumerate(("log_por", "log_crack"))}
            if self.al and NF.fixed(self):                    # V2 + V3, as gpbo7's
                f = self.fits["log_crack"]
                self.fits["log_crack"] = NF.FixedNoiseFit(f.name, "gp", f.growth, f.n_min, seed=f.seed)
            self.made_m = MadeModel(list(range(self.dom.E + 3)), self.REFIT_GROWTH, seed=int(self.seed))
            self.counts.update(filt_calls=0, filt_cands=0, filt_kept=0, filt_short=0, filt_models=0)

    def p_pass(self, v, Z) -> np.ndarray:
        """(N, 3): P(made), P(density bar met), P(crack-free) at designs Z (the domain's units), from the planner's own
        measurements in view ``v``."""
        torch = _t()
        from torch.distributions import Normal
        from twin.opt import noisefix606 as NF
        on = NF.fixed(self)
        D = data_al(None, v, self.dom, nine=on) if self.al else data_cu(None, v, self.dom)
        X = torch.as_tensor(self.dom.to_unit(np.asarray(Z, float)), dtype=torch.double)
        P = np.ones((len(Z), 3))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if D.made[0]:
                self.made_m.update(np.array(D.made[0]), np.array(D.made[1]))
            live = []
            for j, k in enumerate(("log_por", "log_crack")):
                Xk, Yk = D.q[k]
                if len(Xk) >= 2:
                    if (getattr(D, "yvar", None) or {}).get(k) is not None and hasattr(self.fits[k], "V"):
                        self.fits[k].update(np.array(Xk), np.array(Yk), np.array(D.yvar[k]))
                    else:
                        self.fits[k].update(np.array(Xk), np.array(Yk))
                    live.append((j, k))
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            P[:, 0] = torch.exp(self.made_m.log_p(X)).numpy()
            bars = dict(log_por=math.log(1.0 - (AL_DENSE if self.al else CU_DENSE)),
                        log_crack=math.log(CRACK_FREE + CRACK_OFF))
            for j, k in live:
                f = self.fits[k]
                post = f.model.posterior(X)
                var = post.variance.clamp_min(1e-12).reshape(-1)
                if on:                                        # V1: a new build's probability of meeting the bar
                    var = var + NF.new_build_var(f.model).reshape(-1)[0]
                mu, sd = post.mean.reshape(-1), var.sqrt()
                P[:, j + 1] = Normal(0.0, 1.0).cdf((bars[k] - mu) / sd).numpy()
                self.counts["filt_models"] += 1
        return P

    def propose(self, v, n):
        self._setup_opt()
        self.advance2(v)
        acts = self.take(n)
        if len(acts) >= n or not self.can_start_new(v):
            return acts[:n]
        k = min(n - len(acts), self.N_PICK)
        seed = int(self.opt_rng.integers(1 << 30))
        cand = self._uniform(self.N_CAND, seed)
        P = self.p_pass(v, [self.dom.from_design(d) for d in cand])
        ok = (P >= self.P_MIN).all(1)
        order = np.random.default_rng([seed, 8]).permutation(len(cand))
        pick = [i for i in order if ok[i]][:k]
        if len(pick) < k:
            self.counts["filt_short"] += 1
            rest = sorted((i for i in range(len(cand)) if not ok[i]), key=lambda i: -float(np.prod(P[i])))
            pick += rest[:k - len(pick)]
        self.counts["filt_calls"] += 1
        self.counts["filt_cands"] += len(cand)
        self.counts["filt_kept"] += int(ok.sum())
        self.counts["picks"] += len(pick)
        return acts + [P2._ann(self.powder_action(cand[i], v=v), "random search, filtered by P(made) and the density "
                               "and crack models", float(np.prod(P[i])), p_made=float(P[i, 0]),
                               p_dense=float(P[i, 1]), p_crackfree=float(P[i, 2])) for i in pick]


def recommend(key, models, Xb, dom, ref_rate=CU_REF_STATED, mc=512, seed=0):
    """Round 8 (item 4): the posterior mean of the planner's utility with the density bar and crack-free rule as hard
    constraints, E[u(Z) 1{por ok} 1{crack-free}], at each tested design (rows ``Xb``, unit coordinates) under quantity
    models ``models`` (``AL_OUT`` or ``CU_OUT`` names to fitted models): the recommendation rule every arm is scored by
    (the alloy with the largest). The objective and constraints are ``Acq``'s; MC with a seeded Sobol sampler."""
    torch = _t()
    from botorch.sampling import SobolQMCNormalSampler
    Xb = np.asarray(Xb, float).reshape(-1, dom.d)
    if not len(Xb):
        return np.zeros(0)
    acq = Acq(key, models, Xb, np.zeros((0, dom.d)), MadeModel([0]), AO.CostModel(1000.0, np.zeros(dom.E)), dom,
              seed=seed, ref_rate=ref_rate, mc=8)
    X = torch.as_tensor(Xb, dtype=torch.double)
    out = np.empty(len(Xb))
    with torch.no_grad(), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sampler = SobolQMCNormalSampler(sample_shape=torch.Size([int(mc)]), seed=int(seed))
        for i in range(0, len(Xb), 64):
            x = X[i:i + 64].unsqueeze(-2)                       # (b, 1, d): each design on its own
            S = sampler(acq.model.posterior(x))                 # (mc, b, 1, m)
            u = acq.objective_fn(S, x)
            feas = torch.ones_like(u)
            for c in acq.cons:
                feas = feas * (c(S) <= 0).to(u)
            out[i:i + 64] = (u * feas).mean(0).reshape(-1).numpy()
    return out


def make(name, key, seed, crucible=None):
    if name == "gpbo7":
        return GPBO7(key, seed, crucible)
    if name == "saasbo7":
        return _saas_cls()(key, seed, crucible)
    if name == "random_filtered":
        return RandomFiltered(key, seed, crucible)
    raise ValueError(name)
