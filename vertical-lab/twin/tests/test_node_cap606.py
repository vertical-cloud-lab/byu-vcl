"""PR 606, five years (the review of 2027-01-01, finding 3): a network node capped at ``max_n`` rows stops learning for
good once its data pass the cap (``gp.Node.fit`` subsamples to ``max_n`` and then returns early, the count being
unchanged: notes/twin_saas6.md section 2.3), and ``net3.NODE_MAX = 0`` (``pilot606.py node_cap=0``) lifts the cap
for ``net3``'s planners (``pkgfn3_ga``), so that their nodes keep every row. Nothing here runs a twin; simulated."""
import numpy as np
import pytest

pytest.importorskip("torch")
from twin.opt import net3  # noqa: E402
from twin.opt.gp import Node  # noqa: E402


def _xy(n, seed=0):
    r = np.random.default_rng(seed)
    X = r.random((n, 3))
    return X, np.sin(3 * X).sum(1) + 0.05 * r.standard_normal(n)


def test_a_capped_node_stops_learning():
    nd = Node("gp", refit_every=4, max_n=30, seed=0)
    X, y = _xy(80)
    nd.fit(X[:40], y[:40])
    m1, n1 = nd.model, nd.n
    nd.fit(X, y)                                  # 40 more rows: still max_n after subsampling, so nothing changes
    assert nd.model is m1 and nd.n == n1 == 30


def test_an_uncapped_node_keeps_learning():
    nd = Node("gp", refit_every=4, max_n=None, seed=0)
    X, y = _xy(80)
    nd.fit(X[:40], y[:40])
    m1 = nd.model
    nd.fit(X, y)
    assert nd.model is not m1 and nd.n == 80


@pytest.mark.parametrize("cap, want", [(300, 300), (0, None)])
def test_node_max_sets_every_node(monkeypatch, cap, want):
    monkeypatch.setattr(net3, "NODE_MAX", cap)
    p = net3.PKGFN3("flaime_al", seed=0)
    caps = {nd.max_n for nodes in p.nodes.values() for nd in nodes}
    assert caps == {want}
