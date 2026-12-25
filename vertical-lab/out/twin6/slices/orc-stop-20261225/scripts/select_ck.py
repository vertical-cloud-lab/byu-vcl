#!/usr/bin/env python3
"""Pick one kept save per plan for the three-year read test: past day 1100, the smallest such file; for a plan with
finished runs, one of those (so the read can be checked against its row). Prints tab-separated lines:
plan, job, run id, day, bytes, sha256, path (~ or archive:), row file or '-'."""
import csv, glob, json, os, sys
from pathlib import Path
HOME = str(Path.home())
rows = list(csv.DictReader(open(sys.argv[1])))
plans = sys.argv[2:]
user = os.environ.get("USER", "")
for name in plans:
    d = Path(HOME) / "vcl_hpc" / "twin6" / name
    done = {}
    for f in glob.glob(str(d / "jobs" / "job-*" / "vertical-lab" / "out" / "twin6" / "runs" / f"*.slice-{name}-*.jsonl")):
        if f.endswith(".errors.jsonl"):
            continue
        for ln in open(f):
            try:
                r = json.loads(ln)
            except Exception:
                continue
            c = r["cfg"]
            done.setdefault(f, set()).add(json.dumps(c, sort_keys=True))
    cand = [r for r in rows if r["plan"] == name and r["day"] not in ("", "None") and float(r["day"]) >= 1100]
    fin_runs = {}
    if done:
        sys.path.insert(0, str(d / "jobs" / "job-1" / "vertical-lab"))
        from twin import bench6 as B6  # noqa
        for f, cfgs in done.items():
            for c in cfgs:
                fin_runs[B6.run_id(json.loads(c))] = f
        sys.path.pop(0)
        for m in [m for m in list(sys.modules) if m == "twin" or m.startswith("twin.")]:
            del sys.modules[m]
    fc = [r for r in cand if r["run_id"] in fin_runs]
    pick = min(fc or cand, key=lambda r: (float(r["day"]) > 1300, int(r["bytes"])), default=None)
    if pick is None:
        print(f"{name}\t-\tno save past day 1100"); continue
    p = pick["path"]
    print("\t".join([name, pick["job"], pick["run_id"], pick["day"], pick["bytes"], pick["sha256"], p,
                     fin_runs.get(pick["run_id"], "-").replace(HOME, "~")]))
