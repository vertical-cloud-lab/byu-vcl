"""Dec 4 pilot: one run, a summary line appended to a JSONL file. args: OUT lab stock policy seed days scale dec4"""
import json, os, sys, time
os.environ.setdefault("TWIN_PIN", "portable"); os.environ.setdefault("PYTHONHASHSEED", "0")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4]))
from twin import bench6 as B
out_f, lab, stock, pol, seed, days, scale, d4 = sys.argv[1:9]
plan = "parallel" if lab == "vertical" else "external"
cfg = B._cfg(lab, plan, pol, stock, int(seed), days=int(days), hpc=dict(scale=float(scale)), dec4=d4)
t0, c0 = time.time(), time.process_time()
out, tw = B.simulate(cfg)
r6 = out["r6"]
row = dict(run_id=B.run_id(cfg), lab=lab, stock=stock, policy=pol, seed=int(seed), days=int(days), scale=float(scale),
           dec4=d4, cpu=round(time.process_time() - c0, 1), wall=round(time.time() - t0, 1),
           campaigns={k: {kk: c[kk] for kk in ("best_new", "n_lots", "n_builds", "spent", "n_new_alloys",
                                               "n_new_demonstrated", "status", "stops", "refused")}
                      | dict(to_T={t: (v or {}).get("day") for t, v in c["spend_to_target"].items()},
                             per_alloy=c["per_alloy"])
                      for k, c in out["campaigns"].items()},
           spend_totals=r6["spend"]["totals"], dec4_report=r6.get("dec4"),
           idle=r6.get("idle", {}).get("summary") if isinstance(r6.get("idle"), dict) else None)
with open(out_f, "a") as fh:
    fh.write(json.dumps(B.B2._jsonable(row)) + "\n")
print(json.dumps({k: row[k] for k in ("run_id", "cpu", "wall")}), flush=True)
