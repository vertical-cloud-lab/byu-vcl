"""Stage 0 (PR 606, plan606.md section 5): no planner reads the truth. The truth is read only to score.

    cd vertical-lab && python -m pytest twin/tests/test_no_truth.py -q
    NO_TRUTH_SLOW=1 python -m pytest twin/tests/test_no_truth.py -q      # also gpbo7_cal, saasbo7, pkgfn_authors
    NO_TRUTH_ARMS=tiered_truthproxy python -m pytest twin/tests/test_no_truth.py -q -k campaign   # old funnel: fails

Every arm the pilot and stage 0 run is built and run in round 8's engine as the pilot's job script sets it up
(``pilot606.py``'s switches, ``arms_s0.install(screen="pilot")``), with one change: the literature-search gate
(round 6b's ``SeedGate``) is opened at hour 0, so the planners are asked from the first day of a six-day campaign
(``open_gates``; a run whose planner was never asked fails). Three things are checked while it decides:

1. **What it is given and what it holds** (``Scan``). Every view a planner is given, every action it is told about,
   and the planner itself after it decides (its attributes, followed through containers, bound methods, closures,
   partials and modules, and a container subclass's own attributes; cycle-safe) hold no truth: the hidden truth
   object (``truth_al.AlTruth``, ``truth_cu.CuTruth``), the campaign or twin that holds it, its emulators
   (``thermo.AlSolidification``/``CuThermo`` of kind ``truth``, and copper's open emulator ``CuThermo("open")``,
   whose raw beta and kappa are the truth's once calphad7 adds the open node's error on top), its random fields, the
   campaign's hidden records (``_lot_truth``, ``_part_truth``) and scores (``demonstrated``), the truth and oracle
   modules, and no key that names one (``truth``, ``true_*``, ``*_true``, ``demonstrated``, ``oracle*``).
2. **What it runs** (``Poison``). While a planner decides, every accessor of the truth raises (the truth's
   thermodynamics, builds, deposits, strength, corrosion, atomizing; the truth's emulators). The open node is the one
   way in, as the lab has it: ``AlSolidification("open")`` and, for copper, the open emulator only inside calphad7's
   open node or the liquidus cap (``acqopt.cu_liquidus_open``, the open node's liquidus alone).
3. **What it knows** (``proxy_leaks``). A planner that ranks by the funnel's hand-written proxy (``Tiered.proxy``,
   ``TieredMis.proxy``, ``mis_proxy``) is probed for the proxy's effective coefficients, one element at a time, and
   fails if they are the truth's own (aluminum: ``truth_al.H_SS``; copper: ``CuTruth.strength``'s solid-solution
   coefficients, read off the truth by probing it): three or more of aluminum's within 1 %, or two or more of copper's.
   Checks 1 and 2 can't see a number copied into a planner's code, which is how the plain funnel's proxy held the
   truth; this one can. It can't see the same numbers with noise on them (stage 0's first fix, the truth's
   coefficients times lognormal factors, now the labeled upper bound ``*_knowstruth``): ``test_proxy_s0.py``'s
   ``follows_data`` can, and fails any proxy, with or without noise, that doesn't follow the lab's own readings
   (decision 10, 2026-12-31: ``tiered`` and ``pkgfn3_ga`` now rank by a proxy fitted to the start data).

``test_detects_the_old_funnel`` runs the same checks on the old funnel (``tiered_truthproxy``, the engine's ``tiered``)
and the old ``pkgfn3_ga`` and requires them to fail. In six days the model-based arms decide only by their start (the
old start, or the networks' prior and prescreen): they first read their models once three aluminum designs are
tested, which the engine reaches after 60 or more simulated days even with the gate open. With ``NO_TRUTH_SLOW=1``
they also decide once on such a view (a random-search run's, at the first day it has three tests; up to 150 days; the
planners' start switched off). Everything is simulated.
"""
from __future__ import annotations

import copy
import functools
import math
import os
import sys
import time
import types
from pathlib import Path

import numpy as np
import pytest

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "out" / "twin6" / "checks" / "acqopt591" / "round8"))

FAST_ARMS = ("tiered", "expert", "random_uniform", "random_filtered", "pkgfn3_ga", "gpbo7", "gpbo7_score", "gpbo7_ei",
             "bofn7", "bofn7_noreuse")
SLOW_ARMS = ("gpbo7_cal", "saasbo7", "pkgfn_authors")
MODEL_ARMS = ("gpbo7", "gpbo7_score", "gpbo7_ei", "gpbo7_cal", "saasbo7", "bofn7", "bofn7_noreuse", "random_filtered",
              "pkgfn3_ga", "pkgfn_authors")
SLOW = os.environ.get("NO_TRUTH_SLOW", "") not in ("", "0")
DAYS = int(os.environ.get("NO_TRUTH_DAYS", "6"))          # a short campaign: the funnel's screen, the expert's first
#                                                           meeting (Friday, day 4), the networks' prior and prescreen


# ================================================================================================== the engine
@pytest.fixture(scope="module", autouse=True)
def _five_year_switches_off_after():
    """``engine`` installs the five-year switches for the process; put them back after this module, so that other
    test files in the same session run as they expect (the second review of 2027-01-01)."""
    yield
    from twin.opt import fast606, fitcap606, net3, prune606
    for m in (fast606, prune606, fitcap606):
        try:
            m.uninstall()
        except Exception:                                    # noqa: BLE001 (not installed)
            pass
    net3.NODE_MAX = 300


def engine():
    """Round 8's engine as ``pilot606.py`` sets it up (its switches), with stage 0's arms and the pilot's screen."""
    from twin.opt import arms606, arms_s0, bo7, bofn7, calphad7, gpbo_ga
    bofn7.install()
    arms606.install()
    calphad7.install()
    try:
        from twin import confirm606 as CF
        CF.install()
    except Exception:                                        # noqa: BLE001 (the lab's protocol, not a planner)
        pass
    arms_s0.install(screen="pilot")
    bo7._BO7.WARM_GENS = 25
    gpbo_ga._Opt.CU_LIQUIDUS_CAP = True
    bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}
    bo7.RandomFiltered.REFIT_GROWTH_BY = {"log_por": 0.05}
    bofn7.BOFN7.DEFER_SIMS = True
    bofn7.BOFN7.RELEASE = True
    try:
        from twin.opt import calib606
        calib606.use_in_arms606()
    except Exception:                                        # noqa: BLE001
        pass
    # five years (PR 606; the review of 2027-01-01, finding 10): the five-year runs' switches as well, so that the
    # scan covers their code: fast606's cut (MAP lists too), prune606, fitcap606 (at a cap small enough to engage in a
    # short campaign, NO_TRUTH_FIT_MAX, 8 rows by default) and net3's uncapped nodes
    from twin.opt import fast606, fitcap606, net3, prune606
    fast606.MAP_LISTS = True
    fast606.install()
    prune606.install()
    fitcap606.install(int(os.environ.get("NO_TRUTH_FIT_MAX", "8")))
    net3.NODE_MAX = 0


# ================================================================================================== 1. the scan
def _truth_types():
    from twin import campaign as C
    from twin import thermo, truth_al, truth_cu
    return C, thermo, truth_al, truth_cu


BAD_MODULES = ("twin.truth_al", "twin.truth_cu", "twin.oracle", "twin.targets606", "twin.targets7")
BAD_KEYS = ("truth", "_lot_truth", "_part_truth", "demonstrated", "oracle", "_truth")
LEAF = (str, bytes, int, float, complex, bool, type(None), range, np.ndarray, np.generic, type, types.CodeType,
        types.BuiltinFunctionType)


def _bad_key(k) -> str | None:
    if not isinstance(k, str):
        return None
    s = k.lower()
    if s in BAD_KEYS or s.startswith("true_") or s.endswith("_true") or s.startswith("oracle"):
        return k
    return None


class Scan:
    """Walks an object graph for truth (the module docstring, check 1). ``hits``: (path, what)."""

    MAX_NODES = 400_000

    def __init__(self, extra_ids=()):
        self.C, self.thermo, self.ta, self.tc = _truth_types()
        self.extra = dict(extra_ids)          # id -> what (a campaign's hidden records, its truth's fields)
        self.hits = []

    def what(self, o) -> str | None:
        C, th, ta, tc = self.C, self.thermo, self.ta, self.tc
        if isinstance(o, (ta.AlTruth, tc.CuTruth)):
            return f"the hidden truth ({type(o).__name__})"
        if isinstance(o, C.Campaign):
            return "a campaign (it holds the hidden truth)"
        if type(o).__name__ in ("Twin", "Twin6", "Twin6b", "Twin6c", "Twin6g") or (
                hasattr(o, "campaigns") and isinstance(getattr(o, "campaigns", None), dict)
                and any(isinstance(c, C.Campaign) for c in o.campaigns.values())):
            return "the twin"
        if isinstance(o, th.AlSolidification) and o.kind == "truth":
            return "the truth's aluminum emulator"
        if isinstance(o, th.CuThermo):
            return f"copper's {o.kind} emulator (raw beta and kappa are the truth's)"
        if isinstance(o, types.ModuleType) and o.__name__ in BAD_MODULES:
            return f"module {o.__name__}"
        if isinstance(o, types.MethodType):
            w = self.what(o.__self__)
            if w is not None:
                return f"{w}, through its bound method {getattr(o, '__qualname__', '?')}"
        if isinstance(o, (types.FunctionType, types.MethodType)):
            mod = getattr(o, "__module__", "") or ""
            if mod in BAD_MODULES:
                return f"a function of {mod} ({getattr(o, '__qualname__', '?')})"
        if id(o) in self.extra:
            return self.extra[id(o)]
        return None

    def walk(self, root, path="planner", max_depth=40):
        seen = set()
        stack = [(root, path, 0)]
        n = 0
        while stack:
            o, p, dpt = stack.pop()
            if id(o) in seen or isinstance(o, LEAF) or dpt > max_depth:
                continue
            if type(o).__module__.split(".")[0] in ("jax", "jaxlib"):
                continue                                     # a JAX array (a NUTS chain's samples): numbers only
            seen.add(id(o))
            n += 1
            if n > self.MAX_NODES:
                self.hits.append((p, f"scan stopped at {self.MAX_NODES} objects"))
                return self
            if getattr(o, "_no_truth_watch", False):          # this test's own wrappers (``Watch.wrap``)
                continue
            w = self.what(o)
            if w is not None:
                self.hits.append((p, w))
                continue
            try:
                import torch
                if isinstance(o, torch.Tensor):
                    continue
            except ImportError:                              # pragma: no cover
                pass
            kids = []
            if isinstance(o, dict):
                for k, x in o.items():
                    bk = _bad_key(k)
                    if bk is not None:
                        self.hits.append((f"{p}[{k!r}]", f"a key naming the truth ({bk})"))
                        continue
                    kids.append((x, f"{p}[{k!r}]"))
                    if not isinstance(k, LEAF):
                        kids.append((k, f"{p}<key>"))
            elif isinstance(o, (list, tuple, set, frozenset)):
                kids = [(x, f"{p}[{i}]") for i, x in enumerate(o)]
            elif isinstance(o, types.MethodType):
                kids = [(o.__self__, f"{p}.__self__"), (o.__func__, f"{p}.__func__")]
            elif isinstance(o, types.FunctionType):
                for i, c in enumerate(o.__closure__ or ()):
                    try:
                        kids.append((c.cell_contents, f"{p}.<closure {i}>"))
                    except ValueError:
                        pass
                kids += [(o.__defaults__, f"{p}.__defaults__"), (o.__kwdefaults__, f"{p}.__kwdefaults__")]
            elif isinstance(o, functools.partial):
                kids = [(o.func, f"{p}.func"), (o.args, f"{p}.args"), (o.keywords, f"{p}.keywords")]
            elif isinstance(o, types.ModuleType):
                continue                                     # a module's code is not data the planner holds
            if not isinstance(o, (types.FunctionType, types.MethodType, functools.partial)):
                # an object's attributes, a container subclass's too (round 6's lazy design maps, ``round6._Lazy``,
                # are dicts that held the campaign as ``_camp``: ``v["designs"]._camp.truth``)
                d = getattr(o, "__dict__", None)
                if isinstance(d, dict):
                    kids += [(x, f"{p}.{k}") for k, x in d.items()]
                for s in getattr(type(o), "__slots__", ()) or ():
                    if not isinstance(s, str) or s in ("__weakref__", "__dict__"):
                        continue
                    try:                                     # a slot left empty, or a descriptor of a C type
                        x = getattr(o, s)
                    except (AttributeError, TypeError):
                        continue
                    kids.append((x, f"{p}.{s}"))
            stack.extend((x, q, dpt + 1) for x, q in kids)
        return self


def hidden_ids(tw) -> dict:
    """The campaigns' hidden records and scores, and their truths' random fields, by id."""
    out = {}
    for k, c in tw.campaigns.items():
        for nm in ("_lot_truth", "_part_truth", "demonstrated"):
            if hasattr(c, nm):
                out[id(getattr(c, nm))] = f"the campaign's {nm} ({k})"
        for nm in ("f_ys", "f_el", "f_cr"):
            if hasattr(c.truth, nm):
                out[id(getattr(c.truth, nm))] = f"the truth's random field {nm} ({k})"
    return out


# ================================================================================================== 2. the poison
class TruthRead(AssertionError):
    pass


class Poison:
    """While active, every accessor of the truth raises ``TruthRead`` (check 2), and calls of the funnel's proxy are
    recorded (check 3)."""

    TRUTH_METHODS = ("thermo", "_thermo", "atomize", "build", "strength", "burden", "deposit", "blend_deposit",
                     "corrosion", "melt_pool", "_melt_pool", "_mp", "props", "sim_tc", "sim_am", "sim_heatflow")
    OPEN_CU_CALLERS = ("open_cu", "open_cu_free", "cu_liquidus_open", "_cu_liquidus_right")

    def __init__(self):
        self.active = False
        self.reads = []
        self.proxy_calls = {}               # id(self) -> (function, self)
        self._saved = []

    def _raise(self, what):
        self.reads.append(what)
        raise TruthRead(f"a planner read the truth: {what}")

    def install(self):
        _, thermo, ta, tc = _truth_types()
        from twin import policies as P1
        me = self
        for cls in (ta.AlTruth, tc.CuTruth):
            for m in self.TRUTH_METHODS:
                f = cls.__dict__.get(m)
                if f is None:
                    continue

                def wrap(*a, _f=f, _n=f"{cls.__name__}.{m}", **kw):
                    if me.active:
                        me._raise(_n)
                    return _f(*a, **kw)
                if isinstance(f, staticmethod):
                    continue
                self._saved.append((cls, m, f))
                setattr(cls, m, wrap)
        for cls in (thermo.AlSolidification, thermo.CuThermo):
            f = cls.__dict__["run"]

            def run(self_, wt, _f=f, _cls=cls.__name__):
                if me.active:
                    if self_.kind == "truth":
                        me._raise(f"{_cls}('truth').run")
                    if _cls == "CuThermo":
                        caller = sys._getframe(1).f_code.co_name
                        if caller not in me.OPEN_CU_CALLERS:
                            me._raise(f"CuThermo('open').run from {caller} (copper's open emulator outside the node)")
                return _f(self_, wt)
            self._saved.append((cls, "run", f))
            cls.run = run
        f0 = thermo._cu_model

        def _cu_model(_f=f0):
            if me.active:
                caller = sys._getframe(1).f_code.co_name
                if caller not in ("run",) + me.OPEN_CU_CALLERS:
                    me._raise(f"thermo._cu_model from {caller}")
            return _f()
        self._saved.append((thermo, "_cu_model", f0))
        thermo._cu_model = _cu_model
        for cls, m in ((P1.Tiered, "proxy"), (P1.TieredMis, "proxy")):
            f = cls.__dict__[m]

            def proxy(self_, comp, out, _f=f):
                if me.active:
                    me.proxy_calls.setdefault(id(self_), (_f, self_))
                return _f(self_, comp, out)
            self._saved.append((cls, m, f))
            setattr(cls, m, proxy)
        return self

    def uninstall(self):
        for obj, m, f in reversed(self._saved):
            setattr(obj, m, f)
        self._saved = []


# ================================================================================================== 3. the coefficients
def truth_coefficients() -> dict:
    """The truth's solid-solution coefficients: aluminum's table (``truth_al.H_SS``, MPa per wt%^0.75) and copper's,
    read off ``CuTruth.strength`` one element at a time (1 wt%, nothing else that strengthens, the random field off)."""
    from twin import truth_al, truth_cu
    t = truth_cu.CuTruth(0)
    t.f_ys = lambda u: 0.0

    def ys(el, w):
        c = {"Cu": 100.0 - w}
        if el:
            c[el] = w
        part = dict(composition=c, thermo=dict(kappa_700=0.0), temper=0.0, beta_prime=0.0, grain_um=1e6,
                    crack_density=0.0, porosity=0.0)
        return t.strength(part)["ys_sound_MPa"]
    cu = {e: ys(e, 1.0) - ys(None, 0.0) for e in truth_cu.ELEMENTS}
    return {"flaime_al": dict(truth_al.H_SS), "onr_cu": {e: v for e, v in cu.items() if abs(v) > 1e-9}}


def proxy_coefficients(fn, obj, al: bool) -> dict:
    """A proxy's effective coefficient of each element: its value with 1 wt% of the element less its value with none,
    the mineral-burden term (public: USGS data) added back for aluminum. Copper is probed with beta 0."""
    from twin import usgs
    base_el = "Al" if al else "Cu"

    def val(el, w):
        c = {base_el: 100.0 - w}
        if el:
            c[el] = w
        v = float(fn(obj, c, {"beta_900": 0.0}))
        if al:
            v += 3000.0 * usgs.mineral_burden(c)["cmdri_log"]
        return v
    from twin import spaces
    els = [e for e in spaces.SPACES["flaime_al" if al else "onr_cu"].elements if e != base_el]
    v0 = val(None, 0.0)
    return {e: val(e, 1.0) - v0 for e in els}


def proxy_leaks(fn, obj, al: bool, truth=None) -> dict:
    """The elements whose effective proxy coefficient is the truth's within 1 %, and whether that is a leak (three or
    more for aluminum, two or more for copper)."""
    truth = truth or truth_coefficients()
    key = "flaime_al" if al else "onr_cu"
    pc = proxy_coefficients(fn, obj, al)
    skip = ("Sc", "Zr") if al else ()                         # the proxy adds its own precipitation term to these
    same = sorted(e for e, c in truth[key].items() if e in pc and e not in skip and abs(c) > 0
                  and abs(pc[e] - c) <= 0.01 * abs(c))
    return dict(same=same, leak=len(same) >= (3 if al else 2), proxy=pc)


# ================================================================================================== running the checks
class Watch:
    """Wraps a run's planners (``bench6.make_policies``) with checks 1-3."""

    def __init__(self, scan_every=5):
        self.poison = Poison().install()
        self.records = []                   # dict(arm, key, kind, hits)
        self.planners = []                  # (arm, key, planner)
        self.tw = None
        self.scan_every = scan_every
        self.n = {}

    def close(self):
        self.poison.uninstall()

    def hidden(self):
        return hidden_ids(self.tw) if self.tw is not None else {}

    def wrap(self, arm, key, p):
        me = self
        self.planners.append((arm, key, p))
        orig = p.propose

        def propose(v, n, _o=orig):
            i = me.n[(arm, key)] = me.n.get((arm, key), 0) + 1
            hid = me.hidden()
            s = Scan(hid).walk(v, "view")
            if s.hits:
                me.records.append(dict(arm=arm, key=key, kind="view", hits=s.hits[:8]))
            me.poison.active = True
            try:
                acts = _o(v, n)
            except TruthRead as e:
                me.records.append(dict(arm=arm, key=key, kind="call", hits=[("propose", str(e))]))
                acts = []
            finally:
                me.poison.active = False
            if i % me.scan_every == 1:
                s = Scan(hid).walk(p, "planner")
                if s.hits:
                    me.records.append(dict(arm=arm, key=key, kind="held", hits=s.hits[:8]))
            return acts
        propose._no_truth_watch = True
        p.propose = propose
        for m in ("admitted", "rejected"):
            f = getattr(p, m, None)
            if f is None:
                continue

            def told(a, *rest, _f=f):
                s = Scan(me.hidden()).walk(a, "action")
                if s.hits:
                    me.records.append(dict(arm=arm, key=key, kind="told", hits=s.hits[:8]))
                me.poison.active = True
                try:
                    return _f(a, *rest)
                except TruthRead as e:
                    me.records.append(dict(arm=arm, key=key, kind="call", hits=[("told", str(e))]))
                finally:
                    me.poison.active = False
            told._no_truth_watch = True
            setattr(p, m, told)
        return p

    def final_scan(self):
        for arm, key, p in self.planners:
            s = Scan(self.hidden()).walk(p, "planner")
            if s.hits:
                self.records.append(dict(arm=arm, key=key, kind="held", hits=s.hits[:8]))

    def leaks(self):
        out = []
        tc = truth_coefficients()
        for fn, obj in self.poison.proxy_calls.values():
            al = bool(getattr(obj, "al", False))
            r = proxy_leaks(fn, obj, al, tc)
            arm = next((a for a, k, p in self.planners if p is obj or getattr(p, "inner", None) is obj), "?")
            if r["leak"]:
                key = "flaime_al" if al else "onr_cu"
                both = ", ".join(f"{e} {r['proxy'][e]:.4g} (truth {tc[key][e]:.4g})" for e in r["same"])
                out.append(dict(arm=arm, key=key, kind="coefficients",
                                hits=[("proxy", f"the truth's own coefficients: {both}")]))
        return out


def open_gates(tw):
    """End every campaign's literature search at hour 0.

    Round 6b puts each campaign's planner behind a ``SeedGate``: until a drawn literature-search delay ends (44.6 days
    for aluminum and 61.8 for copper at seed 0) the gate answers for the planner and the planner is never asked. A
    six-day check would then watch planners that never run (the first version of this file did exactly that, and
    passed the old proxy). The checks are about what a planner can read, not about when it starts, so the test opens
    the gates; the engine is otherwise the pilot's."""
    from twin import round6b as R6B
    n = 0
    for c in tw.campaigns.values():
        if isinstance(c.policy, R6B.SeedGate):
            c.policy.until_h = 0.0
            n += 1
    return n


def run_arm(arm, days=DAYS, lab="vertical", seed=0):
    """A short campaign of ``arm`` (both alloys) with checks 1-3; returns the failures."""
    from twin import bench6 as B6
    engine()
    w = Watch()
    old = B6.make_policies

    def make_policies(name, s):
        pols = old(name, s)
        return {k: w.wrap(arm, k, p) for k, p in pols.items()}

    from twin import round6 as R6
    run_async = R6.Twin6.run_async

    def ra(self, *a, **kw):
        w.tw = self
        open_gates(self)
        return run_async(self, *a, **kw)
    B6.make_policies, R6.Twin6.run_async = make_policies, ra
    os.environ["TWIN6_DAYS"] = str(int(days))
    try:
        cfg = B6._cfg(lab, "parallel" if lab == "vertical" else "external", arm, "generous", seed, r6c=True,
                      a7="edge,lots,targets,ids,keyed,routes")
        B6.simulate(cfg)
        w.final_scan()
        idle = [dict(arm=a, key=k, kind="never asked", hits=[("propose", "the planner was never asked; the check is "
                                                                         "empty")])
                for a, k, _ in w.planners if not w.n.get((a, k))]
        return w.records + w.leaks() + idle
    finally:
        B6.make_policies, R6.Twin6.run_async = old, run_async
        w.close()


# ------------------------------------------------------------------------------------------- the model arms' decision
_STATE = {}


class _Got(Exception):
    pass


def informative_view(n_tests=3, max_days=150):
    """An aluminum view with ``n_tests`` tests (a random-search run's, at the first day it has them), and the twin it
    came from; cached."""
    if "view" in _STATE:
        return _STATE["view"]
    from twin import bench6 as B6
    from twin import round6 as R6
    engine()
    got = {}
    run_async = R6.Twin6.run_async

    def ra(self, *a, **kw):
        def stop(g):
            c = self.campaigns["flaime_al"]
            if g % 24.0 == 0 and len(c.tests) >= n_tests:
                got["v"], got["tw"], got["day"] = copy.deepcopy(c.view(g)), self, g / 24.0
                raise _Got()
            return False
        self._stop = stop
        open_gates(self)
        return run_async(self, *a, **kw)
    R6.Twin6.run_async = ra
    os.environ["TWIN6_DAYS"] = str(int(max_days))
    try:
        cfg = B6._cfg("vertical", "parallel", "random_uniform", "generous", 0, r6c=True,
                      a7="edge,lots,targets,ids,keyed,routes")
        B6.simulate(cfg)
    except _Got:
        pass
    finally:
        R6.Twin6.run_async = run_async
    _STATE["view"] = got.get("v"), got.get("tw")
    _STATE["day"] = got.get("day")
    return _STATE["view"]


def _with_calphad(v, seed=0):
    """The view with the open node's result for every composition started, as the engine returns it to a planner that
    asks (``bofn7``'s ``sim_requests``); the HPC stream's results are there already."""
    from twin.opt import arms_s0
    v = copy.deepcopy(v)
    have = {s["design"] for s in v["sims"] if not s.get("stream") and s.get("kind") == "sim_open"}
    for L in v["lots"].values():
        did = L["design"]
        if did in have or did not in v["designs"]:
            continue
        have.add(did)
        v["sims"].append(dict(kind="sim_open", design=did, proc={}, t=v["now_h"],
                              out=arms_s0.open_node(v["key"], seed, v["designs"][did])))
    return v


def decide_on_view(arm, v, tw):
    """``arm``'s aluminum planner deciding once on view ``v`` (a copy), its start switched off so its models decide."""
    from twin import bench6 as B6
    engine()
    w = Watch(scan_every=1)
    w.tw = tw
    p = B6.make_policies(arm, 0)["flaime_al"]
    inner = getattr(p, "inner", p)
    if hasattr(inner, "init"):
        inner.init = []                       # its initial designs made: the models decide (``_informative``)
    w.wrap(arm, "flaime_al", p)
    try:
        p.propose(_with_calphad(v), 24)
        w.final_scan()
        return w.records + w.leaks()
    finally:
        w.close()


def _fmt(recs):
    return "\n".join(f"{r['arm']} {r['key']} {r['kind']}: {r['hits']}" for r in recs)


# ================================================================================================== the tests
ARMS = FAST_ARMS + (SLOW_ARMS if SLOW else ())
if os.environ.get("NO_TRUTH_ARMS"):                       # e.g. NO_TRUTH_ARMS=tiered_truthproxy: the old funnel's run
    ARMS = tuple(a.strip() for a in os.environ["NO_TRUTH_ARMS"].split(",") if a.strip())


@pytest.mark.parametrize("arm", ARMS)
def test_campaign_reads_no_truth(arm):
    if arm == "pkgfn_authors":
        pytest.importorskip("twin.opt.pkgfn_authors_s0")
        os.environ.setdefault("PKGFN_AUTHORS_TRY", "1")     # built for the check, though not ready for a campaign
    recs = run_arm(arm)
    assert not recs, _fmt(recs)


@pytest.mark.skipif(not SLOW, reason="the first aluminum view with three tests takes the engine 60+ simulated days "
                                      "(NO_TRUTH_SLOW=1)")
@pytest.mark.parametrize("arm", [a for a in MODEL_ARMS if a in ARMS])
def test_model_decision_reads_no_truth(arm):
    if arm == "pkgfn_authors":
        pytest.importorskip("twin.opt.pkgfn_authors_s0")
        os.environ.setdefault("PKGFN_AUTHORS_TRY", "1")     # built for the check, though not ready for a campaign
    v, tw = informative_view()
    assert v is not None, "no aluminum view with three tests"
    recs = decide_on_view(arm, v, tw)
    assert not recs, _fmt(recs)


def test_detects_the_old_funnel():
    """The checks catch what stage 0 fixed: the old funnel's and the old pkgfn3_ga's proxy held the truth's
    coefficients,
    and round 6g's expert held the truth object."""
    recs = run_arm("tiered_truthproxy")
    kinds = {(r["key"], r["kind"]) for r in recs}
    assert ("flaime_al", "coefficients") in kinds and ("onr_cu", "coefficients") in kinds, _fmt(recs)
    recs = run_arm("pkgfn3_ga_truthproxy")
    assert any(r["kind"] == "coefficients" for r in recs), _fmt(recs)


def test_detects_the_bound_expert():
    """Round 6g's binding (the truth object's own method) is caught by the scan."""
    from twin.opt import expert6
    engine()
    p = expert6.Expert("flaime_al", 0)
    from twin import truth_al
    p.bind(None, truth_al.AlTruth(0).sim_open)
    assert any("hidden truth" in w for _, w in Scan().walk(p).hits)


def test_detects_an_unsealed_view():
    """A view with the campaign's bound methods (``Campaign.view`` before stage 0's seal) is caught by the scan."""
    from twin import campaign as C
    engine()
    v = dict(estimate=C.Campaign.estimate.__get__(object.__new__(C.Campaign)))
    assert any("campaign" in w for _, w in Scan().walk(v, "view").hits)


def test_detects_an_unsealed_lazy_map():
    """Round 6's lazy design maps held the campaign (``v["designs"]._camp``, before stage 0's seal); the scan follows a
    dict subclass's own attributes."""
    from twin import campaign as C
    from twin import round6 as R6
    engine()
    m = dict.__new__(R6._Lazy)
    m._camp, m._field = object.__new__(C.Campaign), "composition"
    assert any("campaign" in w for _, w in Scan().walk(dict(designs=m), "view").hits)


def test_proxies_follow_the_data():
    """Check 4 (decision 10, 2026-12-31): a planner's proxy is built from the lab's data, not from the truth's
    coefficients with or without noise. ``test_proxy_s0.follows_data`` plants strength readings that follow a made-up
    law and then its reverse: the fitted arms follow both, and the truth's coefficients (``*_truthproxy``) and the same
    times lognormal factors (``*_knowstruth``, which check 3 can't see) can't."""
    from twin.tests.test_proxy_s0 import FITTED, FROM_TRUTH, follows_data
    for key in ("flaime_al", "onr_cu"):
        for s in (0, 3):
            for name in FITTED:
                assert min(follows_data(name, key, s)) >= 0.8, (name, key, s)
            for name in FROM_TRUTH:
                assert min(follows_data(name, key, s)) < 0.8, (name, key, s)


def test_proxy_probe():
    """Check 3 on the proxies themselves: the old proxy is the truth's, and stage 0's first fix (the truth's
    coefficients times lognormal factors, now ``*_knowstruth``) passes it for seeds 0-15: the 1 % probe can't see
    coefficients with noise on them. ``test_proxy_s0.py`` catches that version (decision 10); the fitted proxy that
    replaced it is checked here too."""
    from twin import policies as P1
    tc = truth_coefficients()
    assert tc["onr_cu"]["Al"] == pytest.approx(14.0) and tc["onr_cu"]["Ni"] == pytest.approx(2.6)
    for al in (True, False):
        o = types.SimpleNamespace(al=al, proxy_f=None)
        assert proxy_leaks(P1.Tiered.proxy, o, al, tc)["leak"]
        for s in range(16):
            o = types.SimpleNamespace(al=al, proxy_f=P1.proxy_factors(s))
            r = proxy_leaks(P1.Tiered.proxy, o, al, tc)
            assert not r["leak"], (s, al, r["same"])
        from twin.opt import proxy_s0                         # the fitted proxy, before and after a fit
        key = "flaime_al" if al else "onr_cu"
        fp = proxy_s0.Proxy(key, 0)
        o = types.SimpleNamespace(al=al, proxy_f=None, proxy_fit=fp)
        assert not proxy_leaks(P1.Tiered.proxy, o, al, tc)["leak"]
        sp = __import__("twin.spaces", fromlist=["SPACES"]).SPACES[key]
        fp.model = proxy_s0.fit(key, [(sp.composition(d), 150.0 + 7.0 * i) for i, d in enumerate(fp.designs)])
        assert fp.fitted and not proxy_leaks(P1.Tiered.proxy, o, al, tc)["leak"]
