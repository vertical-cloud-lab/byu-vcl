"""PR 606, stage 0: the full benchmark's new arms on round 8's engine, and the CALPHAD screen switch (plan606.md,
sections 2, 4, 5 and 9).

    from twin.opt import arms_s0
    arms_s0.install(screen="pilot")    # after bofn7, arms606 and calphad7 install, as pilot606.py does

**The arms** (``POLICIES``; ``bench6.make_policies`` builds them once ``install`` has run, ahead of every older name):

* ``tiered``: the CALPHAD funnel as round 3 runs it on the asynchronous engine (``policies3.Tiered3``: 256 designs
  screened at once on the open node, the passing ones made best first, then the next 24 down the ranking), ranking by a
  strength proxy **fitted to the lab's start data** (decision 10, Sterling, 2026-12-31; ``twin/opt/proxy_s0.py``,
  ``TieredFit``). It first makes the old start's eight designs, the start every model-based arm makes (the reference
  alloys and five Sobol designs), with its 256 calculations as before; its proxy is a ridge regression of the lab's
  own strength readings of those eight on composition, linear per wt%, refitted as readings come back. Until three of
  them have a reading there is no proxy, and the funnel makes the designs its screen passes in a random order (a
  stream of its own); at the first fit it ranks every passing design not yet made. The start data rarely support a
  fit: in the pilot's ``gpbo7`` runs at most 3 of the 8 aluminum start designs were ever read, in 4 of 16 lab-seeds
  (``stage0/proxy/proxy_s0.md``). The plain funnel's proxy held the hidden truth's own coefficients (aluminum:
  ``truth_al.H_SS``; copper: 14 MPa per wt% Al, 2.6 Ni, 6 Mn); stage 0's first fix multiplied them by lognormal
  factors (``policies.mis_proxy`` with ``proxy_factors(seed)``, sigma 0.4), which still ranked designs as the truth's
  coefficients do (median Spearman 0.96; review 2, stage0/review/proxy_corr_s0.txt). That version is kept only as the
  labeled upper bound ``tiered_knowstruth`` ("knows the truth on average"). The screened designs are the old funnel's,
  draw for draw; only the order they are made in moves. The old funnel stays reachable as ``tiered_truthproxy`` (the
  engine's own ``Tiered3``, unchanged), for reproducing old rows; without ``install`` the engine's name ``tiered`` is
  still the old one. Stage 0's funnel also gates its screen by the planners' search limits (``inside``, plan606.md
  section 5): the old funnel's screen passed a few aluminum designs below 85 wt% Al, outside ``acqopt.Domain``
  (``out/twin6/checks/pilot606/stage0/arms/domain_s0.md``).
* ``expert``: round 6g's researcher-led planner (``expert6.Expert``: known systems first, one factor at a time, the
  screen, batches at the weekly meeting, ``decide_h`` working hours a composition), unchanged but for its CALPHAD
  calculator. Round 6g bound it to the truth object's own method (``c.truth.sim_open``), so the planner held the whole
  hidden truth. Here it holds an ``OpenNode`` (the campaign key and seed, nothing else) that computes the same numbers
  through ``open_node`` (``tests/test_arms_s0.py`` checks them equal to ``sim_open``'s). Round 8's engine is round 6c's
  twin, which never binds the planner (only round 6g's ``Twin6g`` does, under ``r6g``), so ``install`` gives
  ``Twin6c`` round 6g's two lines for this planner alone: the human decision mode and the binding to the lab's meeting
  window. Round 6g's network switches (``keepsim``, ``atomstd``) stay off unless ``r6g`` is given. Its one-factor
  moves are also gated by the search limits (``inside``); its first meeting's known systems (the reference alloys,
  the lab's own start) are made as round 6g made them, and one of aluminum's (Al-1Zr) has one alloying element, below
  the limits' two.
* ``bofn7_noreuse``: ``bofn7`` with powder reuse off (``REUSE = False``); nothing else differs.
* ``pkgfn3_ga``: ``net_ga``'s ``pkgfn3_ga`` (round 6's pKGFN with issue 591's searches; not the authors' method), with
  the same proxy fix (``PKGFN3GAFit``): its prior before the network can run and its pool's prescreen rank by
  ``Tiered.proxy``, which read the truth's coefficients and now is the proxy fitted to the start data (0 for every
  design until three start designs are read: the screen and the prior's random factor alone). Its seeds are the old
  start's eight designs (round 6's networks made the three reference alloys alone), so that its proxy learns from the
  same start as the funnel's. ``pkgfn3_ga_knowstruth`` is the version before decision 10 (the upper bound) and
  ``pkgfn3_ga_truthproxy`` the old one.
* ``pkgfn_authors``: the authors' ``partial_kgfn`` (Buathong et al., ICML 2024, commit 501924b, vendored in
  ``twin/opt/vendor_pkgfn``) through ``propose(view, n_free)`` (``twin/opt/pkgfn_authors_s0.py``). **Not ready for a
  campaign**: building it raises unless ``PKGFN_AUTHORS_TRY=1`` (``make``'s note).

**The view, sealed** (every arm, old and new). ``Campaign.view`` gave every planner the campaign's own bound methods
(``estimate`` and ``load``), and round 5's view its lazy design maps (``v["designs"]``, ``v["design_inputs"]``:
round 6's ``_Lazy``, which kept the campaign to rebuild a dropped stream design), and through either the campaign,
which holds the hidden truth (``campaign.truth``, the lots' and parts' true records, the true scores). No planner used
these paths, but any could. ``install`` makes the methods ``LabCall``s and the maps hold a token: the same prices,
loads and designs, through a registry keyed by the token, so a planner holds a string, not the campaign
(``tests/test_no_truth.py`` fails without it). ``install`` also supplies an import ``twin/round6c.py`` is missing
(``_engine_fixes``).

**The screen** (``install(screen=...)``, plan606.md section 4): the open CALPHAD node's gate quantities, the ones the
funnel's and the researchers' screen read (``policies.Tiered.passes``: aluminum, Kou's index and the liquidus;
copper, the liquidus, the freezing range and beta at 900 degC) and copper's 1,250 degC liquidus cap in every planner's
search (``acqopt.cu_liquidus_open``):

* ``pilot``: the node as the pilot ran it (aluminum's open node; copper's with calphad7's errors). Nothing is patched.
* ``right``: the truth's own values. Aluminum: the truth's liquidus and freezing range, and as Kou's index the truth's
  own crack susceptibility before the plate's preheat, its Kou index times its grain-refinement factor
  ``1 - 0.85 kappa psi`` (``truth_al.AlTruth.build``), since that is what decides cracking and what the gate stands
  for. Copper: the truth's liquidus (the handbook-corrected one), freezing range and beta, in the node and in the cap.
* ``half``: made, since the pilot's node is not the half-right case (it passes 80 % of aluminum's truly top-decile
  designs and 95 % of copper's, the truth's own values 100 % and 99 %: ``stage0/arms/screen_s0.md``). The truth's own
  crack-gate quantities times one factor per alloy (``HALF``: aluminum's effective Kou index x 4.77; copper's freezing
  range and beta x 2.00), a node that overstates cracking by a constant factor and so fails the truly best designs
  nearest the gate first; the factor is the one that passes half of the top decile on average over seeds 0-7
  (``stage0/arms/half_s0.md``: per seed 20-70 % for aluminum, 33-71 % for copper). The liquidus stays the pilot's.
  Aluminum's factor is large because its best designs sit far below the gate (their median effective index is 38 K,
  the gate 192 K).
* ``wrong`` (decision 10, Sterling, 2026-12-31; the default wrong case): a database worse than the open one. Each
  crack-gate quantity is the truth's own plus ``WRONG[key]`` times the pilot's node's error in it (aluminum: Kou's
  index against the truth's effective one, x 2.71; copper: the freezing range and beta, x 15, clipped to their ranges),
  so the node keeps the open database's errors, their sign and their pattern over the compositions, made that many
  times larger. The factor is the one, on a grid of 0.01, whose mean share over seeds 0-7 of the truly top-decile
  designs passed is closest to one half (``stage0/arms/wrong_s0.md``: per seed 30-70 % for aluminum, 36-62 % for
  copper), chosen from samples of designs without running any planner. Unlike ``half``, it is wrong both ways: of
  what it passes, 17 % (aluminum) and 30 % (copper) fail the truth's own crack gate (``half``: none), and it passes
  41 % and 57 % of the sample (``half``: 23 % and 29 %). Copper's factor is large because its open node is close to
  right (it passes 95 % of the top decile). The liquidus stays the pilot's.
* ``wrong_extreme``: stage 0's ``wrong`` before decision 10, kept as the extreme case. The truth's own crack-gate
  quantities reflected about the gate (aluminum: Kou's index ``k`` -> ``2 x 250 / 1.3 - k``, with ``k`` the
  effective index above; copper: the freezing range ``f`` -> ``220 - f`` and beta ``b`` -> ``0.6 - b``, clipped to
  [0, 1]). A composition the truth calls crack-resistant reads as failing the gate and one it calls crack-prone as
  passing, so every truly sound alloy, the truly best region included, fails the screen: it passes none of the
  designs with a positive true utility, in either alloy. The liquidus stays the pilot's (reflecting it about 1,250
  degC would leave copper almost no space, and it sets the atomizer's melt), so copper's cap is the pilot's and
  ``gpbo7`` and random search see no change under either wrong screen.

Every planner sees the same node: the switch patches ``AlTruth.sim_open``, ``CuTruth.sim_open`` (the engine's
calculations, and the atomizer's melt setting, ``Campaign.believed_liquidus``), the expert's ``open_node`` and, for
``right``, ``acqopt.cu_liquidus_open``. ``right``, ``half`` and both wrong screens read the truth by design: they are
the experimenter's counterfactual screens, not planners' information, so the no-truth test (``tests/test_no_truth.py``)
runs ``pilot``.
``calphad7.installed()`` records the screen in the run's files. Everything is simulated.
"""
from __future__ import annotations

import itertools
import math
import os
import weakref

import numpy as np

POLICIES = ("tiered", "tiered_knowstruth", "tiered_truthproxy", "expert", "bofn7_noreuse", "pkgfn3_ga",
            "pkgfn3_ga_knowstruth", "pkgfn3_ga_truthproxy", "pkgfn_authors")
SCREENS = ("right", "pilot", "half", "wrong", "wrong_extreme")
# ``half``: the truth's crack-gate quantities times this factor (aluminum's effective Kou index; copper's freezing range
# and beta), calibrated so that the node passes about half of each seed's truly top-decile designs on seeds 0-7
# (out/twin6/checks/pilot606/stage0/arms/half_s0.py and half_s0.md)
HALF = {"flaime_al": 4.77, "onr_cu": 2.00}
# ``wrong`` (decision 10, second half; Sterling, 2026-12-31): the open node's own error in each crack-gate quantity
# times this factor, added to the truth's value (a database this many times as wrong as the open one), calibrated so
# that the node passes about half of each seed's truly top-decile designs on seeds 0-7, without running any planner
# (out/twin6/checks/pilot606/stage0/arms/wrong_s0.py and wrong_s0.md). The old ``wrong`` is ``wrong_extreme``
WRONG = {"flaime_al": 2.71, "onr_cu": 15.0}
VERSION = "arms_s0-2"            # 2: decision 10 (the fitted proxy; ``wrong`` milder, the old one ``wrong_extreme``)
STATE = dict(screen="pilot")

AL_KOU_GATE = 250.0 / 1.3        # policies.Tiered.passes: 1.3 x Kou's index < 250
CU_FR_GATE, CU_BETA_GATE = 110.0, 0.3
TWIN_KAPPA = 1.0                 # the twin's nucleant effect (bench6.simulate: C.Spec(..., kappa=1.0))
DOMAIN_GATE = True               # tiered and expert make only compositions inside the search limits (``inside``)


# ================================================================================================== the open node
_AL = {}


def _al_thermo(kind: str):
    if kind not in _AL:
        from twin import thermo
        _AL[kind] = thermo.AlSolidification(kind)
    return _AL[kind]


def pilot_node(key: str, seed: int, comp: dict) -> dict:
    """The open node as the pilot runs it, from the composition and the seed alone (no truth object):
    ``AlTruth.sim_open``'s numbers for aluminum, ``calphad7.open_cu``'s for copper."""
    if key == "flaime_al":
        r = _al_thermo("open").run(comp)
        return dict(liquidus_C=r["T_liquidus_C"], freezing_range_K=r["freezing_range_K"], kou_K=r["kou_index_K"],
                    Q_K=r["Q_K"], eutectic_liquid=r["liquid_at_first_eutectic"])
    from twin.opt import calphad7
    return calphad7.open_cu_free(seed, comp)


def true_gates(key: str, comp: dict, kappa: float = TWIN_KAPPA) -> dict:
    """The truth's own gate quantities (``right``). For the screen switch and the stage-0 measurement only."""
    if key == "flaime_al":                    # rounded as ``AlTruth.thermo`` and ``CuTruth.thermo`` round
        t = _al_thermo("truth").run({k: round(v, 4) for k, v in comp.items()})
        psi = 1.0 - math.exp(-t["nucleant_wt"] / 0.25)
        return dict(kou_K=t["kou_index_K"] * (1.0 - kappa * 0.85 * psi), liquidus_C=t["T_liquidus_C"],
                    freezing_range_K=t["freezing_range_K"], kou_plain_K=t["kou_index_K"], psi=psi)
    if "cu_truth" not in _AL:
        from twin import thermo
        _AL["cu_truth"] = thermo.CuThermo("truth")
    t = _AL["cu_truth"].run({k: round(v, 4) for k, v in comp.items() if k != "Cu"})
    return dict(liquidus_C=t["liquidus_C"], freezing_range_K=t["freezing_range_K"], beta_900=t["beta_900"])


def wrong_gates(key: str, seed: int, comp: dict, kappa: float = TWIN_KAPPA, factor: float | None = None,
                pilot: dict | None = None) -> dict:
    """``wrong``: the truth's crack-gate quantities plus ``WRONG[key]`` times the pilot's node's error in them
    (aluminum: Kou's index against the truth's effective one; copper: the freezing range and beta), clipped to their
    ranges; the liquidus stays the pilot's (the module docstring)."""
    c = float(WRONG[key] if factor is None else factor)
    t = true_gates(key, comp, kappa)
    p = pilot_node(key, seed, comp) if pilot is None else pilot
    if key == "flaime_al":
        return dict(kou_K=max(t["kou_K"] + c * (p["kou_K"] - t["kou_K"]), 0.0))
    return dict(freezing_range_K=max(t["freezing_range_K"] + c * (p["freezing_range_K"] - t["freezing_range_K"]), 0.0),
                beta_900=float(np.clip(t["beta_900"] + c * (p["beta_900"] - t["beta_900"]), 0.0, 1.0)))


def extreme_gates(key: str, comp: dict, kappa: float = TWIN_KAPPA) -> dict:
    """``wrong_extreme`` (stage 0's ``wrong`` until decision 10): the truth's crack-gate quantities reflected about the
    gate (the module docstring)."""
    t = true_gates(key, comp, kappa)
    if key == "flaime_al":
        return dict(kou_K=max(2.0 * AL_KOU_GATE - t["kou_K"], 0.0))
    return dict(freezing_range_K=max(2.0 * CU_FR_GATE - t["freezing_range_K"], 0.0),
                beta_900=float(np.clip(2.0 * CU_BETA_GATE - t["beta_900"], 0.0, 1.0)))


def half_gates(key: str, comp: dict, kappa: float = TWIN_KAPPA, factor: float | None = None) -> dict:
    """``half``: the truth's crack-gate quantities times ``HALF[key]`` (a node that overstates cracking by a constant
    factor, so it fails the truly best designs nearest the gate first); the liquidus stays the pilot's."""
    c = float(HALF[key] if factor is None else factor)
    t = true_gates(key, comp, kappa)
    if key == "flaime_al":
        return dict(kou_K=c * t["kou_K"])
    return dict(freezing_range_K=c * t["freezing_range_K"], beta_900=float(min(c * t["beta_900"], 1.0)))


def screened(key: str, seed: int, comp: dict, screen: str | None = None, kappa: float = TWIN_KAPPA) -> dict:
    """The node's output under a screen (default: the installed one)."""
    screen = STATE["screen"] if screen is None else screen
    out = pilot_node(key, seed, comp)
    if screen == "pilot":
        return out
    if screen == "right":
        t = true_gates(key, comp, kappa)
        out.update({k: t[k] for k in (("kou_K", "liquidus_C", "freezing_range_K") if key == "flaime_al" else
                                      ("liquidus_C", "freezing_range_K", "beta_900"))})
    elif screen == "wrong":
        out.update(wrong_gates(key, seed, comp, kappa, pilot=dict(out)))
    elif screen == "wrong_extreme":
        out.update(extreme_gates(key, comp, kappa))
    elif screen == "half":
        out.update(half_gates(key, comp, kappa))
    else:
        raise ValueError(screen)
    if key == "onr_cu":
        out["solidus_C"] = out["liquidus_C"] - out["freezing_range_K"]
    return out


def open_node(key: str, seed: int, comp: dict) -> dict:
    """The open node a planner runs itself (the expert's screen), under the installed screen."""
    return screened(key, seed, comp)


class OpenNode:
    """A planner's open-CALPHAD calculator: the campaign key and seed, and nothing else (``open_node``)."""

    def __init__(self, key: str, seed: int):
        self.key, self.seed = str(key), int(seed)

    def __call__(self, comp: dict) -> dict:
        return open_node(self.key, self.seed, comp)


# ================================================================================================== the screen switch
def set_screen(screen: str):
    """Patch every reader of the open node for ``screen`` (``pilot`` restores the pilot's node)."""
    if screen not in SCREENS:
        raise ValueError(f"screen {screen!r}: one of {SCREENS}")
    from twin import truth_al, truth_cu
    from twin.opt import acqopt as AO
    from twin.opt import calphad7
    calphad7.install()                                    # copper's pilot node is calphad7's
    for cls, key in ((truth_al.AlTruth, "flaime_al"), (truth_cu.CuTruth, "onr_cu")):
        if "_sim_open_s0" not in cls.__dict__:
            cls._sim_open_s0 = cls.sim_open                # the pilot's (calphad7's for copper)
        if screen == "pilot":
            cls.sim_open = cls._sim_open_s0
        else:
            def sim_open(self, comp, _key=key):
                return screened(_key, int(self.seed), comp, kappa=float(getattr(self, "kappa", TWIN_KAPPA)))
            sim_open.__doc__ = f"The open node under stage 0's screen ({screen}; twin/opt/arms_s0.py)."
            cls.sim_open = sim_open
    if not hasattr(AO, "_cu_liquidus_open_s0"):
        AO._cu_liquidus_open_s0 = AO.cu_liquidus_open
    AO.cu_liquidus_open = _cu_liquidus_right if screen == "right" else AO._cu_liquidus_open_s0
    STATE["screen"] = screen
    calphad7.SCREEN = None if screen == "pilot" else f"{screen} ({VERSION})"


def _cu_liquidus_right(dom, Z):
    """``acqopt.cu_liquidus_open`` under ``right``: the truth's liquidus (the emulator's, corrected to the handbook as
    ``thermo.CuThermo('truth')`` corrects it), on the same 0.001 wt% grid."""
    from twin.opt import acqopt as AO
    Z = np.atleast_2d(np.asarray(Z, float))
    tl = AO._cu_liquidus_open_s0(dom, Z)
    al = np.array([round(float(w), 3) for w in Z[:, dom.ix["Al"]]]) if "Al" in dom.ix else np.zeros(len(Z))
    ni = np.array([round(float(w), 3) for w in Z[:, dom.ix["Ni"]]]) if "Ni" in dom.ix else np.zeros(len(Z))
    return tl - 51.0 * np.minimum(al / 9.2, 1.2) + 18.0 * np.exp(-((ni - 10.0) / 12.0) ** 2)


# ================================================================================================== the arms
_TIERED = {}


def _tiered_cls():
    """``policies3.Tiered3`` with the planners' search limits as one more gate of its screen (``inside``)."""
    if "cls" not in _TIERED:
        from twin.opt import policies3 as P3

        class TieredS0(P3.Tiered3):
            name = "tiered"
            domain_gate = DOMAIN_GATE

            def passes(self, out, comp=None):
                ok = super().passes(out, comp)
                if ok and comp is not None and self.domain_gate:
                    return inside(self.key, comp)
                return ok

        _TIERED["cls"] = _module_class(TieredS0)
    return _TIERED["cls"]


_TFIT = {}


def _tiered_fit_cls():
    """Stage 0's ``tiered`` (decision 10): ``TieredS0`` that makes the old start's eight designs first and ranks its
    shortlist by the proxy fitted to their strength readings (``proxy_s0``); until those can support a fit, the designs
    its screen passes in a random order."""
    if "cls" not in _TFIT:
        base = _tiered_cls()

        class TieredFit(base):
            name = "tiered"

            def propose(self, v, n):
                fp = self.proxy_fit
                acts = []
                if not self.screened:
                    # the old start's designs first (the model-based arms' start, proxy_s0.start_designs), with the
                    # screen's 256 calculations as before; a separate stream orders the shortlist until the fit, so
                    # the screened designs are the old funnel's, draw for draw
                    acts = [dict(self.powder_action(dict(d)), _acq_kind="start: the old start's designs (proxy_s0)")
                            for d in fp.designs]
                    self._order_rng = np.random.default_rng(92_000 + fp.seed)
                    self._ranked = False
                if fp.update(v) and fp.fitted and getattr(self, "_shortlisted", False) and not self._ranked:
                    self._shortlisted = False       # the first fit: rank every passing design not yet made
                return acts + super().propose(v, n)

            def _shortlist(self, v):
                if self.proxy_fit.fitted:
                    self._ranked = True
                    return super()._shortlist(v)    # policies.Tiered._shortlist: by Tiered.proxy, the fitted proxy
                self._ranked = False
                ok = [s["design"] for s in v["sims"]
                      if s["kind"] == self.sim_kind and self.passes(s["out"], v["designs"][s["design"]])]
                self._order_rng.shuffle(ok)
                return ok[:self.KEEP] or [s["design"] for s in v["sims"][:self.KEEP]]

        _TFIT["cls"] = _module_class(TieredFit)
    return _TFIT["cls"]


def _tiered(key, seed, mode="fit"):
    """``fit``: stage 0's ``tiered``; ``knowstruth``: the version before decision 10, kept as a labeled upper bound;
    ``truthproxy``: the engine's own funnel (the truth's exact coefficients), for old rows."""
    from twin import policies as P1
    from twin.opt import policies3 as P3
    from twin.opt import proxy_s0
    if mode == "truthproxy":
        return P3.Async(P3.Tiered3(key, seed), "tiered_truthproxy")      # the engine's funnel, unchanged
    if mode == "knowstruth":
        inner = _tiered_cls()(key, seed)
        inner.proxy_f = P1.proxy_factors(seed)            # the truth's coefficients with error (policies.mis_proxy)
        return P3.Async(inner, "tiered_knowstruth")
    inner = _tiered_fit_cls()(key, seed)
    inner.proxy_fit = proxy_s0.Proxy(key, seed)
    return P3.Async(inner, "tiered")


_EXPERT = {}


def _expert_cls():
    if "cls" not in _EXPERT:
        from twin.opt import expert6

        class ExpertS0(expert6.Expert):
            """Round 6g's expert, its CALPHAD calculator a node of its own (``OpenNode``), not the truth's method, and
            the planners' search limits as one more gate of its screen (``inside``)."""
            domain_gate = DOMAIN_GATE

            def bind(self, window, calphad=None):
                self.window, self.calphad, self._bound = window, OpenNode(self.key, self.seed), True

            def _ok(self, d):
                return super()._ok(d) and (not self.domain_gate or inside(self.key, self._comp(d)))

        _EXPERT["cls"] = _module_class(ExpertS0)
    return _EXPERT["cls"]


_BOFN = {}


def _bofn7_noreuse_cls():
    if "cls" not in _BOFN:
        from twin.opt import bofn7

        class BOFN7NoReuse(bofn7.BOFN7):
            """``bofn7`` with powder reuse off: no reprints on lots in stock; nothing else differs."""
            name = "bofn7_noreuse"
            REUSE = False

        _BOFN["cls"] = _module_class(BOFN7NoReuse)
    return _BOFN["cls"]


def _module_class(cls):
    """A class built on first use, made this module's own attribute, so that a checkpoint (cloudpickle) saves it by
    reference and a restored run rebuilds it here (``__getattr__``)."""
    cls.__module__, cls.__qualname__ = __name__, cls.__name__
    globals()[cls.__name__] = cls
    return cls


_PKG = {}


def _pkgfn_fit_cls():
    """Stage 0's ``pkgfn3_ga`` (decision 10): ``net_ga``'s ``pkgfn3_ga`` whose seeds are the old start's eight designs
    (round 6's networks made the three reference alloys first; now the same eight as every model-based arm) and whose
    prior and prescreen (``policies.Tiered.proxy``) rank by the proxy fitted to their strength readings
    (``proxy_s0``); until those can support a fit, by the screen alone."""
    if "cls" not in _PKG:
        from twin.opt import net_ga

        class PKGFN3GAFit(net_ga.PKGFN6GA):
            def reference_seeds(self):
                return [dict(d) for d in self.proxy_fit.designs]

            def seed_label(self):
                return "seed: the old start (the reference alloys, then Sobol designs; proxy_s0)"

            def propose(self, v, n):
                if self.proxy_fit.update(v):
                    self._px = {}                   # net6's prescreen keeps each design's proxy value: drop them
                return super().propose(v, n)

        _PKG["cls"] = _module_class(PKGFN3GAFit)
    return _PKG["cls"]


def __getattr__(name):
    makers = {"TieredS0": _tiered_cls, "ExpertS0": _expert_cls, "BOFN7NoReuse": _bofn7_noreuse_cls,
              "TieredFit": _tiered_fit_cls, "PKGFN3GAFit": _pkgfn_fit_cls}
    if name in makers:
        return makers[name]()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def make(name, key, seed, crucible=None):
    if name == "tiered":
        return _tiered(key, seed, "fit")
    if name == "tiered_knowstruth":
        return _tiered(key, seed, "knowstruth")
    if name == "tiered_truthproxy":
        return _tiered(key, seed, "truthproxy")
    if name == "expert":
        from twin.opt import expert6
        return expert6.AsyncExpert(_expert_cls()(key, seed, crucible), "expert")
    if name == "bofn7_noreuse":
        return _bofn7_noreuse_cls()(key, seed, crucible)
    if name == "pkgfn3_ga":
        from twin.opt import proxy_s0
        p = _pkgfn_fit_cls()(key, seed, crucible)         # as net_ga.make builds it
        p.name, p.acq, p.denom = "pkgfn3_ga", "kg", "time"
        p.proxy_fit = proxy_s0.Proxy(key, seed)
        return p
    if name in ("pkgfn3_ga_knowstruth", "pkgfn3_ga_truthproxy"):
        from twin import policies as P1
        from twin.opt import net_ga
        p = net_ga.make("pkgfn3_ga", key, seed, crucible)
        if name == "pkgfn3_ga_knowstruth":
            p.proxy_f = P1.proxy_factors(seed)            # its prior and prescreen call Tiered.proxy(self, ...)
        p.name = name
        return p
    if name == "pkgfn_authors":
        if os.environ.get("PKGFN_AUTHORS_TRY", "") in ("", "0"):
            # not ready for a campaign (stage 0, 2026-12-31): on frozen aluminum rows every group's acquisition was 0
            # (the authors' box search lands above the mineral-burden cap), the caps fix is untested, and the live
            # twin path never ran (out/twin6/checks/pilot606/stage0/arms/pkgfn/). Set PKGFN_AUTHORS_TRY=1 to build it.
            raise RuntimeError("pkgfn_authors is not ready for a campaign (twin/opt/arms_s0.py); PKGFN_AUTHORS_TRY=1 "
                               "builds it anyway")
        from twin.opt import pkgfn_authors_s0
        return pkgfn_authors_s0.make(name, key, seed, crucible)
    raise ValueError(name)


def _bind_expert_in_twin6c():
    """Round 6g's two lines for the expert in round 6c's twin (round 8's engine): the human decision mode and the
    binding to the lab's meeting window. ``Twin6g`` does both itself."""
    from twin import round6c as R6C
    from twin import round6g as R6G
    if R6C.Twin6c.__dict__.get("_s0_expert"):
        return
    old = R6C.Twin6c.__init__

    def __init__(self, specs, policies, *a, **kw):
        old(self, specs, policies, *a, **kw)
        if isinstance(self, R6G.Twin6g):
            return
        for k, c in self.campaigns.items():
            inner = getattr(c.policy, "inner", c.policy)
            if hasattr(inner, "bind") and not getattr(inner, "_bound", False):
                self.dec.modes[k] = "human"
                inner.bind(self.dec.window(k), None)

    R6C.Twin6c.__init__ = __init__
    R6C.Twin6c._s0_expert = True


# ================================================================================================== the view, sealed
_LABS = weakref.WeakValueDictionary()


_N = itertools.count()


class LabCall:
    """A view's ``estimate`` or ``load``: the campaign's own method, reached through a registry by a token the
    campaign keeps, so that a planner holds a string and a method name rather than the campaign, which holds the hidden
    truth (``Campaign.view`` handed out the bound methods, ``v["estimate"].__self__.truth``). The same prices and
    loads. The token is the campaign's own attribute (``_s0_lab``), so a run restored from a snapshot (pilot606's
    memory restart) re-registers it under the same token at its next view, and a planner's stored call still works."""
    __slots__ = ("lab", "meth")

    def __init__(self, lab: str, meth: str):
        self.lab, self.meth = str(lab), str(meth)

    def __call__(self, *a, **kw):
        return getattr(_LABS[self.lab], self.meth)(*a, **kw)

    def __reduce__(self):
        return (LabCall, (self.lab, self.meth))

    def __repr__(self):
        return f"LabCall({self.meth})"


def lab_token(camp) -> str:
    """The campaign's registry token (made at its first view), registering the campaign under it."""
    tok = camp.__dict__.get("_s0_lab")
    if tok is None:
        tok = camp._s0_lab = f"{os.getpid():x}.{next(_N)}.{id(camp):x}"
    _LABS[tok] = camp
    return tok


def _seal_view():
    """``Campaign.view`` with ``estimate`` and ``load`` as ``LabCall``s (every engine class's view calls it)."""
    from twin import campaign as C
    if C.Campaign.__dict__.get("_s0_sealed"):
        return
    old = C.Campaign.view

    def view(self, now_h):
        v = old(self, now_h)
        tok = lab_token(self)
        v["estimate"], v["load"] = LabCall(tok, "estimate"), LabCall(tok, "load")
        return v

    view.__doc__ = old.__doc__
    C.Campaign.view = view
    C.Campaign._s0_sealed = True
    # round 6's lazy design maps (``round6._Lazy``: the campaign's own ``_vd`` and ``_vi``, which round 5's view hands
    # out as ``v["designs"]`` and ``v["design_inputs"]``) held the campaign to rebuild a dropped stream design, so
    # ``v["designs"]._camp.truth`` was the truth: they hold the token instead
    from twin import round6 as R6
    R6._Lazy.__init__ = _lazy_init
    R6._Lazy.__missing__ = _lazy_missing
    if "__setstate__" not in C.Campaign.__dict__:
        C.Campaign.__setstate__ = _camp_setstate


def _lazy_init(self, camp, field):
    dict.__init__(self)
    self._camp, self._field, self._tok = None, field, lab_token(camp)


def _lazy_missing(self, did):
    """``round6._Lazy.__missing__`` through the registry once the map is sealed (the same rebuild)."""
    camp = self._camp if getattr(self, "_camp", None) is not None else _LABS[self._tok]
    rec = camp._restore(did)
    if rec is None:
        raise KeyError(did)
    return rec[self._field]


def _camp_setstate(self, state):
    """A campaign restored from a checkpoint registers its token at once, so its sealed maps work before its next
    view."""
    self.__dict__.update(state)
    if "_s0_lab" in state:
        _LABS[state["_s0_lab"]] = self


def install(screen: str = "pilot"):
    """Register the arms with ``bench6.make_policies`` (outermost, so ``tiered`` and ``pkgfn3_ga`` get stage 0's
    versions), let round 6c's twin bind the expert, seal the view (``LabCall``) and set the screen. Idempotent;
    ``screen`` can be changed."""
    from twin import bench6
    if not getattr(bench6, "_arms_s0_installed", False):
        old = bench6.make_policies

        def make_policies(name, seed):
            names = bench6.pol_names(name)
            if not any(v in POLICIES for v in names.values()):
                return old(name, seed)
            return {k: (make(v, k, seed) if v in POLICIES else old(v, seed)[k]) for k, v in names.items()}

        bench6.make_policies = make_policies
        bench6._arms_s0_installed = True
    _bind_expert_in_twin6c()
    _seal_view()
    _engine_fixes()
    set_screen(screen)


def _engine_fixes():
    """An engine bug the funnel finds (stage 0, 2026-12-31): ``round6c.Campaign6c._restore`` (a7 ``ids``: rebuilding a
    dropped stream design when a planner asks for it, ``v["design_inputs"][did]``) calls ``bisect.bisect_right`` but
    ``twin/round6c.py`` imports ``bisect`` only inside another function, so the first such request raised NameError
    (``tiered``, seed 1: the automated lab on day 22, the conventional lab on day 37). The module gets the name it is
    missing; the one-line fix belongs in ``twin/round6c.py``'s imports."""
    import bisect
    from twin import round6c as R6C
    if not hasattr(R6C, "bisect"):
        R6C.bisect = bisect
    from twin.opt import bo7 as B7
    B7.SAAS_SEEDED = True                 # saasbo7's NUTS chains get their own keys (bo7.SAAS_SEEDED; review 2)


def installed() -> dict:
    return dict(version=VERSION, screen=STATE["screen"])


# ================================================================================================== search limits
def planner_domain(key: str):
    """The model-based planners' search limits (plan606.md section 5): ``acqopt.Domain`` with aluminum's mineral-burden
    cap (``bo7``'s ``MBS_CAP``) and copper's liquidus cap (round 8's ``CU_LIQUIDUS_CAP``, under the installed
    screen)."""
    from twin import spaces
    from twin.opt import acqopt as AO
    from twin.opt import bo7 as B7
    dom = AO.Domain(spaces.SPACES[key])
    if key == "flaime_al":
        B7.add_cap(dom, B7.mbs_row(dom), B7.AL_MBS_MAX, f"MBS <= {B7.AL_MBS_MAX}")
    else:
        AO.add_cu_liquidus_cap(dom)
    return dom


_PD = {}


def _pdom(key: str):
    if key not in _PD:
        _PD[key] = planner_domain(key)        # copper's cap calls ``acqopt.cu_liquidus_open`` by name: the screen's
    return _PD[key]


def inside(key: str, comp: dict) -> bool:
    """Whether a composition (wt%; the base element's amount is ignored) lies inside ``planner_domain``'s composition
    limits on the lab's 0.001 wt% grid: every bound, the floor, the element counts, the caps (aluminum's balance and
    mineral burden among them), copper's rules and its liquidus cap. ``tiered``'s and ``expert``'s gate."""
    dom = _pdom(key)
    d = {e: round(float(comp.get(e, 0.0)), 3) for e in dom.space.elements}
    d.update({v.name: float(v.lo) for v in dom.proc})
    return not dom.check_exact(dom.from_design(d))


def outside_domain(key: str, designs) -> list:
    """For each design dict (composition in wt% and every setting), the limits of ``planner_domain`` it breaks, on the
    lab's 0.001 wt% grid (``Campaign.design_id`` rounds so). Empty lists: inside."""
    dom = planner_domain(key)
    out = []
    for d in designs:
        z = dom.from_design({k: (round(float(x), 3) if k in dom.ix else x) for k, x in d.items()})
        out.append(dom.check_exact(z))
    return out
