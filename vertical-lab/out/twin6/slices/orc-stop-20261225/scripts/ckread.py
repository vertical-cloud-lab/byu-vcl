#!/usr/bin/env python3
"""Read a round 6 twin checkpoint without running it: the first three years' results as a run that ended then would
report them. Run from a plan job's worktree (vertical-lab), in the plan's pinned environment, on a COPY of the save.
  python ckread.py COPY.ckpt.xz OUT.json [ROW_FILE]
It loads the save (twin/ckpt6.py), asks the twin for its summary (Twin.summary, what run() returns at its end), and
rebuilds what bench6.simulate makes of it at a run's end: each campaign's new alloys and best-new curve
(curve_new), the target days (like6.targets: T1, T2, T3, as B2.hit reads them), the best new alloy and new alloys
tested at days 730 and 1096 (round6c.at_day), the days within 5/2/1 % of the oracle's best, and the money as of each
readout (round6c.spend_as_of). With ROW_FILE (a slice's rows), a finished run's row is compared with it."""
import json, os, sys, time
sys.path.insert(0, os.getcwd())
t0 = time.time()
src, out_path = sys.argv[1], sys.argv[2]
row_file = sys.argv[3] if len(sys.argv) > 3 else None
from twin import ckpt6
from twin import bench2 as B2
from twin import like6 as L6
from twin import round6c as R6C
from twin import spaces as SP
st = ckpt6.load(src)
t_load = time.time() - t0
tw = st["tw"]
ckpt6.set_globals_state(st["globals"])
H = 24.0
day = tw._loop["g"] / H
s = tw.summary()
T = L6.targets()
o = json.loads((B2.OUT / "oracle.json").read_text())
oracle = {k: o[k]["best_found"]["utility"] for k in ("flaime_al", "onr_cu")}
res = dict(run_id=st["run_id"], horizon_days=st["days"], day=round(day, 3), load_s=round(t_load, 1),
           segments=st.get("segments"), campaigns={}, at={}, targets=T)
out = dict(campaigns={})
for k in tw.campaigns:
    c = s[k]
    camp = tw.campaigns[k]
    refs = [{e: w.get(e, 0.0) for e in SP.SPACES[k].elements} for w in SP.REFERENCE[k].values()]
    dem = []
    for d in c["demonstrated"]:
        d = dict(d)
        comp = camp.designs[d["design"]]["composition"]
        d["ref"] = any(all(abs(comp.get(e, 0.0) - r[e]) < 0.06 for e in r) for r in refs)
        dem.append(d)
    new = sorted([d for d in dem if not d["ref"]], key=lambda d: d["t_h"])
    best, curve = 0.0, []
    for d in new:
        best = max(best, d["u"])
        curve.append((round(d["t_h"] / 24.0, 3), round(d["spent"], 2), round(best, 4)))
    out["campaigns"][k] = dict(demonstrated=dem, curve_new=curve)
    hits = {}
    for tn in ("T1", "T2", "T3"):
        h = B2.hit(curve, T[tn][k], 2)
        hits[tn] = None if h is None else h[0]
    within = {f"{p:g}": next((d for d, _, b in curve if b >= (1.0 - p) * oracle[k] - 1e-12), None) for p in (0.05, 0.02, 0.01)}
    lag = max([R6C.known_h(d) - d["t_h"] for d in dem] or [0.0]) / 24.0
    res["campaigns"][k] = dict(n_demonstrated=len(dem), n_new_alloys=len({d["design"] for d in new}),
                               best_new_by_ckpt=best, target_day=hits, within_day=within,
                               curve_new_to_1096=[x for x in curve if x[0] <= 1096.0],
                               last_result_day=curve[-1][0] if curve else None, max_review_lag_days=round(lag, 3))
for D in (730, 1096):
    if D > day:
        continue
    known = R6C.at_day(out, D)
    at = R6C.spend_as_of(tw, D)
    res["at"][str(D)] = dict(campaigns={k: dict(best_new=known[k]["best_new"], n_new_alloys=known[k]["n_new_alloys"],
                                                spend=round(sum(at["campaigns"][k].values()), 2)) for k in known},
                             lab_spend=round(sum(at["lab"].values()), 2))
if row_file:
    from twin import bench6 as B6
    row = None
    for ln in open(row_file):
        r = json.loads(ln)
        if B6.run_id(r["cfg"]) == st["run_id"]:
            row = r
    cmp = {}
    if row is not None:
        for D in res["at"]:
            rr = row["readouts"]["at"][D]
            for k in res["at"][D]["campaigns"]:
                a, b = res["at"][D]["campaigns"][k], rr["campaigns"][k]
                cmp[f"{D}/{k}/best_new"] = [a["best_new"], b["best_new"], a["best_new"] == b["best_new"]]
                cmp[f"{D}/{k}/n_new_alloys"] = [a["n_new_alloys"], b["n_new_alloys"], a["n_new_alloys"] == b["n_new_alloys"]]
                sb = round(sum(b["spend"].values()), 2)
                cmp[f"{D}/{k}/campaign_spend"] = [a["spend"], sb, abs(a["spend"] - sb) < 0.02]
        for k in res["campaigns"]:
            rc = [tuple(x) for x in row["campaigns"][k]["curve_new"] if x[0] <= day]
            mine = [tuple(x) for x in out["campaigns"][k]["curve_new"]]
            cmp[f"curve_new/{k}/to_ckpt_day"] = [len(mine), len(rc), mine == rc]
            for tn in ("T1", "T2", "T3"):
                h = B2.hit([tuple(x) for x in row["campaigns"][k]["curve_new"]], T[tn][k], 2)
                hd = None if h is None else h[0]
                mine_d = res["campaigns"][k]["target_day"][tn]
                ok = (mine_d == hd) if (hd is not None and hd <= day) else (mine_d is None)
                cmp[f"target/{k}/{tn}"] = [mine_d, hd, ok]
        res["row_check"] = dict(found=True, all_match=all(v[2] for v in cmp.values()), checks=cmp)
    else:
        res["row_check"] = dict(found=False)
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(out_path, "w"), indent=1, default=str)
print(json.dumps({k: res[k] for k in ("run_id", "day", "load_s", "seconds")}), json.dumps(res.get("at")), json.dumps({k: v["target_day"] for k, v in res["campaigns"].items()}),
      json.dumps({kk: vv for kk, vv in (res.get("row_check") or {}).items() if kk != "checks"}))
