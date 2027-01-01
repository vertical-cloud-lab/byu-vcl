"""PR 606: the mineral-burden cap in the planners' objective (``bo7.Acq.MBS_ZERO``) and in the lab's recommendation and
confirmation rule (``confirm606.over_cap``). The planner's own score (``policies.al_obs_utility``) and the truth give an
aluminum design above MBS 0.174 a utility of 0; before the fix ``bo7.Acq``'s objective did not, so a tested design above
the cap counted at its uncapped utility in qLogNEI's incumbent, in ``bofn7``'s objective and in the recommendation.
Each test runs in seconds; no twin is run. Everything is simulated."""
import math
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402
import torch  # noqa: E402

from twin import confirm606 as CF  # noqa: E402
from twin import policies as P1  # noqa: E402
from twin import spaces as SP  # noqa: E402
from twin import usgs  # noqa: E402
from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import bo7  # noqa: E402

warnings.simplefilter("ignore")
KEY = "flaime_al"
SPACE = SP.SPACES[KEY]
PROC = dict(P1.AL_PROC)


def _dom(cap=True):
    dom = AO.Domain(SPACE)
    if cap:
        bo7.add_cap(dom, bo7.mbs_row(dom), bo7.AL_MBS_MAX, f"MBS <= {bo7.AL_MBS_MAX}")
    return dom


def _mbs(des):
    return usgs.mineral_burden(SPACE.composition({e: des.get(e, 0.0) for e in SPACE.elements}))["mbs_lin"]


def _design(**w):
    d = {e: 0.0 for e in SPACE.elements}
    d.update(w)
    return dict(d, **PROC)


def _at_cap(base, el="Sc"):
    """``base`` (element amounts) with ``el`` set so that ``usgs.mineral_burden`` (the planner's score) reads MBS
    0.174 exactly, or the nearest float below; and the amount moving MBS by 1e-6."""
    dom = _dom(False)
    c = bo7.mbs_row(dom)[dom.ix[el]]
    x = (bo7.AL_MBS_MAX - _mbs(_design(**base))) / c
    for _ in range(200):                           # walk to the largest float with MBS <= 0.174
        up = np.nextafter(x, np.inf)
        if _mbs(_design(**base, **{el: up})) <= bo7.AL_MBS_MAX:
            x = up
        elif _mbs(_design(**base, **{el: x})) > bo7.AL_MBS_MAX:
            x = np.nextafter(x, -np.inf)
        else:
            break
    assert _mbs(_design(**base, **{el: x})) <= bo7.AL_MBS_MAX < _mbs(_design(**base, **{el: x + 2e-6 / c}))
    return x, 1e-6 / c


# three designs inside every limit of the space that reach the cap through a different element (Sc, Er and Sn are
# priced high), and one above it whose uncapped utility at good readings (0.75 at 390 MPa and 14 %) beats the rest
CASES = [(dict(Si=4.0, Mg=0.3), "Sc"), (dict(Mg=4.5, Cr=0.4, Zr=0.4, Cu=0.4), "Er"),
         (dict(Mg=3.0, Cu=1.9, Li=1.6, Ti=0.25), "Sn")]
CAPPED = dict(Mg=4.0, Sc=0.1, Zr=0.3)          # MBS 0.331


def _stand_in(score=False, n=2, seed=0):
    from botorch.models import SingleTaskGP
    d = _dom().d
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, d, dtype=torch.double, generator=g)
    names = (bo7.SCORE,) if score else bo7.AL_OUT
    return {k: SingleTaskGP(X, torch.rand(n, 1, dtype=torch.double, generator=g)).eval() for k in names}, X


def _acq(models, base, pending=None, on=True, **kw):
    dom = kw.pop("dom", None) or _dom()
    old = bo7.Acq.MBS_ZERO
    bo7.Acq.MBS_ZERO = on
    try:
        cost = kw.pop("cost", AO.CostModel(1000.0, np.zeros(dom.E)))
        return bo7.Acq(KEY, models, np.asarray(base, float).reshape(-1, dom.d),
                       np.zeros((0, dom.d)) if pending is None else np.asarray(pending, float).reshape(-1, dom.d),
                       bo7.MadeModel([0]), cost, dom, **kw)
    finally:
        bo7.Acq.MBS_ZERO = old


def _Z(ys=300.0, el=10.0, dense=0.998, crack=0.0):
    return torch.tensor([ys, math.log(el), math.log(max(1.0 - dense, bo7.LOG_POR_FLOOR)),
                         math.log(crack + bo7.CRACK_OFF)], dtype=torch.double)


# ------------------------------------------------------------------------------------------------ the objective
@pytest.mark.parametrize("base,el", CASES)
def test_objective_matches_al_obs_utility_below_at_above(base, el):
    """Just below, at and just above the cap, the objective is the planner's score (``al_obs_utility``) at the same
    strength, elongation, density and cracks, for samples shaped as an ordinary model's (mc x b x q x m) and a fully
    Bayesian one's (mc x b x draws x q x m); the objective before the fix gave the uncapped utility above it."""
    dom = _dom()
    models, X2 = _stand_in()
    new, old = _acq(models, X2[:1], dom=dom), _acq(models, X2[:1], dom=dom, on=False)
    x, step = _at_cap(base, el)
    for where, amount in (("below", x - step), ("at", x), ("above", x + step)):
        des = _design(**base, **{el: amount})
        comp = SPACE.composition({e: des[e] for e in SPACE.elements})
        X = torch.as_tensor(dom.to_unit(dom.from_design(des)[None]), dtype=torch.double).unsqueeze(0)   # b x q x d
        for ys, elg in ((300.0, 10.0), (180.0, 4.0), (395.0, 14.5)):
            ref = P1.al_obs_utility(ys, elg, comp, 0.998, True)
            Zm = _Z(ys, elg).expand(5, 1, 1, 4)                                        # mc x b x q x m
            Zf = _Z(ys, elg).expand(5, 1, 3, 1, 4)                                     # mc x b x draws x q x m
            um, uf = new.objective_fn(Zm, X), new.objective_fn(Zf, X)
            assert um.shape == (5, 1, 1) and uf.shape == (5, 1, 3, 1)
            assert torch.allclose(um, torch.full_like(um, ref), rtol=0, atol=1e-12), (where, float(um[0, 0, 0]), ref)
            assert torch.allclose(uf, torch.full_like(uf, ref), rtol=0, atol=1e-12), (where, ref)
            if where == "above":
                assert ref == 0.0 and float(um.max()) == 0.0
                assert float(old.objective_fn(Zm, X).min()) > 0.0          # the fault: uncapped above the cap
            else:
                assert ref > 0.0
                assert torch.equal(um, old.objective_fn(Zm, X))             # under the cap: bit for bit as before


def test_score_model_capped():
    """``gpbo7_score``'s objective (one model of the score) is the sampled score below the cap, negative samples
    included, as before, and 0 above it: the cap is a known function of the composition, which a model of the score
    can smooth over."""
    dom = _dom()
    models, X2 = _stand_in(score=True)
    new, old = _acq(models, X2[:1], dom=dom), _acq(models, X2[:1], dom=dom, on=False)
    x, step = _at_cap(*CASES[0])
    Xs = torch.as_tensor(dom.to_unit(np.array([dom.from_design(_design(**CASES[0][0], Sc=a))
                                               for a in (x - step, x, x + step)])), dtype=torch.double)
    Z = torch.tensor([0.4, -0.1, 0.7], dtype=torch.double).reshape(1, 3, 1).expand(4, 3, 1)     # mc x q x m
    u = new.objective_fn(Z, Xs)
    assert torch.equal(u[:, :2], Z[:, :2, 0]) and float(u[:, 2].abs().max()) == 0.0
    assert torch.equal(old.objective_fn(Z, Xs), Z[..., 0])


def test_bofn7_objective_capped():
    """``bofn7`` scores a network sample by the objective it takes from a ``bo7.Acq`` (``BOFN7.objective``), so it
    has the cap too: the planner's score below, at and above it."""
    from twin.opt import bofn7 as BF
    pol = BF.BOFN7(KEY, 0, None)
    pol._setup_opt()
    dom = pol.dom
    obj, cons = pol.objective(9.0)
    for base, el in CASES:
        x, step = _at_cap(base, el)
        for amount in (x - step, x, x + step):
            des = _design(**base, **{el: amount})
            comp = SPACE.composition({e: des[e] for e in SPACE.elements})
            X = torch.as_tensor(dom.to_unit(dom.from_design(des)[None]), dtype=torch.double).unsqueeze(0)
            u = obj(_Z(330.0, 9.0).expand(6, 1, 1, 4), X)
            ref = P1.al_obs_utility(330.0, 9.0, comp, 0.998, True)
            assert torch.allclose(u, torch.full_like(u, ref), rtol=0, atol=1e-12)
    assert len(cons) == 2


# ------------------------------------------------------------------------------------------------ fitted models
def _rows(n=24, seed=0, capped_ys=None):
    """``n`` tested designs under the cap (the capped domain's uniform draws) and, if ``capped_ys``, one above it
    (``CAPPED``, Al-Mg-Sc-Zr) with that strength: unit rows and each quantity's values."""
    dom = _dom()
    rng = np.random.default_rng(seed)
    Zs = dom.sample_uniform(n, rng)
    U = dom.to_unit(Zs)
    ys = 200.0 + 40.0 * np.sin(3.0 * U[:, :dom.E].sum(1)) + 5.0 * rng.normal(size=n)
    el = np.full(n, math.log(8.0)) + 0.05 * rng.normal(size=n)
    por = np.full(n, math.log(0.003)) + 0.1 * rng.normal(size=n)
    crack = np.full(n, math.log(0.012)) + 0.05 * rng.normal(size=n)
    if capped_ys is not None:
        z = dom.from_design(_design(**CAPPED))
        U = np.vstack([U, dom.to_unit(z[None])])
        ys, el = np.append(ys, capped_ys), np.append(el, math.log(14.0))
        por, crack = np.append(por, math.log(0.002)), np.append(crack, math.log(0.011))
    return dom, U, dict(ys=ys, log_el=el, log_por=por, log_crack=crack)


def _fit(U, Y, fit_cls=None, seed=0):
    out = {}
    for i, k in enumerate(bo7.AL_OUT):
        cls = (fit_cls or {}).get(k, bo7.Fit)
        f = cls(k, "gp", growth=0.0, n_min=1, seed=seed * 31 + i)
        f.update(U, Y[k])
        out[k] = f.model
    return out


def _small_nuts(base):
    class Small(base):
        WARMUP, SAMPLES, THIN = 16, 8, 4                # two draws: shapes, not inference
    return Small


def _incumbents(acq, dom):
    """qLogNEI's per-sample incumbent row (its baseline's largest objective among the rows meeting every constraint)
    and whether that row is above the cap."""
    f = acq.acqf
    n = f.baseline_obj.shape[-1]
    bo = f.baseline_obj.reshape(-1, n)
    bs = f.baseline_samples.reshape(-1, n, f.baseline_samples.shape[-1])
    feas = torch.ones_like(bo, dtype=torch.bool)
    for c in acq.cons:
        feas &= c(bs) <= 0
    val = torch.where(feas, bo, torch.full_like(bo, -float("inf")))
    mx, am = val.max(-1)
    Xb = f.X_baseline.numpy()
    capped = torch.as_tensor((Xb[:, :dom.E] * dom.hi) @ bo7.mbs_row(dom) > bo7.AL_MBS_MAX)
    return mx, am, capped, bo


@pytest.mark.parametrize("kind", ["map", "fb_por", "fb_all"])
def test_tested_design_above_cap_is_never_the_incumbent(kind):
    """A tested design above the cap with the best measured strength and elongation: before the fix it is qLogNEI's
    incumbent in most samples, and after it its objective is 0 in every sample and draw, so it is never the incumbent
    with a positive value, and the incumbent is what the designs under the cap give. Ordinary models (gpbo7), a fully
    Bayesian porosity model among them (gpbo7_cal) and every model fully Bayesian (saasbo7); a design in flight above
    the cap likewise."""
    from twin.opt import calib606
    dom, U, Y = _rows(capped_ys=390.0)
    fits = None
    if kind == "fb_por":
        fits = {"log_por": _small_nuts(calib606.FitFB)}
    elif kind == "fb_all":
        fits = {k: _small_nuts(calib606.FitSaas) for k in bo7.AL_OUT}
    models = _fit(U, Y, fits)
    i_cap = len(U) - 1
    res = {}
    for on in (False, True):
        acq = _acq(models, U, dom=dom, on=on, seed=3, mc=128)
        res[on] = _incumbents(acq, dom)
    mx0, am0, cap0, _ = res[False]
    assert bool(cap0.any()) and float((cap0[am0] & (mx0 > 0)).double().mean()) > 0.5      # the phantom, before
    mx1, am1, cap1, bo1 = res[True]
    if bool(cap1.any()):                                       # pruning may have dropped it; if kept, it is worth 0
        assert float(bo1[:, cap1].abs().max()) == 0.0
    assert not bool((cap1[am1] & (mx1 > 0)).any())
    assert float(mx1.clamp_min(0).mean()) < float(mx0.clamp_min(0).mean())
    # the same design in flight: worth 0 to the batch, so it adds nothing a candidate must beat
    acq = _acq(models, U[:-1], pending=U[-1:], dom=dom, seed=3, mc=128)
    mx2, am2, cap2, bo2 = _incumbents(acq, dom)
    assert not bool((cap2[am2] & (mx2 > 0)).any())
    if bool(cap2.any()):
        assert float(bo2[:, cap2].abs().max()) == 0.0
    assert i_cap == len(U) - 1


def test_recommend_scores_capped_design_zero():
    """Round 8's recommendation rule (``bo7.recommend``, ``acq.objective_fn``): a design above the cap scores 0
    after the fix and scored the most before it."""
    dom, U, Y = _rows(capped_ys=390.0)
    models = _fit(U, Y)
    old = bo7.Acq.MBS_ZERO
    try:
        bo7.Acq.MBS_ZERO = False
        before = bo7.recommend(KEY, models, U, dom, mc=256)
    finally:
        bo7.Acq.MBS_ZERO = old
    after = bo7.recommend(KEY, models, U, dom, mc=256)
    assert int(np.argmax(before)) == len(U) - 1 and before[-1] > 0.5
    assert after[-1] == 0.0
    assert np.array_equal(after[:-1], before[:-1])


# ------------------------------------------------------------------------------------------------ the lab's rule
def _view(seed=0, n=14):
    """A planner's view with ``n`` new aluminum alloys made, printed and tested (one lot, one build, one test each), the
    last one above the cap with the best readings: what ``confirm606`` reads."""
    rng = np.random.default_rng(seed)
    dom = _dom()
    Zs = dom.sample_uniform(n - 1, rng)
    des = [dom.to_design(z) for z in Zs] + [_design(**CAPPED)]
    assert _mbs(des[-1]) > bo7.AL_MBS_MAX and all(_mbs(d) <= bo7.AL_MBS_MAX for d in des[:-1])
    v = dict(key=KEY, designs={}, design_inputs={}, lots={}, builds={}, tests=[], now_h=200 * 24.0)
    cube = {k: PROC[k] for k in ("P_W", "v_mm_s", "h_um", "t_um", "T0_C")}
    for i, d in enumerate(des, start=1):
        d = dict(d, **PROC)
        v["design_inputs"][i] = d
        v["designs"][i] = SPACE.composition({e: round(d[e], 3) for e in SPACE.elements})
        v["lots"][i] = dict(design=i, proc={k: PROC[k] for k in ("superheat_K", "pour_mbar", "amplitude")},
                            measured=dict(cut_g=80.0), remaining_g=50.0)
        best = i == len(des)
        v["builds"][i] = dict(lot=i, design=i, bars_at=0,
                              measured=[dict(params=cube, rel_density=0.998 if best else 0.997 - 0.001 * (i % 3),
                                             crack_density=0.002 * (i % 4))])
        v["tests"].append(dict(build=i, design=i, measured=dict(ys_MPa=380.0 if best else 180.0 + 9.0 * i,
                                                                el_pct=13.0 if best else 6.0 + 0.3 * i)))
    return v, len(des)


class _Campaign:
    def __init__(self, v):
        self.key, self._v, self.demonstrated = KEY, v, []
        self.spec = type("S", (), dict(seed=0))()
        self.policy = type("P", (), dict(todo=[], powder_action=lambda s, d, v=None: dict(kind="powder")))()

    def view(self, g):
        return self._v


def test_capped_alloy_never_recommended_nor_confirmed():
    """``confirm606``: an alloy above the cap is neither recommended (largest posterior mean, largest 10th
    percentile) nor sent for confirmation, though its readings are the best; before the fix, without the rule, it was
    the top candidate."""
    v, i_cap = _view()
    sc, info = CF.rank(KEY, v, seed=0)
    assert i_cap not in sc and info["n_capped"] == 1 and len(sc) == i_cap - 1
    c = _Campaign(v)
    rec = CF.recommend(c, 200 * 24.0)
    assert rec["rec"]["design"] != i_cap and rec["rec_q"]["design"] != i_cap
    assert all(d != i_cap for d, *_ in rec["top5"])
    r = CF.confirm_now(c, 200 * 24.0, done=set())
    sent = [s["design"] for s in r["sent"]]
    assert len(sent) == CF.TOP_K and i_cap not in sent
    assert all(a.get("_confirm") != i_cap for a in c.policy.todo)
    # before: the old objective and no rule, the capped alloy ranked first
    old, oc = bo7.Acq.MBS_ZERO, CF.over_cap
    try:
        bo7.Acq.MBS_ZERO, CF.over_cap = False, (lambda key, comp: False)
        sc0, _ = CF.rank(KEY, v, seed=0)
    finally:
        bo7.Acq.MBS_ZERO, CF.over_cap = old, oc
    assert max(sc0, key=lambda d: sc0[d]["mean"]) == i_cap
    # and the other alloys' scores are the same numbers
    assert all(sc0[d] == sc[d] for d in sc)


def test_over_cap_is_the_planner_rule():
    """``confirm606.over_cap`` is ``al_obs_utility``'s rule on the composition, and copper has none."""
    for base, el in CASES:
        x, step = _at_cap(base, el)
        for amount, want in ((x - step, False), (x, False), (x + step, True)):
            d = _design(**base, **{el: amount})
            comp = SPACE.composition({e: d[e] for e in SPACE.elements})
            assert CF.over_cap(KEY, comp) is want
            assert (P1.al_obs_utility(300.0, 10.0, comp, 0.999, True) == 0.0) is want
    assert CF.over_cap("onr_cu", {"Cu": 70.0, "Ni": 30.0}) is False


# ------------------------------------------------------------------------------------------------ unchanged below
def _search(acq, dom, seed=5):
    cfg = AO.GAConfig(pop=24, gens=6, n_seed=4, polish_top=0, polish_rand=0, polish_iter=0)
    seeds = dom.sample_uniform(4, np.random.default_rng(seed))
    res = AO.optimize(acq, dom, seeds, seed=seed, cfg=cfg)
    return np.asarray(res["z"]), float(res["value"])


@pytest.mark.parametrize("score", [False, True])
def test_decision_unchanged_without_rows_above_cap(score):
    """With no tested design and no design in flight above the cap, the acquisition (log qLogNEI + log P(made) - log
    cost) is the same number before and after the fix at every candidate the search can propose, and so is the search's
    pick (gpbo7's GA, a short run): the fix changes only decisions that have a design above the cap."""
    dom, U, Y = _rows(n=26, seed=4)
    if score:
        X = torch.as_tensor(U, dtype=torch.double)
        f = bo7.Fit(bo7.SCORE, "gp", growth=0.0, n_min=1, seed=9)
        f.update(U, np.clip((Y["ys"] - 150.0) / 250.0, 0, 1) ** (1 / 3))
        models = {bo7.SCORE: f.model}
        assert X.shape[0] == 26
    else:
        models = _fit(U, Y)
    base, pend = U[:20], U[20:23]
    cost = AO.CostModel(1000.0, np.linspace(0.5, 3.0, dom.E))
    a_new = _acq(models, base, pend, dom=dom, on=True, seed=11, mc=64, cost=cost)
    a_old = _acq(models, base, pend, dom=dom, on=False, seed=11, mc=64, cost=cost)
    Zc = dom.sample_uniform(200, np.random.default_rng(7))
    assert np.all(Zc[:, :dom.E] @ bo7.mbs_row(dom) <= bo7.AL_MBS_MAX)
    assert np.array_equal(a_new(Zc), a_old(Zc))
    z1, v1 = _search(a_new, dom)
    z0, v0 = _search(a_old, dom)
    assert np.array_equal(z1, z0) and v1 == v0


def test_copper_objective_unchanged():
    """Copper has no composition rule its objective leaves out (its score is 0 only below the density bar or with
    cracks, both constraints, and its Ni term is computed): ``MBS_ZERO`` does not touch it."""
    from botorch.models import SingleTaskGP
    dom = AO.Domain(SP.SPACES["onr_cu"])
    g = torch.Generator().manual_seed(0)
    X = torch.rand(2, dom.d, dtype=torch.double, generator=g)
    models = {k: SingleTaskGP(X, torch.rand(2, 1, dtype=torch.double, generator=g)).eval() for k in bo7.CU_OUT}
    a = bo7.Acq("onr_cu", models, X[:1].numpy(), np.zeros((0, dom.d)), bo7.MadeModel([0]), None, dom, mc=4)
    assert a.over_cap is None
    Z = torch.tensor([250.0, math.log(20.0), math.log(5.0), math.log(0.002), math.log(0.011)],
                     dtype=torch.double).expand(3, 1, 1, 5)
    old = bo7.Acq.MBS_ZERO
    try:
        bo7.Acq.MBS_ZERO = False
        b = bo7.Acq("onr_cu", models, X[:1].numpy(), np.zeros((0, dom.d)), bo7.MadeModel([0]), None, dom, mc=4)
    finally:
        bo7.Acq.MBS_ZERO = old
    Xq = torch.rand(1, 1, dom.d, dtype=torch.double, generator=g)
    assert torch.equal(a.objective_fn(Z, Xq), b.objective_fn(Z, Xq))
