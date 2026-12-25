"""NET-1 evidence: when each BOFN/pKGFN node's training rows first exceed gp.Node.max_n (300 after Net3.__init__),
from the committed event logs. Rows per result follow BOFN.datasets: Al print = 9 cubes per build; Cu ded = up to 4
blocks per blend or small deposit; every other node one row per result. Usage: python count_node_rows.py <events dir>"""
import collections, glob, json, lzma, os, sys

CAP = 300
d = sys.argv[1] if len(sys.argv) > 1 else "out/twin6/events"
rows = []
for p in sorted(glob.glob(os.path.join(d, "*.json.xz"))):
    name = os.path.basename(p)[:-8]
    if not any(x in name for x in ("_bofn3_", "_pkgfn3_")):
        continue
    E = json.load(lzma.open(p))
    horizon = E["meta"]["horizon_days"]
    inc = collections.defaultdict(list)      # (campaign, node) -> [(t_h, rows)]
    for r in E["results"]:
        c, t, typ, node = r["campaign"], r["t_h"], r["type"], r.get("node")
        if c == "flaime_al":
            if typ == "build": inc[(c, "print")].append((t, 9))
            elif typ == "lot": inc[(c, "atomize")].append((t, 1))
            elif typ in ("section", "pip", "test"): inc[(c, typ)].append((t, 1))
        else:
            if typ == "pip": inc[(c, "pip")].append((t, 1))
            elif typ == "cu_test" and node in ("screen", "tensile", "immersion"): inc[(c, node)].append((t, 1))
            elif typ == "lot": inc[(c, "atomize")].append((t, 1))
    # copper DED node rows: blend and small deposits, 4 blocks each, at the end of their last booking
    ends = {}
    for e in E["events"]:
        if e["campaign"] == "onr_cu" and e["what"] in ("blend_ded", "blown_small") and e.get("sample"):
            ends[e["sample"]] = max(ends.get(e["sample"], 0), e["t1_h"])
    for s, t in ends.items():
        inc[("onr_cu", "ded")].append((t, 4))
    for (c, node), L in sorted(inc.items()):
        L.sort()
        tot, cross = 0, None
        for t, k in L:
            tot += k
            if cross is None and tot > CAP:
                cross = t / 24.0
        rows.append((name, horizon, c, node, tot, cross))

print("run | days | campaign | node | rows at end | day rows first > 300 (model frozen from then) | share of horizon frozen")
for name, h, c, node, tot, cross in rows:
    if cross is not None:
        print(f"{name} | {h} | {c} | {node} | {tot} | {cross:.0f} | {1 - cross / h:.0%}")
# summary: for each node, how many runs freeze it and the median freeze day
agg = collections.defaultdict(list)
nr = collections.defaultdict(set)
for name, h, c, node, tot, cross in rows:
    nr[(c, node)].add(name)
    if cross is not None:
        agg[(c, node)].append((cross, h))
print()
print("node | runs with the node frozen / runs | median day frozen | median share of horizon frozen")
import statistics as st
for k in sorted(nr):
    a = agg.get(k, [])
    if a:
        print(f"{k} | {len(a)}/{len(nr[k])} | {st.median(x for x, _ in a):.0f} | {st.median(1 - x / h for x, h in a):.0%}")
    else:
        print(f"{k} | 0/{len(nr[k])} | - | -")
