"""Each run's newest kept save, from keepcheck.py CSVs: plan, job, run, saves kept, their bytes, and the newest save's
UTC stamp, simulated day, bytes, sha256 and path.  python newest.py OUT.csv SAVES.csv [...]"""
import csv, sys
from collections import defaultdict
runs = defaultdict(list)
for p in sys.argv[2:]:
    for r in csv.DictReader(open(p)): runs[(r["plan"], r["job"], r["run_id"])].append(r)
cols = ["plan", "job", "run_id", "saves_kept", "saves_bytes", "newest_saved_utc", "newest_day", "newest_bytes", "newest_sha256", "newest_path"]
with open(sys.argv[1], "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(cols)
    for (plan, job, rid), rs in sorted(runs.items(), key=lambda x: (x[0][0], int(x[0][1] or 0), x[0][2])):
        rs.sort(key=lambda r: r["saved_utc"]); n = rs[-1]
        w.writerow([plan, job, rid, len(rs), sum(int(r["bytes"]) for r in rs), n["saved_utc"], n["day"], n["bytes"], n["sha256"], n["path"]])
print(f"{len(runs)} runs")
