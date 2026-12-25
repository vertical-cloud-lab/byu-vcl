"""Regenerate the early years of one round 6c GP-BO or SAASBO campaign and record what its planner fitted (issue 557).

The committed event logs (``out/twin6/events/r6c_*``) keep each tested alloy's composition and its true utility, but
not its process settings (8 of aluminum's 23 inputs, 6 of copper's 14) or the utility the lab measured, which is what
GP-BO and SAASBO fit. So the comparison in ``modelcheck.py`` takes its data from a rerun of the same configuration
(``bench6._cfg(lab, plan, policy, "generous", seed, r6c=True)``, the twin tree the ORC rows were made on), stopped
once each campaign has the rows it needs. Round 6c's runs are prefix-identical, so stopping early changes nothing
before the stop.

Nothing in the engine or the planners changes. Three methods are wrapped, each calling the original and then only
reading: ``GPBO3.propose`` (SAASBO's too, through ``super()``), ``Base2.pool`` and ``Base2.cost_new``. After every call
that computed a new acquisition, the recorder reads ``observed(v)`` (the planner's own rows: the design and the utility
it computes from the lab's measurements, deterministic, no random draws) and keeps each row the first time it
appears, in that order, which is the order the planner saw the results arrive. At every 25th row (and at 10) it also
keeps that decision's candidate list, the cost of each candidate, the designs in flight and the three picks with what
the planner scored them.

    python out/twin6/saas/modelcheck/regen.py --lab vertical --policy gpbo --seed 0 --target-al 400 --target-cu 200

Writes ``<out>/<run id>.json.xz`` (default ``out/twin6/saas/modelcheck/data/``), rewritten at every milestone, so a
run stopped early still leaves its rows. Everything is simulated.
"""
from __future__ import annotations

import argparse
import json
import lzma
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]                                   # vertical-lab/
sys.path.insert(0, str(VL))

# The ORC rows were made under round 6's "portable" pin (AVX2 kernels, MKL's reproducible branch; twin/repro.py),
# which ``import twin`` applies only if it comes before numpy and torch. PYTHONHASHSEED=0 has to be set when the
# interpreter starts (repro.reexec_pinned does it for the twin's own command-line tools).
os.environ.setdefault("TWIN_PIN", "portable")
import twin  # noqa: E402,F401
from twin import repro as _repro  # noqa: E402

_repro.reexec_pinned = None                            # not a module: this script re-executes itself below
if not _repro.hash_pinned():
    os.environ["PYTHONHASHSEED"] = "0"
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable] + sys.argv)

import numpy as np  # noqa: E402

MILESTONES = [10] + list(range(25, 5001, 25))


class Stop(Exception):
    pass


class Rec:
    """One campaign's record."""

    def __init__(self, key, target):
        self.key, self.target = key, target
        self.rows = []                   # dicts: i, did, t_h, x, y, design
        self.seen = {}                   # (did, rounded y) -> count recorded
        self.decisions = []              # every new acquisition: t_h, n, n_inflight, best, picks
        self.cands = []                  # at milestones: the candidate list, costs, in flight, picks
        self.next_m = 0
        self.pool = None
        self.costs = []
        self.active = False

    def begin(self):
        self.active, self.pool, self.costs = True, None, []

    def end(self):
        self.active = False

    def done(self):
        return self.target is None or len(self.rows) >= self.target


def _r(x, k=6):
    return [round(float(v), k) for v in x]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lab", choices=["vertical", "conventional"], required=True)
    ap.add_argument("--policy", choices=["gpbo", "saasbo"], required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--days", type=int, default=1826, help="the horizon (round 6c's runs are prefix-identical)")
    ap.add_argument("--target-al", type=int, default=400, help="stop once aluminum has this many rows (and copper "
                                                                  "its own)")
    ap.add_argument("--target-cu", type=int, default=200)
    ap.add_argument("--out", default=str(HERE / "data"))
    a = ap.parse_args(argv)

    os.environ.setdefault("TWIN_SAAS_OUT", f"/tmp/modelcheck_saasrec/{a.lab}_{a.policy}_s{a.seed}")
    from twin import bench6 as B6
    from twin.opt import policies2 as P2
    from twin.opt import policies3 as P3

    plan = "parallel" if a.lab == "vertical" else "external"
    cfg = B6._cfg(a.lab, plan, a.policy, "generous", a.seed, days=a.days, r6c=True)
    rid = B6.run_id(cfg)
    recs = {"flaime_al": Rec("flaime_al", a.target_al), "onr_cu": Rec("onr_cu", a.target_cu)}
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{rid}.json.xz"
    t_start, c_start = time.time(), time.process_time()
    status = {"stopped": None}

    def dump(final=False):
        import platform

        import botorch
        import torch
        doc = dict(run_id=rid, cfg=cfg, code=B6._code(), final=final, stopped=status["stopped"],
                   wall_s=round(time.time() - t_start, 1), cpu_s=round(time.process_time() - c_start, 1),
                   cpu=platform.processor() or platform.machine(),
                   versions=dict(python=sys.version.split()[0], numpy=np.__version__, torch=torch.__version__,
                                 botorch=botorch.__version__),
                   campaigns={})
        try:
            from twin import repro as R
            doc["cpu"] = R.cpu_model()
        except Exception:
            pass
        for k, r in recs.items():
            doc["campaigns"][k] = dict(target=r.target, n_rows=len(r.rows), rows=r.rows, decisions=r.decisions,
                                       candidates=r.cands)
        tmp = out_path.with_suffix(".tmp")
        with lzma.open(tmp, "wt") as fh:
            json.dump(doc, fh)
        os.replace(tmp, out_path)

    def record_decision(pol, v, acts):
        r = recs[pol.key]
        obs = pol.observed(v)
        sp = pol.space
        cnt = {}
        new = []
        for did, u in obs:
            kk = (did, round(float(u), 12))
            cnt[kk] = cnt.get(kk, 0) + 1
            if cnt[kk] > r.seen.get(kk, 0):
                r.seen[kk] = r.seen.get(kk, 0) + 1
                new.append((did, u))
        t_h = float(v.get("now_h", 0.0))
        for did, u in new:
            des = v["design_inputs"][did]
            r.rows.append(dict(i=len(r.rows), did=int(did) if isinstance(did, (int, np.integer)) else did,
                               t_h=round(t_h, 3), y=float(u), x=_r(sp.encode(des), 9),
                               design={kk: round(float(vv), 6) for kk, vv in des.items()}))
        picks = [dict(x=_r(sp.encode(a_["design"]), 9), acq=a_.get("_acq"), ei=a_.get("_ei"), mu=a_.get("_mu"),
                      sd=a_.get("_sd"), cost=a_.get("_cost"), kind=a_.get("_acq_kind"))
                 for a_ in acts if a_.get("kind") == "powder" and a_.get("_acq_kind", "").startswith("EI")]
        best = max((u for _, u in obs), default=None)
        r.decisions.append(dict(t_h=round(t_h, 3), n=len(obs), n_inflight=len(getattr(pol, "inflight_x", {})),
                                best=best, picks=picks))
        n = len(r.rows)
        if r.pool is not None and r.next_m < len(MILESTONES) and n >= MILESTONES[r.next_m]:
            while r.next_m < len(MILESTONES) and n >= MILESTONES[r.next_m]:
                r.next_m += 1
            r.cands.append(dict(t_h=round(t_h, 3), n=n, n_obs=len(obs), best=best,
                                designs=[{kk: round(float(vv), 6) for kk, vv in d.items()} for d in r.pool],
                                x=[_r(sp.encode(d), 9) for d in r.pool], cost=[round(float(c), 4) for c in r.costs],
                                inflight=[_r(x, 9) for x in getattr(pol, "inflight_x", {}).values()], picks=picks))
            dump()
            print(f"{rid} {pol.key}: {n} rows at day {t_h / 24:.1f} ({time.time() - t_start:.0f} s)", flush=True)
        if all(rr.done() for rr in recs.values()):
            status["stopped"] = f"targets reached at day {t_h / 24:.2f}"
            raise Stop()

    orig_propose = P3.GPBO3.propose
    orig_pool = P2.Base2.pool
    orig_cost = P2.Base2.cost_new

    def propose(self, v, n):
        r = recs.get(getattr(self, "key", None))
        if r is None:
            return orig_propose(self, v, n)
        st0 = getattr(self, "_cache_state", None)
        r.begin()
        try:
            out = orig_propose(self, v, n)
        finally:
            r.end()
        st1 = getattr(self, "_cache_state", None)
        if st1 is not None and st1 is not st0:
            r.active = True
            try:
                record_decision(self, v, out)
            finally:
                r.active = False
        return out

    def pool(self, v, *aa, **kw):
        out = orig_pool(self, v, *aa, **kw)
        r = recs.get(getattr(self, "key", None))
        if r is not None and r.active:
            r.pool = [dict(d) for d in out]
        return out

    def cost_new(self, v, design):
        c = orig_cost(self, v, design)
        r = recs.get(getattr(self, "key", None))
        if r is not None and r.active and r.pool is not None:
            r.costs.append(float(c))
        return c

    P3.GPBO3.propose = propose
    P2.Base2.pool = pool
    P2.Base2.cost_new = cost_new
    print(f"{rid}: regenerating to {a.target_al} aluminum and {a.target_cu} copper rows (horizon {a.days} days)",
          flush=True)
    try:
        B6.simulate(cfg)
        status["stopped"] = "horizon reached"
    except Stop:
        pass
    dump(final=True)
    rec_dir = Path(os.environ["TWIN_SAAS_OUT"])
    if rec_dir.exists():                                  # SAASBO: the planner's own NUTS fits and acquisitions
        rows = []
        for f in sorted(rec_dir.rglob("*.jsonl")):
            rows += [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
        with lzma.open(out_dir / f"{rid}.saasrec.jsonl.xz", "wt") as fh:
            for row in rows:
                fh.write(json.dumps(row) + "\n")
    print(json.dumps(dict(run_id=rid, stopped=status["stopped"], rows={k: len(r.rows) for k, r in recs.items()},
                          wall_s=round(time.time() - t_start, 1))), flush=True)


if __name__ == "__main__":
    main()
