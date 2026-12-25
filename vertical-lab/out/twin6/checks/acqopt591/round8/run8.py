"""One paired row of round 8 (issue 591): a one-year run with every design traced and, at fixed dates, the alloy each
arm would recommend (item 4).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/run8.py LAB POLICY SEED DAYS OUT_DIR [opt=value ...]

Runs ``bench6.simulate`` as round 7's ``trace_row.py`` does (round 6c, generous stock, the HPC stream at 64x), with
round 7's and round 8's audit switches on (``a7=edge,lots,targets,ids,keyed,routes`` unless given): scatter from the part's own
settings, a design keyed by composition and settings, each seed's own targets, the stream's own ids and every draw
keyed to its object, so the arms at one seed face the same luck.

**The recommendation rule (item 4), the same for every arm.** On ``REC_DAYS`` the run pauses (``Twin6._stop``, which
returns False here, so nothing is saved and the run goes on unchanged; the random states of torch, numpy and Python are
restored after) and, for each campaign, fits gpbo7's quantity models (``bo7.Fit``: one BoTorch ``SingleTaskGP`` per
measured quantity, a fresh MAP fit) to the arm's own measurements in its own view that day, whatever the arm is, and
scores each new alloy it has tested by the posterior mean of the planner's utility with the density bar and the
crack-free rule as hard constraints (``bo7.recommend``). Copper's corrosion term is gpbo7's (each coupon's long-term
rate against the stated reference) for every arm. The recommended alloy is the one with the largest; its true utility
is the twin's own score of its tested part (``Campaign.demonstrated``, hidden from every planner), beside the best true
utility among all the new alloys tested by then. The hook's CPU is timed apart and left out of the run's.

Writes ``OUT_DIR/NAME.row.pkl.xz`` (the row), ``NAME.trace.json.xz`` (every design: lots, runs, builds, tests and the
truth beside them), ``NAME.rec.json`` (the recommendations) and, for planners that log (``TWIN_ACQOPT_LOG``), the
decision logs under ``OUT_DIR/logs_NAME/``. Everything is simulated.
"""
import json
import lzma
import os
import pickle
import random
import sys
import time
from pathlib import Path

a = [x for x in sys.argv[1:] if not x.startswith("--") and "=" not in x]
kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x and not x.startswith("--"))
lab, policy, seed, days, out_dir = a[0], a[1], int(a[2]), int(a[3]), Path(a[4])
out_dir.mkdir(parents=True, exist_ok=True)
NAME = f"{lab}_{policy}_s{seed}"
os.environ["TWIN6_DAYS"] = str(days)
os.environ.setdefault("TWIN_ACQOPT_LOG", str(out_dir / f"logs_{NAME}"))
import numpy as np                                      # noqa: E402
import torch                                            # noqa: E402

torch.set_num_threads(1)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, ".")
from twin import bench6 as B6                          # noqa: E402
from twin import spaces as SP                          # noqa: E402
from twin.opt import acqopt as AO                      # noqa: E402
from twin.opt import bo7                               # noqa: E402
import trace8                                          # noqa: E402

REC_DAYS = tuple(int(x) for x in kv.pop("rec_days", "120,150,180,210,240,270,300,330,365").split(","))
A7 = kv.pop("a7", "edge,lots,targets,ids,keyed,routes")


class _CuRef:
    """gpbo7's copper rule for every arm's data (``bo7.cu_reference``)."""

    @staticmethod
    def cu_ref_rate(v):
        return bo7.cu_reference(v)


def _is_ref(space, comp, refs):
    return any(all(abs(comp.get(e, 0.0) - r[e]) < 0.06 for e in r) for r in refs)


def rows_with_designs(c, v, dom):
    """bo7's data for a view (``data_al``/``data_cu``) and the design id behind each baseline row (each tested part),
    in the same order."""
    al = c.key == "flaime_al"
    D = bo7.data_al(None, v, dom) if al else bo7.data_cu(_CuRef, v, dom)
    dids = []
    if al:
        tested = {t["build"] for t in v["tests"] if t.get("build") is not None}
        for bid, B in v["builds"].items():
            if bid in tested:
                dids.append(B["design"])
    else:
        for did, Dp in v["deposits"].items():
            if Dp.get("lot") is None:
                continue
            if Dp["mode"] == "blown_large" and isinstance(Dp.get("tensile"), dict) and \
                    isinstance(Dp.get("immersion"), dict):
                dids.append(Dp["design"])
    assert len(dids) == len(D.base), (len(dids), len(D.base))
    return D, dids


def recommend_now(tw, g):
    out = {}
    for k, c in tw.campaigns.items():
        t0 = time.process_time()
        space = SP.SPACES[k]
        dom = AO.Domain(space)
        v = c.view(g)
        D, dids = rows_with_designs(c, v, dom)
        refs = [{e: w.get(e, 0.0) for e in space.elements} for w in SP.REFERENCE[k].values()]
        new = {did for did in set(dids) if not _is_ref(space, c.designs[did]["composition"], refs)}
        dem = [d for d in c.demonstrated if d["t_h"] <= g + 1e-9 and d["design"] in new]
        best_true = max((d["u"] for d in dem), default=0.0)
        rec = dict(day=round(g / 24.0, 3), n_tested=len(new), best_true=round(float(best_true), 4),
                   rows={q: len(D.q[q][1]) for q in D.q})
        names = bo7.AL_OUT if k == "flaime_al" else bo7.CU_OUT
        if not new or any(len(D.q[q][1]) < 2 for q in names):
            rec.update(rec=None, why="fewer than 2 rows of a quantity, or no new alloy tested")
            rec["cpu_s"] = round(time.process_time() - t0, 2)
            out[k] = rec
            continue
        models = {}
        for i, q in enumerate(names):
            f = bo7.Fit(q, "gp", growth=0.0, n_min=1, seed=int(c.spec.seed) * 31 + i)
            f.update(np.array(D.q[q][0]), np.array(D.q[q][1]))
            models[q] = f.model
        ref_rate = getattr(D, "cu_ref", (None, bo7.CU_REF_STATED))[1]
        val = bo7.recommend(k, models, np.array(D.base), dom, ref_rate=ref_rate, mc=512, seed=0)
        by = {}
        for did, x in zip(dids, val):
            if did in new:
                by.setdefault(did, []).append(float(x))
        score = {did: float(np.mean(xs)) for did, xs in by.items()}
        best = max(score, key=lambda d: (score[d], -d))
        tu = [d["u"] for d in c.demonstrated if d["design"] == best and d["t_h"] <= g + 1e-9]
        rec.update(rec=int(best), rec_post=round(score[best], 4), rec_true=round(float(np.mean(tu)), 4) if tu else None,
                   rec_true_parts=[round(float(x), 4) for x in tu], rec_measured=None,
                   top5=[[int(d), round(score[d], 4)] for d in sorted(score, key=lambda d: -score[d])[:5]])
        rec["cpu_s"] = round(time.process_time() - t0, 2)
        out[k] = rec
    return out


REC, HOOK = [], dict(cpu_s=0.0)


def _hook(g, _days=tuple(d * 24.0 for d in REC_DAYS)):
    if g % 24.0 or g not in _days:
        return False
    t0 = time.process_time()
    st = (torch.get_rng_state(), np.random.get_state(), random.getstate())
    try:
        REC.append(recommend_now(_hook.tw, g))
    except Exception as e:                                # noqa: BLE001 (reported, never stops the run)
        REC.append({"day": g / 24.0, "error": repr(e)})
    finally:
        torch.set_rng_state(st[0])
        np.random.set_state(st[1])
        random.setstate(st[2])
    HOOK["cpu_s"] += time.process_time() - t0
    return False


_orig_init = None


def _r6f(tw):
    """Round 6f's report: the hours each campaign's planner was charged for its own computing (``think``), the delays
    that caused, and its GP rows (the fairness table's thinking time)."""
    try:
        from twin import round6c as R6C
        return R6C.report6f(tw) if (tw.r6c.get("uncap") or tw.r6c.get("think")) else None
    except Exception as e:                                   # noqa: BLE001
        return dict(error=repr(e))


def main():
    global _orig_init
    cfg = B6._cfg(lab, "parallel" if lab == "vertical" else "external", policy, "generous", seed, r6c=True,
                  **(dict(a7=A7) if A7 not in ("", "none") else {}), **kv)
    # the hook needs the twin: wrap the class's run so that ``_stop`` is set on the instance bench6 builds
    from twin import round6c as R6C
    cls = R6C.Twin6c
    run0 = cls.run

    def run(self, *aa, **kw):
        _hook.tw = self
        self._stop = _hook
        return run0(self, *aa, **kw)

    cls.run = run
    t0, c0 = time.time(), time.process_time()
    out, tw = B6.simulate(cfg)
    cls.run = run0
    wall, cpu = time.time() - t0, time.process_time() - c0
    print(B6.run_id(cfg), round(wall, 1), "s", flush=True)
    for k, c in out["campaigns"].items():
        print(k, "best_new", c["best_new"], "tested", c["n_new_alloys"], flush=True)
    with lzma.open(out_dir / f"{NAME}.row.pkl.xz", "wb") as fh:
        pickle.dump(out, fh)
    tr = dict(cfg=cfg, run_id=B6.run_id(cfg), wall_s=round(wall, 1), cpu_s=round(cpu, 1),
              cpu_hook_s=round(HOOK["cpu_s"], 1), cpu_run_s=round(cpu - HOOK["cpu_s"], 1),
              keyed7=tw.keyed_report() if hasattr(tw, "keyed_report") else None,
              r6f=_r6f(tw),
              campaigns={k: trace8.trace_campaign(c) for k, c in tw.campaigns.items()})
    with lzma.open(out_dir / f"{NAME}.trace.json.xz", "wt") as fh:
        json.dump(tr, fh, default=str)
    (out_dir / f"{NAME}.rec.json").write_text(json.dumps(dict(name=NAME, cfg=cfg, rec_days=REC_DAYS, rec=REC,
                                                               cpu_hook_s=round(HOOK["cpu_s"], 1),
                                                               cpu_run_s=round(cpu - HOOK["cpu_s"], 1)), indent=1))
    print("written", NAME, "cpu_run_s", round(cpu - HOOK["cpu_s"], 1), "hook", round(HOOK["cpu_s"], 1), flush=True)


if __name__ == "__main__":
    main()
