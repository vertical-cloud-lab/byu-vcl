"""**Read first (issue 591).** The acquisition search of `bofn3` and `pkgfn3` (round 6's) was a short random candidate
list: at most 384 designs from the random stream of simulated compositions, with process settings from 64 or 128
random tries, not an optimization of the acquisition over the design space. Results from these planners should not
be used to compare planners. See issues 591, 593 and 594: https://github.com/vertical-cloud-lab/byu-vcl/issues/591
https://github.com/vertical-cloud-lab/byu-vcl/issues/593 https://github.com/vertical-cloud-lab/byu-vcl/issues/594 .
The replacements are in ``twin/opt/gpbo_ga.py``, ``twin/opt/bo7.py`` and ``twin/opt/net_ga.py``.

Round 6: round 3's BOFN and pKGFN (``net3``) without their money rules, and able to face a large simulated pool.

* **No money rules.** ``can_start_new`` (more than $1,500 or $3,000 left) and copper's cap on blend screens
  (``_screen_share_ok``: a quarter of the money spent so far plus $2,500) are gone, with every other money gate of the
  engine (twin/round6.py ``GATES_REMOVED``). Round 5 named that cap as the likely cause of copper's stretches with
  free capacity and nothing started.
* **Why nothing new was proposed** is counted (``counts``: ``new_none_free``, ``new_none_eligible``, ``new_low_ei``),
  so that an idle stretch that remains can be explained.
* **A large pool** (the HPC stream at scale). The network's value of a new design costs a pass through every node's
  GP for every candidate and sample, so it is computed for at most ``N_NET`` candidates a decision. When more are
  free, the pool is first cut with the screen and proxy the funnel uses and round 3's networks already use as their
  prior before they have data (``policies.Tiered.passes`` and ``proxy``, from the open-CALPHAD result): the best
  ``N_NET - N_RAND`` among those that pass, and ``N_RAND`` drawn at random from the rest so the network is not
  confined to the proxy's taste. With ``N_NET`` free candidates or fewer (round 5's pool) nothing is cut, and the
  policy is round 3's.
* The simulation feature of a design is looked up in an index (round 3 scanned the whole list per design).
* **Speed, the same policy.** A profile of an automated-lab BOFN run (300 days) put 66 % of its time in valuing new
  designs, and most of that in the atomize node's search over 64 settings per candidate (``atomizer_settings``):
  rebuilding each trial's features from the whole design, and one GP prediction per candidate. Round 6 builds a
  composition's features once and encodes only the three settings that change (the same numbers as
  ``Space.encode``: a test checks it), and ``_p_powder`` predicts the trials of ``PP_CHUNK`` candidates in one call
  (the same draws in the same order; a batched prediction can differ from 64 single ones in the last bit).
* **Batched GP predictions** (Sterling, PR 427, 2026-11-28: "Predict in 64-point calls ... It changes last digits,
  and I accept that. Make it round 6's default"). Every node of these policies predicts at most ``PREDICT_CHUNK`` (64)
  points per posterior call (``gp.Node.chunk``). gpytorch computes the joint predictive covariance of all the points
  in a call, of which the policies use the diagonal: the atomize search's calls over 16 candidates x 64 settings
  (1,024 points), the network's draws over up to 384 candidates, in 24 sample batches. In 64-point calls that work
  is M x 64 instead of M x M. The results are the same up to the last bits (a point's prediction depends on what
  else is in its call), so the rows, the GP check's reference and the timings are made with it. Rounds 2-5's nodes
  have no ``chunk`` and compute what they did.
"""
from __future__ import annotations

import math

import numpy as np

from twin import policies as P1
from twin.opt import net3 as N3
from twin.opt import policies2 as P2
from twin.opt import policies3 as P3


class _Trials:
    """A design's 64 trial settings, each built as a dict only when it is asked for."""
    __slots__ = ("design", "names", "V")

    def __init__(self, design, names, V):
        self.design, self.names, self.V = design, names, V

    def __len__(self):
        return len(self.V)

    def __getitem__(self, i):
        d = dict(self.design)
        if i:
            for j, n in enumerate(self.names):
                d[n] = float(self.V[i, j])
        return d


class _Six:
    N_NET = 384
    N_RAND = 96
    PREDICT_CHUNK = 64                               # points per GP posterior call (twin/opt/gp.py ``Node.predict``)

    def __init__(self, key, seed=0, crucible=None):
        super().__init__(key, seed, crucible)
        for nodes in self.nodes.values():
            for nd in nodes:
                nd.chunk = self.PREDICT_CHUNK
        self._pre = np.random.default_rng(seed * 131 + (5 if self.al else 6))
        self._px = {}
        self._six, self._six_key, self._sf = {}, None, {}
        self._pre_n = 0
        for k in ("new_calls", "new_offered", "new_none_free", "new_none_eligible", "new_low_ei", "prescreened"):
            self.counts[k] = 0

    # ------------------------------------------------------------------------------------------ round 6f: think
    def _think_charge(self, what):
        """Round 6f (``think``): a decision's computing time on the reference machine, from its nodes' sizes."""
        led = getattr(self, "think", None)
        if led is not None:
            from twin.opt import think6
            sizes = [nd.n for nodes in self.nodes.values() for nd in nodes if nd.ready()]
            fam = "pkgfn3" if self.acq == "kg" else "bofn3"
            think6.charge(led, "acq", think6.net_acq_s(fam, self.key, sizes, what))

    def _candidates(self, v, P):
        out = super()._candidates(v, P)
        self._think_charge("all")
        return out

    def _refresh_new(self, v, P):
        out = super()._refresh_new(v, P)
        self._think_charge("new")
        return out

    # ------------------------------------------------------------------------------------------ no money rules
    def can_start_new(self, v):
        return True

    def _screen_share_ok(self, v):
        return True

    # ------------------------------------------------------------------------------------------ speed
    PP_CHUNK = 16                                    # candidates whose 64 trial settings are predicted in one call

    def _trials(self, design):
        """policies2's 64 trial settings for a design (itself, then 63 random draws of the atomizer's three settings,
        drawn in the same order), and their encodings as ``Space.encode`` makes them.

        The same numbers as drawing and converting one at a time, faster: the 189 draws in one call (numpy's
        generator gives the same values, in the same order, and ends in the same state), a linear setting's
        conversions as array arithmetic (the same IEEE operations, one element at a time), a logarithmic one's
        with ``math`` one at a time as ``Var`` does, and a trial's dict built only when it is asked for (one of the
        64 is). ``test_trials_are_the_unvectorized_trials`` checks it byte for byte against the loop it replaced."""
        pv = self.space.process[:3]
        R = self.gen.random(63 * len(pv)).reshape(63, len(pv))
        V = np.empty((64, len(pv)))
        for j, var in enumerate(pv):
            u = np.clip(R[:, j], 0.0, 1.0)
            if var.log:
                a, b = math.log(var.lo), math.log(var.hi) - math.log(var.lo)
                V[1:, j] = [math.exp(a + x * b) for x in u]
            else:
                V[1:, j] = var.lo + u * (var.hi - var.lo)
        names = [var.name for var in pv]
        U = np.empty_like(V)
        for j, var in enumerate(pv):
            V[0, j] = design[var.name]
            if var.log:
                a, b = math.log(var.lo), math.log(var.hi) - math.log(var.lo)
                U[:, j] = [(math.log(x) - a) / b for x in V[:, j].tolist()]
            else:
                U[:, j] = (V[:, j] - var.lo) / (var.hi - var.lo)
        return _Trials(design, names, V), np.clip(U, 0, 1)

    def _atom_rows(self, v, did, U):
        """``atom_x`` for one composition at several settings: the composition's and the simulation's features
        (the same for every trial) beside each trial's three settings."""
        base = np.concatenate([P2._feat_comp(self.space, v["designs"][did]), self.sim_of(v, did)])
        return np.hstack([np.broadcast_to(base, (len(U), len(base))), U])

    def atomizer_settings(self, v, did, design):
        """policies2's search: the atomize node's best of 64 settings for this composition (mean + half a standard
        deviation), with the features built once. With round 6g's ``atomstd`` on aluminum: the atomizer's standard
        settings, unless another of the 64 is better with confidence (``_std_pick``)."""
        std = self.atom_std and self.al
        if std:
            design = self._std_settings(design)
        if not self.ready("atomize") or self.sim_of(v, did) is None:
            return design
        trial, U = self._trials(design)
        mu, sd = self.nodes["atomize"][0].predict(self._atom_rows(v, did, U))
        if std:
            return trial[self._std_pick(mu, sd)]
        return trial[int(np.argmax(mu + 0.5 * sd))]

    # ------------------------------------------------------------------------------------------ round 6g: atomstd
    def _std_settings(self, design):
        """The design with the atomizer's standard settings (``proc0``: the heuristic's and the expert's)."""
        d = dict(design)
        for var in self.space.process[:3]:
            d[var.name] = self.proc0[var.name]
        return d

    @staticmethod
    def _std_pick(mu, sd):
        """Round 6g's ``atomstd``: trial 0, the standard settings, unless another trial's pessimistic in-cut yield
        (its mean less one standard deviation) beats the standard settings' expected one."""
        mu, sd = np.asarray(mu, float), np.asarray(sd, float)
        lcb = mu - sd
        j = int(np.argmax(lcb))
        return j if j != 0 and lcb[j] > mu[0] else 0

    def _p_powder(self, v, dids):
        """net3's chance of usable powder, with the 64 trial settings of ``PP_CHUNK`` candidates predicted at once."""
        if not self.ready("atomize"):
            return np.ones(len(dids))
        if any(self.sim_of(v, d) is None for d in dids):
            return super()._p_powder(v, dids)
        from scipy.stats import norm
        std = self.atom_std and self.al
        node = self.nodes["atomize"][0]
        X = []
        for i0 in range(0, len(dids), self.PP_CHUNK):
            part = dids[i0:i0 + self.PP_CHUNK]
            trials, rows = [], []
            for d in part:
                des = dict(v["design_inputs"][d])
                trial, U = self._trials(self._std_settings(des) if std else des)
                trials.append(trial)
                rows.append(self._atom_rows(v, d, U))
            mu, sd = node.predict(np.vstack(rows))
            if std:
                M, SD = mu.reshape(len(part), 64), sd.reshape(len(part), 64)
                picks = [self._std_pick(M[i], SD[i]) for i in range(len(part))]
            else:
                picks = np.argmax((mu + 0.5 * sd).reshape(len(part), 64), axis=1)
            for d, trial, j in zip(part, trials, picks):
                X.append(self.atom_x(v, d, trial[int(j)]))
        m, sd = node.predict(np.array(X))
        return norm.cdf((m - self._powder_need(v)) / np.maximum(sd, 1e-6))

    # ------------------------------------------------------------------------------------------ a large pool
    def sim_of(self, v, did):
        """The open calculation's features for design ``did``: the result filed under that id, else (stage 0, PR 606,
        2026-12-31) the result for the same composition on the lab's 0.001 wt% grid, from the view's results or from
        the planner's memory of the results it chose its designs by (``admitted``).

        Round 6's engine keyed a design by its composition alone, so the lot the planner made of a pool design had the
        pool design's id, and the engine kept that design's result visible after the stream's pool moved on
        (``Twin6._keep_visible``). Round 8's engine (``a7.lots``: a design keyed by composition and settings;
        ``a7.ids``: the lab's designs numbered apart from the stream's) gives the lot a new lab id, which
        ``_keep_visible`` doesn't recognize as a stream candidate, so the result was neither filed under the lab's id
        nor kept, and the pool's eviction (8,192 designs) dropped it. ``_cands_al`` then skipped every lot, and stage
        0's ``pkgfn3_ga`` printed nothing after its start (stage0/faults/faults_s0.md, fault 1). The open node is a
        function of the composition alone (``bo7``, ``calphad7``), and ``bofn7.calphad`` already reads it by
        composition. On round 6's engine both fallbacks find nothing the id lookup missed."""
        sims = v["sims"]
        key = (len(sims), v.get("sims_rev"), id(sims))
        if key != self._six_key:
            idx, kind = {}, self.sim_kind
            for s in reversed(sims):                 # the first in the list wins, as in round 3's scan
                if s["kind"] == kind:
                    idx[s["design"]] = s["out"]
            self._six, self._six_key = idx, key
            self.__dict__.pop("_six_comp", None)     # the composition index, rebuilt on the next miss
            if len(self._sf) > 8 * len(idx) + 4096:
                self._sf = {}
        f = self._sf.get(did)
        if f is not None:
            return f
        o = self._six.get(did)
        if o is None:
            o = self._sim_by_comp(v, did)
        if o is None:
            f = self._feat_by_comp(v, did)
            if f is not None:
                self._sf[did] = f
            return f
        f = (np.array([min(1.3 * o["kou_K"] / 500, 2), (o["liquidus_C"] - 600) / 300]) if self.al else
             np.array([o["freezing_range_K"] / 200, o["beta_900"], o["kappa_700"] * 5,
                       (o["liquidus_C"] - 1000) / 300]))
        self._sf[did] = f
        return f

    def _comp_key(self, comp):
        return tuple(round(float(comp.get(e, 0.0)), 3) for e in self.space.elements)

    def _sim_by_comp(self, v, did):
        """``sim_of``'s fallback: the open result for ``did``'s composition from the view's results (an index built
        once per state of ``v["sims"]``, over the results ``sim_of`` reads, the first in the list winning, leaving out
        a result whose design the view no longer holds), else from the planner's memory (``admitted``), else None."""
        designs = v["designs"]
        if did not in designs:
            return None
        k = self._comp_key(designs[did])
        cidx = self.__dict__.get("_six_comp")
        if cidx is None:
            cidx, kind = {}, self.sim_kind
            for s in reversed(v["sims"]):
                if s["kind"] == kind and s["design"] in designs:
                    cidx[self._comp_key(designs[s["design"]])] = s["out"]
            self._six_comp = cidx
        o = cidx.get(k)
        if o is None:
            o = self.__dict__.get("_sim_mem", {}).get(k)
        return o

    def admitted(self, a):
        """Stage 0 (PR 606, 2026-12-31): remember the open result of the design a new powder or DED screen was chosen
        by (``_did``), keyed by its composition, so that the lab's own design made from it finds it after the stream
        drops it (``sim_of``). The planner's own result, read when it chose the design; nothing else. If the result has
        already left the view, the features ``sim_of`` cached for the design when it was read are remembered instead."""
        did, d = a.get("_did"), a.get("design")
        if did is not None and isinstance(d, dict) and a.get("kind") in ("powder", "blend_ded"):
            k = self._comp_key(d)
            o = self._six.get(did)
            if o is not None:
                self.__dict__.setdefault("_sim_mem", {}).setdefault(k, o)
            else:
                # the design was chosen by the features ``sim_of`` cached while its result was still in the view, and
                # the stream has since dropped the result (the independent review, 2026-12-31: the automated check
                # run's one lot never offered from day 123): remember those features instead
                f = self._sf.get(did)
                if f is not None:
                    self.__dict__.setdefault("_sf_mem", {}).setdefault(k, f)
        return super().admitted(a)

    def _feat_by_comp(self, v, did):
        """``sim_of``'s last fallback: the features remembered for ``did``'s composition (``admitted``), else None."""
        mem = self.__dict__.get("_sf_mem")
        if not mem or did not in v["designs"]:
            return None
        return mem.get(self._comp_key(v["designs"][did]))

    def _prescreen(self, v, free):
        px = self._px
        ok, pr = np.zeros(len(free), bool), np.zeros(len(free))
        for j, s in enumerate(free):
            d = s["design"]
            r = px.get(d)
            if r is None:
                comp = v["designs"][d]
                r = px[d] = (bool(P1.Tiered.passes(self, s["out"], comp)), float(P1.Tiered.proxy(self, comp, s["out"])))
            ok[j], pr[j] = r
        if len(px) > 4 * len(free) + 4096:
            self._px = {s["design"]: px[s["design"]] for s in free}
        order = np.lexsort((-pr, ~ok))               # those that pass first, then by the proxy
        n_top = self.N_NET - self.N_RAND
        rest = order[n_top:]
        rnd = self._pre.choice(rest, size=min(self.N_RAND, len(rest)), replace=False) if len(rest) else []
        return {free[int(j)]["design"] for j in list(order[:n_top]) + list(rnd)}

    def _cands_new(self, v, P, pi, best_kb):
        self.counts["new_calls"] += 1
        sims, kind = v["sims"], self.sim_kind
        used = {L["design"] for L in v["lots"].values()} | {D["design"] for D in v["deposits"].values()}
        pend_d = {k[1] for k, kinds in P.items() if k[0] == "design" and kinds & {"powder", "blend_ded"}}
        free = [s for s in sims if s["kind"] == kind and s["design"] not in self.started and s["design"] not in used
                and s["design"] not in pend_d]
        n_free = len(free)
        if n_free > self.N_NET:
            keep = self._prescreen(v, free)
            drop = {s["design"] for s in free} - keep
            self._pre_n += 1
            v = dict(v, sims=[s for s in sims if s["design"] not in drop], sims_rev=("pre", self._pre_n))
            self.counts["prescreened"] += 1
        out = super()._cands_new(v, P, pi, best_kb)
        if out:
            self.counts["new_offered"] += len(out)
        elif n_free == 0:
            self.counts["new_none_free"] += 1
        elif self._n_eligible == 0:
            self.counts["new_none_eligible"] += 1    # every free candidate is within D_TAKEN of a design started
        else:
            self.counts["new_low_ei"] += 1           # none reaches MIN_NEW_EI
        return out


class Net6(_Six, N3.Net3):
    name = "bofn3"


class PKGFN6(_Six, N3.PKGFN3):
    name = "pkgfn3"
    acq = "kg"


class _Cap:
    """For a check only (out/twin6/checks/copper_idle.py), never the grid: round 6's policy with round 5's cap on
    copper's blend screens put back, so that what the cap does can be told apart from what the rest of round 6 does.
    A call the cap refuses is counted as ``new_capped``. (The check's rows made at d865668 count such a call as
    ``new_low_ei``: net3 returns before it counts the eligible candidates, so net6 read the last call's count.)"""

    def __init__(self, key, seed=0, crucible=None):
        super().__init__(key, seed, crucible)
        self.counts["new_capped"] = 0

    def _screen_share_ok(self, v):
        return N3.Net3._screen_share_ok(self, v)

    def _cands_new(self, v, P, pi, best_kb):
        if not N3.Net3._screen_share_ok(self, v):
            self.counts["new_calls"] += 1
            self.counts["new_capped"] += 1
            return []
        return super()._cands_new(v, P, pi, best_kb)


class Net6Cap(_Cap, Net6):
    name = "bofn3cap"


class PKGFN6Cap(_Cap, PKGFN6):
    name = "pkgfn3cap"
    acq = "kg"


VARIANTS = {"bofn3": (Net6, "ei", "time"), "bofn3_usd": (Net6, "ei", "usd"),
            "pkgfn3": (PKGFN6, "kg", "time"), "pkgfn3_usd": (PKGFN6, "kg", "usd"),
            "bofn3cap": (Net6Cap, "ei", "time"), "pkgfn3cap": (PKGFN6Cap, "kg", "time")}


def make6(name, key, seed, crucible=None):
    """A round-6 policy by name: the network policies without money rules; every other policy is round 3's (their
    one money rule, ``can_start_new``, never binds: the engine reports no limit)."""
    if name in VARIANTS:
        cls, acq, den = VARIANTS[name]
        p = cls(key, seed, crucible)
        p.name, p.acq, p.denom = name, acq, den
        return p
    return P3.make3(name, key, seed, crucible)
