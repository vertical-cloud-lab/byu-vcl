"""Issue 605, item 2: copper's open CALPHAD node gets an error of its own, and each campaign's open node is measured as a
predictor of the hidden truth (``accuracy``).

**Copper.** The open node (``CuTruth.sim_open``) was the truth's own mc_ni emulator (``thermo.CuThermo``). Its beta at
900 degC and kappa at 700 degC were the very numbers the hidden truth builds the properties from (audit 594, CUOPEN);
only the liquidus and solidus differed, by the handbook corrections the truth adds. With ``install()``:

* ``beta_900``: the open node reads the truth's beta amount 70 K higher, at 970 degC (linear between the emulator's
  900 and 1000 degC amounts). Source: digital-alloy-lab PR 117, ``near-term-submissions/onr-yip/pycalphad-cu/
  README.md``. It finds mc_ni puts the NAB beta eutectoid (beta gone on cooling) near 730 degC, where the literature
  has about 800 degC (Hasan, Jahanafrooz, Lorimer and Ridley, Metall. Trans. A 13 (1982) 1337). A database whose beta
  transformation sits 70 K low reads at 900 degC what the alloy has at 970 degC. The README asks for the value to be
  checked before it is cited, so this is the size of the error as that work found it, not a settled number.
* ``kappa_700``: the truth's kappa amount times exp(0.3 g), where g is a smooth random field of the composition fixed by
  the seed, with unit variance (``truth_al.RandomField``). The same README calls mc_ni's kappa compositions
  approximate. That supports an error but not its size: the 30 % RMS is assumed.
* The liquidus, solidus and freezing range stay as they were. The open view already differs from the truth there
  (NAB liquidus 51 degC high, 90-10 Cu-Ni 18 degC low).

**Aluminum.** The open node already carries the open databases' own errors (``thermo.py``: MatCalc mc_al's Zr and Sc
partition coefficients on the wrong side of 1, Ni's k twenty times too large, no primary Al3Zr below 1 wt% Zr, no Er),
so it is left as it is. The aluminum proxy (``policies.Tiered.proxy``) holds the truth's own solid-solution
coefficients, but no planner of this PR uses a proxy or a prescreen: ``bofn7``, ``gpbo7`` and random search start from
the same space.

``install()`` patches the class, so every planner in a run sees the same open node. It draws nothing from the engine's
random streams. Only a planner that reads simulations can see the change. ``gpbo7`` and random search read none, and
the liquidus the atomizer is set by doesn't change, so their rows stay the same
(``out/twin6/checks/bofn605/calphad605.py --invariance`` compares a random-search run's rows with and without the
patch). Everything is simulated.
"""
from __future__ import annotations

import math

import numpy as np

SHIFT_K = 70.0                  # mc_ni's NAB beta-out ~730 degC against ~800 degC (Hasan et al. 1982; DAL PR 117)
KAPPA_RMS = 0.30                # assumed size of the kappa error (DAL PR 117: mc_ni's kappa "approximate")
VERSION = "calphad7-1"


def open_cu(truth, comp: dict) -> dict:
    """The copper open node with its own error (the module docstring), for a ``CuTruth``."""
    from twin.truth_al import RandomField
    from twin.truth_cu import ELEMENTS, _vec
    r = truth.open.run(comp)
    b9, b10 = r["beta_900"], r["beta_1000"]
    beta = float(np.clip(b9 + SHIFT_K / 100.0 * (b10 - b9), 0.0, 1.0))
    f = truth.__dict__.get("_k7_field")
    if f is None:
        f = truth._k7_field = RandomField(int(truth.seed) * 104729 + 605, len(ELEMENTS))
    kappa = float(np.clip(r["kappa_700"] * math.exp(KAPPA_RMS * f(_vec(comp))), 0.0, 1.0))
    return dict(liquidus_C=r["liquidus_C"], solidus_C=r["solidus_C"], freezing_range_K=r["freezing_range_K"],
                beta_900=beta, kappa_700=kappa)


# Stage 0 (PR 606, 2026-12-31): the same node without the truth object, for a planner that runs it itself (the expert's
# screen, twin/opt/arms_s0.py). ``open_cu`` reaches the emulator and the seed through the truth; this holds both in the
# module, so the planner holds neither. The numbers are ``open_cu``'s (twin/tests/test_arms_s0.py)
_FREE = {}


def open_cu_free(seed: int, comp: dict) -> dict:
    """``open_cu``'s numbers from the seed and the composition alone."""
    from twin import thermo
    from twin.truth_al import RandomField
    from twin.truth_cu import ELEMENTS, _vec
    if "open" not in _FREE:
        _FREE["open"] = thermo.CuThermo("open")
    f = _FREE.get(("field", int(seed)))
    if f is None:
        f = _FREE[("field", int(seed))] = RandomField(int(seed) * 104729 + 605, len(ELEMENTS))
    r = _FREE["open"].run(comp)
    b9, b10 = r["beta_900"], r["beta_1000"]
    beta = float(np.clip(b9 + SHIFT_K / 100.0 * (b10 - b9), 0.0, 1.0))
    kappa = float(np.clip(r["kappa_700"] * math.exp(KAPPA_RMS * f(_vec(comp))), 0.0, 1.0))
    return dict(liquidus_C=r["liquidus_C"], solidus_C=r["solidus_C"], freezing_range_K=r["freezing_range_K"],
                beta_900=beta, kappa_700=kappa)


# Stage 0: the screen switch (twin/opt/arms_s0.py ``set_screen``) sets this to its case when it is not the pilot's node,
# so that ``installed()``, which the pilot's job script records among its switches, names it
SCREEN = None


def install():
    """Make every ``CuTruth`` answer ``sim_open`` with ``open_cu``. Idempotent; ``uninstall`` restores the old node."""
    from twin import truth_cu
    if getattr(truth_cu.CuTruth, "_calphad7", None):
        return
    truth_cu.CuTruth._sim_open_old = truth_cu.CuTruth.sim_open

    def sim_open(self, comp):
        return open_cu(self, comp)

    sim_open.__doc__ = "Copper's open node with its own error (twin/opt/calphad7.py, issue 605)."
    truth_cu.CuTruth.sim_open = sim_open
    truth_cu.CuTruth._calphad7 = VERSION


def uninstall():
    from twin import truth_cu
    if getattr(truth_cu.CuTruth, "_calphad7", None):
        truth_cu.CuTruth.sim_open = truth_cu.CuTruth._sim_open_old
        truth_cu.CuTruth._calphad7 = None


def installed() -> str | None:
    from twin import truth_cu
    v = getattr(truth_cu.CuTruth, "_calphad7", None)
    return f"{v}, screen {SCREEN}" if (v and SCREEN) else v          # stage 0: the screen, when not the pilot's


# ================================================================================================== how good it is
def _stats(o, t):
    from scipy.stats import spearmanr
    o, t = np.asarray(o, float), np.asarray(t, float)
    e = o - t
    ss = float(np.sum((t - t.mean()) ** 2))
    return dict(n=int(len(t)), rmse=float(np.sqrt(np.mean(e ** 2))), bias=float(np.mean(e)),
                mae=float(np.mean(np.abs(e))), r2=float(1.0 - np.sum(e ** 2) / ss) if ss > 0 else None,
                spearman=float(spearmanr(o, t).statistic) if np.ptp(t) > 0 and np.ptp(o) > 0 else None,
                truth_sd=float(t.std()))


def accuracy(n: int = 2000, seed: int = 0, truth_seed: int = 0) -> dict:
    """The open node against the hidden truth's own thermodynamics at ``n`` designs drawn uniformly from each
    campaign's space (``acqopt.Domain.sample_uniform``): per feature the RMSE, bias, R^2 and Spearman rank correlation.
    Run after ``install()`` to measure the copper node the planners see."""
    from twin import spaces
    from twin.opt import acqopt as AO
    from twin.truth_al import AlTruth
    from twin.truth_cu import CuTruth
    out = {}
    rng = np.random.default_rng(seed)
    dom = AO.Domain(spaces.AL)
    T = AlTruth(truth_seed)
    rows = {k: ([], []) for k in ("kou_K", "liquidus_C", "freezing_range_K")}
    for z in dom.sample_uniform(n, rng):
        comp = spaces.AL.composition(dom.to_design(z))
        o, t = T.sim_open(comp), T.thermo(comp)
        rows["kou_K"][0].append(o["kou_K"])
        rows["kou_K"][1].append(t["kou_index_K"])
        rows["liquidus_C"][0].append(o["liquidus_C"])
        rows["liquidus_C"][1].append(t["T_liquidus_C"])
        rows["freezing_range_K"][0].append(o["freezing_range_K"])
        rows["freezing_range_K"][1].append(t["freezing_range_K"])
    out["flaime_al"] = {k: _stats(*v) for k, v in rows.items()}
    dom = AO.Domain(spaces.CU)
    T = CuTruth(truth_seed)
    rows = {k: ([], []) for k in ("beta_900", "kappa_700", "liquidus_C", "freezing_range_K")}
    for z in dom.sample_uniform(n, rng):
        comp = spaces.CU.composition(dom.to_design(z))
        o, t = T.sim_open(comp), T.thermo(comp)
        for k in rows:
            rows[k][0].append(o[k])
            rows[k][1].append(t[k])
    out["onr_cu"] = {k: _stats(*v) for k, v in rows.items()}
    out["copper_node"] = installed() or "the old node (the truth's own beta and kappa)"
    return out
