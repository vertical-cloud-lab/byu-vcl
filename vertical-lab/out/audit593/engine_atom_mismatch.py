"""Do the lots' actual atomizer settings (L['proc']) match what a planner reads for them (v['design_inputs'][did])?"""
import os, sys, time, json
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
from twin import bench6 as B6
from twin import spaces
pol, days, lab = sys.argv[1], int(sys.argv[2]), sys.argv[3]
r6g = len(sys.argv) > 4 and sys.argv[4] == "r6g"
plan = "parallel" if lab == "vertical" else "external"
kw = dict(r6c=True, hpc=1)
if r6g:
    kw["r6g"] = True
cfg = B6._cfg(lab, plan, pol, "generous", 0, **kw)
os.environ["TWIN6_DAYS"] = str(days)
t = time.time()
out, tw = B6.simulate(cfg)
print(pol, days, lab, "r6g" if r6g else "r6c", "s", round(time.time() - t, 1))
names = [v.name for v in spaces.ATOMIZER]
for k, c in tw.campaigns.items():
    v = c.view(tw.h)
    n = mis = 0
    ex = None
    for lid, L in c.lots.items():
        if L.get("gas"):
            continue
        n += 1
        di = v["design_inputs"][L["design"]]
        if any(abs(float(di.get(x, float("nan"))) - float(L["proc"][x])) > 1e-9 for x in names):
            mis += 1
            if ex is None:
                ex = dict(lot=lid, design=L["design"], actual={x: round(L["proc"][x], 3) for x in names},
                          design_inputs={x: round(float(di.get(x, float('nan'))), 3) for x in names})
    print(k, "lots", n, "atomizer settings != design_inputs:", mis, "example:", json.dumps(ex))
