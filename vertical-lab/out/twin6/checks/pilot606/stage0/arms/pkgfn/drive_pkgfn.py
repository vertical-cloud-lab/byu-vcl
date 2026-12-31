"""Test driver for ``pkgfn_authors`` (PR 606, stage 0): a few decisions in the conventional lab, never a campaign.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/arms/pkgfn/drive_pkgfn.py start      # simulate to the day before the
                                                                                  # first network decision, save
    python out/twin6/checks/pilot606/stage0/arms/pkgfn/drive_pkgfn.py decide N   # from that state, N decisions

The run is ``pilot606.py``'s (round 6c, generous stock, the conventional lab on the external plan, a7 switches,
round 8's switches, ``DEFER_SIMS``, ``RELEASE``, ``calphad7``, ``confirm606``, stage 0's ``noise=fixed``), with
``pkgfn_authors`` for aluminum and ``random_uniform`` for copper (cheap; copper's first network decision is months
in). ``pkgfn_authors`` is registered here the way ``bofn7.install`` does it; no engine file is edited. ``start``
stops at the first day's boundary where aluminum has three tests and its initial designs made (bofn7's
``_informative``), saving the run (``twin/ckpt6.py``); ``decide`` carries it on and stops after N pKGFN decisions
(raising from the planner, so nothing after them runs) or at ``CPU_CAP`` seconds. Everything is simulated.
"""
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[6]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
DAYS = 200
os.environ["TWIN6_DAYS"] = str(DAYS)
os.environ["TWIN_ACQOPT_LOG"] = str(HERE / "logs")
import twin  # noqa: E402,F401  (the portable pin before numpy and torch)
import numpy as np  # noqa: E402,F401
import torch  # noqa: E402

torch.set_num_threads(1)
from twin import bench6 as B6  # noqa: E402
from twin import confirm606 as CF  # noqa: E402
from twin import round6 as R6  # noqa: E402
from twin.opt import bo7, bofn7, calphad7, gpbo_ga, noisefix606  # noqa: E402
from twin.opt import pkgfn_authors_s0 as PK  # noqa: E402

noisefix606.set_mode("fixed")
calphad7.install()
CF.install()
bo7._BO7.WARM_GENS = 25
gpbo_ga._Opt.CU_LIQUIDUS_CAP = True
bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}
bo7.RandomFiltered.REFIT_GROWTH_BY = {"log_por": 0.05}
bofn7.BOFN7.DEFER_SIMS = True
bofn7.BOFN7.RELEASE = True

_old = B6.make_policies


def make_policies(name, seed):
    names = B6.pol_names(name)
    if not any(v in PK.POLICIES for v in names.values()):
        return _old(name, seed)
    return {k: (PK.make(v, k, seed) if v in PK.POLICIES else _old(v, seed)[k]) for k, v in names.items()}


B6.make_policies = make_policies
POLICY = "pkgfn_authors+random_uniform"
CKPT = HERE / "conventional_pkgfn_s0.ckpt.xz"
CPU_CAP = float(os.environ.get("PKGFN_TEST_CPU_CAP", 420))


class Stop(Exception):
    pass


def cfg():
    return B6._cfg("conventional", "external", POLICY, "generous", 0, r6c=True,
                   a7="edge,lots,targets,ids,keyed,routes")


def start():
    _run = R6.Twin6.run_async

    def run_async(self, *a, **kw):
        orig = self._stop
        g0 = float((self._loop or {}).get("g", 0.0))

        def stop(g):
            if orig is not None and orig(g):
                return True
            if g <= g0 or g % 24.0:
                return False
            c = self.campaigns["flaime_al"]
            p = c.policy
            return len(c.tests) >= p.N_MIN_TESTS and p.init is not None and not p.init

        self._stop = stop
        try:
            return _run(self, *a, **kw)
        finally:
            self._stop = orig

    R6.Twin6.run_async = run_async
    c0 = time.process_time()
    out, info = B6.simulate(cfg(), ckpt=str(CKPT), stop_day=DAYS + 1)
    print(json.dumps(dict(stage="start", info=info if out is None else "ran to the end", cpu_s=round(time.process_time()
                                                                                                    - c0, 1))))


def decide(n):
    _prop = PK.PKGFNAuthors._propose
    c0 = time.process_time()

    def _propose(self, v, k):
        if time.process_time() - c0 > CPU_CAP:
            raise Stop(f"CPU cap {CPU_CAP} s reached on day {v['now_h'] / 24:.2f}")
        d0 = self.counts.get("pk_decisions", 0) if hasattr(self, "counts") else 0
        out = _prop(self, v, k)
        if self.counts.get("pk_decisions", 0) > d0:
            rec = dict(self.last_decision)
            rec["actions"] = [{kk: x for kk, x in a.items() if not kk.startswith("_") or kk in ("_pk", "_acq")}
                              for a in out if a.get("_pk")]
            rec["counts"] = {kk: self.counts[kk] for kk in self.counts if kk.startswith(("pk_", "mapped"))}
            print("DECISION", json.dumps(rec, default=str), flush=True)
            with open(HERE / "decisions.jsonl", "a") as fh:
                fh.write(json.dumps(rec, default=str) + "\n")
            if self.counts["pk_decisions"] >= n:
                raise Stop(f"{n} decisions")
        return out

    PK.PKGFNAuthors._propose = _propose
    try:
        B6.simulate(cfg(), ckpt=str(CKPT), stop_day=DAYS + 1)
        print("ran without stopping")
    except Stop as e:
        print("STOP:", e)
    print(json.dumps(dict(stage="decide", cpu_s=round(time.process_time() - c0, 1),
                          stats={k: {kk: round(x, 2) for kk, x in s.items()} for k, s in PK.STATS.items()})))


if __name__ == "__main__":
    if sys.argv[1] == "start":
        start()
    else:
        decide(int(sys.argv[2]))
