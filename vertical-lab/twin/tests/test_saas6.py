"""The SAAS arm (twin/opt/saas6.py, issue 551): BoTorch's default NUTS settings, a fresh chain at every new result, the
same data as the default GP, the numpy posterior, the timing record, the policies and the grid's SAAS experiments.

The fits here use tiny chains (``TWIN_SAAS_NUTS``) except where the defaults themselves are checked; each still costs a
few seconds, nearly all of it JAX compiling."""
from __future__ import annotations

import json
import os

import numpy as np
import pytest

os.environ.setdefault("TWIN6_OUT", "/tmp/twin6_test")

pytest.importorskip("numpyro", reason="BoTorch 0.18.1 fits SAAS models with NumPyro (botorch[fully_bayesian])")

from twin import bench6 as B6  # noqa: E402
from twin.opt import gp as G  # noqa: E402
from twin.opt import saas6 as S  # noqa: E402

TINY = "8,8,2"


@pytest.fixture
def rec(tmp_path, monkeypatch):
    """A fresh record in a temporary directory, tiny chains."""
    monkeypatch.setenv("TWIN_SAAS_OUT", str(tmp_path))
    monkeypatch.setenv("TWIN_SAAS_NUTS", TINY)
    old = S.REC
    S.REC = S.Recorder()
    yield tmp_path
    S.REC = old


def _data(n, d=6, seed=0):
    r = np.random.default_rng(seed)
    X = r.random((n, d))
    y = np.sin(3 * X[:, 0]) + 0.5 * X[:, 1] ** 2 + 0.05 * r.standard_normal(n)
    return X, y


# ------------------------------------------------------------------------------------------------- settings, the fit
def test_nuts_defaults_are_botorchs(monkeypatch):
    """The arm's settings are BoTorch's own defaults, read from its signature: 512 warm-up steps, 256 samples, thinning
    16 (16 draws kept), tree depth 6 in BoTorch 0.18.1, the version round 6 pins."""
    import inspect

    import botorch
    from botorch.fit import fit_fully_bayesian_model_nuts as f
    p = inspect.signature(f).parameters
    D = S.nuts_defaults()
    assert D == dict(warmup=p["warmup_steps"].default, samples=p["num_samples"].default,
                     thinning=p["thinning"].default, max_tree_depth=p["max_tree_depth"].default)
    if botorch.__version__ == "0.18.1":
        assert D == dict(warmup=512, samples=256, thinning=16, max_tree_depth=6)
    monkeypatch.delenv("TWIN_SAAS_NUTS", raising=False)
    assert S.nuts_setting() == D


def test_fit_nuts_is_botorchs():
    """``fit_nuts`` draws exactly what BoTorch's ``fit_fully_bayesian_model_nuts`` draws (same seed, same settings):
    the diagnostics it collects change no draw."""
    import torch
    from botorch.fit import fit_fully_bayesian_model_nuts
    X, y = _data(12)
    ys = (y - y.mean()) / y.std()
    a, b = S.saas_model(X, ys), S.saas_model(X, ys)
    res = S.fit_nuts(a, seed=7, warmup=16, samples=16, thinning=4)
    fit_fully_bayesian_model_nuts(b, warmup_steps=16, num_samples=16, thinning=4, disable_progbar=True, seed=7)
    for pa, pb in ((a.covar_module.base_kernel.lengthscale, b.covar_module.base_kernel.lengthscale),
                   (a.covar_module.outputscale, b.covar_module.outputscale), (a.likelihood.noise, b.likelihood.noise),
                   (a.mean_module.constant, b.mean_module.constant)):
        assert torch.equal(pa, pb)
    U = torch.as_tensor(np.random.default_rng(1).random((5, X.shape[1])), dtype=torch.double)
    with torch.no_grad():
        assert torch.equal(a.posterior(U).mean, b.posterior(U).mean)
    nz = res["nuts"]
    assert nz["kept"] == 4 and nz["warmup"] == 16 and nz["samples"] == 16 and nz["thinning"] == 4
    assert nz["step_size"] > 0 and 1 <= nz["tree_depth"]["max"] <= nz["max_tree_depth"] == 6
    assert sum(nz["tree_depth"]["hist"].values()) == 16 and nz["leapfrog"]["total"] >= 16
    assert 0 <= nz["accept_prob"] <= 1 and nz["divergences"] >= 0
    assert res["wall_s"] > 0 and res["cpu_s"] > 0 and 0 <= nz["compile_s"] <= res["wall_s"] + 1


# ------------------------------------------------------------------------------------------------- the node
def test_saas_node_refits_at_every_new_result(rec):
    """A fresh chain at every new result and none without one; each fit is a row with what the task asks for."""
    X, y = _data(10)
    nd = S.SaasNode(seed=3, ctx=dict(campaign="flaime_al", policy="saasbo", node="utility", output=0))
    nuts0 = G.STATS["nuts"]
    for n in (5, 6, 6, 7, 9):
        nd.fit(X[:n], y[:n])
    assert nd.fits == 4 and nd.n == 9 and G.STATS["nuts"] - nuts0 == 4
    assert nd.mcmc is None and nd.state is None                    # nothing is carried from one chain to the next
    rows = [json.loads(l) for p in (rec / "timings.d").glob("*.jsonl") for l in p.read_text().splitlines()]
    assert [r["n"] for r in rows] == [5, 6, 7, 9]
    for r in rows:
        assert r["schema"] == S.SCHEMA and r["event"] == "nuts_fit" and r["d"] == 6 and r["campaign"] == "flaime_al"
        assert r["defaults"] is False                              # tiny chains say so
        assert r["nuts"]["warmup"] == 8 and r["nuts"]["samples"] == 8 and r["nuts"]["thinning"] == 2
        for k in ("step_size", "tree_depth", "leapfrog", "accept_prob", "divergences", "compile_s"):
            assert k in r["nuts"]
        for k in ("cpu", "cores", "threads", "cpus_allowed", "gpu"):
            assert k in r["hw"]
        for k in ("torch", "pyro", "botorch", "numpyro", "jax", "jaxlib", "jax_x64"):
            assert k in r["sw"]
        assert r["wall_s"] > 0 and r["cpu_s"] > 0


def test_saas_node_keeps_the_default_gps_data(monkeypatch):
    """Same rows as ``gp.Node`` (non-finite rows dropped, the cap of ``max_n`` with its newest half kept), and the same
    calls leave the model as it is: past the cap, neither node takes in another row (``Node.fit``'s rule; the notes,
    2.3)."""
    monkeypatch.setenv("TWIN_SAAS_NUTS", TINY)
    monkeypatch.setenv("TWIN_SAAS_RECORD", "0")
    X, y = _data(12)
    y[2] = np.nan
    a, b = S.SaasNode(max_n=6, seed=0), G.Node("gp", refit_every=1, max_n=6, seed=0)
    for n in (4, 5, 7, 8, 12):
        ma, mb = a.model, b.model
        a.fit(X[:n], y[:n])
        b.fit(X[:n], y[:n])
        assert (a.model is ma) == (b.model is mb), n                 # rebuilt at the same calls
        assert a.n == b.n and a.ymean == pytest.approx(b.ymean) and a.ystd == pytest.approx(b.ystd)
        assert np.allclose(a.model.train_inputs[0].numpy().reshape(-1, 6)[-a.n:],
                           b.model.train_inputs[0].numpy()[-b.n:])
    assert a.n == 6 and a.fits == 3                                  # 3 rows (4 less the NaN), 4, then 6


# ------------------------------------------------------------------------------------------------- the posterior
def test_saas_node_checkpoints(rec, tmp_path):
    """A fitted ``SaasNode`` goes through round 6's checkpoint (twin/ckpt6.py: cloudpickle, as a run that spans several
    jobs is saved at a job's end) and comes back the same: the same predictions, and the next fit draws what an
    unbroken run's next fit draws (a chain's seed is the node's seed plus n; no generator is carried between fits)."""
    from twin import ckpt6
    X, y = _data(9)
    a = S.SaasNode(seed=3)
    a.fit(X[:8], y[:8])
    ckpt6.save(tmp_path / "node.ckpt.xz", dict(node=a))
    b = ckpt6.load(tmp_path / "node.ckpt.xz")["node"]
    U = np.random.default_rng(2).random((5, X.shape[1]))
    for pa, pb in zip(a.predict(U), b.predict(U)):
        np.testing.assert_array_equal(pa, pb)
    a.fit(X, y)
    b.fit(X, y)
    for pa, pb in zip(a.predict(U), b.predict(U)):
        np.testing.assert_array_equal(pa, pb)
    assert a.fits == b.fits == 2 and a.n == b.n == 9


def test_saas_node_predicts_batches(rec):
    """The mixture is over the draws for every input shape: the networks predict (S, M, d) at once, and each of the S
    rows must be what (M, d) gives alone (BoTorch puts the draws' dimension third from the end, not first). And
    ``sample`` returns (S, M) for both, as ``gp.Node`` does."""
    X, y = _data(10)
    nd = S.SaasNode(seed=2)
    nd.fit(X, y)
    U = np.random.default_rng(4).random((5, 7, X.shape[1]))
    m3, s3 = nd.predict(U)
    assert m3.shape == s3.shape == (5, 7)
    for i in range(5):
        m2, s2 = nd.predict(U[i])
        np.testing.assert_allclose(m3[i], m2, rtol=1e-10, atol=1e-12)
        np.testing.assert_allclose(s3[i], s2, rtol=1e-10, atol=1e-12)
    m2, s2 = nd.predict(U[0])
    g = G.Node("gp")
    g.model, g.kind, g.ymean, g.ystd = nd.model, "saas_nuts", nd.ymean, nd.ystd   # gp.Node's own reading, (M, d)
    gm, gs = g.predict(U[0])
    np.testing.assert_allclose(m2, gm, rtol=1e-10)
    np.testing.assert_allclose(s2, gs, rtol=1e-10)
    rng = np.random.default_rng(0)
    assert nd.sample(U, 5, rng).shape == (5, 7) and nd.sample(U[0], 24, rng).shape == (24, 7)
    nd.chunk = 3                                                     # net6's points in pieces: the same numbers
    mc, sc = nd.predict(U)
    np.testing.assert_allclose(mc, m3, rtol=1e-10)
    np.testing.assert_allclose(sc, s3, rtol=1e-10)


def test_tinysaas_is_the_node(rec):
    """``TinySAAS`` predicts what the node predicts (the mixture over its draws), and ``with_rows`` is the model with
    the extra rows at the same draws (BoTorch's own model, the samples loaded on the longer data)."""
    import torch
    X, y = _data(14)
    nd = S.SaasNode(seed=1)
    nd.fit(X[:10], y[:10])
    g = S.TinySAAS(nd)
    U = np.random.default_rng(2).random((9, 6))
    m1, s1 = nd.predict(U)
    m2, s2 = g.predict(U)
    assert np.allclose(m1, m2, atol=1e-8) and np.allclose(s1, s2, atol=1e-8)
    # the kriging believer: condition on 3 more rows at fixed draws
    h = g.with_rows(X[10:13], y[10:13])
    m = S.saas_model(np.vstack([X[:10], X[10:13]]), np.concatenate([(y[:10] - nd.ymean) / nd.ystd,
                                                                      (y[10:13] - nd.ymean) / nd.ystd]))
    cm = nd.model.covar_module
    m.load_mcmc_samples(dict(lengthscale=cm.base_kernel.lengthscale.detach().reshape(-1, 6),
                             outputscale=cm.outputscale.detach().reshape(-1),
                             noise=nd.model.likelihood.noise.detach().reshape(-1),
                             mean=nd.model.mean_module.constant.detach().reshape(-1)))
    m.eval()
    with torch.no_grad():
        post = m.posterior(torch.as_tensor(U, dtype=torch.double))
        mu, var = post.mean.squeeze(-1), post.variance.squeeze(-1)
        mm = mu.mean(0)
        vv = (var + mu ** 2).mean(0) - mm ** 2
    m3, s3 = h.predict(U)
    assert np.allclose(m3, mm.numpy() * nd.ystd + nd.ymean, atol=1e-6)
    assert np.allclose(s3, np.sqrt(vv.numpy()) * nd.ystd, atol=1e-6)
    assert np.allclose(g.predict(U)[0], m2)                          # the original is untouched


# ------------------------------------------------------------------------------------------------- the record
def test_record_and_fold(rec):
    """Two processes' shards fold into one record, one row per id; a second fold adds nothing."""
    nz = dict(step_size=0.3, tree_depth=dict(mean=3.0, max=4, hist={"3": 8}, at_max=0), leapfrog=dict(total=56),
              divergences=0, compile_s=0.5, n_eff_min=None)
    S.REC.write(dict(event="bench_fit", source="test", campaign="flaime_al", n=5, d=3, wall_s=1.0, cpu_s=1.0, nuts=nz))
    other = S.Recorder()
    other.path = rec / "timings.d" / "20260101T000000Z-elsewhere-1.jsonl"
    other.write(dict(event="nuts_fit", n=6, d=3, wall_s=2.0, cpu_s=2.0))
    other.write(dict(event="acq_opt", n=6, d=3, wall_s=0.1, cpu_s=0.1))
    shards = list((rec / "timings.d").glob("*.jsonl"))
    keep = [s.read_text() for s in shards]
    r = S.fold()
    assert r["added"] == 3 and r["shards"] == 2 and not list((rec / "timings.d").glob("*.jsonl"))
    rows = S.read_record()
    assert len({x["id"] for x in rows}) == 3 and [x["t_utc"] for x in rows] == sorted(x["t_utc"] for x in rows)
    for s, t in zip(shards, keep):                                   # the same shards again: nothing new
        s.write_text(t)
    assert S.fold()["added"] == 0 and len(S.read_record()) == 3
    md = S.summary()
    assert "## Timing fits" in md and "| test |" in md and "3 rows" in md


# ------------------------------------------------------------------------------------------------- the policies
def test_policies(monkeypatch):
    from twin.opt import net6
    from twin.opt import policies3 as P3
    from twin.opt import tinygp
    from twin.opt.tinygp import TinyGP
    assert P3.GPBO3.TINY is TinyGP                                   # gpbo itself is unchanged
    s = S.make("saasbo", "flaime_al", 2)
    assert isinstance(s, P3.GPBO3) and isinstance(s.node, S.SaasNode)
    # round 6f: the numpy posterior is TinySAAS's while the node is SAAS, TinyGP's once it has switched to the default GP
    monkeypatch.setattr(S, "TinySAAS", lambda node: ("saas", node.kind))
    monkeypatch.setattr(tinygp, "TinyGP", lambda node: ("gp", node.kind))
    assert s.TINY(s.node) == ("saas", "saas_nuts")
    s.node.kind = "gp"
    assert s.TINY(s.node) == ("gp", "gp")
    s.node.kind = "saas_nuts"
    assert s.name == "saasbo" and s.node.max_n == G.Node().max_n and s.node.ctx["campaign"] == "flaime_al"
    for key, saas in (("flaime_al", {"print", "section", "pip"}), ("onr_cu", {"ded", "pip", "screen"})):
        b = S.make("bofn3_saas", key, 1)
        ref = net6.make6("bofn3", key, 1)
        assert isinstance(b, net6.Net6) and (b.name, b.acq, b.denom) == ("bofn3_saas", "ei", "time")
        assert set(b.nodes) == set(ref.nodes)
        for k, nodes in b.nodes.items():
            assert len(nodes) == len(ref.nodes[k])
            for nd, nr in zip(nodes, ref.nodes[k]):
                assert isinstance(nd, S.SaasNode) == (k in saas), k
                assert nd.max_n == nr.max_n and getattr(nd, "chunk", None) == getattr(nr, "chunk", None)
    pols = B6.make_policies("saasbo", 0)
    assert {k: type(p).__name__ for k, p in pols.items()} == {"flaime_al": "SAASBO6", "onr_cu": "SAASBO6"}
    assert type(B6.make_policies("gpbo", 0)["onr_cu"]) is P3.GPBO3
    with pytest.raises(ValueError):
        S.make("saas_nonsense", "flaime_al", 0)


def test_grid_saas_experiments():
    E = B6.EXPERIMENTS
    for name, pols, days, seeds, arms in (("saas", {"gpbo", "saasbo"}, B6.DAYS6C, 16, B6.ARMS6C),  # 16 from round 6f
                                          ("saas_bofn", {"bofn3_saas"}, B6.DAYS6C, B6.FLOOR, B6.ARMS6C[1:]),
                                          ("decade_saas", {"gpbo", "saasbo"}, B6.DECADE, B6.FLOOR, B6.ARMS6C)):
        cs = E[name]
        assert len(cs) == len(arms) * len(pols) * seeds
        assert {c["policy"] for c in cs} == pols and {c["seed"] for c in cs} == set(range(seeds))
        assert {(c["lab"], c["plan"], c["stock"]) for c in cs} == set(arms)
        assert all(c["days"] == days and c["opts"]["r6c"] is True and c["opts"]["dec4"] is True for c in cs)
    # BOFN-SAAS is paired with the grid's bofn3, seed by seed, in the conventional lab (round 6f: notes 17.5)
    want = {(c["lab"], c["seed"]) for c in E["arms"] if c["policy"] == "bofn3" and c["seed"] < B6.FLOOR
            and c["lab"] == "conventional"}
    assert {(c["lab"], c["seed"]) for c in E["saas_bofn"]} == want
    assert B6.run_id(E["saas"][0]).startswith("r6c_") and "_gpbo_" in B6.run_id(E["saas"][0])
    assert len(B6.by_id()) == sum(len(v) for v in E.values())


# ------------------------------------------------------------------------------------------------- a short run
def test_saasbo_short_run(rec):
    """SAASBO on round 6c's engine (the conventional lab, its first 100 days, tiny chains): a chain at each result its
    GP gains, each a row naming the run, and the acquisitions recorded."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("TWIN6_DAYS", "100")
        cfg = B6._cfg("conventional", "external", "saasbo", "generous", 0, r6c=True)
        out, tw = B6.simulate(cfg)
    rows = [json.loads(l) for p in (rec / "timings.d").glob("*.jsonl") for l in p.read_text().splitlines()]
    fits = [r for r in rows if r["event"] == "nuts_fit"]
    acq = [r for r in rows if r["event"] == "acq_opt"]
    n_obs = len(out["campaigns"]["flaime_al"]["demonstrated"])
    assert out["gp"]["nuts"] == len(fits) and out["gp"]["fits"] == 0
    if n_obs >= 4:
        assert fits and acq
        ns = [r["n"] for r in fits if r["campaign"] == "flaime_al"]
        assert ns == sorted(set(ns))                                  # one chain per new result, in order
        assert all(r["run_id"] == B6.run_id(dict(cfg, days=100)) or r["run_id"] == B6.run_id(cfg) for r in fits)
        assert all(r["policy"] == "saasbo" and r["sim_day"] is not None for r in fits)
