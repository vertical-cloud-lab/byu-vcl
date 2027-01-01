"""PR 606 stage 0, decision 10 (Sterling, 2026-12-31): the funnel's strength proxy fitted to the start data.

    from twin.opt import proxy_s0
    fp = proxy_s0.Proxy(key, seed)        # a planner's own: the start designs, then the fit
    fp.update(view)                       # refit when a start design's strength reading comes back
    fp.value(composition, node_output)    # the proxy, or None before the start data can support a fit

**Why.** The funnel (``tiered``) and the twin's pKGFN (``pkgfn3_ga``) rank screened designs by a strength proxy. Until
stage 0 it was the truth's own formula (``policies.Tiered.proxy``: aluminum's ``truth_al.H_SS`` with the truth's
``w ** 0.75`` and its ``sqrt`` precipitation terms; copper's 14, 2.6 and 6 MPa per wt% of Al, Ni and Mn), and stage 0
first replaced it with the same coefficients times lognormal factors (``policies.mis_proxy``), which still ranks
random designs as the truth does (median Spearman 0.96). Neither is information a real funnel has. The present stage-0
version stays only as a labeled upper bound, ``tiered_knowstruth`` and ``pkgfn3_ga_knowstruth`` ("knows the truth on
average"; ``twin/opt/arms_s0.py``).

**The start data.** The twin gives no planner any measured data at day 0: every arm pays for its own experiments.
What the model-based arms share is their start: ``gpbo7``'s old start (``policies3.GPBO3``: the three reference
alloys of ``policies2.REF_ALLOYS`` at the default settings, then five Sobol designs, ``space.sample(5, seed=2000 +
seed, kind="sobol")``), which ``gpbo7``, its ablations, ``saasbo7``, ``bofn7`` and ``bofn7_noreuse`` all make first,
the same eight designs for a seed. ``start_designs`` is that list. Stage 0's ``tiered`` and ``pkgfn3_ga`` now make
the same eight first (paid like any experiment), and their proxy is fitted to the lab's own strength readings of these
eight designs and of nothing else: aluminum, the yield strength of every tensile test of their builds; copper, of every
tensile test of their large deposits. It is refitted when a new reading of one of them comes back. Until
``N_FIT`` of them have a reading (``bo7._BO7.N_MIN_TESTS``, the point where the model-based arms first rank designs),
there is no proxy (``value`` is None): the funnel then makes the designs its screen passes in a random order, as the
model-based arms make space-filling designs while their start is pending (``arms_s0.TieredFit``), and ``pkgfn3_ga``'s
prior and prescreen rank by the screen alone.

**The model** (``fit``), chosen before any fit was looked at and not tuned afterward: yield strength linear in each
alloying element's amount, ``ys = b0 + sum_e k_e * w_e`` (MPa per wt%), the additive form in which strengthening by
alloying additions is commonly tabulated per wt% for dilute aluminum and copper alloys (e.g. Hatch, ed., *Aluminum:
Properties and Physical Metallurgy*, ASM, 1984), with an L2 penalty (ridge regression, scikit-learn's ``RidgeCV``).
Not the twin's own form (``w ** 0.75`` and ``sqrt`` terms) and no coefficient of it: every ``k_e`` comes from the start
data.
Each element's amount is scaled by its upper limit in the search space (the planners' own unit scaling), so one penalty
treats every element alike; the penalty is chosen from a fixed grid (``ALPHAS``, 10^-3 to 10^3) by leave-one-design-out
error on the start data themselves (``RidgeCV``'s efficient leave-one-out). One row a design: the mean of its
readings. An element no start design contains gets no coefficient (0): the start data say nothing about it.

The proxy is the fitted strength less the funnel's own penalties, unchanged from the old proxy and not part of the
truth's strength formula: aluminum's mineral burden (``3000 x cmdri_log``, USGS data every planner has), copper's
``3 x Ni`` and ``200 x beta_900`` (the open node's beta at 900 degC).

The truth is never read here. Everything is simulated.
"""
from __future__ import annotations

import json

import numpy as np

VERSION = "proxy_s0-1"
N_FIT = 3                                   # start designs with a strength reading before the proxy ranks
ALPHAS = tuple(float(a) for a in np.logspace(-3, 3, 13))
TOL = 2e-3                                  # wt%: a composition is a start design's (the lab's 0.001 wt% grid)


def start_designs(key: str, seed: int) -> list:
    """The old start's eight initial designs (``policies3.GPBO3.propose``'s ``init``): the reference alloys at the
    default settings, repaired as ``policies2.Base2.reference_seeds`` repairs them, then the Sobol designs."""
    from twin import policies as P1
    from twin import spaces
    from twin.opt import policies2 as P2
    sp = spaces.SPACES[key]
    proc0 = P1.AL_PROC if key == "flaime_al" else P1.CU_PROC
    out = []
    for r in P2.REF_ALLOYS[key]:
        d = {e: r.get(e, 0.0) for e in sp.elements}
        d.update(proc0)
        out.append(sp.repair(d))
    out += sp.sample(P2.GPBO.N_INIT - len(P2.REF_ALLOYS[key]), seed=2000 + int(seed), kind="sobol")
    return out


def penalty(al: bool, comp, out) -> float:
    """The funnel's own penalties (the old proxy's, unchanged): what the fitted strength is reduced by."""
    if al:
        from twin import usgs
        return 3000.0 * usgs.mineral_burden(comp)["cmdri_log"]
    return 3.0 * comp.get("Ni", 0.0) + 200.0 * (out or {}).get("beta_900", 0.0)


class Fitted:
    """A fitted strength model: ``ys = b0 + sum_e k_e * w_e``, numbers only."""

    def __init__(self, key, elements, hi, coef, intercept, alpha, n, loo_rmse, ys_mean):
        self.key, self.al = key, key == "flaime_al"
        self.elements = list(elements)
        self.hi = np.asarray(hi, float)
        self.coef = np.asarray(coef, float)               # per unit of the scaled amount (w / hi)
        self.intercept, self.alpha, self.n = float(intercept), float(alpha), int(n)
        self.loo_rmse, self.ys_mean = float(loo_rmse), float(ys_mean)

    def strength(self, comp) -> float:
        w = np.array([float(comp.get(e, 0.0)) for e in self.elements])
        return float(self.intercept + np.dot(self.coef, w / self.hi))

    def value(self, comp, out) -> float:
        return self.strength(comp) - penalty(self.al, comp, out)

    def per_wt(self) -> dict:
        """Each element's coefficient in MPa per wt%."""
        return {e: float(k / h) for e, k, h in zip(self.elements, self.coef, self.hi)}

    def summary(self) -> dict:
        return dict(n=self.n, alpha=self.alpha, b0=round(self.intercept, 3), loo_rmse=round(self.loo_rmse, 3),
                    ys_mean=round(self.ys_mean, 3),
                    k_MPa_per_wt={e: round(k, 4) for e, k in self.per_wt().items() if abs(k) > 1e-12})


def fit(key: str, rows) -> Fitted | None:
    """Ridge regression of the measured yield strength on the composition. ``rows``: [(composition, ys MPa)], one a
    design. None with fewer than ``N_FIT`` rows."""
    if len(rows) < N_FIT:
        return None
    from sklearn.linear_model import RidgeCV
    from twin import spaces
    sp = spaces.SPACES[key]
    els = list(sp.elements)
    hi = np.array([float(sp.bounds[e][1]) for e in els])
    X = np.array([[float(c.get(e, 0.0)) for e in els] for c, _ in rows]) / hi
    y = np.array([float(v) for _, v in rows])
    m = RidgeCV(alphas=ALPHAS, fit_intercept=True, store_cv_results=True).fit(X, y)
    j = int(np.argmin(np.abs(np.asarray(ALPHAS) - m.alpha_)))
    loo = float(np.sqrt(np.mean(np.asarray(m.cv_results_)[:, j])))
    return Fitted(key, els, hi, m.coef_, m.intercept_, m.alpha_, len(rows), loo, float(y.mean()))


class Proxy:
    """A planner's proxy: its start designs, the strength readings of them it has seen, the current fit and its
    history. Holds numbers and compositions only."""

    def __init__(self, key: str, seed: int):
        from twin import spaces
        self.key, self.seed, self.al = str(key), int(seed), key == "flaime_al"
        self.designs = start_designs(key, seed)
        self.elements = list(spaces.SPACES[key].elements)
        self._S = np.array([[float(d.get(e, 0.0)) for e in self.elements] for d in self.designs])
        self.model = None
        self.readings = {}                  # start design index -> [ys, ...]
        self._comp = {}                     # start design index -> the lab's composition
        self._n_tests = 0                   # aluminum: tests already read (the view's list only grows)
        self._deps = set()                  # copper: large deposits already read
        self.history = []                   # each refit: day, designs, fit summary

    @property
    def fitted(self) -> bool:
        return self.model is not None

    def match(self, comp) -> int | None:
        """The start design a composition is (within ``TOL`` in every element), or None."""
        w = np.array([float(comp.get(e, 0.0)) for e in self.elements])
        d = np.abs(self._S - w).max(axis=1)
        i = int(np.argmin(d))
        return i if d[i] <= TOL else None

    def _read(self, v) -> bool:
        new = False
        if self.al:
            tests = v["tests"]
            for t in tests[self._n_tests:]:
                comp = v["designs"][t["design"]]
                i = self.match(comp)
                if i is not None:
                    self.readings.setdefault(i, []).append(float(t["measured"]["ys_MPa"]))
                    self._comp[i] = dict(comp)
                    new = True
            self._n_tests = len(tests)
        else:
            for did, D in v["deposits"].items():
                if did in self._deps or D.get("mode") != "blown_large" or not isinstance(D.get("tensile"), dict):
                    continue
                self._deps.add(did)
                comp = v["designs"][D["design"]]
                i = self.match(comp)
                if i is not None:
                    self.readings.setdefault(i, []).append(float(D["tensile"]["ys_MPa"]))
                    self._comp[i] = dict(comp)
                    new = True
        return new

    def update(self, v) -> bool:
        """Read any new strength reading of a start design and refit. True if the fit changed."""
        if not self._read(v):
            return False
        rows = [(self._comp[i], float(np.mean(ys))) for i, ys in sorted(self.readings.items())]
        self.model = fit(self.key, rows)
        rec = dict(day=round(float(v["now_h"]) / 24.0, 3), designs=sorted(int(i) for i in self.readings),
                   readings=sum(len(x) for x in self.readings.values()), fitted=self.model is not None)
        if self.model is not None:
            rec.update(self.model.summary())
        self.history.append(rec)
        print(f"proxy_s0 {self.key} s{self.seed}: day {rec['day']}: {len(rows)} start designs read, "
              + (f"fitted (alpha {rec['alpha']:g}, leave-one-out rmse {rec['loo_rmse']:.1f} MPa) "
                 + json.dumps(dict(b0=rec["b0"], k=rec["k_MPa_per_wt"], designs=rec["designs"]),
                              separators=(",", ":")) if rec["fitted"]
                 else f"no fit yet (needs {N_FIT})"), flush=True)
        return True

    def value(self, comp, out) -> float | None:
        return None if self.model is None else self.model.value(comp, out)

    def state(self) -> dict:
        return dict(version=VERSION, n_fit=N_FIT, fitted=self.fitted, history=self.history)
