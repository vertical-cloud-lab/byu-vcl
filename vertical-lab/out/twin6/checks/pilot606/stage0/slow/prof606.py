"""Stage 0, slow day 359: replay one decision of the aluminum planner from a saved decision state and time it.

    python out/twin6/checks/pilot606/stage0/slow/prof606.py SNAP OUT_PREFIX [cuts=all|none|a,b] [prof=none|cprofile]

Loads ``SNAP`` (``snap606.py``: the twin and the view just before a planner call that runs a full search), optionally
installs cuts from ``twin/opt/fast606.py`` (``cuts=``: ``none``, ``all`` or a comma list of their names), and calls
the planner once, as the engine does (``propose(v, N_ASK)``). Light wrappers time each part (process CPU seconds):
the data and model updates, every ``bo7.Acq`` built (and ``prune_inferior_points`` within it), every search
(``acqopt.optimize``), every acquisition evaluation (``Acq.__call__``: candidates and seconds), the made-classifier,
``Acq.parts``. Every candidate the search scored is recorded with its value (``OUT_PREFIX.evals.npz``), so that a
cut can be checked on exactly the same designs. ``prof=cprofile`` runs the call under cProfile and writes the top 40
by cumulative and by own time; ``prof=none`` (the default) leaves profiling to an outside sampler (py-spy).
Writes ``OUT_PREFIX.json``. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common606s as CS                                        # noqa: E402

a = [x for x in sys.argv[1:] if "=" not in x]
kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
SNAP, PREFIX = Path(a[0]).resolve(), Path(a[1]).resolve()
CUTS = kv.get("cuts", "none")
PROF = kv.get("prof", "none")
PREFIX.parent.mkdir(parents=True, exist_ok=True)
c_proc0 = time.process_time()
pin = CS.setup(str(PREFIX.parent / "acqlog"))
import numpy as np                                              # noqa: E402

from twin.opt import acqopt as AO                               # noqa: E402
from twin.opt import bo7                                        # noqa: E402

installed = []
fast606 = None
if CUTS != "none":
    from twin.opt import fast606
    installed = fast606.install(None if CUTS == "all" else CUTS.split(","))
    fast606.CHECK = int(kv.get("check", "0"))

T = dict(acq_init=[], prune=[], optimize=[], acq_call_s=0.0, acq_call_n=0, acq_calls=0, made_s=0.0, made_n=0,
         parts_s=0.0, update_s=0.0, data_s=0.0, cost_s=0.0)
EV = dict(Z=[], V=[], pick=[])
PICK = dict(i=-1)


def _cpu():
    return time.process_time()


_init = bo7.Acq.__init__


def acq_init(self, *aa, **kw):
    c0 = _cpu()
    _init(self, *aa, **kw)
    T["acq_init"].append(dict(cpu_s=round(_cpu() - c0, 3), n_base=self.n_base, n_base_kept=self.n_base_kept,
                              n_pend0=self.n_pend0, n_pend=self.n_pend, chunk=self.chunk))
    PICK["i"] += 1


bo7.Acq.__init__ = acq_init
import botorch.acquisition.utils as BAU                         # noqa: E402

_prune = BAU.prune_inferior_points


def prune(*aa, **kw):
    c0 = _cpu()
    out = _prune(*aa, **kw)
    T["prune"].append(round(_cpu() - c0, 3))
    return out


BAU.prune_inferior_points = prune
import botorch.acquisition.logei as BLE                         # noqa: E402

if hasattr(BLE, "prune_inferior_points"):
    BLE.prune_inferior_points = prune
_call = bo7.Acq.__call__


def acq_call(self, Z, chunk=None):
    c0 = _cpu()
    out = _call(self, Z, chunk)
    T["acq_call_s"] += _cpu() - c0
    T["acq_call_n"] += len(np.atleast_2d(Z))
    T["acq_calls"] += 1
    EV["Z"].append(np.atleast_2d(np.asarray(Z, float)).copy())
    EV["V"].append(np.asarray(out, float).copy())
    EV["pick"].append(np.full(len(out), PICK["i"]))
    return out


bo7.Acq.__call__ = acq_call
_logp = bo7.MadeModel.log_p


def log_p(self, X):
    c0 = _cpu()
    out = _logp(self, X)
    T["made_s"] += _cpu() - c0
    T["made_n"] += int(X.shape[0])
    return out


bo7.MadeModel.log_p = log_p
_parts = bo7.Acq.parts


def parts(self, Z):
    c0 = _cpu()
    out = _parts(self, Z)
    T["parts_s"] += _cpu() - c0
    return out


bo7.Acq.parts = parts
_opt = AO.optimize


def optimize(acq, dom, *aa, **kw):
    c0 = _cpu()
    s0, n0 = T["acq_call_s"], T["acq_call_n"]
    res = _opt(acq, dom, *aa, **kw)
    cfg = kw.get("cfg")
    T["optimize"].append(dict(cpu_s=round(_cpu() - c0, 2), acq_s=round(T["acq_call_s"] - s0, 2),
                              acq_n=T["acq_call_n"] - n0, ga_n_eval=res.get("ga_n_eval"),
                              gens=getattr(cfg, "gens", None), pop=getattr(cfg, "pop", None),
                              value=res.get("value"), source=res.get("source")))
    return res


AO.optimize = optimize
_upd = bo7._BO7.update_models


def update_models(self, D):
    c0 = _cpu()
    out = _upd(self, D)
    T["update_s"] += _cpu() - c0
    return out


bo7._BO7.update_models = update_models
_data = bo7._BO7.data


def data(self, v):
    c0 = _cpu()
    out = _data(self, v)
    T["data_s"] += _cpu() - c0
    return out


bo7._BO7.data = data
_from_view = AO.CostModel.from_view.__func__


def from_view(cls, pol, v, dom, rng=None, n_check=8):
    c0 = _cpu()
    out = _from_view(cls, pol, v, dom, rng, n_check)
    T["cost_s"] += _cpu() - c0
    return out


AO.CostModel.from_view = classmethod(from_view)

st, t_load = CS.load_snap(SNAP)
tw, v, n = st["tw"], st["v"], st["n"]
pol = tw.campaigns["flaime_al"].policy
CS.redirect_log(pol, PREFIX.parent / "acqlog" / PREFIX.name)
print(f"{SNAP.name}: hour {v['now_h']}, loaded in {t_load:.1f} s, pin {pin}, cuts {installed or 'none'}, "
      f"{CS.status_mb()}", flush=True)
c0, w0 = _cpu(), time.time()
if PROF == "cprofile":
    import cProfile
    import pstats
    pr = cProfile.Profile()
    pr.enable()
    acts = pol.propose(v, n)
    pr.disable()
else:
    acts = pol.propose(v, n)
cpu, wall = _cpu() - c0, time.time() - w0
ld = pol.last_decision
out = dict(snap=SNAP.name, hour=v["now_h"], day=v["now_h"] / 24.0, cuts=installed, prof=PROF, pin=pin,
           cpu_s=round(cpu, 2), wall_s=round(wall, 2), decision_wall_s=ld.get("wall_s"), fit_s=ld.get("fit_s"),
           pending=ld.get("pending"), n_base=ld.get("n_base"), n_q=ld.get("n_q"), what=ld.get("what"),
           picks=[dict(z=p["z"], value=p["value"], ga_value=p.get("ga_value"), log_nei=p["log_nei"],
                       log_p_made=p["log_p_made"], cost=p["cost"]) for p in ld["picks"]],
           timing={k: (round(x, 3) if isinstance(x, float) else x) for k, x in T.items()},
           n_acts=len(acts), mem=CS.status_mb(), process_cpu_s=round(time.process_time() - c_proc0, 1),
           fast606=dict(fast606.STATS, CHECK=fast606.CHECK, CHUNK=fast606.CHUNK) if fast606 else None)
Path(str(PREFIX) + ".json").write_text(json.dumps(out, indent=1, default=float))
np.savez_compressed(str(PREFIX) + ".evals.npz", Z=np.vstack(EV["Z"]), V=np.concatenate(EV["V"]),
                    pick=np.concatenate(EV["pick"]))
if PROF == "cprofile":
    for key, fn in (("cumulative", ".prof_cum.txt"), ("tottime", ".prof_tot.txt")):
        with open(str(PREFIX) + fn, "w") as fh:
            ps = pstats.Stats(pr, stream=fh).sort_stats(key)
            ps.print_stats(40)
    pr.dump_stats(str(PREFIX) + ".pstats")
print(json.dumps({k: out[k] for k in ("cpu_s", "wall_s", "pending", "n_base", "what")}, default=str), flush=True)
for i, p in enumerate(out["picks"]):
    print(f"pick {i + 1}: value {p['value']!r}, z {p['z']}", flush=True)
print("timing:", json.dumps(out["timing"], default=float), flush=True)
print(f"process cpu {out['process_cpu_s']} s, {out['mem']}", flush=True)
if fast606:
    print("fast606:", out["fast606"], flush=True)
