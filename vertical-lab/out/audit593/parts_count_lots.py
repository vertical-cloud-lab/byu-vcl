"""Count, from the committed parts6 rows, the policy's lots that never became a bars set (failed: powder short),
per part and arm. Usage: python count_lots.py <runs.jsonl>"""
import json, sys, collections
import numpy as np
rows = [json.loads(l) for l in open(sys.argv[1])]
g = collections.defaultdict(list)
for r in rows:
    c = r["counts"]
    g[(r["part"], r["arm"], r["days"])].append(c)
print(f"{'part':16s} {'arm':12s} {'days':>5s} {'n':>3s} {'lots':>7s} {'bars':>6s} {'full':>6s} {'stop':>5s} {'lots-no-bars %':>14s} {'runs/lot':>8s}")
for (p, a, d), cs in sorted(g.items()):
    lots = np.mean([c["lots"] for c in cs]); bars = np.mean([c["bars"] for c in cs])
    full = np.mean([c["bars_full"] for c in cs]); st = np.mean([c["stopped"] for c in cs])
    runs = np.mean([c["runs"] for c in cs])
    # bars come from lots (one bars per 'then' lot; pKGFN also puts bars on lots on hand), so lots-bars is a floor
    fl = np.mean([max(c["lots"] - c["bars"], 0) / max(c["lots"], 1) for c in cs]) * 100
    print(f"{p:16s} {a:12s} {d:5d} {len(cs):3d} {lots:7.1f} {bars:6.1f} {full:6.1f} {st:5.1f} {fl:14.1f} {runs/max(lots,1):8.2f}")
