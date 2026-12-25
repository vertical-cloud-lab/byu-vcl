"""Round 8 of issue 591 (from issue 592): the engine's random draws keyed to the object they are about, and the HPC
stream numbered on its own.

Every draw of the round 6c engine comes from a few sequential generators:

* the campaign's own: ``rng`` (the instruments, the atomizer's physics, the builds and deposits), ``_nrng`` (round 6b's
  part and powder scatter), ``_frng`` (round 6b's atomizer failure causes), ``_crng`` (round 6e's cold-melt reads);
* the facility's, shared by both campaigns: ``rng`` (booking delays, turnarounds, failed jobs and faults), ``frng``
  (round 6b's failure floor), ``orng`` (a provenance visit's offset estimate);
* the market's, also shared: ``rng`` (the ordering office's delays, hazmat fees, failed shipments).

A design's luck therefore depended on everything drawn before it: on the order a planner made things in, on how much
the other campaign did, and, through the counter the stream shares with the lab's designs, lots and builds
(``out/twin6/random/checks/stream_divergence.md``), on the HPC stream's size, which random search never reads. Two
planners at the same seed did not face the same luck, which weakens a paired comparison.

Two switches of ``opts['a7']`` (``twin/round6c.py``), off unless given so old rows reproduce:

* ``ids``: the stream takes its design ids from a counter of its own (``STREAM_ID0`` up), so the lab's designs, lots,
  builds and deposits are numbered the same whatever the stream's size.
* ``keyed``: each object the engine works on draws from generators of its own, seeded by what it is and not by when
  it came. An action is keyed by its kind, what it acts on (a design by its composition to 0.001 wt% and its settings to
  six significant figures; a lot, build or deposit by the key of the action that made it), its other inputs (fields
  starting with ``_`` are a planner's notes and are left out), and how many times the same had been done before (the
  repeat). A result coming back is keyed by its action's key and what it is. Inside that context every slot above is
  a fresh generator of its own (``default_rng([TAG, seed, slot, key])``), so a booking that takes one more step does
  not shift the part's scatter. A supply order is keyed by its item and how many of that item the campaign has
  ordered; a provenance visit by its station; a day's stage work by the campaign and the day. Draws made outside every
  context go to the run's own sequential generators and are counted (``State.loose``; none in the tests).

Hand-written because the engine's draws are spread over six classes that pass generators down positionally; numpy's
``SeedSequence`` does the hashing into streams.
"""
from __future__ import annotations

import contextlib
import hashlib

import numpy as np

TAG = 7008
STREAM_ID0 = 1_000_000_000
CAMP_SLOTS = ("rng", "_nrng", "_frng", "_crng")
FAC_SLOTS = ("rng", "frng", "orng")
MKT_SLOTS = ("rng",)


def h64(*parts) -> int:
    """A stable 64-bit key of a canonical tuple (``canon``)."""
    return int.from_bytes(hashlib.blake2b(repr(parts).encode(), digest_size=8).digest(), "little")


def canon(x):
    """A value as a hashable, rounding-stable tuple: floats to six significant figures, dicts sorted, planner notes
    (keys starting with ``_``) dropped."""
    if x is None or isinstance(x, (bool, str)):
        return x
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return float(f"{float(x):.6g}")
    if isinstance(x, dict):
        return tuple(sorted((str(k), canon(v)) for k, v in x.items() if not str(k).startswith("_")))
    if isinstance(x, (list, tuple)):
        return tuple(canon(v) for v in x)
    return str(x)


def design_key(space, design: dict) -> tuple:
    """A design as the lab would recognise it: the composition to 0.001 wt% and the settings it carries."""
    comp = tuple(sorted((e, round(float(design.get(e, 0.0)), 3)) for e in space.elements))
    proc = tuple((v.name, canon(design[v.name])) for v in space.process if v.name in design)
    return comp, proc


class Loose:
    """A run's sequential generator while keyed draws are on: it delegates every call, and counts those made outside
    every object's context (``State.loose``), which a test keeps at zero."""

    def __init__(self, g, counts: dict, name: str):
        self._g, self._c, self._name = g, counts, name

    def __getattr__(self, a):
        if a.startswith("_"):
            raise AttributeError(a)
        f = getattr(self._g, a)
        if not callable(f):
            return f
        c, name = self._c, self._name

        def w(*args, **kw):
            c[name] = c.get(name, 0) + 1
            return f(*args, **kw)
        return w


class State:
    """A campaign's keyed-draw state: the seed, the content key of each id an action took (``obj``: its lots, builds
    and deposits), each action's repeat count (``rep``) and key by action id (``aid``), each item's orders
    (``orders``), and counts."""

    def __init__(self, seed: int, key: str):
        self.seed, self.key = int(seed), key
        self.obj, self.rep, self.aid, self.orders = {}, {}, {}, {}
        self.loose = {}
        self.n = dict(actions=0, releases=0, orders=0, visits=0, stages=0, contexts=0)
        self.depth = 0


def _slots(camp):
    for who, obj, names in (("c", camp, CAMP_SLOTS), ("f", getattr(camp, "fac", None), FAC_SLOTS),
                            ("m", getattr(camp, "market", None), MKT_SLOTS)):
        if obj is None:
            continue
        for s in names:
            if hasattr(obj, s) and getattr(obj, s) is not None:
                yield who, obj, s


def install(camp):
    """Keyed draws for a campaign: its state, and its run-level generators wrapped to count loose draws (the facility's
    and market's once, as both campaigns share them)."""
    st = camp._k7 = State(camp.spec.seed, camp.key)
    for who, obj, s in _slots(camp):
        g = getattr(obj, s)
        if not isinstance(g, Loose):
            setattr(obj, s, Loose(g, st.loose if who == "c" else _shared_counts(obj), f"{who}.{s}"))
    return st


def _shared_counts(obj) -> dict:
    d = getattr(obj, "_k7_loose", None)
    if d is None:
        d = obj._k7_loose = {}
    return d


def loose_counts(camp) -> dict:
    """Draws made outside every context: the campaign's own, and the facility's and market's (shared)."""
    out = dict(getattr(camp, "_k7", State(0, "")).loose)
    for obj in (getattr(camp, "fac", None), getattr(camp, "market", None)):
        for k, v in (getattr(obj, "_k7_loose", None) or {}).items():
            out[k] = out.get(k, 0) + v
    return out


@contextlib.contextmanager
def ctx(camp, key: int, what: str = "actions"):
    """Inside: every generator slot of the campaign, the facility and the market is a fresh generator of this key's
    own. Nested contexts restore what was there before."""
    st = camp._k7
    swaps = []
    k = int(key) & ((1 << 64) - 1)
    for who, obj, s in _slots(camp):
        swaps.append((obj, s, getattr(obj, s)))
        setattr(obj, s, np.random.default_rng([TAG, st.seed, h64(who, s) & 0xFFFFFFFF, k & 0xFFFFFFFF, k >> 32]))
    st.depth += 1
    st.n["contexts"] += 1
    if what in st.n:
        st.n[what] += 1
    try:
        yield k
    finally:
        for obj, s, g in reversed(swaps):
            setattr(obj, s, g)
        st.depth -= 1


TARGETS = ("into", "lot", "build", "deposit")


def action_base(camp, a: dict) -> tuple:
    """What an action is, without its repeat: its kind, the content key of what it acts on, and its other inputs."""
    st = camp._k7
    kind = a.get("kind")
    tgt = None
    for f in TARGETS:
        if a.get(f) is not None:
            tgt = (f, st.obj.get(a[f], ("id", a[f])))
            break
    des = a.get("design")
    dk = design_key(camp.space, des) if isinstance(des, dict) else None
    rest = canon({k: v for k, v in a.items() if k not in ("kind", "design") + TARGETS})
    return kind, tgt, dk, rest


class _Taken:
    """The campaign's id counter while an action runs: it records the ids the action takes (its lots, builds and
    deposits are numbered from the same counter), so each gets a content key."""

    def __init__(self, it):
        self.it, self.got = it, []

    def __iter__(self):
        return self

    def __next__(self):
        i = next(self.it)
        self.got.append(i)
        return i


def submit(camp, a: dict, now_h: float, inner):
    """``inner(a, now_h)`` (the campaign's own ``submit3``) inside the action's context; on 'ok', every id it took
    (the lot, build or deposit it made) gets a content key, and its action id is remembered for the results that come
    back."""
    st = camp._k7
    base = action_base(camp, a)
    n = st.rep.get(base, 0)
    key = h64("act", st.key, base, n)
    aids0 = set(camp.pending)
    ids0 = camp.ids
    taken = camp.ids = _Taken(ids0)
    try:
        with ctx(camp, key, "actions"):
            out = inner(a, now_h)
    finally:
        camp.ids = ids0
    if out == "ok":
        st.rep[base] = n + 1
        for j, i in enumerate(taken.got):
            st.obj[i] = (key, j)
        for aid in set(camp.pending) - aids0:
            st.aid[aid] = key
    return out


def release(camp, t_h, p: dict, inner):
    """A result coming back, inside its own context: its action's key and what it is."""
    st = camp._k7
    ak = st.aid.get(p.get("aid"))
    if ak is None:
        ak = tuple((f, st.obj.get(p.get(f), ("id", p.get(f)))) for f in TARGETS if p.get(f) is not None)
    key = h64("rel", st.key, ak, p.get("type"), canon(p.get("day")), canon(p.get("what")), canon(p.get("kind")))
    with ctx(camp, key, "releases"):
        return inner(t_h, p)


def order(camp, item: str, inner):
    """A supply order, keyed by its item and how many of that item the campaign has ordered."""
    st = camp._k7
    n = st.orders.get(item, 0)
    st.orders[item] = n + 1
    with ctx(camp, h64("order", st.key, item, n), "orders"):
        return inner()


def visit(camp, station: str, inner):
    """A provenance visit's offset estimate, keyed by the station (whichever campaign's job goes first)."""
    with ctx(camp, h64("visit", station), "visits"):
        return inner()


def stage(camp, day: int, inner):
    """A day's stage work of one campaign (round 4's gas lot and application tests)."""
    with ctx(camp, h64("stage", camp._k7.key, int(day)), "stages"):
        return inner()
