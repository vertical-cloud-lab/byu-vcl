"""The paired `gpbo_ga` run replayed from its own decision log, so that its failed designs can be traced (issue 591,
round 7, step 1).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/replay_ga.py LOGDIR LAB SEED DAYS OUT_PREFIX

The paired automated run of the fixed `gpbo_ga` (paired/logs/gpbo_ga_vert/) stopped at day 362 on a logger bug, so it
has no row: only its decision logs (both campaigns: every search's three picks, their generator seeds and evaluation
counts, every 20th decision's GP rows). Rerunning it here does not remake it, because a GP run differs from one CPU
model to another (the GP's last bits differ and the GA amplifies them; old `gpbo` gave 0.665 here against 0.783 on the
AMD EPYC 7763, while random search, which fits no model, reproduced exactly). So this runs the same row through
``trace_row.py`` with every search of ``gpbo_ga._Opt._batch`` replaced by the picks the original search returned. The
engine, the old planner's start, the GP fits and every think charge but the search's are the run's own. The search's
charge (``opt_acq_s``) needs the split of each pick's evaluations between the GA and the polish, which the log does not
keep: the GA's share is taken as its feasible share of 61 generations of 96, from the nearest decision whose GA
populations were saved. That changes each decision's charge by well under a second (a submit time by under 1e-3 h).

Past the log's last decision (the run stopped there) the planner starts no new designs, and every design already
started carries on to the year's end. Every replayed decision is checked against the log: the same campaign and decision index at the same day (to 1e-3),
the same rows, results, failed designs and designs pending. ``OUT_PREFIX.replay.json`` lists the checks and the
first mismatch, after which the trace is no longer the original run. The generator seeds are compared too, but only
as a note: they seed the search alone, which is replayed. Hand-written because nothing built in replays a
policy's logged actions inside this engine. Everything is simulated.
"""
import json
import lzma
import runpy
import sys
from pathlib import Path

import numpy as np

logdir, lab, seed, days, prefix = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
from twin.opt import gpbo_ga as GG          # noqa: E402

LOG, FEAS = {}, {}
for d in sorted(Path(logdir).iterdir()):
    f = d / "decisions.jsonl.xz"
    if not f.exists():
        continue
    recs = [json.loads(x) for x in lzma.open(f, "rt")]
    camp = recs[0]["campaign"]
    LOG[camp] = recs
    fs = {}
    for z in sorted(d.glob("d*.npz")):
        k = int(z.stem[1:])
        a = np.load(z)
        cv = [a[f"pick{i}_pop_CV"] for i in range(3) if f"pick{i}_pop_CV" in a.files]
        if cv:
            fs[k] = float(np.mean([np.mean(c <= 0) for c in cv]))
    FEAS[camp] = fs

CHECK = dict(n=0, mismatch=None, seed_mismatch=None, seeds_ok=0, seeds_bad=0, by_campaign={})
GA_MAX = 96 * 61


def _feas(camp, i):
    fs = FEAS.get(camp) or {}
    if not fs:
        return 0.9
    k = min(fs, key=lambda j: abs(j - i))
    return fs[k]


def _batch(self, post, best, cost, seedZ, U_made):
    camp, i = self.key, self.n_dec
    recs = LOG[camp]
    st = CHECK["by_campaign"].setdefault(camp, dict(n=0))
    if i >= len(recs):
        # past the log's end (the run stopped there): no new designs from here, every started one carries on
        st["beyond_log"] = st.get("beyond_log", 0) + 1
        st.setdefault("beyond_day", round(self._now_h / 24.0, 4))
        self._replay_rec = None
        return [], post, 0, 0, 0, 0
    rec = recs[i]
    out, n_eval, n_ga, n_pol = [], 0, 0, 0
    f = _feas(camp, i)
    for j, p in enumerate(rec["picks"]):
        gseed = int(self.opt_rng.integers(1 << 30))
        if gseed == int(p["seed"]):         # the search's seed only: a different one changes nothing replayed
            CHECK["seeds_ok"] += 1
        else:
            CHECK["seeds_bad"] += 1
            CHECK["seed_mismatch"] = CHECK["seed_mismatch"] or dict(campaign=camp, idx=i, pick=j, got=gseed,
                                                                    log=p["seed"])
        z = np.array(p["z"], float)
        parts = {k: np.array([p[k]]) for k in ("mu", "sd", "log_ei", "cost")}
        res = dict(z=z, value=p["value"], source=p["source"], ga_value=p.get("ga_value"), ga_s=p.get("ga_s"),
                   polish_s=p.get("polish_s"), polish=p.get("polish"), log=[])
        ne = int(p["n_eval"])
        g = min(ne, int(round(f * GA_MAX)))
        n_eval, n_ga, n_pol = n_eval + ne, n_ga + g, n_pol + ne - g
        out.append(dict(z=z, res=res, parts=parts, gseed=gseed, n_eval=ne, best=p["best"]))
    st["n"] += 1
    CHECK["n"] += 1
    if CHECK["n"] % 50 == 0:
        print("replayed", CHECK["n"], camp, i, rec["day"], "mismatch" if CHECK["mismatch"] else "ok", flush=True)
    self._replay_rec = rec
    return out, post, n_eval, n_ga, n_pol, len(out)


def _log_decision(self, v, X, y, Xp, post0, cost, seedZ, picks, logs, t_fit, wall, n_eval):
    rec = self._replay_rec
    if rec is None:
        return
    day = round(v["now_h"] / 24.0, 4)
    got = dict(day=day, n=int(len(y)), pending=int(len(Xp)), n_failed=self._work_rec.get("n_failed"),
               n_obs=self._work_rec.get("n_obs"))
    want = dict(day=rec["day"], n=rec["n"], pending=rec["pending"], n_failed=rec.get("n_failed"),
                n_obs=rec.get("n_obs"))
    ok = abs(got["day"] - want["day"]) < 1e-3 and all(got[k] == want[k] for k in ("n", "pending", "n_failed", "n_obs"))
    if not ok and CHECK["mismatch"] is None:
        CHECK["mismatch"] = dict(campaign=self.key, idx=rec["idx"], why="state", got=got, log=want)
    CHECK["by_campaign"][self.key]["last"] = dict(idx=rec["idx"], **got)


_propose = GG._Opt.propose


def propose(self, v, n):
    self._now_h = v["now_h"]
    return _propose(self, v, n)


GG._Opt._batch = _batch
GG._Opt._log_decision = _log_decision
GG._Opt.propose = propose

sys.argv = [str(HERE / "trace_row.py"), lab, "gpbo_ga", str(seed), str(days), prefix]
try:
    runpy.run_path(str(HERE / "trace_row.py"), run_name="__main__")
finally:
    CHECK["logged"] = {k: len(v) for k, v in LOG.items()}
    Path(prefix + ".replay.json").write_text(json.dumps(CHECK, indent=1))
    print(json.dumps(CHECK)[:2000], flush=True)
