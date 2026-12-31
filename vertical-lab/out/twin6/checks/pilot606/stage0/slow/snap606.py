"""Stage 0, slow day 359: carry the stuck run on from its day-359 checkpoint and save the aluminum planner's decision
states (the twin and the view just before each call that runs a full search).

    python out/twin6/checks/pilot606/stage0/slow/snap606.py CKPT OUT_DIR N [fast=1] [hours=H]

Loads ``CKPT`` (the pilot's day-359 save), records what the checkpoint holds about the planner's daily plan and the
lab's admissions (``state0.json``), then runs the twin hour by hour. Every call of the aluminum planner is logged
(``calls.jsonl``: the hour, what the call did, the actions returned and what the lab did with each). Before each call
the twin and view are written to a temporary file; a call that runs a full search keeps it as ``snapK.pkl``
(K = 1, 2, ...). The N-th full search is not run: the script stops there, so that its baseline can be timed in a
process of its own. With ``fast=1`` the cuts of ``twin/opt/fast606.py`` are installed (they change only how the
acquisition is computed, so the snapshots are the states the run reaches with them). ``hours=H`` stops the loop H
simulated hours after the checkpoint if N searches have not come. Everything is simulated.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common606s as CS                                        # noqa: E402

a = [x for x in sys.argv[1:] if "=" not in x]
kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
CKPT, OUT, N_TARGET = Path(a[0]).resolve(), Path(a[1]).resolve(), int(a[2])
FAST = kv.get("fast", "0") == "1"
HOURS = float(kv.get("hours", "30"))
OUT.mkdir(parents=True, exist_ok=True)
pin = CS.setup(str(OUT / "acqlog"))
c_start = time.process_time()
from twin.opt import arms606, bo7                               # noqa: E402

fast606 = None
if FAST:
    from twin.opt import fast606
    fast606.install()
    fast606.CHECK = int(kv.get("check", "0"))

st, t_load = CS.load_ckpt(CKPT)
tw = st["tw"]
c = tw.campaigns["flaime_al"]
pol = c.policy
CS.redirect_log(pol, OUT / "acqlog")
g0 = tw._loop["g"]
print(f"loaded {CKPT.name} in {t_load:.1f} s: hour {g0} (day {g0 / 24.0:g}), pin {pin}, fast {FAST}, "
      f"{CS.status_mb()}", flush=True)


# ------------------------------------------------------------------------------------------- what the save holds
def _a(x):
    d = dict(kind=x.get("kind"), design=x.get("design") if not isinstance(x.get("design"), dict) else "dict")
    for k in ("into", "lot", "build", "_confirm", "_acq_kind"):
        if x.get(k) is not None:
            d[k] = x[k]
    return d


def wip(g):
    return dict(waiting=c.waiting_lots(g), limit=max(3.0, c.KANBAN_WEEKS * c.first_step_capacity(g)),
                pending_powders=sum(1 for p in c.pending.values() if p["kind"] == "powder"),
                budget_left=round(c.budget_left, 2) if hasattr(c, "budget_left") else None)


daily = {int(d): dict(asked=D["asked"], proposed=D["proposed"], held=D["held"], pending=D["pending"], st=D["st"])
         for d, D in tw.daily["flaime_al"].items() if d >= 300}
st0 = dict(hour=g0, day=g0 / 24.0, cache_n=len(getattr(pol, "_cache", None) or []),
           cache_t_h=getattr(pol, "_cache_t", None), cache=[_a(x) for x in (getattr(pol, "_cache", None) or [])],
           todo=[_a(x) for x in pol.todo], counts=dict(pol.counts), confirm_rejected=getattr(pol, "confirm_rejected", None),
           status_log=dict(c.status_log), wip=wip(g0), REPLAN_H=pol.REPLAN_H, N_PICK=pol.N_PICK, N_ASK=tw.N_ASK,
           DT_H=tw.DT_H, daily=daily, loop=dict(g=g0, step=tw._loop["step"], q=len(tw._loop["q"]),
                                                ends=len(tw._loop["ends"])))
(OUT / "state0.json").write_text(json.dumps(st0, indent=1, default=str))
print("state0:", json.dumps({k: v for k, v in st0.items() if k not in ("daily", "cache", "todo")}, default=str),
      flush=True)
for d in sorted(daily)[-12:]:
    print("  day", d, daily[d], flush=True)

# ------------------------------------------------------------------------------------------- instrumented run
CALLS = OUT / "calls.jsonl"
LOG = dict(k=0, cur=None)
_submit = type(tw)._submit_acts


def _submit_acts(self, k, cc, D, acts, now):
    if k != "flaime_al":
        return _submit(self, k, cc, D, acts, now)
    before = dict(D["st"])
    out = []
    for x in acts:                                              # each action's own status: wrap submit3 per action
        b2 = dict(D["st"])
        _submit(self, k, cc, D, [x], now)
        st_ = [s for s in D["st"] if D["st"][s] != b2.get(s, 0)]
        out.append(dict(_a(x), status=st_[0] if st_ else None))
    if LOG["cur"] is not None:
        LOG["cur"]["submitted"] = out
        LOG["cur"]["st_delta"] = {s: D["st"][s] - before.get(s, 0) for s in D["st"] if D["st"][s] != before.get(s, 0)}
    return None


type(tw)._submit_acts = _submit_acts


class _Full(Exception):
    pass


PROBE = dict(on=False)
_upd = bo7._BO7.update_models


def update_models(self, D):
    if PROBE["on"] and self.key == "flaime_al":
        raise _Full()
    return _upd(self, D)


bo7._BO7.update_models = update_models
_prop = arms606.GPBO7Cal.propose
STOP = dict(stop=False)


def propose(self, v, n):
    if self.key != "flaime_al" or STOP["stop"]:
        return _prop(self, v, n)
    g = v["now_h"]
    rec = dict(hour=g, day=round(g / 24.0, 4), wip=wip(g), cache_n_before=len(getattr(self, "_cache", None) or []),
               cache_age_h=(g - self._cache_t) if getattr(self, "_cache_t", None) is not None else None,
               todo_before=len(self.todo))
    tmp = OUT / "snap_tmp.pkl"
    t0 = time.time()
    nbytes, t_snap = CS.save_snap(tmp, tw, v, n, extra=dict(hour=g, k=LOG["k"] + 1))
    rec["snap_s"] = round(t_snap, 1)
    c0 = dict(self.counts)
    f0 = dict(fast606.STATS) if fast606 else None
    last = LOG["k"] + 1 == N_TARGET
    PROBE["on"] = last
    try:
        cp0 = time.process_time()
        acts = _prop(self, v, n)
        rec["cpu_s"] = round(time.process_time() - cp0, 2)
    except _Full:
        PROBE["on"] = False
        os.replace(tmp, OUT / f"snap{LOG['k'] + 1}.pkl")
        rec.update(what="full search (not run: the target state)", snap=f"snap{LOG['k'] + 1}.pkl", bytes=nbytes)
        with CALLS.open("a") as fh:
            fh.write(json.dumps(rec, default=str) + "\n")
        print(f"hour {g}: full search {LOG['k'] + 1} saved ({nbytes / 1e6:.0f} MB, {t_snap:.0f} s); stopping",
              flush=True)
        STOP["stop"] = True
        raise
    PROBE["on"] = False
    dc = {k: self.counts.get(k, 0) - c0.get(k, 0) for k in self.counts if self.counts.get(k, 0) != c0.get(k, 0)}
    full = dc.get("decisions", 0) > 0
    rec.update(counts_delta=dc, n_acts=len(acts), acts=[_a(x) for x in acts],
               cache_n_after=len(getattr(self, "_cache", None) or []),
               what="full search" if full else ("replan_held" if dc.get("replan_held") else "no search"))
    if full:
        LOG["k"] += 1
        os.replace(tmp, OUT / f"snap{LOG['k']}.pkl")
        rec["snap"] = f"snap{LOG['k']}.pkl"
        ld = getattr(self, "last_decision", {}) or {}
        if fast606:
            f1 = fast606.STATS
            rec["fast606"] = dict(calls_fast=f1["fast"] - f0["fast"], calls_slow=f1["slow"] - f0["slow"],
                                  fallback=f1["fallback"] - f0["fallback"], checked=f1["checked"] - f0["checked"],
                                  slow_cpu_s=round(f1["slow_cpu_s"] - f0["slow_cpu_s"], 2),
                                  max_abs_obj_cum=f1["max_abs_obj"], max_rel_obj_cum=f1["max_rel_obj"],
                                  max_abs_samples_cum=f1["max_abs_samples"], CHECK=fast606.CHECK)
            rec["cpu_s_without_checks"] = round(rec["cpu_s"] - rec["fast606"]["slow_cpu_s"], 2)
        rec["decision"] = dict(wall_s=ld.get("wall_s"), fit_s=ld.get("fit_s"), pending=ld.get("pending"),
                               n_base=ld.get("n_base"), what=ld.get("what"),
                               picks=[dict(z=p["z"], value=p["value"]) for p in ld.get("picks", [])])
    else:
        tmp.unlink(missing_ok=True)
    LOG["cur"] = rec
    return acts


arms606.GPBO7Cal.propose = propose
_run_async = type(tw).run_async


def _after_call_flush():
    if LOG["cur"] is not None:
        with CALLS.open("a") as fh:
            fh.write(json.dumps(LOG["cur"], default=str) + "\n")
        r = LOG["cur"]
        print(f"hour {r['hour']} (day {r['day']}): {r['what']}, cpu {r.get('cpu_s')} s, acts {r.get('n_acts')}, "
              f"submitted {[(x['kind'], x.get('status')) for x in r.get('submitted', [])]}, wip {r['wip']}, "
              f"cache {r['cache_n_before']}->{r.get('cache_n_after')}", flush=True)
        LOG["cur"] = None


def stop(g):
    _after_call_flush()
    return g >= g0 + HOURS


tw._stop = stop
t0, cp0 = time.time(), time.process_time()
try:
    out = tw.run()
except _Full:
    out = "stopped at the target search"
_after_call_flush()
print(f"done: {out if isinstance(out, str) else type(out).__name__}; wall {time.time() - t0:.0f} s, "
      f"cpu {time.process_time() - cp0:.0f} s (process {time.process_time() - c_start:.0f} s), {CS.status_mb()}",
      flush=True)
