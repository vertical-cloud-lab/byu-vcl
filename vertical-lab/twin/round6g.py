"""Round 6g (Sterling, PR 427, 2026-12-18): why the automated and conventional labs tie on aluminum, and the fixes.

Two switches (``opts['r6g']``; run ids ``r6g_...``), both fixes to the network policies (BOFN, pKGFN): ``keepsim``, a
bookkeeping fix, and ``atomstd``, how they set the atomizer on aluminum. Both off, the run is round 6c's, row for row.
Neither touches the heuristic, the funnel or the conventional planner.

``keepsim``. Round 5's stream promised that "every candidate the policies make, build or test stays visible", and round
6 keeps a started design's open-CALPHAD result (``Twin6._keep_visible``). It missed two cases, both found on PR 427
(notes 18.2):

* a candidate a policy chose from the stream but that waited to be admitted (the conventional lab's atomizer is run by
  people, so a network policy's new powders queue for days) could be dropped from memory first (the stream forgets an
  unstarted candidate a day after it leaves the visible pool). When it was admitted, its composition came back as a
  new design id that no stream batch holds, so ``_keep_visible`` took it for the policy's own design and kept no
  simulation. The policy's print step needs the simulation (``Net3._cands_al``), so the lot was never printed, and its
  data were left out of the atomize and print nodes (``BOFN.datasets``). On aluminum the conventional lab's BOFN and
  pKGFN printed 20-22 % of the designs they made powder of in two years (the heuristic 94 %). Fixed by restoring the
  candidate under the id the policy chose it by (``a['_did']``) before it is submitted;
* the reference alloys a model-based policy starts from (``Base2.reference_seeds``) are not stream candidates, so they
  had no open-CALPHAD result at all, and the network policies never printed them either. The lab always has the open
  database's result for a composition it makes (``Campaign.believed_liquidus`` sets the melt by it), so a design a
  network policy (``uses_network``) starts gets that result, as the stream would have given it.

Neither touches the heuristic or the funnel (``fast``): their actions carry no ``_did`` when submitted and they are not
network policies, so their rows are round 6c's (``tests/test_round6g.py``).

``atomstd`` (notes 18.3). The aluminum network's atomize node chose each new composition's atomizer settings as the
best of 64 (the composition's own and 63 random) by its mean in-cut yield plus half a standard deviation, and counted
powder as usable at 3 % of the charge in the 20-63 um cut. A print needs 30 g, 9.5 % of a two-run lot (2 x 158 g in the
standard crucible). The node can't predict yield (cross-validated R^2 -0.20 on 115 lots, pKGFN seed 0, day 400), so
the optimistic pick went to unexplored, extreme settings: in the conventional lab's pKGFN (seed 0, keepsim on) 64 of
its first 80 aluminum lots had under 30 g in the cut (median 9.6 g; 66-80 % of the charge was collected, 1.5-3.8 % in
the cut) and 15 were printed, while the heuristic and the expert, at the standard settings, print 95 %. On the
attended shared atomizer, the conventional lab's binding step, that wasted most of the networks' runs. With
``atomstd`` an aluminum network keeps the standard settings (``proc0``, the heuristic's) unless another trial's
pessimistic yield (mean less one standard deviation) beats the standard settings' expected yield, and counts powder as
usable at what a print needs (``Net3._powder_need``). It draws the same 63 random trials, so only the choice differs.
Copper's networks screen with blended powder and are unchanged.
"""
from __future__ import annotations

from twin import round6c as R6C

R6G = ("keepsim", "atomstd")
HUMAN6G = {"expert"}                  # round 5's HUMAN_POLICIES, plus the conventional planner (twin/opt/expert6.py)

NOTES6G = dict(
    t="Round 6g (PR 427, 2026-12-18): keepsim, a design a network policy starts keeps its open-CALPHAD result, also "
      "when the stream had dropped it while it waited for the atomizer (restored under the id the policy chose it by) "
      "and when it is a reference alloy the policy seeded with (notes 18.2); atomstd, an aluminum network keeps the "
      "atomizer's standard settings unless its atomize node is confident of better ones, and counts powder as usable "
      "at what a print needs, 30 g (notes 18.3).")


def r6g_of(opts) -> dict:
    """The run's round 6g switches: {} (none on) for a run without ``opts['r6g']``; all on for ``True``; or a dict
    naming the ones off."""
    v = (opts or {}).get("r6g")
    if not v:
        return {}
    if v is True:
        return {k: True for k in R6G}
    if isinstance(v, dict):
        bad = sorted(set(v) - set(R6G))
        if bad:
            raise ValueError(f"r6g: unknown switches {bad}")
        return {k: bool(v.get(k, True)) for k in R6G}
    raise ValueError(f"r6g: {v!r}")


def _starts_design(a) -> bool:
    kind = a.get("kind")
    return (kind == "powder" and not a.get("into")) or kind == "blend_ded"


class Twin6g(R6C.Twin6c):
    """Round 6c with round 6g's switches (``R6G``)."""

    def __init__(self, specs: dict, policies: dict, plan="parallel", seed=0, horizon_days=1826,
                 scenario="historical", opts=None, pol_names=None):
        super().__init__(specs, policies, plan=plan, seed=seed, horizon_days=horizon_days, scenario=scenario,
                         opts=opts, pol_names=pol_names)
        self.r6g = r6g_of(opts)
        self._r6g_n = {k: dict(restored=0, restored_admitted=0, opened=0) for k in self.campaigns}
        # the conventional planner (twin/opt/expert6.py) is a person's choice in either lab, like the heuristic: its
        # compositions are chosen at the lab's meeting, and it runs its CALPHAD screen on the open databases
        names = pol_names or {k: getattr(policies[k], "name", "") for k in specs}
        for k, c in self.campaigns.items():
            if names.get(k) in HUMAN6G:
                self.dec.modes[k] = "human"
            inner = getattr(c.policy, "inner", c.policy)
            if self.r6g.get("atomstd") and getattr(inner, "uses_network", False) and hasattr(inner, "atom_std"):
                inner.atom_std = True                  # the aluminum network's atomizer settings (atomstd)
            if hasattr(inner, "bind"):
                inner.bind(self.dec.window(k), c.truth.sim_open)
                for o, e in (("xbatch", "batch"), ("xdecide", "decide_h")):     # its sensitivities
                    if (opts or {}).get(o) is not None:
                        inner.E[e] = type(inner.E[e])((opts or {})[o])

    # ------------------------------------------------------------------------------------------ keepsim
    def _submit_acts(self, k, c, D, acts, now):
        back = []
        if self.r6g.get("keepsim"):
            for a in acts:
                did = self._restore_chosen(k, c, a)
                if did is not None:
                    back.append(did)
        super()._submit_acts(k, c, D, acts, now)
        for did in back:                             # turned away: dropped again, as before (nothing started on it)
            if did in c._refs:
                self._r6g_n[k]["restored_admitted"] += 1
            elif did not in self.stream[k]["live"]:
                c._forget(did)

    def _restore_chosen(self, k, c, a):
        """A stream candidate the policy chose (``a['_did']``) and the stream has since dropped from memory: back
        under its own id, so the admitted design is the one the policy chose, with its simulation."""
        did = a.get("_did")
        if did is None or not _starts_design(a) or did in c.designs:
            return None
        d = a.get("design")
        if not isinstance(d, dict):
            return None
        key = tuple(sorted({e: round(d.get(e, 0.0), 3) for e in c.space.elements}.items()))
        if key in c._dindex:                         # this composition is a design under another id already
            return None
        rec = c._restore(did)
        if rec is None:
            return None
        if rec["key"] != key:                        # not the composition the policy chose it as: leave it dropped
            c._forget(did)
            return None
        self._r6g_n[k]["restored"] += 1
        return did

    def _keep_visible(self, k, c, a, g):
        super()._keep_visible(k, c, a, g)
        if not self.r6g.get("keepsim") or not _starts_design(a) or not getattr(c.policy, "uses_network", False):
            return
        d = a.get("design")
        if not isinstance(d, dict):
            return
        did = c.design_id(d)
        node = self.hpc["node"]
        if did in self.stream[k]["live"] or any(s["design"] == did and s["kind"] == node for s in c.sims):
            return
        proc = {v.name: d[v.name] for v in c.space.process if v.name in d}
        rec = dict(kind=node, design=did, proc=proc, out=c.truth.sim_open(c.designs[did]["composition"]), t=g,
                   stream=True, kept=True, opened=True)
        c.sims.append(rec)
        self.stream[k]["live"][did] = rec
        self._r6g_n[k]["opened"] += 1

    def report6(self) -> dict:
        r = super().report6()
        r["r6g"] = dict(switches=self.r6g, note=NOTES6G["t"], keepsim={k: dict(v) for k, v in self._r6g_n.items()})
        ex = {}
        for k, c in self.campaigns.items():
            inner = getattr(c.policy, "inner", c.policy)
            if hasattr(inner, "bind"):
                cn = dict(inner.counts)
                w = cn.pop("waits_h")
                cn.update(decide_h=round(cn["decide_h"], 2), batches=len(w),
                          wait_h_median=(sorted(w)[len(w) // 2] if w else None), mode=self.dec.modes.get(k),
                          params={kk: vv for kk, vv in inner.E.items() if kk != "source"})
                ex[k] = cn
        if ex:
            r["r6g"]["expert"] = ex
        return r
