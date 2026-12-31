"""Stage 0, slow day 359: the first pick's acquisition of a saved decision state, built exactly as the planner builds
it, without running the search.

``first_acq(snap)`` loads a decision state (``snap606.py``), calls the planner as the engine does, and stops it inside
its first search: ``acqopt.optimize`` is replaced for that one call by a function that keeps its arguments and
raises. What the planner did before (the data, the model updates, the cost line, the ``bo7.Acq`` with its pruning
and cached factors, the generator draws for the Acq's and the search's seeds) is exactly the decision's own. Returns
``dict(acq=, dom=, seeds=, kw=, pol=, tw=, v=)``. Everything is simulated.
"""
from __future__ import annotations

import time


class _Stop(Exception):
    pass


def first_acq(snap_path):
    import common606s as CS
    from twin.opt import acqopt as AO
    st, _ = CS.load_snap(snap_path)
    tw, v, n = st["tw"], st["v"], st["n"]
    pol = tw.campaigns["flaime_al"].policy
    box = {}
    orig = AO.optimize

    def grab(acq, dom, seeds=None, *aa, **kw):
        box.update(acq=acq, dom=dom, seeds=seeds, args=aa, kw=kw)
        raise _Stop()

    AO.optimize = grab
    t0 = time.process_time()
    try:
        pol.propose(v, n)
    except _Stop:
        pass
    finally:
        AO.optimize = orig
    box.update(pol=pol, tw=tw, v=v, n=n, cpu_build_s=time.process_time() - t0)
    return box
