"""Issue 605: ``bofn7`` (twin/opt/bofn7.py) and copper's open CALPHAD node with its own error (twin/opt/calphad7.py).
Each test runs in seconds to a minute; no twin is run to its end. Everything is simulated."""
import json
import re
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402
import torch  # noqa: E402

from twin import spaces  # noqa: E402
from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import bo7  # noqa: E402
from twin.opt import bofn7 as BF  # noqa: E402
from twin.opt import calphad7 as C7  # noqa: E402

AL, CU = spaces.AL, spaces.CU
HERE = Path(__file__).resolve().parents[1]
warnings.simplefilter("ignore")


def _gp(n=30, d=5, seed=0):
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.mlls import ExactMarginalLogLikelihood
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, d, dtype=torch.double, generator=g) * 3
    Y = X.sin().sum(-1, keepdim=True) + 0.1 * torch.randn(n, 1, dtype=torch.double, generator=g)
    b = torch.stack([X.min(0).values - 0.1, X.max(0).values + 0.1])
    gp = SingleTaskGP(X, Y, input_transform=Normalize(d, bounds=b), outcome_transform=Standardize(1))
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    return gp.eval()


def _net(key="flaime_al", nrow=60, seed=0):
    """A bofn7 planner whose nodes are fitted on a synthetic network (each node a smooth function of its inputs)."""
    pol = BF.BOFN7(key, 0, None)
    pol._setup_opt()
    dom = pol.dom
    rng = np.random.default_rng(seed)
    U = dom.to_unit(dom.sample_uniform(nrow, rng))
    vals = {}
    for nd in pol.nodes:
        P = np.stack([vals[p] for p in nd.parents], -1) if nd.parents else np.zeros((nrow, 0))
        X = np.hstack([U[:, nd.cols], P])
        y = np.sin(X @ rng.normal(size=X.shape[1])) + 0.05 * rng.normal(size=nrow)
        if nd.name == "log_por":
            y = y - 6.0
        if nd.name == "log_crack":
            y = y - 4.0
        if nd.name == "ys":
            y = 250.0 + 60.0 * y
        vals[nd.name] = y
        pol.nfits[nd.name].update(X, y)
    return pol, U


# ------------------------------------------------------------------------------------- the network's arithmetic
def test_bofn7_gp_part_matches_botorch():
    """``_GPPart`` is SingleTaskGP's own posterior: the same mean and covariance, fresh and after
    ``condition_on_observations``."""
    gp = _gp()
    Z = torch.rand(7, 5, dtype=torch.double) * 3
    gp.posterior(Z[:1])
    cond = gp.condition_on_observations(torch.rand(4, 5, dtype=torch.double) * 3, torch.randn(4, 1, dtype=torch.double))
    for m in (gp, cond.eval()):
        p = m.posterior(Z)
        part = BF._GPPart(m)
        mu, cov = part.mean_cov(part.scaled(Z))
        assert torch.allclose(part.raw(mu), p.mean.squeeze(-1), atol=1e-9)
        assert torch.allclose(cov * part.ysd ** 2, p.covariance_matrix, atol=1e-9)


@pytest.mark.parametrize("key", ["flaime_al", "onr_cu"])
def test_bofn7_cached_equals_plain(key):
    """The baseline cache gives the joint samples the plain path gives, for every candidate of a batch."""
    pol, U = _net(key)
    net = pol.network()
    nB = 25
    XB = torch.as_tensor(U[:nB], dtype=torch.double)
    net.set_baseline(XB)
    Xc = torch.as_tensor(U[nB:nB + 6], dtype=torch.double)
    Xf = torch.cat([XB.expand(6, nB, XB.shape[-1]), Xc.unsqueeze(1)], -2)
    eps = torch.randn(32, 1, nB + 1, net.K, dtype=torch.double).expand(32, 6, nB + 1, net.K)
    a = net.sample(Xf, eps)
    assert net.n_cached == 1
    b = net._sample_plain(Xf, eps)
    assert torch.allclose(a, b, atol=1e-6)


@pytest.mark.parametrize("key", ["flaime_al", "onr_cu"])
def test_bofn7_network_samples_are_botorchs_chained_posteriors(key):
    """593's item 9, against a reference: the network sampled the textbook way (Astudillo and Frazier 2021, and PR 656's
    sampler): node by node, each node's own BoTorch ``SingleTaskGP.posterior`` at its design columns and its parents'
    sampled values, jointly over a sample's points, factored by linear_operator's ``psd_safe_cholesky``. From the same
    base samples it gives NetModel's samples, before and after the nodes are conditioned on new rows."""
    from linear_operator.utils.cholesky import psd_safe_cholesky
    pol, U = _net(key, nrow=40)
    Q, S = 5, 16
    X = torch.as_tensor(U[40:40 + Q] if len(U) > 40 + Q else U[:Q], dtype=torch.double)
    eps = torch.randn(S, Q, len(pol.nodes), dtype=torch.double, generator=torch.Generator().manual_seed(3))
    for step in range(2):
        net = pol.network()
        ours = net._sample_plain(X, eps)                                     # (S, Q, outputs)
        vals = {}
        with torch.no_grad():
            for k, nd in enumerate(pol.nodes):
                xin = X[:, nd.cols].expand(S, Q, len(nd.cols))
                if nd.parents:
                    xin = torch.cat([xin, torch.stack([vals[p] for p in nd.parents], -1)], -1)
                post = pol.nfits[nd.name].model.posterior(xin)               # a batch of S, Q points each
                L = psd_safe_cholesky(post.covariance_matrix)
                vals[nd.name] = post.mean.squeeze(-1) + (L @ eps[..., k].unsqueeze(-1)).squeeze(-1)
        ref = torch.stack([vals[o] for o in net.out], -1)
        assert ours.shape == ref.shape == (S, Q, len(net.out))
        assert torch.allclose(ours, ref, rtol=1e-6, atol=1e-6)
        if step == 0:                                    # new rows: every node conditioned (condition_on_observations)
            rng = np.random.default_rng(5)
            U2 = pol.dom.to_unit(pol.dom.sample_uniform(3, rng))
            for nd in pol.nodes:
                f = pol.nfits[nd.name]
                X2 = np.hstack([U2[:, nd.cols], rng.normal(size=(3, len(nd.parents)))])
                f.update(np.vstack([f.X.numpy(), X2]), np.concatenate([f.Y.numpy().reshape(-1), rng.normal(size=3)]))
            assert all(f.log[-1][1] == "cond" for f in pol.nfits.values())


def test_bofn7_objective_and_constraints_are_gpbo7s():
    """bofn7 scores a sample with gpbo7's own objective and constraints (taken from a bo7.Acq)."""
    for key in ("flaime_al", "onr_cu"):
        pol = BF.BOFN7(key, 0, None)
        pol._setup_opt()
        obj, cons = pol.objective(6.65)
        names = bo7.AL_OUT if key == "flaime_al" else bo7.CU_OUT
        from botorch.models import SingleTaskGP
        X1 = torch.rand(2, pol.dom.d, dtype=torch.double)
        ms = {k: SingleTaskGP(X1, torch.rand(2, 1, dtype=torch.double)).eval() for k in names}
        ref = bo7.Acq(key, ms, X1[:1].numpy(), np.zeros((0, pol.dom.d)), pol.made_m, None, pol.dom, ref_rate=6.65, mc=4)
        Z = torch.randn(16, 3, 1, len(names), dtype=torch.double)
        Z[..., names.index("ys")] = 200 + 80 * Z[..., names.index("ys")]
        X = torch.rand(3, 1, pol.dom.d, dtype=torch.double)
        assert torch.allclose(obj(Z, X), ref.acqf.objective(Z, X))
        for c, r in zip(cons, ref.acqf._constraints):
            assert torch.allclose(c(Z), r(Z))


def test_bofn7_acquisition_is_botorchs_qlognei_and_deterministic():
    """NetAcq is BoTorch's qLogNEI (a subclass that computes the incumbent once) on the network, with X_pending; the
    same design scores the same at every call, and a pending copy of a design lowers its value."""
    pol, U = _net("flaime_al")
    net = pol.network()
    obj, cons = pol.objective(9.0)
    cost = AO.CostModel(1000.0, np.full(pol.dom.E, 10.0))
    acq = BF.NetAcq(net, U[:20], U[20:23], pol.made_m, cost, pol.dom, obj, cons, seed=1, mc=64)
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    assert isinstance(acq.acqf, qLogNoisyExpectedImprovement) and acq.acqf.incremental
    Z = pol.dom.from_unit(U[30:40])
    v1, v2 = acq(Z), acq(Z)
    assert np.array_equal(v1, v2) and np.all(np.isfinite(v1))
    i = int(np.argmax(v1))
    a2 = acq.with_pending(np.vstack([acq.Xp_kept.reshape(-1, pol.dom.d), U[30 + i][None]]), seed=1)
    assert a2(Z[i:i + 1])[0] < v1[i] - 1.0
    X = torch.as_tensor(U[30:33], dtype=torch.double).requires_grad_(True)
    acq.torch_unit(X).sum().backward()
    assert torch.isfinite(X.grad).all() and X.grad.abs().sum() > 0


def test_bofn7_baseline_is_pruned_alone_when_designs_in_flight_beat_it(monkeypatch):
    """Issue 605's crash: when the designs in flight beat every tested design in every sample, the joint pruning kept
    no tested design and the fallback kept them all (129, out of memory). The baseline is now pruned alone, as BoTorch's
    ``prune_baseline`` does for gpbo7, so it keeps the baseline's own best designs whatever the designs in flight do."""
    import botorch.acquisition.utils as BU
    pol, U = _net("flaime_al")
    net = pol.network()
    obj, cons = pol.objective(9.0)
    cost = AO.CostModel(1000.0, np.full(pol.dom.E, 10.0))
    real, calls = BU.prune_inferior_points, []
    Xb, Xp = U[:20], U[20:26]
    Tp = torch.as_tensor(Xp, dtype=torch.double)

    def prune(model, X, **kw):              # a joint call (one with designs in flight) keeps only designs in flight
        calls.append(len(X))
        n_p = int((X.unsqueeze(1) == Tp.unsqueeze(0)).all(-1).any(-1).sum())
        return X[-n_p:] if n_p else real(model, X, **kw)
    monkeypatch.setattr(BU, "prune_inferior_points", prune)
    acq = BF.NetAcq(net, Xb, Xp, pol.made_m, cost, pol.dom, obj, cons, seed=1, mc=64)
    alone = real(net, torch.as_tensor(Xb, dtype=torch.double), objective=obj, constraints=cons, num_samples=64,
                 sampler=acq._sampler(len(Xb), 2))
    assert calls[0] == len(Xb) and acq.n_base_kept == len(alone) < len(Xb)
    assert torch.equal(acq.Xb_kept, alone) and acq.n_pend == len(Xp)
    assert np.all(np.isfinite(acq(pol.dom.from_unit(U[30:34]))))


def test_bofn7_models_keep_every_row_and_condition_between_refits():
    """No row cap: a node conditions on new rows between refits and refits at 10 % growth (bo7.Fit's rule)."""
    pol, U = _net("flaime_al", nrow=40)
    f = pol.nfits["log_por"]
    X, Y = f.X.numpy(), f.Y.numpy().reshape(-1)
    Xn = np.vstack([X, X[:2] + 0.01])
    Yn = np.concatenate([Y, Y[:2]])
    assert f.update(Xn, Yn) == "cond" and f.model.train_inputs[0].shape[0] == 42
    X3 = np.vstack([Xn] + [X[:1] + 0.02 * (i + 1) for i in range(3)])
    Y3 = np.concatenate([Yn, Y[:3]])
    assert f.update(X3, Y3) == "fit" and f.model.train_inputs[0].shape[0] == 45


# ------------------------------------------------------------------------------------- the sealed truth
def test_bofn7_never_reaches_the_truth():
    """Like round 7's test for bo7.py: no planner file dereferences the campaign or the truth's stores."""
    txt = (HERE / "opt" / "bofn7.py").read_text()
    assert not re.search(r"__self__|_lot_truth|_part_truth|\.truth\b|demonstrated", txt)
    assert not re.search(r"\.proxy\(|Tiered|_prescreen|sim_of\(", txt)      # no proxy prior, no private prescreen


def _al_view():
    """Round 7's synthetic view (six designs: three tested, an unsound build, two lots without powder), with each lot's
    powder measured and each design's open calculation back, so every node has rows."""
    from twin.tests.test_round7 import _al_view as base
    v = base()
    r = np.random.default_rng(1)
    for lid, L in v["lots"].items():
        if L["measured"]["cut_g"] > 30:
            L["measured"].update(oxygen_ppm=float(r.uniform(300, 900)),
                                 sem=dict(satellite_frac=float(r.uniform(0.05, 0.3)), sphericity=0.9))
    for did in v["designs"]:
        v["sims"].append(dict(kind="sim_open", design=did, proc={},
                              out=dict(kou_K=float(r.uniform(200, 900)), liquidus_C=float(r.uniform(630, 700)),
                                       freezing_range_K=50.0, Q_K=10.0, eutectic_liquid=0.05), t=0.0))
    return v


def test_bofn7_runs_on_a_view_with_no_campaign_behind_it():
    """A sealed run: bofn7 decides from a synthetic view whose ``estimate`` is a plain function (no campaign, so no
    truth to reach). Its picks meet every limit exactly, it asks for the open calculation of what it starts, and the
    nodes take the rows the view has."""
    pol = BF.make("bofn7", "flaime_al", 0)
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=1, polish_rand=0, polish_iter=5)
    pol.init = []
    pol.REUSE_SCREEN, pol.REUSE_ITER = 4, 3
    v = _al_view()
    acts = pol.propose(v, 3)
    new = [a for a in acts if a.get("kind") == "powder"]
    reprints = [a for a in acts if a.get("kind") == "print" and a.get("_reuse")]
    assert new or reprints
    assert all(not pol.dom.check_exact(pol.dom.from_design(a["design"])) for a in new)
    sims = [a for a in acts if a.get("kind") == "sim_open"]
    assert not sims                                # every composition with a lot has its calculation; picks are predicted
    ld = pol.last_decision
    assert ld["n_rows"]["c_kou"] == 6 and ld["n_rows"]["p_ox"] == 4
    assert ld["n_rows"]["log_por"] == 4 and ld["n_rows"]["ys"] == 3
    for a in reprints:
        L = v["lots"][a["lot"]]
        assert L["remaining_g"] >= BF.PRINT_FILL_G and len(a["params"]) == 9
        atom = {x.name for x in spaces.ATOMIZER}
        assert all(a["params"][0][k] == v["design_inputs"][L["design"]][k] for k in atom)


def test_bofn7_asks_for_the_calculation_of_what_it_started_only():
    """The open calculation is asked for each composition with a lot and none yet, once; never for a design only
    proposed (the CALPHAD node predicts those)."""
    pol = BF.make("bofn7", "flaime_al", 0)
    pol._setup_opt()
    v = _al_view()
    lid = next(iter(v["lots"]))
    did = v["lots"][lid]["design"]
    v["sims"] = [s for s in v["sims"] if s["design"] != did]
    prop = [dict(kind="powder", design=dict(v["design_inputs"][d], Mg=1.234)) for d in list(v["designs"])[:3]]
    req = pol.sim_requests(v, prop)
    assert [comp_key for comp_key in (BF.comp_key(pol.space, pol.space.composition(a["design"])) for a in req)] == \
        [BF.comp_key(pol.space, pol.space.composition(v["design_inputs"][did]))]
    assert pol.sim_requests(v, prop) == []         # asked once
    N = pol.net_data(v)
    assert len(N.rows["c_kou"][2]) == len(v["lots"]) - 1


def test_bofn7_defers_calculations_while_the_old_start_decides(monkeypatch):
    """``DEFER_SIMS`` (PR 606): no calculation is asked for while the old start decides, so the old start is gpbo7's
    call for call; at the first decision the network cannot fit without them, the old start decides once more, the
    calculations are asked for then, and the steps taken from the list go back on it, in order (issue 605's code
    dropped them)."""
    monkeypatch.setattr(BF.BOFN7, "DEFER_SIMS", True)
    pol = BF.make("bofn7", "flaime_al", 0)
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=1, polish_rand=0, polish_iter=5)
    v = _al_view()
    pol.init = [dict(v["design_inputs"][d]) for d in list(v["designs"])[:2]]
    pol._init_kinds = ["initial design"] * 2
    acts = pol.propose(v, 3)
    assert pol._old_start and not [a for a in acts if a.get("kind") == "sim_open"]
    monkeypatch.setattr(BF.BOFN7, "DEFER_SIMS", False)
    pol2 = BF.make("bofn7", "flaime_al", 0)
    pol2.init = [dict(v["design_inputs"][d]) for d in list(v["designs"])[:2]]
    pol2._init_kinds = ["initial design"] * 2
    v2 = _al_view()
    v2["sims"] = []
    assert [a for a in pol2.propose(v2, 3) if a.get("kind") == "sim_open"]     # issue 605: asked from the start
    monkeypatch.setattr(BF.BOFN7, "DEFER_SIMS", True)
    pol3 = BF.make("bofn7", "flaime_al", 0)
    pol3.GA = dict(pol.GA)
    pol3.init = []
    v3 = _al_view()
    v3["sims"] = []                                   # informative, but no calculation back: c_kou has no rows
    for B in v3["builds"].values():
        B["_asked"] = True
    for L in v3["lots"].values():
        L["_printed"] = 1
    steps = [dict(kind="test", build=b) for b in list(v3["builds"])[:2]]
    pol3.todo = [dict(a) for a in steps]
    seen = {}
    orig = BF.P3.GPBO3.propose

    def old_start(self, v, n):
        seen["todo"] = [dict(a) for a in self.todo]
        return orig(self, v, n)

    monkeypatch.setattr(BF.P3.GPBO3, "propose", old_start)
    acts = pol3.propose(v3, 4)
    assert seen["todo"][:2] == steps                 # back on the list, in order, before the old start decides
    assert acts[:2] == steps and not pol3._old_start
    assert [a for a in acts if a.get("kind") == "sim_open"]      # asked for now that the network decides


def test_bofn7_releases_a_decisions_caches_without_changing_it(monkeypatch):
    """``RELEASE`` (PR 606): at the end of a decision every acquisition it built drops its BoTorch acquisition and
    the network its cached samples, and the decision is the same as without."""
    picks = {}
    released = []
    orig = BF.NetAcq.release

    def rec(self):
        released.append(self)
        return orig(self)

    monkeypatch.setattr(BF.NetAcq, "release", rec)
    for on in (False, True):
        monkeypatch.setattr(BF.BOFN7, "RELEASE", on)
        pol = BF.make("bofn7", "flaime_al", 0)
        pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=1, polish_rand=0, polish_iter=5)
        pol.init = []
        pol.REUSE_SCREEN, pol.REUSE_ITER = 4, 3
        acts = pol.propose(_al_view(), 3)
        picks[on] = [json.dumps(a, sort_keys=True, default=str) for a in acts]
    assert picks[True] == picks[False]
    assert len(released) == BF.BOFN7.N_PICK
    assert all(a.acqf is None and a.net._cache is None and not a.net.parts for a in released)


def test_bofn7_reprint_is_pending_until_its_build_is_back_and_tested():
    """A reprint joins X_pending at its own settings until its build is back and tested (or skipped), and its design is
    not counted in flight because of it."""
    pol = BF.make("bofn7", "flaime_al", 0)
    pol._setup_opt()
    v = _al_view()
    pol.net_data(v)                                # snapshots the lots' powder
    lid = next(lid for lid, L in v["lots"].items() if L["measured"]["cut_g"] > 30 and lid - 100 + 200 in v["builds"])
    did = v["lots"][lid]["design"]
    x = pol.dom.to_unit(bo7._z(pol.dom, v["design_inputs"][did], v["lots"][lid]["proc"]))[0]
    rz = dict(lot=lid, x=x, value=-10.0, log_nei=-3.0)
    a = pol.reprint(v, rz, -11.0)
    assert len(pol.reuse_state(v)) == 1
    v["pending"].append(dict(kind="print", key=("lot", lid), t=0.0))
    obs = pol.observed(v)
    inflight, _ = pol.work_state(v, obs)
    assert did not in inflight
    v["builds"][999] = dict(design=did, lot=lid, bars_at=0, measured=[dict(rel_density=0.999, crack_density=0.0,
                                                                          params=a["params"][0])])
    v["pending"] = [dict(kind="test", key=("build", 999), t=0.0)]
    v["builds"][999]["_asked"] = True
    assert len(pol.reuse_state(v)) == 1
    v["pending"] = []
    v["tests"].append(dict(design=did, build=999, measured=dict(ys_MPa=250.0, el_pct=6.0)))
    assert len(pol.reuse_state(v)) == 0


def test_bofn7_reprint_turned_away_for_capacity_waits_for_the_printer():
    """A reprint the engine turns away for capacity (the printer busy, or the plan full) waits in ``todo`` and stays in
    flight, as gpbo7's downstream steps do (``GPBO3.rejected``), and is offered again at the next call before any new
    design; turned away for any other reason it is dropped. (In issue 605's paired runs it was dropped either way, and
    almost no reprint was made in the conventional lab.)"""
    pol = BF.make("bofn7", "flaime_al", 0)
    pol._setup_opt()
    v = _al_view()
    pol.net_data(v)
    lid = next(lid for lid, L in v["lots"].items() if L["measured"]["cut_g"] > 30 and lid - 100 + 200 in v["builds"])
    did = v["lots"][lid]["design"]
    x = pol.dom.to_unit(bo7._z(pol.dom, v["design_inputs"][did], v["lots"][lid]["proc"]))[0]
    a = pol.reprint(v, dict(lot=lid, x=x, value=-10.0, log_nei=-3.0), -11.0)
    pol.rejected(a, "capacity")
    assert pol.todo and pol.todo[0] is a and len(pol.reuse_state(v)) == 1 and pol.counts["reuse_retry"] == 1
    again = pol.take(1)
    assert again == [a]
    pol.rejected(a, "lot empty")
    assert a not in pol.todo and len(pol.reuse_state(v)) == 0


# ------------------------------------------------------------------------------------- copper's open node
def test_calphad7_copper_node_has_its_own_error_and_keeps_the_liquidus():
    from twin.truth_cu import CuTruth
    C7.uninstall()
    T = CuTruth(0)
    comp = {"Al": 9.5, "Ni": 5.0, "Fe": 4.5, "Mn": 1.0}
    comp["Cu"] = 100 - sum(comp.values())
    old = T.sim_open(comp)
    th = T.thermo(comp)
    assert old["beta_900"] == pytest.approx(th["beta_900"]) and old["kappa_700"] == pytest.approx(th["kappa_700"])
    C7.install()
    try:
        new = T.sim_open(comp)
        assert new["liquidus_C"] == old["liquidus_C"] and new["freezing_range_K"] == old["freezing_range_K"]
        b10 = T.open.run(comp)["beta_1000"]
        assert new["beta_900"] == pytest.approx(min(max(th["beta_900"] + 0.7 * (b10 - th["beta_900"]), 0), 1))
        assert new["kappa_700"] != pytest.approx(th["kappa_700"])
        assert T.sim_open(comp) == new                       # deterministic: no random stream drawn
    finally:
        C7.uninstall()


# ------------------------------------------------------------------------------------- issue 593 / 594 items for bofn7
def _small_bofn7():
    pol = BF.make("bofn7", "flaime_al", 0)
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=1, polish_rand=0, polish_iter=5)
    pol.init = []
    pol.REUSE_SCREEN, pol.REUSE_ITER = 4, 3
    return pol


def _acts_key(acts):
    return [(a.get("kind"), json.dumps(a.get("design"), sort_keys=True, default=str), a.get("lot"),
             json.dumps(a.get("params"), sort_keys=True, default=str)) for a in acts
            if a.get("kind") in ("powder", "print", "sim_open")]


def test_bofn7_resumes_from_a_pickle_to_the_same_picks():
    """593's item 13: a checkpoint pickles the twin with its planners (twin/ckpt6.py); a bofn7 restored from a pickle
    taken after a decision makes the next decision exactly as the one that carried on (network, reuse and all)."""
    import pickle
    from twin import ckpt6
    pol = _small_bofn7()
    pol.propose(_al_view(), 3)
    blob, g = ckpt6.dumps(pol), ckpt6.globals_state()
    v2 = _al_view()
    v2["now_h"] += 48.0
    v2["builds"][204]["measured"][0]["rel_density"] = 0.996   # a new reading: the nodes update
    first = _acts_key(pol.propose(v2, 3))
    ckpt6.set_globals_state(g)
    again = _acts_key(pickle.loads(blob).propose(v2, 3))
    assert first and first == again


def test_bofn7_reprint_settings_meet_every_limit():
    """593's item 2, 594's item 8: a reprint's settings (the bars' and the eight cubes' around them) are inside the
    space's limits even when the search hands it a corner, and its atomizer settings are the lot's own."""
    pol = BF.make("bofn7", "flaime_al", 0)
    pol._setup_opt()
    v = _al_view()
    pol.net_data(v)
    lid = next(lid for lid, L in v["lots"].items() if L["measured"]["cut_g"] > 30)
    L = v["lots"][lid]
    x = pol.dom.to_unit(bo7._z(pol.dom, v["design_inputs"][L["design"]], L["proc"]))[0]
    for edge in (0.0, 1.0):
        x2 = x.copy()
        for j, p in enumerate(pol.dom.proc):
            if p.name not in BF.ATOM:
                x2[pol.dom.E + j] = edge
        a = pol.reprint(v, dict(lot=lid, x=x2, value=-10.0, log_nei=-3.0), -11.0)
        assert len(a["params"]) == 9
        for prm in a["params"]:
            for p in spaces.SPACES["flaime_al"].process:
                assert p.lo - 1e-9 <= prm[p.name] <= p.hi + 1e-9, (p.name, prm[p.name])
            for k in BF.ATOM:
                assert prm[k] == pytest.approx(v["design_inputs"][L["design"]][k])


def test_bofn7_node_rows_carry_the_settings_they_were_made_at():
    """593's items 4 and 5, 594's item 1: each part and property node's rows are gpbo7's rows for the same quantity
    (the lot's atomizer settings, the part's own print settings, the same readings), a lot's powder rows sit at the lot's
    own atomizer settings, and a lot that made no powder is a row of the "made" classifier only."""
    pol = BF.make("bofn7", "flaime_al", 0)
    pol._setup_opt()
    v = _al_view()
    N = pol.net_data(v)
    D = bo7.data_al(None, v, pol.dom)
    for q in ("log_por", "log_crack", "ys", "log_el"):
        U, Y = np.array(N.rows[q][0]), np.array(N.rows[q][2])
        assert U.shape == np.array(D.q[q][0]).shape
        assert np.allclose(U, np.array(D.q[q][0])) and np.allclose(Y, np.array(D.q[q][1]))
    made = [(lid, x) for lid, x in zip(D.lot_ids, D.made[0])]
    with_powder = [x for lid, x in made if v["lots"][lid]["measured"]["cut_g"] > 30]
    assert np.allclose(np.array(N.rows["p_ox"][0]), np.array(with_powder))
    assert len(D.made[1]) == 6 and len(N.rows["p_ox"][2]) == len(with_powder) == 4


# ------------------------------------------------------------------------------------- round 8's switches (PR 604)
def test_bofn7_takes_round8s_rerun_switches():
    """Round 8's switches for the rerun reach bofn7 as they reach gpbo7, so the two keep differing only in the network:
    copper's liquidus cap is a limit of the same search domain, ``REFIT_GROWTH_BY`` sets a node's refit growth by name,
    ``WARM_GENS`` warm-starts a decision's later picks. ``CU_CENSORED``, which the network can't carry, stops a copper
    run at its first decision rather than letting the two differ silently."""
    cu, g = BF.make("bofn7", "onr_cu", 0), bo7.make("gpbo7", "onr_cu", 0)
    for p in (cu, g):
        p.CU_LIQUIDUS_CAP = True
        p._setup_opt()
    assert cu.dom.labels == g.dom.labels and cu.dom.labels[-1].startswith("liquidus <= 1250")
    off = BF.make("bofn7", "onr_cu", 0)
    off._setup_opt()
    assert off.dom.bb == [] and off.dom.m == cu.dom.m - 1
    al = BF.make("bofn7", "flaime_al", 0)
    al.REFIT_GROWTH_BY = {"log_por": 0.05}
    al._setup_opt()
    assert al.nfits["log_por"].growth == 0.05 and al.nfits["log_crack"].growth == al.REFIT_GROWTH == 0.10
    pol = _small_bofn7()
    pol.WARM_GENS = 2
    pol.propose(_al_view(), 3)
    assert pol.counts.get("warm", 0) >= 1
    cold = _small_bofn7()
    cold.propose(_al_view(), 3)
    assert cold.counts.get("warm", 0) == 0
    bad = BF.make("bofn7", "onr_cu", 0)
    bad.CU_CENSORED = True
    with pytest.raises(NotImplementedError):
        bad._setup_opt()


def _cu_net_view():
    """Round 8's copper view (eight tested large deposits, three coupons without a day-30 result) with each lot's powder
    measured and each design's open calculation back, so every copper node has rows. Synthetic numbers throughout."""
    from twin.tests.test_round8 import _cu_view
    v = _cu_view()
    r = np.random.default_rng(2)
    for L in v["lots"].values():
        L["measured"].update(oxygen_ppm=float(r.uniform(200, 800)),
                             sem=dict(satellite_frac=float(r.uniform(0.05, 0.3)), sphericity=0.9))
    for did in v["designs"]:
        v["sims"].append(dict(kind="sim_open", design=did, proc={}, t=0.0,
                              out=dict(freezing_range_K=float(r.uniform(20, 80)), beta_900=float(r.uniform(0, 0.3)),
                                       kappa_700=float(r.uniform(0, 0.1)), liquidus_C=float(r.uniform(1030, 1100)))))
    return v


def test_bofn7_copper_decision_meets_the_liquidus_cap():
    """A copper decision through the whole network (four CALPHAD nodes, powder, part, strength, elongation and the
    corrosion rate), with round 8's liquidus cap on: every new design meets every limit exactly and has a liquidus,
    as the funnel's screen computes it, at or under 1,250 degC; every node took the view's rows."""
    from twin.tests.test_round8 import _screen_liquidus
    pol = BF.make("bofn7", "onr_cu", 0)
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=0, polish_rand=0, polish_iter=5)
    pol.init = []
    pol.CU_LIQUIDUS_CAP = True
    acts = pol.propose(_cu_net_view(), 3)
    new = [a for a in acts if a.get("kind") == "powder"]
    assert len(new) == 3
    assert all(not pol.dom.check_exact(pol.dom.from_design(a["design"])) for a in new)
    assert all(_screen_liquidus(a["design"]) <= 1250.0 for a in new)
    ld = pol.last_decision
    assert all(ld["n_rows"][c] == 11 for c in ("c_fr", "c_b9", "c_k7", "c_tl", "p_ox", "p_sat"))
    assert ld["n_rows"]["log_rate"] == 8 and ld["n_rows"]["ys"] >= 8
    assert not [a for a in acts if a.get("kind") == "print"]            # copper: no reuse
