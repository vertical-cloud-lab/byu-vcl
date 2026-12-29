"""Copper designs started (blend screens), deposits and demonstrated alloys by arm, tier 1 (r6_) and round 6c/6g
event logs. Usage: python starts_by_arm.py <events dir>"""
import collections, glob, json, lzma, os, sys, statistics as st
d = sys.argv[1]
agg = collections.defaultdict(list)
for p in sorted(glob.glob(os.path.join(d, "r6*_s*.json.xz"))):
    n = os.path.basename(p)[:-8]
    if "_d" in n.split("_s")[-1] or ("bofn3" not in n and "pkgfn3" not in n and "_fast_" not in n):
        continue
    E = json.load(lzma.open(p))
    blends = {e["design"] for e in E["events"] if e["campaign"] == "onr_cu" and e["what"] == "blend_ded" and e["t0_h"] <= E["meta"]["horizon_days"] * 24}
    demo = [r for r in E["results"] if r["campaign"] == "onr_cu" and r["type"] == "demonstrated"]
    demo_al = [r for r in E["results"] if r["campaign"] == "flaime_al" and r["type"] == "demonstrated"]
    best = max([r["u_true"] for r in demo], default=0.0)
    grp = n.rsplit("_s", 1)[0]
    agg[grp].append((len(blends), len(demo), best, len(demo_al)))
print("group | runs | median Cu designs blend-screened | median Cu alloys demonstrated | median best Cu u_true | median Al demonstrated")
for g, rows in sorted(agg.items()):
    print(g, "|", len(rows), "|", st.median(r[0] for r in rows), "|", st.median(r[1] for r in rows), "|",
          round(st.median(r[2] for r in rows), 3), "|", st.median(r[3] for r in rows))
