"""Seed 10's results up to its checkpoint (day 1446), computed as bench6.simulate builds a row's curve_new (new
alloys only: a design within 0.06 wt % of a reference alloy in every element is a reference), against the 15
finished seeds of the same arm (r6g_conventional_external_pkgfn3_generous) at the same days."""
import sys, os, json, glob, math
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
os.environ.setdefault("TWIN_PIN", "portable")
from twin import repro  # noqa
from twin import ckpt6
from twin import spaces as SP
ROOT = "/home/runner/work/byu-vcl/byu-vcl/vertical-lab"
T = {"T1": {"flaime_al": 0.4232, "onr_cu": 0.5559}, "T2": {"flaime_al": 0.6393, "onr_cu": 0.6565},
     "T3": {"flaime_al": 0.7474, "onr_cu": 0.7069}}
ORACLE = {k: v["best_found"]["utility"] for k, v in json.load(open(f"{ROOT}/out/twin2/oracle.json")).items()
          if k in ("flaime_al", "onr_cu")}
T["W5"] = {k: 0.95 * ORACLE[k] for k in ORACLE}
DAYS = (730, 1096, 1446)

def curve_of(tw, k):
    camp = tw.campaigns[k]
    refs = [{e: w.get(e, 0.0) for e in SP.SPACES[k].elements} for w in SP.REFERENCE[k].values()]
    new = []
    for d in camp.demonstrated:
        comp = camp.designs[d["design"]]["composition"]
        if any(all(abs(comp.get(e, 0.0) - r[e]) < 0.06 for e in r) for r in refs):
            continue
        new.append(d)
    new.sort(key=lambda d: d["t_h"])
    best, cur, first = 0.0, [], {}
    for d in new:
        best = max(best, d["u"])
        cur.append((round(d["t_h"] / 24.0, 3), round(d["spent"], 2), round(best, 4)))
        first[d["design"]] = min(first.get(d["design"], 1e18), d["t_h"] / 24.0)
    return cur, sorted(first.values())

def hit(curve, tv, upto):
    for d, _, b in curve:
        if d > upto:
            return None
        if b >= tv - 1e-12:
            return d
    return None

def best_by(curve, day):
    b = 0.0
    for d, _, u in curve:
        if d <= day:
            b = u
    return b

st = ckpt6.load(sys.argv[1])
tw = st["tw"]
out = {"s10": {}}
for k in ("flaime_al", "onr_cu"):
    cur, first = curve_of(tw, k)
    out["s10"][k] = dict(curve=cur, first=first)
rows = []
for p in sorted(glob.glob(f"{ROOT}/out/twin6/runs/g_arms.slice-r6g_arms-*.jsonl")):
    for l in open(p):
        if l.strip():
            r = json.loads(l)
            c = r["cfg"]
            if c["policy"] == "pkgfn3" and c["lab"] == "conventional":
                rows.append(r)
res = {}
for k in ("flaime_al", "onr_cu"):
    tab = []
    for r in rows:
        cur = [tuple(x) for x in r["campaigns"][k]["curve_new"]]
        first = sorted({}.values())
        fm = {}
        for x in r["campaigns"][k]["demonstrated"]:
            if not x.get("ref"):
                fm[x["design"]] = min(fm.get(x["design"], 1e18), x["t_h"] / 24.0)
        first = sorted(fm.values())
        tab.append((r["cfg"]["seed"], cur, first, r["campaigns"][k]["best_new"]))
    s = out["s10"][k]
    tab.append((10, [tuple(x) for x in s["curve"]], s["first"], None))
    res[k] = []
    for seed, cur, first, fin in sorted(tab):
        rec = dict(seed=seed, final_best=fin)
        for d in DAYS:
            rec[f"best_{d}"] = best_by(cur, d)
            rec[f"alloys_{d}"] = sum(1 for x in first if x <= d)
        for tn in ("T1", "T2", "T3", "W5"):
            rec[tn] = hit(cur, T[tn][k], 1446)
        res[k].append(rec)
json.dump(res, open("/tmp/s10/s10_partial.json", "w"), indent=1)
for k in res:
    print("==", k, "targets", {t: round(T[t][k], 4) for t in T})
    print("seed | best730 best1096 best1446 final | alloys730 1096 1446 | T1 T2 T3 W5 (by day 1446)")
    for rec in res[k]:
        print(rec["seed"], "|", rec["best_730"], rec["best_1096"], rec["best_1446"], rec["final_best"], "|",
              rec["alloys_730"], rec["alloys_1096"], rec["alloys_1446"], "|", rec["T1"], rec["T2"], rec["T3"], rec["W5"])
