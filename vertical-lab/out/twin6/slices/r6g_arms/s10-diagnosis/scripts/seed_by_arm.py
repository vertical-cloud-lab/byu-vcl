"""Every finished r6g_arms row: the best new alloy per campaign at days 730, 1096 and 1826, by arm and seed, and seed
10's rank within each arm. Shows whether seed 10's aluminum is good in every arm (an easy world) or only in the
stuck arm. Usage: seed_by_arm.py VERTICAL_LAB_DIR OUT.json"""
import glob, json, sys
from collections import defaultdict
ROOT = sys.argv[1]
by = defaultdict(dict)
for p in sorted(glob.glob(f"{ROOT}/out/twin6/runs/g_arms.slice-r6g_arms-*.jsonl")):
    for line in open(p):
        if not line.strip():
            continue
        r = json.loads(line)
        c = r["cfg"]
        arm = f'{c["lab"]}_{c["plan"]}_{c["policy"]}_{c["stock"]}'
        by[arm][c["seed"]] = {k: r["campaigns"][k]["curve_new"] for k in r["campaigns"]}


def at(curve, day):
    b = 0.0
    for d, _, best in curve:
        if d <= day:
            b = best
    return b


res = {}
for arm in sorted(by):
    seeds = by[arm]
    out = {}
    for k in ("flaime_al", "onr_cu"):
        for day in (730, 1096, 1826):
            vals = sorted(((at(cv[k], day), s) for s, cv in seeds.items()), reverse=True)
            rank = next((i + 1 for i, (_, s) in enumerate(vals) if s == 10), None)
            out[f"{k}@{day}"] = dict(n=len(vals), s10=round(at(seeds[10][k], day), 4) if 10 in seeds else None,
                                     rank_s10=rank, median=round(sorted(v for v, _ in vals)[len(vals) // 2], 4),
                                     max=round(vals[0][0], 4), max_seed=vals[0][1])
    res[arm] = out
    print(arm, len(seeds), "seeds")
    for key, v in out.items():
        print(f"   {key:16s} s10={v['s10']} rank={v['rank_s10']}/{v['n']} median={v['median']} max={v['max']} (s{v['max_seed']})")
json.dump(res, open(sys.argv[2], "w"), indent=1)
