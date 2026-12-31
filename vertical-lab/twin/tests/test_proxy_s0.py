"""PR 606 stage 0, decision 10: the funnel's strength proxy is fitted to the lab's start data (``twin/opt/proxy_s0.py``)
and no planner's proxy is built from the truth's coefficients, with or without noise.

    cd vertical-lab && python -m pytest twin/tests/test_proxy_s0.py -q

**The check that would have caught it** (``follows_data``). A proxy built from the lab's data must follow the data:
plant strength readings of the start designs that follow a made-up law, and the planner's proxy must rank those
designs as the law does; plant the reversed law, and it must rank them in reverse. A proxy built from the truth's
coefficients ranks the designs the truth's way whatever the readings say, so it fails at least one of the two (two
rankings can't both agree with a law and with its reverse). That holds with or without noise on the coefficients:
the engine's funnel (``*_truthproxy``, the truth's exact numbers) and the version before decision 10
(``*_knowstruth``, the truth's numbers times lognormal factors, median rank correlation 0.96 with them) both fail, and
check 3 of ``test_no_truth.py`` (the coefficients within 1 %) catches only the first. The data reach the planner's
proxy the way they do in a campaign: ``propose`` hands the view to ``proxy_fit.update``; the arms without a fitted
proxy take nothing from the view for it.

The other checks: the start designs are the old start ``gpbo7`` made in the pilot (its traces), the fit has no proxy
before ``N_FIT`` designs are read, an element no start design holds gets no coefficient, the fitted proxy doesn't move
when the truth's tables do, and the arms are built as stated. No twin is run. Everything is simulated.
"""
import json
import lzma
import sys
import warnings
from pathlib import Path

import numpy as np
import pytest

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB))

from twin import policies as P1  # noqa: E402
from twin import spaces, usgs  # noqa: E402
from twin import truth_al  # noqa: E402
from twin.opt import arms_s0, proxy_s0  # noqa: E402

warnings.simplefilter("ignore")
KEYS = ("flaime_al", "onr_cu")
FITTED = ("tiered", "pkgfn3_ga")
FROM_TRUTH = ("tiered_knowstruth", "pkgfn3_ga_knowstruth", "tiered_truthproxy", "pkgfn3_ga_truthproxy")
RUNS = LAB / "out" / "twin6" / "checks" / "pilot606" / "results" / "runs"


def _inner(p):
    return getattr(p, "inner", p)


def _view(key, designs, ys, day=200.0):
    """The parts of a view the proxy reads: the designs, and one strength reading of each (aluminum: a tensile test of
    a build; copper: the tensile test of a large deposit)."""
    v = dict(now_h=24.0 * day, designs={i + 1: dict(d) for i, d in enumerate(designs)}, tests=[], deposits={})
    for i, y in enumerate(ys):
        if key == "flaime_al":
            v["tests"].append(dict(build=100 + i, design=i + 1, measured=dict(ys_MPa=float(y), el_pct=10.0)))
        else:
            v["deposits"][200 + i] = dict(id=200 + i, design=i + 1, mode="blown_large",
                                          tensile=dict(ys_MPa=float(y), el_pct=20.0))
    return v


def _strength_part(inner, key, comp):
    """The planner's proxy with the funnel's own penalties added back (aluminum's mineral burden, copper's 3 x Ni; beta
    0), so that what is compared is the strength it ranks by."""
    out = {"beta_900": 0.0}
    v = float(P1.Tiered.proxy(inner, comp, out))
    if key == "flaime_al":
        return v + 3000.0 * usgs.mineral_burden(comp)["cmdri_log"]
    return v + 3.0 * comp.get("Ni", 0.0)


def _rho(a, b):
    from scipy.stats import spearmanr
    return float(spearmanr(a, b).statistic)


def _law(key, seed):
    """A made-up strength law, linear in the scaled amounts, with random signs: nothing to do with the truth's."""
    sp = spaces.SPACES[key]
    rng = np.random.default_rng([606, 10, seed, len(key)])
    k = rng.normal(0.0, 80.0, len(sp.elements))
    hi = np.array([float(sp.bounds[e][1]) for e in sp.elements])
    return lambda c: float(np.dot(k, np.array([c.get(e, 0.0) for e in sp.elements]) / hi))


def follows_data(name, key, seed=0):
    """Spearman correlation of the planner's proxy with a planted law over the start designs, and with the reversed
    law, each after the planted readings reached the planner as they would in a campaign."""
    law = _law(key, seed)
    out = []
    for sign in (1.0, -1.0):
        p = arms_s0.make(name, key, seed)
        inner = _inner(p)
        designs = proxy_s0.start_designs(key, seed)
        ys = [200.0 + sign * law(spaces.SPACES[key].composition(d)) for d in designs]
        fp = getattr(inner, "proxy_fit", None)
        if fp is not None:                          # what TieredFit.propose and PKGFN3GAFit.propose do with a view
            fp.update(_view(key, designs, ys))
        comps = [spaces.SPACES[key].composition(d) for d in designs]
        out.append(_rho([_strength_part(inner, key, c) for c in comps], ys))
    return tuple(out)


# ------------------------------------------------------------------------------------------- the check that catches it
@pytest.mark.parametrize("key", KEYS)
@pytest.mark.parametrize("seed", (0, 3, 6))
def test_fitted_proxy_follows_the_data(key, seed):
    for name in FITTED:
        r = follows_data(name, key, seed)
        assert min(r) >= 0.8, (name, key, seed, r)


@pytest.mark.parametrize("key", KEYS)
@pytest.mark.parametrize("seed", (0, 3, 6))
def test_detects_proxies_built_from_the_truth(key, seed):
    """The check fails the truth's coefficients with noise (``*_knowstruth``) and without (``*_truthproxy``)."""
    for name in FROM_TRUTH:
        r = follows_data(name, key, seed)
        assert min(r) < 0.8, (name, key, seed, r)


@pytest.mark.parametrize("key", KEYS)
def test_fitted_proxy_ignores_the_truth_tables(key, monkeypatch):
    """The fitted proxy is the same number to the bit when the truth's strength tables change."""
    designs = proxy_s0.start_designs(key, 1)
    law = _law(key, 1)
    ys = [200.0 + law(spaces.SPACES[key].composition(d)) for d in designs]
    probes = [spaces.SPACES[key].composition(d) for d in spaces.SPACES[key].sample(40, seed=11)]

    def values():
        inner = _inner(arms_s0.make("tiered", key, 1))
        inner.proxy_fit.update(_view(key, designs, ys))
        return [P1.Tiered.proxy(inner, c, {"beta_900": 0.1}) for c in probes]
    before = values()
    monkeypatch.setattr(truth_al, "H_SS", {e: 3.0 * v + 7.0 for e, v in truth_al.H_SS.items()})
    monkeypatch.setattr(truth_al, "K_L12", {e: 0.1 * v for e, v in truth_al.K_L12.items()})
    from twin import truth_cu
    monkeypatch.setattr(truth_cu.CuTruth, "strength", lambda self, part: (_ for _ in ()).throw(RuntimeError("truth")))
    assert values() == before


# ------------------------------------------------------------------------------------------- the start data and the fit
@pytest.mark.parametrize("key", KEYS)
def test_start_designs_are_the_old_start(key):
    """``start_designs`` is the eight designs the pilot's ``gpbo7`` made first: its first eight designs of the alloy
    (its traces; the engine may start them in another order, as slots come free), in both labs and seeds 0-7."""
    for lab in ("conventional", "vertical"):
        for seed in range(8):
            p = RUNS / f"{lab}_gpbo7_s{seed}" / f"{lab}_gpbo7_s{seed}.trace_tested.json.xz"
            if not p.exists():
                pytest.skip(f"no pilot trace {p.name}")
            T = json.load(lzma.open(p))
            first = sorted(T["campaigns"][key]["designs"], key=lambda d: d["id"])[:8]
            fp = proxy_s0.Proxy(key, seed)
            got = sorted(fp.match(spaces.SPACES[key].composition(d["design"])) for d in first)
            assert got == list(range(8)), (lab, seed, got)


@pytest.mark.parametrize("key", KEYS)
def test_no_proxy_before_three_readings(key):
    designs = proxy_s0.start_designs(key, 2)
    inner = _inner(arms_s0.make("tiered", key, 2))
    fp = inner.proxy_fit
    c = spaces.SPACES[key].composition(designs[0])
    assert not fp.fitted and P1.Tiered.proxy(inner, c, {"beta_900": 0.0}) == 0.0
    assert not fp.update(dict(now_h=0.0, designs={}, tests=[], deposits={}))
    fp.update(_view(key, designs[:2], [150.0, 180.0]))
    assert not fp.fitted and P1.Tiered.proxy(inner, c, {"beta_900": 0.0}) == 0.0
    fp.update(_view(key, designs[:3], [150.0, 180.0, 210.0]))
    assert fp.fitted and fp.history[-1]["fitted"] and fp.history[-1]["designs"] == [0, 1, 2]


@pytest.mark.parametrize("key", KEYS)
def test_fit_basics(key):
    sp = spaces.SPACES[key]
    rows = [(sp.composition(d), 100.0 + 10 * i) for i, d in enumerate(sp.sample(5, seed=4))]
    assert proxy_s0.fit(key, rows[:2]) is None
    m = proxy_s0.fit(key, rows)
    assert m.n == 5 and m.alpha in proxy_s0.ALPHAS and np.all(np.isfinite(m.coef))
    e = sp.elements[0]
    rows0 = [({**c, e: 0.0}, y) for c, y in rows]                    # no design holds the first element
    assert proxy_s0.fit(key, rows0).per_wt()[e] == 0.0


def test_readings_of_other_designs_are_ignored():
    """Only the start designs' readings enter the fit: a reading of any other design is not read."""
    key = "flaime_al"
    fp = proxy_s0.Proxy(key, 0)
    other = spaces.SPACES[key].sample(3, seed=99)
    assert all(fp.match(spaces.SPACES[key].composition(d)) is None for d in other)
    assert not fp.update(_view(key, other, [300.0, 310.0, 320.0]))
    assert not fp.readings and not fp.fitted


# ------------------------------------------------------------------------------------------- the arms
def test_arms_are_built_as_stated():
    for key in KEYS:
        t = _inner(arms_s0.make("tiered", key, 4))
        assert type(t).__name__ == "TieredFit" and t.proxy_fit is not None and t.proxy_f is None
        assert len(t.proxy_fit.designs) == 8 and t.proxy_fit.seed == 4
        k = _inner(arms_s0.make("tiered_knowstruth", key, 4))
        assert k.proxy_f == P1.proxy_factors(4) and getattr(k, "proxy_fit", None) is None
        o = _inner(arms_s0.make("tiered_truthproxy", key, 4))
        assert o.proxy_f is None and getattr(o, "proxy_fit", None) is None
        p = arms_s0.make("pkgfn3_ga", key, 4)
        assert p.name == "pkgfn3_ga" and p.acq == "kg" and p.denom == "time" and p.proxy_fit is not None
        assert getattr(p, "proxy_f", None) is None
        assert [dict(d) for d in p.reference_seeds()] == [dict(d) for d in p.proxy_fit.designs]
        q = arms_s0.make("pkgfn3_ga_knowstruth", key, 4)
        assert q.name == "pkgfn3_ga_knowstruth" and q.proxy_f == P1.proxy_factors(4)
        r = arms_s0.make("pkgfn3_ga_truthproxy", key, 4)
        assert r.name == "pkgfn3_ga_truthproxy" and getattr(r, "proxy_f", None) is None


def test_fitted_arms_checkpoint_by_reference():
    import pickle
    from twin import ckpt6
    for name in FITTED:
        p = arms_s0.make(name, "flaime_al", 1)
        q = pickle.loads(ckpt6.dumps(p))
        assert type(_inner(q)) is type(_inner(p))
        assert _inner(q).proxy_fit.designs == _inner(p).proxy_fit.designs
