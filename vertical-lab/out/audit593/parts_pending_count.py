"""Pending work as each parts6 BO arm sees it (policies.in_flight_designs) against the work really in progress
(the engine's event heap), at every decision of a run; and how many new-lot proposals land within the planner's own
exclusion radius (0.12) of in-progress work its pending set missed. Usage: python pending_count.py TREE PART DAYS SEED"""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np
from twin.parts6 import engine as E, policies as P

part, days, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])


def true_pending(run):
    out = []
    for _, _, kind, d in run.heap:
        if kind == "lot":
            L = run.lots[d["lot"]]
            u = L.get("then") if L.get("then") is not None else L.get("plan")
            if u is not None:
                out.append(np.asarray(u, float))
        elif kind == "tensile":
            out.append(np.asarray(d["u"], float))
        elif kind == "bars_full":
            out.append(np.asarray(run.bars[d["i"]]["u"], float))
    return out


def close(u, us, r=0.12):
    return any(np.linalg.norm(u - v) < r for v in us)


for arm in ("gp", "bofn", "pkgfn"):
    run = E.Run(part, arm, seed, days=days)
    pol = P.ARMS[arm](run, seed)
    st = dict(dec=0, true=0, seen=0, missed=0, stale=0, props=0, dup=0)
    orig = pol.decide

    def decide(r, t, free, orig=orig, st=st):
        tp = true_pending(r)
        fl = P.in_flight_designs(r)
        st["dec"] += 1
        st["true"] += len(tp)
        st["seen"] += len(fl)
        st["missed"] += sum(1 for u in tp if not close(u, fl, 1e-9))
        st["stale"] += sum(1 for u in fl if not close(np.asarray(u, float), tp, 1e-9))
        acts = orig(r, t, free)
        for a in acts or []:
            if a["kind"] == "lot":
                u = a.get("then") if a.get("then") is not None else a.get("plan")
                if u is None:
                    continue
                st["props"] += 1
                missed = [v for v in tp if not close(v, fl, 1e-9)]
                if close(np.asarray(u, float), missed):
                    st["dup"] += 1
        return acts

    pol.decide = decide
    rep = run.run(pol)
    d = max(st["dec"], 1)
    print(f"{part} {arm:6s} s{seed} {days}d: decisions {st['dec']}, mean in progress {st['true']/d:.1f}, "
          f"mean in its pending set {st['seen']/d:.1f}, mean in progress but not pending {st['missed']/d:.1f}, "
          f"mean pending but not in progress (stale) {st['stale']/d:.1f}; new-lot proposals {st['props']}, "
          f"within 0.12 of missed in-progress work {st['dup']}; stopped sets {rep['counts']['stopped']}")
