"""The s10 run carried on from its day-1446 checkpoint in this process, with timing wrappers (no change to twin/,
none to any random stream): every simulated hour's wall and CPU seconds, every policy call (campaign, hour, seconds,
what it did), every GP fit (node, rows, inputs, seconds) and the GP predictions inside each policy call (calls,
points, seconds, the rows of the node). Writes JSON lines to argv[2]."""
import sys, os, time, json, functools
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
os.environ.setdefault("TWIN_PIN", "portable")
os.environ.setdefault("PYTHONHASHSEED", "0")
CKPT, OUT = sys.argv[1], sys.argv[2]
from twin import bench6
from twin.opt import gp as GP
from twin.opt import net3 as N3
from twin import round6 as R6
import twin.opt.policies2 as P2
import numpy as np

fh = open(OUT, "a", buffering=1)
def log(**kw):
    kw["wall"] = round(time.time(), 2)
    kw["cpu"] = round(time.process_time(), 2)
    fh.write(json.dumps(kw) + "\n")

STATE = dict(g=None, t_hour=None, c_hour=None, call=None)
NAMES = {}

def node_name(nd):
    return NAMES.get(id(nd), "?")

def index_nodes(pol):
    inner = getattr(pol, "inner", pol)
    for k, nodes in (getattr(inner, "nodes", {}) or {}).items():
        for i, nd in enumerate(nodes):
            NAMES[id(nd)] = f"{inner.key}:{k}[{i}]"

# every simulated hour: _stream_tick(g) is called once a step
orig_tick = R6.Twin6._stream_tick
def tick(self, g):
    now_w, now_c = time.time(), time.process_time()
    if STATE["g"] is not None:
        dw, dc = now_w - STATE["t_hour"], now_c - STATE["c_hour"]
        if dc > 5.0 or int(STATE["g"]) % 24 == 23:
            log(ev="hour", g=STATE["g"], day=round(STATE["g"] / 24, 3), wall_s=round(dw, 2), cpu_s=round(dc, 2))
    STATE.update(g=g, t_hour=now_w, c_hour=now_c)
    return orig_tick(self, g)
R6.Twin6._stream_tick = tick

# every policy call (SeedGate -> PKGFN6)
orig_prop = N3.Net3.propose
def prop(self, v, n):
    index_nodes(self)
    t0, c0 = time.time(), time.process_time()
    STATE["call"] = dict(pred_calls=0, pred_pts=0, pred_s=0.0, by_node={}, fits=[], cache=0, cache_s=0.0)
    cnt0 = dict(self.counts)
    out = orig_prop(self, v, n)
    st = STATE["call"]
    dc = {k: self.counts[k] - cnt0.get(k, 0) for k in self.counts if self.counts[k] != cnt0.get(k, 0)}
    log(ev="propose", key=self.key, g=v["now_h"], wall_s=round(time.time() - t0, 2),
        cpu_s=round(time.process_time() - c0, 2), n_acts=len(out or []), counts=dc,
        n_lots=len(v["lots"]), n_builds=len(v["builds"]), n_tests=len(v["tests"]), n_designs=len(v["designs"]),
        n_sims=len(v["sims"]), n_pending=len(v["pending"]),
        nodes={node_name(nd): nd.n for nodes in self.nodes.values() for nd in nodes if nd.model is not None},
        pred_calls=st["pred_calls"], pred_pts=st["pred_pts"], pred_s=round(st["pred_s"], 2),
        by_node={k: [c, p, round(s, 2), n] for k, (c, p, s, n) in st["by_node"].items()},
        fits=st["fits"], cache=st["cache"], cache_s=round(st["cache_s"], 2))
    STATE["call"] = None
    return out
N3.Net3.propose = prop

orig_fit = GP.Node.fit
def fit(self, X, y, rng=None):
    t0 = time.time()
    n0, nf0 = self.n, self.n_fit
    r = orig_fit(self, X, y, rng)
    dt = time.time() - t0
    rec = dict(node=node_name(self), n_in=int(np.asarray(y).size), n=self.n, refit=self.n_fit != nf0, s=round(dt, 2))
    if STATE["call"] is not None:
        STATE["call"]["fits"].append(rec)
    if dt > 2.0:
        log(ev="fit", **rec, d=int(np.asarray(X).shape[1]) if np.asarray(X).ndim == 2 else None)
    return r
GP.Node.fit = fit

orig_pred = GP.Node._predict
def pred(self, X):
    t0 = time.time()
    r = orig_pred(self, X)
    dt = time.time() - t0
    st = STATE["call"]
    if st is not None:
        pts = int(np.prod(np.asarray(X).shape[:-1]))
        st["pred_calls"] += 1; st["pred_pts"] += pts; st["pred_s"] += dt
        nm = node_name(self)
        c, p, s, n = st["by_node"].get(nm, (0, 0, 0.0, self.n))
        st["by_node"][nm] = (c + 1, p + pts, s + dt, self.n)
    return r
GP.Node._predict = pred

# the predictive covariance cache (n x n root decomposition) of gpytorch: count and time
from gpytorch.models import exact_prediction_strategies as EPS
orig_cc = EPS.DefaultPredictionStrategy.covar_cache.fget if isinstance(EPS.DefaultPredictionStrategy.__dict__.get("covar_cache"), property) else None

sys.path.insert(0, "/tmp/s10/scripts")
import instr_hooks
instr_hooks.install(log, STATE, node_name)
cfg = bench6.by_id()["r6g_conventional_external_pkgfn3_generous_s10"][1]
log(ev="start", cfg_id=bench6.run_id(cfg), ckpt=CKPT, covar_cache_hooked=orig_cc is not None)
out, info = bench6.simulate(cfg, ckpt=CKPT)
log(ev="end", out=None if out is None else "row", info=str(info)[:500])
