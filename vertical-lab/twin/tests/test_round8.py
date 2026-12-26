"""Round 8 of issue 591: the engine's keyed draws and the stream's own ids (``opts['a7']`` ``keyed`` and ``ids``,
twin/keyed7.py). Everything is simulated."""
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import spaces  # noqa: E402

AL = spaces.AL


def _twin6c(policy="random_uniform", a7=None, lab="vertical", hpc=None):
    """A round 6c twin as ``bench6.simulate`` builds it (seed 0), not run."""
    from twin import bench2 as B2, bench6 as B6, campaign as C, repro as R, round6 as R6, round6c as R6C
    kw = dict(r6c=True)
    if a7:
        kw["a7"] = a7
    if hpc is not None:
        kw["hpc"] = hpc
    cfg = B6._cfg(lab, "parallel" if lab == "vertical" else "external", policy, "generous", 0, **kw)
    R.seed_globals(0)
    specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock="generous") for k in ("flaime_al", "onr_cu")}
    pols = B6.make_policies(policy, 0)
    return R6C.Twin6c(specs, pols, plan=cfg["plan"], seed=0, horizon_days=365, opts=cfg["opts"],
                      pol_names=B6.pol_names(policy))


def _powder(seed, **proc):
    d = AL.sample(1, seed=seed, kind="sobol")[0]
    d.update(proc)
    return dict(kind="powder", design=d, runs=2)


def _until_ok(c, a, t, step=6.0, n=400):
    """Submit ``a`` at ``t`` or the first ``step`` after it that the lab admits it; the hour it went in."""
    for i in range(n):
        if c.submit3(dict(a), t + i * step) == "ok":
            return t + i * step
    raise AssertionError("never admitted")


def _lot_draws(camp, lid):
    """What the atomizer's luck decided for a lot: each run's outcome and the powder's own scatter (the truth, before
    any instrument reads it)."""
    lt = camp._lot_truth[lid]
    out = []
    for r in lt.get("runs", []):
        out.append(tuple(round(float(r.get(k, 0.0)), 12) if isinstance(r.get(k), (int, float)) else r.get(k)
                         for k in ("failed", "usable_frac", "cut_frac", "d50_um", "p_fail", "cause")))
    return out


def test_a7_switches_are_named_and_off_by_default():
    from twin import round6c as R6C
    assert set(R6C.A7_KEYS) >= {"ids", "keyed"}
    assert R6C.a7_of({"a7": "ids,keyed"}) == {k: k in ("ids", "keyed") for k in R6C.A7_KEYS}
    tw = _twin6c()
    for c in tw.campaigns.values():
        assert getattr(c, "_k7", None) is None and getattr(c, "_sids", None) is None
        assert type(c.rng).__name__ == "Generator"


def test_a7_ids_the_stream_numbers_its_designs_on_its_own_counter():
    """With ``a7.ids`` the stream's designs take ids from ``STREAM_ID0`` up and the lab's counter is untouched, so the
    next lab design gets the same id at 1x and 64x; without it the stream uses the lab's counter (round 6 as it ran)."""
    from twin import keyed7 as K7
    nxt = {}
    for a7 in (None, "ids"):
        for scale in (1, 64):
            tw = _twin6c(a7=a7, hpc=scale)
            for h in range(0, 48):
                tw._stream_tick(float(h))
            c = tw.campaigns["flaime_al"]
            sids = [d for d in c.designs if d >= K7.STREAM_ID0]
            assert (len(sids) > 0) == (a7 == "ids")
            nxt[(a7, scale)] = c.design_id(_powder(5)["design"])
    assert nxt[("ids", 1)] == nxt[("ids", 64)]
    assert nxt[(None, 1)] != nxt[(None, 64)]


def test_a7_keyed_the_same_design_gets_the_same_draws_from_two_planners():
    """Two planners at the same seed (random search and old gpbo, each with its own setup), the same design made first
    by one and after another design by the other: with ``a7.keyed`` its lot's draws are the same; without it they
    depend on what was drawn before (round 6c as it ran). A second lot of the same design (a repeat) gets new luck."""
    a, b = _powder(21), _powder(22)
    got = {}
    for keyed in (False, True):
        for pol, first in (("random_uniform", None), ("gpbo", b)):
            tw = _twin6c(pol, "keyed" if keyed else None)
            c = tw.campaigns["flaime_al"]
            t = c.fac.start_h + 1.0
            if first is not None:
                assert _until_ok(c, first, t) < t + 24.0 * 30
            assert _until_ok(c, a, t + 24.0 * 30) < t + 24.0 * 60       # the same hour in both twins
            lid = max(c._lot_truth)
            got[(keyed, pol)] = _lot_draws(c, lid)
            if keyed and first is None:
                _until_ok(c, a, t + 24.0 * 60)                           # the same design again: a repeat lot
                lid2 = max(c._lot_truth)
                assert lid2 != lid
                got["repeat"] = _lot_draws(c, lid2)
            if keyed:
                from twin import keyed7 as K7
                assert K7.loose_counts(c) == {}
    assert got[(True, "random_uniform")] == got[(True, "gpbo")]
    assert got[(False, "random_uniform")] != got[(False, "gpbo")]
    assert got["repeat"] != got[(True, "random_uniform")]


@pytest.mark.skipif(os.environ.get("TWIN_SLOW") != "1", reason="two short campaigns (about 2 CPU-minutes); TWIN_SLOW=1")
def test_a7_random_search_is_the_same_campaign_at_1x_and_64x_stream():
    """Random search never reads the stream, so with ``a7.ids`` and ``a7.keyed`` it makes, measures and tests the
    same things, under the same ids, whatever the stream's size; and no draw is made outside an object's context."""
    from twin import bench6 as B6
    from twin import keyed7 as K7
    os.environ["TWIN6_DAYS"] = "200"
    try:
        fps = {}
        for scale in (1, 64):
            cfg = B6._cfg("vertical", "parallel", "random_uniform", "generous", 0, r6c=True, hpc=scale, a7="ids,keyed")
            _, tw = B6.simulate(cfg)
            fps[scale] = {k: _fingerprint(c) for k, c in tw.campaigns.items()}
            for c in tw.campaigns.values():
                assert K7.loose_counts(c) == {}
        assert fps[1] == fps[64]
        assert fps[1]["flaime_al"]["tests"]                          # the campaign got as far as tensile results
    finally:
        os.environ.pop("TWIN6_DAYS", None)


def _fingerprint(c) -> dict:
    r = lambda x: round(float(x), 9) if isinstance(x, (int, float)) and not isinstance(x, bool) else x   # noqa: E731
    lots = [(lid, c.designs[L["design"]]["key"], sorted((k, r(v)) for k, v in L["measured"].items()
                                                      if isinstance(v, (int, float))))
            for lid, L in c.lots.items()]
    builds = [(bid, B["lot"], [(r(m.get("rel_density")), r(m.get("crack_density"))) for m in B["measured"]])
              for bid, B in c.builds.items()]
    tests = [(t.get("build"), sorted((k, r(v)) for k, v in t["measured"].items() if isinstance(v, float)))
             for t in c.tests]
    deps = [(did, D.get("lot"), D.get("mode"), [r(m.get("rel_density")) for m in D["measured"]])
            for did, D in c.deposits.items()]
    return dict(lots=lots, builds=builds, tests=tests, deposits=deps)


# ------------------------------------------------------------------------------------- item 8: no swallowed fit error
def test_made_classifier_records_a_failed_fit_and_never_uses_an_unfitted_model(monkeypatch):
    """Issue 593's item 4 / 594's item 4: the "made" classifier's fit used to swallow an error and keep the unfitted
    model. Now the error is recorded, the last good fit stays (P = 1 before any), and the next row tries again."""
    import botorch.fit
    import torch
    from twin.opt import bo7
    rng = np.random.default_rng(0)
    X = rng.random((30, 4))
    y = (X[:, 0] > 0.4).astype(float)
    m = bo7.MadeModel([0, 1, 2, 3])
    assert m.update(X[:20], y[:20]) == "fit"
    good = m.model
    p0 = m.log_p(torch.as_tensor(X[:5])).detach().numpy()

    def boom(*a, **k):
        raise RuntimeError("no convergence")

    monkeypatch.setattr(botorch.fit, "fit_gpytorch_mll", boom)
    assert m.update(X, y) == "error"
    assert m.model is good and m.errors and "no convergence" in m.errors[-1][2]
    np.testing.assert_allclose(m.log_p(torch.as_tensor(X[:5])).detach().numpy(), p0)
    m2 = bo7.MadeModel([0, 1, 2, 3])
    assert m2.update(X, y) == "error" and m2.model is None
    assert np.all(m2.log_p(torch.as_tensor(X[:5])).numpy() == 0.0)        # P = 1 until a fit works
    monkeypatch.undo()
    assert m2.update(X, y) == "fit" and m2.model is not None


# ------------------------------------------------------------------------------------- item 5: filtered random search
def test_random_filtered_proposes_only_what_its_models_expect_to_work():
    """``random_filtered``: random search's uniform draws, of which only those with P(made), P(density bar met) and
    P(crack-free) at least ``P_MIN`` under the planner's own models are proposed."""
    from twin.opt import bo7
    pol = bo7.make("random_filtered", "flaime_al", 0)
    pol._setup_opt()
    dom = pol.dom
    cand = pol._uniform(64, 1)
    Z = np.array([dom.from_design(d) for d in cand])
    # a view in which every lot with high pour pressure failed and every build was porous at low power
    U = dom.to_unit(Z)
    j_pour = dom.E + [v.name for v in dom.proc].index("pour_mbar")
    j_pw = dom.E + [v.name for v in dom.proc].index("P_W")
    lots, builds = {}, {}
    for i, d in enumerate(cand):
        lots[i] = dict(design=i, proc={k: d[k] for k in ("superheat_K", "pour_mbar", "amplitude")},
                       measured=dict(cut_g=10.0 if U[i, j_pour] > 0.5 else 80.0))
        if U[i, j_pour] <= 0.5:
            builds[i] = dict(lot=i, design=i, bars_at=0,
                             measured=[dict(rel_density=0.95 if U[i, j_pw] < 0.5 else 0.999, crack_density=0.0,
                                            params={k: d[k] for k in ("P_W", "v_mm_s", "h_um", "t_um", "T0_C")})])
    v = dict(lots=lots, builds=builds, tests=[], design_inputs={i: d for i, d in enumerate(cand)})
    P = pol.p_pass(v, Z)
    ok = (P >= pol.P_MIN).all(1)
    assert ok.any() and not ok.all()
    assert np.mean(U[ok, j_pour] <= 0.5) > 0.8 and np.mean(U[ok, j_pw] >= 0.5) > 0.7


# ------------------------------------------------------------------ item 7: a search's later picks, warm-started
def test_gpbo7_warm_start_seeds_later_picks_from_the_last_population_and_is_off_by_default():
    """``WARM_GENS`` (off unless set): a search's second and later picks start from the previous pick's last population
    (``acqopt.optimize`` returns it, best first) and run ``WARM_GENS`` generations. Off, every pick runs the full GA
    from the planner's own seeds, as round 8's paired runs did."""
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    from twin.tests.test_round7 import _al_view
    assert bo7._BO7.WARM_GENS == 0
    calls = []
    real = AO.optimize

    def spy(acq, dom, seeds=None, seed=0, cfg=None, **kw):
        r = real(acq, dom, seeds, seed, cfg, **kw)
        calls.append(dict(gens=cfg.gens, n_seed=cfg.n_seed, seeds=None if seeds is None else np.asarray(seeds).copy(),
                          pop=r["pop"].copy()))
        return r

    for warm in (0, 2):
        calls.clear()
        pol = bo7.make("gpbo7", "flaime_al", 0)
        pol.GA = dict(pop=16, gens=4, n_seed=4, polish_top=0, polish_rand=0, polish_iter=5)
        pol.WARM_GENS = warm
        pol.init = []
        AO.optimize = spy
        try:
            acts = pol.propose(_al_view(), 3)
        finally:
            AO.optimize = real
        assert len(calls) == 3 and all(len(c["pop"]) == 16 for c in calls)
        if warm:
            assert calls[0]["gens"] == 4 and [c["gens"] for c in calls[1:]] == [2, 2]
            for prev, c in zip(calls, calls[1:]):        # the last population's best 12, in order
                assert c["n_seed"] == 12 and np.array_equal(c["seeds"], prev["pop"][:12])
            assert pol.counts["warm"] == 2
        else:
            assert [c["gens"] for c in calls] == [4, 4, 4] and "warm" not in pol.counts
        assert [a for a in acts if a.get("kind") == "powder"]

# ------------------------------------------------------------------------------- item 5: where the gain comes from
def test_acquisition_ablation_switches_are_off_by_default_and_each_changes_its_own_part():
    """Round 8's ablations of ``bo7.Acq`` (out/twin6/checks/acqopt591/round8/ablate/): off by default, the acquisition
    is today's exactly; (a) ``use_made=False`` drops log P(made) and nothing else; (b) ``constraints=False`` stops
    marking down designs predicted below the density bar; (c) ``models={SCORE: m}`` values one model of the score with
    no constraints; (d) ``incumbent="best_f"`` is BoTorch's qLogEI at the given best, needing that best."""
    import torch
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = AO.Domain(AL)
    # PR 606: the designs come from gpbo7's own search region, which keeps aluminum under the mineral-burden cap
    # (``_BO7.MBS_CAP``). Since the objective is 0 above the cap (``Acq.MBS_ZERO``), designs drawn without that limit
    # (most of them) all scored the same floor, and the switches' effects could not be seen among them
    bo7.add_cap(dom, bo7.mbs_row(dom), bo7.AL_MBS_MAX, f"MBS <= {bo7.AL_MBS_MAX}")
    rng = np.random.default_rng(4)
    n = 40
    Z = dom.sample_uniform(n, rng)
    U = dom.to_unit(Z)
    good = U[:, -3] > 0.5                                       # one print setting decides the porosity
    lev = {"ys": 300 + 5 * rng.normal(size=n), "log_el": np.log(8) + 0.05 * rng.normal(size=n),
           "log_crack": np.log(0.01) + 0.01 * rng.normal(size=n),
           "log_por": np.where(good, np.log(0.002), np.log(0.03)) + 0.05 * rng.normal(size=n)}
    models = {}
    for k in bo7.AL_OUT:
        f = bo7.Fit(k, "gp", n_min=2)
        f.update(U, lev[k])
        models[k] = f.model
    made = bo7.MadeModel(list(range(dom.E + 3)))
    assert made.update(U, (U[:, dom.E + 1] < 0.6).astype(float)) == "fit"
    args = ("flaime_al", models, U[:16], U[16:20], made, AO.CostModel(1000.0, np.zeros(dom.E)), dom)
    Zc, Uc = Z[20:], U[20:]
    full = bo7.Acq(*args, seed=0, mc=16)
    v = full(Zc)
    assert full.use_made and full.incumbent == "noisy" and type(full.acqf).__name__ == "qLogNoisyExpectedImprovement"
    # (a)
    lp = made.log_p(torch.as_tensor(Uc)).detach().numpy()
    assert lp.min() < -0.5
    np.testing.assert_allclose(bo7.Acq(*args, seed=0, mc=16, use_made=False)(Zc), v - lp, rtol=0, atol=1e-9)
    # (b)
    nb = bo7.Acq(*args, seed=0, mc=16, constraints=False)
    assert len(full.cons) == 2 and nb.cons == []
    g, b = good[20:], ~good[20:]
    gap_full = np.median(v[g]) - np.median(v[b])
    gap_nb = np.median(nb(Zc)[g]) - np.median(nb(Zc)[b])
    assert gap_full > 2.0 and abs(gap_nb) < gap_full - 2.0
    # (c)
    f = bo7.Fit(bo7.SCORE, "gp", n_min=2)
    f.update(U, np.where(good, 0.6, 0.0) + 0.01 * rng.normal(size=n))
    nc = bo7.Acq("flaime_al", {bo7.SCORE: f.model}, U[:16], U[16:20], made, args[5], dom, seed=0, mc=16)
    vc = nc(Zc)
    assert nc.cons == [] and np.all(np.isfinite(vc)) and np.median(vc[g]) > np.median(vc[b]) + 2.0
    # (d)
    with pytest.raises(ValueError):
        bo7.Acq(*args, seed=0, mc=16, incumbent="best_f")
    d1 = bo7.Acq(*args, seed=0, mc=16, incumbent="best_f", best_f=0.2)
    d2 = bo7.Acq(*args, seed=0, mc=16, incumbent="best_f", best_f=0.5)
    assert type(d1.acqf).__name__ == "qLogExpectedImprovement"
    assert np.all(d1(Zc) >= d2(Zc)) and np.any(d1(Zc) > d2(Zc))

# ------------------------------------------------------------------------------------- item 6: refit growth per quantity
def test_refit_growth_by_quantity_is_off_by_default():
    """``REFIT_GROWTH_BY`` (round 8, item 6): a per-quantity refit growth for gpbo7's (and random_filtered's) models.
    Unset, every model refits at ``REFIT_GROWTH``; set for porosity, only porosity's model changes, and at 5 % it
    refits at 21 rows after a fit at 20 where 10 % conditions until 22."""
    from twin.opt import bo7
    for name in ("gpbo7", "random_filtered"):
        pol = bo7.make(name, "flaime_al", 0)
        pol._setup_opt()
        assert pol.REFIT_GROWTH_BY is None and {f.growth for f in pol.fits.values()} == {0.10}
        pol = bo7.make(name, "flaime_al", 0)
        pol.REFIT_GROWTH_BY = {"log_por": 0.05}
        pol._setup_opt()
        assert pol.fits["log_por"].growth == 0.05
        assert {f.growth for k, f in pol.fits.items() if k != "log_por"} == {0.10}
    rng = np.random.default_rng(2)
    X = rng.random((22, 4))
    Y = X.sum(1) + 0.05 * rng.normal(size=22)
    for g, at21 in ((0.05, "fit"), (0.10, "cond")):
        f = bo7.Fit("log_por", "gp", growth=g, n_min=8)
        assert f.update(X[:20], Y[:20]) == "fit" and f.update(X[:21], Y[:21]) == at21


# ------------------------------------------------------------------------- item 8: the search against optimize_acqf
TOY_TOL = 0.01          # log acquisition: gpbo7's search reaches optimize_acqf's value less 1 %


def _toy_domain():
    """Four elements, every one allowed (k from 1 to 4, as copper's search has it), under one linear cap (their total
    at most 18 of 30 wt%), and two settings: a problem on which the GA's element choice gives it nothing
    ``optimize_acqf`` lacks. ``optimize_acqf`` gets the relaxed problem (``acqopt.relaxed``'s: the same box and cap, and
    amounts between 0 and the floor besides), so its optimum is at least the GA's."""
    sp = spaces.Space(key="toy", balance="X", bounds={"A": (0, 10.0), "B": (0, 5.0), "C": (0, 10.0), "D": (0, 5.0)},
                      min_balance=82.0, process=[spaces.Var("p", 0.0, 1.0), spaces.Var("q", 100.0, 200.0)],
                      k_range=(1, 4), floor=0.05)
    from twin.opt import acqopt as AO
    return AO.Domain(sp)


class _ToyAcq:
    """BoTorch's analytic ``LogExpectedImprovement`` of a ``SingleTaskGP`` fitted to 12 uniform draws of a smooth toy
    function with several optima, in the two forms the searches use: exact values of designs in their own units
    (``__call__``, ``acqopt.optimize``) and differentiable ones in unit coordinates (``torch_unit``, ``optimize_acqf``
    through ``acqopt._acq_module``)."""

    def __init__(self, dom, seed):
        import torch
        from botorch.acquisition.analytic import LogExpectedImprovement
        from botorch.fit import fit_gpytorch_mll
        from botorch.models import SingleTaskGP
        from botorch.models.transforms import Standardize
        from gpytorch.mlls import ExactMarginalLogLikelihood
        rng = np.random.default_rng(seed)
        U = dom.to_unit(dom.sample_uniform(12, rng))
        w = rng.normal(size=(2, dom.d))
        y = np.sin(2.0 * U @ w[0]) + np.cos(1.5 * U @ w[1]) - ((U - 0.5) ** 2).sum(1)
        torch.manual_seed(seed)
        X, Y = torch.as_tensor(U), torch.as_tensor(y).unsqueeze(-1)
        m = SingleTaskGP(X, Y, outcome_transform=Standardize(1))
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
        m.eval()
        self.af, self.dom, self.n_eval = LogExpectedImprovement(m, best_f=Y.max()), dom, 0

    def torch_unit(self, X):
        self.n_eval += len(X)
        return self.af(X.unsqueeze(-2))

    def __call__(self, Z):
        import torch
        with torch.no_grad():
            return self.torch_unit(torch.as_tensor(self.dom.to_unit(Z), dtype=torch.double)).numpy()


def _optimize_acqf(acq, dom, seed, restarts=16, raw=1024):
    """BoTorch's ``optimize_acqf`` on the relaxed problem (the box and the linear cap): SLSQP from ``restarts`` starts
    that ``initialize_q_batch`` picks from ``raw`` uniform draws. ``acqopt.relaxed`` is the same call with BoTorch's
    own draws, whose hit-and-run sampler takes about a minute here, so the draws are made by rejection instead."""
    import torch
    from botorch.optim import optimize_acqf
    from botorch.optim.initializers import initialize_q_batch
    from twin.opt import acqopt as AO
    R = torch.as_tensor(dom.to_unit(dom.sample_uniform(raw, np.random.default_rng([seed, 8]), relax=True)),
                        dtype=torch.double)
    with torch.no_grad():
        v = acq.torch_unit(R)
    torch.manual_seed(seed)
    ic, _ = initialize_q_batch(R.unsqueeze(1), v, n=restarts)
    ineq = [(np.concatenate([row * dom.hi, np.zeros(dom.P)]), float(cap)) for row, cap in zip(dom.A, dom.b)]
    B = torch.stack([torch.zeros(dom.d, dtype=torch.double), torch.ones(dom.d, dtype=torch.double)])
    cand, _ = optimize_acqf(AO._acq_module(acq), bounds=B, q=1, num_restarts=restarts, batch_initial_conditions=ic,
                            inequality_constraints=AO._botorch_ineq(ineq, dom.d), options=dict(maxiter=200),
                            retry_on_optimization_warning=False)
    z = dom.make_exact(dom.from_unit(cand.detach().numpy().reshape(-1))[0], relax=True)
    return z, float(acq(z[None])[0])


@pytest.mark.parametrize("seed", [2, 3])
def test_gpbo7_search_reaches_optimize_acqf_on_a_toy_problem(seed):
    """Issue 593's item 9: gpbo7's search (``acqopt.optimize`` at gpbo7's own ``GA``: 64 designs, 50 generations, no
    polish) finds an acquisition value within ``TOY_TOL`` (log units) of BoTorch's ``optimize_acqf`` with 16 restarts on
    the same acquisition and the same linear cap. Seeds 0-5 of this problem: short by 0.00001-0.0013 (2-3 s for each
    search); on a copper-sized one (8 elements, 6 settings), by 0.0015-0.0051 against 32 restarts from 2,048 draws
    (6 seeds). Seeds 2 and 3 run here, the two whose ``optimize_acqf`` is quickest."""
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = _toy_domain()
    acq = _ToyAcq(dom, seed)
    res = AO.optimize(acq, dom, None, seed=seed, cfg=AO.GAConfig(**bo7.GPBO7.GA))
    z_ref, v_ref = _optimize_acqf(acq, dom, seed)
    assert res["source"] == "ga" and not dom.check_exact(res["z"])
    assert z_ref is not None and not dom.check_exact(z_ref, relax=True)
    assert res["value"] >= v_ref - TOY_TOL, (res["value"], v_ref)


# ----------------------------------------------------------------------------- item 8: copper's interim readings
CU = spaces.CU


def _cu_view(n_tested=8, seed=5):
    """A copper view: ``n_tested`` large deposits with their tensile and day-30 results (the 30-day rate falls with Ni),
    then three coupons with interim readings and no day-30 result, two still in immersion and one stopped, each on the
    lab's film law (``campaign._interim``: the uncleaned coupon reads ``CU_UNCLEANED`` of the mean rate so far) with a
    long-term rate of 4 um/yr and an early rate of 20."""
    from twin.instruments.corrosion import _r30
    from twin.opt import bo7
    ds = CU.sample(n_tested + 3, seed=seed, kind="sobol")
    v = dict(key="onr_cu", now_h=5000.0, lots={}, deposits={}, builds={}, tests=[], sims=[], designs={},
             design_inputs={}, budget_left=1e9, crucible_cm3=225, vertical=True, large_g=1000.0, pending=[],
             estimate=lambda a: 1000.0 + 10.0 * sum(a["design"].get(e, 0.0) for e in CU.elements), spent=0.0)
    atom = {x.name for x in spaces.ATOMIZER}
    for i, d in enumerate(ds):
        did = i + 1
        v["design_inputs"][did] = dict(d)
        v["designs"][did] = CU.composition({e: d.get(e, 0.0) for e in CU.elements})
        v["lots"][100 + did] = dict(design=did, measured=dict(cut_g=1500.0, runs=2, failed_runs=0),
                                    proc={k: d[k] for k in atom}, _stage="large", remaining_g=500.0)
        Dp = dict(lot=100 + did, design=did, mode="blown_large", _tested=True,
                  tensile=dict(ys_MPa=200.0 + 5 * i, el_pct=15.0 + i),
                  measured=[dict(rel_density=0.993 + 0.0007 * i, crack_density=0.02 * (i % 3),
                                 params={x.name: d[x.name] for x in CU.process if x.name not in atom})])
        if i < n_tested:
            Dp["immersion"] = dict(rate30_um_yr=30.0 / (1.0 + d.get("Ni", 0.0) / 8.0))
        else:
            days = (1, 3, 7, 14) if i < n_tested + 2 else (1, 3)
            Dp["immersion"] = "pending" if i < n_tested + 2 else "stopped"
            Dp["imm_interim"] = {dd: dict(day=dd, mass_change_mg=3.0,
                                          rate_um_yr=bo7.CU_UNCLEANED * _r30(4.0, 20.0, bo7.CU_TAU_D, float(dd)))
                                 for dd in days}
        v["deposits"][200 + did] = Dp
    return v


def test_copper_interim_readings_bound_the_long_term_rate():
    """Issue 593's item 4: a coupon with interim readings and no day-30 result (in immersion, or stopped) is a
    censored row of the rate model, at the deposit's own settings, bounded above by its latest reading corrected for
    the uncleaned coupon: on the lab's law the mean rate so far is at least the long-term rate. Exact rows unchanged."""
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = AO.Domain(CU)
    v = _cu_view()
    D = bo7.data_cu(None, v, dom)
    X, c, s, ids = D.cens["log_rate"]
    assert ids == [209, 210, 211] and len(D.q["log_rate"][0]) == 8
    latest = {209: 14, 210: 14, 211: 3}
    for x, cb, sd, did in zip(X, c, s, ids):
        Dp = v["deposits"][did]
        r = Dp["imm_interim"][latest[did]]["rate_um_yr"] / bo7.CU_UNCLEANED
        assert cb == pytest.approx(math.log(r)) and math.exp(cb) >= 4.0 and 0.1 < sd < 0.2
        proc = dict(v["lots"][Dp["lot"]]["proc"], **Dp["measured"][0]["params"])
        assert np.allclose(x, dom.to_unit(bo7._z(dom, v["design_inputs"][Dp["design"]], proc))[0])
    assert bo7.cu_interim_bound(None) is None
    del v["deposits"][209]["imm_interim"]
    assert bo7.data_cu(None, v, dom).cens["log_rate"][3] == [210, 211]      # no reading, no row


def test_censored_rows_enter_at_the_posterior_mean_truncated_at_their_bound():
    """``censored_model``: a row's value is E[y | y <= bound] under the model's own posterior (with the bound's noise),
    added by ``condition_on_observations``: a bound far below the model's mean pulls it down to about the bound; one far
    above adds the model's own mean. The hyperparameters stay the exact rows' (the fitted model is not changed)."""
    import torch
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = AO.Domain(CU)
    D = bo7.data_cu(None, _cu_view(), dom)
    f = bo7.Fit("log_rate")
    f.update(np.array(D.q["log_rate"][0]), np.array(D.q["log_rate"][1]))
    X = np.array(D.cens["log_rate"][0][:2])
    Xt = torch.as_tensor(X)
    with torch.no_grad():
        p0 = f.model.posterior(Xt, observation_noise=True)
        mu, sd = p0.mean.reshape(-1).detach().numpy(), p0.variance.sqrt().reshape(-1).detach().numpy()
    bound = np.array([mu[0] - 4 * sd[0], mu[1] + 6 * sd[1]])            # the first binds, the second doesn't
    mc, info = bo7.censored_model(f.model, X, bound, [0.05, 0.05])
    y = np.array(info["imputed"])
    assert np.all(y <= mu + 1e-12)
    assert y[0] < bound[0] + 0.1 * sd[0] and abs(y[1] - mu[1]) < 1e-3 * sd[1]
    with torch.no_grad():
        m1 = mc.posterior(Xt).mean.reshape(-1).detach().numpy()
    assert m1[0] < mu[0] - 2 * sd[0] and abs(m1[1] - mu[1]) < 0.5 * sd[1]
    assert len(f.model.train_targets.reshape(-1)) == 8 and len(mc.train_targets.reshape(-1)) == 10


def test_censored_rows_are_off_by_default_and_only_in_the_acquisition():
    """``CU_CENSORED`` (off by default): with it, gpbo7's acquisition uses the rate model with the censored rows added
    (qLogNEI runs on it); the fitted models, and so the refit schedule, keep the exact rows only. Off, the
    acquisition's models are the fitted ones."""
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    pol = bo7.make("gpbo7", "onr_cu", 0)
    assert pol.CU_CENSORED is False
    pol._setup_opt()
    v = _cu_view()
    D = pol.data(v)
    pol.update_models(D)
    ms = pol.acq_models(D)
    assert all(ms[k] is f.model for k, f in pol.fits.items())
    pol.CU_CENSORED = True
    ms = pol.acq_models(D)
    assert ms["log_rate"] is not pol.fits["log_rate"].model and pol.last_cens["ids"] == [209, 210, 211]
    assert all(ms[k] is f.model for k, f in pol.fits.items() if k != "log_rate")
    assert len(pol.fits["log_rate"].model.train_targets.reshape(-1)) == 8
    dom = pol.dom
    acq = bo7.Acq("onr_cu", ms, D.base, np.zeros((0, dom.d)), bo7.MadeModel([0]), AO.CostModel(1000.0, np.zeros(dom.E)),
                  dom, ref_rate=bo7.CU_REF_STATED, mc=16)
    val = acq(dom.sample_uniform(8, np.random.default_rng(0)))
    assert np.all(np.isfinite(val))


# ------------------------------------------------------------------------------------- item 8: copper's liquidus cap
def _screen_liquidus(d):
    """The liquidus the funnel's screen reads for design ``d`` as the lab makes it (``Campaign.design_id``: amounts to
    0.001 wt%; ``sim_open``, the open CALPHAD node), against which ``policies.Tiered.passes`` applies <= 1250 degC."""
    from twin import truth_cu
    comp = CU.composition({e: round(d.get(e, 0.0), 3) for e in CU.elements})
    return truth_cu.CuTruth(0).sim_open(comp)["liquidus_C"]


def test_copper_liquidus_cap_in_the_search():
    """Issue 594's B12: with ``CU_LIQUIDUS_CAP`` (off by default) copper's 1,250 degC liquidus cap is a limit of the
    search: the planner's own computation is the screen's to the last bits, uniform draws and the GA's returned design
    meet it, and a search pushed toward the highest liquidus stops just under the cap. Without it the same search goes
    far above."""
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    pol = bo7.make("gpbo7", "onr_cu", 0)
    pol._setup_opt()
    assert pol.CU_LIQUIDUS_CAP is False and pol.dom.bb == []
    on = bo7.make("gpbo7", "onr_cu", 0)
    on.CU_LIQUIDUS_CAP = True
    on._setup_opt()
    dom = on.dom
    assert len(dom.bb) == 1 and dom.labels[-1].startswith("liquidus <= 1250") and dom.m == pol.dom.m + 1
    Z = pol.dom.sample_uniform(64, np.random.default_rng(3))
    liq = AO.cu_liquidus_open(dom, Z)
    scr = np.array([_screen_liquidus(dom.to_design(z)) for z in Z])
    assert np.allclose(liq, scr, rtol=0, atol=1e-9) and (scr > 1250.0).any()
    assert all(_screen_liquidus(d) <= 1250.0 for d in on._uniform(64, 5))         # random search's draws, gridded

    class _Hottest:                      # an acquisition that wants the highest liquidus
        n_eval = 0

        def __call__(self, Z):
            return AO.cu_liquidus_open(dom, Z) / 100.0

    cfg = AO.GAConfig(**bo7.GPBO7.GA)
    capped = AO.optimize(_Hottest(), dom, None, seed=1, cfg=cfg)
    free = AO.optimize(_Hottest(), pol.dom, None, seed=1, cfg=cfg)
    for res, d0 in ((capped, dom), (free, pol.dom)):
        assert not d0.check_exact(res["z"])
    zg = dom.to_grid(capped["z"])
    assert zg is not None and not dom.check_exact(zg)
    assert 1245.0 < _screen_liquidus(dom.to_design(zg)) <= 1250.0
    assert _screen_liquidus(dom.to_design(free["z"])) > 1300.0


def test_gpbo7_copper_decision_with_the_cap_and_the_censored_rows():
    """Both switches on, one copper decision of gpbo7 (a small GA): its picks are all under the screen's 1,250 degC,
    and its acquisition used the three censored rows. (Off, the same decision picked one at 1,297 degC.)"""
    from twin.opt import bo7
    pol = bo7.make("gpbo7", "onr_cu", 0)
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=0, polish_rand=0, polish_iter=5)
    pol.init = []
    pol.CU_LIQUIDUS_CAP = pol.CU_CENSORED = True
    new = [a for a in pol.propose(_cu_view(), 3) if a.get("kind") == "powder"]
    assert len(new) == 3 and all(_screen_liquidus(a["design"]) <= 1250.0 for a in new)
    assert all(not pol.dom.check_exact(pol.dom.from_design(a["design"])) for a in new)
    assert pol.last_decision["cens"]["ids"] == [209, 210, 211] and pol.counts["cens_rows"] == 3
