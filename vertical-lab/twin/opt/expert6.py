"""Round 6g: the conventional planner, modeled on how alloy-development groups choose compositions (PR 427, 2026-12-18).

Sterling asked whether round 6's rule-based picker (``heuristic``: reference alloys, then one or two elements at a time
up or down from the best alloy measured, a fresh mutation whenever the atomizer frees up) is the right stand-in for a
conventional lab, and whether it pays for the time a researcher takes to decide. It doesn't: it starts a new
composition the moment a slot opens, without anyone choosing it, so in the automated lab it feeds a robot cell no group
of people could feed. ``expert`` is what an alloy-development group does instead (sources in notes 18.4):

* **known systems first.** The campaign's reference alloys (``REF_ALLOYS``, the ones every model-based policy starts
  from), each the base of its own family;
* **one factor at a time around the best alloy so far.** Each element in the base up or down one step (``step``, a
  share of the element's range), then the additions the known systems use, then the rest; the best tested alloy becomes
  the new base (coordinate ascent). When a base's moves run out without a better alloy, the step halves (``refine``);
  at the smallest step the group moves to the next known system; with none left, two factors at once (a small
  factorial around the base);
* **a CALPHAD screen while deciding.** Every candidate is run on the open databases (the lab always has those:
  ``Campaign.believed_liquidus``) and dropped if it fails the hot-cracking and mineral gates the funnel uses
  (``Tiered.passes``: Kou's index and the liquidus from the open-CALPHAD result, FLAIME's mineral burden). Nothing reads
  the truth's coefficients;
* **batches at the group meeting, after the deciding is done.** New compositions are chosen at the lab's decision
  meeting (round 5's ``DECISIONS``: the Friday meeting, or Monday every other week in ``dec_slow``; with no meetings,
  ``dec_none``, whenever the last batch has been released), at most ``batch`` at a time and never more than ``batch``
  chosen but not yet started. They are released when a researcher has spent ``decide_h`` working hours on each
  (reading, the CALPHAD runs, planning the charge and the build), in working hours (``WORK``) after the meeting.

The routine steps after a powder exists (prints, tests) are the heuristic's (``Base2.advance2``), at the lab's review
windows as before. Everything is simulated; the numbers are stand-ins with their sources in ``EXPERT['source']``.
"""
from __future__ import annotations

import math

import numpy as np

from twin import policies as P1
from twin import spaces as SP
from twin.opt import policies2 as P2
from twin.opt import policies3 as P3

H = 24.0

EXPERT = dict(
    batch=4,              # new compositions one meeting chooses (and the most chosen but not yet started)
    decide_h=4.0,         # a researcher's working hours per new composition: reading, CALPHAD, the charge, the build
    step=0.2,             # one factor's step, as a share of the element's range in the design space
    step_min=0.05,        # the smallest step before the group moves to the next known system
    source="stand-ins (notes 18.4): batch, a 2^(3-1) fractional factorial's four runs or four one-factor variants a "
           "week; decide_h, half a working day per composition for the literature, the CALPHAD runs and the charge "
           "and build plan; step, one fifth of each element's range (Mg 1 wt%, Si 2.4 wt%, Zr 0.2 wt%)",
)
WORK = dict(days=(0, 1, 2, 3, 4), start_h=9.0, end_h=17.0)     # Monday to Friday, 9:00-17:00; day 0 is a Monday


def work_after(t_h: float, hours: float) -> float:
    """The hour at which ``hours`` of working time, started at ``t_h``, are done."""
    t, left = float(t_h), float(hours)
    for _ in range(10000):
        if left <= 1e-9:
            return t
        day = int(t // H)
        h = t - day * H
        if day % 7 not in WORK["days"] or h >= WORK["end_h"]:
            t = (day + 1) * H + WORK["start_h"]
            continue
        if h < WORK["start_h"]:
            t = day * H + WORK["start_h"]
            continue
        dt = min(left, WORK["end_h"] - h)
        t += dt
        left -= dt
    return t


def last_meeting(now_h: float, m: dict) -> float | None:
    """The latest meeting of window ``m`` (round 5's ``dict(h, days, every_w)``) at or before ``now_h``."""
    every = int(m.get("every_w", 1))
    day = int(now_h // H)
    for d in range(day, max(day - 7 * every - 8, -1), -1):
        if d % 7 in m["days"] and (every <= 1 or (d // 7) % every == 0):
            t = d * H + m["h"]
            if t <= now_h + 1e-9:
                return t
    return None


class Expert(P2.Heuristic):
    """An alloy-development group's planner: known systems, one factor at a time, a CALPHAD screen, batches chosen at
    the decision meeting and released once a researcher has decided them."""
    name = "expert"

    def __init__(self, key, seed=0, crucible=None):
        super().__init__(key, seed, crucible)
        self.E = dict(EXPERT)
        self.window = None            # the lab's meeting window (round 5's Decide), bound by the twin (``bind``)
        self.calphad = None           # composition -> the open-CALPHAD result, bound by the twin
        self.queue = []               # chosen, waiting for the deciding to be done: (release_h, action)
        self.unstarted = set()        # chosen and released, not yet admitted (keys)
        self.tried = set()            # every composition chosen (keys)
        self.base = self.base_key = None
        self.base_u = -math.inf
        self.best_u = 0.0             # the best utility measured so far: a new base only when something beats it
        self.moves = []
        self.step = self.E["step"]
        self.families = None
        self.met_h = None             # the last meeting a batch was chosen at
        self.counts = dict(meetings=0, chosen=0, screened_out=0, decide_h=0.0, bases=0, refines=0, families=0,
                           pairs=0, waits_h=[])

    _bound = False

    def bind(self, window, calphad):
        self.window, self.calphad, self._bound = window, calphad, True

    # ---------------------------------------------------------------- the composition's key, as the campaign's
    def _key(self, d):
        return tuple(sorted({e: round(d.get(e, 0.0), 3) for e in self.space.elements}.items()))

    def _comp(self, d):
        return self.space.composition({e: round(d.get(e, 0.0), 3) for e in self.space.elements})

    def _ok(self, d):
        """The CALPHAD screen on the open databases and the mineral gates (the funnel's ``passes``)."""
        if self.calphad is None:
            return True
        comp = self._comp(d)
        return bool(P1.Tiered.passes(self, self.calphad(comp), comp))

    # ---------------------------------------------------------------- the families: known systems
    def _family_bases(self):
        out = []
        for r in REF_ALLOYS(self.key):
            d = {e: r.get(e, 0.0) for e in self.space.elements}
            d.update(self.proc0)
            out.append(self.space.repair(d))
        return out

    def _set_base(self, d, u, did=None):
        self.base = {k: d[k] for k in d}
        for k, x in self.proc0.items():       # the group keeps its standard settings for a new composition
            self.base.setdefault(k, x)
        self.base_key, self.base_u = self._key(d), u
        self.moves = self._moves()
        self.counts["bases"] += 1

    def _moves(self):
        """One factor at a time: the base's own elements up and down, then the known systems' additions, then the
        rest of the space's elements, each up."""
        els = self.space.elements
        u0 = self.space.encode(self.base)
        known = {e for r in REF_ALLOYS(self.key) for e in r}
        present = [j for j, e in enumerate(els) if u0[j] > 1e-9]
        add_k = [j for j, e in enumerate(els) if u0[j] <= 1e-9 and e in known]
        add_o = [j for j, e in enumerate(els) if u0[j] <= 1e-9 and e not in known]
        out = []
        for j in present:
            out += [(j, 1), (j, -1)]
        out += [(j, 1) for j in add_k] + [(j, 1) for j in add_o]
        return out

    def _move(self, js):
        u = self.space.encode(self.base)
        for j, s in js:
            u[j] = float(np.clip(u[j] + s * self.step, 0.0, 1.0))
        d = self.space.decode(u)
        if self.space.check(d):
            return None
        d.update({k: self.base[k] for k in self.proc0 if k in self.base})
        return d

    def _next(self):
        """The next candidate: the base's next one-factor move; when they run out, a smaller step, then the next known
        system, then two factors at once."""
        for _ in range(400):
            if self.moves:
                js = [self.moves.pop(0)]
            elif self.step / 2.0 >= self.E["step_min"] - 1e-12:
                self.step /= 2.0
                self.moves = self._moves()
                self.counts["refines"] += 1
                continue
            elif self.families:
                self.step = self.E["step"]
                self._set_base(self.families.pop(0), -math.inf)
                self.counts["families"] += 1
                continue
            else:                                    # a small factorial: two of the base's factors at once
                els = len(self.space.elements)
                j1, j2 = self.gen.choice(els, size=2, replace=False)
                js = [(int(j1), int(self.gen.choice([-1, 1]))), (int(j2), int(self.gen.choice([-1, 1])))]
                self.counts["pairs"] += 1
            d = self._move(js)
            if d is None:
                continue
            k = self._key(d)
            if k in self.tried:
                continue
            if not self._ok(d):
                self.tried.add(k)
                self.counts["screened_out"] += 1
                continue
            return d
        return None

    # ---------------------------------------------------------------- deciding
    def _meeting_due(self, now):
        """The meeting a new batch is chosen at (its hour), or None: the lab's latest meeting not yet used; with no
        meetings, now, once the last batch has been released."""
        m = (self.window or {}).get("meeting") if self.window else None
        if m is None:
            return now if not self.queue else None
        t = last_meeting(now, m)
        if t is None or (self.met_h is not None and t <= self.met_h + 1e-9):
            return None
        return t

    def _choose(self, v, t_m):
        self.met_h = t_m
        self.counts["meetings"] += 1
        if self.base is None:                        # the first meeting: the known systems themselves
            fams = self._family_bases()
            self.families = fams[1:]
            self._set_base(fams[0], -math.inf)
            picks = [dict(d) for d in fams if self._key(d) not in self.tried]
        else:
            obs = sorted(self.observed(v), key=lambda r: -r[1])
            if obs and obs[0][1] > self.best_u + 1e-12:    # a better alloy than any so far: the next base
                did, u = obs[0]
                self.best_u = u
                self.step = self.E["step"]
                self._set_base(dict(v["design_inputs"][did]), u, did)
            picks = []
        n = max(0, self.E["batch"] - len(self.unstarted) - len(self.queue))
        out = []
        for d in picks:
            if len(out) >= max(n, len(picks)):
                break
            out.append(d)
        while len(out) < n:
            d = self._next()
            if d is None:
                break
            out.append(d)
        if not out:
            return
        hrs = self.E["decide_h"] * len(out)
        t_r = work_after(t_m, hrs)
        self.counts["decide_h"] += hrs
        self.counts["waits_h"].append(round(t_r - t_m, 2))
        for d in out:
            k = self._key(d)
            self.tried.add(k)
            a = self.powder_action(d, v=v)
            a["_expert"] = k
            self.queue.append((t_r, a))
            self.counts["chosen"] += 1

    def propose(self, v, n):
        if not self._bound:
            raise RuntimeError("the expert planner runs in round 6g's twin (opts r6g), which binds its meeting window "
                               "and its CALPHAD model")
        if not hasattr(self, "noise_mode"):        # stage 0: the noise mode, read once and kept (bo7's rule), so
            from twin.opt import noisefix606 as NF  # ``observed`` judges crack-free as the lab's pass does
            self.noise_mode = NF.MODE
        self.advance2(v)
        acts = self.take(n)
        now = v["now_h"]
        t_m = self._meeting_due(now)
        if t_m is not None:
            self._choose(v, t_m)
        while self.queue and self.queue[0][0] <= now + 1e-9 and len(acts) < n:
            _, a = self.queue.pop(0)
            self.unstarted.add(a["_expert"])
            acts.append(a)
        return acts[:n]

    def admitted_new(self, a):
        k = a.get("_expert")
        if k is not None:
            self.unstarted.discard(k)


def REF_ALLOYS(key):
    return P2.REF_ALLOYS[key]


class AsyncExpert(P3.Async):
    """Round 3's asynchronous wrapper, telling the planner which of its compositions were started."""

    def admitted(self, a):
        self.inner.admitted_new(a)

    def rejected(self, a, why):
        super().rejected(a, why)
        if why not in ("capacity", "plan"):          # dropped for good: no longer waiting to start
            self.inner.unstarted.discard(a.get("_expert"))


POLICIES = ("expert",)


def make(name, key, seed, crucible=None):
    if name != "expert":
        raise ValueError(name)
    return AsyncExpert(Expert(key, seed, crucible), name)
