"""PR 606: round 8's two ablation variants of ``gpbo7`` as planners, each differing from ``gpbo7`` in one thing.

Round 8 (``out/twin6/checks/acqopt591/round8/ablate/``) switched parts of ``gpbo7``'s acquisition off at three frozen
decision points: there ``gpbo7``'s full acquisition picked 5 feasible designs of 24, one GP of the score 18 and
qLogEI at the best observed utility 12. A pick's own true utility is not what expected improvement maximizes, so the
test of a planner is a campaign; these classes make the two variants campaign arms.

* ``gpbo7_score`` (``GPBO7Score``, round 8's variant (c)): one BoTorch ``SingleTaskGP`` (``bo7.Fit``, the same
  fitting, refits and conditioning) of the planner's own score in place of the quantity models. The acquisition is
  ``bo7.Acq`` with ``models={bo7.SCORE: model}``: qLogNEI on that output, no outcome constraints (the density bar and
  the crack rule are inside the score), the same noisy baseline (the designs tested), designs in flight, "made"
  classifier, cost line and search. Its rows (``score_rows``, round 8's ``ablate.score_rows`` for both campaigns): one
  per build (aluminum) or per measured deposit block (copper) at the settings it was made at, as the porosity model's
  rows; a tested part at its measured utility, an untested one at 0 if its density or crack reading already puts the
  score at 0 (below the density bar, or crack density 0.05 or more), and an untested one that met both (its test still
  to come) left out. The quantity models are not fitted (nothing reads them); the switch from the old start comes at
  the same point as ``gpbo7``'s (three designs tested and every quantity with a row).
* ``gpbo7_ei`` (``GPBO7EI``, variant (d)): BoTorch's ``qLogExpectedImprovement`` at the best observed utility
  (``best_f``, the largest of the planner's own measured utilities) in place of qLogNEI's noisy incumbent, through
  ``bo7.Acq(incumbent="best_f")``: the same quantity models, objective, constraints, sampler, designs in flight
  (``X_pending``), "made" classifier, cost line and search.
* ``gpbo7_cal`` (``GPBO7Cal``): ``gpbo7`` with the porosity model replaced by step 3's calibration fix (see
  ``CAL_FITS``); nothing else differs. Off unless that fix earns a place (``out/twin6/checks/pilot606/``).

Everything else is ``gpbo7``'s own code (``bo7._BO7``): the old start until three tests, the daily plan, three picks a
decision, refits at 10 % growth (round 8's ``REFIT_GROWTH_BY`` and ``WARM_GENS`` reach these classes as they reach
``gpbo7``). Built-ins: ``SingleTaskGP``, ``fit_gpytorch_mll``, ``condition_on_observations``,
``qLogNoisyExpectedImprovement``, ``qLogExpectedImprovement``, ``SobolQMCNormalSampler``. Everything is simulated.
"""
from __future__ import annotations

import math

import numpy as np

from twin.opt import bo7 as B7

POLICIES = ("gpbo7_score", "gpbo7_ei", "gpbo7_cal")


def score_rows(D, v, al: bool):
    """The score each part got, as rows of one model: ``(X, Y, counts)``. Aluminum: one row a build (the porosity
    model's rows, in ``bo7.data_al``'s order); copper: one row a measured deposit block (``bo7.data_cu``'s). A tested
    part at its measured utility (``D.obs``), an untested one at 0 if its density or crack reading is past the
    planner's bar (``policies.al_obs_utility`` / ``cu_obs_utility``: density 0.995 / 0.99, crack-free below 0.05), else
    (a test still to come) left out. ``D`` is ``bo7.data_al`` / ``data_cu`` of the same view ``v``."""
    lp = math.log(1.0 - (B7.AL_DENSE if al else B7.CU_DENSE))
    lc = math.log(B7.CRACK_FREE + B7.CRACK_OFF)
    Xq, Yp = D.q["log_por"]
    Yc = D.q["log_crack"][1]
    X, Y = [], []
    n = dict(tested=0, zero_untested=0, left_out=0)
    i = j = 0

    def row(k, tested):
        nonlocal j
        if tested:
            X.append(Xq[k])
            Y.append(float(D.obs[j]))
            j += 1
            n["tested"] += 1
        elif Yp[k] > lp + 1e-12 or Yc[k] >= lc - 1e-12:
            X.append(Xq[k])
            Y.append(0.0)
            n["zero_untested"] += 1
        else:
            n["left_out"] += 1

    if al:
        tested = {t["build"] for t in v["tests"] if t.get("build") is not None}
        for bid in v["builds"]:
            row(i, bid in tested)
            i += 1
    else:
        for Dp in v["deposits"].values():
            if Dp.get("lot") is None:
                continue
            t = Dp["mode"] == "blown_large" and isinstance(Dp.get("tensile"), dict) and \
                isinstance(Dp.get("immersion"), dict)
            for b in range(len(Dp["measured"])):
                row(i, t and b == 0)
                i += 1
    assert i == len(Xq) and j == len(D.obs), (i, len(Xq), j, len(D.obs))
    n["rows"] = len(Y)
    n["positive"] = int(np.sum(np.asarray(Y) > 0))
    d = len(Xq[0]) if len(Xq) else 0
    return np.asarray(X, float).reshape(-1, d), np.asarray(Y, float), n


class GPBO7Score(B7.GPBO7):
    """``gpbo7`` with one GP of the planner's score in place of the quantity models (round 8's variant (c))."""
    name = "gpbo7_score"

    def _setup_opt(self):
        first = getattr(self, "dom", None) is None
        super()._setup_opt()
        if first:
            g = (self.REFIT_GROWTH_BY or {}).get(B7.SCORE, self.REFIT_GROWTH)
            # the one model this planner fits; gpbo7's quantity fits are never fitted, so they are not kept
            self.fits = {B7.SCORE: B7.Fit(B7.SCORE, self.KIND, g, self.REFIT_MIN, seed=int(self.seed) * 31 + 7)}

    def data(self, v):
        D = super().data(v)
        D.score = score_rows(D, v, self.al)
        return D

    def update_models(self, D):
        names = B7.AL_OUT if self.al else B7.CU_OUT
        if any(not len(D.q[k][0]) for k in names):         # gpbo7's switch from the old start, kept
            return None
        X, Y, cnt = D.score
        if len(Y) < 2:
            return None
        f = self.fits[B7.SCORE]
        w = f.update(X, Y)
        what = {B7.SCORE: w}
        if w in ("fit", "cond", "rebuild"):
            self.counts[w] += 1
            self._charge_fit(w, len(X))
        self.counts["score_rows"] = int(cnt["rows"])
        mw = self.made_m.update(np.array(D.made[0]) if D.made[0] else np.zeros((0, self.dom.d)), np.array(D.made[1]))
        if mw == "fit":
            self.counts["made_fit"] += 1
        elif mw == "error":
            self.counts["made_fit_error"] = self.counts.get("made_fit_error", 0) + 1
        what["made"] = mw
        return what

    def acq_models(self, D) -> dict:
        return {B7.SCORE: self.fits[B7.SCORE].model}


class GPBO7EI(B7.GPBO7):
    """``gpbo7`` with qLogEI at the best observed utility in place of qLogNEI's noisy incumbent (round 8's variant
    (d))."""
    name = "gpbo7_ei"

    def acq_kw(self, D) -> dict:
        return dict(incumbent="best_f", best_f=float(max(D.obs)) if len(D.obs) else 0.0)


# step 3's calibration fix for ``gpbo7_cal``: quantity name -> a ``bo7.Fit`` subclass (set by ``use_cal``); empty: the
# arm is not built
CAL_FITS: dict = {}
CAL_NOTE = None


def use_cal(fits: dict, note: str):
    """Set the quantity models ``gpbo7_cal`` replaces (e.g. ``{"log_por": calib606.FitWarp}``)."""
    CAL_FITS.clear()
    CAL_FITS.update(fits)
    global CAL_NOTE
    CAL_NOTE = note


class GPBO7Cal(B7.GPBO7):
    """``gpbo7`` with step 3's calibration fix on the quantity models named in ``CAL_FITS``; nothing else differs."""
    name = "gpbo7_cal"

    def _setup_opt(self):
        first = getattr(self, "dom", None) is None
        super()._setup_opt()
        if first:
            if not CAL_FITS:
                raise RuntimeError("gpbo7_cal: no calibration fix set (arms606.use_cal)")
            for k, cls in CAL_FITS.items():
                f = self.fits[k]
                self.fits[k] = cls(f.name, f.kind, f.growth, f.n_min, seed=f.seed)
            self.cal_note = CAL_NOTE

    def _fully_bayesian(self) -> list:
        return [f for f in self.fits.values() if getattr(f, "kind", "gp") == "saas"]

    def _charge_fit(self, what, n):
        """A fit of a fully Bayesian model (step 3's porosity model) is a NUTS run, charged as saasbo7's are
        (``think6.nuts_s``); the MAP models as gpbo7's. ``update_models`` charges right after each model's ``update``,
        so the model just fitted is the one whose fit count moved."""
        fb = self._fully_bayesian()
        seen = getattr(self, "_fb_seen", None) or {}
        hit = any(f.n_fit != seen.get(f.name, 0) for f in fb)
        self._fb_seen = {f.name: f.n_fit for f in fb}
        if hit and what == "fit":
            led = getattr(self, "think", None)
            if led is not None:
                from twin.opt import think6
                think6.charge(led, "fit", think6.nuts_s(n, self.dom.d))
            return
        super()._charge_fit(what, n)

    def acq_draws(self) -> int:
        """With one fully Bayesian model in the list the acquisition is an ensemble over its draws (``Acq`` scores
        8 candidates at a time), charged as saasbo7's: 16 draws."""
        return 16 if self._fully_bayesian() else 1


def make(name, key, seed, crucible=None):
    if name == "gpbo7_score":
        return GPBO7Score(key, seed, crucible)
    if name == "gpbo7_ei":
        return GPBO7EI(key, seed, crucible)
    if name == "gpbo7_cal":
        return GPBO7Cal(key, seed, crucible)
    raise ValueError(name)


def install():
    """Let ``bench6.make_policies`` build these arms (the engine's files are left as they are, as ``bofn7.install``
    does)."""
    from twin import bench6
    if getattr(bench6, "_arms606_installed", False):
        return
    old = bench6.make_policies

    def make_policies(name, seed):
        names = bench6.pol_names(name)
        if not any(v in POLICIES for v in names.values()):
            return old(name, seed)
        return {k: (make(v, k, seed) if v in POLICIES else old(v, seed)[k]) for k, v in names.items()}

    bench6.make_policies = make_policies
    bench6._arms606_installed = True
