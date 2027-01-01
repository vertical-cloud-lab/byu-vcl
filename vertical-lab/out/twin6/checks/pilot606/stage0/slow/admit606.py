"""Stage 0, slow day 359: how many full searches days 359 to 364 would need, estimated with stand-in picks.

    python out/twin6/checks/pilot606/stage0/slow/admit606.py CKPT PICKS_JSONL OUT_DIR

Loads the stuck run's day-359 checkpoint and runs the twin hour by hour to the year's end, with the aluminum planner's
search replaced by a stand-in: wherever the planner would run a full search (its daily plan has no pick left that is not
yet started), it skips the model updates and the genetic search and returns three new designs (a real pick's settings
from ``PICKS_JSONL``, the forward run's decision log, with a composition drawn uniformly from the feasible region and
clear of the planner's taboo), as lab actions built by the planner's own code. Everything else is the planner's (its
daily plan, its held picks, its counters) and the lab's (admission by the gating stations' queues, the WIP limit). So
the hours at which a full search comes, and so the number of searches a day, are the run's own as long as the stand-in
designs load the lab as the real picks would (the same kind of powder action, real designs of these days). It is an
estimate: the real picks differ, and so do the measured results the lab would return.

Writes ``OUT_DIR/admit_calls.jsonl`` (every call: the hour, whether a full search would have run, what the lab did
with each action) and ``OUT_DIR/admit606.json`` (searches by day). Everything is simulated.
"""
from __future__ import annotations

import faulthandler
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common606s as CS                                        # noqa: E402

if os.environ.get("ADMIT_STACKS"):                              # where the process is, every N s of wall time
    faulthandler.dump_traceback_later(float(os.environ["ADMIT_STACKS"]), repeat=True, file=sys.stderr)
CKPT, PICKS, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
pin = CS.setup(str(OUT / "acqlog_admit"))
from twin.opt import acqopt as AO                               # noqa: E402
from twin.opt import arms606, bo7                               # noqa: E402

ZS = [np.asarray(p["z"], float) for x in PICKS.open() for p in json.loads(x)["picks"]]
print(f"{len(ZS)} stand-in designs from {PICKS}", flush=True)
st, t_load = CS.load_ckpt(CKPT)
tw = st["tw"]
c = tw.campaigns["flaime_al"]
pol = c.policy
CS.redirect_log(pol, OUT / "acqlog_admit")
g0 = tw._loop["g"]
print(f"loaded in {t_load:.1f} s at hour {g0} (day {g0 / 24:g}), pin {pin}", flush=True)


class _Acq:
    """A stand-in for ``bo7.Acq``: no models, no pruning; every design scores 0."""
    n_eval, scatter = 0, None

    def __init__(self, *a, **kw):
        pass

    def __call__(self, Z, chunk=None):
        return np.zeros(len(np.atleast_2d(Z)))

    def parts(self, Z):
        n = len(np.atleast_2d(Z))
        return dict(log_nei=np.zeros(n), log_p_made=np.zeros(n), cost=np.ones(n), mu=np.zeros((n, 1)),
                    sd=np.zeros((n, 1)))


K = dict(i=0)


RNG = np.random.default_rng(0)


def _opt(acq, dom, seeds=None, **kw):
    """A new design, as a real pick is: a real pick's settings (``PICKS_JSONL``, in turn) with a composition drawn
    uniformly from the feasible region until the design meets every limit and the planner's taboo (at least
    ``D_TAKEN`` from every design started, ``D_BATCH`` from this decision's picks). A copy of a started design would be
    dropped from the daily plan at once and force a search every hour."""
    base = ZS[K["i"] % len(ZS)]
    K["i"] += 1
    taboo = kw.get("taboo") or []
    z = base.copy()
    for _ in range(400):
        u = dom.sample_uniform(1, RNG)[0]
        z = base.copy()
        z[:dom.E] = u[:dom.E]
        if not dom.check_exact(z) and not (taboo and np.any(dom.taboo_g(z[None], taboo) > 0)):
            break
        K["redraw"] = K.get("redraw", 0) + 1
    return dict(z=z, value=0.0, source="ga", ga_value=0.0, pop=None, ga_acq_evals=0)


bo7.Acq = _Acq
AO.optimize = _opt
cls = type(getattr(pol, "inner", pol))                          # the planner inside round6b's SeedGate
cls.update_models = lambda self, D: {k: "stand-in" for k in self.fits}
cls.acq_models = lambda self, D: {}
cls.acq_kw = lambda self, D: {}


def _a(x):
    return dict(kind=x.get("kind"), **({"lot": x["lot"]} if x.get("lot") is not None else {}))


def wip(g):
    return dict(waiting=c.waiting_lots(g), limit=round(max(3.0, c.KANBAN_WEEKS * c.first_step_capacity(g)), 1),
                pending_powders=sum(1 for p in c.pending.values() if p["kind"] == "powder"))


CALLS = OUT / "admit_calls.jsonl"
CALLS.write_text("")
CUR = dict(rec=None)
_submit = type(tw)._submit_acts


def _submit_acts(self, k, cc, D, acts, now):
    if k != "flaime_al":
        return _submit(self, k, cc, D, acts, now)
    out = []
    for x in acts:
        b2 = dict(D["st"])
        _submit(self, k, cc, D, [x], now)
        s = [s for s in D["st"] if D["st"][s] != b2.get(s, 0)]
        out.append(dict(_a(x), status=s[0] if s else None))
    if CUR["rec"] is not None:
        CUR["rec"]["submitted"] = out
    return None


type(tw)._submit_acts = _submit_acts
_prop = arms606.GPBO7Cal.propose


def propose(self, v, n):
    if self.key != "flaime_al":
        return _prop(self, v, n)
    if CUR["rec"] is not None:
        with CALLS.open("a") as fh:
            fh.write(json.dumps(CUR["rec"], default=str) + "\n")
    g = v["now_h"]
    d0 = self.counts["decisions"]
    acts = _prop(self, v, n)
    CUR["rec"] = dict(hour=g, day=round(g / 24.0, 4), full=self.counts["decisions"] > d0, wip=wip(g), n_acts=len(acts))
    return acts


arms606.GPBO7Cal.propose = propose


def _flush():
    if CUR["rec"] is not None:
        with CALLS.open("a") as fh:
            fh.write(json.dumps(CUR["rec"], default=str) + "\n")
        CUR["rec"] = None


def stop(g):
    _flush()
    return False


tw._stop = stop
c0, t0 = time.process_time(), time.time()
try:
    out = tw.run()
except Exception as e:                                          # noqa: BLE001 (the year's-end reports may need real models)
    out = e
    print("run ended with", repr(e)[:300], flush=True)
_flush()
recs = [json.loads(x) for x in CALLS.open()]
by = defaultdict(lambda: dict(calls=0, full=0, hours=[], admitted_new=0, rejected_new=0))
for r in recs:
    d = int(r["day"])
    D = by[d]
    D["calls"] += 1
    if r["full"]:
        D["full"] += 1
        D["hours"].append(round(r["hour"] - 24 * d, 1))
    for x in r.get("submitted", []):
        if x["kind"] == "powder":
            D["admitted_new" if x["status"] == "ok" else "rejected_new"] += 1
res = dict(ckpt=str(CKPT), picks=str(PICKS), n_standin=len(ZS), from_hour=g0,
           days={d: by[d] for d in sorted(by)}, searches_total=sum(D["full"] for D in by.values()),
           cpu_s=round(time.process_time() - c0, 1), wall_s=round(time.time() - t0, 1),
           end=type(out).__name__)
(OUT / "admit606.json").write_text(json.dumps(res, indent=1, default=str))
for d in sorted(by):
    D = by[d]
    print(f"day {d}: {D['calls']} calls, {D['full']} full searches at hours {D['hours']}, powders admitted "
          f"{D['admitted_new']}, rejected {D['rejected_new']}", flush=True)
print(f"searches, days {min(by)} to {max(by)}: {res['searches_total']}; cpu {res['cpu_s']} s, wall {res['wall_s']} s",
      flush=True)
